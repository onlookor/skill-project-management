# 技能卡片方法（CM-SKILL-CARD）

**读者与用途**：宿主 agent 与装配层。本文件回答三件事——本技能能做什么、输入输出是什么、怎么挂载。
**权威关系**：本文件是方法声明文件，方法登记见 `spec/COMPILATION_METHODS.md`。加载集与切片规则的唯一权威是 `spec/CONTEXT_ASSEMBLY.md` 第 3 节，本文件只做摘要并指向；规则语义以 `GRAMMAR.md` 为准，检查执行以 `spec/methods/deterministic-checker.md` 为准。

## 技能定位

本技能是领域无关的项目管理技能：它把"什么算合法的项目管理断言"写成成文法规则，再把规则翻译成可机械执行的检查；领域特有语义不进入规则，只以槽位（`GLOSSARY.md#T-B-008`：本技能消费或产出的领域无关接口位置）形式由接口契约填充。使用者是宿主 agent 与装配层——宿主负责装配、契约解析与检查执行，本技能提供规则、知识条目与检查方法。

`CHARTER.md` 第 3 条的六条可检验承诺，对宿主的含义如下：

- **C1 小模型可用**：方法知识与本体知识必须能按 `term`、`method_name`、适用场景的键值做确定性检索，不依赖模型参数记忆。
- **C2 领域真空**：成文法规则中不出现领域特有对象名；领域语义只走槽位。
- **C3 自包含**：规则满足三级自包含（`GLOSSARY.md#T-B-014`：术语自包含、执行自包含、结构自包含）。
- **C4 可选插件不构成完备性前提**：在没有 PACT、没有任何外部领域本体、没有任何外部协调引擎或本体框架的宿主上功能完备；可选插件（`GLOSSARY.md#T-B-020`）缺失不构成技能不完整。
- **C5 同一套本体词汇、显式的权力不对称**：AI 与人类使用完全相同的本体词汇、规则形式与可检验结构；`Accountable`（`GLOSSARY.md#T-A-008`）永远锚定 `HumanActor`（`GLOSSARY.md#T-A-011`）或 `LegalEntity`（`GLOSSARY.md#T-A-012`），AI 只能出现在 `Responsible`（`GLOSSARY.md#T-A-009`）或显式委托链的 `delegated_to` 位置。
- **C6 知识可检索、规则可检查**：知识由 `knowledge/` 承担，规则机械检查由 `validation/` 承担；`validation/CHECKLIST.md` 中不存在"由模型阅读清单并自行判断"的检查项。

**来源**：`CHARTER.md` 第 3 条（承诺 C1–C6）。

## 输入

宿主须提供两类输入：领域契约的槽位填充，以及项目运行配置。

### 契约槽位

槽位清单以 `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节为准。输入槽位 6 个，4 个必填、2 个可选：

| 槽位 | 必填 | 宿主须保证 |
|---|---|---|
| `subject_type` | 是 | 非空；类型名在领域技能中有定义 |
| `deliverable_forms` | 是 | 至少一项；每项在领域技能中有定义 |
| `constraint_domains` | 是 | 至少一项；每项声明与通用约束分类（目标/环境/方案）的关系（`specializes` / `cross_cuts` / `orthogonal_to`） |
| `assertion_vocabulary` | 是 | 至少一项；每项可映射到"是什么/什么状态/满足什么条件"三类之一 |
| `actor_roles` | 否 | 若填写，每项声明是否可承担 `Accountable`（仅 `HumanActor`/`LegalEntity` 可）；缺省时本技能使用通用角色 |
| `subject_group_extension` | 否 | 若填写，每项声明与基础主题组的关系；缺省时不扩展基础枚举 |

契约以声明文件形式提供（`*.pm-contract.yaml` 或 `*.pm-contract.json`，契约定义义见 `GLOSSARY.md#T-B-010`），文件格式见 `spec/INTERFACE_CONTRACT_SPEC.md` 第 4 节。解析由宿主运行时机械执行，产出扁平快照（`GLOSSARY.md#T-F-007`），生成模型只消费解析结果、不参与优先级判断。

### 运行配置

配置实例的形状由 `contracts/schema/runtime-config.schema.json` 约束；它只约束项目参数的取值形状，不执行判定求值。

- 顶层必填 `schema_version` 与 `config`；`config` 的键只允许 CFG-01～CFG-19，其中 `CFG-01`、`CFG-02`、`CFG-03`、`CFG-04`、`CFG-09` 必填；未注册键按配置非法处理。
- 四类归属中只有 project_parameter 能写入本文件；skill_criterion、acceptance_parameter、capability_switch 被 `propertyNames` 与 `additionalProperties` 双重拒绝。
- 判定性配置项无默认值，缺失即 `cannot_evaluate`（退出码 3，五值退出码见 `GLOSSARY.md#T-F-015`），不得回落为通过；只有非判定性项（`CFG-10`、`CFG-11`）允许默认值，取默认时在产物 `config_used.defaulted` 中登记。
- schema 不含任何 enable/disable/skip/ignore/waive 类字段，每一层 `additionalProperties` 均为 false——没有字段可以关闭某个检查。
- 工件以 `config_ref` 声明生成时的配置摘要（`GLOSSARY.md#T-F-014`）；摘要不同即判不可比，不得跨配置比较通过率或偏差结论。

**来源**：`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节（并见第 4 节）；`contracts/schema/runtime-config.schema.json`。

## 输出

### 输出槽位

写回领域接口的输出槽位 5 个（`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节）：`assertion`、`commitment_baseline`、`change_record`、`role_assignment`、`tailoring_record`。

### 运行期工件

工件契约登记在 `runtime/artifacts/`。本节摘偏差分档报告工件（CAP-16），形状以 `runtime/artifacts/deviation-report.schema.json` 为准：

- 顶层必填 `artifact_type`、`artifact_version`、`project_id`、`config_ref`、`provenance`、`data`；可选 `unsupported`。
- `config_ref` 必填 `schema_version`、`config_digest`、`item_digests`，可选 `defaulted`。
- `data` 必填 `metric`、`points`、`work_packages`；`points[]` 每项必填 `period`、`pv`、`ev`、`ac`、`band`；`work_packages[]` 每项必填 `id`、`wbs_ref`、`account_code`。
- 形状由 schema 约束，分档一致性由 `x-checks` 绑定的检查执行：`deviation.thresholds_configured`、`deviation.dimensions`、`deviation.custom_metric`、`deviation.band_consistent`；上游必需工件由 `x-provenance` 的 `requires` 声明：`deviation.work_packages`、`deviation.measurements`。
- 偏差值由工件给出的 PV/EV/AC 复算；档位由 `CFG-03` 的 `metric` 与 `boundaries` 决定，标签必须落在 `CFG-02` 的 `labels` 内；分档维度由 `CFG-01` 决定。档位标签是配置映射的结果，不得由模型改写。

**来源**：`runtime/artifacts/deviation-report.schema.json`；输出槽位见 `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节。

## 加载集

装配由宿主运行时执行，生成模型不参与装配决策；装配产物是装配清单（`spec/CONTEXT_ASSEMBLY.md` 第 1 节）。加载集分三级：必读、按需、不加载。四场景的最小加载集摘要如下，逐文件切片规则以 `spec/CONTEXT_ASSEMBLY.md` 第 3 节为准：

| 场景 | 触发条件 | 必读 | 按需 | 不加载 | token 预算参考 |
|---|---|---|---|---|---|
| S1 首次接触 | 无具体项目输入 | `README.md`、`CHARTER.md` 全文 | `GLOSSARY.md`（仅问题涉及的术语条目）、`GRAMMAR.md`（仅涉及的规则组） | 其余 | 8–12k |
| S2 检查执行 | 有项目上下文，需要执行规则检查 | `validation/CHECKLIST.md`（仅本次涉及的规则组行）、`spec/methods/deterministic-checker.md`（附录 A 中涉及的 `check_id` 行 + 附录 B 全文）、当前挂载的契约文件 | `GLOSSARY.md` 与 `knowledge/anchored-entries.jsonl`（从 `predicates_used` 反查）、`spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节（涉及槽位填充时） | `SOURCE_LEDGER.md`、`GRAMMAR.md` | 单规则组 3–5k；跨规则组 6–10k |
| S3 日常使用 | 有项目上下文，完整走一次项目管理活动 | 在 S2 基础上追加 `AGENTS.md` 第 1、2、5、5bis、6 条，`spec/ASSUMPTION_PROTOCOL.md` 全文，`spec/INTERFACE_CONTRACT_SPEC.md` 第 2、4 节 | `knowledge/methods/registry-skeleton.md`（按 `category` 键检索） | `spec/COMPILATION_META.md`、`CONSTITUTION.md` | 单类别 8–12k；跨类别 12–18k |
| S4 治理修改 | 需要修改成文法、来源、术语或编译方法 | `CONSTITUTION.md`、`adr/ADR-TEMPLATE.md`、`adr/0001-*.md`、`adr/0002-*.md` 全文，`CHANGELOG.md` 最近 3 个批次，`TODO.md` 全文，本次涉及的目标文件 | `GLOSSARY.md`（涉及条目 + 第 4、5 节）、`SOURCE_LEDGER.md`、`spec/COMPILATION_META.md` | — | 15–25k |

表中 `check_id` 的定义义见 `GLOSSARY.md#T-C-005`。预算不足时按 `spec/CONTEXT_ASSEMBLY.md` 第 4 节降级：不可降级项（`spec/ASSUMPTION_PROTOCOL.md`、涉及的 `check_id` 行、涉及的契约文件）缺失即阻断并报告预算不足；可降级为摘要、可降级为按需检索、可完全省略的各档见该节。降级必须显式登记在装配清单中，不得静默。装配清单格式见 `spec/CONTEXT_ASSEMBLY.md` 第 5 节。

**来源**：`spec/CONTEXT_ASSEMBLY.md` 第 1 节（并见第 3、4、5 节）。

## 方法入口

确定性校验器方法（`spec/methods/deterministic-checker.md`）的运行时目标是宿主提供的确定性校验器，运行时标识 `runtime: deterministic-checker`；宿主在装配时声明具体引擎类型，本方法不绑定引擎。宿主无谓词求值能力时退化为"检查清单 + 人类评审"，运行时标识 `runtime: deterministic-checker/human-fallback`（退化路径定义义见 `GLOSSARY.md#T-C-012`）。

**宿主须提供**：按 `spec/CHECKER_INPUT_SCHEMA.md` 组织的谓词快照；规则的适用性状态以 `applicability.state` 承载（`spec/CHECKER_INPUT_SCHEMA.md` 第 4 节），其求值由宿主提供，状态迁移与结论映射由方法文件第 4.4 节固定。

**方法产出**：检查执行记录。字段集以 `spec/methods/deterministic-checker.md` 第 5.1 节为准（该节称"七要素"）：`check_id`、`source_rule`、`rule_status`（`GLOSSARY.md#T-C-007`）、`input_snapshot`（含 `predicates` 与 `version_vector`）、`checker_version`、`verdict`（`GLOSSARY.md#T-D-023`）、`reason`、`executed_at`、`executor`。同一快照 + 同一 `checker_version` 重执行必得同一结论（第 5.2 节）。

**已实现范围（如实）**：仓内与本方法对应的可执行物是 T-107 最小原型 `validation/checker-prototype/checker.py`。它按附录 A 判定列与 A.2 子句表执行附录 A.1 的样例，输出含 `check_id`、`source_rule`、`severity`（`GLOSSARY.md#T-C-006`）、`rule_status`、`verdict`、`reason`、`input_snapshot`、`checker_version`、`executor`；`executed_at` **未实现**——时间戳会破坏逐字节一致复跑判据，销账注记见 `CHANGELOG.md` 批次 0211，方法文件第 5.1 节不动。`checker_version` 取原型文件字节 sha256 的前 12 位、运行时实算，`executor` 为 `checker-prototype`。调用方式：`python3 validation/checker-prototype/checker.py`（默认执行全部样例；`--quiet` 只输出汇总；`--json` 输出 JSON 报告；`--root` 指定仓库根），另有五个扫描开关 `--aggregation-order`、`--missing-key-sweep`、`--null-sweep`、`--nested-missing-sweep`、`--enum-sweep`。原型面向样例复跑与扫描；面向宿主的谓词求值入口由宿主实现。

**来源**：`spec/methods/deterministic-checker.md` 第 2 节（并见第 4.4、5.1、5.2 节）与附录 A、A.2；`spec/CHECKER_INPUT_SCHEMA.md` 第 4 节；`validation/checker-prototype/checker.py`（模块头注与命令行参数）。

## 边界与限制

- **不可映射项**：本方法无不可映射项（定义义见 `GLOSSARY.md#T-C-014`）；规则状态（`GLOSSARY.md#T-B-012`）导致的 severity 降级不是不可映射，是 P6 的合规执行。唯一的方法层限制是 `check_id` 的判定逻辑依赖宿主提供的谓词求值能力；宿主无法提供任何谓词求值能力时退化为"检查清单 + 人工执行"（方法文件第 1.2 节、第 10 节）。
- **`cannot_evaluate` 语义**：主形态的结论枚举是 `{pass, fail, cannot_evaluate, not_applicable}`；`cannot_evaluate` 不等于 `pass`，也不等于 `not_applicable`——前者是"缺输入"，后者是"规则明确不作用于该对象"。`not_applicable` 只能由 `applicability.state = inapplicable` 触发，检查器不得自行推断"看起来不适用"；`pending` 输出 `cannot_evaluate` 且 `reason` 为 `applicability_pending`，不得静默转为 `applicable`。禁止的中间态：`待定`、`基本通过`、`大致符合`、`部分满足`（方法文件第 4.2、4.4 节）。
- **原因码语义**：`reason` 取自附录 A 表与 A.2 子句表登记的原因码，该列是子句与稳定 `reason` 的唯一映射，原型只能返回列出的原因码。`fail` 的原因码按子句登记（例如 `missing_actor`、`unanchored_management_item`、`deliverable_without_assertion`）；入口处的 `cannot_evaluate` 原因码是 `applicability_pending` 与 `missing_input`；`not_applicable` 的 `reason` 为 `null`。verdict 聚合顺序为 `fail > cannot_evaluate > pass`，severity 取失败子句中的最高级（`advisory` < `warn` < `block`）。消费方以 `check_id` + `reason` 判别，不得只凭 `dangling_reference` 推断规则语义（附录 A、A.2）。
- **执行期失败**：`checker_error` 记录并重试，持续失败升级为方法缺陷；`input_missing` 输出 `cannot_evaluate` 并附 `missing_input` 清单；`schema_mismatch` 输出 `cannot_evaluate`，不当作通过；`rule_status_unknown` 阻断该检查项执行直至状态补登（方法文件第 8.2 节）。
- **severity 不得运行时改级**：宿主不得自行把 `block` 降为 `warn`，生成模型不得声称"这条可以放宽"；任何改变 severity 的动作 = 成文法变更 = ADR + 批准（方法文件第 4.5 节）。
- **执行职能的边界**：规则检查必须由确定性校验器执行，生成模型只负责槽位填充、局部判断与自然语言表述，不得"阅读检查清单并自行判断合规"（检查机械化，`GLOSSARY.md#T-B-019`）；契约解析的槽位合并、`null` 处理、必填校验与冲突检测由宿主运行时机械执行（`CONSTITUTION.md` 第 1 条）。

**来源**：`spec/methods/deterministic-checker.md` 第 1.2 节（并见第 4.2、4.4、4.5、8.2、10 节）与附录 A、A.2；`CONSTITUTION.md` 第 1 条。

## 版本与完整性

- **包身份**：`manifest.json` 声明 `package`、`package_version`、`release_tag`、`release_state`、`entrypoint`、`state_ledger`、`contract_schema`、`pm_contract_version`。包版本以 annotated tag 声明为准（ADR-0003）；方法声明文件不自带版本号，变更历史记入 `CHANGELOG.md`（`spec/methods/deterministic-checker.md` 第 9 节）。
- **dist 挂载**：`python3 scripts/build_dist.py` 全量重建 dist/；`python3 scripts/build_dist.py --check` 在内存重建并与现存 dist/ 对照。退出码 0 成功或一致、1 发现漂移、2 输入不合法。收录范围是显式白名单：根级文件清单加 `spec/`、`contracts/`、`knowledge/`、`validation/`、`adr/`、`ontology/`、`scripts/`、`runtime/` 八个目录，排除 `.gitignore` 与 `.githooks/`。
- **构建产物**：LOADSET.md（四场景速查索引）、runtime-config.template.json（由配置 schema 递归推导的占位骨架，不取任何 default）、runtime-config.template.md（模板旁附说明）、dist-manifest.json（构建指纹：源提交、源 release_tag、逐文件 sha256）。构建幂等：产物只依赖源文件内容与 HEAD 提交号，不含时间戳、构建次数或随机序。
- **产物基线**：方法产物记录生成时的 `source_commit`；宿主装配时比对 `source_commit` 与当前源提交，不一致即拒绝运行过期产物；源文件相对 `source_commit` 存在未提交改动时产物直接判过期；无法取得提交标识时按过期处理并报告部署缺陷（`spec/methods/deterministic-checker.md` 第 9 节；编译产物版本对齐见 `GLOSSARY.md#T-C-015`）。

**来源**：`manifest.json`；`scripts/build_dist.py`（模块头注用法段）；`spec/methods/deterministic-checker.md` 第 9 节。
