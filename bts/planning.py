"""Validated, local planning documents; saving is not execution approval."""

import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import uuid

from bts import core


STORAGE = ".bts/plans"


def _block(value):
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    longest = max((len(match) for match in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}json\n{text}\n{fence}\n"


def _document(plan, notes, plan_hash):
    # Render every manifest field, so the readable contract cannot omit a test,
    # reference, write boundary or other instruction from the executable plan.
    lines = ["# BTS agent implementation contract", "", "Status: awaiting explicit implementation approval.", "",
             f"Manifest SHA-256: `{plan_hash}`", "", "Machine-readable contract: [plan.json](plan.json)", "",
             "## Planning investigation", "", notes.strip(), "", "## Global contract", ""]
    for field, value in plan.items():
        if field != "packages":
            lines.extend([f"### {field}", "", _block(value)])
    for package in plan["packages"]:
        lines.extend([f"## Package {package['id']}", ""])
        for field, value in package.items():
            lines.extend([f"### {field}", "", _block(value)])
    return "\n".join(lines).encode("utf-8")


def save_plan(repo, plan, notes):
    root = core.repository(repo)
    core._string(notes, "Planning investigation")
    core.require(len(notes.encode("utf-8")) <= 16 * 1024 * 1024, "Planning investigation too large")
    validated = core.validate_plan(root, plan)
    folder = root / STORAGE
    ignore = folder / ".gitignore"
    for path in (root / ".bts", folder, ignore):
        core.require(not path.is_symlink(), f"Planning storage must not be a symlink: {path}")
    core.require(not core._git(root, "ls-files", "--", STORAGE), "BTS planning files must never be tracked")
    folder.mkdir(parents=True, exist_ok=True)
    if not ignore.exists():
        core.atomic_write(ignore, b"*\n")
    core.require(ignore.is_file(), "Planning .gitignore must be a regular file")
    identity = uuid.uuid4().hex
    destination = folder / identity
    core.require(not destination.exists(), "Planning artifact already exists")
    for name in ("plan.md", "plan.json"):
        core._git(root, "check-ignore", "-q", "--", str(destination / name))
    document = _document(plan, notes, validated["plan_sha256"])
    temporary = Path(tempfile.mkdtemp(prefix=".draft-", dir=folder))
    try:
        core.write_json(temporary / "plan.json", plan)
        core.atomic_write(temporary / "plan.md", document)
        os.rename(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return {"status": "awaiting_approval", "manifest_path": str(destination / "plan.json"),
            "document_path": str(destination / "plan.md"),
            "plan_sha256": validated["plan_sha256"], "document_sha256": core.digest_bytes(document),
            "package_order": validated["package_order"]}
