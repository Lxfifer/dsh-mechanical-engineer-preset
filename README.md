# DSH 机械设计工程师 Agent 预设

一套面向机械零部件与机构设计的 **DeepSeek Harness (DSH) Agent 预设 + 工程技能包**。它把 Agent 约束成一位严谨的工程协作伙伴：先冻结设计输入，再谈方案；先做失效预判和权衡，再建模出图；每个数值要有来源、单位、假设和判定；该由注册工程师签字放行的结论，不冒充已批准。

> **适用对象**：机械设计工程师、产品或设备研发人员、以及希望用 AI 辅助完成机械设计草案与校核的团队。
>
> **重要边界**：这是一套**开源工程辅助工具与工作方法**，不是设计认证、不是国家标准，也不替代持证/注册工程师的复核、试验与签审。生产发布、安全关键件及受监管产品（压力设备、起重、车辆、医疗、防爆等）必须由具备相应资质的工程师复核并签署。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Agent preset](https://img.shields.io/badge/DSH-Agent%20Preset-blue)
![Skills](https://img.shields.io/badge/skills-14-orange)
![Version](https://img.shields.io/badge/version-v1.1.0-blue)

## 目录

- [包里有什么](#包里有什么)
- [预设能力：八项工程素养与 G0–G6 门禁](#预设能力八项工程素养与-g0g6-门禁)
- [v1.1.0 工程防线：把“算清楚”落到脚本与交付](#v110-工程防线把算清楚落到脚本与交付)
- [配套的 14 个技能](#配套的-14-个技能)
- [安装](#安装)
- [验证与测试](#验证与测试)
- [可选：接入 SolidWorks / AutoCAD MCP](#可选接入-solidworks--autocad-mcp)
- [使用示例](#使用示例)
- [作者实测记录](#作者实测记录)
- [标准与安全边界](#标准与安全边界)
- [许可与第三方归属](#许可与第三方归属)
- [回滚与卸载](#回滚与卸载)

## 包里有什么

```text
dsh-mechanical-engineer-preset/
├─ package.json                     # DSH profile bundle 描述（包含 dsh.bundle.patch）
├─ cordis.patch.yml                 # 注册 Agent 预设 mechanical-engineer + 24 个标准工具 + 中文 persona
├─ AGENTS.md.example                # 项目级环境/单位/标准/安全约定模板（复制后按项目修改）
├─ requirements/
│  ├─ core.txt                      # 计算/绘图/JSON 最小依赖集
│  ├─ thermal.txt                   # core + CoolProp
│  ├─ cad.txt                       # core + CadQuery/ezdxf/PyMuPDF/Pillow/reportlab/openpyxl
│  ├─ fea.txt                       # core + gmsh/scikit-fem/meshio
│  ├─ windows-cad.txt               # 可选的 SolidWorks/AutoCAD MCP 服务（独立 venv）
│  └─ dev.txt                       # core + pytest
├─ skills/
│  ├─ mechanical-cad-engineering/   # 自研总控技能（GB/T 为主、ISO 出口切换；含 5 份参考手册）
│  ├─ machine-element-sizing/       # BaratiLab 精选技能（下同）
│  ├─ tolerance-stackup/
│  ├─ ...（共 13 个 BaratiLab 技能）
│  └─ ...
├─ scripts/
│  ├─ install.ps1                   # Windows 统一检查/安装器（技能复制、备份、可选装依赖）
│  ├─ install.sh                    # Linux/macOS/Git Bash 统一检查/安装器
│  ├─ install-skills.ps1 / .sh      # 兼容旧用法的 wrapper（调用新安装器）
│  ├─ doctor.py                     # 只读环境自检（Python、包、技能、配置、Node）
│  └─ validate_repo.py              # 仓库/预设/清单/frontmatter 完整性校验
├─ tests/
│  ├─ test_calculators.py           # 计算脚本输入校验、状态元数据、数值烟测与输出测试
│  └─ test_repo.py                  # 仓库结构校验与 doctor JSON 测试
├─ .github/workflows/ci.yml         # Ubuntu + Windows × Python 3.10/3.11/3.12 离线 CI
├─ .gitignore
├─ third_party/                     # 上游 MIT 许可证与来源说明
├─ THIRD_PARTY_NOTICES.md
├─ RELEASE_NOTES.md
├─ LICENSE                          # 本项目 MIT
└─ README.md
```

- **1 个可选择的 Agent 预设**：`机械设计工程师`（预设 id `mechanical-engineer`，DSH bundle 内 id `preset-mechanical-engineer`）。它复用 DSH 的标准工具栈（文件、命令、网络、技能、规划等），替换的是角色、工程方法和与技能库的联动方式。
- **14 个技能**：1 个自研总控技能 `mechanical-cad-engineering` + 13 个从 [BaratiLab/mechanical-engineering-skills](https://github.com/BaratiLab/mechanical-engineering-skills) 精选并固化的技能（MIT）。
- **不包含**任何 SolidWorks/AutoCAD 安装包、许可证、API Key 或凭据；也不包含第三方 MCP 服务器的源码。MCP 需要在你的电脑上单独安装并遵守其许可证。
- **v1.1.0 的定位**：在 v1.0.0 可用的预设/技能包上做 P0 工程基础加固——输入边界校验、可追溯的状态元数据、统一安装器、环境自检与自动化回归测试；不改变预设已注册的 `preset-mechanical-engineer` / `mechanical-engineer` 标识。

## 预设能力：八项工程素养与 G0–G6 门禁

预设 persona 要求 Agent 在机械设计任务中落实八项素养：**失效预判、权衡决策、公差与精度、DFM/DFA、计算与验证、标准化、跨专业协同、风险与防呆**。

强制工作流（可按任务裁剪，但不能跳过门禁）：

| 阶段 | 要交付什么 |
|---|---|
| **G0 需求冻结 / 设计简报** | 功能、载荷与工况、精度/寿命、接口、材料与工艺、标准轨道（默认 GB/T，出口/客户要求时切 ISO）、验收准则、交付物。关键输入缺失先问；可先行的假设必须编号、注明依据与验证责任人。 |
| **G1 概念与机构方案** | 受力/运动简图、自由度与运动学、至少两个可行概念的加权比较、推荐理由、主要失效模式（简化 DFMEA）。 |
| **G2 详细设计与计算、选型** | 先冻结接口/载荷/标准轨道，解析估算 + 脚本计算：保留输入、公式、单位、假设、裕量与 PASS/FAIL 判定；区分筛选级与正式验证级结论。先算后画，计算发现矛盾时可回到 G1/G2 迭代，但不得跳过计算直接“画出来就算完成”。 |
| **G3 CAD 建模、装配与出图** | 按计算冻结的关键尺寸建模。三条路线按需选择：A. SolidWorks MCP（原生零件/装配/工程图）；B. AutoCAD MCP（2D/DWG）；C. `parametric-part-cad` 的 CadQuery 参数化（STEP/STL/预览）。建模前确认模板、单位、版本与当前文档，优先在新建文件或副本上工作，不覆盖生产原文件；尺寸与公差必须能回溯到 G2 的计算/权衡。 |
| **G4 审图与设计审查** | 视图、投影、比例、标题栏、尺寸链、基准、GD&T、配合、粗糙度、热处理/表面处理可制造可检测性、DFM/DFA、FMEA；逐页问题清单与签核栏。GB/T 与 ASME/ISO 口径不得混用。 |
| **G5 交付包** | 设计简报、方案权衡、计算书、模型/图纸（注明草案状态）、问题清单、待确认项与验证计划、假设与残余风险。 |
| **G6 诚实汇报** | 区分“已实测/已计算/仅假设/未验证”；工具或 MCP 调用失败如实报告，不编造成功、实测值或标准条款。 |

预设默认中文沟通，结论先行、关键参数表格化。它不会自动替你做决定：会先向你询问缺失的载荷、行程、精度、批量、环境或具体标准清单，并把假设显式留痕。

## v1.1.0 工程防线：把“算清楚”落到脚本与交付

v1.0.0 解决了“能装上、能调用、有流程”；v1.1.0 补的是**计算结果的可信度与可复现性**：

- **输入边界校验**：螺栓/焊缝/齿轮、尺寸链、材料筛选、热流、FEA 参数在计算前检查正值、有限值、范围与必填字段；非法输入直接失败，不把 NaN、除零或静默默认值带入结论。FEA 参数错误在网格划分前就被拦截。
- **标准项目轨道不混用**：`me_sizing.py bolt/shaft/...` 的默认状态是筛选级；传 `--project-code GB/T`（或 ISO/ASME 等非 `screening`）时返回 `NOT VERIFIED: current method is not the specified project design code`，不会把教科书公式冒充国标/国际标准计算。齿轮/焊缝等结果同时提供 `method`、`material_basis`、`applicable_project_codes`、`limitations`。
- **诚实的机器可读状态**：计算脚本输出包含 `status`（如 `SCREENING_ONLY`、`SCREENING_PASS`、`SCREENING_FAIL`、`NOT VERIFIED`）、`design_code`、`evidence_maturity`（证据等级）、`method` 与 `limitations`。`SCREENING_PASS` 只代表对筛选模型的数值检查通过，不是设计批准或安全认证。
- **更稳健的数值/输出行为**：尺寸链拒绝除零/非法分布/非正 cpk、RSS 与 Monte Carlo 边界更稳；材料筛选对零/负线膨胀系数的各向异性材料给出明确拒绝理由，无候选时不崩溃；热流计算补齐 NTU/LMTD 边界与不交叉检查，禁止 inf/NaN 进入 JSON；`calc_template.py` 的 import 不再产生文件副作用，并强制 UTF-8 输出 JSON/Markdown（中文和 `mm²` 在 GBK 管道下不崩溃）。
- **可复现交付工具**：统一安装器（只复制技能、备份旧目录、不自动修改 DSH profile/MCP）、只读 `doctor.py`、离线 `validate_repo.py`、`unittest` 回归测试与 GitHub Actions CI；`AGENTS.md.example` 固定单位、标准、审批与安全约定。

这些是**工程基础加固**，不是对计算方法的认证升级：所有脚本仍是筛选/教学/初稿级工具，正式设计必须按采用的标准和持证工程师复核。更细的路线与验收定义见 `skills/mechanical-cad-engineering/references/validation-gates.md`。

## 配套的 14 个技能

### 自研总控

- **`mechanical-cad-engineering`**（本项目原创，MIT）：总控与路由技能。包含 G0–G6 门禁、常用机械设计公式与校核清单、跨专业接口矩阵、风险/防呆检查、交付物模板、三条 CAD 工具路线与红旗清单。它的参考文件：
  - `references/design-assurance.md`：设计保障八项能力逐项检查清单与模板；
  - `references/standards-gbt-iso.md`：GB/T 与 ISO/ASME 标准地图、官方核验入口与常见误区（离线索引，具体年号/条款仍须出图前到官方渠道核验）；
  - `references/validation-gates.md`：计算/校核/审图/交付的验收门禁；
  - `references/solidworks-upgrade.md`：SolidWorks 2026 SP0.0 实测记录、wzyn 试点评估与方法；
  - `references/autocad-playbook.md`：AutoCAD MCP 搜索模式、毫米设置、DWG 与 DXF 后端差异、GB/T 模板要求。
  - `references/software-verification.md`：本机软件版本、MCP 冒烟结果、证据边界与换机复核清单。

### BaratiLab 精选 13 个（MIT，上游 commit `119b1a94`）

| 任务 | 技能 | 能做什么 / 关键边界 |
|---|---|---|
| 部件选型与校核 | `machine-element-sizing` | 螺栓、轴疲劳、轴承 L10 寿命、螺旋弹簧、角焊缝、直齿轮 Lewis 初筛；给出各判据安全系数与 `limitations`。`--project-code` 仅接受 `screening`，其他项目标准返回 `NOT VERIFIED`。齿轮最终承载能力仍须按 GB/T 3480 / ISO 6336 复核。 |
| 公差分析 | `tolerance-stackup` | 一维线性尺寸链：最坏情况法（默认）、RSS、Monte Carlo；贡献排序与超差率估算。拒绝非法 CSV/数值并输出 `SCREENING_ONLY` 元数据。 |
| 快速 FEA | `quick-fea` | STEP 线性静力/模态初筛（gmsh + scikit-fem）；要求手算对照与网格收敛检查。不用于接触、预紧、塑性、大变形或尖角应力奇异直接判强度。 |
| 材料初选 | `material-selection` | Ashby 性能指标筛选与排序；典型值数据库，最终以供应商/标准保证值为准。 |
| 热与流体 | `thermal-fluids-calc` | 管道/风管压降、泵扬程、换热器 LMTD/ε-NTU、翅片、CoolProp 物性。新增温差不交叉/NTU≥0/翅片几何检查，非法输入给出明确错误而不输出 inf/NaN。 |
| 平面连杆综合 | `linkage-synthesis` | 平面单自由度四杆/六杆/多杆轨迹综合与运动学校验；不含动力学、摩擦、间隙、空间机构。 |
| 参数化零件 | `parametric-part-cad` | 文字/尺寸描述 → CadQuery 参数化脚本 → STEP/STL/预览/质量报告。不是原生 SolidWorks 特征树。 |
| 草图/照片重建 | `sketch-to-cad` | 手绘、照片、截图、扫描或视频帧 → 带尺寸置信度的参数化 CAD；低置信度尺寸必须由用户确认。 |
| 工程图审查 | `drawing-gdt-review` | 审查 PDF/图像/DXF 的缺尺寸、过/欠约束、GD&T、基准、标题栏与制造注释。上游清单以 ASME Y14.5 / ISO GPS 为主；GB/T 项目须叠加总控技能口径，不能直接照搬。 |
| DFM/DFA 审查 | `dfm-review` | 面向机加、钣金、注塑、铸造、增材制造的规则级审查、成本驱动与改形建议；不替代试产与工艺签核。 |
| 设计评审包 | `design-review-package` | 需求追溯矩阵、FMEA（RPN/AP）、多层 BOM 与关键路径、风险登记、PDR/CDR 检查表。输出是团队评审草稿。 |
| 正式计算书 | `engineering-calc-report` | 把计算整理成可复核报告：目标、输入来源、假设、公式、单位、裕量、结论、参考。`calc_template.py` 支持 `--out-dir`，import 无副作用，输出 UTF-8 JSON/Markdown。 |
| 拆解/竞品分析 | `mechanical-teardown` | 功能结构、成本化 BOM、材料工艺、DFA 指数、should-cost、可维修性、FMEA；输出 HTML 报告。成本为估算，须报价/实测验证。 |

> 这些脚本擅长“算出数并给出校核”，但它们大多是教科书/研究级筛选工具，不是经认证的商用设计与分析软件。上游全部 33 个技能见 [BaratiLab/mechanical-engineering-skills](https://github.com/BaratiLab/mechanical-engineering-skills)；本包只收录其中 13 个常用技能，未收录重型研究类、CFD/增材制造研究类及依赖 FreeCAD 的技能。其中 6 个计算类技能（`machine-element-sizing`、`tolerance-stackup`、`material-selection`、`quick-fea`、`thermal-fluids-calc`、`engineering-calc-report`）在 v1.1.0 做了本地校验/状态/UTF-8 加固，其余 7 个保留上游内容；具体补丁见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 安装

### 先决条件

- 已安装 **DeepSeek Harness (DSH)**，且版本包含 `@deepseek-ai/dsh-agent-preset` 插件与本地 profile bundle 能力（作者在 2026-12-17 的 DSH Desktop 上验证；旧版请先升级）。
- **Python 3.10–3.12**（作者在 Python 3.11.7 上测试）。依赖按用途分组在 `requirements/`：`core.txt`（numpy/scipy/matplotlib/pint/pyyaml，计算与绘图最小集）、`thermal.txt`（+CoolProp）、`cad.txt`（+CadQuery/ezdxf/PyMuPDF/Pillow/reportlab/openpyxl）、`fea.txt`（+gmsh/scikit-fem/meshio）、`dev.txt`（+pytest）、`windows-cad.txt`（可选 SolidWorks/AutoCAD MCP，另建独立 venv）。由安装器建一个专用环境即可。
- 可选：Windows + 已授权可用的 **SolidWorks 2026 SP0.0**（搭配 `solidworks-mcp 0.22.0`）或 **AutoCAD 2021 中文版**（搭配 `autocad-mcp-pro 1.8.1`）。其他版本可试用，但请先按对应 MCP 的文档/自检验证兼容性。
- 本包**不**提供软件许可证或非官方激活方式。

### 第 1 步：获取仓库

```bash
git clone https://github.com/Lxfifer/dsh-mechanical-engineer-preset.git
cd dsh-mechanical-engineer-preset
```

也可以直接下载 ZIP 并解压。

### 第 2 步：安装 14 个技能与计算环境

统一安装器 `scripts/install.ps1` / `scripts/install.sh` 只做三件事：检查 Python 与仓库结构；把 14 个技能复制到 `~/.dsh/skills`（目标已存在时，把旧目录移到技能扫描目录之外的 `~/.dsh/skill-backups/<时间戳>/`，备份名为 `*.bak-<时间戳>`，不覆盖旧版本）；按需创建 `~/.dsh/cad-tools/venv-mech` 并安装所选依赖。**它从不自动修改 DSH profile、MCP 或系统 PATH**。

**Windows PowerShell（推荐）：**

```powershell
# 只检查，不写任何文件
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -CheckOnly

# 只安装/升级 14 个技能
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -SkillsOnly

# 一次完成：创建 venv + 安装 core,thermal,cad,fea 依赖 + 安装技能
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -InstallDeps -Extras core,thermal,cad,fea -SkillsOnly
```

**Linux / macOS / Git Bash：**

```bash
bash scripts/install.sh --check-only
bash scripts/install.sh --skills-only
bash scripts/install.sh --install-deps --extras core,thermal,cad,fea --skills-only
```

Windows 的 Git Bash 若找不到 Python，请追加 `--python /c/python/python.exe`（或你的实际 Python 3.10–3.12 路径）。默认技能目录为 `~/.dsh/skills`；可用 `-Destination` / `--destination` 修改，用 `-VenvPath` / `--venv` 修改计算环境位置。

安装依赖后，把 `MECH_PYTHON` 指向刚创建的 venv 解释器，方便技能调用：

```powershell
# 当前 PowerShell 会话（想永久生效可在“系统属性→环境变量”中添加，或使用 setx）
$env:MECH_PYTHON = "$env:USERPROFILE\.dsh\cad-tools\venv-mech\Scripts\python.exe"
```

```bash
export MECH_PYTHON="$HOME/.dsh/cad-tools/venv-mech/bin/python"
```

完成后**新开一个 DSH 会话**让技能被重新扫描。旧的 `scripts/install-skills.ps1` / `.sh` 仍保留为兼容 wrapper（调用统一安装器），但推荐使用新命令。也可以手工把 `skills/` 下的 14 个子目录复制到 `%USERPROFILE%\.dsh\skills\`；自研总控技能必须保持目录名 `mechanical-cad-engineering`。

> 可选：把仓库里的 `AGENTS.md.example` 复制到你机械项目的根目录为 `AGENTS.md`，按项目填写 CAD 版本、单位、标准轨道、材料库、安全关键等级与禁止自动执行的操作。这是给 Agent 的项目级约束模板。

### 第 3 步：安装“机械设计工程师”Agent 预设

把**本仓库根目录**（包含 `package.json` 与 `cordis.patch.yml` 的那层）作为本地 DSH bundle 安装。

最简单的方式是在 DSH 对话中让助手调用 `plugin_manager`：

```text
请用 plugin_manager 安装本地 bundle：<本仓库在你电脑上的绝对路径>
（action: install_bundle，target 为该目录）
```

安装返回 `applied` 后，按提示重启 DSH（至少新开一个会话以确保插件和预设加载）。此后在 DSH **新建会话**，点击输入框上方的模式/预设选择器，选择 **机械设计工程师**，再开始任务。

> - 已有的旧会话不会自动切换预设；请新建会话并选择它。
> - 安装前建议在 DSH 里先做一次快照（如 `undo_snapshot`），以便需要时回滚配置。
> - 预设内 `package.json` 使用本地包名 `@local/dsh-mechanical-engineer-preset`；它作为本地 link bundle 安装，不需要发布到 npm。

### 第 4 步：验证本地环境

```powershell
# 只读自检：Python 版本、依赖、14 个技能、本仓库预设文件结构
& "$env:USERPROFILE\.dsh\cad-tools\venv-mech\Scripts\python.exe" scripts\doctor.py

# 离线校验仓库完整性（不联网、不调用 CAD、不写文件）
& "$env:USERPROFILE\.dsh\cad-tools\venv-mech\Scripts\python.exe" scripts\validate_repo.py

# 计算脚本回归测试
$env:PYTHONUTF8 = "1"
& "$env:USERPROFILE\.dsh\cad-tools\venv-mech\Scripts\python.exe" -m unittest discover -s tests -v
```

`doctor.py` 不会自动安装或修改任何东西：只有 Python 版本/技能缺失/预设文件损坏等硬性问题才 FAIL；缺少可选 CAD、报告或 FEA 包显示 WARN/SKIP，不影响基础功能。想查看机器可读结果可加 `--json`。Linux/macOS 把路径换成 `venv-mech/bin/python` 即可。

### 第 5 步：开始对话

```
按 GB/T 轨道，帮我设计一个 304 不锈钢悬臂支架：
载荷 2 kN、悬臂 300 mm，用 4 个 M10 螺栓固定在侧板，室内常温，小批量。
先做设计简报、方案权衡和强度/刚度/螺栓校核，再建三维草案和二维图草案。
```

## 可选：接入 SolidWorks / AutoCAD MCP

预设的 SolidWorks/AutoCAD 路线需要单独的 MCP 服务器。**这些服务器不包含在本仓库内**，请分别阅读并遵守其许可证与安全说明：

| MCP | 版本 / 许可 | 上游 | 适用 |
|---|---|---|---|
| `solidworks-mcp` | 0.22.0 / MIT | [hjbaard/SolidWorks-MCP](https://github.com/hjbaard/SolidWorks-MCP) | Windows 桌面 SolidWorks（作者在 2026 SP0.0 验证 15/15 自检） |
| `autocad-mcp-pro` | 1.8.1 / MIT | [U-C4N/Autocad-MCP](https://github.com/U-C4N/Autocad-MCP) | AutoCAD 实时 COM（DWG）或无界面 ezdxf（DXF，默认单位米，需显式设 mm）；作者在 AutoCAD 2021 验证 |

示例安装（建议各自独立 venv，具体依赖以上游 README 为准）：

```powershell
py -3.11 -m venv $env:USERPROFILE\.dsh\cad-tools\venv-solidworks
& $env:USERPROFILE\.dsh\cad-tools\venv-solidworks\Scripts\pip.exe install solidworks-mcp==0.22.0

py -3.11 -m venv $env:USERPROFILE\.dsh\cad-tools\venv-autocad
& $env:USERPROFILE\.dsh\cad-tools\venv-autocad\Scripts\pip.exe install "autocad-mcp-pro[com,pdf,office]==1.8.1"
```

在 DSH profile 的 `mcp-manager`（`config.servers`）中添加 stdio MCP，示例片段（将 `<...>` 换成你的实际绝对路径；不要覆盖已有的其他 servers）：

```yaml
servers:
  solidworks:
    transport: stdio
    command: '<USERPROFILE>\.dsh\cad-tools\venv-solidworks\Scripts\solidworks-mcp.exe'
    args: []
    env:
      PYTHONUTF8: '1'
      PYTHONIOENCODING: utf-8
    startupTimeoutMs: 60000
    toolCallTimeoutMs: 180000
    enabled: true
  autocad:
    transport: stdio
    command: '<USERPROFILE>\.dsh\cad-tools\venv-autocad\Scripts\autocad-mcp-pro.exe'
    args: ['--transport', 'stdio']
    env:
      PYTHONUTF8: '1'
      PYTHONIOENCODING: utf-8
      AUTOCAD_MCP_BACKEND: auto
      CAD_LAUNCH: never
      LOG_LEVEL: WARNING
      DISCOVERY_MODE: search
    startupTimeoutMs: 60000
    toolCallTimeoutMs: 180000
    enabled: true
```

重启 DSH 后在新会话验证：SolidWorks 先调用 `mcp__solidworks__get_status`；AutoCAD 用 `mcp__autocad__search_tools` 等。若出现 DSH 自带的 `auto-review: the pending native tool schema is missing or ambiguous`，先重启/新开会话重试；仍然复现则应报告为 DSH 运行时或动态工具兼容问题，**不要绕过 harness 门禁、不要循环重复调用**。MCP 服务器本身可以用上游自检或直接 MCP stdio 客户端独立验证。

**安全提示**

- 不要让两个 MCP 同时驱动同一个 SolidWorks 实例；`solidworks-mcp` 默认串行化调用。
- 先用新建/复制的文档做试验，保存到新路径，不覆盖生产图纸；确认当前活动文档后再写入。
- AutoCAD 的 `auto` 后端可能附着正在运行的 AutoCAD 并操作当前文档；无界面 `ezdxf` 后端不能导出 DWG，新建默认单位是 **米**，必须显式设为毫米并复查。
- AutoCAD MCP 内置模板/规则只有 ISO 与 ANSI/ASME，**没有 GB/T 模板或 GB/T 注册规则**；正式 GB/T 图纸需要你或制图工程师提供已审定的 `.dwt`/`.dxf` 模板。
- 上游 `wzyn20051216/solidworks-automation-skill` 在作者 SolidWorks 2026 SP0.0 上真机冒烟仅 17/20（孔切除方向问题），因此**本包不集成、不推荐作为当前默认路线**；详见自研技能中的 `references/solidworks-upgrade.md`。

## 验证与测试

本仓库把可复现的本地校验放在三层：

| 层次 | 命令 / 位置 | 覆盖内容 | 不覆盖 |
|---|---|---|---|
| 环境自检 `doctor.py` | `python scripts/doctor.py [--json]` | Python 版本、依赖导入、14 个技能目录、bundle 清单与 cordis 语法、Node 是否可用 | 不安装、不修改、不驱动 CAD、不验证许可证或标准原文 |
| 仓库完整性 `validate_repo.py` | `python scripts/validate_repo.py` | 必需文件、技能清单与 frontmatter、requirements 组、安装器安全静态检查、包版本与发布说明一致性 | 不联网，不验证第三方代码质量或计算正确性 |
| 回归测试 `tests/test_calculators.py` 与 `tests/test_repo.py` | `python -m unittest discover -s tests -v` | 6 个加固计算脚本的输入边界、状态元数据、`--project-code` 拒绝行为、UTF-8 输出、FEA 参数预检、仓库校验器与 doctor JSON | 非工程精度认证，不含商业 CAD/MCP 联调 |

仓库附带 `.github/workflows/ci.yml`：在 Ubuntu 与 Windows 上分别用 Python 3.10 / 3.11 / 3.12 安装 `requirements/thermal.txt`（含 `core` 与 pipe 测试所需的 CoolProp），运行校验器、22 个单元测试与 doctor。CI 是**离线计算/清单级**回归，不启动 SolidWorks、AutoCAD 或 MCP；商业 CAD 的真实行为仍需按本节实测记录和各自 MCP 自检验证。

## 使用示例

- **零部件设计**：“帮我设计一个 304 不锈钢悬臂支架……先给设计简报、强度/刚度/螺栓校核，再出模型和图纸草案。”
- **审图**：“这是我的 STEP 和装配图 PDF。按 GB/T 1182-2018 的几何公差、基准、缺尺寸和未注公差审一遍，按严重度给问题和修改建议。”
- **选型计算**：“这个输送机构需要多大扭矩的减速电机？给出已知条件、缺失输入、候选对比、寿命/惯量校核和选型表。”
- **机构综合**：“设计一个平面四杆机构，让末端走这个椭圆轨迹；给出杆长、传动角校验和极限说明。”
- **标准查新**：“这个项目走 GB/T，请列出需要的标准并标注年号与现行状态；不确定的不要编，告诉我到官方哪里核验。”
- **DFM**：“用 DFM/DFA 规则检查我这版钣金/机加图纸，指出成本驱动项和可执行的改法。”

更完整的工程检查清单见 `skills/mechanical-cad-engineering/SKILL.md` 与 `references/design-assurance.md`。

## 作者实测记录

> 以下为作者在 2026-12-17 至 2026-12-18 于 Windows 电脑上的本地实测摘要，**不是 CI 产物**，也不能替代你自己环境下的兼容性验证。

- **DSH 预设**：bundle 安装返回 `applied`，`preset-mechanical-engineer` 进入 active；在 DSH GUI 新建会话→模式选择器出现 **机械设计工程师**→选中后发送角色自检，回复明确以“机械设计工程师辅助角色、按 G0–G6 推进、生产发布与安全关键结论须合格工程师签核”作答。
- **SolidWorks 2026 SP0.0 + solidworks-mcp 0.22.0**：`--selftest` 15/15 PASS（真实 COM 调用）。覆盖新建零件、草图拉伸、深度修改、通孔、盲孔、圆角、旋转体、异型孔向导、螺纹、材料、镜像、刻字、删特征、STL/STEP 导出与回读、新建装配。结论仅限核心建模/测量/导出，不代表复杂装配、出图、运动、仿真已全面验收。
- **AutoCAD 2021 + autocad-mcp-pro 1.8.1**：实时 COM 路径可新建图形、创建直线/圆、保存 DWG；无界面 ezdxf 路径可创建实体并保存 DXF，不能导出 DWG，默认单位为米并已验证通过 `drawing_settings` 设为毫米。
- **计算技能（v1.1.0 本地复测）**：`scripts/doctor.py` 返回 PASS=21 / WARN=3 / SKIP=3 / FAIL=0（WARN 仅 reportlab、openpyxl、win32com 可选包未装；SKIP pydantic 与未设置的商业 CAD 环境）；`unittest` 的 24 项测试在作者 Windows/Python 3.11.7 全部通过（其中安装器回归 2 项；Ubuntu CI 无 PowerShell 时跳过 1 项，为 23 项；测试覆盖见上表；最终以你本机运行输出为准）。螺栓校核、尺寸链、材料筛选、CoolProp 物性、热流、线性 FEA 板、FMEA、拆解模板、CadQuery 参数化零件、计算书与平面连杆综合的既有冒烟记录保留。
- **安装器验证**：Windows PowerShell（`powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1`）与 Git Bash（`scripts/install.sh`）分别以临时目标目录验证 CheckOnly、首次安装 14/14、第二次安装后技能根目录仍只有 14 个新版目录（旧版 14 个目录位于同级 `skill-backups/<时间戳>/`，不在 DSH 扫描范围内）。`tests/test_installers.py` 将这两条重复安装路径纳入回归。没有在作者电脑上实际运行 `-InstallDeps` 全组安装（依赖包已分别验证可导入），请首次运行时以安装器输出为准。
- **v1.1.0 兼容性补丁**：以下 6 个上游计算类技能做了输入校验、状态元数据、数值边界与 UTF-8 输出加固：`machine-element-sizing`、`tolerance-stackup`、`material-selection`、`quick-fea`、`thermal-fluids-calc`、`engineering-calc-report`（其中 `calc_template.py` 还加了 import 无副作用与 `--out-dir`）。其余 7 个上游技能内容与上游一致。自研总控技能新增 `references/software-verification.md` 并更新 `G0–G6` 表述、版本说明与标准边界。详见 `THIRD_PARTY_NOTICES.md`。
- **上游归档**：BaratiLab/mechanical-engineering-skills 的 `main` 为 commit `119b1a946e2ea43784f5d045057b59757a1a7dd1`（2026-11-03）；上游 MIT 许可证见 `third_party/mechanical-engineering-skills-LICENSE.txt`。
- **未验证 / 已知限制**：DSH 动态工具在某些会话可能受 `auto-review: the pending native tool schema is missing or ambiguous` 影响；复杂 SolidWorks 装配/出图/运动/仿真、其他版本 SolidWorks/AutoCAD 兼容性、全部 GB/T 条款的年号/原文现行性未逐一核验；AutoCAD MCP 没有 GB/T 模板；CI 覆盖 Linux/Windows 与 Python 3.10–3.12 的 thermal+core 环境，首次运行结果与后续状态以 GitHub Actions 页面为准。使用前请自己复测。

## 标准与安全边界

- **不编造标准**：自研技能里的标准索引是离线参考，显式要求 Agent 在形成正式图纸/计算书前到全国标准信息公共服务平台（std.samr.gov.cn）、国家标准全文公开系统（openstd.samr.gov.cn）等官方渠道核验具体标准号、年份、现行/废止/代替状态和适用条款。未核实原文就标“未核”，不冒充已确认。
- **GB/T 不是唯一口令**：“走 GB/T”需要确定具体标准清单与合同/客户规范；出口项目或客户明确要求时切 ISO/ASME，但不能把 ASME 默认值直接当 GB/T 结论。
- **计算边界**：`quick-fea` 是线性小变形筛选，`machine-element-sizing` 是解析筛选（齿轮 Lewis 仅初筛，焊缝/焊条默认值偏美标，齿轮最终强度按 GB/T 3480 / ISO 6336）；传 `--project-code` 选择非 `screening` 项目标准时，这些脚本会明确返回 `NOT VERIFIED`，不会冒充按指定标准完成设计；`linkage-synthesis` 不含动力学等。脚本输出的 `SCREENING_PASS` 只表示筛选模型数值检查通过，不是设计批准。技能文件都写了硬限制。
- **风险领域**：压力容器（如 GB 150 / TSG 体系）、起重机械、车辆、医疗器械、防爆、人身安全相关机构等须走适用强制规范和持证/注册工程师审签，本包不做自动放行。
- **数据与保密**：向任何 AI/Agent 提交图纸、模型或工艺参数前，请遵守你所在组织的保密、出口管制与数据合规制度；敏感项目建议先脱敏或使用内部部署模型与私有工具链。

## 许可与第三方归属

- 本项目原创内容（Agent 预设、`mechanical-cad-engineering` 技能及其参考手册、脚本、文档）采用 **MIT License**，见 [LICENSE](LICENSE)。
- `skills/` 下 13 个来自 BaratiLab 的技能归原作者所有，采用上游 **MIT License**（Copyright (c) 2026 Amir Barati Farimani）。每个技能目录内均附上游 `LICENSE` 原文；来源、commit 与本地补丁见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- 本仓库不包含 `solidworks-mcp`、`autocad-mcp-pro` 的源码或二进制；它们由其各自上游按 MIT 等许可发布。SolidWorks、AutoCAD 是各自权利人的商标/产品，本项目与 Dassault Systèmes、Autodesk 无关联，未获其认证或背书。
- 技能内引用的论文、标准文本与第三方数据库归各自权利人所有；本仓库只提供索引与工作流说明，不重新分发标准正文。

## 回滚与卸载

- **DSH 配置**：如果配置了 undo 快照，可在改错后 `undo_list` → `undo_restore(mode="id", snapshot_id="...")` 回滚。快照只回滚配置/插件，不触碰 CAD 文件。
- **卸载预设**：在 DSH 插件管理里停用/移除 `@local/dsh-mechanical-engineer-preset`（或恢复安装前快照），然后重启 DSH。
- **卸载技能**：删除 `%USERPROFILE%\.dsh\skills\` 下对应的 14 个目录即可；`install.ps1` / `install.sh`（以及旧 wrapper）升级前把旧版本备份在 `%USERPROFILE%\.dsh\skill-backups\<时间戳>\*.bak-<时间戳>`，可按需恢复。备份刻意放在技能扫描目录之外，避免 DSH 把旧版也当成可加载技能；安装器不会删除备份，也不会改动 MCP 配置。

---

**交流与改进**：欢迎在 GitHub Issues 提交问题、兼容性报告或改进建议。提交问题时请附 DSH 版本、操作系统、Python 版本、CAD 软件版本与相关技能/MCP 版本，并先移除个人路径、许可证文件或敏感图纸信息。
