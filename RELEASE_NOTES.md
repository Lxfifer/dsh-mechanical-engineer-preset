# Release Notes

## v1.1.0 — 2026-12-18

**定位**：P0 工程基础加固版。保留 v1.0.0 的预设 id（`preset-mechanical-engineer` / `mechanical-engineer`）与 14 个技能结构，重点把“会算、会校核”落到**可校验、可追溯、可复现**的工具链上；不是计算方法认证，也不改变任何脚本的筛选级定位。

### 新增

- **安装与自检**
  - `scripts/install.ps1` / `scripts/install.sh`：统一检查/安装器，可选 `--check-only` / `-CheckOnly`、`--skills-only` / `-SkillsOnly`、`--install-deps` / `-InstallDeps`；目标目录存在时把旧版移到扫描目录之外的 `<目标父目录>/skill-backups/<时间戳>/*.bak-<时间戳>`，避免 DSH 重复发现旧技能；支持 `-Destination`/`--destination`、`-VenvPath`/`--venv`，不自动修改 DSH profile、MCP 或 PATH。
  - 旧 `scripts/install-skills.*` 保留为调用新安装器的兼容 wrapper。
  - `scripts/doctor.py`：只读环境自检（`--json` 可选），区分 PASS/WARN/SKIP/FAIL。
  - `scripts/validate_repo.py`：离线仓库完整性、技能 frontmatter、requirements、安装器安全静态检查与文档/版本一致性校验。
- **依赖与项目约束**
  - `requirements/` 分组：`core.txt`、`thermal.txt`、`cad.txt`、`fea.txt`、`dev.txt`、`windows-cad.txt`（独立 venv 的可选 MCP）。
  - `AGENTS.md.example`：项目级 CAD 版本、单位、标准轨道、材料库、安全关键等级与禁止自动执行操作模板。
- **回归测试与 CI**
  - `tests/test_calculators.py`（20 项）、`tests/test_repo.py`（2 项）与 `tests/test_installers.py`（PowerShell/Git Bash 各 1 项，Windows 共 24 项、Ubuntu 23 项）：输入边界、状态元数据、`--project-code` 拒绝非 screening 项目标准、UTF-8 输出、import 无副作用、FEA 网格前参数预检、仓库校验器、doctor JSON、重复安装时备份不落入技能扫描根目录。
  - `.github/workflows/ci.yml`：Ubuntu + Windows × Python 3.10/3.11/3.12，离线安装 `requirements/thermal.txt`（含 core 与 CoolProp）后运行校验器、全部单测与 doctor；不启动商业 CAD/MCP。
  - `.gitignore` 排除缓存、venv 与临时产物。

### 变更与修复

- **计算脚本输入校验与状态透明化**
  - `machine-element-sizing`：螺栓/轴/键/弹簧/焊缝/齿轮等拒绝非正值、非法几何与越界参数；输出 `status`、`design_code`、`evidence_maturity`、`method`、`limitations` 等字段；`--project-code` 仅接受 `screening`，传入 GB/T、ISO、ASME 等即返回 `NOT VERIFIED`（不会用教科书公式冒充标准设计）；`screening` 下螺栓/焊缝等输出 `SCREENING_PASS`/`SCREENING_FAIL` 等筛选状态。齿轮齿数边界、Lewis 初筛指标复核。
  - `tolerance-stackup`：拒绝非法输入/零公差/非法分布；RSS 与 Monte Carlo 处理边界更稳健；输出含 `SCREENING_ONLY` 与项目标准字段。
  - `material-selection`：各向异性零/负热膨胀系数给出拒绝理由；空可行集不崩溃而报 `ranked: []`；拒绝 `--top 0`；输出审计元数据。
  - `quick-fea`：`--E`、`--nu`、`--force`、`--density` 等参数在网格划分前预检；修复非法数值进入求解的问题。
  - `thermal-fluids-calc`：管道/翅片几何正值检查；换热器 `Thi > Tci` 不交叉、`effectiveness∈(0,1)`、NTU/LMTD 边界检查；非法输入明确报错，不向 JSON 输出 inf/NaN。
  - `engineering-calc-report`：`calc_template.py` 强制 UTF-8 输出（`mm²` 在 GBK 管道不再 `UnicodeEncodeError`）；import 不再创建 steps/checks 文件；新增 `--out-dir`；`SKILL.md` 更新。
  - 6 个被加固技能为：`machine-element-sizing`、`tolerance-stackup`、`material-selection`、`quick-fea`、`thermal-fluids-calc`、`engineering-calc-report`；其余 7 个 BaratiLab 技能内容未改。补丁栏见 `THIRD_PARTY_NOTICES.md`。
- **预设与文档**
  - `cordis.patch.yml` 中 persona 的 G0–G6 调整为：G0 需求冻结 → G1 概念与机构方案 → G2 详细设计/计算与选型 → G3 CAD 建模/装配/出图 → G4 审图/DFM/DFA → G5 交付 → G6 诚实汇报；强调先冻结接口/载荷/标准轨道、先算后画、计算与几何可追溯。
  - 自研总控技能 `mechanical-cad-engineering` 更新 `SKILL.md` 与 `references/validation-gates.md`、`references/standards-gbt-iso.md`，新增 `references/software-verification.md`（本机实测证据与换机复核清单）。
  - `README.md` 更新安装/验证/自检说明与 v1.1.0 工程防线；`package.json` 升到 `1.1.0`，补 license/repository/homepage/keywords/engines。

### 本地验证摘要（作者环境，非认证）

- Windows + Python 3.11.7（venv-mech，已装 core/thermal/cad/fea 主要依赖）：`python -m unittest discover -s tests -v` 共 24 项通过；`scripts/validate_repo.py` 0 error；`doctor.py` PASS=21 / WARN=3 / SKIP=3 / FAIL=0（WARN 为 reportlab/openpyxl/win32com 未装，SKIP 为 pydantic 与未设置的 CAD 环境）。
- PowerShell `install.ps1` 与 Git Bash `install.sh` 在临时目录验证 checker、14/14 安装与重复安装 14 个备份，备份位于技能扫描目录外；`tests/test_installers.py` 已自动覆盖该行为；未在作者机器上整组运行 `-InstallDeps`。
- 既有 v1.0.0 实测保留：DSH 预设可选可应答；SolidWorks 2026 SP0.0 + solidworks-mcp 0.22.0 selftest 15/15；AutoCAD 2021 + autocad-mcp-pro 1.8.1 实时 COM 与无界面 DXF 基本烟测通过。

### 已知限制与未做

- 所有计算脚本仍是筛选/教学/初稿级工具，不是持证设计软件或标准认证；`SCREENING_PASS` 不是设计批准。正式设计必须按采用的标准并由合格工程师复核。
- 离线标准索引未在线逐条核验最新年号/现行状态；AutoCAD MCP 不内置 GB/T 模板。
- 商业 CAD/MCP 真机测试不在 CI；CI 首次结果以 GitHub Actions 页面为准。作者只验证过当前 SolidWorks 2026 SP0.0、AutoCAD 2021 与 Windows 环境。
- `wzyn20051216/solidworks-automation-skill` 仍未集成（作者环境 17/20，孔切除方向问题）；P1/P2 路线图中的更多计算能力（轴承/键/带传动/凸轮/运动学仿真、STEP 直接强度/耐久/公差 Monte Carlo 等）与云端标准/RAG/插件化软件适配尚未实现，留待后续版本。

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
