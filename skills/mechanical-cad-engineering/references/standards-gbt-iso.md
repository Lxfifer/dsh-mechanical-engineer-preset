# GB/T + ISO standard map for mechanical design (reference index)

> **Status of this file（最后整理 2026-12-18）。** 这是用于路由和检查表的离线索引，不是实时有效性数据库。除下方“已核元数据记录”明确列出的条目外，其他编号/年份/名称均为待核验的历史索引，**未建立逐条现行性证据，也未读过条款原文**。在把标准写入图纸、计算书或客户文件前：到全国标准信息公共服务平台 (https://std.samr.gov.cn/) 核对标准号+年份+中文名称+状态（现行/废止/被代替/即将实施）+归口/实施日期；在国家标准全文公开系统 (https://openstd.samr.gov.cn/bzgk/gb/) 阅读适用条款（若可公开获取）；否则标“标准号待核/条款原文未核”。不得引用未读条款或编造条号、表号、数值；“只查到平台摘要”与“已读标准原文”是不同证据等级。若存在新版，按现行版并记录替代关系。

### 标准条目元数据结构（引用或写入报告时至少给全可证实项）

`标准号与年份 / 中文准确名称 / 发布与实施日期 / 状态 / 适用对象与工艺范围 / 与 ISO、ASME、AWS 等的关系（如 IDT、MOD、NEQ，仅在有官方证据时填写）/ 官方来源 URL / 最后核验日期 / 是否已核对原文条款`。缺失项写“待核”，不推测。没有官方证据时不要写“等同采用/修改采用”；标准号相近不代表可替换。

### 已核元数据记录（2026-12-18，仅平台检索摘要，未读全文）

| 标准号 | 官方名称 | 状态与日期 | 适用范围（据平台摘要） | 官方核验链接 | 未核项 |
|---|---|---|---|---|---|
| GB/T 5117-2012 | 非合金钢及细晶粒钢焊条 | 现行；2012-11-05 发布，2013-03-01 实施；平台记录 2026-11-09 复审继续有效 | 适用于抗拉强度小于 570 MPa 的非合金钢及细晶粒钢焊条 | https://std.samr.gov.cn/gb/search/gbDetailed?id=71F772D7E11FD3A7E05397BE0A0AB82A | 条款、型号分类表与具体焊条型号原文未读；不得直接等同 AWS E60–E120；未核与其他标准的采用关系 |
| GB/T 5118-2012 | 热强钢焊条 | 现行；2012-11-05 发布，2013-03-01 实施 | 适用于焊条电弧焊用热强钢焊条 | https://std.samr.gov.cn/gb/search/gbDetailed?mode=p&id=9oRz8jZ26rs%3D | 条款、型号与化学成分/力学性能表原文未读；不得直接等同 AWS E60–E120 |
| GB/T 8110-2020 | 熔化极气体保护电弧焊用非合金钢及细晶粒钢实心焊丝 | 现行；2020-11-19 发布，2021-06-01 实施；归口 SAC/TC55 | 适用于熔敷金属最小抗拉强度要求值不大于 570 MPa 的气体保护电弧焊用非合金钢及细晶粒钢实心焊丝（GMAW 实心焊丝） | https://std.samr.gov.cn/gb/search/gbDetailed?id=B4C25880C49C1CB3E05397BE0A0A92D0 | 具体焊丝型号、保护气体与工艺匹配、与 ISO 14341 的采用关系未核；不是药皮焊条标准 |

> 仅上述三条做过平台元数据检索（未读原文）。其他标准条目在本版中维持“待核验索引”状态；不要因为出现在表中就认为已实时核验或与 ISO/ASME 等同。

## 1. How to choose the standard track

| Project signal | Default track | Notes |
|---|---|---|
| Domestic Chinese customer, drawings marked GB/T, Chinese material grades | GB/T | Cite GB/T numbers with year; GB 50017/CECS etc. only when the structure type is actually covered |
| Export, customer says ISO / CE / non-Chinese | ISO | Check whether GPS, tolerances and material equivalents were contractually adopted |
| Customer says ASME Y14.5 / ASME drawing | ASME | Use drawing-gdt-review's ASME mode, not GB/T |
| "GB/T" only, no scope | Ask | GB/T is a label for recommended national standards, not one acceptance code. Confirm product type, material, load case, standard list |

GB/T and ISO are often aligned but **not identical**; an IDT/MOD/NEQ relationship in the
front matter determines whether values can be transferred. Do not copy an ISO table
into a GB/T drawing without checking the Chinese edition. ASME Y14.5 (GD&T) and ISO GPS
have different default rules; never mix them in one drawing frame.

## 2. Drawing rules, sheets and CAD conventions

| Subject | GB/T (commonly cited edition) | ISO counterpart | Use / caution |
|---|---|---|---|
| Sheet sizes and layout | GB/T 14689-2008 技术制图 图纸幅面和格式 | ISO 5457 | A0–A4, margins, orientation, centring marks; check title-block position per template |
| Scales | GB/T 14690-1993 技术制图 比例 | ISO 5455 | Prefer stated preferred scales; never scale measuring off the print |
| Lettering | GB/T 14691-1993 技术制图 字体 | ISO 3098 series | CAD text style must be legible at print scale |
| Lines | GB/T 4457.4-2002 机械制图 图样画法 图线; GB/T 17450-1998 技术制图 图线 | ISO 128 series | Line type/width hierarchy per layer |
| Views | GB/T 4458.1-2002 机械制图 图样画法 视图 | ISO 128-3 etc. | Projection method comes from the title-block symbol |
| Section / cut views | GB/T 4458.6-2002 机械制图 图样画法 剖视图和断面图 | ISO 128 series | Hatching, cutting-plane labels |
| Isometric views | GB/T 4458.3-2013 机械制图 轴测图 | ISO 5456-3 | Optional illustrative views |
| Dimensions | GB/T 4458.4-2003 机械制图 尺寸注法 | ISO 129-1 | Units mm unless otherwise stated; datum/functional dimensioning preferred |
| Tolerance and fit indication | GB/T 4458.5-2003 机械制图 尺寸公差与配合注法 | ISO 129-1 / ISO 14405 series | Do not mix limit/basic-size systems silently |
| Part numbering in assemblies | GB/T 4458.2-2003 机械制图 装配图中零、部件序号及其编排方法 | ISO 6433 | Balloons + parts list |
| Threads and fasteners | GB/T 4459.1 (螺纹及螺纹紧固件表示法, check current edition) | ISO 6410 etc. | Use Chinese thread callouts for GB/T drawings |
| Title block | GB/T 10609.1-2008 技术制图 标题栏 | ISO 7200 | Must carry drawing title, number, material, mass/scale, projection symbol, designer/checker/approver/date, standard/version; company template may extend |
| Parts list / BOM | GB/T 10609.2-2009 技术制图 明细栏 | — | Position/magnitude per standard; BOM from CAD must be reconciled |
| Mechanical CAD drawing rules | GB/T 14665-2012 机械工程 CAD制图规则; GB/T 18229-2000 CAD工程制图规则 | — | Layer names/colors/line widths/text heights recommended for Chinese mechanical CAD; inspect actual template instead of assuming AutoCAD defaults meet it |
| Simplified representation | GB/T 16675.1-2012 技术制图 简化表示法 第1部分：图样画法; GB/T 16675.2-2012 第2部分：尺寸注法 | ISO 128-30 etc. | Only where the standard permits |

**Projection:** GB/T mechanical drawings commonly use first-angle projection; ISO
allows first or third depending on the drawing standard, and ASME commonly uses
third-angle. The decisive evidence is the title-block symbol. If the template has no
projection symbol, raise it as a Major drawing issue before approving.

## 3. Fits, tolerances, surface texture, GD&T

| Subject | GB/T (commonly cited edition) | ISO counterpart | Use / caution |
|---|---|---|---|
| Limits & fits basis | GB/T 1800.1-2020 and GB/T 1800.2-2020 产品几何技术规范(GPS) 线性尺寸公差ISO代号体系 | ISO 286-1/-2 | Fundamental deviations, IT grades, limits tables |
| Selection of tolerance classes/fits | GB/T 1801-2009 产品几何技术规范(GPS) 极限与配合 公差带和配合的选择 | ISO 1829 / ISO 286 | Preferred fits; verify hole-basis/shaft-basis |
| General tolerances (linear/angular) | GB/T 1804-2000 一般公差 未注公差的线性和角度尺寸的公差 | ISO 2768-1 | Classes f/m/c/v; drawing must state class (e.g. GB/T 1804-m). Do not omit statement |
| General tolerances (geometrical) | GB/T 1184-1996 形状和位置公差 未注公差值 | ISO 2768-2 | Classes H/K/L; verify interaction with functional GD&T |
| GPS fundamentals | GB/T 4249-2018 产品几何技术规范(GPS) 基础 概念、原则和规则 | ISO 8015 | Default independency principle etc.; do not impose ASME rule #1 automatically on GB/T/ISO GPS |
| Geometric tolerancing (GD&T) | GB/T 1182-2018 产品几何技术规范(GPS) 几何公差 形状、方向、位置和跳动公差标注 | ISO 1101:2017 | Symbols, modifiers, datum references |
| Maximum/minimum material requirements | GB/T 16671-2018 产品几何技术规范(GPS) 几何公差 最大实体要求、最小实体要求和可逆要求 | ISO 2692 | MMVC/MMR, LMR, RFS/Ⓜ modifiers; ASME-specific rules need care |
| Datum and datum system | GB/T 26999 (产品几何技术规范（GPS） 基准和基准体系 — verify edition) | ISO 5459 | Datum feature selection, common datums, datum targets |
| Surface texture symbols | GB/T 131-2006 产品几何技术规范(GPS) 技术产品文件中表面结构的表示法 | ISO 1302 | Ra/Rz etc.; symbol must point to surface or be on feature frame |
| Surface roughness parameters/values | GB/T 1031-2009 产品几何技术规范(GPS) 表面结构 轮廓法 表面粗糙度参数及其数值; GB/T 3505-2009 terms/definitions | ISO 4287 / ISO 21920 series | Verify which parameter series the drawing uses |
| Verification of geometrical tolerances | GB/T 1958-2017 产品几何技术规范(GPS) 几何公差 检测与验证 | ISO 14253 series | Inspection method must be capable; CMM etc. |
| Tolerance stack-up method | No single mandatory GB/T method | — | Use tolerance-stackup (1-D worst-case/RSS/MC) as an analysis tool, not a standard |

**Rules of thumb for the reviewer (not substitutes for the standard):**
- Every functional requirement needs a datum, tolerance and (where relevant) material
  condition modifier; every datum must be reachable/measurable.
- Do not double-dimension a feature by both a location tolerance and an ambiguous
  coordinate dimension without a clear functional scheme.
- Convert position Øt to ±t/2 radial only when the chain is radial and the modifier
  permits; with MMC, bonus tolerance depends on actual size — model separately.
- General tolerances do not override explicitly toleranced dimensions.
- Roughness values must be manufacturable by the specified process and measurable.

## 4. Materials and heat/surface treatment

| Material family | GB/T / GB standards (commonly cited) | Notes |
|---|---|---|
| Carbon structural steel | GB/T 700-2006 碳素结构钢 (Q195/Q215/Q235/Q275) | Weldability/impact requirements depend on grade and thickness; not all Q235 is equal |
| High-quality carbon steel | GB/T 699-2015 优质碳素结构钢 (08F/10/20/35/45 etc.) | Typical for shafts/gears after heat treatment; select by hardenability and section size |
| Alloy structural steel | GB/T 3077-2015 合金结构钢 (40Cr, 42CrMo, 20CrMnTi, 38CrMoAl etc.) | Heat-treatment condition must be specified; mechanical properties depend on ruling section |
| Low-alloy high-strength steel | GB/T 1591-2018 低合金高强度结构钢 | For welded structures; match welding consumables and toughness |
| Stainless steel grades | GB/T 20878-2007 不锈钢和耐热钢 牌号及化学成分 | 304 = 06Cr19Ni10; 316L = 022Cr17Ni12Mo2 (check exact edition); do not call 304 a strength grade |
| Stainless plate/sheet | GB/T 3280-2015 不锈钢冷轧钢板和钢带; GB/T 4237-2015 不锈钢热轧钢板和钢带 | Condition (2B/BA/No.1), thickness tolerances, flatness matter |
| Stainless bar | GB/T 1220-2007 不锈钢棒 | Machining/heat-treatment condition |
| Wrought aluminium alloys | GB/T 3190-2020 变形铝及铝合金化学成分; GB/T 3880 series 一般工业用铝及铝合金板、带材 | Temper (T6/T651 etc.) controls strength; verify plate/sheet standard edition |
| Grey cast iron | GB/T 9439-2010 灰铸铁件 | Grade by tensile strength; casting section sensitivity |
| Ductile iron | GB/T 1348-2019 球墨铸铁件 | Grade by tensile strength/elongation (e.g. QT500-7) |
| Hardness testing | GB/T 230.1-2018 金属材料 洛氏硬度试验; GB/T 231.1-2018 布氏硬度; GB/T 4340.1-2009 维氏硬度 | Test method standards, not acceptance limits; acceptance comes from drawing/process spec |
| Tensile testing | GB/T 228.1-2021 金属材料 拉伸试验 第1部分：室温试验方法 | Gives method; material values from product standard/supplier cert |
| Typical heat treatments | quenching & tempering, carburizing, nitriding, induction hardening | Choose by core properties, case depth, distortion and machined allowance; do not write a hardness without specifying test location/method |
| Typical surface treatments | anodizing, zinc plating, electroless nickel, black oxide, passivation | For stainless in chlorides, qualify grade/surface per application; salt-spray hours are not a universal corrosion guarantee |

Material-screening database values in the bundled skill are typical handbook values,
not supplier-certified minima. For final design use the purchase specification's
minimum yield/tensile values at the relevant thickness/temper, and record the source
(GB/T product standard table or supplier datasheet).

## 5. Fasteners, keyed joints, bearings, springs, gears

| Subject | GB/T series (commonly cited) | ISO / other | Notes |
|---|---|---|---|
| Thread basic dimensions | GB/T 196-2003 普通螺纹 基本尺寸; GB/T 197-2018 普通螺纹 公差; GB/T 193-2003 普通螺纹 直径与螺距系列 | ISO 965 / ISO 261 / ISO 262 | Metric coarse/fine thread designations |
| Hex bolts | GB/T 5782-2016 六角头螺栓; GB/T 5783-2016 六角头螺栓 全螺纹 | ISO 4014 / ISO 4017 | Partial vs full thread |
| Socket head cap screws | GB/T 70.1-2008 内六角圆柱头螺钉 | ISO 4762 | Property class/dimensions |
| Hex nuts | GB/T 6170-2015 1型六角螺母 | ISO 4032 | Pair with bolt property class |
| Plain washers | GB/T 97.1-2002 平垫圈 A级 | ISO 7089 | Hardened washers for high-strength structural bolting are a different standard |
| Spring lock washers | GB/T 93-1987 标准型弹簧垫圈 | — | Not a substitute for a properly designed preloaded joint |
| Mechanical properties — bolts/screws | GB/T 3098.1-2010 紧固件机械性能 螺栓、螺钉和螺柱 | ISO 898-1 | Property classes 4.6/8.8/10.9/12.9 etc.; values depend on diameter |
| Mechanical properties — nuts | GB/T 3098.2-2015 紧固件机械性能 螺母 | ISO 898-2 | Nut property class/style matching |
| Stainless fasteners | GB/T 3098.6 (紧固件机械性能 不锈钢螺栓、螺钉和螺柱 — verify current edition) | ISO 3506-1 | Austenitic grades e.g. A2-70/A4-80; galling/seizure risk; strength lower than steel 8.8 |
| Parallel keys and keyways | GB/T 1096-2003 普通型 平键; GB/T 1095-2003 平键 键槽的剖面尺寸 | ISO 2491 / ISO 773 | Key shear/bearing check is in machine-element-sizing; verify shaft weakening |
| Rolling bearings — boundary dimensions | GB/T 276-2013 深沟球轴承 外形尺寸; GB/T 297-2015 圆锥滚子轴承 外形尺寸; GB/T 292 (角接触球轴承 外形尺寸); GB/T 288 (调心滚子轴承 外形尺寸) | ISO 15 / ISO 355 etc. | Verify current edition per type before citing |
| Bearing rating life | GB/T 6391 (滚动轴承 额定动载荷和额定寿命) | ISO 281 | machine-element-sizing L10 is a basic ISO 281-style calculation; modified life needs a/M factors and lubrication data |
| Bearing static load rating | GB/T 4662 (滚动轴承 额定静载荷) | ISO 76 | Verify edition |
| Coil springs | GB/T 1239 series (冷卷圆柱螺旋弹簧技术条件); GB/T 2088 (拉伸弹簧尺寸及参数); GB/T 2089 (压缩弹簧尺寸及参数) | ISO 2162 etc. | Verify series parts/current editions; sizing formulas in machine-element-sizing are handbook screening |
| Spur/helical gear accuracy | GB/T 10095 series (圆柱齿轮 精度制) | ISO 1328 series | Flank tolerance grades; verify applicable part |
| Gear load capacity | GB/T 3480 series 直齿轮和斜齿轮承载能力计算 | ISO 6336 series | Final rating requires contact/bending/load factors; bundled machine-element-sizing gives **Lewis screening only** |
| Gear basic rack | GB/T 1356 圆柱齿轮 标准基本齿条齿廓 | ISO 53 | Verify edition |

### Design methods that are not automatically GB/T rules
- **machine-element-sizing** uses Shigley-style bolt factors, shaft fatigue
  (DE-Goodman/Gerber etc.), basic bearing L10, Wahl-corrected spring stress, fillet
  weld elastic method and Lewis gear bending. Those are recognized textbook screening
  methods, not a certified GB/T design appraisal. For final design confirm the
  company design manual/customer standard; e.g. GB/T 3480/ISO 6336 for gears,
  GB/T 6391/ISO 281 for bearings.
- **Weld electrodes in the script default to E70 (AWS).** For GB/T drawings use
  the project's WPS/WPQR and applicable GB/T product standards. **GB/T 5117-2012
  (非合金钢及细晶粒钢焊条) and GB/T 5118-2012 (热强钢焊条) are covered-electrode
  standards; GB/T 8110-2020 is solid wire for GMAW — not interchangeable product
  categories.** The script's AWS A5.x E60–E120 electrode-strength assumption and
  0.30·Sut elastic fillet allowance are a textbook/AWS-style **screening** method,
  not a GB/T-recognized weld appraisal, not a direct electrode classification
  conversion, and must not be reported as PASS for a GB/T project. With
  `--project-code` different from the method basis the script must return
  `NOT VERIFIED: current method is not the specified project design code`.
  Weld design/qualification/ fatigue is outside the skill's sign-off scope.
- **Structural steel buildings:** GB 50017-2017 钢结构设计标准 is applicable to
  building steel structures, not a universal mechanical bracket code. Stainless
  structures: CECS 410:2015 不锈钢结构技术规程 is an association standard, not a GB/T.
  Apply only after confirming the structure/product falls within its scope and the
  contract adopts it.
- **Pressure equipment:** GB 150.1~150.4-2011 压力容器 (mandatory GB, not GB/T) and
  TSG special-equipment safety regulations; design/authorization requires qualified
  personnel. Do not use generic mechanical screening for pressure-boundary sign-off.
- **Lifting, cranes, lifts, rotating machinery, vehicles, medical devices:** use the
  applicable product safety standard/regulation and a qualified engineer. This index
  does not cover those certification routes.

## 6. Welding and drawing annotation

| Subject | GB/T / GB (commonly cited) | ISO counterpart | Notes |
|---|---|---|---|
| Welding symbols | GB/T 324-2008 焊缝符号表示法 | ISO 2553 | Basic symbols, arrow, reference line, supplementary symbols |
| Weld symbol dimensions/scale/simplification | GB/T 12212-2012 技术制图 焊缝符号的尺寸、比例及简化表示法 | ISO 2553 | — |
| Welding process numbers | GB/T 5185-2005 焊接及相关工艺方法代号 | ISO 4063 | Numeric process codes (e.g. 135 MAG, 141 TIG) |
| Recommended grooves | GB/T 985.1-2008 气焊、焊条电弧焊、气体保护焊和高能束焊的推荐坡口; GB/T 985.2-2008 埋弧焊的推荐坡口 | ISO 9692 series | Joint preparation must match process |
| Covered electrodes | GB/T 5117-2012 非合金钢及细晶粒钢焊条; GB/T 5118-2012 热强钢焊条（均已核平台元数据，未读原文） | ISO 2560 / ISO 3580（采用关系待核） | 焊条；不得直接等同 AWS E70；型号、牌号与用途须查标准原文/项目 WPS |
| Solid wire for GMAW | GB/T 8110-2020 熔化极气体保护电弧焊用非合金钢及细晶粒钢实心焊丝（已核平台元数据，未读原文） | ISO 14341（采用关系待核） | 实心焊丝，不是焊条；必须匹配母材、保护气体、位置；具体型号查原文/供应商证书 |
| Weld quality levels | GB/T 19418-2003 钢的弧焊接头 缺陷质量分级指南 (verify edition) | ISO 5817 | Acceptance levels require project/standard selection |

## 7. Official verification portals (check before quoting)

- 全国标准信息公共服务平台 — https://std.samr.gov.cn/ — search by standard number/title;
  check 状态 (现行/即将实施/废止), 代替标准, 归口部门, 实施日期.
- 国家标准全文公开系统 — https://openstd.samr.gov.cn/bzgk/gb/ — official online
  full-text for many GB/GB/T; some standards are not publicly available or only
  provided by publisher. Use for scope and clause reading, not PDF redistribution.
- 国家市场监督管理总局 — https://www.samr.gov.cn/ — regulations, mandatory standards,
  special equipment safety technical specifications.
- ISO Online Browsing Platform — https://www.iso.org/obp/ui/ — title/status/scope
  and terms; full text purchase/licence may be required.
- ASME codes & standards — https://www.asme.org/codes-standards — only when the
  contract specifies ASME.
- For standards not reachable from this environment: report the portal/edition as
  unchecked. Do not silently rely on memory for a clause or a numerical table.

## 8. Verification log（仅记录实际做过的核验动作）

- 2026-12-18：通过上述全国标准信息公共服务平台页面检索，核对 GB/T 5117-2012、GB/T 5118-2012、GB/T 8110-2020 的标题、状态、日期、归口/适用范围摘要；**未下载或阅读标准全文，未核任何具体条款/表号/型号对照，也未核实 ISO 采用关系**。其余标准继续标“待核验索引”；本记录不构成标准符合性认证。
