"""Regression tests for the bundled calculation scripts.

These are deterministic screening calculators. The tests check input validation,
honest status metadata, JSON/UTF-8 output and a few known-value smoke results.
They do not run commercial CAD software or certify a design.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_script(relative_path, *args, cwd=None, env_extra=None):
    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "MPLBACKEND": "Agg",
    })
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(ROOT / relative_path), *map(str, args)],
        cwd=cwd or ROOT, env=env, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=120,
    )


class MechanicalSizingTests(unittest.TestCase):
    SCRIPT = "skills/machine-element-sizing/scripts/me_sizing.py"

    def test_bolt_screening_pass_has_audit_metadata(self):
        p = run_script(self.SCRIPT, "bolt", "--load", "24000", "--n-bolts", "4",
                       "--fatigue", "--target", "1.5")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out["status"], "SCREENING_PASS")
        self.assertEqual(out["design_code"], "screening")
        self.assertTrue(out["checks"])
        for check in out["checks"]:
            self.assertEqual(check["status"], "PASS")
            self.assertGreaterEqual(check["value"], check["target"])
        for key in ("method", "material_basis", "evidence_maturity",
                    "limitations", "applicable_project_codes"):
            self.assertIn(key, out)
        self.assertTrue(out["limitations"])
        self.assertIn("not a gb/t", out["limitations"].lower())

    def test_bolt_unadopted_project_standard_is_not_verified(self):
        p = run_script(self.SCRIPT, "bolt", "--load", "24000", "--n-bolts", "4",
                       "--project-code", "GB/T")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertTrue(out["status"].startswith("NOT VERIFIED"))
        self.assertNotEqual(out["status"], "SCREENING_PASS")
        self.assertIn("GB/T", out["limitations"])

    def test_bolt_rejects_nonpositive_load(self):
        p = run_script(self.SCRIPT, "bolt", "--load", "0", "--n-bolts", "4")
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(p.stdout.strip())

    def test_weld_accepts_only_screening_or_marks_not_verified(self):
        common = ("weld", "--F", "50000", "--h", "6", "--L", "100",
                  "--electrode", "E70", "--target", "2.0")
        p = run_script(self.SCRIPT, *common)
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertTrue(out["status"].startswith("SCREENING_"))
        self.assertIn("limitations", out)
        p2 = run_script(self.SCRIPT, *common, "--project-code", "GB/T")
        self.assertEqual(p2.returncode, 0, p2.stderr)
        out2 = json.loads(p2.stdout)
        self.assertTrue(out2["status"].startswith("NOT VERIFIED"))

    def test_gear_tooth_count_bounds_and_normal_case(self):
        common = ("gear", "--module", "2", "--F", "20", "--T", "50000",
                  "--rpm", "1000", "--Sy", "300")
        for bad_n in ("11", "401"):
            p = run_script(self.SCRIPT, *common, "--N", bad_n)
            self.assertNotEqual(p.returncode, 0, f"N={bad_n} must be rejected")
        p = run_script(self.SCRIPT, *common, "--N", "20")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertAlmostEqual(out["values"]["pitch_dia_mm"], 40.0)
        self.assertEqual(out["status"], "SCREENING_FAIL")
        self.assertEqual(out["checks"][0]["status"], "FAIL")
        self.assertTrue(out["method"].startswith("Lewis"))
        self.assertIn("limitations", out)


class ToleranceStackupTests(unittest.TestCase):
    SCRIPT = "skills/tolerance-stackup/scripts/stackup.py"

    def _write_chain(self, directory, text):
        path = Path(directory) / "chain.csv"
        path.write_text(text, encoding="utf-8")
        return path

    def test_worst_case_rss_monte_carlo_and_artifacts(self):
        with tempfile.TemporaryDirectory(prefix="mech-stackup-") as td:
            csv = self._write_chain(td, (
                "name,nominal,plus,minus,direction,dist,cpk\n"
                "A,10,0.05,0.05,1,normal,1.33\n"
                "B,-5,0.04,0.04,-1,normal,1.33\n"
            ))
            out_prefix = Path(td) / "nested" / "res"
            p = run_script(self.SCRIPT, csv, "--lsl", "14.8", "--usl", "15.2",
                           "--n", "2000", "--out", out_prefix)
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out["status"], "SCREENING_ONLY")
            self.assertEqual(out["design_code"], "screening")
            self.assertTrue(out["method"])
            self.assertTrue(out["limitations"])
            self.assertAlmostEqual(out["worst_case"]["min"], 14.91, places=9)
            self.assertAlmostEqual(out["worst_case"]["max"], 15.09, places=9)
            self.assertGreater(out["rss"]["half_range"], 0)
            self.assertLess(out["rss"]["half_range"], out["worst_case"]["half_range"])
            self.assertEqual(out["monte_carlo"]["n"], 2000)
            self.assertTrue(out["spec"]["worst_case_ok"])
            self.assertTrue(out["spec"]["rss_ok"])
            self.assertTrue(out_prefix.with_suffix(".json").is_file())
            self.assertTrue(Path(str(out_prefix) + "_contrib.png").is_file())
            self.assertTrue(Path(str(out_prefix) + "_hist.png").is_file())

    def test_invalid_tolerance_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="mech-stackup-bad-") as td:
            csv = self._write_chain(td, (
                "name,nominal,plus,minus,direction\n"
                "A,10,-0.05,0.05,1\n"
            ))
            p = run_script(self.SCRIPT, csv, "--lsl", "0", "--usl", "1", "--out", "x")
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(p.stdout.strip())


class MaterialSelectionTests(unittest.TestCase):
    SCRIPT = "skills/material-selection/scripts/rank_materials.py"

    def test_stiff_beam_ranking_and_chart(self):
        with tempfile.TemporaryDirectory(prefix="mech-materials-") as td:
            prefix = Path(td) / "out" / "sel"
            p = run_script(self.SCRIPT, "--index", "stiff-beam", "--top", "3",
                           "--out", prefix)
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out["status"], "SCREENING_ONLY")
            self.assertEqual(out["design_code"], "screening")
            self.assertEqual(len(out["ranked"]), 3)
            self.assertTrue(out["method"])
            self.assertTrue(out["limitations"])
            self.assertTrue(prefix.with_suffix(".json").is_file())
            self.assertTrue(Path(str(prefix) + "_chart.png").is_file())

    def test_anisotropic_zero_alpha_is_explicitly_rejected(self):
        with tempfile.TemporaryDirectory(prefix="mech-materials-") as td:
            p = run_script(self.SCRIPT, "--index", "thermal-stability", "--out", str(Path(td) / "sel"))
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out["status"], "SCREENING_ONLY")
            self.assertTrue(out["ranked"])
            rejected = {row["name"]: row["reasons"] for row in out["rejected"]}
            self.assertIn("CFRP UD (fiber dir)", rejected)
            self.assertTrue(any("alpha <= 0" in reason for reason in rejected["CFRP UD (fiber dir)"]))

    def test_empty_feasible_set_is_reported_not_crashed(self):
        with tempfile.TemporaryDirectory(prefix="mech-materials-") as td:
            p = run_script(self.SCRIPT, "--index", "stiff-beam", "--Tmin", "99999", "--out", str(Path(td) / "sel"))
            self.assertEqual(p.returncode, 0, p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out["ranked"], [])
            self.assertTrue(out["rejected"])

    def test_invalid_top_is_rejected(self):
        p = run_script(self.SCRIPT, "--index", "stiff-beam", "--top", "0")
        self.assertNotEqual(p.returncode, 0)


class ThermalFluidsTests(unittest.TestCase):
    SCRIPT = "skills/thermal-fluids-calc/scripts/thermo_fluids.py"

    def test_heat_exchanger_rating_metadata_and_checks(self):
        p = run_script(self.SCRIPT, "hx", "--mh", "2", "--cph", "4180",
                       "--mc", "3", "--cpc", "4180", "--Thi", "90", "--Tci", "20",
                       "--UA", "3000")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out["status"], "SCREENING_ONLY")
        self.assertEqual(out["design_code"], "screening")
        self.assertTrue(out["limitations"])
        self.assertEqual(out["checks"][0], {"check": "no temperature cross", "status": "PASS"})
        self.assertEqual(out["checks"][1]["status"], "PASS")
        self.assertGreater(out["values"]["effectiveness"], 0)
        self.assertLess(out["values"]["effectiveness"], 1)

    def test_temperature_crossing_is_rejected(self):
        p = run_script(self.SCRIPT, "hx", "--mh", "2", "--cph", "4180",
                       "--mc", "3", "--cpc", "4180", "--Thi", "20", "--Tci", "90",
                       "--UA", "3000")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Thi must be > Tci", p.stderr)
        self.assertFalse(p.stdout.strip())

    def test_pipe_darcy_weisbach_screening(self):
        p = run_script(self.SCRIPT, "pipe", "--D", "0.05", "--L", "10", "--Q", "0.001")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout)
        self.assertTrue(out["status"].startswith("SCREENING_"))
        self.assertTrue(out["checks"])
        self.assertTrue(out["limitations"])
        self.assertIn("Re", out["values"])

    def test_invalid_pipe_geometry_is_rejected(self):
        p = run_script(self.SCRIPT, "pipe", "--D", "0", "--L", "10", "--Q", "0.001")
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(p.stdout.strip())


class CalcTemplateTests(unittest.TestCase):
    SCRIPT = "skills/engineering-calc-report/scripts/calc_template.py"

    def test_import_has_no_side_effects(self):
        with tempfile.TemporaryDirectory(prefix="mech-calc-import-") as td:
            code = (
                "import importlib.util, json, sys\n"
                "spec = importlib.util.spec_from_file_location('calc_template', sys.argv[1])\n"
                "mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)\n"
                "print(json.dumps({'steps': len(mod.steps), 'checks': len(mod.checks)}))\n"
            )
            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            p = subprocess.run([sys.executable, "-c", code, str(ROOT / self.SCRIPT)],
                               cwd=td, env=env, capture_output=True, text=True,
                               encoding="utf-8", timeout=60)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout), {"steps": 0, "checks": 0})
            self.assertEqual(list(Path(td).iterdir()), [])

    def test_cli_writes_utf8_json_and_markdown_even_on_gbk_console(self):
        with tempfile.TemporaryDirectory(prefix="mech-calc-") as td:
            out_dir = Path(td) / "report"
            # Simulate a Windows GBK pipe by clearing PYTHONUTF8 overrides.
            p = run_script(self.SCRIPT, "--out-dir", out_dir,
                           env_extra={"PYTHONIOENCODING": "gbk"})
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("mm²", p.stdout)
            data = json.loads((out_dir / "calc_steps.json").read_text(encoding="utf-8"))
            md = (out_dir / "calc_steps.md").read_text(encoding="utf-8")
            self.assertEqual(data["status"], "SCREENING_ONLY")
            self.assertEqual(data["design_code"], "screening")
            self.assertTrue(data["steps"])
            self.assertTrue(data["checks"])
            self.assertTrue(all(c["status"] == "PASS" for c in data["checks"]))
            self.assertTrue(data["limitations"])
            self.assertIn("mm²", json.dumps(data, ensure_ascii=False))
            self.assertIn("| Check | Applied | Allowable | FoS | MS | Status |", md)
            self.assertIn("PASS", md)


class FeaInputValidationTests(unittest.TestCase):
    SCRIPT = "skills/quick-fea/scripts/fea.py"

    def _run_bad(self, tmp, *extra):
        return run_script(self.SCRIPT, Path(tmp) / "missing.step", *extra)

    def test_invalid_elastic_modulus_rejected_before_meshing(self):
        with tempfile.TemporaryDirectory(prefix="mech-fea-") as td:
            p = self._run_bad(td, "--E", "-1", "--fix", "x[0] < 1",
                              "--load", "x[0] > 10", "--force", "0,0,-1000")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("--E must be finite and > 0", p.stderr)

    def test_invalid_poisson_ratio_rejected(self):
        with tempfile.TemporaryDirectory(prefix="mech-fea-") as td:
            p = self._run_bad(td, "--E", "205000", "--nu", "0.8", "--fix", "x[0] < 1",
                              "--load", "x[0] > 10", "--force", "0,0,-1000")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("--nu must be finite and in (-1, 0.5)", p.stderr)

    def test_malformed_force_rejected(self):
        with tempfile.TemporaryDirectory(prefix="mech-fea-") as td:
            p = self._run_bad(td, "--E", "205000", "--fix", "x[0] < 1",
                              "--load", "x[0] > 10", "--force", "0,0")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("--force must be Fx,Fy,Fz", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
