# SolidWorks route: verified state (SolidWorks 2026 SP0.0) and the wzyn pilot

Last updated: 2026-12-17. 本文件记录作者在测试机上实际验证过的状态，以及仍属社区声明、尚未由本机验证的内容。旧版 SolidWorks 2020 的验证结论仅作历史参考；以下以 2026 的实测为准。

## 1. Reference machine: SolidWorks 2026 SP0.0 — baseline re-verified

| Item | Verified state |
|---|---|
| Installed program | SolidWorks 2026 SP0.0（`SLDWORKS.exe`）；file/product version `34.0.0.5070`（revision `34.0.0`）。应用标题：`SOLIDWORKS Design Premium 2026 SP0.0`；卸载项：`SOLIDWORKS 2026 SP0`（`34.100.5070`）。COM `SldWorks.Application` revision `28.5.0`，语言 `chinese-simplified`。 |
| Default templates | 作者测试机的用户偏好指向 `<ProgramData>\SolidWorks\SOLIDWORKS 2026\templates\`：`gb_part.prtdot`、`gb_assembly.asmdot`、`gb_a0.drwdot`，三者均存在；另有 `gb_a1..gb_a4/gb_a4p.drwdot`。这些只是 GB 系列模板文件，**不代表**满足具体企业制图规范——须由责任工程师确认。 |
| MCP server | `solidworks-mcp` 0.22.0（MIT，https://github.com/hjbaard/SolidWorks-MCP ），独立 venv 中 `<venv>\Scripts\solidworks-mcp.exe`；`solidworks_mcp\server.py` 提供 88 个工具。 |
| DSH MCP entry | `solidworks`（`mcp-manager`，stdio，建议 startup timeout 60 s，tool timeout 180 s）。可接入其他支持 stdio MCP 的客户端。 |
| Self-test on 2026 | `<venv>\Scripts\solidworks-mcp.exe --selftest` **15/15 PASS**，EXIT 0。要求 SolidWorks 已启动；未启动时失败信息：`No running SolidWorks found. Start SolidWorks and try again. (COM error: (-2147221021, '操作无法使用', None, None))`。 |
| What the 2026 self-test covered | 对运行中的 2026 实例执行真实 COM 调用：new part；fully defined 40×20×10 sketch/extrude（8000 mm³）；depth change to 25（20000 mm³）；through hole（7717.257 mm³）；side-face blind hole（7937.168 mm³）；vertical-edge fillet（7965.664 mm³）；revolved cylinder（6283.185 mm³）；Hole Wizard ISO M3 clearance（7909.208 mm³，Ø3.4）；M10×1.5 cosmetic thread（267.969 mm³）；6061 material at 2700 kg/m³；mirror hole（12000.884 mm³）；engraved text（2.968 mm²）；delete feature（restored 8000 mm³）；STL export（684 bytes）；STEP export and re-import（8000 mm³）；new assembly。 |
| Earlier 2020 test (history) | 同一 MCP 在 SolidWorks 2020 SP5.0 上也通过 15/15，并建过 100×100×100 mm 立方体做保存/重开/导出。该结论只适用于当时环境，不要据此推断其他版本行为。 |
| Caveats | 社区 MCP，非 SolidWorks 官方认证。2026 的证据是核心建模/测量/导出自检，**不等于**复杂装配、工程图、运动或仿真已全面验收。 |
| DSH dynamic-tool check | 作者首次安装会话中，DSH 动态 MCP 调用曾报 `auto-review: the pending native tool schema is missing or ambiguous`，但直接 stdio MCP 客户端验证通过。重启 DSH 或新开会话后，先调用实际暴露的 `mcp__solidworks__get_status`；若同一错误复现，停止并报告为 DSH 运行时/集成问题，不要循环重试或绕过门禁。 |
| Environment/compliance note | 使用前请确认 SolidWorks 与 AutoCAD 的许可证及软件来源合法合规，遵守所在组织的软件资产管理制度。本工作流不提供、不支持也不验证任何非官方激活、破解或授权绕过方式。 |

修改 DSH 配置前建议先创建手动快照（`undo_snapshot`），需要时可用 `undo_list` / `undo_restore` 回滚配置。快照只回滚配置，不触碰 CAD 文件。

## 2. wzyn20051216/solidworks-automation-skill — evaluated, NOT promoted yet

### 2.1 What was inspected/installed (isolated, not wired into DSH)

- Repo: https://github.com/wzyn20051216/solidworks-automation-skill — MIT, README v2.2.0;
  about 3,354 stars / 285 forks on 2026-12-17; reviewed commit `da7e254`
  (2026-12-13, "完善三维零件工程图生成与 PDF 校验 (#103)").
- Scope from README: agent-driven desktop CAD via a shared `capabilities.yaml` and three
  peer entry points (Skill, MCP server, CAD Studio). 72 named MCP tools; default discovery
  exposes 3 (`sw_search_tools`, `sw_describe_tool`, `sw_call_tool`). Covers modeling,
  assembly mates/interference, drawing tools (GB/T drawing helpers claimed), export,
  design audit, DFM, FEA orchestration (CalculiX, pilot), AutoCAD 2D, headless OCCT.
  Verified status is capability-specific (`verified`/`stable`/`pilot`/`blocked`); many
  drawing/sheet-metal/weldment/mold/simulation/routing entries are `pilot`, not `verified`.
- Author's own real-machine regression baseline is Windows 11 + **SolidWorks 2026 SP1.1**.
  作者测试机为 **SP0.0**；上游 README 还列出部分 2024 的检查。README 说明远程 CI 没有真实 CAD 运行器。SP0.0 早于上游 SP1.1 基线，因此未被其覆盖。
- Download: direct `git clone` failed with connection reset; used codeload zip
  `wzyn-src.zip` (8,932,704 bytes, SHA-256
  `5514EAE969B0E842D1BD5D90628ECB07A91DBFBB7057980D09DE06B718AB82D8`), extracted into a local working directory (`<work>\wzyn-src\solidworks-automation-skill-main`).
- Isolated venv: `<work>\venv-solidworks-v2` (Python 3.11.7). Its requirements were installed there; the existing `venv-solidworks` was not modified.
- `scripts/cad_doctor.py`: EXIT 0, errors 0, warnings 6 — only optional items missing
  (OCP, CalculiX, codex/claude/gemini/opencode CLIs). Detected SW 2026 SP00 at
  `<SolidWorks 安装目录>\SOLIDWORKS\SLDWORKS.exe`.
- `scripts/sw_capability_probe.py`: detected SolidWorks; `part_and_features` and
  `assembly_and_mates` marked `verified` / ready; configurations, drawings, sheet metal,
  weldments, surface/mold, motion, routing marked `pilot` / not ready. The probe checks
  type libraries/interfaces and explicitly warns that type-library presence is not
  runtime or licence validation.
- Offline MCP protocol validation (`scripts/validate_mcp.py`): EXIT 0 —
  `MCP 验证通过: 完整模式 72 个工具可见。` and
  `MCP 验证通过: 发现模式 3 个入口，69 个必需工具均可按名称检索并读取 Schema。`
  This does not call SolidWorks COM.

### 2.2 Real-machine smoke result on this SP0.0 build

Ran the repo's own `tests/live_smoke_new_tools.py` against the running SolidWorks 2026
SP0.0 with the isolated venv. Logs and the JSON report live in the author's local run artifacts
(`wzyn-live-smoke-2026.log`、源码树下 `tests\output\live_smoke\live_smoke_report.json`)。
**Result: 20 checks, 17 PASS, 3 FAIL (EXIT 1).**

- PASS: connect, version 34.0.0, protect existing docs, new document, 120×80×8 plate,
  edge traversal, Z-axis/convex edge selection, R4 vertical-edge fillet, C2 chamfer on an
  independent doc, bounding box, volume ~76800 mm³, density 7850 kg/m³ mass check
  (previous density 1000 restored afterwards; verified preference reads 1000.0),
  design-spec validation, save part, circular pattern expansion, close own docs only,
  user docs untouched.
- FAIL (all in spec-driven bracket holes H1–H4): `FeatureCut4` returned no feature
  (`state: after_failed_cut`); 0 of 4 holes created; envelope passed but `hole_count`
  failed. Saved partial bracket `live_smoke_bracket.sldprt`. Docs were closed afterwards;
  density preference restored to 1000 kg/m³.

### 2.3 Diagnostic finding and decision

A throwaway-document diagnostic script (not shipped; only creates/closes its own docs, no save) reproduced the issue:

- `wzyn.scripts.sw_part.extrude_cut(model, sketch, depth, direction=True)` returned
  `None` for both through-all (`depth=0`) and blind (`depth=0.006`).
- The same call with `direction=False` returned a valid feature `切除-拉伸1` for both
  depths. The base solid is extruded from `Front Plane` along +Z; wzyn's
  `sw_hole_features._circle_cut` computes `direction = not reverse_direction`, so its
  default (`reverse_direction=False`) passes `direction=True`. This matches the failed
  cut direction on our GB template/SP0.0.
- Conclusion: a real feature-direction incompatibility on this SP0.0 + GB-template
  environment (root cause not confirmed by the upstream author; possibly SP0.0 vs
  SP1.1/API behaviour or template-dependent). Do not treat the 72-tool claim as working
  on this machine without a fix and a full re-test.

**Decision (2026-12-17): keep `solidworks-mcp` 0.22.0 as the active, verified SolidWorks
route. Do NOT add wzyn to the DSH skill catalog or `cordis.patch.yml` yet.** The source,
README and isolated venv remain in the author's local `cad-tools` workspace for later evaluation; the zip is kept.
Never run the wzyn MCP and hjbaard MCP against the same SolidWorks instance at once.

### 2.4 If wzyn is revisited later

1. Check whether upstream fixed hole cut direction for 2026 SP0/GB templates; pin commit
   and inspect diff. Do not silently patch production code without recording the patch.
   If a patch is trialled, keep it in a copy or as an explicit reviewed commit; re-run
   the original live smoke and record results.
2. Target acceptance: live smoke 20/20 (or every exception documented and accepted),
   then independently test assembly mates/interference, drawing template/title block,
   STEP/STL export/re-import and one real design job on copies. Upstream's SP1.1
   evidence does not cover our SP0.
3. Only after acceptance: take a snapshot (`undo_snapshot`), add a separate MCP entry manually
   (do not run third-party registration scripts against Codex/Claude/Cursor unless
   intended), use discovery mode `SW_MCP_DISCOVERY=search` initially, and disable the
   hjbaard `solidworks` entry (or use wzyn as explicit skill/CLI only) so only one client
   drives SolidWorks. Restart DSH and verify `mcp__solidworks__*` (or new name) works.
4. Rollback: remove the new skill dir / MCP entry and venv; re-enable hjbaard `solidworks`
   0.22.0 (already verified on 2026 SP0). `undo_restore` can revert config snapshots.
   CAD files are never touched by config rollback.

### 2.5 Other options not evaluated locally

`andrewbartels1/SolidworksMCP-python`, `mwdandoms/swforge`, `soheil-mp/solidworks-mcp`,
`Cai-aa/CAD-Agent-Hub`, `tian-yu200/dsh-solidworks` — lower stars/newer, no local test,
so they are experiments, not replacements for a validated setup.

## 3. Operating rules for SolidWorks MCP work

- Always `get_status` first; work on a new/copied document. Save with a new name under
  the project folder; never overwrite a production part without explicit request/backup.
- Quote measured values (volume, mass, bounding box, face count, feature list), not
  expectations. Check mass = density × volume for simple solids.
- SolidWorks drawing helpers create views; they do **not** prove GB/T compliance. The
  default GB template is a starting point. Check template, projection symbol, title
  block, material, general tolerances, dimensions and notes separately, then have the
  responsible engineer sign off.
- Close/release test documents and any SolidWorks process you started. Do not leave
  documents open or hold a licence indefinitely.
- If SolidWorks shows template dialogs or crashes, stop, capture text/screenshot, fix the
  root cause (template/licence/document) and retry only after a fresh observation.
- Read `references/validation-gates.md` before claiming design release.
