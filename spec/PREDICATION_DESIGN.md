# 谓词化设计（ADR-0022 的实现规格）

- **状态**：设计稿（随 ADR-0022 `accepted` 生效；实现按 `spec/PREDICATION_PLAN.md` 分阶段）
- **依据**：`adr/0022-predication-scope-and-authority.md`
- **范围**：只覆盖检查层。`GRAMMAR.md` 规则正文、`SOURCE_LEDGER.md` 来源语义、方法适用性均不在本设计内。
- **非目标**：整层谓词化；运行期自然语言→谓词翻译；引入 z3/Rego/CEL/Datalog 作为全局判定层；关闭 G-017；解决 T-105。

## 1. 现状基线

| 面 | 数量 | 载体 |
|---|---|---|
| 治理 check_id | 17 | `spec/methods/deterministic-checker.md` §A 注册表 |
| A.2 子句 | 41 | 同文件 §A.2（34 真谓词 / 7 名义谓词） |
| 运行时算子 | 41（34 检查 + 7 计算） | `scripts/pm_caps.py` 的 `CHECK_REGISTRY` / `COMPUTE_REGISTRY` |
| 工件 schema | 7 | `runtime/artifacts/*.schema.json`，`x-checks` 并集 34 |
| 覆盖样例 | 69 个唯一 A.1 样例；91 条子句级正/负例引用 | `validation/checker-prototype/coverage.json` |
| 元检查 | 15 条三表规则、38 条 clause-basis、spec pins 等 | `scripts/check_three_table.py` 等 |

设计只改“判定如何被登记、表达、求值、署名”，不改上述数量所代表的规则语义。

## 2. 判定登记（P0）

### 2.1 A.2 增列

在 A.2 表**行尾**增加两列，保持其余列语义与列序不变：

| 列 | 取值 | 约束 |
|---|---|---|
| `判定类型` | `mechanical` / `proxy` / `human` / `computed` | 41/41 必填，不得空 |
| `代理依据` | 字段路径或 `—` | `proxy` 必填；其他必须为 `—` |

**列位置裁决**：两列放在行尾，不插在“子句（判定条件）”之后。理由是 A.2 现有消费者按固定下标读取第 3–7 列（`check_coverage_gate.py`、原型 `parse_clauses`、`check_three_table.py` 的 A 表派生），中途插列会同时移动所有后续下标，并迫使 41 行与 4 个消费者在同批改写；行尾追加保持既有下标与差异最小，且判定登记是与“覆盖/规则状态”并列的元数据，放在尾部语义上也成立。设计稿原句“位置在子句之后”已按此裁决改写。

四种类型的定义：

- **mechanical**：判定条件可由已注册算子对 schema 字段机械求值，结果属于四值封闭集；不得依赖自由文本语义。
- **proxy**：判定条件只检查规范语义的代理（非空、存在、枚举、布尔、状态自报），语义本身仍需人读；`代理依据` 写明代理字段。
- **human**：判定必须由具名人类/复核方按封闭判据作出，机器只记录结论与证据；不得伪装成 mechanical。
- **computed**：由 7 个计算算子产生的中间量（CPM、EVM、rollup 等），不是独立义务判定；其正确性由对应 mechanical 子句消费。

### 2.2 强制规则（`check_three_table.py`）

新增规则（编号续 9）：

1. A.2 每行两列均非空；`判定类型` ∈ 四值闭集。
2. `mechanical` 行必须有承接实现：A.2 承接的是**治理 `check_id`**，在原型 `CHECKS` 中查找；若某个 `check_id` 改用**运行时算子命名空间**（`scripts/pm_caps.py` 的 `CHECK_REGISTRY`），则还须在该算子的工件 `x-checks` 绑定中存在。两个命名空间不共用名称，不能互相替代；两处都找不到即 rc=1。
3. `proxy` 行必须写非空 `代理依据`，路径的**每个段**（去掉 `[]`）都能在 `spec/CHECKER_INPUT_SCHEMA.md` 第 2 节的对象名或键名中找到；找不到即 rc=1。路径的实例存在性不在此规则内（空数组合法）。
4. `human` 行必须写判定人与封闭判据（A.2 条件列内以“判据：”开头）；否则 rc=1。
5. `computed` 行不得直接出现在任何 `check_id` 的判定列；P0 只强制这一条。A.2 尚无“消费方”列，“只能被 mechanical 消费”在 P2 引入 computed 行时随消费列一起校验。
6. 7 条名义谓词白名单固定为：`G-C1#2`/`G-C2#1`/`G-D2#2`/`G-F1#2`/`G-F2#2`/`G-F3#2`/`G-G1#2` 均为 `proxy`；白名单外的 proxy/human 一律 rc=1，新增/删除需 ADR。
7. A 表由 A.2 `--write` 派生时，判定类型与代理依据进入**子句指纹**：手改 A 表、或只改 A.2 两列而不重建 A 表，都会使指纹不一致而失败。A 表一行一 `check_id`，无法逐子句容纳两列，故“同步带出两列”由指纹绑定实现，而不是新增 A 表列。

### 2.3 finding 署名

每个 finding 至少包含：

```json
{
  "finding_id": "sha256(clause_id|evidence_path|reason)[:12]",
  "clause_id": "G-D2#2",
  "check_id": "ALL_IMPROVEMENT_ASSUMPTION",
  "judgment_type": "proxy",
  "proxy_basis": "`changes[].assumption.status`, `assertions[].assumption.status`",
  "verdict": "pass|fail|cannot_evaluate|not_applicable",
  "reason": "approval_basis_before_verification",
  "evidence_path": ["changes[].assumption.status", "assertions[].assumption.status"]
}
```

示例即 `G-D2#2` 的实际形态：两条代理依据（`changes[].assumption.status` 与
`assertions[].assumption.status`），`proxy_basis` 保留 A.2 声明原文，
`evidence_path` 为去装饰的路径数组（见下方字段裁决）。

约束：

- 排序固定为 `clause_id`、`evidence_path`、`reason`，保证同一输入输出稳定；该排序由 P1 的 finding 输出层落实，P0 的聚合仍取 A.2 行序。
- 聚合规则不变：任一 `fail` → `fail`；否则任一 `cannot_evaluate` → `cannot_evaluate`；否则 `pass`；`not_applicable` 只在 applicability 为假时出现。
- `evidence_path` 在 P0 是**声明路径**（保留 `[]`，表示“该子句检查的字段位置”），不是具体实例下标。具体实例路径（如 `$.changes[3].assumption.status`）需要逐算子记录命中元素，留给 P1/P2 的 DSL 求值器；P0 不为此改造 34 个算子。
- `witness`（`actual`/`expected`）不在 P0 finding 内。P0 的算子只返回 verdict/reason/子句，没有统一的“实际值/期望值”出口；P1 迁移到受限 DSL 后由求值器生成 witness，届时再写入 finding。
- `judgment_type=human` 的 finding 不伪装成人类已判定：机器输出 `verdict=cannot_evaluate`、`reason=pending_human`，人工签收后才由签收方把最终结论写入记录；不得输出 `pass`。
- `[proxy]` 标记属于人类可读输出层（P1 的 finding 列表/报告）；P0 的 JSON/接口以 `judgment_type` 字段区分，原型自测输出不含逐条 finding 列表，故不打印该标记。

**finding 字段裁决**：设计稿原写法用 `reason_code`、`witness` 和具体 `$.…[3]…` 示例，实现使用检查器既有的 `reason` 字段、P0 不产出 witness、`evidence_path` 为去装饰的字段路径（单条为字符串、多条为数组，`mechanical`/`human` 为 `null`）。选择“实现方向”是因为 `reason` 已由 `CHECKER_INPUT_SCHEMA.md` §1.13 与 A.2 原因码列定义，另造 `reason_code` 会形成第二套原因码真相；`witness` 与实例路径需要改造全部算子，超出 P0 的“finding 署名”范围，且 P1 的 DSL 求值器天然具备这两项。设计稿已按此改写，不再保留旧写法。

## 3. 受限 DSL 目标形态（P2）

### 3.1 值域与类型

允许的类型：`bool`、`string`、`enum`（封闭）、`number`（十进制，金额用 `Decimal`）、`date`（ISO-8601）、`id/ref`、`array<T>`（有限）、`object`（仅路径访问）。

禁止：浮点金额、隐式类型转换、`null` 参与大小比较、跨工件自由 join。

### 3.2 语法（最小片段）

```ebnf
expr       := or_expr
or_expr    := and_expr ("or" and_expr)*
and_expr   := not_expr ("and" not_expr)*
not_expr   := ["not"] atom
atom       := "(" expr ")" | comparison | membership | existence | quantified | ref_check
comparison := path op literal
op         := "=" | "!=" | "<" | "<=" | ">" | ">="
membership := path "in" "{" literal ("," literal)* "}"
existence  := "exists" "(" path ")"
quantified := ("forall" | "exists") "(" ident "in" path ":" expr ")"
ref_check  := "ref" "(" path "," registry_name ")"
path       := "$" ("." ident | "[" INT "]")*
literal    := string | number | "true" | "false" | "null" | date
```

语义限制：

- `forall/exists` 只遍历**输入工件中实际存在的数组**（有限域），不做跨工件闭包、不做递归；
- 量词嵌套深度 ≤ 2，表达式节点数 ≤ 64；
- 无算术、无函数定义、无聚合（`count/sum/min/max` 不在首批）、无正则、无字符串相似度；
- `ref` 只允许指向闭集登记表（`spec/` 下的枚举/注册表，清单写死在求值器）；
- 所有标识符区分大小写，仅 ASCII；中文字符只允许出现在字符串字面量。

### 3.3 求值语义

三值 Kleene：`true` / `false` / `unknown`。

- 路径缺失 → `unknown`，原因 `missing_input`；
- 类型不符 → `unknown`，原因 `undefined_type`（编写期能静态发现的，加载即拒绝）；
- `not unknown = unknown`；`unknown and false = false`；`unknown or true = true`；
- `forall` 在空数组上为 `true`，但 finding 记 `vacuous=true`；`exists` 在空数组上为 `false`；
- `in` 的集合必须是 schema 声明的封闭枚举；否则加载即拒绝；
- 求值不得读取时钟、随机数、网络、环境变量；同一输入必须字节级稳定输出。

### 3.4 拒绝规则（编写期，不入库）

| 编号 | 拒绝对象 | 理由 |
|---|---|---|
| R1 | 未登记的谓词名/字段名/枚举值 | 词项闭集 |
| R2 | 递归、自引用、互引用 | 不可终止 |
| R3 | 函数定义、lambda、宏 | 表达力越界 |
| R4 | 跨工件无声明 join、开放世界推理 | 输入域不确定 |
| R5 | 算术、聚合、排序 | 应由 computed 算子承担 |
| R6 | 正则、字符串相似度、语义相似 | 不可判定/不稳定 |
| R7 | 否定即失败（negation as failure） | 与三值语义冲突 |
| R8 | 量词嵌套 > 2 或节点数 > 64 | 复杂度上限 |
| R9 | 自然语言片段、运行期翻译 | 违反 ADR 第 2 条 |
| R10 | `not_applicable` 无 applicability 谓词 | 结论不可解释 |
| R11 | 未在 `CHECKER_INPUT_SCHEMA.md` 定义的路径 | 输入域不闭合 |
| R12 | 依赖外部命令/网络/文件的表达式 | 可复现性 |

拒绝必须给出 `R*` 编号与路径，写入编写期报告，不进入运行期。

### 3.5 迁移策略

- 只迁 **mechanical** 且**单工件、无跨工件 join** 的 34 条结构子句；
- 7 个计算算子（`schedule.cpm`、`budget.rollup`、`risk.ranking`、`status.collect`、`deviation.map`、`evm.metrics`、`audit.append`）留在 Python；
- 7 条 proxy/human 子句不迁 DSL；
- 差分验收：同一 69 个 A.1 样例，旧算子与新 DSL 的 verdict/reason/finding 集合必须逐条一致；不一致即回退，不得以“新实现更合理”为由改期望。

## 4. 翻译供给与词项闭集

### 4.1 三种供给

| 供给 | 输入 | 产物 | 复核 |
|---|---|---|---|
| 人写 | A.2 条件 + 登记词项 | 谓词表达式 | 非同源复核，记录 `review_ref` |
| 模板 + 槽位 | 固定句式 + 枚举/引用槽位 | 谓词表达式 | 槽位值必须来自登记表；模板变更走 ADR |
| 机械抽取 | schema / 算子表 / 结构化台账 | 谓词表达式 | 抽取脚本 + 差分测试 |

三种供给的产物统一写入 A.2 的“谓词表达式”（P2 增列）或 `spec/paraphrase/` 资产；**运行期只读**。

### 4.2 词项闭集

- 谓词名、关系词：必须在既有登记表（`GRAMMAR.md` 术语、`spec/clause-registry.json`、`SOURCE_LEDGER.md` 派生词项）中出现；
- 枚举值：必须等于 schema 的封闭枚举；
- 字段路径：每个段（去掉 `[]`）必须能在 `spec/CHECKER_INPUT_SCHEMA.md` 第 2 节找到；
- 未登记词项在编写期拒绝（R1），**不得**在运行期做同义词映射或模型猜测。

## 5. 反述机制与三视图

### 5.1 成对保存

每个可判定子句保存一对资产：

```json
{
  "clause_id": "G-D2#2",
  "predicate": "changes[].assumption.status = \"satisfied\"",
  "paraphrase": "验证条件满足前不得作为批准依据；当前实现只读取 status 声明。",
  "judgment_type": "proxy",
  "view": "clause",
  "source_commit": "<sha>",
  "generated_by": "human|template|extractor",
  "review_ref": "<非同源复核报告路径>"
}
```

- 谓词与反述同版本、同 `clause_id`，任一变更必须成对更新；
- 反述由谓词生成或人写后与谓词比对，不允许只改一边；
- 派生散文带 `generated: true` 与 `do_not_edit: true` 头。

### 5.2 三视图

| 视图 | 读者 | 内容 | 是否可作判定依据 |
|---|---|---|---|
| 条款视图 | 检查器/复核方 | 谓词 + A.2 条件 + 原因码 + 证据路径 | 是（以谓词为准） |
| 解释视图 | 维护者 | 谓词 + 理由 + 反例 + 已知损失 | 否 |
| 入门视图 | 新读者 | 叙事化说明、示例、术语表 | 否 |

只允许从谓词生成视图；视图手改在下一次生成时被覆盖，且不回流谓词。三视图均不是新的事实来源。

### 5.3 往返损失清单

术语压平、模态塌缩（“应/宜/可”变陈述句）、理由丢失、层级错位（子句与规则层级混淆）、语域退化（规范语变说明语）。解释视图必须逐条标注发生了哪类损失；条款视图不得使用叙事替代谓词。

## 6. 7 条名义谓词的处置

| 子句 | 代理现状 | 处置 | 目标判据 | 阶段 |
|---|---|---|---|---|
| `G-C2#1` | 同 `subject`/`property` 比较，但两者可缺失（当前会落入 `(None,None)` 分组） | **升格** | P1 令 `subject`/`property`/`value` 必填且为非空标量；显式三元组冲突判 `mechanical`；身份无法确定时 `cannot_evaluate`，不猜 | P1 |
| `G-C1#2` | `statement` 非空 + `statement_kind` 枚举 | **明标代理** | `proxy_basis=assertions[].statement, assertions[].statement_kind`；语义准确性人判 | P0 |
| `G-D2#2` | `assumption.status == satisfied` | **明标代理** | `proxy_basis=changes[].assumption.status, assertions[].assumption.status`；P1 增 `verification_evidence_ref`，仍为声明 | P0/P1 |
| `G-F1#2` | 四个键非空（`outcomes`/`constraints`/`accountable`/`authorizing_assertion`） | **明标代理** | `proxy_basis=charters[].outcomes, charters[].constraints, charters[].accountable, charters[].authorizing_assertion` | P0 |
| `G-F2#2` | `accountable_confirmation` 接受具名字符串引用（此前仅按布尔理解） | **明标代理（改判 proxy）** | `proxy_basis=assertions[].accountable_confirmation, actors[].type`；机器只核具名 `Accountable` 引用代理字段（合法引用 pass，缺失/布尔/非法类型 `cannot_evaluate`/`pending_human`），真实签收语义仍由人类评审复核（ADR-0062） | P0（0350 改判） |
| `G-F3#2` | 四个键非空（`deliverable_form`/`acceptance_criteria`/`constrained_by`/`accountable_signature`） | **明标代理** | `proxy_basis=contracts[].deliverable_form, contracts[].acceptance_criteria, contracts[].constrained_by, contracts[].accountable_signature` | P0 |
| `G-G1#2` | 四个键非空（`trimmed_rule`/`rationale`/`scope`/`approver`） | **明标代理** | `proxy_basis=tailoring_records[].trimmed_rule, tailoring_records[].rationale, tailoring_records[].scope, tailoring_records[].approver` | P0 |

约束：`G-F2#2` 改判 `proxy` 后，机器只核具名引用与 `actors[].type` 代理字段：合法具名引用为 `pass`，缺失/布尔/非法类型为 `cannot_evaluate`（原因码 `pending_human`）；代理 `pass` 不等于语义签收已核实，真实签收语义仍由人类评审复核；不得用布尔 `true` 冒充签收。其余 6 条保留现 severity，不因标注而改变阻断力。

## 7. 与既有缺口/工作项的关系

| 项 | 关系 | 本设计是否关闭 |
|---|---|---|
| `G-017` | 语义忠实仍无机器证明；本设计把 proxy/human 显式化，避免绿字被误读，但不提供全文语义等价 | **否**，维持 `open`，由非同源复核承接 |
| `GAP-023` | 状态/挣值工件缺币种字段；P1 增字段并扩展货币核对 | P1 关闭候选，需复核 |
| `GAP-024` | `due_day` 上限装不下长周期；P1 选择日期/相对期限/声明边界三选一 | P1 裁定后关闭候选 |
| `GAP-025` | 风险类别闭集缺“治理”；P1 记录为“按五类就近归类”或扩展枚举（需裁定） | P1 裁定后关闭候选 |
| `GAP-029` | `wbs_node_ids`/`lag` 可选导致 `cannot_evaluate`；P1 改为必填或显式 `insufficient_input` | P1 关闭候选 |
| `T-041` | active 规则三值覆盖；P0 只做判定类型登记，不替代覆盖用例 | 否 |
| `T-042` | 假设协议第 5 节 unknown 处置；与 `G-D2#2` 的 proxy 标注相关 | 否，联动 |
| `T-105` | 方法注册表的组合/筛选规则；属方法适用性，不在检查层 | **否，明确排除** |
| `T-133`/`T-150` | 非同源复核与 D6 表示层缺口；P1/P2 的验收依赖其流程 | 否 |

**R3 更正说明（2026-11-21，第九批）**：上层裁定写死判定语义三档——值越界 = 违规（1，已判出的事实）、字段缺失/无从判断 = `cannot_evaluate`（3）、程序自身不可用 = 4（与输入无关）；通则在 `PREDICATION_RULINGS.md` §11，优先于具体条目的历史表述。原 R3「未知类别 → `undefined_enum_value`（对应 3）」表述据此更正为违规（1），类别缺失仍判 3；理由：越界是已判出的事实，不是判不出来。**引用更正**：RULINGS §10 D-1 登记曾引「本文件 §7 G-023 行同」，经核上表 G-023/G-025 行并无该表述；其实在 `PREDICATION_PLAN.md` §3.1 P1-3（「未知类别由运行时判 `undefined_enum_value`」），已同步更正并留日期说明。检查器原型的 `undefined_enum_value` → `cannot_evaluate` 映射属 P0 验收基线（69 样例钉扎），不在本通则范围内（见 RULINGS §11 边界说明 5）。

## 8. 分层落点与接口

| 阶段 | 层 | 改动 | 产物 |
|---|---|---|---|
| P0 | 规约 + 检查器 | A.2 加两列；`check_three_table.py` 增 7 条规则；finding 增字段 | 判定登记 41/41；七类负例（§9-2） |
| P1 | 运行时 schema + 检查器 | 4 个 schema 增字段/收紧必填；`pm_caps.py` 调整对应算子；`CHECKER_INPUT_SCHEMA.md` 同步 | G-023/024/025/029 可判或显式出界 |
| P2 | 检查器（DSL） | 新增 `scripts/predicate_dsl.py`（待编写；解析/求值/三值）；首批 10 条结构子句迁移 | 69 样例差分一致；12 类拒绝负例 |
| P3 | 规约（视图） | `spec/paraphrase/` 资产 + 渲染器 | 三视图；损失标注 |

P0/P1 不引入新依赖；P2 只用标准库；P3 不参与运行期判定。

## 9. DoD

**验收基准隔离**：P1 的 `currency` 与 `strict` 收紧以 P1 之后的契约与配置为验收基准；`validation/d6` 的现有三臂实测、题卡与期望值绑定的是 P0 契约，P1 不得用新口径回收或改写这批数据。两批数据的契约版本号与摘要由各自路径分别登记，不得混用。

1. A.2 41/41 行有 `判定类型`；7 条名义谓词的类型与处置符合第 6 节；无 `mechanical` 无实现、无 `proxy` 无依据、无 `human` 无判据。
2. `check_three_table.py` 新增规则全部有正负例。**负例清单的唯一定义**为下列七类（规则 9–15 各一类，均 rc=1；实现与逐条自证见 `scripts/test_check_table_mutations.py` 的 M12–M21）：
   1. 规则 9：A.2 行少于 10 列（M12），或 `判定类型` 越出四值闭集（M21）；
   2. 规则 10：`mechanical` 子句的承接 `check_id` 无实现（原型 `CHECKS` 与运行时算子登记都没有）；
   3. 规则 11：`proxy` 代理依据的某个路径段未在 schema 第 2 节定义（必须打到深层段：根字段有定义时也要红）；
   4. 规则 12：`human` 判定条件未以“判据：”开头；
   5. 规则 13：`computed` 子句直接出现在某个 `check_id` 的判定列；
   6. 规则 14：名义谓词被降格/升格到白名单外，或白名单外的子句标成 `proxy`/`human`；
   7. 规则 15：含非 `mechanical` 子句的 A 表行，其子句指纹等于“排除判定类型/代理依据”的变体。
   其他文件引用时只写“设计 §9-2 的七类负例”，不再另列清单。
3. 34 个检查算子的 finding 均带 `clause_id`/`judgment_type`/`proxy_basis`/`evidence_path`；聚合与退出码不变；69 个样例回归一致。
4. G-023/024/025/029 在 P1 后要么关闭（有复核），要么显式降级并写明理由；不得以“已登记”代替“已判定”。
5. P2 迁移的每条子句在 69 个样例上 verdict/reason/finding 三重一致；12 类拒绝规则各有负例；无第三方依赖；三值测试覆盖空集/缺键/类型错/未知传播。
6. 受钉区段（A.2、`CHECKER_INPUT_SCHEMA.md`、schema）改动均按 `AGENTS.md` 3.5/3.5.3 留痕：`spec-pins.json` history、合格非同源复核或显式无复核声明；**不得**把无复核声明当作认可。
7. `G-017` 维持 `open`；`T-105` 不在本设计范围；权威方向未反转：`GRAMMAR.md` 未改、界面文本以母本为准、`check_spec_pins.py` 漂移检测仍在。

## 10. 风险

- **P2 求值器 bug 被当成语义结论**：用差分测试 + 负例 + 三值覆盖，不接受“新实现更合理”式改期望。
- **proxy 标注被误读为“已解决”**：A.2 与文档均写明“语义仍须人判”；finding 输出层（P1）强制 `[proxy]` 标记，P0 以 `judgment_type` 字段区分。
- **P1 改受钉 schema 触发长流程**：预算中不含裁定等待；未获裁定不得先改 schema。
- **反述视图被手改后失真**：`do_not_edit` + 生成覆盖 + 哈希比对；视图永远不是判定依据。

## 11. 设计与实现的口径差异登记（逐条核过；未关闭项写明关闭条件）

本节是差异的登记处，不宣称“已收敛”。每条只保留一个方向；标“已关闭”的表示对应文件已按采用方向改完，标“未关闭”的必须写明阻塞原因与关闭条件。代码注释与 `CHANGELOG.md` 只引用本节，不再单独定义。

| # | 差异 | 采用方向 | 设计落点 | 理由 |
|---|---|---|---|---|
| D1 | 两列插在“子句”之后 vs 追加在行尾 | **实现**（行尾） | §2.1 列位置裁决 | 保持既有 3–7 列下标不变，避免 41 行与 4 个消费者同批错位 |
| D2 | mechanical 查 `CHECK_REGISTRY`+`x-checks` vs 原型 `CHECKS` | **设计改写** | §2.2 规则 2 | A.2 承接治理 `check_id`，与运行时算子不同命名空间；`CHECKS` 才是实际实现者 |
| D3 | 代理路径“有定义” vs 仅查根字段 | **实现加强 + 设计改写** | §2.2 规则 3 | 改为逐段核对第 2 节对象/键，既保留可读路径又排除拼写错误 |
| D4 | computed“只能被 mechanical 消费” vs 仅禁止直连 | **设计收窄** | §2.2 规则 5 | A.2 无消费方列，P0 无法机械校验消费关系；P2 随消费列引入 |
| D5 | 名义谓词“proxy 或 human” vs 精确映射 | **设计改写** | §2.2 规则 6 | 精确映射才能防“把 human 写成 proxy”这类降格漂移 |
| D6 | A 表“同步带出两列” vs 指纹绑定 | **实现 + 设计改写** | §2.2 规则 7 | A 表一行一 `check_id`，逐子句两列无处安放；指纹绑定达到同等防篡改效果 |
| D7 | finding `reason_code`/`witness`/实例路径/`[proxy]` vs `reason`/无 witness/声明路径/`judgment_type` | **实现方向 + 设计改写** | §2.3 字段裁决、§10 | `reason` 已有单一定义；witness 与实例路径需改造 34 个算子，超出 P0；`[proxy]` 属 P1 输出层 |
| D8 | human“不产生 verdict” vs `cannot_evaluate/pending_human` | **实现** | §2.3 约束 | 四值封闭集不允许空 verdict；`cannot_evaluate` 明示机器不可判，不冒充人类结论 |
| D9 | `G-D2#2` 依据 `assumptions[].status` vs 两个实际载体 | **实现 + 设计改写** | §6 表、§2.3 示例 | schema 无 `assumptions[]`；实际载体是 `changes[].assumption.status` 与 `assertions[].assumption.status` |
| D10 | 样例/覆盖/规则数 68/90/8 vs 69/91/15 | **实现** | §1、§3.5、§9 | 新增 A.1.12-4 与规则 9–15 后的实际数量 |
| D11 | 计数 68/69 与旧字段名 `reason_code` 的残留（逐条清单见下） | **实现**（69；`reason`） | `AGENTS.md` §7bis.4；`PREDICATION_PLAN.md` §4.2；`TODO.md`；`validation/checker-prototype/checker.py` | A.1 增补与 finding 字段定稿后未同步；下列每条单独给去向，不再用一句“已收敛”概括 |

**D11 残留逐条去向**（2026-11-18 核过；2026-11-21 复核行号，修正 AGENTS 改动位置误记）：

| 位置 | 原文 | 去向 | 状态 / 关闭条件 |
|---|---|---|---|
| `AGENTS.md` §7bis.4 第 4 项（原 L504，现 L504） | “68 条样例” | 改为 69 | 已关闭（本批唯一实际改动处，`git diff` 仅此一行） |
| `AGENTS.md` §3.6.8（L245） | “A.1 全部 69 条样例” | 无需改动 | HEAD 时已是 69，从未写 68；此前台账把改动位置误记为这里，现更正 |
| `TODO.md` T-185（L50）/ T-186（L51） | “68 个 / 68 样例” | 改为 69 | 已关闭（现为“69 个 A.1 样例”/“69 样例差分一致”） |
| `TODO.md` T-151（L151）R2 出口 | “68 个既有样例” | 改为 69 | 已关闭（现为“69 个既有样例零退化”；同行批次 0095 追记的“68 样例”为历史记录，见下方“不回改”行）（原文已同步，批次 0197） |
| `PREDICATION_PLAN.md` §4.2-2（L156） | `reason_code` | 改为 `reason` | 已关闭（现为 verdict/reason/finding，全文件无 `reason_code`） |
| `validation/checker-prototype/checker.py` 模块 docstring（L2–L6） | `reason_code` | 改为 `reason` | 已关闭（docstring 现写 verdict / reason） |
| `PREDICATION_PLAN.md` §2.2-3（L50）、§2.4 对象 5（L78）；`TODO.md` T-184（L49）；本文 §8（L240 起，文字 L244） | “七类 / 6 组”三种口径 | 统一引用 §9-2 的七类负例 | 已关闭（四处均引“设计 §9-2”） |
| `.githooks/pre-commit` L27 | “原型样例 A.1（68 条）” | 改 69 | **文字已改 69，pin 未关闭**（批次 0123）：第三轮非同源复核通过，但 `--write` 被结构门拒绝——复核基线 `656df96` 处内容仍为 68，与改后工作区不一致（AGENTS 3.6.8 内容一致性门），且 `checker-pins --write` 要求全部已改对象均有有效 basis。关闭条件 = 上层提交含本改动的基线后重新取证并 `--write` |
| `spec/clause-registry.json` L419（`why` 字段） | “原型 68 条样例” | 改 69 | **文字已改 69，pin 未关闭**（批次 0123）：同上内容一致性门；另 `spec-pins --write` 先被 A.2 签收结构门阻断（A.2 basis 为无复核声明，签收基线/日期无法核验）。关闭条件 = A.2 结构门解除 + 含本改动的提交基线后重新取证并 `--write` |
| `TODO.md` T-151 批次 0095 追记（L151） | “68 样例未受影响” | 不回改 | **不回改**：历史批次记录，当时计数确为 68（A.1 增补发生在后续批次）；现行以 69 为准 |
| `adr/0022-predication-scope-and-authority.md` L109 | “68 个 A.1 唯一样例” | 不回改 | **不回改**：ADR 是决策时点记录，68 在当时成立；现行计数以 D10/本节为准 |
| `spec/D6_REBASELINE_PROPOSAL.md` L23、L28、L402、L443、L462、L463、L809、L874、L892 | 68 个样例 | 不回改 | **不回改**：历史提案快照且受 `spec-pins` 钉扎；如确需改，随该区段复审一并 `--write` |
