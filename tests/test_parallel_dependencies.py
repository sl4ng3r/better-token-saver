import json
from pathlib import Path
from unittest.mock import patch

from scripts.smoke_fixture import create_fixture
from tests.support import RepositoryTest, git
from bts import core


class ParallelDependencyTests(RepositoryTest):
    def setUp(self):
        super().setUp()
        fixture = create_fixture(Path(self.temp.name) / "three-package")
        self.root = Path(fixture["repo"])
        self.revision = fixture["base_revision"]
        self.manifest = core.read_json(fixture["plan"])
        self.run_id = core.start_run(self.root, self.manifest, self.config, approved=True)["id"]
        core.bind_integration(self.root, self.run_id, self.worktree("integration"))

    def implement(self, identity, symbol, expression, case):
        worker = self.worktree(f"worker-{identity}")
        core.begin_package(self.root, self.run_id, identity, worker, f"worker-{identity}", "test-worker")
        (worker / "checks").mkdir(exist_ok=True)
        (worker / f"checks/test_{symbol}.py").write_text(f"import unittest\nfrom { {'increment':'maths','label':'labels','summary':'summary'}[symbol] } import {symbol}\n\nclass Test(unittest.TestCase):\n    def test_behavior(self):\n        self.assertEqual({symbol}({case[0]!r}), {case[1]!r})\n")
        core.test_package(self.root, self.run_id, identity)
        path = worker / {"increment": "maths.py", "label": "labels.py", "summary": "summary.py"}[symbol]
        imports = "from maths import increment\nfrom labels import label\n\n" if symbol == "summary" else ""
        path.write_text(f"{imports}def {symbol}(value):\n    return {expression}\n")
        core.submit_package(self.root, self.run_id, identity)
        return worker

    def accept(self, identity, round_name="initial"):
        workspace = self.worktree(f"review-{identity}-{round_name}")
        review = core.open_review(self.root, self.run_id, "package", workspace, f"reviewer-{identity}-{round_name}", "test-reviewer", identity)
        core.finish_review(self.root, self.run_id, review["id"], self.review_file())
        core.integrate_package(self.root, self.run_id, identity)

    def test_dependency_cannot_start_before_both_parallel_packages_integrate(self):
        core.validate_plan(self.root, self.manifest)
        p1 = self.worktree("p1")
        p2 = self.worktree("p2")
        core.begin_package(self.root, self.run_id, "P1", p1, "worker-p1", "test-worker")
        core.begin_package(self.root, self.run_id, "P2", p2, "worker-p2", "test-worker")
        with self.assertRaises(core.BTSError):
            core.begin_package(self.root, self.run_id, "P3", self.worktree("p3"), "worker-p3", "test-worker")

    def test_full_three_package_flow_and_upstream_correction_invalidates_consumer(self):
        worker = self.implement("P1", "increment", "value + 1", (1, 2))
        self.accept("P1")
        self.implement("P2", "label", "f'value:{value}'", (2, "value:2"))
        self.accept("P2")
        self.implement("P3", "summary", "label(increment(value))", (1, "value:2"))
        self.accept("P3")
        core.verify_integration(self.root, self.run_id)
        replacement = self.worktree("integration-again")
        result = core.request_correction(self.root, self.run_id, "P1", replacement, "Strengthen negative-input regression coverage")
        self.assertEqual(result["invalidated"], ["P1", "P3"])
        self.assertEqual(result["retained"], ["P2"])
        self.assertEqual(core.load_run(self.root, self.run_id)["packages"]["P3"]["status"], "pending")
        self.assertEqual((replacement / "labels.py").read_text(), "def label(value):\n    return f'value:{value}'\n")
        core.submit_package(self.root, self.run_id, "P1")
        self.accept("P1", "again")
        # A dependent workspace must start from the rebuilt integration baseline.
        consumer = self.worktree("consumer-again")
        core.begin_package(self.root, self.run_id, "P3", consumer, "worker-p3-again", "test-worker")
        self.assertIn("value + 1", (consumer / "maths.py").read_text())
        self.assertIn("f'value:{value}'", (consumer / "labels.py").read_text())
        self.assertEqual(git(self.root, "diff", "--cached"), "")
