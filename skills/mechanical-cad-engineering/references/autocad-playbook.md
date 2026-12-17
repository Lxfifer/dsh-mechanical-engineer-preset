# AutoCAD MCP playbook（作者在 AutoCAD 2021 上实测，2026-12-17）

> 本文是作者在本地 Windows 机器上的实测记录与操作手册。文中 `<venv>`、`<work>` 表示你自己的虚拟环境与工作目录；版本兼容性请以本机实测为准。

## 1. Verified installation and configuration

| Item | Value |
|---|---|
| AutoCAD | AutoCAD 2021（中文界面，作者测试机）；COM ProgID `AutoCAD.Application.24`，pywin32 自动化路径可用。其他版本（如 2024–2026）的 COM ProgID/API 需自行验证。 |
| MCP server | `autocad-mcp-pro` 1.8.1（MIT，https://github.com/U-C4N/Autocad-MCP ），安装在独立 venv（如 `<venv>\Scripts\autocad-mcp-pro.exe`） |
| DSH MCP name | `autocad`（`mcp-manager`，stdio，建议 timeout 180 s；也可接入其他支持 stdio MCP 的客户端） |
| Launch command | `<venv>\Scripts\autocad-mcp-pro.exe --transport stdio` |
| Mode | `AUTOCAD_MCP_BACKEND=auto`，`DISCOVERY_MODE=search`，`CAD_LAUNCH=never`，`LOG_LEVEL=WARNING`；搜索模式下只暴露约 6 个元工具，避免数百工具占满上下文 |
| DSH dynamic tools | `mcp__autocad__*`。在作者的首次安装会话中，harness 的 auto-review 曾拦截动态调用（`pending native tool schema is missing or ambiguous`），而直接 MCP 客户端验证通过。遇到时先重启 DSH 或新建会话再试；如果仍然报错，应如实报告为 DSH 运行时/集成问题，不要绕过 harness 门禁或重试循环。 |

## 2. Discovery-mode tool flow (verified)

In search mode only these tools are listed by `list_tools`:

`search_tools`, `describe_tool`, `call_tool`, `drawing_new`, `drawing_info`, `entity_list`.

Workflow:

1. `search_tools` with a query (e.g. `"units"`, `"line"`, `"dimension"`, `"layer"`,
   `"save"`, `"standard"`) → returns matching tool names, short descriptions, tags.
2. `describe_tool` with `{"name": "<tool-name>"}` → read the exact argument schema.
3. Call named tools either directly (if in the six) or through:
   `call_tool {"name": "drawing_settings", "arguments": {"settings": {"units": "mm"}}}`.
   The wrapper's arguments are **nested under `name` and `arguments`**.
4. Read back with `drawing_info` / `entity_list` / screenshots; never assume success from
   dispatch alone.

Important discovered tool names (v1.8.1 `server.py`):
- `drawing_new(template=None, bootstrap=True)` — template can be a bundled name
  (`iso_a3_mech`, `iso_a1_arch`, `iso_a3_pid`, `ansi_b_mech`, `ansi_d_arch`) or a
  **path to a .dwt/.dxf file inside allowed directories**. A custom GB/T `.dwt`/`.dxf`
  template can therefore be loaded via the `template` argument; it must exist and pass
  path validation. On the live engine a `.dxf` template is converted to a cached `.dwt`
  first; check the returned `template` / `template.dxf` metadata.
- `drawing_settings(settings=None)` — friendly facade over system variables. To set
  millimetres explicitly: `settings={"units": "mm"}`. Reading with no `settings` gives a
  snapshot; writes return `applied`, `changed`, `errors`. Keys include units,
  linear_precision, dimscale, dim_text_height, dim_arrow_size, dimstyle, textstyle,
  ltscale, limits, etc.
- `drawing_save_as(path, format="")` — extension is authoritative: `.dwg` needs COM;
  headless ezdxf backend writes `.dxf`/`.dwt`, not DWG. `.dwg` headlessly fails with a
  capability error; report it, do not rename a DXF to DWG.
- `drawing_export_dxf(path)` — writes a DXF copy without re-pointing the open document.
- `drawing_export_pdf(path, layout=None, ...)` — plots to PDF; verify page size/orientation
  and visual result.
- `apply_standard(standard, layers=True, units=True)` — one-call ISO or ANSI setup only.
  Its docstring says it refuses an unknown standard; **GB/T is not supported** and must
  not be passed.
- `system_run_command(command)` — COM-only raw AutoCAD command line. Escape hatch;
  prompts at option menus can deadlock the COM call unless terminated with extra
  newline/`_X`. Prefer typed tools. Not a security boundary.

Bundled standards/templates found in the package under `engineering/standards`: ANSI/ASME
(e.g. Y14.2, Y14.5) and ISO (e.g. 129-1, 3098-1, 13567) plus ANSI/ISO mechanical
templates. **There is no GB/T template or GB standard registration in v1.8.1.** Do not
call an ANSI or ISO template "GB/T compliant". For domestic projects, supply a
company-engineer-approved GB/T `.dwt`/`.dxf` template (sheet sizes per GB/T 14689,
title block per GB/T 10609.1, layers/text/dimension conventions per GB/T 14665/4458/1184
etc.), and a Chinese font/style available on the machine. If no approved GB/T template
exists, flag it as an open deliverable and do not present the output as a production
GB/T drawing.

## 3. Verified smoke tests (what actually ran)

Direct MCP client on the running AutoCAD 2021:

1. Live COM path chosen by `auto` backend; `drawing_new` created `DSH_WORKFLOW_TEST`
   in the running AutoCAD process. `entity_list` showed 0 entities before drawing.
2. Through `call_tool` → `entity_create_line` (arguments `x1,y1,x2,y2`) and
   `entity_create_circle` (arguments `cx,cy,radius`) the drawing had 2 entities
   afterwards. Always confirm names/schemas with `search_tools`/`describe_tool`;
   the pinned six direct tools are the only ones called without `call_tool`.
3. `call_tool` → `drawing_save_as` 保存到测试文件名 `_smoke_live.dwg` 成功（经 COM，101,306 bytes）。这确认了实时 DWG 写入路线。
4. Headless path: `drawing_new` created `headless_test` without a running COM document.
   **`drawing_info` reported default units metres (m)**, not mm. This is the trap this
   playbook guards against: immediately after creation call
   `call_tool {"name": "drawing_settings", "arguments": {"settings": {"units": "mm"}}}`
   and confirm `drawing_info` reports millimetres. The `drawing_settings` signature
   was confirmed by reading the installed v1.8.1 source; do not assume the setting
   was applied until `drawing_info` confirms it.
5. 通过直接 MCP stdio 客户端（默认 ezdxf 后端）经 `call_tool` 添加直线与圆；
   `entity_list` 返回 2 个实体；保存 `_smoke_headless.dxf`（21,246 bytes）。在 ezdxf 后端尝试保存 `.dwg` 失败
   （`EzdxfBackend` 不能导出 DWG）——需要 DWG 时请走实时 AutoCAD COM。

These tests prove connectivity and basic entity creation/save, **not** engineering
correctness of a drawing or GB/T compliance.

## 4. Safe operating recipe for a 2D drawing

1. Read the requirement and fill the Design Brief; decide drawing standard track
   (GB/T vs ISO/ANSI) and the exact sheet size/title block/template.
2. `search_tools` → `describe_tool` for the drawing/entity/dimension/layer/settings tools
   needed; record the server version.
3. Create a new drawing from the approved template path if available:
   `drawing_new {"template": "<abs path to GB/T .dwt or .dxf>"}`; otherwise create blank
   with `bootstrap=true` and mark the missing template as a Major open issue.
4. Immediately set units: `call_tool {"name": "drawing_settings", "arguments": {"settings": {"units": "mm"}}}`; then verify
   `drawing_info` units = mm and read the limits. Never draw in the default metre/inch.
   Check text style supports Chinese glyphs (no `?` boxes in plotted PDF).
5. **Live COM for DWG**: work in a new live drawing, not the user's open production
   file. Check active document first; never erase/modify existing user entities.
   Headless is suitable for quick DXF/prototype geometry or tests; if AutoCAD is open
   and `AUTOCAD_MCP_BACKEND=auto`, operations may attach to the live instance and modify
   the active document — verify which document is active before creating entities.
6. Draw in model space at 1:1 mm. Layers: geometry, hidden, center, dimension, hatch,
   text, title block as per project template. Use typed entity tools; dimensions through
   dimension tools (or explicit dimstyle) rather than fake exploded lines.
7. Save to a new path under the project folder: `drawing_save_as` `.dwg` (COM) and
   export `.dxf` / `.pdf` as required. Confirm files exist and are non-trivial size.
   Do not overwrite originals; use revision suffix.
8. Independently verify: `drawing_info`, `entity_list` counts, screenshot, export PDF
   and render pages ≥200 dpi for visual review (read every sheet). Check dimensions,
   title block, projection symbol, layers, missing views, text encoding and scale.
9. Deliver the package with a drawing review sheet and human sign-off block. The MCP
   server can draw; it does not decide fits, tolerances, material or acceptance.

## 5. Known limitations and cautions

- AutoCAD 2021 is older than the package's newest test target; core COM drawing,
  entities and DWG saving worked. Advanced features (auto dimensions, title-block
  helpers, newer annotation engines) may behave differently — pilot each before use.
- Search/discovery mode is recommended; full mode exposes hundreds of tools and eats
  context. Never rely on remembered names from a different server version; always
  search/describe first.
- The live backend shares the running AutoCAD instance. Closing/modifying documents or
  sending raw commands can disturb the user's work; avoid raw `system_run_command`
  unless necessary and never use it to delete/modify existing user entities.
- AutoCAD COM is single-instance/STA-sensitive; do not run parallel write operations
  against the same drawing. If a call times out, inspect AutoCAD state before retrying.
- Headless ezdxf backend does not provide full AutoCAD fidelity (some system variables
  unavailable, no DWG export, default units m). For production DWG/plot output, use
  live AutoCAD and human review.
- Autodesk does not certify this MCP server; community MIT project. Keep the MCP entry
  easy to disable in DSH config; snapshots allow rollback.

## 6. GB/T drawing template — what must be supplied by a qualified engineer

This workflow intentionally does not fabricate a certified GB/T title block. To get a
company-usable template, an engineer/drafter should prepare `.dwt`/`.dxf` files in
AutoCAD with:

- sheet sizes/margins per GB/T 14689-2008; title block per GB/T 10609.1-2008 (plus
  company fields), parts list per GB/T 10609.2-2009 where applicable;
- layer names/colors/linetypes/lineweights and text heights per GB/T 14665-2012 /
  GB/T 4457.4; fonts that render Chinese correctly;
- dimension style per GB/T 4458.4-2003 (arrowheads, text placement, tolerance display),
  surface-texture symbols per GB/T 131-2006, general tolerance notes per GB/T 1804-2000
  and geometric-tolerance frames per GB/T 1182-2018/1184-1996 as required;
- first-angle projection symbol in the title block (or the contractually required
  projection), standard declaration and revision table;
- pre-set page setup/plot style if PDF/DWG plotting is expected.

Save the approved template in a project template folder (e.g.
`...\cad-workflow\templates\GB-T-A3.dwt`), record its author/date/revision, and pass its
absolute path to `drawing_new`. Until that exists and is verified in AutoCAD, drawings
produced from bundled ISO/ANSI templates are prototypes only.
