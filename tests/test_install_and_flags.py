#!/usr/bin/env python3
"""Unit tests for the installer's source guard and the helper script's shared project flag."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "skill-src" / "review" / "scripts" / "inspect_project.py"

spec = importlib.util.spec_from_file_location("install_skills", ROOT / "scripts" / "install_skills.py")
assert spec and spec.loader
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.source = self.tmp / "repo" / "skills" / "demo"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text("demo", encoding="utf-8")
        old_root, installer.ROOT = installer.ROOT, self.tmp / "repo"
        self.addCleanup(setattr, installer, "ROOT", old_root)

    def test_refuses_to_replace_its_own_source(self) -> None:
        for link in (False, True):
            with self.assertRaises(SystemExit):
                installer.install_into(self.source.parent, {"demo": self.source}, link=link, dry_run=False)
            self.assertEqual((self.source / "SKILL.md").read_text(encoding="utf-8"), "demo")

    def test_switching_from_link_to_copy_keeps_the_source(self) -> None:
        dest = self.tmp / "harness"
        installer.install_into(dest, {"demo": self.source}, link=True, dry_run=False)
        self.assertTrue((dest / "demo").is_symlink())
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        self.assertFalse((dest / "demo").is_symlink())
        self.assertTrue((self.source / "SKILL.md").is_file())


class HelperFlagTests(unittest.TestCase):
    def test_every_subcommand_accepts_the_same_project_flags(self) -> None:
        for sub in ("workspace", "index", "digest"):
            text = subprocess.run(
                [sys.executable, str(HELPER), sub, "--help"], capture_output=True, text=True, check=True
            ).stdout
            for flag in ("--repo", "--workspace", "--cwd"):
                self.assertIn(flag, text, f"{sub} {flag}")

    def test_generated_skills_allow_model_invocation_with_readonly_reviews(self) -> None:
        for name in (
            "clear-eyed-reading",
            "clear-eyed-deep-reading",
            "clear-eyed-review",
            "clear-eyed-deep-review",
        ):
            skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            openai_yaml = (ROOT / "skills" / name / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertNotIn("disable-model-invocation:", skill_md, name)
            self.assertIn("allow_implicit_invocation: true", openai_yaml, name)
            if "review" in name:
                self.assertIn("disallowed-tools: Edit Write NotebookEdit", skill_md, name)
            else:
                self.assertNotIn("disallowed-tools:", skill_md, name)


if __name__ == "__main__":
    unittest.main()
