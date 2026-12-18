import json
from pathlib import Path
import subprocess
import sys
import posixpath
import re

from tests.support import RepositoryTest


PLUGIN = Path(__file__).resolve().parents[1]
CLI = PLUGIN / "scripts/bts.py"
SKILLS = ("bts-plan", "bts-configure", "bts-status", "bts-resume", "bts-review")


class CLITests(RepositoryTest):
    def test_plan_save_returns_readable_artifact_and_validated_manifest_without_approval(self):
        plan = self.write_json("draft.json", self.plan())
        notes = Path(self.temp.name) / "investigation.md"
        notes.write_text("Scope and failure cases checked; no open material questions.")
        result = self.cli("plan", "save", "--file", str(plan), "--notes-file", str(notes))["data"]
        self.assertEqual(result["status"], "awaiting_approval")
        self.assertTrue(Path(result["document_path"]).is_file())
        validated = self.cli("plan", "validate", "--file", result["manifest_path"])["data"]
        self.assertEqual(validated["plan_sha256"], result["plan_sha256"])
        self.assertFalse((self.root / ".bts/runs").exists())
        config = self.write_json("config.json", self.config)
        args = ("run", "start", "--plan", result["manifest_path"], "--config-file", str(config))
        self.cli(*args, success=False)
        started = self.cli(*args, "--approved")["data"]
        self.assertEqual(started["plan_sha256"], result["plan_sha256"])
        self.assertEqual(started["status"], "running")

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

    def test_compact_review_context_keeps_log_evidence_without_inlining_it(self):
        from bts import core

        run, _, _ = self.submitted()
        package = core.open_review(self.root, run, "package", self.worktree("review"),
                                   "reviewer", "test-reviewer", "P1")
        core.finish_review(self.root, run, package["id"], self.review_file())
        core.integrate_package(self.root, run, "P1")
        core.verify_integration(self.root, run)
        overall = core.open_review(self.root, run, "overall", self.worktree("overall"),
                                   "overall-reviewer", "test-reviewer")

        for review, evidence_keys in [(package, ("test_evidence", "red_evidence")),
                                      (overall, ("test_evidence",))]:
            with self.subTest(kind=review["kind"]):
                args = ("run", "context", "--run", run, "--review", review["id"])
                full = self.cli(*args)["data"]
                compact = self.cli(*args, "--compact")["data"]
                folder = Path(compact.pop("run_directory"))
                for key in evidence_keys:
                    summary = compact[key]
                    original = full[key]
                    for kind, receipt in zip(summary["receipts"], original["receipts"], strict=True):
                        self.assertEqual(kind, {k: v for k, v in receipt.items() if k != "output_tail"})
                        self.assertIn(receipt["output_tail"], (folder / kind["log"]).read_text())
                    self.assertEqual(summary["digest"], original["digest"])
                    self.assertEqual(summary.get("passed"), original.get("passed"))
                    self.assertEqual(summary.get("expectation_met"), original.get("expectation_met"))
                    full[key] = summary
                self.assertEqual(compact, full)


class PackagingTests(RepositoryTest):
    def test_user_plan_requires_all_agreed_business_points_in_shipped_contracts(self):
        from scripts.build_release import build_release
        import zipfile

        archive_path = Path(self.temp.name) / "business-complete-plan.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            quality = archive.read("references/planning-quality.md").decode()
            skill = archive.read("skills/bts-plan/SKILL.md").decode()
            planner = archive.read("references/planner.md").decode()
        for requirement in (
            "Every agreed business point must be visible in the chat plan",
            "original request and all subsequent clarifications and user decisions",
            "business point → source/decision → package → chat-plan bullet → detailed acceptance/test",
            "Do not request approval while an agreed business point is missing",
            "Do not impose a sentence or bullet limit per package",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, quality)
        self.assertNotIn("one short entry per package", quality)
        self.assertIn("all agreed business points grouped by package", skill)
        self.assertIn("business-complete user plan grouped by package", planner)

    def test_application_review_contract_is_dispatched_and_packaged(self):
        from scripts.build_release import build_release
        import zipfile

        archive_path = Path(self.temp.name) / "application-review.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            skill = archive.read("skills/bts-review/SKILL.md").decode()
            self.assertIn("../../references/application-review.md", skill)
            self.assertIn("Select depth from the user's intent, not exact keywords", skill)
            self.assertIn("equivalent wording in any language", skill)
            self.assertIn("does not broaden an explicitly limited request", skill)
            contract = archive.read("references/application-review.md").decode()
        self.assertIn("whole application", skill)
        self.assertIn("not just the latest diff or earlier findings", skill)
        for requirement in (
            "## Map the application",
            "## Trace behavior across boundaries",
            "## Challenge failure and security paths",
            "## Verify evidence safely",
            "## Report coverage and limits",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, contract)

    def test_application_review_has_completion_and_read_only_limits(self):
        contract_path = PLUGIN / "references/application-review.md"
        self.assertTrue(contract_path.is_file(), "The application review contract must ship with BTS")
        contract = contract_path.read_text()
        for requirement in (
            "Do not stop after the first findings",
            "not reviewed", "not applicable", "statically inspected", "executed",
            "Do not edit source or tests", "production data",
            "same reviewer", "not a new review after implementation",
            "does not authorize fixes or automatic follow-up reviews",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, contract)

    def test_packaged_standalone_review_stops_before_followup_fixes(self):
        from scripts.build_release import build_release
        import zipfile

        archive_path = Path(self.temp.name) / "review-boundary.zip"
        build_release(PLUGIN, archive_path)
        with zipfile.ZipFile(archive_path) as archive:
            skill = archive.read("skills/bts-review/SKILL.md").decode()
            workflow = archive.read("references/workflow.md").decode()
        for document in (skill, workflow):
            with self.subTest(document="skill" if document == skill else "workflow"):
                self.assertIn("A standalone review ends with its report.", document)
                self.assertIn("A later request to fix its findings authorizes ordinary implementation and relevant tests", document)
                self.assertIn("does not authorize another BTS review", document)
                self.assertIn("Only start another standalone review when the user explicitly requests it", document)
                self.assertIn("Preserve this boundary in conversation summaries and handoffs", document)

    def test_full_plan_keeps_automatic_correction_reviews(self):
        workflow = (PLUGIN / "references/workflow.md").read_text()
        self.assertIn("Automatic correction reviews remain mandatory only within an approved package run started through `$bts-plan`", workflow)
        self.assertIn("including a matching `$bts-resume`", workflow)
        self.assertIn("Repeat integration tests and a fresh overall review after every aggregate code change.", workflow)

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
            for skill in SKILLS:
                self.assertIn(f"skills/{skill}/SKILL.md", names)
                self.assertIn(f"skills/{skill}/agents/openai.yaml", names)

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

    def test_portable_plugin_has_five_explicit_skills_and_no_hooks(self):
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertEqual(manifest["name"], "better-token-saver")
        self.assertTrue(manifest["$schema"].endswith("/plugin.schema.json"))
        self.assertFalse(manifest.get("extensions", {}).get("com.openai", {}).get("hooks"))
        for name in SKILLS:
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
