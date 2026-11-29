from copy import deepcopy
import json
import os
from pathlib import Path
from unittest.mock import patch

from tests.support import RepositoryTest
from bts.core import BTSError, resolve_config, save_config, validate_plan


class ConfigurationTests(RepositoryTest):
    def test_project_overrides_one_role_without_losing_other_values(self):
        global_path = self.write_json("global.json", self.config)
        directory = self.root / ".bts"
        directory.mkdir()
        (directory / "config.json").write_text(json.dumps({"schema_version": 1, "models": {"implementer": {"model": "project-worker"}}}))
        result = resolve_config(self.root, global_path)
        self.assertEqual(result["effective"]["models"]["implementer"]["model"], "project-worker")
        self.assertEqual(result["effective"]["models"]["reviewer"]["model"], "test-reviewer")
        self.assertEqual(result["sources"]["models.implementer.model"], "project")

    def test_invalid_config_does_not_replace_previous_file(self):
        path = self.write_json("global.json", self.config)
        original = path.read_bytes()
        with self.assertRaises(BTSError):
            save_config(path, {"schema_version": 1, "max_parallel_agents": True})
        self.assertEqual(path.read_bytes(), original)

    def test_unknown_keys_and_blank_model_rejected(self):
        for change in ({"surprise": 1}, {"models": {"planner": {"model": " "}}}, {"models": {"worker": {"model": "x"}}}):
            with self.subTest(change=change), self.assertRaises(BTSError):
                save_config(Path(self.temp.name) / "settings.json", {"schema_version": 1, **change})

    def test_missing_configuration_is_visible_and_cannot_start(self):
        result = resolve_config(self.root, Path(self.temp.name) / "missing.json")
        self.assertEqual(set(result["missing_roles"]), {"planner", "implementer", "reviewer"})
        from bts.core import start_run
        with self.assertRaises(BTSError):
            start_run(self.root, self.plan(), result["effective"], approved=True)


class PlanTests(RepositoryTest):
    def test_valid_plan(self):
        self.assertEqual(validate_plan(self.root, self.plan())["package_order"], ["P1"])

    def test_changed_reference_excerpt_and_revision_rejected(self):
        for field, value in (("sha256", "0" * 64), ("excerpt", "this does not exist")):
            plan = self.plan()
            plan["packages"][0]["references"][0][field] = value
            with self.subTest(field=field), self.assertRaises(BTSError):
                validate_plan(self.root, plan)
        plan = self.plan()
        plan["base_revision"] = "0" * 40
        with self.assertRaises(BTSError):
            validate_plan(self.root, plan)

    def test_test_paths_must_be_declared_write_paths(self):
        plan = self.plan()
        plan["packages"][0]["test_paths"] = ["unplanned.py"]
        with self.assertRaises(BTSError):
            validate_plan(self.root, plan)

    def test_escape_paths_and_bts_internal_paths_rejected(self):
        for path in ("../secret", "/etc/passwd", ".git/config", ".bts/runs/x", "a/../../escape", "a\\b"):
            plan = self.plan()
            plan["packages"][0]["write_paths"].append(path)
            with self.subTest(path=path), self.assertRaises(BTSError):
                validate_plan(self.root, plan)

    def test_symlink_parent_cannot_escape_repository(self):
        (self.root / "escape").symlink_to(self.temp.name, target_is_directory=True)
        plan = self.plan()
        plan["packages"][0]["write_paths"].append("escape/elsewhere")
        with self.assertRaises(BTSError):
            validate_plan(self.root, plan)

    def test_cycles_unknown_dependencies_and_duplicate_ids_rejected(self):
        for case in ("cycle", "unknown", "duplicate"):
            plan = self.plan()
            other = deepcopy(plan["packages"][0])
            other["id"] = "P2"
            plan["packages"].append(other)
            if case == "cycle":
                plan["packages"][0]["depends_on"] = ["P2"]
                other["depends_on"] = ["P1"]
            elif case == "unknown":
                other["depends_on"] = ["missing"]
            else:
                other["id"] = "P1"
            with self.subTest(case=case), self.assertRaises(BTSError):
                validate_plan(self.root, plan)

    def test_overlapping_packages_need_explicit_order(self):
        plan = self.plan()
        other = deepcopy(plan["packages"][0])
        other["id"] = "P2"
        plan["packages"].append(other)
        with self.assertRaises(BTSError):
            validate_plan(self.root, plan)
        other["depends_on"] = ["P1"]
        self.assertEqual(validate_plan(self.root, plan)["package_order"], ["P1", "P2"])

    def test_no_shell_command_strings_and_invalid_test_paths(self):
        plan = self.plan()
        plan["packages"][0]["tests"][0]["argv"] = "python3 -m unittest; false"
        with self.assertRaises(BTSError):
            validate_plan(self.root, plan)

    def test_missing_dependencies_directory_targets_and_absolute_shell_rejected(self):
        for variant in ("missing-dependencies", "directory-target", "shell"):
            plan = self.plan()
            if variant == "missing-dependencies":
                del plan["packages"][0]["depends_on"]
            elif variant == "directory-target":
                (self.root / "existing-directory").mkdir(exist_ok=True)
                plan["packages"][0]["write_paths"].append("existing-directory")
            else:
                plan["packages"][0]["tests"][0]["argv"] = ["/bin/sh", "-c", "exit 0"]
            with self.subTest(variant=variant), self.assertRaises(BTSError):
                validate_plan(self.root, plan)
