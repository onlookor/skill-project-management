# 谓词化计划（ADR-0022 / PREDICATION_DESIGN 的实施顺序）

- **状态**：计划稿，待执行
- **依据**：`adr/0022-predication-scope-and-authority.md`、`spec/PREDICATION_DESIGN.md`
- **范围**：P0 判定登记 → P1 表示层字段 → P2 受限 DSL → P3 反述视图（P3 可在 P1/P2 期间并行，但不改变运行期判定）
- **非目标**：整层谓词化、运行期翻译、引入 z3/Rego/CEL、关闭 G-017、解决 T-105
- **估算口径**：内部单位、折算公式、校准锚与回填流程见 `spec/ESTIMATION_METHOD.md`（ADR-0023）；机器可读数据见 `scripts/estimation-calibration.json`。本文件只给各阶段数值与门禁，不重复定义。人日仅作对外换算，按该文件 §5 的折算率标注。

### 0.1 口径引用

本计划的 token 预算、墙钟区间与闸门数均按 `spec/ESTIMATION_METHOD.md` 计算：

- 输入/输出 token 为 `estimate`（按行反推），回填后改标 `measured`；
- 墙钟区间为生成侧估算（公式 × 1.5–3），跨会话复核等待按“闸门数”列另计；
- 每阶段结束按该文件 §4 回填实际值到 `scripts/estimation-calibration.json`，并在此处补偏差。

本节不复制系数、公式与校准表；需要核对时直接读上述两处。

## 1. 阶段总览

| 阶段 | 目标 | 依赖 | 输入 token | 输出 token | 墙钟区间 | 闸门数 | 出口 gate |
|---|---|---|---|---|---|---|---|
| P0 | 41/41 子句有判定类型 + 代理依据；检查器强制；finding 署名 | ADR-0022 | 180–320k | 18–35k | 1–2.5 h | 复核 1–2 轮；钉扎 1–2 次；决策 0 | G0 |
| P1 | G-023/024/025/029 表示层可判或显式出界 | P0 | 350–650k | 30–60k | 2–4 h | 复核 2 轮；钉扎 2 次；决策 1 | G1 |
| P2 | 受限 DSL + 求值器；首批结构子句迁移 | P0（P1 非阻塞） | 700k–1.3M | 120–220k | 6–12.5 h | 复核 2–3 轮；钉扎 1–2 次；决策 1 | G2 |
| P3 | 反述资产 + 三视图 + 损失标注 | P0；完整资产需 P2 的谓词列 | 200–350k | 30–60k | 1.5–3 h | 复核 1 轮；钉扎 0–1 次；决策 0 | G3 |
| **合计** | — | — | **1.43–2.62M** | **198–375k** | **10.5–22 h** | **复核 6–8 轮；钉扎 4–6 次；决策 2** | — |

墙钟区间只含生成与本地工具/排队（`ESTIMATION_METHOD.md` §1.2）；跨会话复核等待按闸门列另计，不塞进区间。

对外换算：合计约 **10.9–20.0 人日**（折算率见 `spec/ESTIMATION_METHOD.md` §5），含读入、排队与复核等待，不与墙钟线性对应。ADR-0022 的“P0+P1 4–7 人日”按同一折算率为 600k–1.05M 总 token；本计划 P0+P1 为 578–1.07M 总 token，区间一致。

顺序约束：**P0 必须先于 P1/P2/P3**。P1 与 P2 可并行，但 P2 的迁移清单以 P0 的 `mechanical` 标注为准；P3 的条款视图以 P2 的谓词列为准，解释/入门视图可先用 P0 的判定类型与 A.2 条件起草。

## 2. P0：判定登记与强制（输入 180–320k / 输出 18–35k / 1–2.5 h）

### 2.1 工作分解

| 编号 | 工作 | 产物 | 输入 token | 输出 token | 墙钟 | 依赖 |
|---|---|---|---|---|---|---|
| P0-1 | 盘点 41 条 A.2 行，逐行给出 `判定类型` 与 `代理依据`；7 条名义谓词按设计 §6 定稿 | A.2 增两列（草稿） | 80–130k | 8–14k | 0.5–1 h | — |
| P0-2 | 在 `scripts/check_three_table.py` 增 7 条规则（设计 §2.2）与白名单 | 检查器改动 + 7 组负例 fixture | 50–90k | 5–9k | 0.3–0.8 h | P0-1 |
| P0-3 | finding 增 `clause_id`/`judgment_type`/`proxy_basis`/`evidence_path`；`G-F2#2` 改 `pending_human` | `validation/checker-prototype/checker.py` + `validation/pinned/checker.py` 同步 | 35–60k | 4–8k | 0.2–0.5 h | P0-1 |
| P0-4 | 回归与留痕：69 个 A.1 样例、三表检查、checker pins、spec pins | 回归记录 + `spec-pins.json` history | 15–40k | 1–4k | 0.2–0.5 h | P0-1..P0-3 |

### 2.2 验收判据（G0）

1. A.2 41/41 行两列非空；`判定类型` 全部在四值闭集内。
2. 7 条名义谓词：`G-C2#1` 标 `proxy` 且注明 P1 升格条件；`G-F2#2` 标 `human`；其余 5 条标 `proxy` 且 `代理依据` 指向真实字段。
3. `check_three_table.py` 的七类负例（单一定义见设计 §9-2，规则 9–15 各一类）均 rc=1，且逐条验证“摘掉对应规则即转红”。
4. 69 个 A.1 样例的 verdict/reason 与 P0 前逐条一致（`G-F2#2` 相关样例除外，其期望改为 `cannot_evaluate`/`pending_human`，并在覆盖表中注明）。
5. `validation/pinned/checker.py` 与原型字节一致（`check_checker_pins.py` rc=0）。
6. A.2 变更的**非同源复核**已按 §2.4 完成：复核产物、复核基线、结论三要素齐备，`spec-pins.json --write --basis` 写回认可记录；无复核声明只可作为欠账标记，不得关闭 G0。
7. `G-017` 仍为 `open`；`T-041` 不因 P0 关闭。

**更正（2027-01-01，批次 0350，T-189/ADR-0062）**：第 2 条原记「`G-F2#2` 标 `human`」已被 ADR-0062 改判取代：`G-F2#2` 改判 `proxy`，代理依据为 `assertions[].accountable_confirmation`、`actors[].type`；7 条名义谓词均为 `proxy`。`G-C2#1` 的 P1 升格条件与其余 5 条 `proxy` 不变；上述历史验收记录保留不改写。

### 2.3 钉扎与复核范围

- **A.2**：受钉区段（`spec/methods/deterministic-checker.md#A.2`）。改动前记录基线；改动后 `--write --basis`。基准目标是合格非同源复核；复核未完成时允许按 AGENTS 3.5.3 写“无复核声明”标记欠账，但不得据此关闭 G0，也不得把它写成“认可”。
- **A.1**：若为 `G-F2#2` 增改样例，`#A.1` 同时受钉，同流程。
- **coverage.json**：若新增/改样例覆盖，受钉，需复核。
- **checker.py 快照**：`validation/pinned/checker.py` 是 `validation/checker-prototype/checker.py` 的只读快照；先改原型，再同步快照并跑 `check_checker_pins.py`。这是漂移检测，不是权限分离（AGENTS.md:242）。
- **`check_three_table.py`**：不在 spec-pins；按普通脚本改动 + 自测。

### 2.4 P0 非同源复核（T-184）

**闸门位置**：G0 第 6 条的落地项，是 P0 关闭的最后一道闸。当前状态：P0 实现已提交，复核未完成，`spec-pins.json` / `checker-pins.json` 中四条 spec 区段与三个 checker 对象为“无复核声明”；T-184 保持 `open`。

**谁复核**：由父会话指派**未参与 P0 实现**的独立会话或人类复核者，署名写入复核产物；实现方不得自评。复核产物放在 `work/` 之外、可长期引用的位置（路径写入 basis）。

**复核对象**（缺一不可）：

| # | 对象 | 复核重点 |
|---|---|---|
| 1 | `spec/methods/deterministic-checker.md#A.2`（41 行两列） | 类型是否名副其实；7 条白名单映射；proxy 依据是否指向真实代理字段；human 判据是否封闭 |
| 2 | 同文件 `#A.1`（A.1.12-3 改判、A.1.12-4 新增） | 布尔 true 只记 `pending_human`；具名引用才 pass；不影响其余 16 个 check_id 的期望 |
| 3 | `spec/CHECKER_INPUT_SCHEMA.md` §3 `pending_human` | 新原因码是否专属、与 `missing_acceptance_assertion` 不混用 |
| 4 | `validation/checker-prototype/coverage.json`（`G-F2#2`） | 一个正例、两个负例都落在同一子句 |
| 5 | `scripts/check_three_table.py` 规则 9–15 + `test_check_table_mutations.py` | 两列口径（设计 §11 D1–D11）；七类负例（设计 §9-2）是否都能阻断，摘掉对应规则是否转红 |
| 6 | `validation/checker-prototype/checker.py` | finding 字段与稳定 id；`G-F2#2` 四值语义 |
| 7 | `validation/pinned/checker.py` | 与原型字节一致 |

**复核流程**：复核者对每个对象给“认可/驳回 + 证据（读到的原文、运行的命令、哈希）”，产物记 `复核基线：<commit>`、`复核产物：<path>`、`sha256：<64 hex>`、`结论`。通过后按现有格式 `check_spec_pins.py --write --basis "非同源复核：……复核基线：…；区段：…；结论：认可"`，`check_checker_pins.py` 同理；随后关闭 T-184。

**复核不过怎么办**：任一对象驳回 → 在该对象上登记缺陷并只重做该对象；A.2/schema/checker 在缺陷关闭前不得再叠加新改动；不得用“已提交”或“无复核声明”代替修复；修复后整对象重审，不复用驳回前的结论。

**是否阻塞 P1**：

- **阻塞** P1 的受钉落盘与 G1 签收：P1-1..P1-4 触碰 `CHECKER_INPUT_SCHEMA.md`、artifact schema、A.2/coverage，P1-5 回归依赖这些产物；T-184 未关闭时不得改这些受钉对象，也不得关闭 G1。
- **不阻塞** P1 的只读盘点、方案草稿与裁定消费：读 schema、写 `spec/PREDICATION_RULINGS.md`、试算字段影响可以在复核期间进行，但不得落盘为受钉改动。
- **截止点**：G1 第 5 条之前必须关闭；T-184 的 due 为“M1 出口前”。

## 3. P1：表示层字段（输入 350–650k / 输出 30–60k / 2–4 h）

### 3.1 工作分解

P1 的四个字段方向按“契约定形状、配置定取值域与阈值、运行时定退化”分层，见 `spec/PREDICATION_RULINGS.md`。R1/R3/R4 已于 2026-11-18 裁定，P1 可开工；受钉落盘仍由 T-184 阻塞，实现与只读盘点先行。

**验收基准隔离**：P1 的 `currency` / `strict` 收紧以 P1 之后的契约与配置为验收基准；`validation/d6` 的现有三臂实测、题卡与期望值绑定的是 P0 契约，P1-5 不得用新口径回收或改写这批数据，契约版本与摘要由 D6 那一路在收工后另行登记。

| 编号 | 缺口 | 工作 | 输入 token | 输出 token | 墙钟 | 依赖 |
|---|---|---|---|---|---|---|
| P1-1 | G-023 | `currency` 进预算/挣值/状态金额工件的契约；允许币种集合进 `CFG-16`（与 `CFG-09` 共用，默认 5 币种）；缺/越界由运行时退化；跨币种汇总一律 `cannot_evaluate` | 90–160k | 8–15k | 0.5–1 h | P0 + R1 已裁 |
| P1-2 | G-024 | 两个上限从 schema 移除，改由 `CFG-17 duration_limit_days`（默认 36500）在运行时比较；schema 只留“整数天、从项目开始日计”的形状 | 70–130k | 6–12k | 0.4–0.8 h | P0 |
| P1-3 | G-025 | 核心六类进 schema 与术语表；项目扩展与归并理由进 `CFG-18`（默认空表，缺理由即配置无效）；未知类别由运行时判违规（1）（**2026-11-21 更正**：原表述 `undefined_enum_value`/3；越界是已判出的事实，见 RULINGS §11 通则；类别缺失判 3） | 80–150k | 6–12k | 0.4–0.8 h | P0 + R3 已裁 |
| P1-4 | G-029 | `wbs_node_ids` 与 `lag` 的形状进契约但不进 `required`；严格度进 `CFG-19`（默认 `strict`），strict 入口拒绝、lenient 判 `cannot_evaluate` | 80–150k | 7–13k | 0.4–0.8 h | P0 + R4 已裁 |
| P1-5 | 回归 | 69 个 A.1 样例 + D6 题集重跑；覆盖表更新。D6 目录由另一路占用，只读运行、协调后再跑，不编辑 `validation/d6/**` | 30–60k | 3–8k | 0.3–0.6 h | P1-1..P1-4、T-184 关闭 |

### 3.2 迁移影响盘点（2026-11-18，只读）

**R4 / strict（依赖图字段）**：全仓 10 个依赖图实例中，8 个字段齐全；2 个会因 strict 从 `cannot_evaluate`（3）变为入口拒绝（2）：

| 文件 | 缺什么 | 现语义 | strict 后 | 关联题 |
|---|---|---|---|---|
| `validation/cases/synthetic/SYN-DEP-NOWBS/inputs/dependency-graph.json` | `data.wbs_node_ids` | 3 | 2 | D6-SYN-03 |
| `validation/cases/NAO-UNIVERSAL-CREDIT/inputs/dependency-graph-no-lag.json` | 4 条依赖的 `lag` | 3 | 2 | D6-PUB-08 |

两者都是负例。P1 只登记该差异，不改 D6 题卡与期望值：D6 这批数据绑定 P0 契约，从码 3 到码 2 的口径留作下一轮验收基准，不回收本次实测。其余 8 个实例（含 `runtime/demo/inputs/schedule.json`）不受影响。

**R1 / currency（金额工件）**：4 个 `evm-record` 与 6 个 `status-snapshot` 没有 `currency`；该字段进契约但不进 `required`，缺失由运行时判 `cannot_evaluate`（3），不在入口报错。涉及 D6 题：`D6-PUB-04/05/06/11/17/19`、`D6-SYN-08/09`；`runtime/demo` 的 `evm.json`、`status.json` 也缺。8 个 `cost-budget` 已有 `currency`（CNY/GBP）：与 `CFG-09` 同币种者不受影响，异币种者从违规（1）改为不可判定（3）。

**R3 / 风险类别**：现有类别都在五类核心内，扩为六类不产生迁移；`CFG-18` 默认空表，行为不变。

**R2 / 期限**：现有 `duration_days` 最大 3200、`due_day` 最大 3280，均低于 36500；上限下沉不产生迁移。Universal Credit 的 2028 目标此前因 3650 上限没有表达，P1-2 后可补。

### 3.3 验收判据（G1）

1. G-023/024/025/029 各自：要么关闭（有复核记录），要么显式降级并写明“为什么仍不可判”；不得只改文档不改 schema。
2. 四个缺口对应的检查在正例上不再 `cannot_evaluate`；缺字段的负例在 `strict` 下入口拒绝（2），在 `lenient` 下稳定给 `missing_input`/`insufficient_input`（3），不得空真通过。
3. 69 个 A.1 样例、D6 34 题回归结果与 P0 基线可比；新增差异逐条解释。
4. `spec/CHECKER_INPUT_SCHEMA.md` 与 schema 的字段/枚举一致；`scripts/pm_check.py` 的五值退出码语义不变。
5. 受钉 schema/输入契约完成复核与 `spec-pins.json` 更新。

### 3.4 钉扎与复核范围

- **`spec/CHECKER_INPUT_SCHEMA.md`**：整文件受钉，必须复核 + `--write`。
- **`runtime/artifacts/deviation-report.schema.json`**：受钉；若 G-029 触及它，按同流程。
- **其余 4 个 artifact schema**（status-snapshot、evm-record、risk-register、dependency-graph 中实际改动者）：当前不在 `spec-pins.json`，但仍属 ADR-0019 的受钉 schema 纪律与打包指纹范围；改动需在 CHANGELOG 记录并重跑打包校验，不得绕过。
- **coverage.json**：若覆盖表变，受钉，需复核。
- **ADR-0021 来源准入**：G-023 的币种属于来源字段语义，若涉及来源登记表，按 ADR-0021 的准入规则办，不在本计划内自行扩权。

## 4. P2：受限 DSL（输入 700k–1.3M / 输出 120–220k / 6–12.5 h）

### 4.1 工作分解

| 编号 | 工作 | 产物 | 输入 token | 输出 token | 墙钟 | 依赖 |
|---|---|---|---|---|---|---|
| P2-1 | 实现 `scripts/predicate_dsl.py`（待编写）：词法/语法（设计 §3.2）、类型检查、三值求值、稳定 finding | 纯标准库模块 + 单元测试 | 350–600k | 60–100k | 3–6 h | P0 |
| P2-2 | 编写期 linter：R1–R12 拒绝规则、节点数/量词深度上限、词项闭集核对 | `scripts/predicate_lint.py`（待编写）+ 12 组负例 | 100–180k | 15–30k | 1–2 h | P2-1 |
| P2-3 | 首批迁移 10 条 mechanical 结构子句（单工件、无跨工件 join，覆盖 ≥5 个 check_id） | A.2 谓词表达式 + 算子映射 | 150–300k | 25–50k | 1–2.5 h | P2-1、P2-2、P0 |
| P2-4 | 差分验收：69 个 A.1 样例上旧算子 vs DSL 的 verdict/reason/finding 三重一致 | 差分脚本 + 报告 | 70–140k | 10–25k | 0.5–1 h | P2-3 |
| P2-5 | 文档与登记：DSL 版本、内置函数白名单、拒绝码表 | `spec/PREDICATION_DESIGN.md` 附录或独立小节 | 30–80k | 10–15k | 0.5–1 h | P2-1..P2-4 |

### 4.2 验收判据（G2）

1. 首批 10 条子句全部为 P0 标注的 `mechanical`，且均为单工件；7 个计算算子、7 条 proxy/human 未迁。
2. 69 个样例的 verdict/reason/finding 集合逐条一致；任一不一致即回退该子句，不得修改期望来迁就实现。
3. R1–R12 各有负例，均被 linter 拒绝并给出编号；递归、跨工件 join、正则、运行期翻译四类必须覆盖。
4. 三值测试覆盖：缺键、类型错、空数组 `forall`（vacuous）、`not unknown`、`unknown and false`、`unknown or true`。
5. 零第三方依赖（仅标准库）；无时钟/随机/网络/环境变量读取；同一输入重复运行字节级一致。
6. 性能基线：单工件 1,000 条记录、64 节点表达式在 1 秒内完成（粗基线，超出则记录并复核）。

### 4.3 钉扎与复核范围

- **A.2 谓词表达式列**：新增受钉内容，按 A.2 流程复核 + `--write`。
- **coverage.json**：若为 DSL 增样例，受钉，需复核。
- **checker 快照**：若 DSL 接入 `validation/checker-prototype/checker.py`，同步 `validation/pinned/checker.py`。
- **新脚本**：不在 spec-pins；需自测 + CHANGELOG。

## 5. P3：反述与三视图（输入 200–350k / 输出 30–60k / 1.5–3 h，可并行）

| 编号 | 工作 | 产物 | 输入 token | 输出 token | 墙钟 |
|---|---|---|---|---|---|
| P3-1 | 反述资产 schema 与目录（`spec/paraphrase/<clause_id>.json`） | schema + 样例 | 60–100k | 8–15k | 0.4–0.8 h |
| P3-2 | 渲染器：条款/解释/入门三视图；`generated`/`do_not_edit` 头；损失标注 | `scripts/render_paraphrase.py`（待编写） | 90–150k | 12–25k | 0.6–1.2 h |
| P3-3 | 成对校验：谓词与反述同版本、哈希一致；手改视图被检出 | 校验脚本 + 负例 | 40–70k | 6–12k | 0.3–0.6 h |
| P3-4 | 文档：三视图读者与“不得作判定依据”的边界 | 设计附录 | 10–30k | 4–8k | 0.2–0.4 h |

**G3**：三视图可从同一谓词稳定生成；手改视图触发失败；解释视图逐条标注五类损失；条款视图不含叙事替代谓词。

## 6. 依赖图与关键路径

```text
P0-1 → P0-2 → P0-4
  └──→ P0-3 → P0-4
P0-4 ──→ P1-1..P1-4 → P1-5
P0-4 ──→ P2-1 → P2-2 → P2-3 → P2-4 → P2-5
P0-4 ──→ P3-1 → P3-2 → P3-3 → P3-4
P2-3 ──→ P3（条款视图的完整谓词来源）
```

关键路径：P0-1 → P0-2 → P0-4 → P2-1 → P2-2 → P2-3 → P2-4。P1 不在关键路径上，但 P1 的字段决定 P2 迁移后 `cannot_evaluate` 的数量；若 P2 先于 P1 完成，需在差分报告中单列“因缺字段产生的 unknown”，不得算作 DSL 失败。

## 7. 钉扎、复核与留痕总表

| 文件/区段 | 是否受钉 | 变更流程 | 备注 |
|---|---|---|---|
| `spec/methods/deterministic-checker.md#A.2` | 是 | 非同源复核 + `--write --basis` + history | P0/P2；当前欠账 T-184，按 §2.4 |
| `spec/methods/deterministic-checker.md#A.1` | 是 | 同上 | 仅当增改样例 |
| `validation/checker-prototype/coverage.json` | 是 | 同上 | P0/P1/P2 若改覆盖 |
| `spec/CHECKER_INPUT_SCHEMA.md` | 是 | 同上 | P1 |
| `runtime/artifacts/deviation-report.schema.json` | 是 | 同上 | 仅当触及 |
| 其他 `runtime/artifacts/*.schema.json` | 否（spec-pins） | ADR-0019 纪律 + 打包指纹 + CHANGELOG | P1 |
| `validation/pinned/checker.py` | 快照 | 先改原型，再同步快照，`check_checker_pins.py` rc=0 | P0/P2 |
| `scripts/check_three_table.py` | 否 | 普通改动 + 负例 | P0 |
| `scripts/predicate_dsl.py` / `scripts/predicate_lint.py`（待编写） | 否 | 新增，标准库 | P2 |
| `spec/paraphrase/**` | 否（暂） | 生成 + 哈希校验 | P3；若被 A.2 引用需登记 |
| `spec/PREDICATION_RULINGS.md` | 否 | 文档变更；裁定结果写入 ADR/本计划 | P1 前置 |
| `spec/PREDICATION_DESIGN.md` / `PREDICATION_PLAN.md` | 否 | 文档变更 | 本计划；后续若进入 A.2 引用再评估 |

**禁止**：把“无复核声明”写成“认可”或据此关闭 G0；用修改期望值掩盖差分失败；跳过 P0 直接改 schema/DSL；在 P1 未裁定时先改受钉 schema。复核未完成时按 AGENTS 3.5.3 以 `Hook-Bypass: pin-review-debt` 提交，并在 T-184 记账；这允许提交，不允许放行。

## 8. 风险与回退

| 风险 | 触发信号 | 回退 |
|---|---|---|
| A.2 两列与既有 `check_three_table` 解析不兼容 | A 表派生失败 | 保留旧表，新增列先只读校验；解析器回归后再启用 |
| `G-F2#2` 降级导致既有正例变 `cannot_evaluate` | 69 样例回归差异 | 在覆盖表注明是有意的语义变化，补人类签收样例；不得改回布尔 |
| P1 裁定延迟（G-025） | 枚举扩展未获准 | 先走 `category_mapping` 记录路径，保持可判但不扩枚举 |
| DSL 求值器 bug | 差分不一致 | 回退该子句到 Python 算子；不得改期望 |
| 受钉复核排期 | pins 无法 `--write` 或复核人未指派 | 可提交但标记欠账（T-184），不关闭 G0；不以声明当认可；受钉改动冻结直至复核完成 |
| P3 视图手改 | 哈希不一致 | 重新生成；视图不入判定链 |

## 9. 计划自身的 DoD

- [ ] P0/P1/P2 各有独立 gate，且 gate 判据可执行（命令 + 期望 rc/差异数）。
- [ ] 每个 gate 标明受钉区段与复核责任，不把复核写成执行方自签。
- [ ] P2 迁移清单不早于 P0 完成；P1 不早于 P0。
- [ ] 估算明确标注为推算；P0+P1 合计 530–970k 输入 / 48–95k 输出 / 3–6.5 h，对外换算 3.9–7.1 人日，与 ADR 的 4–7 人日区间一致。
- [ ] 未触碰 `validation/d6/results/**` 与 `validation/d6/acceptance.json`；D6 仅作为回归读取方。
