#!/usr/bin/env python3
"""Create a disposable three-package Git fixture; never start models or approve a run."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()


def create_fixture(destination=None):
    folder = Path(destination) if destination else Path(tempfile.mkdtemp(prefix="bts-smoke-"))
    folder.mkdir(parents=True, exist_ok=True)
    if list(folder.iterdir()):
        raise ValueError("Fixture destination must be empty")
    root = folder / "repo"
    root.mkdir()
    sources = {
        "maths.py": "def increment(value):\n    return value\n",
        "labels.py": "def label(value):\n    return str(value)\n",
        "summary.py": "from maths import increment\nfrom labels import label\n\ndef summary(value):\n    return label(value)\n",
        ".gitignore": "__pycache__/\n",
        "AGENTS.md": "# Disposable BTS fixture\nUse unittest and test-first changes. No application services or authentication. Do not commit during the workflow.\n",
    }
    for name, content in sources.items():
        (root / name).write_text(content)
    git(root, "init", "-q")
    git(root, "config", "user.name", "BTS Fixture")
    git(root, "config", "user.email", "bts-fixture@example.invalid")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Synthetic test baseline")
    revision = git(root, "rev-parse", "HEAD")

    def ref(name, symbol):
        content = (root / name).read_bytes()
        return {"path": name, "symbol": symbol, "excerpt": f"def {symbol}(value):", "sha256": hashlib.sha256(content).hexdigest()}

    def test(identity, pattern=None):
        args = [sys.executable, "-m", "unittest", "discover", "-s", "checks"]
        if pattern:
            args.extend(["-p", pattern])
        return {"id": identity, "argv": args, "cwd": ".", "timeout_seconds": 30}

    packages = []
    for identity, filename, symbol, objective, expected, dependencies in (
        ("P1", "maths.py", "increment", "Return value + 1 for integer inputs, including negative integers.", "increment(-2) == -1 and increment(1) == 2", []),
        ("P2", "labels.py", "label", "Format values as 'value:<value>'.", "label(2) == 'value:2'", []),
        ("P3", "summary.py", "summary", "Compose label(increment(value)) using the existing imports.", "summary(-2) == 'value:-1' and summary(1) == 'value:2'", ["P1", "P2"]),
    ):
        test_file = f"checks/test_{symbol}.py"
        references = [ref(filename, symbol)]
        if dependencies:
            references.extend([ref("maths.py", "increment"), ref("labels.py", "label")])
        packages.append({"id": identity, "title": symbol, "objective": objective, "acceptance_criteria": [expected],
                         "depends_on": dependencies, "write_paths": [filename, test_file], "test_paths": [test_file], "exclusive_resources": [],
                         "references": references, "impacts": [{"path": filename, "symbol": symbol, "reason": "Requested behavior"},
                                                               {"path": "summary.py", "symbol": "summary", "reason": "Composed public output"}],
                         "implementation_steps": [f"Add behavior tests in {test_file} and record the expected failure.", objective, "Run focused checks and submit."],
                         "tests": [test(symbol, f"test_{symbol}.py")], "escalation_conditions": ["The integer/formatting contract is unclear."]})
    plan = {"schema_version": 1, "title": "Three-package native smoke test",
            "request": "Increment integers by one, label them with 'value:', and compose both in summary; negative inputs retain normal integer arithmetic.",
            "base_revision": revision, "acceptance_criteria": ["increment(-2) == -1", "label(2) == 'value:2'", "summary(1) == 'value:2'", "summary(-2) == 'value:-1'"],
            "decisions": ["Keep existing functions and imports; use unittest with checks/.", "P1 and P2 are independent; P3 waits for both."],
            "assumptions": [], "project_rules": ["AGENTS.md"], "packages": packages,
            "integration_tests": [test("integration")]}
    manifest = folder / "plan.json"
    manifest.write_text(json.dumps(plan, indent=2) + "\n")
    return {"folder": str(folder.resolve()), "repo": str(root.resolve()), "plan": str(manifest.resolve()), "base_revision": revision}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(create_fixture(args.output), indent=2))
