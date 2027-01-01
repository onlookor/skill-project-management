# 人类检查单方法（CM-HUMAN-CHECK）

**读者与用途**：人类责任方与签批角色。本文件回答三件事——哪些产出必须由人核对、核对什么、什么条件下不能签。
**权威关系**：本文件是方法声明文件，方法登记见 `spec/COMPILATION_METHODS.md`。severity 与规则状态的定义以 `GLOSSARY.md#T-C-006`、`GLOSSARY.md#T-B-012` 为准；规则原文以 `GRAMMAR.md` 为准，检查执行与结论枚举以 `spec/methods/deterministic-checker.md` 为准。

## 0. 定位

本方法（CM-HUMAN-CHECK）把"需人判断而非计算"的检查项编译为人类评审流程的评审点与评审记录：评审点以既有 `check_id`（`GLOSSARY.md#T-C-005`）为标识，不另造编号；评审记录按第 5 节字段集留痕。不编译机器可判定的检查执行（由 CM-DET-CHECKER 承担），也不编译 AI 执行的活动规程（由 CM-SKILL-CARD 承担）。本文件与元框架的关系：它是 `spec/COMPILATION_META.md` 第 4 条规定的方法声明文件，准入受该文件第 3 条约束，P1–P6 在第 3–7 节逐条论证。

本文件的核心：**`cannot_evaluate` 不是 `pass`**（`verdict` 定义见 `GLOSSARY.md#T-D-023`）；**检查器沉默不等于检查通过**（`AGENTS.md` 第 8 条）。

## 1. 适用范围

**覆盖声明**：本方法覆盖规则组 F、G 中"需人判断而非计算"的评审点，与 `spec/COMPILATION_METHODS.md` 的 CM-HUMAN-CHECK 行 `scope` 一致（批次 0221 同步）。本方法当前状态 `candidate`，未启用。覆盖的是这些检查项的**人类判断子层**（充分性、合理性、签收确认）；机械存在性/链接判定仍由 CM-DET-CHECKER 承担，两者分层共存，启用时的优先级由 ADR 声明（`spec/COMPILATION_META.md` 第 5.2 条）。

**评审点清单**（标识复用 `validation/CHECKLIST.md` 的 `check_id`）：

| 评审点（check_id） | 对应规则 | 人类判断内容 |
|---|---|---|
| `PROJECT_CHARTER_EXISTENCE` | G-F1 | 项目章程四元素是否充分支撑项目存在声明 |
| `CLOSURE_ACCEPTANCE_LINK` | G-F2 | 关闭与验收的关联是否成立；复核 `G-F2#2` 真实签收语义（机器只做 `proxy` 代理检查） |
| `PROCUREMENT_CONTRACT_ANCHOR` | G-F3 | 采购/合同锚定是否覆盖实际采购关系 |
| `SCHEDULE_EVIDENCE_LINK` | G-F4 | 进度证据与里程碑/约束的链接是否可信 |
| `TAILORING_RECORD_EXISTENCE` | G-G1 | 裁剪记录是否存在且理由合理 |
| `TAILORING_NON_TRIMMABLE_SET` | G-G2 | 不可裁剪集是否被违反（裁剪理由的充分性） |
| `TAILORING_REASSESSMENT_CONDITION` | G-G3 | 重评估条件是否已触发并处置 |

**severity 语义**（`GRAMMAR.md` 使用说明；定义见 `GLOSSARY.md#T-C-006`）：`block` 违反即不合规、阻断；`warn` 违反需记录并说明；`advisory` 提示级、不阻断。规则状态为 `pending_reanchor` 或 `assumption` 时，产物中的实际 severity 降级为 `advisory`（`spec/methods/deterministic-checker.md` 第 4.5 节）。

**核对对象**：`validation/CHECKLIST.md` 是检查项规格的人类可读投影，不是检查执行器；清单与注册表不一致时以注册表为准。清单按规则组 A–G 列出全部 `check_id`（定义见 `GLOSSARY.md#T-C-005`），每行携带规则编号、severity、规则状态、输入摘要与判定摘要。当前分布：A 组 2 项 `block`；B 组 2 项 `advisory`（规则状态 `active`）；C、D、E 组各 2 项（`block` 与 `warn` 各一）；F 组 4 项、G 组 3 项（规则状态 `assumption`，实际 severity 为 `advisory`）。

**按结论与 severity 分派人工义务**：

| 结论 | severity | 人工义务 |
|---|---|---|
| `fail` | `block` | 违反即不合规、阻断：该检查项未处置前不得签认 |
| `fail` | `warn` | 须记录并说明后方可继续 |
| `fail` | `advisory` | 仅记录、不阻断；规则状态为 `assumption` 时，转述只能写"未满足（假设级）"，不得写成"违规" |
| `cannot_evaluate` | 任意 | 不得当作通过；按缺输入处置（见第 8 节"检查器沉默≠通过"） |
| `pass` / `not_applicable` | 任意 | 无需处置；`not_applicable` 须确认由 `applicability.state = inapplicable` 触发 |

**读 severity 的位置**：severity 取失败子句中的最高级（`advisory` < `warn` < `block`），`pass` 时取注册表声明的 severity；同一 `check_id` 的不同失败子句可以给出不同 severity，人工核对以结论记录上的 severity 为准（`spec/methods/deterministic-checker.md` 附录 A.2）。

**`G-F2#2` 的判定类型（ADR-0062，批次 0350）**：附录 A.2 中 `G-F2#2` 已由 `human` 改判 `proxy`（承接的 `check_id` 是 `CLOSURE_ACCEPTANCE_LINK`），当前 A.2 没有 `human` 子句。机器只检查代理字段 `assertions[].accountable_confirmation` 与 `actors[].type`：存在"已验收"断言时，合法具名 `Accountable` 引用可 `pass`，布尔 true 或无效引用记 `cannot_evaluate`/`pending_human`；代理 `pass` 不等于语义签收已核实，真实签收语义仍须由人类评审复核，布尔 true 不构成签收（`spec/methods/deterministic-checker.md` 附录 A.2；`validation/CHECKLIST.md` 规则组 F）。

**不可映射项清单**（定义见 `GLOSSARY.md#T-C-014`）：

1. A–E 组全部检查项与 F、G 组的机械子句（谓词求值、verdict 聚合、原因码输出）——机器可判定，由 CM-DET-CHECKER 承担。
2. AI 执行的活动规程（变更追溯、交付物断言等操作步骤）——由 CM-SKILL-CARD 承担。
3. 立法与规则变更的批准动作——不是检查项，属 `CONSTITUTION.md` 第 1、4 条的人类职能，不在任何编译方法内。

**来源**：`GRAMMAR.md` 使用说明；`validation/CHECKLIST.md`（规则组 A–G 与执行纪律）；`spec/COMPILATION_METHODS.md`（CM-HUMAN-CHECK 行）；`spec/methods/deterministic-checker.md` 第 4.5 节与附录 A.2。

## 2. 运行时目标

**运行时目标**：人类评审流程（评审点、检查单、评审记录）。可识别运行时标识：`runtime: human-review`——**本文定义**：`spec/CONTEXT_ASSEMBLY.md` 与 `spec/COMPILATION_METHODS.md` 均无本方法运行时的字面标识（注册表 `runtime_target` 为"人类评审流程（评审点、检查单、评审记录）"），该标识随批次 0217 登记于 `CHANGELOG.md`。

**谁批准**（`CONSTITUTION.md` 第 1 条）：立法与治理职能的执行者是人类责任方，执行职能由确定性校验器 + 宿主运行时承担，生成模型不承担执行职能。批准是人的动作，不得由生成模型代签；只有 `accepted` 状态的 ADR 才能作为修改立法文件的依据（`CONSTITUTION.md` 第 4 条）。`Accountable`（`GLOSSARY.md#T-A-008`）永远锚定 `HumanActor`（`GLOSSARY.md#T-A-011`）或 `LegalEntity`（`GLOSSARY.md#T-A-012`）；AI 只能出现在 `Responsible`（`GLOSSARY.md#T-A-009`）或显式委托链的 `delegated_to` 位置（`CHARTER.md` 承诺 C5）。评审结论的载体是评审记录（字段集见第 5 节）。

**复核义务**——**判定原则**（`AGENTS.md` 第 9.6 节）：复核的必要性 = 改动影响判定结果的程度 × 产出正确性能否机械验证。

三级触发的摘要（完整触发表以 `AGENTS.md` 第 9.6 节为准，本节不复制）：

| 级 | 触发（摘要） | 要求 |
|---|---|---|
| L1 必复核 | 触及判定语义或立法层实质：钉扎面改动；检查器判定逻辑、原因码、`verdict` 分支，方法文件判定列，样例期望值的改动；立法层实质变更 | 两条腿全流程：非同源复核方、六要素记录、`basis` 逐字转写（按 `AGENTS.md` 第 9.3 节） |
| L2 抽查复核 | 判定语义之外的检查器改动、运行期工件 schema 的 `x-checks`/正负例、判据口径改写 | 对账式：复核单抽查关键 diff + 独立复跑，结论记 `CHANGELOG.md`，不落 `basis` |
| L3 免复核 | 转录、纯登记、构建工具与指针类、只读取证单 | 以单据验收判据为准，报告留痕 |

表中 `verdict` 的定义见 `GLOSSARY.md#T-D-023`。

**边界**：一轮混合多级时按最高级；单据抬头须显式标注复核级别，未标注时执行方按停点处理；免复核不等于免验收；本标准只新增触发判定，不改变 `AGENTS.md` 第 9.1 节至第 9.5 节的语义（非同源定义见第 9.1 节，固定顺序与六要素见第 9.2、9.3 节，停点纪律见第 9.4 节，口径边界见第 9.5 节）。复核记录的签署角色只允许人类责任方，执行方与复核方不得填写该字段，缺签署的复审记录视为不存在（`GLOSSARY.md#T-D-024`）。本方法的人类评审不豁免上述义务：评审点核对的是项目产物，复核义务核对的是仓库改动，两者对象不同、并行不悖。

**来源**：`CONSTITUTION.md` 第 1 条（并见第 4 条）；`CHARTER.md` 承诺 C5；`AGENTS.md` 第 9.6 节（指针）；边界语义见 `AGENTS.md` 第 9.1 节（至第 9.5 节）；`spec/COMPILATION_METHODS.md`（CM-HUMAN-CHECK 行）。

## 3. 忠实性论证（P1）

**P1a 不引入**：每个评审点必须能回溯到 `GRAMMAR.md` 规则陈述或 `CONSTITUTION.md` 条款；评审点不得引入规则之外的义务、豁免或签认条件。三条可核对的例子：

1. 评审点 `TAILORING_RECORD_EXISTENCE` 的判断内容"裁剪记录是否存在且理由合理"——回溯 `GRAMMAR.md` G-G1 陈述（"必须产生一条 `TailoringRecord`，该记录至少声明：被裁剪的规则 ID、裁剪理由、裁剪的适用范围……以及裁剪的批准者"），来源 `PRINCE2-2023`（"根据环境裁剪"原则）。"理由合理"是对规则陈述已要求的"裁剪理由"字段做充分性判断，不新增字段、不新增义务。
2. 评审点 `CLOSURE_ACCEPTANCE_LINK`——回溯 G-F2 陈述（"该 `Assertion` 必须关联一个 `Accountable` 的确认记录"），来源 `PRINCE2-2023`（"关注产品"原则与阶段收尾）。确认记录是否构成签收由人判断；评审点不放宽"缺少验收断言的 `Deliverable` 不得随项目收尾而关闭"。
3. `G-F2#2` 判据逐字承接：存在"已验收"断言时由具名 `Accountable` 引用签收，布尔 true 不构成签收；未满足时原因码为 `pending_human`。改判 `proxy` 后机器只核具名引用与 `actors[].type` 代理字段，代理通过不等于签收成立；评审点仍须由人确认真实签收语义，不得把布尔 true 认作签收，也不得把具名引用放宽为任意提及。

**P1b 不丢失**：第 1 节已列出 7 个评审点（F、G 组的人类判断子层）、`G-F2#2` 与不可映射项及其承担方法。启用集方面：注册表启用状态节载明唯一已启用方法是 CM-DET-CHECKER（ADR-0002），其覆盖为 A–G 全部 17 条规则与 17 个 `check_id`；本方法 `candidate` 未启用，不承担启用集覆盖义务，F、G 组的机械子句全部由该已启用方法覆盖，无悬空规则。启用后与其他方法在同一规则上的优先级由 ADR 声明（`spec/COMPILATION_META.md` 第 5.2 条）。

**P1c 不扭曲**：论证方式是评审点与规则陈述的结构对应（`spec/COMPILATION_META.md` P1 的方法无关段允许此形态）。对应表：

| 规则陈述要素 | 评审点形态 | 对应规则 |
|---|---|---|
| 字段集要求（裁剪记录四要素：规则 ID、理由、适用范围、批准者） | 核对清单逐项列名，人判充分性 | G-G1 |
| 确认记录关联（"必须关联一个 `Accountable` 的确认记录"） | 签收判断子句：具名引用，布尔 true 不构成签收 | G-F2 |
| 不可裁剪集封闭枚举（G-A1、G-A2、G-C1、G-D1、G-E1） | 核对清单逐字列名，不增不减 | G-G2 |
| 重评估条件关联（"在什么条件下应被重新评估"） | 核对是否已触发并处置 | G-G3 |
| `severity` 与规则状态字段 | 评审记录逐字携带，不改写 | 全部覆盖评审点 |

扭曲的检出手段：规则状态为 `assumption` 时实际 severity 降级为 `advisory`，转述只能写"未满足（假设级）"（第 1 节分派表）；评审结论与 CM-DET-CHECKER 机器判定冲突时以机器判定为准并记保真缺陷（第 8 节）；重评审触发条件见第 9 节。

**来源**：`spec/COMPILATION_META.md` P1（含方法无关段）、第 5.2 条；`GRAMMAR.md` 规则组 F、G；`spec/COMPILATION_METHODS.md`（启用状态节）；`spec/methods/deterministic-checker.md` 附录 A.2。

## 4. 可判定性与结论封闭性（P2 / P3）

**执行形态**：人类执行——评审点由人类责任方判定，评审记录是结论载体（`spec/COMPILATION_META.md` P2 允许人类判断形态；`CONSTITUTION.md` 第 1 条：批准是人的动作）。

**人类评审结论的封闭枚举（本文定义）**：`{符合, 不符合, 不适用, 无法判断}`，四值之外不得出现任何中间态：

- `符合`：评审对象满足规则陈述的人类判断内容，依据记入评审记录（第 5 节）。
- `不符合`：不满足；按第 1 节分派表承担人工义务。规则状态为 `assumption` 时转述只能写"未满足（假设级）"，不得写成"违规"。
- `不适用`：规则适用性条件对当前对象明确不适用（对应 `applicability.state = inapplicable`，由宿主提供，评审人不得自行推断不适用）。
- `无法判断`：证据不足或输入缺失，给不出符合/不符合的判断。**无法判断不等于符合**，不得当作通过；按第 8 节处置并登记待查项。

禁止的中间态："待定""基本通过""大致符合""部分满足"。

**与机器结论的关系**：机器结论枚举是 `{pass, fail, cannot_evaluate, not_applicable}`（`spec/methods/deterministic-checker.md` 第 4.2 节）；人类评审结论是对人类判断子层的判定，不改写机器 `verdict`。`G-F2#2` 改判 `proxy` 后，机器 `pass` 只表示具名引用代理字段通过，不代表语义签收已核实，仍须由人类评审复核真实签收语义；机器输出 `cannot_evaluate`（原因码 `pending_human`）时同样由人类评审闭环，结论记入评审记录；两者冲突时以机器判定为准并记保真缺陷（第 8 节）。人类评审结论与 `spec/methods/deterministic-checker.md` 第 4.2 节退化形态四值同构使用同一组中文标签与同一映射（人类裁定 T-246，方案 A）。

**来源**：`spec/COMPILATION_META.md` P2/P3；`CONSTITUTION.md` 第 1 条；`spec/methods/deterministic-checker.md` 第 4.2 节与附录 A.2。

## 5. 证据保全（P4）

**评审记录字段集（本文定义）**：`runtime/artifacts/` 现无评审记录 schema（现有工件 schema 面向领域产物），本节字段集为本文定义，schema 落盘另批。字段：

| 字段 | 内容 | 对应 META P4 最小元素 |
|---|---|---|
| `reviewer_role` | 签署角色（人类责任方；`Accountable` 锚定 `HumanActor`/`LegalEntity`） | 执行者标识 |
| `reviewed_at` | 评审时刻 | 执行时刻 |
| `review_point` | 评审点 `check_id` 与对应规则编号 | 结论依据（规则溯源） |
| `conclusion` | 第 4 节四值之一 | 结论 |
| `basis` | 规则编号 + 证据位置 + 判断理由 | 结论依据 |
| `evidence_location` | 被核对的项目产物位置 | 结论依据 |
| `rule_status` | 规则状态逐字携带（`GLOSSARY.md#T-C-007`） | 结论依据 |
| `config_ref` | 配置摘要指纹（`GLOSSARY.md#T-F-014`）；缺指纹的结果不得用于验收 | 输入快照 |

**输入快照承接**：机器检查结论记录的 `input_snapshot`（含 `predicates` 与 `version_vector`，`spec/methods/deterministic-checker.md` 第 5.1 节）是评审的输入依据；评审记录以 `evidence_location` 与 `config_ref` 指向该快照与产物位置，不另行采集输入。

**复核记录六要素**（`AGENTS.md` 第 9.2、9.3 节；对象是仓库改动的复核，与项目评审记录区分）：`非同源复核：`、`复核产物：`、`sha256：`、`复核基线：`、唯一精确等值的 `区段：`、行尾结论词。L1 复核的 `basis` 逐字转写，不得改写。

**可重放方式**：人类评审不承诺确定性重放，承诺"依据可复核"——任一结论可由非同源复核方按 `basis` 与证据位置复判；委托 CM-DET-CHECKER 的机器检查部分，同一谓词快照加同一 `checker_version` 的重放逐字节一致（方法文件第 5.2 节）。

**来源**：`spec/COMPILATION_META.md` P4；`AGENTS.md` 第 9.2、9.3 节；`spec/methods/deterministic-checker.md` 第 5.1、5.2 节；`CONSTITUTION.md` 第 1 条。

## 6. 自包含（P5）

`CONSTITUTION.md` 第 7 条与 `CHARTER.md` 承诺 C3 要求三级自包含（`GLOSSARY.md#T-B-014`），落到评审点：

- **术语自包含**：评审点用到的术语要么在正文内联一句话定义，要么以 `GLOSSARY.md#term_id` 指向仓内术语表；不依赖外部本体或模型参数记忆。
- **执行自包含**：核对对象、判断内容、结论枚举与不得签情形全部写在本文件正文；评审人不需查阅 `SOURCE_LEDGER.md` 登记的外部原文即可完成评审。规则原文在仓内 `GRAMMAR.md`，属结构内引用。
- **结构自包含**：评审点复用 `check_id`，与规则编号的对应关系列在第 1 节表中，引用可解析、可机器核对（`scripts/check_anchors.py` 覆盖面内）。

**需外引的部分**（显式列出，不假装自包含）：severity 与结论语义以 `spec/methods/deterministic-checker.md` 为权威（仓内）；复核义务以 `AGENTS.md` 第 9.6 节为权威（仓内）；术语定义以 `GLOSSARY.md` 为权威（仓内）。外引全部指向仓内文件，无外部运行时依赖。

**来源**：`CONSTITUTION.md` 第 7 条；`CHARTER.md` 承诺 C3；`spec/COMPILATION_META.md` P5。

## 7. 假设与事实分离（P6）

**assumption 不是事实**（`CONSTITUTION.md` 第 6 条；定义见 `GLOSSARY.md#T-B-002`）：`assumption` 不是成文法的一部分，不经过立法程序；不得被 `GRAMMAR.md` 引用，不得编译为阻断性检查，也不得在 PACT 中生成强制性的 Gate。它可以生成告警，不能生成禁令。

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

**评审记录中的假设表示**：评审记录逐字携带 `rule_status`（第 5 节）；评审结论依赖假设时必须写成条件式（"在假设 X 成立的前提下"），不得写成无条件结论（`spec/ASSUMPTION_PROTOCOL.md` 第 8 节）；机器检查侧的对应字段是 `assumption_basis`（协议第 8 节，方法文件第 5.2 节）。假设块与 `grounded` 块分开存放（协议第 7 节）；块格式按协议第 2 节：`id`、`statement`、`purpose`、`basis`、`verification`、`scope`、`expires_at`、`grounding_ref: null`，无到期日的假设不合法（协议第 3 条）。

**来源**：`spec/ASSUMPTION_PROTOCOL.md` 第 2 节（并见第 3、6、7、8、9 节）；`CONSTITUTION.md` 第 6 条（并见第 12.3 条）；`spec/COMPILATION_META.md` P6。

## 8. 失败处理

### 配置未约定时

- **未配置即 `cannot_evaluate`**（`AGENTS.md` 1bis）：任何依赖未配置参数的检查，返回 `cannot_evaluate`，不得回落为通过，也不得用"常见做法"顶替。
- **不写死、不设默认值**：偏差阈值、采样频率等不得成为技能常量，技能也不内置默认值；未约定即"未配置"。机械落点见 `contracts/schema/runtime-config.schema.json`：判定性项无 default，缺失即 `cannot_evaluate`（退出码 3）；schema 不含任何 enable/disable/skip/ignore/waive 类字段，没有字段可以关闭某个检查。
- **跨配置不得比较**：不同配置下的通过率、偏差判定、状态结论互不可比；报告必须带配置快照指纹，缺指纹的结果不得用于验收或对外宣称。机械落点：工件以 `config_ref` 携带配置摘要（`GLOSSARY.md#T-F-014`）。
- **可配置优先的顺序**：先判可配置性，再决定归属（配置属运行契约层，随任务集与产出工件留痕），只有确实不可配置的才请人裁定，且裁定时必须写明"为什么不能做成配置"。
- **治理锚点**：编译产物必须满足的性质与编译方法准入由 `CONSTITUTION.md` 第 10 条（编译治理总纲）规定；配置不得被用来改变判定语义或关闭检查。

**来源**：`AGENTS.md` 1bis；`CONSTITUTION.md` 第 10 条；机械落点见 `contracts/schema/runtime-config.schema.json`。

### 检查器沉默≠通过

**纪律**（`AGENTS.md` 第 8 条）：不把"检查器沉默"当作"检查通过"。对签署的含义：

- 检查器未运行、退出码非零、输出缺失或不可解析时，不得签认"通过"。
- 结论为 `cannot_evaluate` 时不得当作 `pass`：它是"缺输入"，与"规则明确不作用于该对象"的 `not_applicable` 不同（`spec/methods/deterministic-checker.md` 第 4.2 节）。
- 检查项输入缺失的处置是 `cannot_evaluate`，不当作 `pass`——缺失输入当作通过是治理漏洞（`spec/ASSUMPTION_PROTOCOL.md` 第 5 节）。
- 执行期失败同样不产生通过：`input_missing` 与 `schema_mismatch` 输出 `cannot_evaluate`，`rule_status_unknown` 阻断该检查项执行直至状态补登（`spec/methods/deterministic-checker.md` 第 8.2 节）。

**来源**：`AGENTS.md` 第 8 条；`spec/ASSUMPTION_PROTOCOL.md` 第 5 节；`spec/methods/deterministic-checker.md` 第 4.2 节（并见第 8.2 节）。

### 评审无法完成与结论冲突

- **评审无法完成**（证据缺失、输入缺失、签署角色缺位）：结论记"无法判断"，不得当作符合；登记待查项并写明责任人与处置时点，补齐后重评审。
- **评审结论与机器判定冲突**：以 CM-DET-CHECKER 的机器判定为准，冲突本身记为保真缺陷待查；冲突未决前不得签认相关产物（`spec/COMPILATION_META.md` F-C3）。
- **评审人之间结论不一致**：升级人类责任方裁决（`Accountable` 锚定 `HumanActor`/`LegalEntity`），裁决结论与依据记入评审记录；生成模型不得代为裁决（`CONSTITUTION.md` 第 1 条）。

**来源**：`spec/COMPILATION_META.md` F-C3；`CONSTITUTION.md` 第 1 条。

## 9. 基线纪律

- **产物基线**：评审记录与 `validation/CHECKLIST.md` 投影记录生成时的 `source_commit`；评审时比对 `source_commit` 与当前源提交，不一致即判清单过期、重新投影后再评审；源文件相对 `source_commit` 存在未提交改动时产物直接判过期；无法取得提交标识时按过期处理并报告部署缺陷（`spec/methods/deterministic-checker.md` 第 9 节；编译产物版本对齐见 `GLOSSARY.md#T-C-015`）。
- **生成基线的记录方式**：本声明文件的生成基线为批次 0217 的提交（提交号见 `CHANGELOG.md` 批次 0217 条与第九十轮执行报告）。
- **重评审触发条件**：`GRAMMAR.md`、`CONSTITUTION.md`、`SOURCE_LEDGER.md` 的语义变更；本方法声明中影响评审点或签认条件的变更（`spec/COMPILATION_META.md` 第 7.1 条：改声明文件若影响编译结果必须重编译）；编译产物版本对齐检查报不一致。仅文字润色不触发重评审（第 7.1 条）。

**来源**：`spec/methods/deterministic-checker.md` 第 9 节；`spec/COMPILATION_META.md` 第 7.1 条；`validation/CHECKLIST.md`。

## 10. 无插件完备性

`CHARTER.md` 承诺 C4（可选插件定义见 `GLOSSARY.md#T-B-020`）：本方法在没有 PACT、没有任何外部领域本体、没有任何外部协调引擎或本体框架的宿主上功能完备。评审点以仓内 markdown 承载，人类责任方按清单评审，不依赖外部运行时。

**退化路径**：宿主无谓词求值能力时，检查执行退化为"检查清单 + 人类评审"（`runtime: deterministic-checker/human-fallback`，`GLOSSARY.md#T-C-012`）；本方法正是该退化路径的人类评审子层，退化仍满足 P1–P6——结论仍走第 4 节封闭枚举，证据仍按第 5 节字段集留痕，假设分离不变。PACT 与外部本体均为可选插件：缺失时装配清单不含相关条目（`spec/CONTEXT_ASSEMBLY.md` 第 7 节），不构成技能不完整。

**来源**：`spec/CONTEXT_ASSEMBLY.md` 第 7 节；`CHARTER.md` 承诺 C4；`spec/methods/deterministic-checker.md` 第 10 节。