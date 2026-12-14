# 人类检查单方法（CM-HUMAN-CHECK）

**读者与用途**：人类责任方与签批角色。本文件回答三件事——哪些产出必须由人核对、核对什么、什么条件下不能签。
**权威关系**：本文件是方法声明文件，方法登记见 `spec/COMPILATION_METHODS.md`。severity 与规则状态的定义义以 `GLOSSARY.md#T-C-006`、`GLOSSARY.md#T-B-012` 为准；规则原文以 `GRAMMAR.md` 为准，检查执行与结论枚举以 `spec/methods/deterministic-checker.md` 为准。

## 核对对象清单

**severity 语义**（`GRAMMAR.md` 使用说明；定义义见 `GLOSSARY.md#T-C-006`）：`block` 违反即不合规、阻断；`warn` 违反需记录并说明；`advisory` 提示级、不阻断。规则状态为 `pending_reanchor` 或 `assumption` 时，产物中的实际 severity 降级为 `advisory`（`spec/methods/deterministic-checker.md` 第 4.5 节）。

**核对对象**：`validation/CHECKLIST.md` 是检查项规格的人类可读投影，不是检查执行器；清单与注册表不一致时以注册表为准。清单按规则组 A–G 列出全部 `check_id`（定义义见 `GLOSSARY.md#T-C-005`），每行携带规则编号、severity、规则状态、输入摘要与判定摘要。当前分布：A 组 2 项 `block`；B 组 2 项 `advisory`（规则状态 `active`）；C、D、E 组各 2 项（`block` 与 `warn` 各一）；F 组 4 项、G 组 3 项（规则状态 `assumption`，实际 severity 为 `advisory`）。

**按结论与 severity 分派人工义务**：

| 结论 | severity | 人工义务 |
|---|---|---|
| `fail` | `block` | 违反即不合规、阻断：该检查项未处置前不得签认 |
| `fail` | `warn` | 须记录并说明后方可继续 |
| `fail` | `advisory` | 仅记录、不阻断；规则状态为 `assumption` 时，转述只能写"未满足（假设级）"，不得写成"违规" |
| `cannot_evaluate` | 任意 | 不得当作通过；按缺输入处置（见"检查器沉默≠通过"节） |
| `pass` / `not_applicable` | 任意 | 无需处置；`not_applicable` 须确认由 `applicability.state = inapplicable` 触发 |

**读 severity 的位置**：severity 取失败子句中的最高级（`advisory` < `warn` < `block`），`pass` 时取注册表声明的 severity；同一 `check_id` 的不同失败子句可以给出不同 severity，人工核对以结论记录上的 severity 为准（`spec/methods/deterministic-checker.md` 附录 A.2）。

**判定类型为 `human` 的子句**：附录 A.2 中判定类型登记为 `human` 的子句只有 `G-F2#2`（承接的 `check_id` 是 `CLOSURE_ACCEPTANCE_LINK`）：判据是存在"已验收"断言时由具名 `Accountable` 引用签收，布尔 true 不构成签收；未满足时原因码为 `pending_human`。该子句只能由人判（`spec/methods/deterministic-checker.md` 附录 A.2；`validation/CHECKLIST.md` 规则组 F）。

**来源**：`GRAMMAR.md` 使用说明；`validation/CHECKLIST.md`（规则组 A–G 与执行纪律）；`spec/methods/deterministic-checker.md` 第 4.5 节与附录 A.2。

## 批准边界

**谁批准**（`CONSTITUTION.md` 第 1 条）：立法与治理职能的执行者是人类责任方，执行职能由确定性校验器 + 宿主运行时承担，生成模型不承担执行职能。批准是人的动作，不得由生成模型代签；只有 `accepted` 状态的 ADR 才能作为修改立法文件的依据（`CONSTITUTION.md` 第 4 条）。

**assumption 不是事实**（`CONSTITUTION.md` 第 6 条；定义义见 `GLOSSARY.md#T-B-002`）：`assumption` 不是成文法的一部分，不经过立法程序；不得被 `GRAMMAR.md` 引用，不得编译为阻断性检查，也不得在 PACT 中生成强制性的 Gate。它可以生成告警，不能生成禁令。

**下列任一情形不得签**（`spec/ASSUMPTION_PROTOCOL.md`）：

1. 假设区块的 `grounding_ref`（`GLOSSARY.md#T-B-003`）不是 `null`（第 2 节）。
2. `statement` 使用模糊措辞（"大致""可能""一般来说"）——模糊陈述无法被验证（第 2 节）。
3. `verification` 为空——无验证条件的假设只是未处理的信息缺口，须显式登记为待勘察项（第 2 节）。
4. 用途 A（保守假设，`GLOSSARY.md#T-B-004`）的 `expires_at` 写成"永久"（第 6 节）。
5. 把 `assumption` 当作永久豁免，或把 `assumption` 转述为事实（第 9 节）。
6. 待签结论依赖某条 `assumption` 却不标注依赖关系——此类结论只能作为条件性结论，条件性结论不得作为阻断性检查的依据（第 7 节）。
7. 规则状态为 `assumption` 的检查项输出 `fail` 被转述为"违规"——只能写"未满足（假设级）"（第 8 节）。

**接地未完成时**（`CONSTITUTION.md` 第 12.3 条）：`ungrounded` 阻断技能执行，不得产出任何决策；`partially_grounded` 的决策标 `provisional`，接地后批量补批准。

**延伸指针**：验证条件满足前不得作为批准依据的机械落点是 `G-D2#2`，原因码 `approval_basis_before_verification`，登记于 `spec/methods/deterministic-checker.md` 附录 A.2。

**来源**：`spec/ASSUMPTION_PROTOCOL.md` 第 2 节（并见第 6、7、8、9 节）；`CONSTITUTION.md` 第 1 条（并见第 4、6、12.3 条）。

## 配置未约定时

- **未配置即 `cannot_evaluate`**（`AGENTS.md` 1bis）：任何依赖未配置参数的检查，返回 `cannot_evaluate`，不得回落为通过，也不得用"常见做法"顶替。
- **不写死、不设默认值**：偏差阈值、采样频率等不得成为技能常量，技能也不内置默认值；未约定即"未配置"。机械落点见 `contracts/schema/runtime-config.schema.json`：判定性项无 default，缺失即 `cannot_evaluate`（退出码 3）；schema 不含任何 enable/disable/skip/ignore/waive 类字段，没有字段可以关闭某个检查。
- **跨配置不得比较**：不同配置下的通过率、偏差判定、状态结论互不可比；报告必须带配置快照指纹，缺指纹的结果不得用于验收或对外宣称。机械落点：工件以 `config_ref` 携带配置摘要（`GLOSSARY.md#T-F-014`）。
- **可配置优先的顺序**：先判可配置性，再决定归属（配置属运行契约层，随任务集与产出工件留痕），只有确实不可配置的才请人裁定，且裁定时必须写明"为什么不能做成配置"。
- **治理锚点**：编译产物必须满足的性质与编译方法准入由 `CONSTITUTION.md` 第 10 条（编译治理总纲）规定；配置不得被用来改变判定语义或关闭检查。

**来源**：`AGENTS.md` 1bis；`CONSTITUTION.md` 第 10 条；机械落点见 `contracts/schema/runtime-config.schema.json`。

## 复核义务

**判定原则**（`AGENTS.md` 第 9.6 节）：复核的必要性 = 改动影响判定结果的程度 × 产出正确性能否机械验证。

三级触发的摘要（完整触发表以 `AGENTS.md` 第 9.6 节为准，本节不复制）：

| 级 | 触发（摘要） | 要求 |
|---|---|---|
| L1 必复核 | 触及判定语义或立法层实质：钉扎面改动；检查器判定逻辑、原因码、`verdict` 分支，方法文件判定列，样例期望值的改动；立法层实质变更 | 两条腿全流程：非同源复核方、六要素记录、`basis` 逐字转写（按 `AGENTS.md` 第 9.3 节） |
| L2 抽查复核 | 判定语义之外的检查器改动、运行期工件 schema 的 `x-checks`/正负例、判据口径改写 | 对账式：复核单抽查关键 diff + 独立复跑，结论记 `CHANGELOG.md`，不落 `basis` |
| L3 免复核 | 转录、纯登记、构建工具与指针类、只读取证单 | 以单据验收判据为准，报告留痕 |

表中 `verdict` 的定义义见 `GLOSSARY.md#T-D-023`。

**边界**：一轮混合多级时按最高级；单据抬头须显式标注复核级别，未标注时执行方按停点处理；免复核不等于免验收；本标准只新增触发判定，不改变 `AGENTS.md` 第 9.1 节至第 9.5 节的语义（非同源定义见第 9.1 节，固定顺序与六要素见第 9.2、9.3 节，停点纪律见第 9.4 节，口径边界见第 9.5 节）。复核记录的签署角色只允许人类责任方，执行方与复核方不得填写该字段，缺签署的复审记录视为不存在（`GLOSSARY.md#T-D-024`）。

**来源**：`AGENTS.md` 第 9.6 节（指针）；边界语义见 `AGENTS.md` 第 9.1 节（至第 9.5 节）。

## 检查器沉默≠通过

**纪律**（`AGENTS.md` 第 8 条）：不把"检查器沉默"当作"检查通过"。对签署的含义：

- 检查器未运行、退出码非零、输出缺失或不可解析时，不得签认"通过"。
- 结论为 `cannot_evaluate` 时不得当作 `pass`：它是"缺输入"，与"规则明确不作用于该对象"的 `not_applicable` 不同（`spec/methods/deterministic-checker.md` 第 4.2 节）。
- 检查项输入缺失的处置是 `cannot_evaluate`，不当作 `pass`——缺失输入当作通过是治理漏洞（`spec/ASSUMPTION_PROTOCOL.md` 第 5 节）。
- 执行期失败同样不产生通过：`input_missing` 与 `schema_mismatch` 输出 `cannot_evaluate`，`rule_status_unknown` 阻断该检查项执行直至状态补登（`spec/methods/deterministic-checker.md` 第 8.2 节）。

**来源**：`AGENTS.md` 第 8 条；`spec/ASSUMPTION_PROTOCOL.md` 第 5 节；`spec/methods/deterministic-checker.md` 第 4.2 节（并见第 8.2 节）。
