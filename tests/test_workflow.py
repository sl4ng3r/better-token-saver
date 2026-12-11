from copy import deepcopy
import hashlib
import json
from pathlib import Path
import os
import fcntl
import subprocess
import sys

from tests.support import RepositoryTest, git
from bts.core import (BTSError, start_run, load_run, bind_integration, begin_package,
                      test_package, submit_package, open_review, finish_review,
                      integrate_package, verify_integration, apply_result, snapshot,
                      set_run_status)


class WorkflowTests(RepositoryTest):
    def test_startup_waits_for_the_repository_run_lock(self):
        runtime = self.root / ".bts/runs"
        runtime.mkdir(parents=True)
        (runtime / ".gitignore").write_text("*\n")
        plan = self.write_json("plan.json", self.plan())
        config = self.write_json("config.json", self.config)
        command = [sys.executable, str(Path(__file__).resolve().parents[1] / "scripts/bts.py"), "--repo", str(self.root), "run", "start", "--approved", "--plan", str(plan), "--config-file", str(config)]
        with (runtime / ".start.lock").open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                with self.assertRaises(subprocess.TimeoutExpired):
                    process.wait(timeout=1)
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)
                stdout, stderr = process.communicate(timeout=10)
        self.assertEqual(process.returncode, 0, stdout + stderr)

    def test_red_and_green_do_not_reuse_timestamp_stale_python_bytecode(self):
        run_id, _, worker = self.prepared()
        self.write_test(worker)
        test_package(self.root, run_id, "P1", phase="red")
        original_mtime = (worker / "app.py").stat().st_mtime
        (worker / "app.py").write_text("def answer():\n    return 2\n")
        os.utime(worker / "app.py", (original_mtime, original_mtime))
        self.assertEqual(submit_package(self.root, run_id, "P1")["status"], "awaiting_review")

    def test_approval_and_clean_repository_required_without_hiding_changes(self):
        with self.assertRaises(BTSError):
            start_run(self.root, self.plan(), self.config, approved=False)
        (self.root / "mine.txt").write_text("do not touch")
        with self.assertRaises(BTSError):
            self.start()
        self.assertEqual((self.root / "mine.txt").read_text(), "do not touch")

    def test_model_configuration_alone_cannot_start_package_work(self):
        missing_packages = self.plan()
        del missing_packages["packages"]
        empty_packages = self.plan()
        empty_packages["packages"] = []
        for plan, approved in ((self.plan(), False), (missing_packages, True), (empty_packages, True)):
            with self.subTest(approved=approved, packages=plan.get("packages")):
                with self.assertRaises(BTSError):
                    start_run(self.root, plan, self.config, approved=approved)
                self.assertFalse((self.root / ".bts/runs").exists())
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_worker_assignment_requires_existing_run_and_planned_package(self):
        with self.assertRaises(BTSError):
            begin_package(self.root, "0" * 16, "P1", self.root, "worker", "test-worker")
        run = self.start()
        bind_integration(self.root, run["id"], self.worktree("integration"))
        worker = self.worktree("worker")
        before = load_run(self.root, run["id"])
        with self.assertRaisesRegex(BTSError, "Unknown package"):
            begin_package(self.root, run["id"], "UNPLANNED", worker, "worker", "test-worker")
        self.assertEqual(load_run(self.root, run["id"]), before)
        self.assertEqual(git(worker, "status", "--porcelain"), "")

    def test_run_metadata_is_ignored_and_corruption_is_detected(self):
        run = self.start()
        self.assertEqual(git(self.root, "status", "--porcelain"), "")
        path = self.root / ".bts/runs" / run["id"] / "plan.json"
        plan = json.loads(path.read_text())
        plan["title"] = "tampered"
        path.write_text(json.dumps(plan))
        with self.assertRaises(BTSError):
            load_run(self.root, run["id"])

    def test_package_cannot_use_user_checkout_or_wrong_model(self):
        run = self.start()
        bind_integration(self.root, run["id"], self.worktree("integration"))
        with self.assertRaises(BTSError):
            begin_package(self.root, run["id"], "P1", self.root, "worker", "test-worker")
        with self.assertRaises(BTSError):
            begin_package(self.root, run["id"], "P1", self.worktree("worker"), "worker", "wrong")

    def test_tdd_requires_failed_test_before_production_change(self):
        run_id, _, worker = self.prepared()
        self.write_test(worker)
        (worker / "app.py").write_text("def answer():\n    return 2\n")
        with self.assertRaises(BTSError):
            test_package(self.root, run_id, "P1", phase="red")
        with self.assertRaises(BTSError):
            submit_package(self.root, run_id, "P1")

    def test_package_scope_and_failing_tests_block_submission(self):
        run_id, _, worker = self.prepared()
        self.write_test(worker)
        receipt = test_package(self.root, run_id, "P1", phase="red")
        self.assertTrue(receipt["expectation_met"])
        with self.assertRaises(BTSError):
            submit_package(self.root, run_id, "P1")
        (worker / "app.py").write_text("def answer():\n    return 2\n")
        (worker / "other.py").write_text("VALUE = 99\n")
        with self.assertRaises(BTSError):
            submit_package(self.root, run_id, "P1")

    def test_worker_commit_cannot_hide_changes_from_the_review_snapshot(self):
        run_id, _, worker = self.submitted()
        git(worker, "add", ".")
        git(worker, "commit", "-qm", "unauthorized worker commit")
        with self.assertRaises(BTSError):
            open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")

    def test_reviewer_must_be_independent_and_reviewed_code_immutable(self):
        run_id, _, worker = self.submitted()
        review_workspace = self.worktree("review")
        with self.assertRaises(BTSError):
            open_review(self.root, run_id, "package", review_workspace, "worker-1", "test-reviewer", "P1")
        review = open_review(self.root, run_id, "package", review_workspace, "reviewer-1", "test-reviewer", "P1")
        (review_workspace / "app.py").write_text("def answer():\n    return 3\n")
        with self.assertRaises(BTSError):
            finish_review(self.root, run_id, review["id"], self.review_file())
        self.assertEqual((worker / "app.py").read_text(), "def answer():\n    return 2\n")

    def test_stale_review_and_stale_accepted_patch_rejected(self):
        run_id, _, worker = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        (worker / "app.py").write_text("def answer():\n    return 3\n")
        with self.assertRaises(BTSError):
            finish_review(self.root, run_id, review["id"], self.review_file())
        with self.assertRaises(BTSError):
            integrate_package(self.root, run_id, "P1")

    def test_full_flow_leaves_only_working_tree_changes_and_no_commits(self):
        run_id, integration, worker = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file())
        integrate_package(self.root, run_id, "P1")
        verify_integration(self.root, run_id)
        overall = open_review(self.root, run_id, "overall", self.worktree("overall"), "overall-1", "test-reviewer")
        finish_review(self.root, run_id, overall["id"], self.review_file())
        result = apply_result(self.root, run_id)
        self.assertEqual(result["status"], "completed")
        self.assertEqual((self.root / "app.py").read_text(), "def answer():\n    return 2\n")
        self.assertTrue((self.root / "checks/test_answer.py").exists())
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), self.revision)
        self.assertEqual(git(self.root, "diff", "--cached"), "")

    def test_new_user_changes_block_final_apply(self):
        run_id, _, _ = self.submitted()
        review = open_review(self.root, run_id, "package", self.worktree("review"), "reviewer-1", "test-reviewer", "P1")
        finish_review(self.root, run_id, review["id"], self.review_file())
        integrate_package(self.root, run_id, "P1")
        verify_integration(self.root, run_id)
        overall = open_review(self.root, run_id, "overall", self.worktree("overall"), "overall-1", "test-reviewer")
        finish_review(self.root, run_id, overall["id"], self.review_file())
        (self.root / "other.py").write_text("user work\n")
        with self.assertRaises(BTSError):
            apply_result(self.root, run_id)
        self.assertEqual((self.root / "other.py").read_text(), "user work\n")
        self.assertEqual((self.root / "app.py").read_text(), "def answer():\n    return 1\n")

    def test_run_id_cannot_escape_storage(self):
        with self.assertRaises(BTSError):
            load_run(self.root, "../../escape")

    def test_snapshot_supports_binary_deletion_rename_and_preserves_index(self):
        (self.root / "app.py").rename(self.root / "renamed.py")
        (self.root / "binary.bin").write_bytes(bytes(range(256)))
        before = git(self.root, "diff", "--cached", "--binary")
        result = snapshot(self.root)
        target = self.worktree("copy")
        import subprocess
        subprocess.run(["git", "-C", str(target), "apply", "--binary", "-"], input=result.patch, check=True)
        self.assertEqual(snapshot(target).digest, result.digest)
        self.assertEqual((target / "binary.bin").read_bytes(), bytes(range(256)))
        self.assertFalse((target / "app.py").exists())
        self.assertEqual(git(self.root, "diff", "--cached", "--binary"), before)

    def test_pause_requires_explicit_resume_and_preserves_progress(self):
        run_id, _, _ = self.prepared()
        set_run_status(self.root, run_id, "paused", "User interruption")
        with self.assertRaises(BTSError):
            submit_package(self.root, run_id, "P1")
        set_run_status(self.root, run_id, "running", "User requested resume")
        self.assertEqual(load_run(self.root, run_id)["packages"]["P1"]["agent_id"], "worker-1")
