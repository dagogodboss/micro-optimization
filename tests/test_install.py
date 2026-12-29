import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class InstallTests(unittest.TestCase):
    def test_project_install_ships_everything_the_skill_references(self):
        with tempfile.TemporaryDirectory() as project:
            subprocess.run(
                [str(ROOT / "install.sh"), "--project", project],
                check=True, capture_output=True, text=True,
            )
            skill = Path(project) / ".claude/skills/micro-optimisation"
            for name in (
                "SKILL.md",
                "SOURCES.md",
                "scripts/rank_profile.py",
                "scripts/check_protected_files.py",
                "references/flame-graph-to-todo.md",
            ):
                self.assertTrue((skill / name).is_file(), name)

    def test_installing_into_the_source_repo_adds_nothing(self):
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp).resolve() / "repo"
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git"))
            before = sorted(copy.rglob("*"))
            subprocess.run(
                [str(copy / "install.sh"), "--project", str(copy), "--force"],
                check=True, capture_output=True, text=True,
            )
            self.assertEqual(sorted(copy.rglob("*")), before)


if __name__ == "__main__":
    unittest.main()
