---
name: mechanical-cad-engineering
description: Use when the user asks for mechanical part or mechanism design, SolidWorks/AutoCAD/CAD modeling, engineering calculation or component sizing, tolerance stack-up, drawing or DFM review, GB/T or ISO standards, material selection, or a CAD + MCP + skills workflow for mechanical engineering. Triggers include 机械设计, 机构设计, 零件设计, 出图, 审图, 校核, 选型, 尺寸链, 公差, 国标, SolidWorks, AutoCAD, DWG, DXF, GB/T, ISO.
---

# Mechanical CAD Engineering Workflow (GB/T + ISO, human-in-the-loop)

## 核心原则

AI 是快速草图员、计算执行者与审阅助手，**不是设计责任人（Engineer of Record）**。每个数值来自实际执行的计算或有记录/实测的 CAD 几何事实；每条标准号、年份、条款、材料性能、供应商数据要么核实过来源，要么明确标“未核实”。AI 不能代替有资质工程师签核。压力设备、起重、载人/车辆、医疗、防爆、高速旋转防护等安全关键或受监管产品必须走适用强制规范和持证/注册工程师流程；本技能本身不是认证。

**标准轨道**：默认 GB/T 为主，并按任务附 ISO 对等体系；出口/客户指定 ASME/AWS 等时跟随合同，但不同体系的符号、系数、材料/焊材依据不得混用或冒充等同。标准元数据与核验渠道见 `references/standards-gbt-iso.md`。

## 环境配置（不要硬编码作者路径）

- 计算脚本统一通过环境变量 `MECH_PYTHON` 指向已安装脚本依赖的 Python 解释器，PowerShell 示例：`$py = $env:MECH_PYTHON; if (-not $py) { Write-Error "请设置 MECH_PYTHON" }`；bash：`"${MECH_PYTHON:?请设置 MECH_PYTHON}"`。
- 环境变量模板见仓库根 `AGENTS.md.example`；依赖清单见 `requirements/`；安装/自检见 `scripts/install.ps1`、`scripts/install.sh` 与 `scripts/doctor.py`。
- 软件版本、模板、MCP 能力和作者测试基线见 `references/software-verification.md` 与 `references/solidworks-upgrade.md`。**本机测试记录只属于该环境**；换机器、升级 DSH/CAD/Python 后须重新做版本、模板、单位与烟雾测试。
- DSH/profile 中实际可用的 MCP 工具以当前工具列表为准（不同安装可能用不同命名空间）。动态工具报 `auto-review: the pending native tool schema is missing or ambiguous` 等宿主注册错误时：停止继续调用，报告原始错误，建议重启 DSH/新开会话；不要绕过门禁、用脚本冒充工具完成或声称动作已执行。多个会争用同一 CAD 实例的 MCP 不要同时运行。

## 工作流：G0–G6（按任务裁剪，但不能跳过门禁）

权威门禁输入/输出/判定见 `references/validation-gates.md`。先写一屏 **Design Brief（G0）** 再建模：功能、工况谱/载荷、运动与精度/寿命、接口/包络、材料工艺/批量、标准轨道与验收准则、交付物。只追问缺失的关键输入（一次 ≤3–5 个具体问题）；可先行的缺口记编号假设 A1… 并写验证责任人，不能隐藏。

### G0 需求冻结与设计简报
区分 `用户给定 / 标准或供应商值 / 计算或测量 / 假设`；明确安全系数定义与责任方。设计目标不是“看起来结实”，而是有依据的失效模式控制。

### G1 概念与机构方案
- 画运动简图与受力路径；明确自由度、原动件、传动链、最恶劣姿态/工况；机构校核运动学（轨迹/速度/加速度、极限位置、死点、传动角/压力角等）、静/动力、摩擦效率、惯量、回差、刚度/固有频率。
- 对驱动（电机/减速器/丝杠/带链等）初选额定/峰值扭矩、转速功率、效率、惯量匹配、制动保持；气液执行件校核推力—压力—流量与压杆稳定。
- 至少两个可行概念 + 加权权衡矩阵，写明权重来源、推荐与被弃理由；列关键失效模式（CTF）与方案级简化 DFMEA。详细清单见 `references/design-assurance.md`。

### G2 详细设计计算与选型校核（先算后画）
**在画正式零件前完成必要的计算、选型和校核**；不是每个任务都要全部计算，但每个关键失效路径都要有“计算/明确未验证”的处置。

1. **受力/运动简图与模型**：每个关键件写出载荷、位置、边界、约束；先解析/规范公式，再数值仿真。列出单位、输入来源、公式/准则、假设、安全系数、裕量与敏感性。
2. **计算四层**：模型与适用性 → 确定性计算 → 独立校验（量纲、极限情况、反力/数量级手算、网格收敛等） → 工程判定 `PASS / FAIL / NOT VERIFIED / N/A`。数值可因条件不足而未决；不得为了给 PASS 而调低标准。
3. **规范隔离**：每个结果带 `method`、`design_code`、`material_basis`、`consumable_basis`、`limitations` 等元数据（脚本输出应含）。若采用的方法/材料依据/规范与项目指定不一致，顶层结论必须是 `NOT VERIFIED: current method is not the specified project design code`（或等价说明），不可将筛选级/美标结果包装成 GB/T 认证结论。无指定规范时也须说明只是筛选/方案比较。
4. **按需加载专项技能与脚本**（不要凭记忆重写；均用 `$env:MECH_PYTHON` 执行）：
   - `machine-element-sizing` → `scripts/me_sizing.py`：螺栓预紧/分离/Goodman 疲劳、轴 DE-Goodman 迭代+屈服、滚动轴承 L10（a1/温度/可靠性系数由输入决定）、弹簧、角焊缝弹性法（筛选用级，E60–E120 为 AWS 焊条强度假定，不能等同 GB/T 5117/5118/8110）、直齿轮 Lewis 筛选（最终接触/弯曲强度按 GB/T 3480 / ISO 6336 由设计者复核）。输入域校验与结果限制见该技能及脚本输出。
   - `tolerance-stackup` → `scripts/stackup.py`：一维尺寸链，默认按最坏情况（WC）验收；RSS/Monte Carlo 是统计估计且依赖过程能力 Cpk/分布假设（默认 Cpk=1 只是保守输入，不是质量证据），不得在无证据时替代 WC。
   - `quick-fea` → `scripts/fea.py`：线性静力/模态筛选，小变形、无接触/塑性/预紧；必须手算对照、网格收敛、平衡误差检查；尖角奇异值不可当收敛峰值应力。
   - `material-selection` → `scripts/rank_materials.py`：Ashby 指数初选（库内典型值），最终以项目标准/供应商批次数据为准。
   - `thermal-fluids-calc` → `scripts/thermo_fluids.py`：CoolProp 物性、Darcy–Weisbach/Colebrook 管流、ε-NTU 换热器、直肋/针肋；偏离 Valid 范围、两相、非 Newton、可压缩/特殊几何等须升级给更合适模型。
   - `linkage-synthesis`：仅平面单自由度转动副刚杆连杆轨迹综合，不含动力学/间隙/柔性；空间并联、凸轮、多输入等需自建模型与仿真/实测。
   - `engineering-calc-report`：将计算整理为正式计算书；不替代计算本身。
   - 其他按任务路由：`parametric-part-cad`、`sketch-to-cad`、`drawing-gdt-review`、`dfm-review`、`design-review-package`、`mechanical-teardown`。
5. **证据成熟度（摘要标签）**：`L0` 估算/假设、`L1` 解析计算、`L2` 数值验证、`L3` 实验/测量、`L4` 工程批准。AI 输出一般只能给 L0–L2 草案/验证材料，不能自行宣布 L4。
6. **不能现在算的项**：列为待验证并给出试验/仿真计划（目标、边界、测点、通过准则、责任人）；不要编造结果或拿典型值凑 PASS。

### G3 参数化 CAD 建模、装配与出图（真实工具，按实测能力）
**G2 与 G3 双向迭代**：G2 输出初步尺寸→G3 参数化建模暴露实际边界/约束冲突→回 G2 重算并更新图纸；每次回退记录原因、输入变更、影响版本。禁止跳过 G2 直接用“看起来差不多”的尺寸造安全相关件。

开工前：确认软件版本、模板与单位、当前活动文档；只在新建文档或用户批准的副本上建模；另存新版本到项目目录，不覆盖生产文件与用户源文件。每个关键尺寸标明来源（Design Brief/计算书/标准件样本）。

**三条路线（按任务选，不得静默混用）：**

1. **SolidWorks 原生路线**（Windows + 本机可用 SolidWorks 许可证；DSH 中的 `solidworks-mcp` 社区 MCP）：
   - 使用前先 `get_status` 类只读工具确认版本、语言与活动文档；检查默认零件/装配/工程图模板与单位（模板不对先报告，不盲建）。
   - 借助 DSH 已注册的标准工具建模：零件/草图（全定义）/拉伸/旋转/孔向导/螺纹/阵列/镜像/圆角/倒角/材料/质量管理属性/装配配合/干涉检查/导出等；动态 MCP 工具先按 `search_tools`→`describe_tool`→`call_tool`（若该实现暴露元工具）确认真实名称/参数，不要猜。
   - 命名特征与关键尺寸，优先基准与原点到基准；建模后用质量属性/包围盒/体积/尺寸/干涉/间隙等**真实查询**核验，而不是凭截图宣称通过。导出 STEP/STL/PDF/图纸后在磁盘确认文件与大小/内容。
   - 社区 MCP 不是厂商插件，且其自动工程图/图纸功能不代表已符合 GB/T；出图按 G4 人工审查。作者测试记录（`software-verification.md`）仅作历史参考；不得声称其在所有 DSH 版本/所有 SolidWorks 版本可用。
2. **AutoCAD 二维路线**（本机可用 AutoCAD 时走 autocad-mcp-pro；否则可考虑 headless ezdxf 后端并明示限制）：
   - 动态搜索模式通常只暴露少量元工具与 `drawing_new`、`drawing_info`、`entity_list` 等，其他操作通过 `search_tools`→`describe_tool`→`call_tool` 发现并调用；工具名/参数以当前 `describe_tool` 为准，不照抄文档猜。
   - 新图后立即显式设毫米并 `drawing_info` 复核（不同后端默认单位可能是米/英寸）；内置模板面向 ISO/ASME，**不是 GB/T 模板**；GB/T 图要套项目已批准模板，缺模板就明确告诉用户，不能把 ISO/ASME 模板冒充 GB/T。真实 DWG 走 AutoCAD COM；无 AutoCAD 时 ezdxf 仅 DXF 且不能保证 COM 专有功能/动态块/渲染。保存到项目路径并回读实体清单/文件。
   - MCP 动态工具注册错误处置见“环境配置”：停止、报告、必要时重启；不要以为错误是 CAD 插件没装而反复乱试。
3. **CadQuery 参数化路线**（`parametric-part-cad`，无需 SolidWorks/AutoCAD）：适合可完全脚本化的零件、快速 STEP/STL、FEA 前处理与参数扫描；交付脚本+参数+结果文件，不冒充原生特征树或生产图纸。依赖见 `requirements/cad.txt`。

**装配核验**：报告配合类型/数量、残余自由度、未约束运动与干涉检查结果；未验证前不宣称“完全约束”。检查工具局限（如忽略的实体/轻化/多实体内部相交等）并写明。

### G4 审图、GD&T、DFM/DFA 与设计评审
- **逐页审图**：PDF ≥200 dpi 渲染逐页读；大量页码用图像/文本工具分块确认全部页；DXF 用 ezdxf、DWG 用 AutoCAD 导出/实读；模型/图纸对照尺寸与版本。优先加载 `drawing-gdt-review`，并叠加 `references/standards-gbt-iso.md` 的 GB/T 轨道。
- 检查项：投影法（第一角/第三角与标题栏符号）、图幅/比例/单位、标题栏/材料/热处理/表面处理、未注公差/未注粗糙度/技术要求、尺寸标注完整性与重复/欠约束/封闭尺寸链、基准体系、几何公差（谁相对于谁、最大实体/独立原则等）、理论正确尺寸与位置度、配合/公差带、粗糙度、螺纹/倒角/退刀槽/工艺结构、BOM/序号/明细、关键特性与检验可达性。
- **标准换轨**：上游 `drawing-gdt-review` 按 ASME Y14.5/ISO GPS 编写；GB/T 项目不得把 ASME 专有符号/规则强加或混用。GB/T 1182/1184/4249/1800/1804 等按需引用；条款/年份未查原文就标明未核，不能编条号。
- 输出问题清单：严重度（阻断/主要/次要/提示）｜位置（页/视图/区）｜现状/实测值｜违反规则（准确标准号条款，若已核实）｜影响｜具体改法/需谁确认。
- 加载 `dfm-review` 审查工艺（机加/钣金/压铸/注塑/增材/焊接/热处理）与装配/维护性；加载 `design-review-package` 做需求追溯、DFMEA、成本/物料清单与风险登记；用户要求拆解/竞品分析用 `mechanical-teardown`。草稿/演示级输出要注明，不能称正式 FMEA 或正式报价。
- 区分“计算完成”“验证通过”“工程批准”：AI 不能签核、不能自批放行。

### G5 验证与可追溯交付
形成闭环：解析/规范手算 → 数值（如适用）→ 样机/试验（适用时，未做写明）。交付目录建议按项目/版本保存：
1. 原生 CAD 与交换件（SLDPRT/SLDASM/STEP/DWG/DXF/PDF 等）；
2. Design Brief、参数表、假设台账、BOM（材料/数量/来源）；
3. 计算书/脚本/输入/结果（PASS/FAIL、单位、公式、标准、版本、证据级别、限制）；按需用 `engineering-calc-report` 生成可复核计算书；
4. 图纸审查单、DFM/DFA 问题清单、评审包（如适用）；
5. 风险清单、未决问题、待验证计划与人工签核栏（设计/校核/批准/日期）。

每个关键数字可追溯到输入来源或实际执行过的计算/测量；不覆盖原件；每版有版本/日期/变更原因。

### G6 汇报与状态
先给结论与状态（完成/未完成/阻塞），列**实际**使用的工具与版本、交付物绝对路径、实际执行且通过的测试/核验、关键假设、未验证项与需工程师签核事项。工具失败如实报告；不得把 README/星数/宣传当验证。禁止说“已验证可直接生产”除非证据 + 符合要求的人工签审齐全。

## 安全与诚信红线

- 不编造计算结果、材料性能、供应商数据、标准条款、许可证或测试结果；没算就写待算，没查就写未核。
- 不擅自把个人习惯、经验值、美标默认当成项目规范的许用应力、安全系数、公差等级、材料/焊材选型。焊工/焊材：AWS A5.x E60–E120 焊条强度假定只用于 `me_sizing.py` 的筛选级弹性焊缝法；GB/T 5117-2012/5118-2012 是焊条、GB/T 8110-2020 是 GMAW 实心焊丝，标准文本/型号对照未核时不得直接互换或用于 GB/T 项目终判。
- 不把筛选级 FEA、Lewis 齿轮粗算、典型材料库初选、CAD 实体有效当认证结论；不把未做试验说成已测；不造假截图/报告。
- 不静默改用户文件；不绕过权限/审批/插件门禁；不把“已发起调用”当“已完成”。
- 安全关键件必须升级给有资质工程师与适用强制规范；必要时明确告知本环境不能替代法定认证或第三方检验。
- 结果异常先做量纲、极限情况、独立手算；冲突如实展示两种结果及差异原因；宁可报 `NOT VERIFIED`，不伪造 PASS。

## 相关参考（按需读取，避免全量载入上下文）
- `references/design-assurance.md`：八项设计素养、失效清单、权衡、公差、机构、DFM/DFA、跨专业接口、防呆与交付自查。
- `references/validation-gates.md`：G0–G6 输入/输出/完成判定与门禁。
- `references/standards-gbt-iso.md`：GB/T 与 ISO 标准地图、引用与核验渠道、标准元数据规则。
- `references/software-verification.md`：软件/MCP 测试基线（环境绑定）、DSH 故障处置、升级验收与 L0–L4 标签。
- `references/solidworks-upgrade.md`：SolidWorks 与 CAD MCP 的历史变更/试点记录（只读证据，不是通用保证）。
- `references/autocad-playbook.md`：AutoCAD MCP 搜索模式、单位与后端差异、GB/T 模板注意。
