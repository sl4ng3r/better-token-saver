import json
from pathlib import Path
import subprocess
import sys
import posixpath
import re

from tests.support import RepositoryTest


PLUGIN = Path(__file__).resolve().parents[1]
CLI = PLUGIN / "scripts/bts.py"


class CLITests(RepositoryTest):
    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, str(CLI), "--repo", str(self.root), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_config_show_exposes_missing_roles_without_defaults(self):
        result = self.cli("config", "show", "--global-file", str(Path(self.temp.name) / "missing.json"))
        self.assertEqual(len(result["data"]["missing_roles"]), 3)

    def test_errors_are_json_and_do_not_contain_tracebacks(self):
        result = self.cli("run", "status", "--run", "../bad", success=False)
        self.assertFalse(result["ok"])
        self.assertNotIn("Traceback", result["error"])

    def test_invalid_json_and_arguments_are_reported_as_json(self):
        path = Path(self.temp.name) / "broken.json"
        path.write_text('{"schema_version": NaN}')
        self.cli("plan", "validate", "--file", str(path), success=False)
        self.cli("does-not-exist", success=False)

    def test_approved_run_start_and_compact_status(self):
        plan = self.write_json("plan.json", self.plan())
        config = self.write_json("config.json", self.config)
        self.cli("run", "start", "--plan", str(plan), "--config-file", str(config), success=False)
        start = self.cli("run", "start", "--plan", str(plan), "--config-file", str(config), "--approved")
        result = self.cli("run", "status", "--run", start["data"]["id"])
        self.assertEqual(result["data"]["ready_packages"], ["P1"])
        self.assertNotIn("baseline_entries", result["data"])


class PackagingTests(RepositoryTest):
    def test_desktop_upload_includes_both_required_publisher_fields(self):
        from scripts.build_release import build_release
        import zipfile
        archive_path = Path(self.temp.name) / "publisher.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            manifest = json.loads(archive.read(".codex-plugin/plugin.json"))
        self.assertTrue(manifest.get("author", {}).get("name", "").strip(), "author.name is required for archive upload")
        self.assertTrue(manifest["interface"].get("developerName", "").strip(), "interface.developerName is required for archive upload")

    def test_invalid_required_upload_metadata_cannot_replace_release(self):
        from scripts.build_release import build_release
        from copy import deepcopy
        source = json.loads((PLUGIN / "plugin.json").read_text())
        source["author"] = {"name": "BTS Test"}
        source["extensions"]["com.openai"]["interface"]["developerName"] = "BTS Test"
        fixture = Path(self.temp.name) / "source"
        (fixture / "scripts").mkdir(parents=True)
        (fixture / "scripts/bts.py").write_text("# Test fixture; not executed.\n")
        archive_path = Path(self.temp.name) / "previous.zip"
        for field, value in (("author.name", None), ("interface.developerName", " \t"),
                             ("interface.displayName", ""), ("interface.shortDescription", "x" * 31),
                             ("interface.longDescription", False), ("interface.category", "Unknown"),
                             ("version", "1"), ("name", "bad name"), ("description", "")):
            manifest = deepcopy(source)
            if field.startswith("interface."):
                manifest["extensions"]["com.openai"]["interface"][field.split(".")[1]] = value
            elif field == "author.name":
                manifest["author"]["name"] = value
            else:
                manifest[field] = value
            (fixture / "plugin.json").write_text(json.dumps(manifest))
            archive_path.write_bytes(b"previous release stays intact")
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, re.escape(field)):
                build_release(fixture, archive_path)
            self.assertEqual(archive_path.read_bytes(), b"previous release stays intact")

    def test_desktop_upload_has_exactly_one_plugin_at_archive_root(self):
        from scripts.build_release import build_release
        import zipfile
        archive_path = Path(self.temp.name) / "desktop.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            names = set(archive.namelist())
            self.assertIn(".codex-plugin/plugin.json", names)
            self.assertEqual({name for name in names if name.endswith("plugin.json")}, {".codex-plugin/plugin.json"})
            self.assertFalse(any(name.endswith("marketplace.json") for name in names))
            for skill in ("bts-plan", "bts-configure", "bts-status", "bts-resume"):
                self.assertIn(f"skills/{skill}/SKILL.md", names)

    def test_desktop_upload_declares_local_execution_and_preserves_identity(self):
        from scripts.build_release import build_release
        import zipfile
        archive_path = Path(self.temp.name) / "desktop.zip"
        build_release(PLUGIN, archive_path)
        source = json.loads((PLUGIN / "plugin.json").read_text())
        with zipfile.ZipFile(archive_path) as archive:
            name = next(name for name in archive.namelist() if name.endswith(".codex-plugin/plugin.json"))
            installed_manifest = json.loads(archive.read(name))
        self.assertIs(installed_manifest.get("requires_local_executor"), True)
        self.assertEqual(installed_manifest["name"], source["name"])
        self.assertEqual(installed_manifest["version"], source["version"])
        self.assertEqual(installed_manifest["skills"], "./skills/")

    def test_uploaded_layout_runs_helper_without_marketplace_or_repository(self):
        from scripts.build_release import build_release
        import zipfile
        archive_path = Path(self.temp.name) / "desktop.zip"
        build_release(PLUGIN, archive_path)
        unpacked = Path(self.temp.name) / "unpacked"
        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(unpacked)
        result = subprocess.run([sys.executable, str(unpacked / "scripts/bts.py"), "--version"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), json.loads((PLUGIN / "plugin.json").read_text())["version"])

    def test_portable_manifest_has_four_explicit_skills_and_no_hooks(self):
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "better-token-saver")
        self.assertTrue(manifest["$schema"].endswith("/plugin.schema.json"))
        self.assertFalse(manifest.get("extensions", {}).get("com.openai", {}).get("hooks"))
        for name in ("bts-plan", "bts-configure", "bts-status", "bts-resume"):
            self.assertTrue((PLUGIN / "skills" / name / "SKILL.md").is_file())
            metadata = (PLUGIN / "skills" / name / "agents/openai.yaml").read_text()
            self.assertIn("allow_implicit_invocation: false", metadata)

    def test_distribution_build_is_repeatable_and_contains_only_runtime_files(self):
        from scripts.build_release import build_release
        first = Path(self.temp.name) / "first.zip"
        second = Path(self.temp.name) / "second.zip"
        build_release(PLUGIN, first)
        build_release(PLUGIN, second)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        import zipfile
        with zipfile.ZipFile(first) as archive:
            names = archive.namelist()
        self.assertTrue(any(path.endswith("plugin.json") for path in names))
        self.assertFalse(any("__pycache__" in path or "/tests/" in path or "/.git/" in path for path in names))

    def test_packaged_markdown_relative_links_resolve(self):
        from scripts.build_release import build_release
        import zipfile
        archive_path = Path(self.temp.name) / "links.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            names = set(archive.namelist())
            for name in sorted(names):
                if not name.endswith(".md"):
                    continue
                for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", archive.read(name).decode()):
                    target = target.split("#", 1)[0]
                    if not target or ":" in target:
                        continue
                    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
                    self.assertIn(resolved, names, f"Broken packaged link in {name}: {target}")
