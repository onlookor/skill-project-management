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
| 覆盖样例 | 68 个唯一 A.1 样例；90 条子句级正/负例引用 | `validation/checker-prototype/coverage.json` |
| 元检查 | 8 条三表规则、38 条 clause-basis、spec pins 等 | `scripts/check_three_table.py` 等 |

设计只改“判定如何被登记、表达、求值、署名”，不改上述数量所代表的规则语义。

## 2. 判定登记（P0）

### 2.1 A.2 增列

在 A.2 表增加两列（位置在“子句（判定条件）”之后，保持其余列语义不变）：

| 列 | 取值 | 约束 |
|---|---|---|
| `判定类型` | `mechanical` / `proxy` / `human` / `computed` | 41/41 必填，不得空 |
| `代理依据` | 字段路径或 `—` | `proxy` 必填；其他必须为 `—` |

四种类型的定义：

- **mechanical**：判定条件可由已注册算子对 schema 字段机械求值，结果属于四值封闭集；不得依赖自由文本语义。
- **proxy**：判定条件只检查规范语义的代理（非空、存在、枚举、布尔、状态自报），语义本身仍需人读；`代理依据` 写明代理字段。
- **human**：判定必须由具名人类/复核方按封闭判据作出，机器只记录结论与证据；不得伪装成 mechanical。
- **computed**：由 7 个计算算子产生的中间量（CPM、EVM、rollup 等），不是独立义务判定；其正确性由对应 mechanical 子句消费。

### 2.2 强制规则（`check_three_table.py`）

新增规则（编号续 9）：

1. A.2 每行两列均非空；`判定类型` ∈ 四值闭集。
2. `mechanical` 行必须在 `CHECK_REGISTRY` 中找到承接算子，且该算子的 `x-checks` 绑定存在；否则 rc=1。
3. `proxy` 行必须写非空 `代理依据`，且该路径在 `spec/CHECKER_INPUT_SCHEMA.md` 有定义；否则 rc=1。
4. `human` 行必须写判定人与封闭判据（A.2 条件列内以“判据：”开头）；否则 rc=1。
5. `computed` 行不得直接出现在 `check_id` 的判定列，只能被 mechanical 行引用。
6. 7 条名义谓词的行必须为 `proxy` 或 `human`，不得标 `mechanical`；白名单写死在检查器内，新增/删除需 ADR。
7. A 表由 A.2 `--write` 派生时，同步带出两列；手改 A 表仍按既有规则失败。

### 2.3 finding 署名

每个 finding 至少包含：

```json
{
  "finding_id": "sha256(clause_id|evidence_path|reason_code)[:12]",
  "clause_id": "G-D2#2",
  "check_id": "ALL_IMPROVEMENT_ASSUMPTION",
  "judgment_type": "proxy",
  "proxy_basis": "assumptions[].status",
  "verdict": "pass|fail|cannot_evaluate|not_applicable",
  "reason_code": "approval_basis_before_verification",
  "evidence_path": "$.assumptions[3].status",
  "witness": {"actual": "pending", "expected": "satisfied"}
}
```

约束：

- 排序固定为 `clause_id`、`evidence_path`、`reason_code`，保证同一输入输出稳定；
- 聚合规则不变：任一 `fail` → `fail`；否则任一 `cannot_evaluate` → `cannot_evaluate`；否则 `pass`；`not_applicable` 只在 applicability 为假时出现；
- `judgment_type=proxy` 的 finding 必须在人类可读输出中带 `[proxy]` 标记，禁止与 mechanical 混排为同一置信度；
- `judgment_type=human` 的 finding 不产生机器 verdict，只产生 `pending_human` 记录，最终由人工签收写入 `verdict`。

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
- 差分验收：同一 68 个 A.1 样例，旧算子与新 DSL 的 verdict/reason_code/finding 集合必须逐条一致；不一致即回退，不得以“新实现更合理”为由改期望。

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
- 字段路径：必须能在 `spec/CHECKER_INPUT_SCHEMA.md` 解析；
- 未登记词项在编写期拒绝（R1），**不得**在运行期做同义词映射或模型猜测。

## 5. 反述机制与三视图

### 5.1 成对保存

每个可判定子句保存一对资产：

```json
{
  "clause_id": "G-D2#2",
  "predicate": "assumptions[].status = \"satisfied\"",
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
| `G-C1#2` | `statement` 非空 + `statement_kind` 枚举 | **明标代理** | `proxy_basis=statement/statement_kind`；语义准确性人判 | P0 |
| `G-D2#2` | `assumption.status == satisfied` | **明标代理** | `proxy_basis=assumptions[].status`；P1 增 `verification_evidence_ref`，仍为声明 | P0/P1 |
| `G-F1#2` | 四个键非空（`outcomes`/`constraints`/`accountable`/`authorizing_assertion`） | **明标代理** | `proxy_basis=charters[].{outcomes,constraints,accountable,authorizing_assertion}` | P0 |
| `G-F2#2` | `accountable_confirmation` 布尔 | **降级为 human** | 布尔无法代理“问责确认”；机器只记 `pending_human`，由具名人类签收 | P0 |
| `G-F3#2` | 四个键非空（`deliverable_form`/`acceptance_criteria`/`constrained_by`/`accountable_signature`） | **明标代理** | `proxy_basis=contracts[].{deliverable_form,acceptance_criteria,constrained_by,accountable_signature}` | P0 |
| `G-G1#2` | 四个键非空（`trimmed_rule`/`rationale`/`scope`/`approver`） | **明标代理** | `proxy_basis=tailoring_records[].{trimmed_rule,rationale,scope,approver}` | P0 |

约束：`G-F2#2` 降级后，其 `check_id` 的聚合结论在无人类签收时为 `cannot_evaluate`，不得为 `pass`；不得用布尔 `true` 冒充签收。其余 6 条保留现 severity，不因标注而改变阻断力。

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

## 8. 分层落点与接口

| 阶段 | 层 | 改动 | 产物 |
|---|---|---|---|
| P0 | 规约 + 检查器 | A.2 加两列；`check_three_table.py` 增 7 条规则；finding 增字段 | 判定登记 41/41；负例 6 组 |
| P1 | 运行时 schema + 检查器 | 4 个 schema 增字段/收紧必填；`pm_caps.py` 调整对应算子；`CHECKER_INPUT_SCHEMA.md` 同步 | G-023/024/025/029 可判或显式出界 |
| P2 | 检查器（DSL） | 新增 `scripts/predicate_dsl.py`（待编写；解析/求值/三值）；首批 10 条结构子句迁移 | 68 样例差分一致；12 类拒绝负例 |
| P3 | 规约（视图） | `spec/paraphrase/` 资产 + 渲染器 | 三视图；损失标注 |

P0/P1 不引入新依赖；P2 只用标准库；P3 不参与运行期判定。

## 9. DoD

1. A.2 41/41 行有 `判定类型`；7 条名义谓词的类型与处置符合第 6 节；无 `mechanical` 无实现、无 `proxy` 无依据、无 `human` 无判据。
2. `check_three_table.py` 新增规则全部有正负例；删除类型、伪造 mechanical、proxy 缺依据、human 缺判据四类负例均 rc=1。
3. 34 个检查算子的 finding 均带 `clause_id`/`judgment_type`/`proxy_basis`/`evidence_path`；聚合与退出码不变；68 个样例回归一致。
4. G-023/024/025/029 在 P1 后要么关闭（有复核），要么显式降级并写明理由；不得以“已登记”代替“已判定”。
5. P2 迁移的每条子句在 68 个样例上 verdict/reason/finding 三重一致；12 类拒绝规则各有负例；无第三方依赖；三值测试覆盖空集/缺键/类型错/未知传播。
6. 受钉区段（A.2、`CHECKER_INPUT_SCHEMA.md`、schema）改动均按 `AGENTS.md` 3.5/3.5.3 留痕：`spec-pins.json` history、合格非同源复核或显式无复核声明；**不得**把无复核声明当作认可。
7. `G-017` 维持 `open`；`T-105` 不在本设计范围；权威方向未反转：`GRAMMAR.md` 未改、界面文本以母本为准、`check_spec_pins.py` 漂移检测仍在。

## 10. 风险

- **P2 求值器 bug 被当成语义结论**：用差分测试 + 负例 + 三值覆盖，不接受“新实现更合理”式改期望。
- **proxy 标注被误读为“已解决”**：finding 输出强制 `[proxy]`，A.2 与文档均写明“语义仍须人判”。
- **P1 改受钉 schema 触发长流程**：预算中不含裁定等待；未获裁定不得先改 schema。
- **反述视图被手改后失真**：`do_not_edit` + 生成覆盖 + 哈希比对；视图永远不是判定依据。
