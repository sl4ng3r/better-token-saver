from copy import deepcopy
import json
from pathlib import Path
import sys
import os
import signal
import subprocess
import time
from unittest.mock import patch

from tests.support import RepositoryTest, git
from bts.core import BTSError, load_run, open_review, finish_review, submit_package, integrate_package, verify_integration


def finding(category="technical"):
    return {"id": "F1", "path": "app.py", "symbol": "answer", "severity": "medium",
            "category": category, "problem": "Missing required handling", "scenario": "Call with relevant input",
            "expected": "Honor the approved behavior", "evidence": "Concrete call site and failing case"}


class RecoveryTests(RepositoryTest):
    def test_interrupt_reaps_detached_test_process_before_releasing_lock(self):
        self._assert_interruption_reaps_child(signal.SIGINT)

    def test_termination_reaps_detached_test_process_before_releasing_lock(self):
        self._assert_interruption_reaps_child(signal.SIGTERM)

    def _assert_interruption_reaps_child(self, signum):
        pid_file = Path(self.temp.name) / "child.pid"
        marker = Path(self.temp.name) / "late-marker"
        child = f"import os,time; from pathlib import Path; Path({str(pid_file)!r}).write_text(str(os.getpid())); time.sleep(5); Path({str(marker)!r}).write_text('survived')"
        script = ("from bts.core import execute_tests; "
                  f"execute_tests({str(self.root)!r}, [{{'id':'interrupt','argv':[{sys.executable!r},'-c',{child!r}],'timeout_seconds':20}}], {str(Path(self.temp.name) / 'artifacts')!r})")
        parent = subprocess.Popen([sys.executable, "-c", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        deadline = time.monotonic() + 8
        while not pid_file.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(pid_file.exists(), "Child test did not start")
        child_pid = int(pid_file.read_text())
        try:
            parent.send_signal(signum)
            parent.communicate(timeout=5)
            with self.assertRaises(ProcessLookupError):
                os.kill(child_pid, 0)
            self.assertFalse(marker.exists())
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.communicate()
            try:
                os.kill(child_pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def accepted(self):
        run_id, integration, worker = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file())
        integrate_package(self.root, run_id, "P1")
        return run_id, integration, worker

    def test_business_finding_pauses_but_technical_finding_requests_automatic_fix(self):
        run_id, _, _ = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file(verdict="needs_input", findings=[finding("business")]))
        self.assertEqual(load_run(self.root, run_id)["status"], "needs_input")

    def test_three_unproductive_correction_attempts_block_instead_of_looping(self):
        run_id, _, _ = self.submitted()
        for index in range(4):
            if index:
                submit_package(self.root, run_id, "P1")
            review = open_review(self.root, run_id, "package", self.worktree(f"review-{index}"), f"reviewer-{index}", "test-reviewer", "P1")
            finish_review(self.root, run_id, review["id"], self.review_file(verdict="changes_requested", findings=[finding()]))
        self.assertEqual(load_run(self.root, run_id)["status"], "blocked")

    def test_overall_correction_rebuilds_without_destroying_old_workspace(self):
        from bts.core import request_correction
        run_id, integration, worker = self.accepted()
        verify_integration(self.root, run_id)
        overall = open_review(self.root, run_id, "overall", self.worktree("overall"), "overall-1", "test-reviewer")
        finish_review(self.root, run_id, overall["id"], self.review_file(verdict="changes_requested", findings=[finding()]))
        original = (integration / "app.py").read_bytes()
        replacement = self.worktree("replacement")
        request_correction(self.root, run_id, "P1", replacement, "Fix overall finding F1")
        state = load_run(self.root, run_id)
        self.assertEqual(state["packages"]["P1"]["status"], "changes_requested")
        self.assertIsNone(state["integration"]["overall_review"])
        self.assertEqual((replacement / "app.py").read_text(), "def answer():\n    return 1\n")
        self.assertEqual((integration / "app.py").read_bytes(), original)
        submit_package(self.root, run_id, "P1")
        review = open_review(self.root, run_id, "package", self.worktree("review-again"), "review-again", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file())
        integrate_package(self.root, run_id, "P1")
        self.assertEqual((replacement / "app.py").read_text(), "def answer():\n    return 2\n")

    def test_abandoned_or_mutating_reviewer_can_be_replaced(self):
        from bts.core import abandon_review
        run_id, _, _ = self.submitted()
        reviewer = self.worktree("review")
        review = open_review(self.root, run_id, "package", reviewer, "reviewer-1", "test-reviewer", "P1")
        (reviewer / "other.py").write_text("reviewer mutation\n")
        abandon_review(self.root, run_id, review["id"], "Reviewer changed source; discard result")
        fresh = open_review(self.root, run_id, "package", self.worktree("fresh-review"), "reviewer-2", "test-reviewer", "P1")
        finish_review(self.root, run_id, fresh["id"], self.review_file())
        self.assertEqual(load_run(self.root, run_id)["packages"]["P1"]["status"], "accepted")

    def test_failed_tests_cannot_run_forever_without_source_progress(self):
        from bts.core import test_package
        run_id, _, worker = self.prepared()
        self.write_test(worker)
        test_package(self.root, run_id, "P1", phase="red")
        for _ in range(4):
            with self.assertRaises(BTSError):
                submit_package(self.root, run_id, "P1")
        self.assertEqual(load_run(self.root, run_id)["status"], "blocked")

    def test_model_observation_mismatch_blocks_and_usage_is_not_invented(self):
        from bts.core import observe_agent
        run_id, _, _ = self.prepared()
        state = load_run(self.root, run_id)
        self.assertIsNone(state["usage"]["tokens"])
        with self.assertRaises(BTSError):
            observe_agent(self.root, run_id, "worker-1", model="unexpected-model")
        self.assertEqual(load_run(self.root, run_id)["status"], "blocked")

    def test_technical_plan_amendment_cannot_change_approved_behavior(self):
        from bts.core import revise_plan, read_json
        run_id, _, _ = self.prepared()
        plan = self.plan()
        plan["packages"][0]["write_paths"].append("helper.py")
        # In-flight agents must first stop; no amendment races a worker.
        with self.assertRaises(BTSError):
            revise_plan(self.root, run_id, plan, "planner-again", "test-planner", "Missing helper")

    def test_technical_plan_amendment_is_visible_and_preserves_approved_intent(self):
        from bts.core import revise_plan
        from bts.cli import context
        run_id, _, _ = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file(verdict="changes_requested", findings=[finding()]))
        plan = self.plan()
        plan["packages"][0]["write_paths"].append("helper.py")
        revise_plan(self.root, run_id, plan, "planner-again", "test-planner", "A helper is required")
        self.assertIn("helper.py", context(self.root, run_id, "P1")["package"]["write_paths"])
        plan["request"] = "Different product requirement"
        with self.assertRaises(BTSError):
            revise_plan(self.root, run_id, plan, "planner-third", "test-planner", "Change behavior")

    def test_interrupted_plan_amendment_keeps_previous_state_readable(self):
        from bts.core import revise_plan
        run_id, _, _ = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file(verdict="changes_requested", findings=[finding()]))
        plan = self.plan()
        plan["packages"][0]["write_paths"].append("helper.py")
        previous = load_run(self.root, run_id)["plan_sha256"]
        with patch("bts.core._save", side_effect=OSError("simulated interruption")), self.assertRaises(OSError):
            revise_plan(self.root, run_id, plan, "planner-again", "test-planner", "Missing helper")
        self.assertEqual(load_run(self.root, run_id)["plan_sha256"], previous)

    def test_model_mismatch_cannot_be_bypassed_by_resuming(self):
        from bts.core import observe_agent, set_run_status
        run_id, _, _ = self.prepared()
        with self.assertRaises(BTSError):
            observe_agent(self.root, run_id, "worker-1", model="unexpected")
        with self.assertRaises(BTSError):
            set_run_status(self.root, run_id, "running", "Ignore mismatch")

    def test_plan_amendment_invalidates_integration_tests_and_overall_review(self):
        from bts.core import revise_plan, apply_result
        run_id, _, _ = self.accepted()
        verify_integration(self.root, run_id)
        overall = open_review(self.root, run_id, "overall", self.worktree("overall"), "overall-1", "test-reviewer")
        finish_review(self.root, run_id, overall["id"], self.review_file())
        changed = self.plan()
        changed["integration_tests"] = [{"id": "new-required-check", "argv": [sys.executable, "-c", "raise SystemExit(1)"]}]
        revise_plan(self.root, run_id, changed, "planner-again", "test-planner", "Additional required integration check")
        with self.assertRaises(BTSError):
            apply_result(self.root, run_id)
        self.assertIsNone(load_run(self.root, run_id)["integration"]["verification"])
        self.assertIsNone(load_run(self.root, run_id)["integration"]["overall_review"])

    def test_test_timeout_is_recorded_as_failure_not_red_evidence(self):
        from bts.core import execute_tests
        receipts = execute_tests(self.root, [{"id": "timeout", "argv": [sys.executable, "-c", "import time; time.sleep(10)"], "timeout_seconds": 1}], Path(self.temp.name) / "artifacts")
        self.assertTrue(receipts[0]["timed_out"])

    def test_test_spawn_error_is_a_structured_failure(self):
        from bts.core import execute_tests
        receipts = execute_tests(self.root, [{"id": "missing", "argv": ["/nonexistent/bts-test"]}], Path(self.temp.name) / "artifacts")
        self.assertIsNotNone(receipts[0]["launch_error"])

    def test_test_that_mutates_code_cannot_get_green_receipt(self):
        from bts.core import start_run, bind_integration, begin_package, test_package
        plan = self.plan()
        plan["packages"][0]["tests"] = [{"id": "mutation", "argv": [sys.executable, "-c", "from pathlib import Path; Path('other.py').write_text('mutation'); raise SystemExit(1)"]}]
        run = start_run(self.root, plan, self.config, approved=True)
        bind_integration(self.root, run["id"], self.worktree("integration"))
        worker = self.worktree("worker")
        begin_package(self.root, run["id"], "P1", worker, "worker", "test-worker")
        self.write_test(worker)
        with self.assertRaises(BTSError):
            test_package(self.root, run["id"], "P1", phase="red")
