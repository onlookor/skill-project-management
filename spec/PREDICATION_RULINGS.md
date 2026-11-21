# 谓词化 P1 待裁定项（下沉版）

**一句话**：能下沉的已经按层下沉到契约、配置或运行时；原先只剩三件必须由人拍板的事，已于 2026-11-18 裁定，本文据此定稿。

**分层口径**：**契约（schema）定形状；配置定本项目的取值域与阈值；运行时定缺失时怎么退化。**

**怎么读**：每条先看“归属层”表；标 **已裁** 的行是裁定结果，标 **排期** 的行不属于运行时。

**通则优先**：判定语义三档（越界=1 / 缺失=3 / 内部=4）已于 2026-11-21 裁定，写死在 §11。**本通则优先于具体条目的历史表述；与具体条目冲突时改条目，不改通则。**

**与计划的关系**：P1-1..P1-4 分别落 R1–R4 的契约与配置部分；P1-5 的 D6 回归依赖 R5。`T-184`（P0 非同源复核）与本文件并行，不互相替代。本文件不改变任何 schema，只定归属、默认值与裁定结果。

---

## 0. 下沉的硬条件（对 P1 全部生效）

1. **进配置锁**：凡下沉到配置的项，必须在 `config.lock.json` 的逐项摘要（`item_digests`）里有对应键；缺键按 `config_drift` 阻断。
2. **finding 带 `config_ref`**：任何读取下沉配置的判定，其 finding 必须携带 `config_ref`（`config_digest` + 该判定实际用到的 `item_digests`）。工件级 `config_ref` 不够，它说明不了“这条 finding 用了哪套取值域”。现状是 `_finding()` 只有 `check/status/detail/path`（[pm_caps.py](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py)），P1 随第一个下沉项一并加入。
3. **默认值必须有出处**：默认值只能来自三者之一——（a）`SOURCE_LEDGER.md` 的登记条目，（b）本仓规约的明文条款，（c）经 ADR 固定的项目参数。三处都指不出来，就不许有默认值，一律按“未配置”处理。
4. **判定性配置不设 schema 默认**：`runtime-config.schema.json` 只允许 CFG-10/CFG-11 有 `default`。本文说的“默认值”是技能给出的**推荐配置值**，挂载时写进项目 config；缺失仍 `cannot_evaluate`，不得回落为通过。
5. **后果**：不满足第 1–3 条，同一工件在两套配置下会得出不同结论，且事后不可分辨——报告不可比、复核不可复现。

---

## 1. 归属层总表

| 编号 | 事项 | 契约（形状） | 配置（取值域/阈值） | 运行时（缺失退化） | 裁定（2026-11-18） |
|---|---|---|---|---|---|
| R1 / G-023 | 金额币种 | 金额工件增 `currency` 字段 | `CFG-16 currency_set`（与 `CFG-09` 共用），默认 5 币种 | 缺字段 → `cannot_evaluate`（3）；不在集合 → 违规（1）（2026-11-21 更正，见表下说明与 §11） | 已裁：不允许跨币种汇总 |
| R2 / G-024 | 工期与期限上限 | 整数“天”，从项目开始日计 | `CFG-17 duration_limit_days`，默认 36500 | 超限 → 违规；未配置 → `cannot_evaluate` | 维持下沉，无需裁定 |
| R3 / G-025 | 风险类别 | 六类核心闭集 + 可选 `category_extension` | `CFG-18 risk_category_extensions` + 归并理由，默认空表 | 不在核心 ∪ 扩展 → 违规（1）；缺类别 → `cannot_evaluate`（3）；扩展缺理由 → 配置无效（2026-11-21 更正，见表下说明与 §11） | 已裁：允许扩展，空表起步 |
| R4 / G-029 | 契约必填 | `wbs_node_ids` / `lag` 字段与类型 | `CFG-19 artifact_strictness` ∈ `strict`/`lenient`，默认 `strict` | strict → 入口拒绝；lenient → `cannot_evaluate` | 已裁：默认 strict |
| R5 / D6 | 回归窗口 | — | — | — | **排期事项，非运行时项** |

> 配置编号 `CFG-16`–`CFG-19` 为暂定：现行 `runtime-config.schema.json` 只允许 `CFG-01`–`CFG-15`，P1 扩位时定稿。四项都不进 schema 的 `default`，只以推荐配置值随技能发布。

**R1/R3 更正说明（2026-11-21，第九批）**：上表运行时列原表述为「不在集合 → `undefined_enum_value`」（R1）与「不在核心 ∪ 扩展 → `undefined_enum_value`」（R3）——检查器语汇，对应不可判定（3）；第八批（0132）曾据此把未知类别实现改判 3。2026-11-21 上层裁定更正：**越界是已判出的事实，不是判不出来**——取值在场、允许集合已知，比较结论是「违反项目声明的约定」，应判违规（1）；只有字段缺失才判 `cannot_evaluate`（3）。三档通则见 §11。原表述保留在本说明与 §10 D-1 登记中，表体按通则更正（改条目，不改通则），不静默改写历史。

**schema 上限的项目参数登记（2026-11-21 用户裁定，批次 0132）**：以下上限为**项目参数、非外部标准、需 ADR 固定**（§0 原则 3(c)；ADR 建立前以本表为承认依据，不得表述为规范要求）。CONSTITUTION 第 13 条的 RM-SCHEMA-LINT 强制数组/字符串有界且无豁免，故不能移除；每个值必须写得出推导：

| 位置 | 值 | 推导 | 状态 |
|---|---|---|---|
| CFG-17 `maximum` | 365000 | 约 1000 年（365000 天 ≈ 1000×365）：schema 外墙只防荒谬值，实际阈值由各项目 CFG-17 取值决定（R2 下沉） | 项目参数，待 ADR 固定 |
| CFG-16 `currencies.maxItems` | 20 | 单项目允许登记的币种上限，超出即配置无效；覆盖常用结算币种（主流流通币种约 10～15 个）并留扩展余量，5 过窄、50 无实际结算场景 | 项目参数，待 ADR 固定 |
| CFG-18 `extensions.maxItems` | 50 | 项目扩展类别上限，超出即配置无效；≈核心六类的 8 倍，覆盖大型项目扩展需要并防取值域失控 | 项目参数，待 ADR 固定 |
| CFG-18 扩展 `category.maxLength` | 20 | 核心六类名最长 `governance`＝10 字符，20＝核心名最长长度＋余量；契约只约束非空与长度，取值域归配置（`pattern` 已按第八批执行单移除） | 项目参数，待 ADR 固定 |

---

## 2. R1 / G-023：金额的币种口径

**一句话**：预算有币种，挣值没有；同一项目的钱可能被当成两种货币比较。

**现状**：预算件的 `currency` 只校验三个大写字母，不是合法币种表；挣值件 BAC/PV/EV/AC 没有币种；`CFG-09` 也只校验三字母，且只被 `budget.currency_match` 消费（[cost-budget.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/cost-budget.schema.json)、[evm-record.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/evm-record.schema.json)、[runtime-config.schema.json](file:///home/wgz/projects/skills/project-management/contracts/schema/runtime-config.schema.json)）。

| 部分 | 归属层 | 落点 | 默认值出处 |
|---|---|---|---|
| `currency` 字段 | 契约 | 预算、挣值与状态金额载体都增该字段；形状为三位大写代码 | — |
| 允许币种集合 | 配置 | `CFG-16 currency_set`；`CFG-09` 必须是其中一员 | 现行 `CFG-09` 的 ISO 4217 语义 + 现有案例实际出现的币种；首批 CNY/USD/EUR/JPY/GBP，扩展走配置变更与锁更新 |
| 缺失/越界退化 | 运行时 | 缺 `currency` → `cannot_evaluate`（3）；不在 `CFG-16` → 违规（1）（**2026-11-21 更正**：原表述 `undefined_enum_value`/3；越界是已判出的事实，见 §11 通则与 §10 D-1） | — |
| 是否允许跨币种汇总 | **已裁** | 不允许；跨币种汇总一律 `cannot_evaluate`，不引入汇率来源 | — |

**卡点**：同一个 `1000` 可能是人民币也可能是英镑；跨件比较与 EAC 复算会算错而不报错。字段和集合下沉后，剩下的只是“要不要允许把两种币放在同一张表里加总”。

**裁定后果**：不允许跨币种汇总。跨币种比较一律 `cannot_evaluate`，不引入汇率字段，也不引入汇率来源；同一项目的预算、挣值、状态金额必须同币种，否则判不可判定。

**迁移影响（2026-11-18 已盘点，详见 `PREDICATION_PLAN.md` §3.2）**：4 个 `evm-record` 与 6 个 `status-snapshot` 没有 `currency`；该字段进契约但不进 `required`，缺失由运行时判 `cannot_evaluate`（3），不在入口报错（2）。8 个 `cost-budget` 已有 `currency`：与 `CFG-09` 同币种者不受影响，异币种者从违规（1）改为不可判定（3）。

---

## 3. R2 / G-024：工期与期限的上限

**一句话**：现在单个活动工期和“第几天到期”都最多 3650 天（10 年），长周期项目被 schema 直接拒绝。

| 部分 | 归属层 | 落点 | 默认值出处 |
|---|---|---|---|
| 字段形状 | 契约 | `duration_days`、`due_day` 为整数 ≥0（0 仅用于里程碑），单位天，`due_day` 从项目开始日计 | — |
| 上限阈值 | 配置 | `CFG-17 duration_limit_days`，默认 36500 | 本文件 R2 的默认值条目 + 待建 ADR 固定；**无外部标准来源**，属项目参数，不得表述为规范要求 |
| 超限/缺失退化 | 运行时 | 超限 → 违规并报实际值与阈值；未配置 → `cannot_evaluate` | — |
| 需裁定 | 无 | 不同意 36500 时改配置即可，不需改契约 | — |

**下沉动作**：把两个 `maximum: 3650` 从 schema 移除，改由运行时按 `CFG-17` 比较。既有 ≤3650 的数据全部合法，无需迁移；>3650 的数据从“schema 拒绝”变为“按项目阈值判定”。

**卡点**：原先把一个项目参数写死在受钉 schema 里，所有项目共用一道墙。下沉后长周期项目自己配阈值，短周期项目也不被放宽。

---

## 4. R3 / G-025：风险类别的闭集

**一句话**：风险类别只有技术、资源、外部、组织、范围五类，“治理/合规”没有位置，只能硬塞进“组织”。

| 部分 | 归属层 | 落点 | 默认值出处 |
|---|---|---|---|
| 核心类别闭集 | 契约 + 术语表 | schema 增 `governance`，成为六类；核心表以 `config_codes.CORE_RISK_CATEGORIES` 为单一来源，schema 与 `CFG-18.maps_to` 枚举由自检比对 | 现行五类出自 `risk-register.schema.json`；第六类由本文件与待建 ADR 固定 |
| 项目扩展与映射 | 配置 | `CFG-18 risk_category_extensions`：扩展名 → 核心类别 + **归并理由**；默认空表，缺失等价于空表；缺理由、扩展名撞核心或彼此重复即配置无效（`config_invalid`，退出码 2） | 默认空表 = 不扩展，行为与今天一致 |
| 未知类别退化 | 运行时 | 不在“核心六类 ∪ 配置扩展” → 违规（1）；缺 `category` → `cannot_evaluate`（3）（**2026-11-21 更正**：原表述 `undefined_enum_value`/3；越界是已判出的事实，不是判不出来，见 §11 通则与 §10 D-1） | — |
| 是否允许扩展 | **已裁** | 允许，空表起步；每条扩展必须带归并理由 | — |

**卡点**：闭集本身可枚举、可统计，但不覆盖真实类别时，用户只能语义失真或漏项。核心闭集固定，项目扩展走配置，才能既不失去可统计性，又不逼用户硬塞。

---

## 5. R4 / G-029：契约必填与严格度

**一句话**：两个字段现在可以不写；不写时检查器只能判“无法判定”，等于合法绕过检查。

| 部分 | 归属层 | 落点 | 默认值出处 |
|---|---|---|---|
| 字段形状与类型 | 契约 | `wbs_node_ids`（字符串数组）、`lag`（数字，可为 0）写进 schema；**不放进 `required`**，否则配置无法切换严格度 | — |
| 严格度 | 配置 | `CFG-19 artifact_strictness` ∈ `strict`/`lenient`，默认 `strict`；缺失等价于 `strict`（不额外放宽） | `GAP_LEDGER` G-029 的处置（题卡已要求显式给出）+ `AGENTS.md` 1bis（不得回落为通过） |
| 缺失退化 | 运行时 | `strict` → 入口拒绝；`lenient` → `cannot_evaluate` | — |
| 默认档 | **已裁** | `strict`；需要宽松时由项目在 `CFG-19` 显式切 `lenient` | — |

**卡点**：契约允许省略、检查器把省略判成“无法判定”，流程上等于允许提交一份永远无法通过的工件。把严格度做成配置后，严格档在入口堵住，宽松档保留“输入不足”与“判错”的区别。

**迁移影响（2026-11-18 已盘点，详见 `PREDICATION_PLAN.md` §3.2）**：
- `strict`（默认）：2 个依赖图实例缺字段，会从 `cannot_evaluate`（3）改为入口拒绝（2）——`SYN-DEP-NOWBS`（D6-SYN-03）与 `NAO-UNIVERSAL-CREDIT/dependency-graph-no-lag`（D6-PUB-08）。两者本就是负例；D6 题卡与期望值绑定 P0 契约，P1 只登记该差异，不在本轮回收，从码 3 到码 2 的口径留作下一轮验收基准。
- 其余 8 个依赖图实例字段齐全，不受影响。
- `lenient`：既有工件原样可提交，但相关结论仍是 `cannot_evaluate`，不能用于验收。
- 两档都不改 `validation/d6/**`；D6 只读重跑。

---

## 6. R5 / D6 回归窗口

**归属层：排期事项，非运行时项。** 不涉及契约、配置或运行时改动，只决定什么时候、以什么方式读 `validation/d6/**`。

- **R5-A（已定）**：等另一路释放后只读运行，记录提交号与配置哈希；不复制、不编辑 D6 目录。
- R5-B：现在复制快照到临时目录跑；结果可能落后于对方正在改的题卡，复制本身也有漂移风险。
- R5-C：跳过 D6，只跑 69 个 A.1 样例；省时间，但字段改动没有真实题集证据。

建议 R5-A：与“不碰 d6”的约束一致，也避免拿旧快照当验收依据。

---

## 7. 已裁结论（2026-11-18）

| 编号 | 裁定 | 直接后果 |
|---|---|---|
| R1 | **不允许跨币种汇总** | 跨币种比较一律 `cannot_evaluate`；不引入汇率字段、不引入汇率来源。`currency` 仍进契约，集合进 `CFG-16`（默认 5 币种，`CFG-09` 共用） |
| R3 | **允许项目扩展类别，空表起步** | 核心闭集固定六类；扩展只走 `CFG-18`，每条必须带归并理由；缺理由的配置按 `config_invalid`（2）拒绝 |
| R4 | **默认 `strict`** | 缺 `wbs_node_ids` / `lag` 在入口拒绝（2）；项目可显式切 `lenient`，此时判 `cannot_evaluate`（3） |
| R2 | 维持下沉 | 阈值走 `CFG-17`，默认 36500，进配置锁 |
| R5 | 维持排期 | 按 R5-A，只读运行，不编辑 `validation/d6/**` |

四条共同受 §0 硬条件约束：配置项进锁、finding 带 `config_ref`、默认值有出处。

---

## 8. 不在本次裁决范围

| 项 | 原因 |
|---|---|
| G-017（语义闭合） | 属 P2 的语义判定机制，不影响 P1 字段 |
| G-026（模型分档） | 属 D6 运行配置，不改谓词 schema |
| G-027 / G-028 | 台账已裁定为 B / 补题，只待复核，不重开 |
| ADR-0021（来源准入） | 已 accepted，R1 只引用其币种语义 |
| T-184（P0 复核） | 见 `PREDICATION_PLAN.md` §2.4 |

---

## 9. 裁定记录

| 编号 | 归属层结论 | 裁定内容 | 裁定 | 日期 | 记录位置 |
|---|---|---|---|---|---|
| R1 | 契约 + 配置 + 运行时 | 是否允许跨币种汇总 | 不允许 | 2026-11-18 | 本文件 §2、§7；待建 ADR + `config.lock.json` |
| R2 | 契约 + 配置 + 运行时 | 无 | 已下沉 | 2026-11-18 | 本文件 §3；P1-2 |
| R3 | 契约 + 配置 + 运行时 | 是否允许项目扩展类别 | 允许，空表起步；扩展须带理由 | 2026-11-18 | 本文件 §4、§7；待建 ADR + `config.lock.json` |
| R4 | 契约 + 配置 + 运行时 | 默认严格度 | strict | 2026-11-18 | 本文件 §5、§7；待建 ADR + `config.lock.json` |
| R5 | 排期（非运行时） | 无 | 按 R5-A 排期 | — | `PREDICATION_PLAN.md` §3.1 |

---

## 10. 实现与设计稿口径差异登记（批次 0129，P1-5 回归时发现）

**性质**：只登记、不裁定。以下差异在 P1 在制品实现与本文件/计划稿之间发现，按执行单纪律"先登记再继续"，不为使检查器变绿而改判据，也不擅自改实现。复核与上层裁定前，实现按现状提交（bypass 留痕，T-185）。

| 编号 | 差异 | 设计稿口径 | 实现现状 | 涉及对象 |
|---|---|---|---|---|
| D-1 | 越界取值的判定状态 | 本文件 §1/§2 表：币种"不在集合 → `undefined_enum_value`"；§4 表：未知类别"→ `undefined_enum_value`"（检查器语汇，对应不可判定）；`PREDICATION_DESIGN.md` §7 G-023 行同 | `pm_caps._check_currency`/`_check_budget_currency` 对不在 CFG-16 的币种判 **VIOLATION（1）**；`_check_risk_category` 对核心∪扩展外的类别判 **VIOLATION（1）**。仅"缺字段/跨币种"判 cannot_evaluate（3）。risk-register schema 的 description 亦写"判违规"，与本文件 §4 表不一致 | `scripts/pm_caps.py`；`runtime/artifacts/risk-register.schema.json`；本文件 §1/§2/§4 |
| D-2 | 核心六类进术语表 | `PREDICATION_PLAN.md` §3.1 P1-3："核心六类进 schema **与术语表**"；本文件 §4 原文"GLOSSARY.md 同步定义" | `GLOSSARY.md` 未新增任何风险类别词条（六类均无）；本文件 §4 该句在 P1 在制品中被改写为"核心表以 `config_codes.CORE_RISK_CATEGORIES` 为单一来源"，等于改设计要求而非落实术语表 | `GLOSSARY.md`；`PREDICATION_PLAN.md` §3.1；本文件 §4 |
| D-3 | CFG-17 配置值自身的上限 | 本文件 §3："不同意 36500 时改配置即可，不需改契约"；上限属项目参数，无外部标准来源 | `runtime-config.schema.json` 给 `CFG-17.value` 加了 `maximum: 365000`（新硬墙，设计稿无出处）；同类还有 CFG-16 `maxItems: 20`、CFG-18 `maxItems: 50`、扩展名 pattern `^[a-z][a-z0-9_]{0,19}$` | `contracts/schema/runtime-config.schema.json` |
| D-4 | §7.4 首句与例外并存 | `CHECKER_INPUT_SCHEMA.md` §7.4 首句"判定性项（CFG-01～CFG-09、CFG-13～CFG-19）无默认值，缺失即 cannot_evaluate" | 同节随后给出 CFG-18 缺失=空表、CFG-19 缺失=strict 两个例外（与 §0-4 及 R3/R4 裁定一致），但首句未除外，文字自相矛盾 | `spec/CHECKER_INPUT_SCHEMA.md` §7.4 |

**处置建议（待裁）**：D-1 需裁定"越界=违规还是不可判定"，裁定后统一改实现或改设计稿（含 schema description）；D-2 需裁定补术语表词条还是正式撤销该要求（若撤销，PLAN P1-3 文字须同步）；D-3 需给 365000/20/50/pattern 补出处或移除；D-4 属文字修订，随 D-1 裁定一并收口。

**批次 0132 处置结果（第八批 C 追记，只追记、不改写上文）**：

- **D-1 部分处置**：未知风险类别按 R3 裁定改判 `cannot_evaluate`（`undefined_enum_value` 语义），`risk-register.schema.json` description 同步；**不在 CFG-16 集合的币种仍判 1**，不在第八批执行单授权内，留待裁定（若裁 3，须同改 `pm_caps._check_currency` 与相关测试）。
- **D-2 已处置**：`GLOSSARY.md` 补 T-F-016～T-F-021 六词条，定义与 `config_codes.CORE_RISK_CATEGORIES` 逐项一致；`check_glossary_usage.py` 仍绿。
- **D-3 已处置（2026-11-21 用户裁定）**：四值经 `SOURCE_LEDGER.md` 核对均无外部来源。初按执行单移除，被 CONSTITUTION 第 13 条 RM-SCHEMA-LINT 阻断（数组/字符串强制有界、无豁免）；经用户裁定改为**恢复上限＋逐值写推导＋进 §1 项目参数登记（项目参数、非外部标准、需 ADR 固定）**：CFG-17 `maximum: 365000`（约 1000 年）、CFG-16 `maxItems: 20`（常用结算币种＋余量）、CFG-18 `maxItems: 50`（≈核心 8 倍）、类别 `maxLength: 20`（核心名最长 governance 10 字符＋余量）。扩展类别 `pattern` 按执行单移除（lint 不强制 pattern），保留 `minLength: 1`。币种元素 `^[A-Z]{3}$` 为 ISO 4217 形状（§8 引 ADR-0021），保留。「进配置锁」对 schema 常量不可行（锁只收 CFG 项摘要），以本登记＋schema description 推导替代，ADR 待立。
- **D-4 已处置**：§7.4 首句改按各条 `absent` 标注分述（CFG-18/19 显式除外）；补 `currency` 段（进契约、不进 `required`、缺失由运行时判 3，引 R1 与本文件 `:54`）。

**批次 0132 新登记（只登记、不裁定）**：

| 编号 | 差异 | 一侧口径 | 另一侧现状 | 涉及对象 |
|---|---|---|---|---|
| D-5 | 配置不可用的退出码 | `pm_config` CLI 对 `ConfigUnavailable` 返回 4（解释器不可用语义） | `pm_check` 按第八批执行单 §2.4 兜底返回 3（无法判定）；`evaluate` 把配置路径 `OSError` 映射为 `cannot_evaluate`(3)，并以 `unavailable` 标记短路摘要比对（避免空快照把工件键误判"加塞"成 2） | `scripts/pm_config.py`；`scripts/pm_check.py` |
| D-6 | enum/minItems 残余双报 | 同一结构错误应只报一条 | 类型错误已按归一化键去重（CFG-17='abc' 收敛为一条）；enum（"取值不在 […] 内" vs "不在允许取值 […] 内"）与 minItems（"至少 N 项" vs "至少 N 项，实得 M"）两路措辞仍异、各余一条。不为去重改写已认可对象 `config_codes` 的措辞 | `scripts/pm_config.py`；`scripts/config_codes.py`；`scripts/pm_schema.py` |

**批次 0133 处置结果（第九批，2026-11-21 上层裁定：D-1 统一改 1、D-5 统一改 3、D-6 收敛单条 finding；只追记、不改写上文）**：

- **D-1 已裁并收口（越界=1）**：`pm_caps._check_risk_category` 对在场但不在「核心六类 ∪ CFG-18 扩展」的类别改回 `violation`（1），`category` 缺失判 `cannot_evaluate`（3）；`risk-register.schema.json` description 改回「判违规」。币种核对：越界=1、缺失=3，与通则一致，未改实现。三档通则写死在本文件 §11；§1/§2/§4 历史表述按通则更正并留更正说明（原文保留在说明与本登记中）。**登记更正**：D-1 原登记引「`PREDICATION_DESIGN.md` §7 G-023 行同」不准确——DESIGN §7 的 G-023/G-025 行并无「未知类别 → `undefined_enum_value`」表述；该表述实在 `PREDICATION_PLAN.md` §3.1 P1-3（「未知类别由运行时判 `undefined_enum_value`」），本批已同步更正并留日期说明；DESIGN §7 补更正说明。**范围说明**：检查器原型（`validation/checker-prototype/`）把原因码 `undefined_enum_value` 映射为 `cannot_evaluate`，属 P0 验收基线（69 样例钉扎，A.1）；本通则只约束运行时解释器的五值退出码，不改原型映射；如需统一须另批裁定。
- **D-5 已裁并收口（配置不可用=3；4 只留程序内部不可用）**：`pm_config.evaluate` 把配置/锁的输入问题全部转 finding——配置路径不可读 → `cannot_evaluate`（3）；配置不可解析 → `config_invalid`（2，输入形状非法，与 `pm_check` 工件解析同码）；锁不可读 → `cannot_evaluate`（3）并不带锁继续求值；锁不可解析 → `config_invalid`（2）。`ConfigUnavailable` 此后只由 `load_schema`（程序自带运行 schema 缺失/不可读/不可解析）抛出，`pm_config` 与 `pm_check` 两 CLI 对它都返回 4；`pm_check` 原兜底 3 改 4，口径差异消除。`validate_artifact` 的 `unavailable` 短路退出码改取 `config_state.exit_code`（不再硬编码 3）。4 调用点逐个清单与「与输入无关」理由见 CHANGELOG 批次 0133 条目。
- **D-6 已裁并收口（一个错误一条 finding）**：去重键改 `(code, 归一化 path, kind)`。`kind` 取 JSON Schema 约束关键字名（`enum`/`minItems`/`type`/…）：机器稳定、与文案无关，且同一路径可同时违反多个不同约束（各算一错），故键必须含错误种类；消息文本不入键（会随文案变动失效）。`pm_schema.validate` 与 `config_codes._value_errors` 两路都携带 kind 与 path（`$.config.X` 归一化为 `config.X`，数组下标两路同形 `[i]`）。同一缺陷双路 → 1 条（先出现者保留）；不同缺陷（path 或 kind 不同）各 1 条不折叠。无 kind 的单源 finding（跨项关系/锁/缺失汇总）保留 `(code, detail)` 旧键。必填缺失（required）统一由值循环按「缺失=3」出具：结构路对 `$.config` 下的 required 缺失不再另报 2，避免同一缺失被两路各记一条（与 §11 缺失=3 一致）；判定性顶层缺失仍由 config_findings 汇总。负例：enum 越界 1 条、minItems 不足 1 条、两者叠加 2 条（两个不同缺陷，规则见上）。
- **GLOSSARY 钉扎口径（新登记，本批不实现）**：`GLOSSARY.md#T-F-015` 变红的原因是区段**边界**吞掉新增词条——钉扎按「从 T-F-015 到下一个标题」取文本，第八批新增 T-F-016～021 落在区间内，加一条词就必然漂移，正文未动；复核也无法区分「新增一条」与「改了一条」。应**按条钉**（每条一个登记项，或以条为最小单位计算指纹）。代价：改 `check_spec_pins.py` 的登记结构（一个区段 → 多条），影响 `spec-pins.json` 形状与 `--write` 语义，需单独一批 + 复核。登记 `T-191`；本批只在 TODO/CHANGELOG 留痕，不改实现。

---

## 11. 判定语义通则（三档，2026-11-21 裁定）

> 上层裁定（第九批执行单）。约束运行时解释器的五值退出码（`pm_config` / `pm_check` / `pm_caps` 及其消费的配置层 finding）。**本通则优先于具体条目的历史表述；与具体条目冲突时改条目，不改通则。**

| 情形 | 退出码 | 判据 |
|---|---|---|
| 值落在允许集合之外 | **1** violation | 已经判出事实：违反项目声明的约定 |
| 字段缺失 / 无从判断 / 该配置下不可判定 | **3** cannot_evaluate | 缺信息，未形成判断 |
| 程序自身不可用（内部错误、解析崩溃、不可恢复） | **4** | 与输入无关 |

**边界说明（防止通则被误读）**：

1. **退出码 2 不在三档之列**：输入/配置/工序结构非法（不可解析 JSON、类型错误、未注册键等）维持 D6-9.3 既有语义（`config_invalid` / `config_incomplete` / `procedure_invalid`，2）。「值落在允许集合之外 → 1」指**判定对象**（工件字段）落在契约/配置声明的允许集合之外；配置自身落在其 schema 取值域之外是「配置无效」（2）——配置是输入，不是判定对象。
2. **越界以字段在场为前提**：字段缺失一律 3，两者不可混。币种：缺失 → 3，不在 `CFG-16` → 1；风险类别：缺失 → 3，不在核心 ∪ 扩展 → 1。
3. **有显式 `absent` 规则的配置项按其标注**：CFG-10/11 取默认、CFG-18 缺失=空表、CFG-19 缺失=strict——这些是「该配置下可判定」，不是「无从判断」；通则的「缺失 → 3」指判定字段与无 absent 规则的判定性配置项（见 `CHECKER_INPUT_SCHEMA.md` §7.4 逐条分述）。
4. **4 的来源必须「与输入无关」**：仅限程序自带件（运行 schema、工件契约目录、常量与契约一致性自检、模板、术语表等）缺失/非法/漂移。配置路径不存在、目录不可读、锁缺失都是输入问题 → 3，不是 4。
5. **检查器原型的范围**：`validation/checker-prototype/` 的三值判定与原因码映射（`undefined_enum_value` → `cannot_evaluate` 等）是 P0 验收基线（69 样例钉扎，A.1），本通则不改它；如需统一须另批裁定（见 §10 D-1 处置）。

**更正经纬**：本文件 §1/§2/§4 原 R3 表述「不在核心 ∪ 扩展 → `undefined_enum_value`（对应不可判定，3）」与 R1 表述「不在集合 → `undefined_enum_value`」按本通则更正为违规（1）。理由：**越界是已判出的事实，不是判不出来**——取值在场、允许集合已知，比较结论是「违反项目声明的约定」。第八批（0132）曾按旧表述把实现改判 3，第九批（0133）按本裁定改回 1。原表述保留在各表更正说明与 §10 D-1 登记中，不静默改写历史。`PREDICATION_PLAN.md` §3.1 P1-3 的同文表述已同步更正；`PREDICATION_DESIGN.md` §7 补更正说明（2026-11-21）。
