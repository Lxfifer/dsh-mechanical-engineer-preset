---
name: machine-element-sizing
description: Sizes and checks machine elements — bolted joints, shafts (fatigue), rolling bearings (L10 life), helical springs, fillet welds, and spur gears — with shown work and safety factors. Use when the user asks to size, select, or verify a bolt, shaft, bearing, spring, weld, or gear.
---

# Machine Element Sizing

All numbers come from `scripts/me_sizing.py`. Do not do sizing arithmetic in your head. Run it with the Python environment configured by `MECH_PYTHON` (PowerShell: `$py = $env:MECH_PYTHON; if (-not $py) { throw "Set MECH_PYTHON" }`; bash: `"${MECH_PYTHON:?Set MECH_PYTHON}"`), with Python ≥3.10 and no third-party dependency for this script. Never fall back to a hard-coded author machine path.

## Workflow

1. **Identify the element and load case.** Static vs fatigue; steady vs alternating components; operating speed.
2. **Collect inputs in SI (N, mm, MPa, N·mm, rpm).** Convert user units first and state the conversion. If a required input is missing:
   - material strengths → look up in `references/materials.md` and state the source row;
   - stress concentration Kf/Kfs → use the first-iteration defaults in `references/defaults.md`, flag them as assumptions;
   - anything else → ask.
3. **Run the calculator** (`& $py scripts/me_sizing.py <cmd> --help` for options; examples below show `me_sizing.py` as shorthand for `$py scripts/me_sizing.py`):
   ```bash
   python scripts/me_sizing.py bolt    --size M10 --grade 8.8 --load 24000 --n-bolts 4 --fatigue
   python scripts/me_sizing.py shaft   --Ma 70000 --Tm 120000 --Kf 1.7 --Kfs 1.5 --Sut 690 --Sy 580
   python scripts/me_sizing.py bearing --type ball --Fr 2500 --rpm 1800 --hours 20000 --reliability 0.95
   python scripts/me_sizing.py spring  --d 2.5 --D 20 --Na 8 --F 120 --material music-wire
   python scripts/me_sizing.py weld    --F 30000 --h 6 --L 200 --electrode E70
   me_sizing.py gear    --module 3 --N 20 --F 35 --T 150000 --rpm 1200 --Sy 400
   ```
4. **State the design basis explicitly.** Pass `--project-code` (for example `GB/T` or the project's specified design code). The default `screening` means textbook/AWS-style screening only. If the script reports `NOT VERIFIED: current method is not the specified project design code`, or if method/standard/materials assumptions differ from the project, the top-level result is **NOT VERIFIED**, not PASS; do not override it by calling individual checks "passed".
5. **Iterate** on failed checks by changing size/grade/material and re-running; if a check cannot be made to pass or inputs are outside the validated range, report FAIL/NOT VERIFIED with the reason. For shafts, round up to a standard diameter and re-run with updated Kf. Never clamp an out-of-range input to hide it.
6. **Sanity check** one result by a one-line independent hand estimate (e.g. τ ≈ 16T/πd³) and confirm it agrees within ~20%; record the estimate and the check.
7. **Report** in the format below, including the script's `status`, `design_code`, evidence maturity and limitations fields.

## Output format

```
## <Element> sizing — <one-line case>
Assumptions: ... (flag every defaulted value)
| Quantity | Value | Unit |       ← key intermediate values from the JSON
Checks:  ✅ n_L = 2.1 ≥ 1.5   ❌ n_f = 1.1 < 1.5
Recommendation: M12 grade 10.9, preload 75% proof, torque ≈ 0.2·Fi·d
Method: <method string from JSON>
Status / design code: <status from JSON; NOT VERIFIED if applicable>
Limitations: <screening scope; e.g. Lewis only, AWS electrode basis, no GB/T claim>
```

## Guardrails
- Gear results are Lewis screening only; final rating requires **GB/T 3480 / ISO 6336** by a qualified designer. Lewis PASS does not close gear design.
- Weld bending requires the weld-group unit properties; see `references/weld_groups.md`. The script's E60–E120 electrode strengths are **AWS-style screening assumptions**, not GB/T 5117-2012 / GB/T 5118-2012 covered-electrode classifications or GB/T 8110-2020 GMAW solid-wire grades. The elastic fillet check is not a GB/T-recognized weld appraisal; a GB/T project must be marked NOT VERIFIED and escalated to a qualified welding/design engineer with WPS/PQR. Weld fatigue is not covered.
- Bolt preload factors, shaft DE-Goodman, bearing L10, spring stress and tolerance/Monte Carlo methods are textbook/screening methods unless the project standard explicitly adopts them; check the script's `method` and `limitations` fields.
- Never accept an out-of-range input by extrapolation: the script raises an input-range error; ask for a valid operating point or use a more appropriate model.
- Never report a safety factor without stating the failure criterion it refers to.
- Report evidence maturity (L0 estimate / L1 analytic / L2 numerical / L3 experimental / L4 engineering approval); AI cannot sign off L4 or release production.
