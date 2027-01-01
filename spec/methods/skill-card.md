# 技能卡片方法（CM-SKILL-CARD）

**读者与用途**：宿主 agent 与装配层。本文件回答三件事——本技能能做什么、输入输出是什么、怎么挂载。
**权威关系**：本文件是方法声明文件，方法登记见 `spec/COMPILATION_METHODS.md`。加载集与切片规则的唯一权威是 `spec/CONTEXT_ASSEMBLY.md` 第 3 节，本文件只做摘要并指向；规则语义以 `GRAMMAR.md` 为准，检查执行以 `spec/methods/deterministic-checker.md` 为准。

## 0. 定位

本技能是领域无关的项目管理技能：它把"什么算合法的项目管理断言"写成成文法规则，再把规则翻译成可机械执行的检查；领域特有语义不进入规则，只以槽位（`GLOSSARY.md#T-B-008`：本技能消费或产出的领域无关接口位置）形式由接口契约填充。使用者是宿主 agent 与装配层——宿主负责装配、契约解析与检查执行，本技能提供规则、知识条目与检查方法。

本方法（CM-SKILL-CARD）把 `GRAMMAR.md` 规则的"活动规程"形态编译为技能卡片：供宿主 agent 上的 AI 按步骤执行的活动规程；不编译机器判定逻辑（由 CM-DET-CHECKER 承担），也不编译人类判断类评审点（由 CM-HUMAN-CHECK 承担）。本文件与元框架的关系：它是 `spec/COMPILATION_META.md` 第 4 条规定的方法声明文件，准入受该文件第 3 条约束，P1–P6 在第 3–7 节逐条论证。

`CHARTER.md` 第 3 条的六条可检验承诺，对宿主的含义如下：

- **C1 小模型可用**：方法知识与本体知识必须能按 `term`、`method_name`、适用场景的键值做确定性检索，不依赖模型参数记忆。
- **C2 领域真空**：成文法规则中不出现领域特有对象名；领域语义只走槽位。
- **C3 自包含**：规则满足三级自包含（`GLOSSARY.md#T-B-014`：术语自包含、执行自包含、结构自包含）。
- **C4 可选插件不构成完备性前提**：在没有 PACT、没有任何外部领域本体、没有任何外部协调引擎或本体框架的宿主上功能完备；可选插件（`GLOSSARY.md#T-B-020`）缺失不构成技能不完整。
- **C5 同一套本体词汇、显式的权力不对称**：AI 与人类使用完全相同的本体词汇、规则形式与可检验结构；`Accountable`（`GLOSSARY.md#T-A-008`）永远锚定 `HumanActor`（`GLOSSARY.md#T-A-011`）或 `LegalEntity`（`GLOSSARY.md#T-A-012`），AI 只能出现在 `Responsible`（`GLOSSARY.md#T-A-009`）或显式委托链的 `delegated_to` 位置。
- **C6 知识可检索、规则可检查**：知识由 `knowledge/` 承担，规则机械检查由 `validation/` 承担；`validation/CHECKLIST.md` 中不存在"由模型阅读清单并自行判断"的检查项。

**来源**：`CHARTER.md` 第 3 条（承诺 C1–C6）；`spec/COMPILATION_META.md` 第 4 条。

## 1. 适用范围

**覆盖声明**：本方法覆盖规则组 A、C、D、E 的"活动规程"形态，与 `spec/COMPILATION_METHODS.md` 的 CM-SKILL-CARD 行 `scope` 一致（批次 0221 同步）。本方法当前状态 `candidate`，未启用。

| 规则 | 规则陈述要点 | 对应 check_id |
|---|---|---|
| G-A1 | 项目存在的四槽位充要条件 | `PROJECT_MINIMAL_EXISTENCE` |
| G-A2 | 管理活动/产物必须锚定已登记 Constraint | `CONSTRAINT_ANCHOR_REQUIRED` |
| G-C1 | 每个 Deliverable 至少一条 Assertion 出边 | `DELIVERABLE_ASSERTION_LINK` |
| G-C2 | 互斥断言不得同时 active 而不触发冲突标记（仅承接呈现规程，见不可映射项） | `ASSERTION_MUTUAL_EXCLUSION` |
| G-D1 | 变更提议必须锚定 Constraint 并声明关系类型 | `CHANGE_CONSTRAINT_LINK` |
| G-D2 | 全改善声明降级为 assumption 并附验证条件 | `ALL_IMPROVEMENT_ASSUMPTION` |
| G-E1 | 问责锚定人类/法人，执行分离 | `ROLE_MINIMAL_COMPLETENESS` |
| G-E2 | AI 执行自治须经显式委托链并可审查 | `AI_AUTONOMY_DELEGATION_AUDITABLE` |

**产物**：技能卡片（活动规程卡片，本文定义：以规则陈述为源、按步骤组织触发条件、动作、必需输入与失败分支的 AI 执行规程）。

### 输出槽位

写回领域接口的输出槽位 5 个（`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节）：`assertion`、`commitment_baseline`、`change_record`、`role_assignment`、`tailoring_record`。

### 运行期工件

工件契约登记在 `runtime/artifacts/`。本节摘偏差分档报告工件（CAP-16），形状以 `runtime/artifacts/deviation-report.schema.json` 为准：

- 顶层必填 `artifact_type`、`artifact_version`、`project_id`、`config_ref`、`provenance`、`data`；可选 `unsupported`。
- `config_ref` 必填 `schema_version`、`config_digest`、`item_digests`，可选 `defaulted`。
- `data` 必填 `metric`、`points`、`work_packages`；`points[]` 每项必填 `period`、`pv`、`ev`、`ac`、`band`；`work_packages[]` 每项必填 `id`、`wbs_ref`、`account_code`。
- 形状由 schema 约束，分档一致性由 `x-checks` 绑定的检查执行：`deviation.thresholds_configured`、`deviation.dimensions`、`deviation.custom_metric`、`deviation.band_consistent`；上游必需工件由 `x-provenance` 的 `requires` 声明：`deviation.work_packages`、`deviation.measurements`。
- 偏差值由工件给出的 PV/EV/AC 复算；档位由 `CFG-03` 的 `metric` 与 `boundaries` 决定，标签必须落在 `CFG-02` 的 `labels` 内；分档维度由 `CFG-01` 决定。档位标签是配置映射的结果，不得由模型改写。

**不可映射项清单**（定义见 `GLOSSARY.md#T-C-014`）：

1. 全部 `check_id` 的机器判定（谓词求值、verdict 聚合、原因码输出）——需机器判定而非 AI 执行，由 CM-DET-CHECKER 承担。
2. G-C2 的互斥判定子句——需对两条断言做跨断言语义比对（同一 `Subject` 同一属性的不相容值），卡片只承接"冲突时同时呈现两条断言及其 `grounding_ref`"的呈现规程，判定由 `ASSERTION_MUTUAL_EXCLUSION` 承担。
3. 规则组 B、F、G 不在本方法声明覆盖内——B 组双标签为机械检查，F、G 组为 assumption 级检查项，均由已启用的 CM-DET-CHECKER 承担（注册表载明其覆盖全部规则组；`G-F2#2` 已改判 `proxy`，机器只核具名引用代理字段，真实签收语义由 CM-HUMAN-CHECK 复核）。

规则状态（`GLOSSARY.md#T-B-012`）导致的 severity 降级不是不可映射，是 P6 的合规执行。唯一的方法层限制是 `check_id` 的判定逻辑依赖宿主提供的谓词求值能力；宿主无法提供任何谓词求值能力时退化为"检查清单 + 人工执行"（方法文件第 1.2 节、第 10 节）。

**来源**：`GRAMMAR.md` 规则组 A、C、D、E；`spec/COMPILATION_METHODS.md`（CM-SKILL-CARD 行与启用状态节）；`runtime/artifacts/deviation-report.schema.json`；输出槽位见 `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节；`spec/methods/deterministic-checker.md` 第 1.2 节（并见第 10 节）与附录 A.2。

## 2. 运行时目标

**运行时目标**：技能卡片宿主（AI 执行活动规程）与装配层。可识别运行时标识：`runtime: skill-card-host`——**本文定义**：`spec/CONTEXT_ASSEMBLY.md` 与 `spec/COMPILATION_METHODS.md` 均无本方法运行时的字面标识（注册表 `runtime_target` 为"技能卡片宿主（AI 执行活动规程）"），该标识随批次 0217 登记于 `CHANGELOG.md`。

### 加载集

装配由宿主运行时执行，生成模型不参与装配决策；装配产物是装配清单（`spec/CONTEXT_ASSEMBLY.md` 第 1 节）。加载集分三级：必读、按需、不加载。四场景的最小加载集摘要如下，逐文件切片规则以 `spec/CONTEXT_ASSEMBLY.md` 第 3 节为准：

| 场景 | 触发条件 | 必读 | 按需 | 不加载 | token 预算参考 |
|---|---|---|---|---|---|
| S1 首次接触 | 无具体项目输入 | `README.md`、`CHARTER.md` 全文 | `GLOSSARY.md`（仅问题涉及的术语条目）、`GRAMMAR.md`（仅涉及的规则组） | 其余 | 8–12k |
| S2 检查执行 | 有项目上下文，需要执行规则检查 | `validation/CHECKLIST.md`（仅本次涉及的规则组行）、`spec/methods/deterministic-checker.md`（附录 A 中涉及的 `check_id` 行 + 附录 B 全文）、当前挂载的契约文件 | `GLOSSARY.md` 与 `knowledge/anchored-entries.jsonl`（从 `predicates_used` 反查）、`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节（涉及槽位填充时） | `SOURCE_LEDGER.md`、`GRAMMAR.md` | 单规则组 3–5k；跨规则组 6–10k |
| S3 日常使用 | 有项目上下文，完整走一次项目管理活动 | 在 S2 基础上追加 `AGENTS.md` 第 1、2、5、5bis、6 条，`spec/ASSUMPTION_PROTOCOL.md` 全文，`spec/INTERFACE_CONTRACT_SPEC.md` 第 2、4 节 | `knowledge/methods/registry-skeleton.md`（按 `category` 键检索） | `spec/COMPILATION_META.md`、`CONSTITUTION.md` | 单类别 8–12k；跨类别 12–18k |
| S4 治理修改 | 需要修改成文法、来源、术语或编译方法 | `CONSTITUTION.md`、`adr/ADR-TEMPLATE.md`、`adr/0001-*.md`、`adr/0002-*.md` 全文，`CHANGELOG.md` 最近 3 个批次，`TODO.md` 全文，本次涉及的目标文件 | `GLOSSARY.md`（涉及条目 + 第 4、5 节）、`SOURCE_LEDGER.md`、`spec/COMPILATION_META.md` | — | 15–25k |

表中 `check_id` 的定义见 `GLOSSARY.md#T-C-005`。预算不足时按 `spec/CONTEXT_ASSEMBLY.md` 第 4 节降级：不可降级项（`spec/ASSUMPTION_PROTOCOL.md`、涉及的 `check_id` 行、涉及的契约文件）缺失即阻断并报告预算不足；可降级为摘要、可降级为按需检索、可完全省略的各档见该节。降级必须显式登记在装配清单中，不得静默。装配清单格式见 `spec/CONTEXT_ASSEMBLY.md` 第 5 节。

### 契约槽位

宿主须提供两类输入：领域契约的槽位填充，以及项目运行配置。槽位清单以 `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节为准。输入槽位 6 个，4 个必填、2 个可选：

| 槽位 | 必填 | 宿主须保证 |
|---|---|---|
| `subject_type` | 是 | 非空；类型名在领域技能中有定义 |
| `deliverable_forms` | 是 | 至少一项；每项在领域技能中有定义 |
| `constraint_domains` | 是 | 至少一项；每项声明与通用约束分类（目标/环境/方案）的关系（`specializes` / `cross_cuts` / `orthogonal_to`） |
| `assertion_vocabulary` | 是 | 至少一项；每项可映射到"是什么/什么状态/满足什么条件"三类之一 |
| `actor_roles` | 否 | 若填写，每项声明是否可承担 `Accountable`（仅 `HumanActor`/`LegalEntity` 可）；缺省时本技能使用通用角色 |
| `subject_group_extension` | 否 | 若填写，每项声明与基础主题组的关系；缺省时不扩展基础枚举 |

契约以声明文件形式提供（`*.pm-contract.yaml` 或 `*.pm-contract.json`，契约定义见 `GLOSSARY.md#T-B-010`），文件格式见 `spec/INTERFACE_CONTRACT_SPEC.md` 第 4 节。解析由宿主运行时机械执行，产出扁平快照（`GLOSSARY.md#T-F-007`），生成模型只消费解析结果、不参与优先级判断。

### 运行配置

配置实例的形状由 `contracts/schema/runtime-config.schema.json` 约束；它只约束项目参数的取值形状，不执行判定求值。

- 顶层必填 `schema_version` 与 `config`；`config` 的键只允许 CFG-01～CFG-19，其中 `CFG-01`、`CFG-02`、`CFG-03`、`CFG-04`、`CFG-09`、`CFG-16`、`CFG-17` 必填；未注册键按配置非法处理。
- 四类归属中只有 project_parameter 能写入本文件；skill_criterion、acceptance_parameter、capability_switch 被 `propertyNames` 与 `additionalProperties` 双重拒绝。
- 判定性配置项无默认值，缺失即 `cannot_evaluate`（退出码 3，五值退出码见 `GLOSSARY.md#T-F-015`），不得回落为通过；只有非判定性项（`CFG-10`、`CFG-11`）允许默认值，取默认时在产物 `config_used.defaulted` 中登记。
- schema 不含任何 enable/disable/skip/ignore/waive 类字段，每一层 `additionalProperties` 均为 false——没有字段可以关闭某个检查。
- 工件以 `config_ref` 声明生成时的配置摘要（`GLOSSARY.md#T-F-014`）；摘要不同即判不可比，不得跨配置比较通过率或偏差结论。

### 检查执行的委托

确定性校验器方法（`spec/methods/deterministic-checker.md`）的运行时目标是宿主提供的确定性校验器，运行时标识 `runtime: deterministic-checker`；宿主在装配时声明具体引擎类型，本方法不绑定引擎。宿主无谓词求值能力时退化为"检查清单 + 人类评审"，运行时标识 `runtime: deterministic-checker/human-fallback`（退化路径定义见 `GLOSSARY.md#T-C-012`）。

**宿主须提供**：按 `spec/CHECKER_INPUT_SCHEMA.md` 组织的谓词快照；规则的适用性状态以 `applicability.state` 承载（`spec/CHECKER_INPUT_SCHEMA.md` 第 4 节），其求值由宿主提供，状态迁移与结论映射由方法文件第 4.4 节固定。

**来源**：`spec/CONTEXT_ASSEMBLY.md` 第 1 节（并见第 3、4、5 节）；`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节（并见第 4 节）；`contracts/schema/runtime-config.schema.json`；`spec/methods/deterministic-checker.md` 第 2 节（并见第 4.4 节）；`spec/CHECKER_INPUT_SCHEMA.md` 第 4 节。

## 3. 忠实性论证（P1）

**P1a 不引入**：卡片每个步骤必须能回溯到 `GRAMMAR.md` 规则陈述、`CONSTITUTION.md` 条款或 `SOURCE_LEDGER.md` 已登记条目；卡片不得引入规则之外的义务、豁免或动作。三条可核对的例子：

1. 变更追溯卡片的步骤"声明被作用的 Constraint，并选择关系类型"——回溯 `GRAMMAR.md` G-D1 陈述（"必须显式声明其被作用的 Constraint 及其关系类型（mitigates / exacerbates / trades_off）"），来源 `ISO21502-2020`、`ProjectCO-2024`。步骤的动作枚举逐字取自规则括号内的三值，不增不减。
2. 交付物断言卡片的步骤"为每个 Deliverable 产出至少一条 Assertion"——回溯 G-C1 陈述，来源 `ThingFO-2021`、`PRINCE2-2023`。步骤不新增"断言须经模型自评质量"之类规则外要求。
3. 角色分配卡片的步骤"accountable_by 指向 HumanActor 或 LegalEntity；AIActor 只出现在 responsible_by 或 delegated_to"——回溯 G-E1 陈述与 `CHARTER.md` 承诺 C5，来源 `PRINCE2-2023`、`ProjectCO-2024`。

**P1b 不丢失**：第 1 节已列出本方法声明覆盖的 8 条规则（A、C、D、E 组）与不可映射项及其承担方法。启用集方面：`spec/COMPILATION_METHODS.md` 启用状态节载明已启用方法仅 CM-DET-CHECKER（ADR-0002），覆盖全部规则组 A–G（17 条规则，17 个 `check_id`）。本方法为 `candidate`，未启用，不承担 P1b 的启用集覆盖义务；未被本方法覆盖的规则全部由已启用的 CM-DET-CHECKER 覆盖，无悬空规则。本方法若启用，与其他方法在同一规则上的优先级由 ADR 声明（`spec/COMPILATION_META.md` 第 5.2 条）。

**P1c 不扭曲**：论证方法为**卡片步骤与规则陈述的结构对应**（`spec/COMPILATION_META.md` P1 的方法无关段允许此形态，不要求机械可判定）。对应表：

| 规则陈述要素 | 卡片步骤形态 | 对应规则 |
|---|---|---|
| 条件前件（如"任何变更提议"） | 步骤触发条件，逐字承接 | G-D1 |
| 义务谓词（"必须显式声明…"） | 动作步骤 + 必需输入槽位 | G-D1 |
| 封闭枚举（mitigates / exacerbates / trades_off） | 步骤可选动作枚举，不增不减 | G-D1 |
| 禁止子句（"不允许无锚定变更"） | 步骤失败分支，移交检查判定 | G-D1 |
| 字段集要求（四槽位、四元素） | 步骤的完整性核对清单，逐项列名 | G-A1、G-E1 |
| `severity` 与规则状态字段 | 卡片元数据逐字携带，不改写 | 全部覆盖规则 |

卡片不改写 `severity`、不改写枚举值、不新增豁免分支；规则状态为 `assumption` 的条款不编译为阻断性步骤（本方法覆盖的 8 条规则均为 `active`，此约束为防御性声明）。扭曲的检出手段：编译产物与规则源做结构对应抽查（第 9 节重编译触发条件），以及 CM-DET-CHECKER 对同一输入的机器判定作为对照——卡片执行结论与机器判定冲突时以机器判定为准并记保真缺陷。

**来源**：`spec/COMPILATION_META.md` P1（含方法无关段）、第 5.2、7.3 条；`GRAMMAR.md` 规则组 A、C、D、E；`spec/COMPILATION_METHODS.md`（启用状态节）；`SOURCE_LEDGER.md`。

## 4. 可判定性与结论封闭性（P2 / P3）

**执行形态**：混合执行——AI 执行卡片步骤、人类复核兜底（`spec/COMPILATION_META.md` P2 明确允许此形态）。AI 执行不要求确定性重放；可复核性由第 5 节证据承担。

**卡片步骤结论的封闭枚举（本文定义）**：`{executed, not_applicable, requires_human_judgment}`，三值之外不得出现任何中间态：

- `executed`：步骤的全部必需输入齐备，动作按规则陈述完成，产出物落盘。
- `not_applicable`：规则的适用性条件对当前对象明确不适用（对应 `applicability.state = inapplicable`，由宿主提供，AI 不得自行推断不适用）。
- `requires_human_judgment`：步骤涉及超出 AI 执行权限的判断（签收确认、假设验证、批准动作），移交人类评审；AI 不得代为给出结论。

输入槽位缺失**不是结论值**：步骤无法执行时进入第 8 节失败处理，对应检查输出 `cannot_evaluate`（原因 `missing_input`），不是通过，也不得填默认值。

**判定主体**：AI 执行 `executed` 类步骤；`requires_human_judgment` 类步骤与一切签批动作由人类责任方判定（`CONSTITUTION.md` 第 1 条：生成模型不承担执行职能）。

**委托检查的结论纪律**（承接 0216 边界表述，语义以方法文件为准）：

- **`cannot_evaluate` 语义**：主形态的结论枚举是 `{pass, fail, cannot_evaluate, not_applicable}`；`cannot_evaluate` 不等于 `pass`，也不等于 `not_applicable`——前者是"缺输入"，后者是"规则明确不作用于该对象"。`not_applicable` 只能由 `applicability.state = inapplicable` 触发，检查器不得自行推断"看起来不适用"；`pending` 输出 `cannot_evaluate` 且 `reason` 为 `applicability_pending`，不得静默转为 `applicable`。禁止的中间态：`待定`、`基本通过`、`大致符合`、`部分满足`（方法文件第 4.2、4.4 节）。
- **原因码语义**：`reason` 取自附录 A 表与 A.2 子句表登记的原因码，该列是子句与稳定 `reason` 的唯一映射，原型只能返回列出的原因码。`fail` 的原因码按子句登记（例如 `missing_actor`、`unanchored_management_item`、`deliverable_without_assertion`）；入口处的 `cannot_evaluate` 原因码是 `applicability_pending` 与 `missing_input`；`not_applicable` 的 `reason` 为 `null`。verdict 聚合顺序为 `fail > cannot_evaluate > pass`，severity 取失败子句中的最高级（`advisory` < `warn` < `block`）。消费方以 `check_id` + `reason` 判别，不得只凭 `dangling_reference` 推断规则语义（附录 A、A.2）。
- **severity 不得运行时改级**：宿主不得自行把 `block` 降为 `warn`，生成模型不得声称"这条可以放宽"；任何改变 severity 的动作 = 成文法变更 = ADR + 批准（方法文件第 4.5 节）。
- **执行职能的边界**：规则检查必须由确定性校验器执行，生成模型只负责槽位填充、局部判断与自然语言表述，不得"阅读检查清单并自行判断合规"（检查机械化，`GLOSSARY.md#T-B-019`）；契约解析的槽位合并、`null` 处理、必填校验与冲突检测由宿主运行时机械执行（`CONSTITUTION.md` 第 1 条）。
- **人类判定子句**：当前附录 A.2 没有 `human` 子句；`G-F2#2` 已改判 `proxy`（ADR-0062），机器只检查 `assertions[].accountable_confirmation`、`actors[].type` 两个代理字段（合法具名引用可 `pass`，布尔 true 或无效引用仍记 `cannot_evaluate`/`pending_human`），真实签收语义由人类评审闭环（`spec/methods/human-checklist.md`）。

**来源**：`spec/COMPILATION_META.md` P2/P3；`spec/methods/deterministic-checker.md` 第 4.2、4.4、4.5 节与附录 A、A.2；`CONSTITUTION.md` 第 1 条。

## 5. 证据保全（P4）

**卡片执行证据字段集（本文定义）**：`runtime/artifacts/` 现无卡片执行证据 schema（现有工件 schema 面向领域产物），本节字段集为本文定义，schema 落盘另批。字段：

| 字段 | 内容 | 对应 META P4 最小元素 |
|---|---|---|
| `card_id` | 卡片标识与覆盖规则编号列表 | 结论依据（规则溯源） |
| `source_commit` | 卡片生成基线提交号 | 结论依据（基线可对齐） |
| `executor` | 宿主 agent 标识（装配清单 `assembler` 同源） | 执行者标识 |
| `executed_at` | 执行时刻 | 执行时刻 |
| `input_snapshot` | 契约扁平快照 + `config_ref` | 输入快照 |
| `step_conclusions` | 每步骤 `{step_id, conclusion, basis}`，`basis` 为规则编号 + 证据位置 | 结论、结论依据 |
| `reason` | `requires_human_judgment` 与失败步骤的原因说明 | 结论依据 |

**可重放方式**：证据记录输入快照与每步依据，复核者按 `basis` 与证据位置复判；机器检查部分委托 CM-DET-CHECKER，同一谓词快照 + 同一 `checker_version` 重放逐字节一致。AI 执行部分不承诺确定性重放，承诺的是"依据可复核"：任一步骤的结论可由人类按规则陈述与输入快照复判。

**方法产出**：检查执行记录。字段集以 `spec/methods/deterministic-checker.md` 第 5.1 节为准（该节称"七要素"）：`check_id`、`source_rule`、`rule_status`（`GLOSSARY.md#T-C-007`）、`input_snapshot`（含 `predicates` 与 `version_vector`）、`checker_version`、`verdict`（`GLOSSARY.md#T-D-023`）、`reason`、`executed_at`、`executor`。同一快照 + 同一 `checker_version` 重执行必得同一结论（第 5.2 节）。

**已实现范围（如实）**：仓内与本方法对应的可执行物是 T-107 最小原型 `validation/checker-prototype/checker.py`。它按附录 A 判定列与 A.2 子句表执行附录 A.1 的样例，输出含 `check_id`、`source_rule`、`severity`（`GLOSSARY.md#T-C-006`）、`rule_status`、`verdict`、`reason`、`input_snapshot`、`checker_version`、`executor`；`executed_at` **未实现**——时间戳会破坏逐字节一致复跑判据，销账注记见 `CHANGELOG.md` 批次 0211，方法文件第 5.1 节不动。`checker_version` 取原型文件字节 sha256 的前 12 位、运行时实算，`executor` 为 `checker-prototype`。调用方式：`python3 validation/checker-prototype/checker.py`（默认执行全部样例；`--quiet` 只输出汇总；`--json` 输出 JSON 报告；`--root` 指定仓库根），另有五个扫描开关 `--aggregation-order`、`--missing-key-sweep`、`--null-sweep`、`--nested-missing-sweep`、`--enum-sweep`。原型面向样例复跑与扫描；面向宿主的谓词求值入口由宿主实现。

**与 `runtime/artifacts/` 既有 schema 的关系**：既有工件 schema（第 1 节摘的偏差分档报告）以 `x-checks` 绑定检查、以 `x-provenance` 声明上游工件；卡片执行证据不是领域产物，不进工件契约目录，其字段集以本节为准。

**来源**：`spec/COMPILATION_META.md` P4；`spec/methods/deterministic-checker.md` 第 5.1、5.2 节；`validation/checker-prototype/checker.py`（模块头注与命令行参数）；`runtime/artifacts/deviation-report.schema.json`；`spec/CONTEXT_ASSEMBLY.md` 第 5 节。

## 6. 自包含（P5）

`CHARTER.md` 承诺 C3 与 `CONSTITUTION.md` 第 7 条要求三级自包含（`GLOSSARY.md#T-B-014`），落到卡片：

- **术语自包含**：卡片用到的术语要么在卡片内联一句话定义，要么以 `GLOSSARY.md#term_id` 指向仓内术语表；不依赖外部本体或模型参数记忆。
- **执行自包含**：步骤的触发条件、动作枚举、必需输入、失败分支全部写在卡片正文；执行者不需查阅 `SOURCE_LEDGER.md` 登记的外部原文即可完成步骤。规则原文在仓内 `GRAMMAR.md`，属结构内引用。
- **结构自包含**：卡片编号、步骤编号与规则编号的对应关系写在卡片元数据（第 5 节 `card_id`），引用可解析、可机器核对（`scripts/check_anchors.py` 覆盖面内）。

**需外引的部分**（显式列出，不假装自包含）：槽位语义以 `spec/INTERFACE_CONTRACT_SPEC.md` 为权威（接口规范，仓内）；检查判定委托 CM-DET-CHECKER（仓内方法声明）；术语定义以 `GLOSSARY.md` 与 `knowledge/` 条目为权威（仓内）。外引全部指向仓内文件，无外部运行时依赖。

**来源**：`CHARTER.md` 承诺 C3；`CONSTITUTION.md` 第 7 条；`spec/COMPILATION_META.md` P5。

## 7. 假设与事实分离（P6）

卡片对假设的表示形式（承接 `spec/ASSUMPTION_PROTOCOL.md`）：

1. **规则状态不编译为阻断**：`rule_status`（`GLOSSARY.md#T-B-012`）为 `assumption` / `pending_reanchor` 的规则不编译为阻断性步骤，只编译为提示性步骤；卡片元数据逐字携带规则状态（定义见 `GLOSSARY.md#T-C-007`）。本方法覆盖的 A、C、D、E 组规则均为 `active`；F、G 组 assumption 级规则不在本方法覆盖内（第 1 节），若卡片步骤依赖其结论，必须显式标注依赖为假设级。
2. **假设块字段**：卡片若携带假设（如领域契约中的保守假设），按 `spec/ASSUMPTION_PROTOCOL.md` 第 2 节的块格式：`id`、`statement`、`purpose`、`basis`、`verification`、`scope`、`expires_at`、`grounding_ref: null`；无到期日的假设不合法（第 3 条）。
3. **物理分离**：`grounded` 块与 `assumption` 块分开存放（第 7 节），卡片不得把假设混入事实性步骤的前提。
4. **引用纪律**：依赖假设的卡片结论必须写成条件式（"在假设 X 成立的前提下"），不得写成无条件结论（第 8 节）；机器检查侧对应 `assumption_basis` 字段（第 8 节，`spec/methods/deterministic-checker.md` 第 5.2 节）。
5. **验证与过期**：假设的验证结果落 `verification`，验证完成后走 ADR 提升或废弃（第 5 节）；过期假设对应的卡片步骤按第 8 节失败处理，不得继续作为事实前提。

**来源**：`spec/ASSUMPTION_PROTOCOL.md` 第 2、3、5、7、8 节；`spec/COMPILATION_META.md` P6；`GRAMMAR.md` 规则状态字段。

## 8. 失败处理

**执行期失败**（承接 0216 边界表述）：`checker_error` 记录并重试，持续失败升级为方法缺陷；`input_missing` 输出 `cannot_evaluate` 并附 `missing_input` 清单；`schema_mismatch` 输出 `cannot_evaluate`，不当作通过；`rule_status_unknown` 阻断该检查项执行直至状态补登（方法文件第 8.2 节）。

**卡片执行失败**：

1. **输入槽位缺失**：步骤必需输入缺失时不执行、不推断、不填默认值；输出 `cannot_evaluate` 语义并列出缺失清单（对应 `spec/ASSUMPTION_PROTOCOL.md` 第 5 节槽位缺失块与 `AGENTS.md` 1bis 的未约定处置）。
2. **步骤动作无法完成**（宿主能力不足、外部依赖不可达）：记录失败步骤与原因，可重试；重试仍失败则升级——按 `spec/COMPILATION_META.md` F-C4，方法缺陷须修复后重新编译，不得在运行期绕过步骤。
3. **保真失败**（F-C3）：发现卡片引入未登记内容、丢失规则子句或扭曲语义时，停止使用该卡片，回到第 9 节重编译流程；缺陷记入 `CHANGELOG.md`。
4. **结论冲突**：卡片执行结论与 CM-DET-CHECKER 机器判定冲突时，以机器判定为准，冲突本身记为保真缺陷待查。

**来源**：`spec/methods/deterministic-checker.md` 第 8.2 节；`spec/COMPILATION_META.md` F-C3、F-C4；`spec/ASSUMPTION_PROTOCOL.md` 第 5 节；`AGENTS.md` 1bis。

## 9. 基线纪律

- **包身份**：`manifest.json` 声明 `package`、`package_version`、`release_tag`、`release_state`、`entrypoint`、`state_ledger`、`contract_schema`、`pm_contract_version`。包版本以 annotated tag 声明为准（ADR-0003）；方法声明文件不自带版本号，变更历史记入 `CHANGELOG.md`（`spec/methods/deterministic-checker.md` 第 9 节）。
- **dist 挂载**：`python3 scripts/build_dist.py` 全量重建 dist/；`python3 scripts/build_dist.py --check` 在内存重建并与现存 dist/ 对照。退出码 0 成功或一致、1 发现漂移、2 输入不合法。收录范围是显式白名单：根级文件清单加 `spec/`、`contracts/`、`knowledge/`、`validation/`、`adr/`、`ontology/`、`scripts/`、`runtime/` 八个目录，排除 `.gitignore` 与 `.githooks/`。
- **构建产物**：LOADSET.md（四场景速查索引）、runtime-config.template.json（由配置 schema 递归推导的占位骨架，不取任何 default）、runtime-config.template.md（模板旁附说明）、dist-manifest.json（构建指纹：源提交、源 release_tag、逐文件 sha256）。构建幂等：产物只依赖源文件内容与 HEAD 提交号，不含时间戳、构建次数或随机序。
- **产物基线**：方法产物记录生成时的 `source_commit`；宿主装配时比对 `source_commit` 与当前源提交，不一致即拒绝运行过期产物；源文件相对 `source_commit` 存在未提交改动时产物直接判过期；无法取得提交标识时按过期处理并报告部署缺陷（`spec/methods/deterministic-checker.md` 第 9 节；编译产物版本对齐见 `GLOSSARY.md#T-C-015`）。

**生成基线的记录方式**：本声明文件的生成基线为批次 0217 的提交（提交号见 `CHANGELOG.md` 批次 0217 条与第九十轮执行报告）；卡片产物的生成基线按产物基线条目逐卡片记录。

**重编译触发条件**：`GRAMMAR.md`、`CONSTITUTION.md`、`SOURCE_LEDGER.md` 的语义变更；本方法声明中影响编译结果的变更（`spec/COMPILATION_META.md` 第 7.1 条：改声明文件若影响编译结果必须重编译）；编译产物版本对齐检查报不一致。仅文字润色不触发重编译（第 7.1 条）。

**来源**：`manifest.json`；`scripts/build_dist.py`（模块头注用法段）；`spec/methods/deterministic-checker.md` 第 9 节；`spec/COMPILATION_META.md` 第 7.1 条。

## 10. 无插件完备性

`CHARTER.md` 承诺 C4（可选插件定义见 `GLOSSARY.md#T-B-020`）：本方法在没有 PACT、没有任何外部领域本体、没有任何外部协调引擎或本体框架的宿主上功能完备。卡片以仓内 markdown 承载，宿主 agent 按步骤执行，不依赖外部运行时。

**退化路径**：宿主无谓词求值能力时，检查执行退化为"检查清单 + 人类评审"（`runtime: deterministic-checker/human-fallback`，`GLOSSARY.md#T-C-012`）；退化路径同样满足 P1–P6——人类评审结论仍走封闭枚举（`spec/methods/human-checklist.md` 第 4 节），证据仍按第 5 节七要素留痕，假设分离不变。PACT 与外部本体均为可选插件：缺失时装配清单不含相关条目（`spec/CONTEXT_ASSEMBLY.md` 第 7 节），不构成技能不完整。

**来源**：`CHARTER.md` 承诺 C4；`spec/CONTEXT_ASSEMBLY.md` 第 7 节；`spec/methods/deterministic-checker.md` 第 10 节；`spec/methods/human-checklist.md` 第 4 节。