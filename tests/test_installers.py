"""Regression tests for the copy-only skills installers.

The important invariant is that a second install must not leave old skill
folders (with their own SKILL.md) inside the DSH skills root: DSH scans that
root for skills, so a backup stored there could be discovered as a duplicate.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SKILL_COUNT = 14


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _run(command: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


def _assert_two_installs(test: unittest.TestCase, command: list[str], env: dict[str, str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        destination = base / "skills"
        command = command + ["--destination", destination.as_posix()]

        first = _run(command, env)
        test.assertEqual(first.returncode, 0, msg=(first.stdout + "\n" + first.stderr)[-4000:])
        root_entries = sorted(p.name for p in destination.iterdir() if p.is_dir())
        test.assertEqual(len(root_entries), EXPECTED_SKILL_COUNT, msg=root_entries)
        test.assertFalse(any(".bak-" in name for name in root_entries), msg=root_entries)

        second = _run(command, env)
        test.assertEqual(second.returncode, 0, msg=(second.stdout + "\n" + second.stderr)[-4000:])
        root_entries = sorted(p.name for p in destination.iterdir() if p.is_dir())
        test.assertEqual(len(root_entries), EXPECTED_SKILL_COUNT, msg=root_entries)
        test.assertFalse(any(".bak-" in name for name in root_entries), msg=root_entries)

        backup_runs = sorted((base / "skill-backups").glob("*"))
        test.assertEqual(len(backup_runs), 1, msg=backup_runs)
        backups = [p for p in backup_runs[0].iterdir() if p.is_dir()]
        test.assertEqual(len(backups), EXPECTED_SKILL_COUNT, msg=[p.name for p in backups])
        test.assertTrue(all(".bak-" in p.name for p in backups))
        test.assertTrue(all((p / "SKILL.md").is_file() for p in backups))

        # A fresh install is still visible under its original skill name.
        installed_skill = destination / "mechanical-cad-engineering" / "SKILL.md"
        test.assertTrue(installed_skill.is_file())
        text = installed_skill.read_text(encoding="utf-8")
        test.assertIn("mechanical-cad-engineering", text)


@unittest.skipUnless(os.name == "nt", "PowerShell installer is Windows-only")
class PowerShellInstallerTests(unittest.TestCase):
    def test_reinstall_keeps_backups_outside_skills_root(self) -> None:
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if not powershell:
            self.skipTest("Windows PowerShell not found")
        command = [
            powershell,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "scripts" / "install.ps1"),
            "-SkillsOnly",
            "-Python",
            sys.executable,
        ]
        _assert_two_installs(self, command, _env())


class BashInstallerTests(unittest.TestCase):
    def test_reinstall_keeps_backups_outside_skills_root(self) -> None:
        bash = shutil.which("bash")
        if os.name == "nt":
            # On Windows prefer Git for Windows (MSYS) bash. A PATH lookup can
            # find WSL's /bin/bash, which cannot see Windows temp paths or run
            # this test's Windows Python executable.
            git = shutil.which("git")
            bash = None
            if git:
                git_root = Path(git).resolve().parent.parent
                for rel in ("bin/bash.exe", "usr/bin/bash.exe"):
                    candidate = git_root / rel
                    if candidate.is_file():
                        bash = str(candidate)
                        break
        if not bash:
            self.skipTest("Git Bash / bash not found")
        # MSYS/Git Bash accepts drive-letter paths with forward slashes.
        python_for_bash = Path(sys.executable).as_posix()
        command = [
            bash,
            (ROOT / "scripts" / "install.sh").as_posix(),
            "--skills-only",
            "--python",
            python_for_bash,
        ]
        _assert_two_installs(self, command, _env())


if __name__ == "__main__":
    unittest.main()
