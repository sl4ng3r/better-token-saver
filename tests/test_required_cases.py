import sys

from bts.core import (
    BTSError, begin_package, bind_integration, finish_review, integrate_package,
    load_run, open_review, start_run, submit_package, test_package, validate_plan,
    verify_integration,
)
from tests.support import RepositoryTest


class RequiredCaseTests(RepositoryTest):
    def test_declared_cases_must_be_unique_nonempty_identifiers(self):
        for invalid in ([], ["one", "one"], ["invalid name"], [123], "one"):
            with self.subTest(value=invalid):
                plan = self.plan()
                plan["integration_tests"][0]["required_cases"] = invalid
                with self.assertRaisesRegex(BTSError, "required_cases"):
                    validate_plan(self.root, plan)

    def test_package_rejects_missing_skipped_failed_duplicate_and_malformed_evidence(self):
        plan = self.case_plan()
        identity = start_run(self.root, plan, self.config, approved=True)["id"]
        bind_integration(self.root, identity, self.worktree("integration"))
        worker = self.worktree("worker")
        begin_package(self.root, identity, "P1", worker, "worker", "test-worker")
        runner = worker / "checks/test_answer.py"
        runner.parent.mkdir()
        runner.write_text("print('setup failed'); raise SystemExit(1)\n")
        with self.assertRaisesRegex(BTSError, "expected failing regression"):
            test_package(self.root, identity, "P1")
        runner.write_text(
            "from app import answer\n"
            "print('BTS_CASE answer passed' if answer() == 2 else 'BTS_CASE answer failed')\n"
            "raise SystemExit(answer() != 2)\n"
        )
        red = test_package(self.root, identity, "P1")
        self.assertEqual(red["receipts"][0]["case_results"]["answer"], "failed")
        (worker / "app.py").write_text("def answer():\n    return 2\n")

        for lines, expected in (
            (["BTS_CASE answer passed"], "missing"),
            (["BTS_CASE answer passed", "BTS_CASE boundary skipped"], "skipped"),
            (["BTS_CASE answer passed", "BTS_CASE boundary failed"], "failed"),
            (["BTS_CASE answer passed", "BTS_CASE boundary passed", "BTS_CASE boundary passed"], "duplicate"),
            (["BTS_CASE answer passed", "BTS_CASE boundary passed", "BTS_CASE boundary ok"], "passed"),
        ):
            with self.subTest(lines=lines):
                output = "\n".join(lines)
                runner.write_text(f"print({output!r})\n")
                with self.assertRaisesRegex(BTSError, "Package tests failed"):
                    submit_package(self.root, identity, "P1")
                package = load_run(self.root, identity)["packages"]["P1"]
                self.assertEqual(package["status"], "implementing")
                self.assertEqual(package["tests"]["receipts"][0]["case_results"]["boundary"], expected)

        runner.write_text("print('BTS_CASE answer passed\\nBTS_CASE boundary passed'); print('x' * 13_000)\n")
        record = submit_package(self.root, identity, "P1")
        receipt = record["tests"]["receipts"][0]
        self.assertEqual(record["status"], "awaiting_review")
        self.assertNotIn("BTS_CASE", receipt["output_tail"])
        self.assertEqual(receipt["case_results"], {"answer": "passed", "boundary": "passed"})

    def test_integration_uses_the_same_evidence_gate_and_keeps_legacy_package_tests(self):
        plan = self.plan()
        plan["integration_tests"][0]["required_cases"] = ["combined-path"]
        identity = start_run(self.root, plan, self.config, approved=True)["id"]
        bind_integration(self.root, identity, self.worktree("integration"))
        worker = self.worktree("worker")
        begin_package(self.root, identity, "P1", worker, "worker", "test-worker")
        self.write_test(worker)
        test_package(self.root, identity, "P1")
        (worker / "app.py").write_text("def answer():\n    return 2\n")
        self.assertEqual(submit_package(self.root, identity, "P1")["status"], "awaiting_review")
        review = open_review(self.root, identity, "package", self.worktree("review"),
                             "reviewer", "test-reviewer", "P1")
        finish_review(self.root, identity, review["id"], self.review_file())
        integrate_package(self.root, identity, "P1")
        with self.assertRaisesRegex(BTSError, "Integration tests failed"):
            verify_integration(self.root, identity)
        state = load_run(self.root, identity)
        receipt = state["integration"]["verification"]["receipts"][0]
        self.assertEqual(receipt["returncode"], 0)
        self.assertEqual(receipt["case_results"], {"combined-path": "missing"})
        with self.assertRaisesRegex(BTSError, "Run integration verification"):
            open_review(self.root, identity, "overall", self.worktree("overall"), "overall", "test-reviewer")

    def case_plan(self):
        plan = self.plan()
        plan["packages"][0]["tests"] = [{
            "id": "answer", "argv": [sys.executable, "-m", "checks.test_answer"],
            "required_cases": ["answer", "boundary"],
        }]
        return plan
