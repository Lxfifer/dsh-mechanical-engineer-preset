#!/usr/bin/env python3
"""Unit-checked calculation pattern. Copy, edit the INPUTS and STEPS, run.

Each step records symbol, equation (LaTeX), value with units, and reference,
and the script emits calc_steps.json + calc_steps.md for the report body.
Example: bracket bolt shear check.
"""
import json
import math
import os
import sys
import argparse

import pint

u = pint.UnitRegistry()
Q = u.Quantity
steps, checks = [], []


def step(sym, latex, value, ref="", unit=None):
    v = value.to(unit) if unit else value.to_compact()
    magnitude = float(v.magnitude)
    if not math.isfinite(magnitude):
        raise ValueError(f"step {sym!r}: result must be finite")
    steps.append({"symbol": sym, "equation": latex, "value": f"{v.magnitude:.4g}",
                  "unit": f"{v.units:~P}", "ref": ref})
    return value


def check(name, applied, allowable, fos=1.0):
    if not isinstance(fos, (int, float)) or isinstance(fos, bool) or not math.isfinite(fos) or fos <= 0:
        raise ValueError("fos must be a finite number > 0")
    applied = applied.to(allowable.units)
    if float(applied.magnitude) == 0:
        raise ValueError(f"check {name!r}: applied value must be non-zero")
    if not math.isfinite(float(allowable.magnitude)) or not math.isfinite(float(applied.magnitude)):
        raise ValueError(f"check {name!r}: applied and allowable must be finite")
    ms = float((allowable / (applied * fos)).to("dimensionless").magnitude) - 1
    if not math.isfinite(ms):
        raise ValueError(f"check {name!r}: margin is not finite")
    checks.append({"check": name, "applied": f"{applied:~.4g}", "allowable": f"{allowable:~.4g}",
                   "FoS": fos, "MS": round(ms, 3), "status": "PASS" if ms >= 0 else "FAIL"})


def build_demo():
    """Run the editable demo after module-level cache lists are cleared."""
    INPUTS = {
        "F": (Q(12, "kN"), "Load spec LS-004 rev B"),
        "n": (Q(4, ""), "Drawing 1001-A"),
        "d": (Q(8, "mm"), "M8 bolt, drawing 1001-A"),
        "Ssy": (Q(0.577 * 640, "MPa"), "ISO 898-1 8.8, Sy = 640 MPa; distortion energy"),
    }
    F, n, d, Ssy = (INPUTS[k][0] for k in ("F", "n", "d", "Ssy"))
    if float((n * d ** 2).to("mm**2").magnitude) <= 0:
        raise ValueError("demo inputs must give positive n*d^2")
    a_quantity = step("A", r"A = \pi d^2 / 4", 3.14159 * d ** 2 / 4,
                      "shank area (shear plane through shank)", "mm**2")
    tau = step(r"\tau", r"\tau = F / (n A)", F / (n * a_quantity),
               "direct shear, single plane per bolt", "MPa")
    check("Bolt shear", tau, Ssy, fos=2.0)
    return {"inputs": [{"symbol": k, "value": f"{v:~P}", "source": s} for k, (v, s) in INPUTS.items()],
            "steps": list(steps), "checks": list(checks),
            "status": "SCREENING_ONLY", "design_code": "screening",
            "evidence_maturity": "L1 unit-aware demo calculation",
            "method": "Demo bolt direct-shear check with Pint unit tracking",
            "limitations": ("Template/demo only: idealised direct shear on one plane, uniform load "
                            "sharing, 3.14159 area approximation, contract/grade data not verified. "
                            "Adapt INPUTS/STEPS and references to the actual problem; a PASS here is "
                            "not a full bolt-joint or code design appraisal.")}


def main():
    # Windows pipes/legacy consoles may default to GBK/cp1252; the report
    # contains unit symbols such as mm². Emit UTF-8 instead of crashing.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", default=".", help="directory for calc_steps.json and calc_steps.md (created if absent)")
    args = ap.parse_args()
    if not args.out_dir:
        ap.error("--out-dir must not be empty")
    steps.clear()
    checks.clear()
    out = build_demo()
    os.makedirs(args.out_dir, exist_ok=True)
    json_path = os.path.join(args.out_dir, "calc_steps.json")
    md_path = os.path.join(args.out_dir, "calc_steps.md")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False, allow_nan=False)
    with open(md_path, "w", encoding="utf-8") as fh:
        for s in out["steps"]:
            fh.write(f"**{s['symbol']}**: $${s['equation']}$$ = {s['value']} {s['unit']}  _{s['ref']}_\n\n")
        fh.write("| Check | Applied | Allowable | FoS | MS | Status |\n|---|---|---|---|---|---|\n")
        for c in out["checks"]:
            fh.write(f"| {c['check']} | {c['applied']} | {c['allowable']} | {c['FoS']} | {c['MS']} | {c['status']} |\n")
    print(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
