#!/usr/bin/env python3
"""Build a deterministic single-plugin ZIP for the Desktop archive uploader."""

import argparse
import json
from pathlib import Path
import re
import unicodedata
import zipfile


def _validate_upload_manifest(manifest):
    """Fail before replacing a release when required upload metadata is invalid.

    These local checks cover the documented metadata used by this package, not
    the remote uploader's skill scans, permissions, or publication review.
    https://developers.openai.com/plugins/deploy/submission-errors
    """
    def text(value, field, limit, *, multiline=False):
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            raise ValueError(f"{field} must be a nonempty string of at most {limit} characters")
        if any(unicodedata.category(char) in {"Cc", "Cf", "Zl", "Zp"}
               and not (multiline and char in "\n\r") for char in value):
            raise ValueError(f"{field} contains unsupported characters")

    text(manifest.get("name"), "name", 64)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", manifest["name"]):
        raise ValueError("name must use ASCII letters, digits, underscores or hyphens")
    text(manifest.get("version"), "version", 64)
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?", manifest["version"]):
        raise ValueError("version must be a semantic version")
    text(manifest.get("description"), "description", 1024, multiline=True)
    author = manifest.get("author")
    if not isinstance(author, dict):
        raise ValueError("author.name is required")
    text(author.get("name"), "author.name", 120)
    interface = manifest.get("interface")
    if not isinstance(interface, dict):
        raise ValueError("interface must be an object")
    for field, limit in (("displayName", 30), ("shortDescription", 30), ("longDescription", 4000), ("developerName", 80)):
        text(interface.get(field), f"interface.{field}", limit, multiline=field == "longDescription")
    categories = {"Productivity", "Creativity", "Developer Tools", "Business & Operations", "Data & Analytics",
                  "Communication", "Education & Research", "Security", "Finance", "Healthcare", "Travel", "Entertainment", "Other"}
    if "category" in interface and interface["category"] not in categories:
        raise ValueError("interface.category is not a supported category")
    capabilities = interface.get("capabilities", [])
    if not isinstance(capabilities, list) or len(capabilities) > 20:
        raise ValueError("interface.capabilities must contain at most 20 strings")
    for capability in capabilities:
        text(capability, "interface.capabilities", 120)
    prompts = interface.get("defaultPrompt", [])
    if isinstance(prompts, str):
        prompts = [prompts]
    if not isinstance(prompts, list) or len(prompts) > 3:
        raise ValueError("interface.defaultPrompt must contain at most three prompts")
    for prompt in prompts:
        text(prompt, "interface.defaultPrompt", 128)
    normalized = [unicodedata.normalize("NFC", " ".join(prompt.split())) for prompt in prompts]
    if len(normalized) != len(set(normalized)):
        raise ValueError("interface.defaultPrompt contains duplicates")


def build_release(root, destination):
    root, destination = Path(root), Path(destination)
    manifest = json.loads((root / "plugin.json").read_text())
    files = {root / name for name in ("README.md", "AGENTS.md", "VALIDATION.md") if (root / name).is_file()}
    for directory in ("skills", "references", "bts", "examples"):
        files.update(path for path in (root / directory).rglob("*") if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc")
    files.add(root / "scripts/bts.py")
    # The uploader receives one plugin, not a marketplace containing a plugin.
    # Generate the established Codex manifest from the canonical portable source
    # so upload packages have one identity declaration and no wrapping directory.
    desktop_manifest = {key: value for key, value in manifest.items() if key not in {"$schema", "extensions"}}
    desktop_manifest.update(manifest.get("extensions", {}).get("com.openai", {}))
    desktop_manifest["skills"] = "./skills/"
    _validate_upload_manifest(desktop_manifest)
    contents = {path.relative_to(root).as_posix(): path.read_bytes() for path in files}
    contents[".codex-plugin/plugin.json"] = (json.dumps(desktop_manifest, ensure_ascii=False, indent=2) + "\n").encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(contents.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    version = json.loads((root / "plugin.json").read_text())["version"]
    result = build_release(root, args.output or root / "dist" / f"better-token-saver-{version}.zip")
    print(result)
