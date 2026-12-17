---
name: mechanical-cad-engineering
description: Use when the user asks for mechanical part or mechanism design, SolidWorks/AutoCAD/CAD modeling, engineering calculation or component sizing, tolerance stack-up, drawing or DFM review, GB/T or ISO standards, material selection, or a CAD + MCP + skills workflow for mechanical engineering. Triggers include 机械设计, 机构设计, 零件设计, 出图, 审图, 校核, 选型, 尺寸链, 公差, 国标, SolidWorks, AutoCAD, DWG, DXF, GB/T, ISO.
---

# Mechanical CAD Engineering Workflow (GB/T + ISO, human-in-the-loop)

## Core rule

AI is a fast drafter, calculator runner and reviewer — not the designer of record.
Every number comes from an executed calculation or a measured CAD fact. Every standard
number, clause or material value is verified or marked unverified. Every production
release needs a qualified engineer's review and signature. Pressure equipment, lifting
equipment, rotating machinery guards, vehicles, medical devices and other regulated or
safety-critical products require the applicable mandatory code and a licensed engineer;
this skill is not a certification.

## Start every task with a one-screen Design Brief

Write these fields before modeling. Ask only for missing **critical** inputs (loads,
boundaries, mating interfaces, material/process, target standard and safety factor).
If the user wants to proceed with incomplete data, record each gap as a numbered
assumption with a verification action — never hide it.

| Field | Content |
|---|---|
| Function / duty | What the part or mechanism must do; duty cycle and environment |
| Loads / kinematics | Forces, torques, speed, strokes, travel, life, duty cycle, shock/vibration |
| Interfaces / envelope | Mating parts, datums, fits, bolt pattern, installation space |
| Material / process | Candidate material + heat treatment/surface treatment; process and volume |
| Standard track | `GB/T 为主` (default for domestic projects), `ISO`, or export mix. State the exact standard + year + clause basis; "GB/T" alone is not a code basis |
| Acceptance | Safety factor / allowable stress / deflection / life / precision, and who sets it |
| Deliverables | Native CAD, STEP/STL, DWG/DXF/PDF, BOM, calc report, review sheet |

Default to GB/T for domestic work and switch to ISO or a dual column when the user says
the project is export/ISO. Do not silently drive a GB/T project with ASME defaults.

## Workflow and gates

For every non-trivial design task, apply the eight design-assurance habits
(failure prediction, trade-off decisions, tolerance/accuracy control, DFM/DFA,
calculation and verification, standardization, cross-discipline interfaces,
risk and poka-yoke). The detailed checklists live in
`references/design-assurance.md`; load or read it when planning, sizing,
reviewing a mechanism, or preparing a release package.

### G0 — Freeze requirements and standard basis

1. Fill the Design Brief. Separate facts given by the user, values found in a source,
   and assumptions.
2. For a standard citation: check number, year, title and applicability in
   `references/standards-gbt-iso.md`; verify currency on an official portal when the
   answer depends on it (links in that file). If the exact clause text was not read,
   say "标准号/年份已核对，条款原文未核" instead of quoting it.
3. Do not import a safety factor from habit. Use the value required by the project,
   contract or applicable code; if none exists, label a proposed screening factor as
   an engineering assumption requiring approval.

### G1 — Concept and mechanism

- Mechanism path/trajectory synthesis → load `linkage-synthesis`; use its scripts. It
  is planar, revolute-only, single-input, rigid-link, no dynamics and does not optimize
  transmission angle. Check practicality metrics and keep the plot.
- Material shortlist → load `material-selection` (Ashby screening only; supplier
  datasheet/MMPDS/GB material standard governs final design).
- Sketch/photo/scan/video reverse engineering → load `sketch-to-cad`; every dimension
  needs a source and confidence, and low-confidence dimensions require user confirm.
- Arithmetic and unit conversions → run code. No mental sizing arithmetic.

### G2 — Parametric CAD (choose one route, do not mix files silently)

**A. SolidWorks native (preferred for parts/assemblies).**
DSH tools are `mcp__solidworks__*` (currently solidworks-mcp 0.22.0, MIT, 88 tools; verified on this PC with SolidWorks 2026 SP0.0 on 2026-12-17).
1. `get_status` first. Confirm a part document, units and active SolidWorks version (expected: SOLIDWORKS 2026 SP0.0, revision 34.0.0). If SolidWorks is not running, start it and wait for it to be ready before retrying COM-based tools.
2. Work only in a new/temporary document or user-approved copy. Never alter an existing
   production file in place. Save deliverables as a new version into the project folder.
3. Build named features from a datum: `new_part` → `add_box`/`add_sketch`/
   `add_extruded_profile`/`add_revolved_profile` → `add_hole`/`add_hole_wizard`/
   `add_counterbore_hole` → `add_fillet`/`add_chamfer` → patterns → `rebuild`.
4. Verify with `get_bounding_box`, `get_mass_properties`, `list_dimensions`,
   `list_features`, `check_printability` where relevant; export STEP/STL and inspect
   or render a screenshot. Report what was actually verified.
5. Assembly: separate part files → `new_assembly` → `insert_component` → `add_mate` →
   `check_interference` / `measure_distance` / `check_motion`. Record mates, DOF and
   any remaining unconstrained motion. Never claim "fully constrained" without evidence.
6. This is a community MCP, not a SolidWorks vendor plugin. Treat its drawing helpers
   as producing SolidWorks views, not automatically a GB/T-compliant drawing.
7. Default templates on this PC are GB-series (`gb_part.prtdot`, `gb_assembly.asmdot`,
   `gb_a0.drwdot`). Confirm the template, projection, tolerances and title block for the
   project; a GB template name alone is not drawing certification.
8. `references/solidworks-upgrade.md` records the 2026 SP0 baseline and the wzyn pilot.
   **wzyn20051216/solidworks-automation-skill is NOT installed as a DSH route yet**: its
   own live smoke scored 17/20 on this PC (spec-driven hole cuts failed), so do not call
   it or run its MCP concurrently. Before trusting version-dependent tools after any
   future upgrade, repeat the self-test/acceptance checks in that reference.

**B. AutoCAD 2D / DWG.**
DSH tools are `mcp__autocad__*` (autocad-mcp-pro 1.8.1, MIT). In search mode only six
tools are exposed: `search_tools`, `describe_tool`, `call_tool`, `drawing_new`,
`drawing_info`, `entity_list`. Always `search_tools` → `describe_tool` → `call_tool`
with `{"name": "<tool>", "arguments": {...}}`; never guess a tool name or schema.
Read `references/autocad-playbook.md` before making a drawing. **Set millimetres
explicitly** right after `drawing_new` by calling
`call_tool {"name": "drawing_settings", "arguments": {"settings": {"units": "mm"}}}`
and confirm with `drawing_info` (headless new drawings default to metres; do not
assume COM default units either) and
use the project's GB/T template. Built-in templates cover ISO/ASME, not GB/T.
Save DWG through the live AutoCAD COM backend; the ezdxf backend is DXF-only.

**C. Open-format parametric alternative.**
Use `parametric-part-cad` with CadQuery for quick STEP/STL/preview or FEA geometry.
Deliver the script + parameter table + STEP + STL + preview. Not for native SolidWorks
feature trees. `sketch-to-cad` can drive it after dimension confirmation.

**MCP availability rule.** If a dynamic MCP tool call fails in DSH (for example
`auto-review: the pending native tool schema is missing or ambiguous`), stop calling it,
report the exact error and ask for a DSH restart/new session. Do not claim the action
ran and do not bypass the harness gate with a different tool as a silent substitute.

### G3 — Calculate, size and verify

Run the bundled scripts with the dedicated interpreter (set UTF-8 first; create output
folders before running plots):

```powershell
# $PY 指向你的 Python 虚拟环境解释器（需装有 numpy / scipy / cadquery / CoolProp 等依赖）
$PY = "$env:USERPROFILE\.venvs\mech\Scripts\python.exe"
$env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'
$S = "$env:USERPROFILE\.dsh\skills"
```

| Task | Skill / script | Mandatory limits |
|---|---|---|
| Bolt, shaft fatigue, bearing L10, spring, fillet weld, spur gear | `machine-element-sizing\scripts\me_sizing.py` | Show assumptions, criterion-specific factors of safety, units. Gear is Lewis screening only; final gear rating needs GB/T 3480 (ISO 6336) by a designer. Weld defaults use US electrode names (E70) — for GB/T use GB/T 5117/8118 electrode matching and verify weld design method. |
| 1-D tolerance stack | `tolerance-stackup\scripts\stackup.py chain.csv --lsl … --usl … --out dir\name` | Worst-case is default acceptance. RSS/Monte Carlo only with controlled processes and stated ppm. 1-D linear; angular/2-D/3-D needs sensitivities or a dedicated method. |
| Quick FEA | `quick-fea\scripts\fea.py part.step --E … --nu … --fix "…" --load "…" --force … --size … --out dir\run1` | Screening only: linear elastic, small deflection, no contact/preload/plasticity. Always do hand calc, halve mesh and compare; report limits. |
| Material screening | `material-selection\scripts\rank_materials.py --index … --Tmin … --top 8 --out …` | Typical-value database; replace with supplier/GB datasheet values before final selection. |
| Thermal/fluids | `thermal-fluids-calc\scripts\thermo_fluids.py props\|pipe\|hx\|fin …` | State regime and energy balance; CoolProp properties only. |
| Formal calc report | `engineering-calc-report`; copy `calc_template.py` to the project, edit inputs, run with `$PY` (not from read-only skills dir) | Header/rev/author/checker, input sources, numbered assumptions, equations, margin formula, PASS/FAIL, units, references, appendix script. |
| Design review | `design-review-package`, `dfm-review`, `mechanical-teardown` | Generated FMEA/BOM/requirements are drafts for team validation. Teardown costs are estimates unless quoted/measured. |

For quick-FEA acceptance follow `quick-fea`'s own contract: displacement change <2% and
p99 von Mises change <5% on mesh halving; equilibrium error <1%; explain >15%
difference from the hand calculation; report margin against a stated target; if
deflection is not small relative to thickness, linear theory does not apply. A sharp
re-entrant corner is a stress singularity — never report that peak as a converged
strength check.

The tolerance script's example values are not a recommendation; build the chain CSV
from the actual drawing/GD&T. Convert position Øt to ±t/2 radial and give flatness/
parallelism their own rows. Record direction/loop sign convention.

### G4 — Drawing review, GD&T, DFM and FMEA

- Use `drawing-gdt-review` for the checklist, then overlay the GB/T track from
  `references/standards-gbt-iso.md`. The upstream checklist is written around
  ASME Y14.5 / ISO GPS; for a GB/T drawing cite GB/T 1182-2018, GB/T 4249-2018,
  GB/T 1184-1996, GB/T 1800/1804 and GB/T 131-2006 as applicable, and flag any
  ASME-only rule as inapplicable rather than enforcing it.
- Declare projection method from the title-block symbol (GB commonly first-angle;
  never assume). Check units, scale, sheet size, title block, material + heat/surface
  treatment, general tolerances, surface texture, datum hierarchy, basic dimensions
  for position, thread/fit callouts, critical characteristics, BOM/balloons and
  manufacturing notes.
- Use `dfm-review` for process selection and rule-level checks. Every finding gives
  measured value, rule/limit, impact and concrete fix. If geometry was not measured,
  say so.
- Use `design-review-package` for PDR/CDR: requirements matrix, DFMEA, costed BOM,
  risk register. High-severity items need an owner and action; drafts are not signed.
- For PDF/image/DXF input: render PDF at ≥200 dpi (PyMuPDF `fitz` is installed; or
  `pdftoppm` if available), read each page; DXF via ezdxf; DWG via AutoCAD MCP
  `drawing_info`/entity tools. Never review an unread page.

### G5 — Deliver a traceable package

Save under the project folder (never overwrite the user's originals):

1. Native CAD (`SLDPRT/SLDASM/DWG`) + exchange (`STEP/DXF/PDF`) ready for review.
2. Parameter table and assumptions; BOM with material/quantity/source.
3. Calc report(s) with script/JSON outputs and PASS/FAIL + margin.
4. Drawing review sheet: severity-ranked issues, location (sheet/view/zone), fix.
5. Open issues, unverified standards/clauses, human sign-off block (author/checker/date).

### G6 — Final message

Lead with what is done and what is blocked. State files with absolute paths, the
versions actually used, tests actually run, and limits. Do not say "已验证/可直接生产"
unless the verification and human review are complete. If a tool, license, template or
standard text was unavailable, say exactly what was not verified.

## Red flags — stop and fix

- Importing a default safety factor, tolerance grade, material strength or weld
  electrode from a US-centric tool into a GB/T project without checking the project basis.
- Treating a quick linear FEA or Lewis gear screen as a certified design check.
- Saying "GB/T compliant" when only the number was recalled, not the year/scope/clause.
- Reviewing only page 1 of a multi-sheet drawing, or trusting CAD text extraction alone.
- Working in inches/metres on a mechanical drawing because a default was not set.
- Using a repository's star count, README claims or test count as evidence of
  engineering authority or suitability for your licensed CAD version.
- Retrying a blocked MCP call and pretending it succeeded; silently editing a
  production drawing; or skipping the human checker to meet a deadline.
- Presenting screening values from the bundled database as supplier-certified data.

## References

- `references/standards-gbt-iso.md` — GB/T + ISO standard map, scope cautions, official portals.
- `references/validation-gates.md` — do-not-ship checklist and sign-off fields.
- `references/design-assurance.md` — eight-ability design playbook: failure modes, trade-off matrix, tolerance/DFM/DFA checklists, mechanism sizing and verification, interface and poka-yoke registers.
- `references/solidworks-upgrade.md` — verified SolidWorks 2026 SP0.0 route
  (`solidworks-mcp` 0.22.0), wzyn pilot evidence/decision, re-trial and rollback steps.
- `references/autocad-playbook.md` — verified AutoCAD 2021 MCP settings and drawing caveats.
