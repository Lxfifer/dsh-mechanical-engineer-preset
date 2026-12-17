# Release Notes

## v1.0.0 — 2026-12-17

首个公开版本：面向机械零部件与机构设计的 DSH 工程设计 Agent 预设与配套技能包。

### 包含

- **DSH Agent 预设** `机械设计工程师`（id `mechanical-engineer`）：
  - 中文 persona，强调失效预判、权衡决策、公差与精度、DFM/DFA、计算与验证、标准化、跨专业协同、风险与防呆；
  - G0–G6 工程门禁（需求冻结→方案→建模→计算校核→审图→交付→诚实汇报）；
  - 24 个标准 DSH 工具插件配置，与 `@deepseek-ai/dsh-agent-preset` 配合注册为可选择预设。
- **自研总控技能** `mechanical-cad-engineering`（MIT）：
  - `references/design-assurance.md`：八项设计保障检查清单；
  - `references/standards-gbt-iso.md`：GB/T 与 ISO/ASME 标准地图与官方核验入口；
  - `references/validation-gates.md`：计算、建模、审图与交付门禁；
  - `references/solidworks-upgrade.md`：SolidWorks 2026 SP0.0 实测与候选工具评估；
  - `references/autocad-playbook.md`：AutoCAD MCP 操作与限制。
- **13 个 BaratiLab 精选技能**（MIT，上游 commit `119b1a94`）：部件校核、公差链、快速 FEA、材料初选、热流、平面连杆综合、参数化零件、草图重建、审图、DFM 审查、设计评审包、计算书、拆解分析。
- **安装脚本**：`scripts/install-skills.ps1`（PowerShell）与 `scripts/install-skills.sh`（Bash）。
- **文档**：中文 README、许可证、第三方归属、本发布说明。

### 验证摘要

- DSH 预设：本地 bundle 安装成功并在 GUI 新建会话中验证可选择、可应答。
- SolidWorks 2026 SP0.0 + `solidworks-mcp` 0.22.0：`--selftest` 15/15 PASS（真实 COM 冒烟，非全功能认证）。
- AutoCAD 2021 + `autocad-mcp-pro` 1.8.1：实时 COM 建图/实体/DWG 保存通过；无界面 ezdxf DXF 保存通过且默认单位为米，需显式设 mm。
- 计算/分析技能冒烟通过；`calc_template.py` 做了 UTF-8 编码兼容性修复。

### 已知限制

- 第三方技能、MCP 服务器与 CAD 软件均为工程辅助工具，未获行业或 CAD 厂商认证；正式生产与安全关键应用必须由有资质的工程师复核签审。
- 未逐一在线核验全部 GB/T/ISO 标准条款的现行状态；AutoCAD MCP 不内置 GB/T 模板。
- DSH 动态 MCP 工具在部分会话中可能遇到 `auto-review: the pending native tool schema is missing or ambiguous`；此为 harness 侧兼容性问题，遇到时请重启/新开会话并在仍失败时如实报告。
- `wzyn20051216/solidworks-automation-skill` 未集成（本地 SP0.0 + GB 模板环境真机冒烟 17/20）。
- 不同 DSH / SolidWorks / AutoCAD / Python 版本可能需要自行适配；本版本仅在作者环境实测。
