# Validation gates and engineering sign-off

Use these gates on every design. Mark each item **PASS / FAIL / N/A / NOT VERIFIED** and
keep the evidence (file, script output, drawing sheet/view, standard clause). An
unverified item is not a pass. "N/A" needs a one-line reason.

## Gate 0 — Design brief frozen

- [ ] Function, duty cycle, environment and life are written down.
- [ ] Load cases include magnitude, direction, application point, frequency/duration
      and shock/vibration source; units stated.
- [ ] Interfaces: mating parts, bolt pattern, datum scheme, space envelope, assembly
      direction, adjustment/assembly access.
- [ ] Material and manufacturing process candidates are listed, with batch size and
      critical quality characteristics.
- [ ] Standard track is explicit: GB/T + exact standard list / ISO / ASME / mixed.
- [ ] Acceptance values (safety factor, allowable stress/deflection, life, precision)
      have a source or are tagged as pending approval.
- [ ] Missing critical inputs are listed as questions; assumptions have IDs, owners
      and verification actions.

**Stop rule:** no sizing or "production-ready" drawing while load, boundary or
acceptance basis is unknown. Prototype/concept work may continue only with clearly
labelled assumptions.

## Gate 1 — Concept and mechanism

- [ ] Required motion/trajectory and practical constraints are stated.
- [ ] linkage-synthesis output is validated (`topology_valid`, `kinematic_valid`) and
  checked for branch defects; results are treated as synthesis seeds.
- [ ] Practicality metrics reviewed: link-length ratio, pivot/separation clearances,
  joint forces, transmission angle, singularity, interference, gravity/friction/
  backlash/compliance ignored by the rigid planar model.
- [ ] Material shortlist records the performance index, constraints, candidate values
  and data source; supplier/standard property data replacement list created.
- [ ] Sketch/photo reconstruction has a confidence per dimension and user confirmation
  for low-confidence or scaled dimensions.

## Gate 2 — CAD model

### SolidWorks route
- [ ] Active document, units and SolidWorks version verified with get_status.
- [ ] Work performed on a new part or an approved copy; existing production files
  untouched (list checked files).
- [ ] Every sketch/feature fully defined as intended; critical dimensions visible in
  list_dimensions; rebuild errors are zero (or explicitly reported).
- [ ] Mass properties, bounding box and material match hand estimate within a stated
  tolerance; if not, find why before continuing.
- [ ] Exported STEP/STL re-imported or previewed; geometry to boundary edges is intact.
- [ ] Assembly: component names, mates, DOF and motion range recorded; interference
  check run at multiple positions; remaining freedom or collision reported.
- [ ] File saved under project folder with revision suffix, not over user's original.

### AutoCAD / 2D route
- [ ] Units set explicitly to millimetres (not default metres/inches); check INSUNITS
  and dimension style.
- [ ] GB/T vs ISO/ASME template confirmed; title block, sheet size, projection symbol,
  layers, text style, dimension style, arrowheads, line widths match intended standard.
- [ ] Tools discovered via search_tools → describe_tool → call_tool; schema checked.
- [ ] DWG saved through AutoCAD COM; DXF-only output from ezdxf backend clearly labelled.
- [ ] Entities listed back (entity_list/drawing_info) and compared with expected counts.

### CadQuery route
- [ ] Script parameters at top with units; no magic numbers inside geometry calls
  unless justified.
- [ ] STEP/STL/preview produced; volume/mass compared with analytic estimate; STL not
  used for precision tolerance decisions.
- [ ] Limitations (no feature tree interoperability, tolerance representation) stated.

## Gate 3 — Calculations and dimensioning

### Machine elements
- [ ] Inputs: loads (static, alternating, mean, peak), geometry, material grade and
  condition, surface finish, notch/geometry factors, reliability, life, duty cycle.
- [ ] Every tool-selected default (factor, electrode, efficiency, friction, material
  property) either accepted with justification or replaced.
- [ ] Result shows criterion-specific safety factor and compares with the stated target:
  yield, ultimate, fatigue, bearing/contact, buckling, stiffness etc. as relevant.
- [ ] Bolt preload/embedding/tightening method checked; joint separation and bolt
  fatigue checked; thread engagement and washer/nut suitability checked.
- [ ] Shaft: fatigue stress concentrations, yield check, deflection/critical speed if
  required; key/keyway weakening included.
- [ ] Bearing: basic L10 and static safety; lubrication, speed limit, misalignment,
  mounting and adjusted life factors reviewed by the designer.
- [ ] Spring: shear corrected stress, solid height, buckling, fatigue, resonance;
  standard spring series/catalog verification.
- [ ] Weld: effective throat, weld length, load direction, parent metal and weld-metal
  strength, electrode conversion to GB/T, WPS/PQR and inspection requirement; fatigue
  of welds is not covered by a static fillet check.
- [ ] Gear: Lewis screen only; module, teeth, face width, surface hardness and
  manufacturing accuracy feed a formal ISO 6336/GB/T 3480 rating by a designer.

### Tolerance stack-up
- [ ] Chain CSV built from drawing dimensions/GD&T; loop sign convention, closing gap,
      direction and nominal sizes documented and independently checked.
- [ ] Diameter-to-radial conversion, MMC bonus, geometric tolerances and thermal
      expansion included where applicable (or explicitly excluded with reason).
- [ ] Worst-case passes for drawing release. RSS/Monte Carlo reported only as process-
      capability estimates with stated distributions/process control; MC reject ppm
      above the agreed target (example threshold 2700 ppm, ≈3σ one-sided before shift)
      triggers tolerance tightening or design change.
- [ ] Dominant contributors identified; changes are manufacturable without increasing
      cost/capability risk.

### Quick FEA (screening only)
- [ ] Geometry from the released CAD candidate (STEP), not a simplified sketch unless
      simplification is documented.
- [ ] Material E, ν and allowable from project data; units coherent.
- [ ] Mesh quality checked (aspect ratio, Jacobian, local refinement at fillets/holes).
- [ ] Boundary conditions and loads represent the real interface; reactions balance
      applied loads (equilibrium error <1% required).
- [ ] Mesh convergence: displacement change <2% and p99 von Mises change <5% when
      element size is roughly halved; a sharp re-entrant corner stress singularity is
      not convergence and must not be used for pass/fail.
- [ ] Independent hand calculation agrees within ~15%; explain larger differences or
      do not use the result.
- [ ] Deflection small relative to thickness (linear theory valid); if not, use
      nonlinear analysis — do not ship linear FEA result.
- [ ] Result interpreted against stated allowable with margin; list omitted physics
      (contact, preload, plasticity, residual stress, dynamics, creep, fatigue,
      buckling, thermal, composite anisotropy).
- [ ] Fatigue, impact, crack, corrosion and life checks are separate decisions; modal
      linear frequencies are screening only.

### Thermal/fluids
- [ ] Regime (laminar/turbulent, single/two-phase) and valid property range stated.
- [ ] Energy balance and assumed correlations/effectiveness checked against limits.
- [ ] Fouling, pressure rating, material compatibility, corrosion/erosion and code
      compliance reviewed by responsible engineer.

### Material selection
- [ ] Service temperature, environment (corrosion, UV, humidity, chemicals), load type
      and manufacturing process are constraints, not afterthoughts.
- [ ] Database typical values replaced by minimum property values from material
      standard/supplier datasheet for final design.
- [ ] Ranking studied for sensitivity; availability, cost, lead time, recyclability and
      supplier capability considered.

### Calculation report
- [ ] Title, report number, revision, project, author, checker, date.
- [ ] Objectives, scope, inputs with sources, assumptions, method/equations, units,
      calculation steps, results, margins, conclusion and references.
- [ ] Script, JSON output and figures attached; manual arithmetic traceable; units
      checked with pint or equivalent.
- [ ] FAIL/negative margin clearly flagged with next action; report not edited to hide it.

## Gate 4 — Drawing, DFM, FMEA review

### Drawing review (all sheets, all views)
- [ ] Page count known; every sheet read at ≥200 dpi or in CAD; title block/version/
      sheet number consistent.
- [ ] Projection symbol consistent with views; missing symbol flagged.
- [ ] Units, scale, sheet size, general tolerances, surface texture defaults stated.
- [ ] Material grade + condition/standard + heat/surface treatment specified; mass if
      required.
- [ ] Critical dimensions and fits present; no duplicate/contradictory dimensions;
      dimensions not scaled from drawing; basic dimensions for position tolerances.
- [ ] Datums accessible and meaningful; GD&T symbols/modifiers valid for chosen track
      (GB/T 1182-2018 / ISO 1101 vs ASME Y14.5); no mixing of rules.
- [ ] Threads, chamfers, fillets, undercuts, reliefs, seal grooves, cooling holes,
      lubrication and assembly marks complete where needed.
- [ ] Threads/keys/bearings/gears standard callouts match part standard and supplier.
- [ ] BOM quantities, part numbers, materials, weights and notes match model/assembly.
- [ ] Weld symbols, joint details, weld size/length, process and inspection requirement
      given where welding is used; welder qualification route identified.
- [ ] DFM: each feature manufacturable by selected process with available tooling/
      tolerance; cost drivers addressed; inspection strategy feasible.
- [ ] Unspecified requirements are risks, not automatic acceptance; severity ranked.
- [ ] Qualified checker sign-off recorded; drawing not released on AI review alone.

### DFM/DFA
- [ ] Process routing, material, batch size, tolerance/roughness capability aligned.
- [ ] Rules came from cited process references (bundled dfm-review sources) or company
      capability sheets, not generic intuition.
- [ ] Each finding has measured/observed value, rule and limit, process impact,
      severity, concrete change; lack of geometry/measurement stated.
- [ ] Ease of fixturing, tool access, chip evacuation, deburr, coating, assembly
      sequence, poka-yoke, fastening and parts count considered.

### FMEA / design review
- [ ] Requirements traceability (requirement → design feature → verification method →
      evidence/status).
- [ ] DFMEA/FMEA scope, main functions, failure modes/effects/causes, controls, S/O/D
      scores, RPN/AP logic disclosed; high-severity actions owned and tracked.
- [ ] BOM quantities/costs have source and date; estimates labelled as estimates.
- [ ] Interface risks (thermal, vibration, tolerance, wear, maintenance) reviewed
      across disciplines.
- [ ] Open issues log with owner/deadline; sign-off by accountable engineers.

## Gate 5 — Release / sign-off block

Only complete when all critical items PASS and required human review is recorded.
Copy this block into the final package:

```
Project / assembly:            Drawing / revision:
CAD version / MCP / skill ver: Executed tests (date, result):
Design basis (GB/T / ISO):     Exact standards + editions checked:
Loads & assumptions IDs:       Unverified items / deviations:
Calc report ID / margin:       Drawing review ID / open issues:
Author (name / date) / signature:
Checker (qualified engineer, name / date) / signature:
Approver (if required):        Release status: concept / prototype / production
```

**Release language.** `concept` and `prototype` are the only statuses an AI-prepared
package may claim unless a qualified human checker/approver records sign-off. Even a
PASS sheet does not authorise production for regulated equipment.
