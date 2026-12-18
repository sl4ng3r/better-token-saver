import json
from pathlib import Path
import re
from unittest.mock import patch

from bts import core
from tests.support import RepositoryTest, git


class PlanArtifactTests(RepositoryTest):
    def save(self, plan=None, notes="Verified callers; all material decisions resolved."):
        from bts.planning import save_plan
        return save_plan(self.root, self.plan() if plan is None else plan, notes)

    def test_saves_complete_linkable_plan_without_run_or_git_changes(self):
        (self.root / "other.py").write_text("VALUE = 3\n")
        git(self.root, "add", "other.py")
        (self.root / "scratch.txt").write_text("existing untracked work")
        status = git(self.root, "status", "--porcelain")
        index = git(self.root, "write-tree")
        plan = self.plan()
        result = self.save(plan)
        self.assertEqual(result["status"], "awaiting_approval")
        manifest = Path(result["manifest_path"])
        document = Path(result["document_path"])
        self.assertTrue(manifest.is_absolute() and document.is_absolute())
        self.assertTrue(manifest.is_relative_to(self.root.resolve() / ".bts/plans"))
        self.assertEqual(json.loads(manifest.read_text()), plan)
        self.assertEqual(result["plan_sha256"], core.validate_plan(self.root, plan)["plan_sha256"])
        self.assertEqual(result["document_sha256"], core.digest_bytes(document.read_bytes()))
        content = document.read_text()
        self.assertIn("Verified callers; all material decisions resolved.", content)
        for field in plan:
            if field != "packages":
                self.assertIn(field, content)
        for field in plan["packages"][0]:
            self.assertIn(field, content)
        self.assertIn(plan["packages"][0]["references"][0]["sha256"], content)
        self.assertIn("plan.json", content)
        blocks = re.findall(r"^(`{3,})json\n(.*?)\n\1$", content, re.MULTILINE | re.DOTALL)
        # Every technical value must survive the Markdown rendering unchanged,
        # including structured commands, references and nested test contracts.
        expected = [value for key, value in plan.items() if key != "packages"]
        expected.extend(value for package in plan["packages"] for value in package.values())
        self.assertEqual([json.loads(body) for _, body in blocks], expected)
        self.assertFalse((self.root / core.RUNTIME).exists())
        self.assertEqual(git(self.root, "status", "--porcelain"), status)
        self.assertEqual(git(self.root, "write-tree"), index)
        self.assertEqual(core.head(self.root), self.revision)
        self.assertFalse(any(path.startswith(".bts/plans/") for path in core.snapshot(self.root).entries))

    def test_revisions_keep_previous_documents_and_manifests(self):
        first = self.save()
        original = Path(first["document_path"]).read_bytes()
        plan = self.plan()
        plan["packages"][0]["implementation_steps"].append("Check the boundary case explicitly")
        second = self.save(plan)
        self.assertNotEqual(first["document_path"], second["document_path"])
        self.assertNotEqual(first["plan_sha256"], second["plan_sha256"])
        self.assertEqual(Path(first["document_path"]).read_bytes(), original)

    def test_invalid_or_stale_plan_and_empty_notes_write_no_artifacts(self):
        for kind in ("invalid", "stale", "empty-notes"):
            plan = self.plan()
            if kind == "invalid":
                plan["packages"][0]["depends_on"] = ["missing"]
            elif kind == "stale":
                plan["packages"][0]["references"][0]["sha256"] = "0" * 64
            with self.subTest(kind=kind), self.assertRaises(core.BTSError):
                self.save(plan, notes="" if kind == "empty-notes" else "Investigation complete")
            self.assertFalse((self.root / ".bts/plans").exists())

    def test_symlink_storage_and_ignore_file_are_rejected(self):
        for part in (".bts", ".bts/plans", ".bts/plans/.gitignore"):
            target = Path(self.temp.name) / "outside"
            target.mkdir(exist_ok=True)
            link = self.root / part
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target, target_is_directory=True)
            with self.subTest(part=part), self.assertRaises(core.BTSError):
                self.save()
            self.assertEqual(list(target.iterdir()), [])
            link.unlink()

    def test_tracked_storage_is_rejected_without_overwriting_user_files(self):
        folder = self.root / ".bts/plans"
        folder.mkdir(parents=True)
        user_file = folder / "user.md"
        user_file.write_text("Keep this")
        git(self.root, "add", str(user_file))
        with self.assertRaises(core.BTSError):
            self.save()
        self.assertEqual(user_file.read_text(), "Keep this")
        self.assertEqual(list(folder.iterdir()), [user_file])

    def test_write_failure_does_not_publish_partial_plan(self):
        original_write = core.atomic_write

        def fail_document(path, data):
            if Path(path).name == "plan.md":
                raise OSError("disk full")
            return original_write(path, data)

        with patch("bts.planning.core.atomic_write", side_effect=fail_document):
            with self.assertRaises(OSError):
                self.save()
        folder = self.root / ".bts/plans"
        self.assertFalse(any(path.is_dir() for path in folder.glob("*")))

    def test_existing_ignore_rules_are_preserved_and_must_hide_the_artifacts(self):
        folder = self.root / ".bts/plans"
        folder.mkdir(parents=True)
        ignore = folder / ".gitignore"
        ignore.write_text("# User rules\n*.tmp\n")
        with self.assertRaises(core.BTSError):
            self.save()
        self.assertEqual(ignore.read_text(), "# User rules\n*.tmp\n")
        self.assertEqual(list(folder.iterdir()), [ignore])

    def test_plan_storage_is_reserved_from_package_writes(self):
        plan = self.plan()
        plan["packages"][0]["write_paths"].append(".bts/plans/previous/plan.md")
        with self.assertRaises(core.BTSError):
            core.validate_plan(self.root, plan)

    def test_embedded_markdown_fences_do_not_truncate_technical_content(self):
        plan = self.plan()
        plan["packages"][0]["implementation_steps"] = ["Use literal ``` and ```` fences when parsing"]
        result = self.save(plan)
        content = Path(result["document_path"]).read_text()
        self.assertIn("Use literal ``` and ```` fences when parsing", content)
        self.assertIn("`````json", content)
