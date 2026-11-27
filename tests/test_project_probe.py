"""Exercise project discovery with real workspace and Git boundaries."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROBE = Path(__file__).resolve().parents[1] / "cs-onboard/scripts/probe-project.py"


class ProjectProbeTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name).resolve()
        self.git_env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(self.workspace.parent)}

    def create_project(self, name, *, onboarded=True):
        root = self.workspace / name
        root.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True, env=self.git_env)
        if onboarded:
            (root / ".codestable").mkdir()
            (root / ".codestable/attention.md").write_text("# Project attention\n", encoding="utf-8")
        return root

    def probe(self, *arguments, cwd=None):
        result = subprocess.run(
            [sys.executable, str(PROBE), "--cwd", str(cwd or self.workspace), *arguments],
            check=True, capture_output=True, text=True, env=self.git_env,
        )
        return json.loads(result.stdout)

    def test_named_child_is_detected_from_workspace(self):
        root = self.create_project("shop")
        self.create_project("another-project", onboarded=False)
        self.assertEqual({"state": "ready", "project_root": str(root)}, self.probe("--project", "shop"))
        self.assertFalse((self.workspace / ".codestable").exists())

    def test_named_nested_git_repo_wins_over_the_enclosing_git_repo(self):
        parent = self.create_project("parent")
        root = self.create_project("parent/shop")
        self.assertEqual({"state": "ready", "project_root": str(root)}, self.probe("--project", "shop", cwd=parent))

    def test_explicit_root_does_not_fall_back_to_current_git_repo(self):
        unrelated = self.create_project("unrelated")
        root = self.create_project("shop project", onboarded=False)
        self.assertEqual(
            {"state": "not_onboarded", "project_root": str(root)},
            self.probe("--project-root", str(root), cwd=unrelated),
        )
        self.assertEqual("unresolved", self.probe("--project-root", "missing", cwd=unrelated)["state"])
        self.assertEqual("unresolved", self.probe("--project", "missing", cwd=unrelated)["state"])

    def test_git_root_is_used_from_a_project_subdirectory(self):
        root = self.create_project("shop")
        module = root / "src/imports"
        module.mkdir(parents=True)
        self.assertEqual({"state": "ready", "project_root": str(root)}, self.probe(cwd=module))

    def test_workspace_without_a_target_is_not_an_unonboarded_project(self):
        self.create_project("shop")
        self.assertEqual({"state": "unresolved", "reason": "no_project_root"}, self.probe())

    def test_same_name_matches_fail_closed(self):
        first = self.create_project("shop")
        second = self.create_project("shop/shop")
        self.assertEqual(
            {"state": "unresolved", "reason": "ambiguous_project", "candidates": [str(first), str(second)]},
            self.probe("--project", "shop", cwd=first),
        )

    def test_missing_attention_means_incomplete_not_unonboarded(self):
        root = self.create_project("shop", onboarded=False)
        (root / ".codestable").mkdir()
        self.assertEqual(
            {"state": "incomplete", "project_root": str(root), "reason": "missing_or_invalid_attention"},
            self.probe("--project", "shop"),
        )

    def test_explicit_non_git_project_can_be_onboarded(self):
        root = self.workspace / "plain-project"
        root.mkdir()
        self.assertEqual(
            {"state": "not_onboarded", "project_root": str(root)},
            self.probe("--project-root", root.name),
        )
