import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "BTS Test")
        git(self.root, "config", "user.email", "bts@example.invalid")
        (self.root / "app.py").write_text("def answer():\n    return 1\n")
        (self.root / "other.py").write_text("VALUE = 1\n")
        (self.root / ".gitignore").write_text("__pycache__/\n")
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "fixture")
        self.revision = git(self.root, "rev-parse", "HEAD")
        self.config = {"schema_version": 1, "models": {
            "planner": {"model": "test-planner"},
            "implementer": {"model": "test-worker"},
            "reviewer": {"model": "test-reviewer"}}, "max_parallel_agents": 3}

    def plan(self):
        content = (self.root / "app.py").read_bytes()
        return {"schema_version": 1, "title": "Change answer", "request": "Return two",
                "base_revision": self.revision, "acceptance_criteria": ["answer() returns 2"],
                "decisions": ["Keep the existing API"], "assumptions": [],
                "integration_tests": [{"id": "integration", "argv": [sys.executable, "-m", "unittest", "discover", "-s", "checks"], "cwd": ".", "timeout_seconds": 20}],
                "packages": [{"id": "P1", "title": "Answer", "objective": "Return two",
                    "acceptance_criteria": ["answer() returns 2"], "depends_on": [],
                    "write_paths": ["app.py", "checks/test_answer.py"],
                    "test_paths": ["checks/test_answer.py"], "exclusive_resources": [],
                    "references": [{"path": "app.py", "symbol": "answer", "excerpt": "def answer():", "sha256": hashlib.sha256(content).hexdigest()}],
                    "impacts": [{"path": "app.py", "symbol": "answer", "reason": "Public return value changes"}],
                    "implementation_steps": ["Add regression test", "Change return value"],
                    "tests": [{"id": "answer", "argv": [sys.executable, "-m", "unittest", "discover", "-s", "checks"], "cwd": ".", "timeout_seconds": 20}],
                    "escalation_conditions": ["Public return value requirement changes"]}]}

    def worktree(self, name):
        path = Path(self.temp.name) / name
        git(self.root, "worktree", "add", "--detach", "-q", str(path), self.revision)
        return path

    def write_test(self, workspace, value=2):
        path = workspace / "checks/test_answer.py"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"import unittest\nfrom app import answer\n\nclass AnswerTest(unittest.TestCase):\n    def test_answer(self):\n        self.assertEqual(answer(), {value})\n")

    def start(self):
        from bts.core import start_run
        return start_run(self.root, self.plan(), self.config, approved=True)

    def prepared(self):
        from bts.core import bind_integration, begin_package
        run = self.start()
        integration = self.worktree("integration")
        worker = self.worktree("worker")
        bind_integration(self.root, run["id"], integration)
        begin_package(self.root, run["id"], "P1", worker, "worker-1", "test-worker")
        return run["id"], integration, worker

    def submitted(self):
        from bts.core import test_package, submit_package
        run_id, integration, worker = self.prepared()
        self.write_test(worker)
        test_package(self.root, run_id, "P1", phase="red")
        (worker / "app.py").write_text("def answer():\n    return 2\n")
        submit_package(self.root, run_id, "P1")
        return run_id, integration, worker

    def review_file(self, **updates):
        result = {"verdict": "pass", "findings": [], "summary": "Checked behavior, callers and test coverage."}
        result.update(updates)
        return result

    def write_json(self, name, data):
        path = Path(self.temp.name) / name
        path.write_text(json.dumps(data))
        return path
