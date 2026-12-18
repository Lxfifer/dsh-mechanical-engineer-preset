import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RepositoryIntegrityTests(unittest.TestCase):
    def test_validate_repo_passes(self):
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_repo.py")],
            cwd=ROOT, env=env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=60,
        )
        self.assertEqual(p.returncode, 0, p.stdout + "\n" + p.stderr)
        self.assertIn("0 error(s)", p.stdout)
        self.assertNotIn("[WARN]", p.stdout)

    def test_doctor_json_is_well_formed(self):
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        p = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "doctor.py"), "--json"],
            cwd=ROOT, env=env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=60,
        )
        import json
        data = json.loads(p.stdout)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(data["summary"]["FAIL"], 0)
        checks = {row["check"]: row for row in data["checks"]}
        self.assertEqual(checks["skills"]["level"], "PASS")
        self.assertEqual(checks["package.json"]["level"], "PASS")
        self.assertEqual(checks["cordis.patch.yml"]["level"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
