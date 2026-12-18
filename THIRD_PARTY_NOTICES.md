# Third-Party Notices

本仓库包含以下第三方开源内容，按原许可证分发。原始许可证全文一并保留在对应目录中。

## BaratiLab/mechanical-engineering-skills

- **来源**：<https://github.com/BaratiLab/mechanical-engineering-skills>
- **上游版本**：`main` 分支，commit `119b1a946e2ea43784f5d045057b59757a1a7dd1`（2026-11-03T14:12:27Z），作者归档于 2026-12-17。
- **许可证**：MIT，Copyright (c) 2026 Amir Barati Farimani。全文见 `third_party/mechanical-engineering-skills-LICENSE.txt`；每个随包分发的技能目录内也各有一份 `LICENSE`。
- **本包收录的 13 个技能**：
  - `design-review-package`
  - `dfm-review`
  - `drawing-gdt-review`
  - `engineering-calc-report`
  - `linkage-synthesis`
  - `machine-element-sizing`
  - `material-selection`
  - `mechanical-teardown`
  - `parametric-part-cad`
  - `quick-fea`
  - `sketch-to-cad`
  - `thermal-fluids-calc`
  - `tolerance-stackup`
- **上游完整技能集**共 33 个；本包仅收录上列 13 个。其中 7 个保留上游内容（仅可能存在换行符差异），6 个计算类技能在 v1.1.0 做了本地工程加固（详见下）。
- **本地补丁说明**：
  - `machine-element-sizing`：`scripts/me_sizing.py` 增加输入数值/几何边界校验、`--project-code`（非 `screening` 标准明确返回 `NOT VERIFIED`，不冒充按该标准设计）、`status`/`evidence_maturity`/`limitations` 等审计元数据与 UTF-8 输出；`SKILL.md` 同步说明筛选边界。
  - `tolerance-stackup`：`scripts/tolerance_stackup.py` 拒绝非法数值、零公差与非法分布参数，稳健化 RSS/Monte Carlo，输出 `SCREENING_ONLY` 与设计标准字段；`SKILL.md` 更新说明。
  - `material-selection`：`scripts/rank_materials.py` 处理各向异性/零热膨胀材料、空可行集、非法 `--top` 与缺失值，输出筛选级状态元数据。
  - `quick-fea`：`scripts/fea_check.py` 在网格划分前校验 `--E`、`--nu`、`--force`、`--density`、`--fixed-face` 等输入；`SKILL.md` 更新边界说明。
  - `thermal-fluids-calc`：`scripts/thermo_fluids.py` 增加管道/翅片几何与正值检查、换热器温差不交叉与 `effectiveness` 合理范围校验，拒绝向结果写入 NaN/inf；`SKILL.md` 更新说明。
  - `engineering-calc-report`：`scripts/calc_template.py` 对上游的修改包括：显式 UTF-8 写 JSON/Markdown 与配置 stdout；import 无文件副作用；新增 `--out-dir`；`SKILL.md` 同步说明。
  - 上述补丁保持上游算法主体与公式不变，仅加强输入校验、状态/限制披露与输出稳健性；上游原作者不对这些本地修改或由此产生的结论负责。具体数值行为以仓库 `tests/test_calculators.py` 为准。
  - `skills/mechanical-cad-engineering/` 及 Agent 预设、README、安装脚本为本项目原创内容，不属于 BaratiLab 上游作品。
  - 上游技能内的 `SKILL.md` 中可能仍保留其原始示例路径（如 `~/.claude/skills` 或通用相对路径）；在 DSH 中运行时，技能由 DSH 按名称加载，脚本用 `skills/<技能名>/scripts/` 相对路径定位即可。示例命令里的 `python` 请替换为你本机装有依赖的解释器。

## DSH 标准工具插件

`cordis.patch.yml` 中的预设引用了 DeepSeek Harness 自带的标准 Agent 工具插件（如 `@deepseek-ai/dsh-persona`、`@deepseek-ai/dsh-tool-bash` 等）。这些插件不随本仓库分发，其许可证与使用条款以所安装的 DeepSeek Harness 版本及其依赖为准。

## 未包含的第三方软件

以下软件/服务未被本仓库打包，仅作为可选集成在文档中提及：

- `solidworks-mcp` 0.22.0 — <https://github.com/hjbaard/SolidWorks-MCP>（MIT）。SolidWorks 为 Dassault Systèmes SolidWorks Corporation 的产品。
- `autocad-mcp-pro` 1.8.1 — <https://github.com/U-C4N/Autocad-MCP>（MIT）。AutoCAD 为 Autodesk, Inc. 的产品。
- 各种 Python 计算依赖（numpy、scipy、CadQuery、gmsh、scikit-fem、CoolProp 等）由用户按各自许可证单独安装。

本项目与上述 CAD 厂商及 MCP 上游均无隶属或背书关系；使用第三方软件须遵守其许可证。
