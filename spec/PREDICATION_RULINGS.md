# 谓词化 P1 待裁定项

**用途**：这里只放“必须由人先定、机器不能替”的问题。每条给出可选项与后果，选定后写进 ADR 或 `GAP_LEDGER.md`，再由 P1 落 schema。未选定前，P1 只做只读盘点和草稿，不改受钉 schema。

**怎么用**：在每条的“建议”后勾一个选项（或直接回复 `R1-A`、`R2-B`）。没有异议就按“缺省建议”执行。

**与计划的关系**：P1 的四个字段工作（P1-1..P1-4）分别依赖 R1–R4；P1-5 的 D6 回归依赖 R5。`T-184`（P0 非同源复核）与本文件并行，不互相替代。

---

## 速览

| 编号 | 问题 | 缺省建议 | 是否阻塞 P1 |
|---|---|---|---|
| R1 / G-023 | 金额到底带不带币种、带在哪 | 必填 `currency`，封闭枚举起步 | 是（P1-1） |
| R2 / G-024 | 工期/期限最多 10 年够不够 | 把 `duration_days` 与 `due_day` 上限一起提高 | 是（P1-2） |
| R3 / G-025 | 五类风险装不下“治理”类风险 | 枚举增 `governance` | 是（P1-3） |
| R4 / G-029 | 契约里两个可选字段能否继续省略 | 两个都改必填，`lag: 0` 必须显式 | 是（P1-4） |
| R5 / D6 | P1 回归时 D6 目录被另一路占用 | 等释放后只读运行 | 是（P1-5） |

---

## R1 / G-023：金额的币种口径

**一句话**：预算有币种，挣值没有；同一项目的钱可能被当成两种货币比较。

**现状**：
- 预算件 `cost-budget` 有 `currency`，但只是“三个大写字母”的格式约束，不是合法币种清单（[cost-budget.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/cost-budget.schema.json) 的 `currency` 字段）。
- 挣值件 `evm-record` 的 BAC/PV/EV/AC 都是纯数字，没有币种（[evm-record.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/evm-record.schema.json)）。
- 配置项 `CFG-09` 是项目货币，也只校验三字母格式（[runtime-config.schema.json](file:///home/wgz/projects/skills/project-management/contracts/schema/runtime-config.schema.json) 的 `CFG-09`）。
- 现有检查 `budget.currency_match` 只比预算件与 `CFG-09`；状态件不含金额，不参与（[_check_budget_currency](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py)）。

**卡在哪里**：挣值数字没有“单位”。同一个 `1000`，可能是人民币也可能是英镑；跨件比较和 EAC 复算都可能算错而不报错。

**选项**：

| 选项 | 做法 | 对 schema 的影响 | 对检查器的影响 | 对既有数据的影响 |
|---|---|---|---|---|
| R1-A | 预算、挣值都必须写 `currency`；`CFG-09` 与工件都用封闭币种表（先收 CNY/USD/EUR/JPY/GBP，扩展走 ADR） | 3 个文件：预算从格式改枚举；挣值新增必填 `currency`；配置改枚举 | `budget.currency_match` 不变；新增“挣值币种 = CFG-09”；缺币种 → `cannot_evaluate` | 现有预算件都在表内；挣值样例需补字段，否则 schema 校验失败 |
| R1-B | 三处都只做三字母格式，字段可选；有值时才比较 | 挣值加可选 `currency` | 需新增“两边都有才比”，缺失继续放行 | 不破坏现有数据，但“省略即合法”的洞还在，缺口不闭合 |
| R1-C | 只在预算写币种，挣值通过“引用预算件”继承 | 挣值加预算引用 | 检查器要跨工件读取；P2 的受限 DSL 禁止跨工件连接，需额外通道 | 现有单件样例要改成成对提交，改动大 |
| R1-D | 不写币种，默认人民币 | 无 | 无 | 最省事，但把“没写”当成“人民币”，属于静默假设，违反 P6，不建议 |

**缺省建议：R1-A（先用 5 个常用币种的封闭表）**。
理由：只有必填才能在“没写”时明确判“无法判定”，而不是猜；封闭表能挡住 `XXX`、`RMB` 这类看起来像但不是 ISO 代码的值；5 个币种覆盖现有样例，扩展成本低。全量 ISO 列表也可以，但会产生一张 180 项、需要长期维护的表，收益不大。

**裁定后动作**：写入 ADR（币种闭集与扩展规则）；P1-1 改 3 个 schema + 2 个算子 + 样例；D6 侧只读重跑，不编辑。

---

## R2 / G-024：工期与期限的上限

**一句话**：现在单个活动的工期和“第几天到期”都最多 3650 天（10 年），长周期项目会被 schema 直接拒绝。

**现状**：
- `duration_days` 上限 3650（[dependency-graph.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/dependency-graph.schema.json) 的 `duration_days`）。
- `due_day` 上限也是 3650（同文件的 `due_day`）。
- 检查器用 `due_day` 比较最早完成时间，超出期限即报违规（[pm_caps.py](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py) 的 `check_dependency_graph`）。

**卡在哪里**：`GAP_LEDGER` 只记了 `due_day`，但 `duration_days` 是同一道墙；只抬一个没有用，长活动仍会在第一步被拒。另外 `due_day` 是“从项目开始算第几天”，不是日历日期，跨年项目读起来不直观。

**选项**：

| 选项 | 做法 | 对 schema 的影响 | 对检查器的影响 | 对既有数据的影响 |
|---|---|---|---|---|
| R2-A | 把 `duration_days` 与 `due_day` 的上限一起抬到 36500（100 年），单位仍是“天” | 2 个 `maximum` 数字 | 无（比较逻辑不变） | 现有数据全部合法；无需迁移 |
| R2-B | 新增 `due_date`（YYYY-MM-DD）表示长周期，`due_day` 保留 ≤3650 | 新增可选字段 + 二选一约束 | 需把日期换算成第几天，必须先有“项目开始日”配置；两套表示还要互相对账 | 现有数据合法；新增长周期样例要带项目开始日 |
| R2-C | 不改 schema，只在文档写“最长 10 年” | 无 | 无 | 长周期项目被明确排除；等于承认能力边界 |

**缺省建议：R2-A（两个上限一起抬到 36500）**。
理由：这是最小、可逆、不引入第二套时间表示的改法；先把“能不能表达”解决，再谈“好不好读”。R2-B 看起来更正规，但依赖“项目开始日”这一新配置，还要处理 `due_date` 与 `due_day` 不一致时信谁，成本明显更高；如果以后确实需要日历日期，另立缺口，不在 P1 夹带。

**裁定后动作**：更新缺口台账 G-024（同时登记 `duration_days`）；P1-2 改 2 个上限并加一条“单位是天、从项目开始日计”的说明；样例补一个 >3650 天的正例。

---

## R3 / G-025：风险类别的闭集

**一句话**：风险类别只有技术、资源、外部、组织、范围五类，“治理/合规/供应商管理”这类风险没有位置，只能硬塞进“组织”。

**现状**：`risk-register` 的 `category` 是五值枚举（[risk-register.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/risk-register.schema.json) 的 `category`）；检查器只要求该字段存在，不解释取值（[pm_caps.py](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py) 的 `risk` 检查）。

**卡在哪里**：闭集本身是好事（可枚举、可统计），但闭集不覆盖真实类别时，用户只有两个坏选择：塞进“组织”造成语义失真，或者不登记造成漏项。

**选项**：

| 选项 | 做法 | 对 schema 的影响 | 对检查器的影响 | 对既有数据的影响 |
|---|---|---|---|---|
| R3-A | 枚举增 `governance`（治理/合规/决策机制） | 1 个枚举值 | 无（仍只查存在） | 现有数据全部合法；无需迁移 |
| R3-B | 保持五类，新增 `category_mapping` 与理由，要求写“按哪类就近归类” | 新增 2 个字段（可选或条件必填） | 新增“映射理由非空”检查 | 现有数据缺字段，要么补写要么放行，两种都不干净 |
| R3-C | 改成自由字符串 | 删除枚举 | 无法做闭集校验 | 失去可统计性，不建议 |

**缺省建议：R3-A（增加 `governance`）**。
理由：这是唯一不要求用户“解释自己为什么被归错类”的方案；一个枚举值的变更可以完全向后兼容；如果担心类别继续膨胀，可在 ADR 里写明“新增类别需给出去重理由与映射示例”。

**裁定后动作**：ADR 记录闭集变更；P1-3 改枚举 + 补一个治理类样例；文档同步“六类”表述。

---

## R4 / G-029：采购/依赖契约的可选字段

**一句话**：两个字段现在可以不写；不写时检查器只能判“无法判定”，等于合法地绕过检查。

**现状**：
- 依赖图的 `wbs_node_ids` 可省略；省略时 `dep.wbs_mapping` 直接返回 `unknown`（[pm_caps.py](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py) 的 `dep` 检查）。
- 依赖边的 `lag` 可省略；省略时 CPM 整体判 `cannot_evaluate`（[pm_caps.py](file:///home/wgz/projects/skills/project-management/scripts/pm_caps.py) 的 `schedule` 检查）。
- schema 的 `required` 里没有这两项（[dependency-graph.schema.json](file:///home/wgz/projects/skills/project-management/runtime/artifacts/dependency-graph.schema.json) 的 `wbs_node_ids` 与 `lag`）。
- 已做的一半：D6 的四道相关题卡已改为“必须显式给出非空 `wbs_node_ids` 与 `lag`”（`GAP_LEDGER.md` 的 G-029 记 2026-11-18 处置），但那只是出题侧约定，契约本身仍允许省略；本条要定的是**契约是否跟进出题侧**。

**卡在哪里**：契约允许“省略”，而检查器把“省略”判成“无法判定”。这在语义上没错，但在流程上等于允许提交一份永远无法通过的工件；问题应该前移到 schema，让它在入口就被拒绝。

**选项**：

| 选项 | 做法 | 对 schema 的影响 | 对检查器的影响 | 对既有数据的影响 |
|---|---|---|---|---|
| R4-A | `wbs_node_ids` 与 `lag` 都改必填；`lag` 允许 `0`，但必须显式写 | 2 处 `required` | 两个 `unknown` 分支可删或保留作防御 | 现有“无 lag”“无 WBS”样例会 schema 失败，需要改成显式 0 / 显式清单 |
| R4-B | 保持可选，只把 `unknown` 文案写清楚 | 无 | 无 | 不改数据，但合法的省略口子仍在，缺口不闭合 |
| R4-C | 只把 `wbs_node_ids` 改必填，`lag` 继续可选 | 1 处 `required` | WBS 的 unknown 分支移除；CPM 仍可整体无法判定 | 部分闭合；依赖图仍可合法缺 lag |

**缺省建议：R4-A**。
理由：两个字段都是“判定所需的最小上下文”，不是可选的装饰；允许显式 `lag: 0` 已经给出“没有滞后”的表达方式，不需要再靠省略表达。一次改齐可以避免“改了一个、另一个仍是洞”的半闭合状态。

**裁定后动作**：P1-4 改两处 `required`、调整样例与负例；**不改 `validation/d6/**`**，D6 题卡如依赖省略，由另一路先行调整并在 R5 窗口重跑。

---

## R5 / D6 回归窗口（非字段类依赖）

**现状**：`validation/d6/**` 正由另一路运行，本路只读；P1-5 需要 D6 34 题重跑才能证明字段改动没有改变判定。

**选项**：
- **R5-A（建议）**：等另一路释放后只读运行，记录提交号与配置哈希；不复制、不编辑 D6 目录。
- R5-B：现在复制一份快照到临时目录跑；结果可能落后于对方正在改的题卡，且复制本身有漂移风险。
- R5-C：跳过 D6，只跑 69 个 A.1 样例；省时间，但 P1 的字段改动没有真实题集证据。

**建议 R5-A**：与“不碰 d6”的约束一致，也避免拿旧快照当验收依据。等待期间可完成 P1-1..P1-4 的 schema 草稿与 69 样例回归。

---

## 不在本次裁决范围

| 项 | 原因 |
|---|---|
| G-017（语义闭合） | 属 P2 的语义判定机制，不影响 P1 字段；继续按 T-105/评审推进 |
| G-026（模型分档） | 属 D6 运行配置，不改谓词 schema；已有 D6 方案承接 |
| G-027 / G-028 | 台账已裁定为 B / 补题，只待复核，不重开 |
| ADR-0021（来源准入） | 已 accepted，R1 只引用其币种语义，不重新裁定 |
| T-184（P0 复核） | 见 `PREDICATION_PLAN.md` §2.4，与字段裁定并行 |

---

## 裁定记录

| 编号 | 裁定 | 日期 | 记录位置 |
|---|---|---|---|
| R1 | 待定 | — | ADR（待建） |
| R2 | 待定 | — | GAP_LEDGER G-024 |
| R3 | 待定 | — | ADR（待建） |
| R4 | 待定 | — | GAP_LEDGER G-029 |
| R5 | 待定 | — | PREDICATION_PLAN §3.1 |
