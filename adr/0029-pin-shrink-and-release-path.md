# ADR-0029: 钉扎缩减与发布路径

- **状态**：accepted
- **日期**：2026-11-23
- **接受日期**：2026-11-23（接受甲一）
- **决策者**：人类责任方（用户）
- **serves_charter**：不修改承诺；服务于可机械检查与可审计（C6）——把发布门禁收敛到运行期判定、trust root 与运行期清单完整性，治理检查转维护期，缩小提交阻断面积，同时保留运行期判定与钉扎账目的机械守卫
- **grounding_refs**：无（针对本仓机制自身）
- **affected_files**：登记批（0167，本批）为 `adr/0029-pin-shrink-and-release-path.md`（新建）、`TODO.md`、`CHANGELOG.md`；执行批（本 ADR 采纳后另开「执行批 + 非同源复核 + 收尾批」）为 `scripts/checker-pins.json`、`scripts/spec-pins.json`、`scripts/check_checker_pins.py`、`scripts/check_spec_pins.py`、`.githooks/pre-commit`、`scripts/check_state.py`、`AGENTS.md` 3.5 与 7bis、`scripts/no-review-declarations.json`、`knowledge/glossary-usage.json`、本文件、`TODO.md`、`CHANGELOG.md`。本 ADR 自身（登记批 0167）不修改以上任何执行批文件。

## 背景

T-153（治理降级）要求把缺口台账与全量钉扎降为维护期，具体三件事：`check_gap_ledger` 冻结、`spec-pins.json` 与 `checker-pins.json` 缩减到运行期相关对象、发布路径检查器压到不超过 5 个。其中第一件已由 ADR-0028 裁定并执行（已采纳，批次 0161 落地，台账转只读、检查器移出钩子与 `check_state.py`）；运行期缺口发布门槛清单已由批次 0166 在 `ROADMAP.md` 定稿（5 条进门槛、3 条非门槛）。剩余两件——两个 pins 缩减与发布路径不超过 5——都涉及钉扎面，须先有可核对的逐项盘点与裁定依据，再另开执行批。

治理降级有一条明文边界：7.7 例外——凡影响运行期判定结果的缺口不得降级，必须按原等级裁定，不得以维护期名义冻结或降低等级。同时须认清钉扎的既有边界：钉扎只证明对象内容一致（哈希与复核绑定），不证明权限分离。因此缩减钉扎面不等于放弃守卫——trust root 与运行期自测必须保留，作为缩减后仍机械守住内容一致性与运行期判定正确性的最小集；治理面对象转维护期是降级而非撤除。

本批的前置事实（均已实测）：

- 运行期对象清单已产出并取得非同源复核：`runtime/runtime-objects.json` 与 `scripts/check_runtime_objects.py`（批次 0164 产出、0165 落 basis）。清单含 7 类对象（tasks 7 / procedures 5 / artifacts 7 / checks 38 / methods 7 / gates 5 / config 19），是「运行期相关对象」集合的权威来源。
- 当前钉扎与门禁规模：`scripts/checker-pins.json` 登记 30 个对象，`scripts/spec-pins.json` 登记 21 个区段，`.githooks/pre-commit` 有 29 条 run_check 调用命令（run_check 函数定义行不计入命令）。
- 运行期判定的执行链已厘清：`scripts/pm_check.py` 是运行期解释器，import `config_codes`、`pm_caps`、`pm_config`、`pm_schema` 四模块，运行时读取 `runtime/artifacts/` 下的工件 schema、`runtime/procedures/`、`runtime/templates/`、`runtime/glossary.json`、`runtime/task-catalog.json`；`scripts/pm_config.py` 与 `scripts/config_codes.py` 运行时加载 `contracts/schema/runtime-config.schema.json` 与 `contracts/schema/runtime-config-lock.schema.json`；`scripts/test_pm_runtime.py` import 全部五个运行期模块做正反例自测。

促使本决策的具体治理失败：发布门禁当前把 29 条命令全部压在每次提交上，其中绝大多数是治理元检查、语义原型快检、文档与归档检查、内容安全检查，它们并不出具运行期判定，却与运行期判定共享同一条阻断通道。治理面对象的任何漂移都会阻断与运行期无关的提交，门禁面积过大、维护成本过高，与 T-153 的治理降级目标相悖。需要把「发布门禁」与「维护期治理核查」分开：前者只保留运行期判定与 trust root，后者转人工或定期运行。

## 宪法边界

本 ADR 的缩减不得触碰宪法保护的基础约束。`CONSTITUTION.md` 第 13 条确立「原始资料与提取产物的入库禁令」，该禁令被第 5 条「修改本文件的特殊程序」列入不得降低强度的保护清单（当前文件 L125：「第 13 条原始资料与提取产物的入库禁令（含 13.6 对自建本体的边界；13.6 不构成对 13.1 的缩小）」）；第 5 条并明写「降低上述任一约束的修改在本技能中不被允许」（L131）。

`scripts/check_no_raw_material.py` 是这条禁令在提交口的机械执行体。第 13.3 款（L321）明写：「违反本条的内容不得提交。`scripts/check_no_raw_material.py` 对已跟踪文件的检查结果为非零即**阻断提交**」。第 13.5 款（L329）进一步规定：本条的修改适用第 5 条特殊程序，「不得缩小 13.1 的禁止范围或降低 13.3 的阻断强度」。因此该检查器一旦移出 `.githooks/pre-commit`，入库禁令在提交时不再有机械阻断，只剩人工核查——这正是降低 13.3 阻断强度，落在第 5 条保护清单的禁止之列。

**因此本 ADR 不把该检查器按普通治理检查降级**；降低其强度须走第 5 条特殊程序，或在本 ADR 内给出替代承接并显式裁定。据此，推荐案（甲一）把 `scripts/check_no_raw_material.py` 保留在发布门禁；备选案（甲二）若把它转维护期，须由人类责任方按第 5 条以「显式接受降低」方式独立裁定——2026-11-15 的分区准入裁定明写「不构成先例，不得援引用于后续任何降低」，故甲二不得援引该裁定——并在 ADR 内明写接受该风险。详见「考虑过的替代方案」。

须区分：该检查器在表一记「否」（不改变 pm_check 对运行期工件的判定），但「不影响运行期判定」不等于「可按普通治理检查降级」——它的保留依据是宪法第 13 条与第 5 条，而非运行期判定判据。这是本批对 0167 把该检查器简单归入「内容安全、转维护期」的纠正。

## 决定

**把两个 pins 缩减到运行期相关对象，把发布路径检查器收敛到不超过 5 个；其余治理面对象转维护期（文件与命令保留，改为人工或定期运行，不进发布门禁）。**

本决定已于 2026-11-23 由人类责任方接受（甲一），状态 accepted。接受不等于实施：两个 pins、钩子、检查器与 `check_state.py` 仍未改动，落地须另开执行批，按 3.5.3 走「执行批 + 非同源复核 + 收尾批」。

### 盘点口径与判定原则

「是否影响运行期判定结果」的判据：对象内容若漂移，会不会改变 `scripts/pm_check.py` 对运行期工件出具的退出码与 findings。据此分三类事实作为判定依据（每行至少给一条）：

1. 被 `scripts/pm_check.py` 或 `scripts/test_pm_runtime.py` 的调用链直接 import 或调用；
2. 运行时消费 `runtime/` 下的工件、工序或 check_id；
3. 属于 trust root（两个 pins 检查器自身、`.githooks/pre-commit`、`scripts/check_ledger_invariant.py`）。

注意区分「消费 runtime/ 文件作输入」与「出具运行期判定」：若干治理检查器（如三表对照、运行期清单校验、分区准入）会读取 `runtime/` 文件作为核查输入，但它们的输出是治理一致性结论，不是 `pm_check.py` 对工件的判定，故仍记「否」，并在依据中写明消费关系。trust root 检查器校验的是钉扎账目完整性，亦不直接出具运行期判定，记「否」但必须保留。

术语表按条钉扎区段在表二中以描述性标签指代（entries 模式、22 条加残余覆盖），不写术语字面编号，以避免引入新的术语使用位置、改动术语表生成块（本批不做钉扎面改动）。

### 表一：checker-pins 30 项逐项盘点

| 对象 | 类别 | 是否影响运行期判定结果 | 判定依据 | 建议归属 |
|---|---|---|---|---|
| `.githooks/pre-commit` | 治理元检查器（trust root） | 否 | trust root：编排 29 条检查命令，是发布门禁载体；不直接出具运行期判定 | 保留（trust root，门禁载体；命令面缩减见汇总） |
| `scripts/check_anchors.py` | 文档与归档检查 | 否 | 解析锚点与指纹漂移，读 GRAMMAR、术语表、方法文件；不被运行期调用链消费，不消费 runtime/ 工件 | 转维护期 |
| `scripts/check_checker_pins.py` | 治理元检查器（trust root） | 否 | trust root：全仓 .py 与 pre-commit 的哈希钉扎与 basis 复核绑定 | 保留（trust root，候选发布路径） |
| `scripts/check_coverage_gate.py` | 治理元检查器 | 否 | A.2 每子句一正一负与生产路径取证；消费 A.2 的 check_id，不消费 runtime/，不被运行期调用链消费 | 转维护期 |
| `scripts/check_gap_ledger.py` | 治理元检查器 | 否 | 缺口台账结构、覆盖、到期核查；已由 ADR-0028 冻结移出钩子；读配置 schema 仅作台账核查 | 转维护期（已冻结，手工工具） |
| `scripts/check_glossary_usage.py` | 文档与归档检查 | 否 | 术语表术语使用位置基线；不消费 runtime/，不被运行期调用链消费 | 转维护期 |
| `scripts/check_ledger_landings.py` | 文档与归档检查 | 否 | 来源表编译落点存在性；不读缺口台账，不消费 runtime/ | 转维护期 |
| `scripts/check_no_raw_material.py` | 内容安全（宪法第 13 条执行体） | 否 | 宪法第 13 条原始资料入库禁令在提交口的机械执行体（13.3：非零即阻断提交），落在第 5 条保护清单（L125）；扫描含 runtime/ 的跟踪文件仅作准入，不改变运行期判定，但移出 pre-commit 即失去提交阻断（见「宪法边界」） | 保留（宪法执行体，候选发布路径，甲一）；甲二案转维护期须人类责任方按第 5 条显式接受降低 |
| `scripts/check_spec_pins.py` | 治理元检查器（trust root） | 否 | trust root：规格区段指纹与复核绑定 | 保留（trust root，候选发布路径） |
| `scripts/check_state.py` | 治理元检查器 | 否 | 状态台账对账与 manifest/tag 发布一致性；内部复跑三表对照与术语使用核查；不被运行期调用链消费 | 转维护期（发布一致性须另行承接，见跟进） |
| `scripts/check_three_table.py` | 治理元检查器 | 否 | GRAMMAR、A.2、输入 schema 三表对照；读 runtime/artifacts 的 x-checks 作对照输入，输出是三表一致性而非运行期判定 | 转维护期 |
| `scripts/test_check_table_mutations.py` | 治理元检查器（负例） | 否 | A.2 固定变异负例；不被运行期调用链消费 | 转维护期 |
| `scripts/test_checker_pins.py` | 治理元检查器（负例） | 否 | 钉扎检查器 CP01–CP21 正负例 | 转维护期 |
| `scripts/test_coverage_gate.py` | 治理元检查器（负例） | 否 | 覆盖闸门 N01–N04 四负例 | 转维护期 |
| `scripts/test_spec_pins.py` | 治理元检查器（负例） | 否 | 规格钉扎 SP 正负例 | 转维护期 |
| `scripts/validate_ontology.py` | 治理元检查器 | 否 | pyshacl 本体与负例矩阵；读 fixtures 清单，不消费 runtime/；本体已休眠（T-152） | 转维护期 |
| `validation/checker-prototype/checker.py` | 语义原型与快照 | 否 | 执行 A.1 的 69 个样例（语义原型）；消费 A.1 的 check_id，不消费 runtime/，不被运行期调用链消费 | 转维护期 |
| `scripts/check_dependency_pins.py` | 治理元检查器 | 否 | jsonschema、rdflib、pyshacl 版本与 sha256、安装树钉扎 | 转维护期 |
| `scripts/test_dependency_pins.py` | 治理元检查器（负例） | 否 | 依赖钉扎负例 | 转维护期 |
| `validation/pinned/checker.py` | 语义原型与快照 | 否 | 原型检查器的只读快照（与原型同哈希），供漂移检测 | 转维护期 |
| `scripts/config_codes.py` | 运行期执行器 | 是 | 被 pm_check import；配置错误分类与退出码常量；运行时读两份配置 schema | 保留（运行期，经运行期自测覆盖） |
| `scripts/pm_caps.py` | 运行期执行器 | 是 | 被 pm_check import；七项机械能力实现与 check_id 注册表 | 保留（运行期） |
| `scripts/pm_check.py` | 运行期执行器 | 是 | 运行期解释器本体：六算子与五值退出码；消费 runtime/artifacts、procedures、templates、glossary.json、task-catalog.json | 保留（运行期核心） |
| `scripts/pm_config.py` | 运行期执行器 | 是 | 被 pm_check import；CFG-01 至 CFG-19 求值；运行时读两份配置 schema | 保留（运行期） |
| `scripts/pm_schema.py` | 运行期执行器 | 是 | 被 pm_check import；JSON Schema 子集内核，校验运行期工件 | 保留（运行期） |
| `scripts/test_pm_runtime.py` | 运行期执行器（自测） | 是 | import 全部五个运行期模块；运行期正反例自测，直接验证五值退出码 | 保留（运行期，候选发布路径） |
| `scripts/check_clause_basis.py` | 治理元检查器 | 否 | 条款引用存在性与登记原文逐字一致；消费条款登记 json 与测试文件 | 转维护期 |
| `scripts/test_state.py` | 治理元检查器（负例） | 否 | 状态台账绕过留痕负例 | 转维护期 |
| `scripts/check_ledger_invariant.py` | 治理元检查器（trust root） | 否 | trust root：台账键集合等于两 pins 无复核集合的不变量 | 保留（trust root，候选发布路径） |
| `scripts/check_runtime_objects.py` | 其他（运行期清单） | 否 | 消费 runtime/ 的 task-catalog、procedures、artifacts 与 pm_caps、pm_config 注册表，生成并校验运行期对象清单；产出清单而非运行期判定；当前不在钩子与运行期调用链内 | 钉扎保留（运行期清单完整性，仍在 11 个运行期相关保留对象内）；甲一门禁转维护期，补偿三件见「汇总与候选发布路径」 |

小结：记「是」者 6 项（五个运行期模块加运行期自测）；trust root 4 项；运行期清单校验器 1 项（记「否」但消费 runtime/ 事实源，甲一仍钉扎保留、门禁转维护期）——以上 11 项为运行期相关保留对象。另：内容安全检查器 check_no_raw_material 记「否」，但作为宪法第 13 条入库禁令的提交口执行体，甲一保留钉扎与门禁（见「宪法边界」），不计入运行期相关 11 项。故甲一受钉保留共 12 项（11 运行期相关 ＋ 1 宪法执行体），其余 18 项转维护期，均不改变运行期判定输出。

### 表二：spec-pins 21 区段逐项盘点

| 区段 | 类别 | 是否影响运行期判定结果 | 判定依据 | 建议归属 |
|---|---|---|---|---|
| `GRAMMAR.md` | 治理条款 | 否 | 仅锚点、三表对照、来源落点、规格钉扎检查器加载；运行期代码不加载 | 转维护期 |
| `spec/methods/deterministic-checker.md` A.2 | 治理条款 | 否 | 覆盖闸门、三表对照、变异负例、语义原型消费；运行期代码不加载 | 转维护期 |
| `spec/methods/deterministic-checker.md` A.1 | 治理条款（语义原型） | 否 | 语义原型取样例与锚点检查器消费；运行期代码不加载 | 转维护期 |
| `spec/CHECKER_INPUT_SCHEMA.md` | 治理条款 | 否 | 语义原型、三表对照、规格钉扎检查器加载；pm_check 不加载 | 转维护期 |
| `AGENTS.md` 3.5 | 治理条款 | 否 | 发布闸门与开发态豁免、绕过通道治理文档；无运行期加载 | 转维护期（执行批同步） |
| `validation/checker-prototype/coverage.json` | 治理条款（语义原型） | 否 | 覆盖闸门与其负例消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/knowledge-entry.schema.json` | 治理条款（数据契约） | 否 | 分区准入检查器经访问分区登记加载并校验数据；运行期代码不加载 | 转维护期 |
| `contracts/schema/pilot-conflict.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/pm-slot-contract.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/package-manifest.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/ontology-fixtures-manifest.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/pilot-artifact.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/pilot-id-map.schema.json` | 治理条款（数据契约） | 否 | 同上，分区准入检查器消费；运行期代码不加载 | 转维护期 |
| `contracts/schema/runtime-config.schema.json` | 运行期规则与契约 | 是 | pm_config 与 config_codes 运行时加载；漂移改变配置求值与退出码 | 保留（运行期） |
| `contracts/schema/runtime-config-lock.schema.json` | 运行期规则与契约 | 是 | pm_config 与 config_codes 运行时加载；漂移改变配置锁校验 | 保留（运行期） |
| `spec/ACCESS_ZONES.md` | 治理条款 | 否 | 分区准入检查器消费；无运行期加载 | 转维护期 |
| `spec/D6_REBASELINE_PROPOSAL.md` | 文档与归档 | 否 | 仅运行期模块 docstring 引用与规格钉扎登记；无运行期加载（算子闭集硬编码于 pm_check） | 转维护期 |
| `AGENTS.md` 1bis | 治理条款 | 否 | 可配置优先元规则（先判可配置性、未配置即不能评估、不写死默认值）；无运行期加载 | 转维护期（执行批同步） |
| 术语表按条钉扎区段（entries 模式，22 条加残余覆盖） | 治理条款 | 否 | pm_check 读 runtime/glossary.json 而非术语表正文；五值退出码语义硬编码于运行期代码；六个核心风险类目词条与 config_codes 核心类目常量的语义一致性无机械检查（T-194、T-195 已登记） | 转维护期 |
| `spec/clause-registry.json` | 治理条款 | 否 | 条款依据检查器消费与规格钉扎登记；运行期代码不加载 | 转维护期 |
| `runtime/artifacts/deviation-report.schema.json` | 运行期规则与契约 | 是 | pm_check 经 runtime/artifacts 工件 schema glob 运行时加载；漂移改变偏差件判定 | 保留（运行期） |

小结：记「是」者 3 项（两份配置 schema 与偏差件契约），均被运行期代码运行时加载；其余 18 项为治理条款、数据契约、文档与归档，运行期代码不加载，漂移不改变运行期判定输出。七个数据 schema 由分区准入检查器消费而非运行期执行器，故记「否」。

### 表三：pre-commit 29 条命令逐项盘点

| 命令 | 覆盖对象 | 是否影响运行期判定结果 | 建议归属 |
|---|---|---|---|
| `scripts/check_no_raw_material.py`（主命令） | 访问分区准入（宪法第 13 条执行体） | 否 | 保留（候选发布路径，甲一；宪法执行体不得按普通治理检查降级） |
| `scripts/check_no_raw_material.py --self-test`（自测） | 分区准入自测 | 否 | 转维护期 |
| `scripts/check_anchors.py`（主命令） | 锚点与指纹 | 否 | 转维护期 |
| `scripts/check_ledger_landings.py`（主命令） | 来源表落点 | 否 | 转维护期 |
| `scripts/check_three_table.py`（主命令） | 三表对照 | 否 | 转维护期 |
| `scripts/test_check_table_mutations.py`（负例） | A.2 变异负例 | 否 | 转维护期 |
| `scripts/check_coverage_gate.py`（主命令） | A.2 覆盖闸门 | 否 | 转维护期 |
| `scripts/test_coverage_gate.py`（负例） | 覆盖闸门负例 | 否 | 转维护期 |
| `scripts/test_pm_runtime.py`（运行期自测） | 运行期五模块正反例 | 是 | 保留（候选发布路径） |
| `validation/checker-prototype/checker.py --quiet`（原型快检） | A.1 全部 69 样例 | 否 | 转维护期 |
| `validation/checker-prototype/checker.py --aggregation-order`（原型快检） | 冲突子句顺序无关 | 否 | 转维护期 |
| `validation/checker-prototype/checker.py --missing-key-sweep --quiet`（原型快检） | 43 个必需键单删 | 否 | 转维护期 |
| `validation/checker-prototype/checker.py --null-sweep --quick`（原型快检） | 顶层、嵌套、数组元素置 null | 否 | 转维护期 |
| `validation/checker-prototype/checker.py --nested-missing-sweep --quiet`（原型快检） | 53 项嵌套缺键 | 否 | 转维护期 |
| `validation/checker-prototype/checker.py --enum-sweep --quiet`（原型快检） | 5 个受控枚举非法值 | 否 | 转维护期 |
| `scripts/check_checker_pins.py`（主命令） | 全仓 .py 钉扎 | 否（trust root） | 保留（候选发布路径） |
| `scripts/test_checker_pins.py`（负例） | 钉扎 CP 正负例 | 否 | 转维护期 |
| `scripts/check_ledger_invariant.py`（主命令） | 台账键不变量 | 否（trust root） | 保留（候选发布路径） |
| `scripts/check_ledger_invariant.py --self-test`（自测） | 台账不变量自测 | 否 | 转维护期 |
| `scripts/check_dependency_pins.py`（主命令） | 依赖钉扎 | 否 | 转维护期 |
| `scripts/test_dependency_pins.py`（负例） | 依赖钉扎负例 | 否 | 转维护期 |
| `scripts/validate_ontology.py --matrix`（矩阵） | 本体逐形状负例矩阵 | 否 | 转维护期 |
| `scripts/check_spec_pins.py`（主命令） | 规格区段钉扎 | 否（trust root） | 保留（候选发布路径） |
| `scripts/test_spec_pins.py`（负例） | 规格 SP 正负例 | 否 | 转维护期 |
| `scripts/check_glossary_usage.py`（主命令） | 术语使用基线 | 否 | 转维护期 |
| `scripts/check_clause_basis.py`（主命令） | 条款依据 | 否 | 转维护期 |
| `scripts/check_clause_basis.py --self-test`（自测，负例） | 条款依据负例 | 否 | 转维护期 |
| `scripts/test_state.py`（负例） | 状态台账绕过留痕负例 | 否 | 转维护期 |
| `scripts/check_state.py`（主命令） | 状态台账对账与发布一致性 | 否 | 转维护期（发布一致性须承接） |

小结：29 条中，主命令 12 条、自测 3 条、负例 7 条、矩阵 1 条、原型快检 6 条。甲一门禁 5 条＝运行期自测 1 条 ＋ trust root 主命令 3 条 ＋ 宪法执行体主命令 1 条（check_no_raw_material），均为现有钩子命令，无需新增接线；其余 24 条转维护期（含 check_no_raw_material 自测、治理、原型、文档核查）。

### 汇总与候选发布路径

- checker-pins 30 → 12（甲一）：11 个运行期相关保留对象（6 个运行期执行器与自测 ＋ 4 个 trust root ＋ 1 个运行期清单校验器 check_runtime_objects）＋ 宪法执行体 check_no_raw_material（按第 13 条保留钉扎与门禁，不计入运行期相关 11 项）；其余 18 转维护期。check_runtime_objects 门禁转维护期但钉扎保留，仍在 11 个运行期相关保留对象内。
- spec-pins 21 → 3：保留两份配置 schema 与偏差件契约（均被运行期代码运行时加载）；其余 18 转维护期。
- pre-commit 29 → 5（甲一建议集恰 5 条，均为现有钩子命令，无需新增接线）：候选发布路径检查器如下，每个均为上表真实对象。

候选发布路径检查器（甲一推荐，不超过 5）：

1. `scripts/test_pm_runtime.py`：唯一直接验证运行期五值退出码与六算子的正反例自测，import 全部五个运行期模块；保住运行期判定正确性，是 7.7 例外（影响运行期判定者不得降级）的机械落点。
2. `scripts/check_no_raw_material.py`：宪法第 13 条原始资料入库禁令在提交口的机械执行体（13.3 非零即阻断提交），落在第 5 条保护清单；不得按普通治理检查降级（见「宪法边界」），故保留在门禁。
3. `scripts/check_checker_pins.py`：trust root，全仓 .py 与 pre-commit 哈希钉扎完整性；缩减后仍须保证受钉对象不被未复核改动。
4. `scripts/check_spec_pins.py`：trust root，规格区段指纹完整性；保护保留的 3 个运行期 schema 区段不被未复核漂移。
5. `scripts/check_ledger_invariant.py`：trust root，台账键集合等于两 pins 无复核集合的不变量；冻结后仍是钉扎账目一致性的机械守卫。

check_runtime_objects 的门禁处置（甲一）：`scripts/check_runtime_objects.py` 转维护期（不进发布门禁），但仍受钉扎（在 11 个运行期相关保留对象内）。补偿三件：① 仍钉扎——其哈希与 basis 复核绑定保留在 checker-pins；② 维护期定期运行——列入维护期治理核查清单，定期运行 `--check`；③ runtime/ 事实源变更后必须手工重跑 `--check`——凡 runtime/ 的 task-catalog、procedures、artifacts 或注册表变更，须手工重跑以捕获清单漂移。

未入选门禁的对象一律转维护期：文件与命令保留，改为人工或定期运行，不进发布门禁。备选案甲二（维持 0167 门禁集、check_no_raw_material 转维护期）见「考虑过的替代方案」，须人类责任方按第 5 条显式接受降低方可采。

## 考虑过的替代方案

| 方案 | 内容 | 后果与取舍 |
|---|---|---|
| 甲一（推荐） | 12 / 3 / 5 缩减：钉扎保留 11 个运行期相关对象（含 check_runtime_objects）＋宪法执行体 check_no_raw_material；spec 保留 3 个运行期 schema；门禁 5 条＝运行期自测 ＋ check_no_raw_material ＋ 3 trust root（均为现有钩子命令）；check_runtime_objects 门禁转维护期、仍钉扎 | 门禁收敛到运行期判定、trust root 与宪法入库禁令，阻断面积大幅缩小；宪法第 13 条执行体不被降级（合第 5 条保护清单）；无需新增接线。代价：运行期清单漂移与治理漂移不再在提交时机械捕获，须维护期兜底（check_runtime_objects 补偿三件见汇总） |
| 甲二（备选） | 维持 0167 的 5 条门禁（运行期自测 ＋ 3 trust root ＋ check_runtime_objects），check_no_raw_material 转维护期；钉扎保留 11（check_runtime_objects 在门禁） | **本仓把入库禁令的提交阻断降为人工核查，接受该风险**。此即降低宪法第 13.3 阻断强度，落在第 5 条保护清单（L125）与「降低上述任一约束的修改在本技能中不被允许」（L131）之列；须由人类责任方按第 5 条特殊程序、参照 13.5（L329）以「显式接受降低」方式独立裁定。2026-11-15 分区准入裁定明写「不构成先例，不得援引用于后续任何降低」，故甲二不得援引该裁定。未经此裁定，甲二不得采 |
| 乙 | 门禁只保留 4 条（运行期自测加 3 trust root），不加运行期清单校验器 | 拒绝：运行期对象清单失去机械守卫，T-151 产出的清单可能漂移而不被发现，运行期判定的对象基础不再受保护 |
| 丙 | 第 5 条保留 `scripts/check_state.py` 而非运行期清单校验器，以承接发布一致性 | 取舍：check_state 内部复跑三表对照与术语使用核查（两者均转维护期），且状态台账对账属治理；保留须先解耦其内部调用，执行批成本更高。发布一致性改由发布引导提交单独承接更清晰 |
| 丁 | 不缩减，维持 30 / 21 / 29 | 拒绝：与 T-153 治理降级目标相悖，门禁面积过大，治理检查持续阻断与运行期无关的提交 |

推荐甲一。理由：甲一把发布门禁限定在「运行期判定正确性 + 钉扎 trust root + 宪法入库禁令」，与 7.7 例外及第 5 条保护清单一致；check_no_raw_material 作为宪法第 13 条执行体不被降级，check_runtime_objects 仍钉扎并以补偿三件兜底；5 条门禁均为现有钩子命令，无需新增接线，执行批成本低于 0167 原甲案。治理检查转维护期不是删除，文件与命令保留，可人工或定期运行，符合 T-153「降为维护期」而非「撤除」的口径。甲二仅在人类责任方按第 5 条显式接受降低后方可采。

## 结果

### 正面

- 发布门禁从 29 条收敛到 5 条，提交阻断面积大幅缩小，运行期无关的治理漂移不再阻断每次提交。
- 运行期判定正确性（运行期自测）、钉扎账目完整性（3 trust root）、宪法入库禁令（check_no_raw_material）三类机械守卫在门禁保留（甲一）；运行期清单完整性改由钉扎 ＋ 维护期定期运行承接（check_runtime_objects 仍钉扎，补偿三件见汇总）。
- 两个 pins 缩减到运行期相关对象与宪法执行体（checker-pins 12 ＝ 11 运行期相关 ＋ check_no_raw_material），钉扎面与运行期判定及宪法禁令对齐，复核资源集中到真正影响判定与受保护的对象。
- 治理检查转维护期人工或定期运行，符合 T-153 治理降级口径，文件与命令不删除。

### 负面

- 治理漂移（锚点、三表对照、覆盖闸门、术语使用、条款依据、依赖钉扎、本体、状态台账）不再在提交时机械捕获，须靠维护期人工或定期运行兜底，存在被遗忘的风险。
- `scripts/check_state.py` 移出后，manifest 与 tag 的发布一致性按「发布一致性承接（D5）」小节承接（release-bootstrap 通道 ＋ check_state.py rc=0 证据 ＋ 固定粘贴位置），否则发布点一致性失去机械守卫。
- spec-pins 缩减后，GRAMMAR、A.1、A.2、AGENTS 3.5 与 1bis 等立法与治理区段不再受指纹保护，漂移风险上升；这是治理降级的显式代价，须由维护期核查与 ADR 通道兜底。
- （甲二）运行期清单校验器当前不在钩子，若采甲二须新增接线并取复核，增加一次钉扎面改动；甲一不新增接线（check_runtime_objects 转维护期）。
- （甲一新增）`scripts/check_runtime_objects.py` 转维护期后，运行期对象清单的漂移不再在提交时机械捕获；补偿是它仍受钉扎（在 11 个运行期相关保留对象内）、且在维护期清单中定期运行 `--check`，runtime/ 事实源变更后必须手工重跑 `--check`（补偿三件见汇总）。

### 需要跟进的事项

登记到 T-153（保持 in-progress），采纳后另开「执行批 + 非同源复核 + 收尾批」两拍：

1. `scripts/checker-pins.json` 缩减到 12 个受钉对象（11 个运行期相关［含 trust root 与 check_runtime_objects］＋宪法执行体 check_no_raw_material），`scripts/spec-pins.json` 缩减到 3 个运行期 schema 区段；两者均涉钉扎面，须执行批加非同源复核加收尾批。
2. `.githooks/pre-commit` 命令压到 5 条（甲一候选集，均为现有命令，无需新增接线）；check_runtime_objects 转维护期（仍钉扎），其 `--check` 列入维护期定期运行；该文件受钉扎，须复核。
3. `AGENTS.md` 3.5 与 7bis 同步缩减后的门禁口径与 trust root 定义；`scripts/check_state.py` 同步（移出后的发布一致性按「发布一致性承接（D5）」承接、内部复跑调用解耦）。
4. 发布一致性（manifest 与 tag）承接：按「发布一致性承接（D5）」小节执行——release-bootstrap 通道、check_state.py rc=0 证据固定粘贴 CHANGELOG 发布条目「发布证据」行、无证据不得打 tag；不得静默丢失。
5. 维护期治理核查清单与运行频率：把转维护期的 18 个检查器（甲一）与 18 个区段登记为人工或定期运行项，明确责任方与周期，避免被遗忘；check_runtime_objects 的 `--check` 须定期运行，runtime/ 事实源变更后手工重跑。
6. `scripts/no-review-declarations.json` 与 `knowledge/glossary-usage.json` 随执行批同步；台账键集合不变量须与两 pins 缩减同批保持一致。

与既有工作项的关系：T-149（钉扎体系甲方案整改的复核债，open）名下对象正是本 ADR 落地批要改动的 `scripts/check_checker_pins.py`、`scripts/check_spec_pins.py`、`scripts/check_state.py` 等受钉对象；落地批须按 3.5.3 走执行加非同源复核加收尾，清偿而非新增绕过，不得借缩减之名豁免 T-149 的复核要求。T-159（钉扎面到期判据未实现，open）拟在 `scripts/check_state.py` 或新增独立检查器实现 due 到期阻断；本 ADR 把 check_state 转维护期并解耦其内部复跑调用，T-159 的实现位置与到期阻断的承接须与缩减后的门禁口径协调——若 check_state 移出发布门禁，到期判定须明确由独立检查器承接或转维护期，不得静默丢失。

## 发布一致性承接（D5）

`scripts/check_state.py` 按表一转维护期（移出发布门禁），但 D5 的 manifest 与 tag 发布一致性不得静默丢失。本节把 0167 的「须另行承接」落成可核对的动作。check_state.py 转维护期不等于发布时不运行——每次发布引导提交必须运行它并取得 rc=0 证据。

1. **通道**：v0.9.0 打标提交走 release-bootstrap 通道（`AGENTS.md` 3.5 与 3.5.1，L96–113，行号 as-of 批次 0168）。发布引导提交以 `git commit --no-verify` 提交，附固定 trailer：`Hook-Bypass: release-bootstrap`、`Hook-Bypass-Reason:`、`Hook-Bypass-Verified:`（值为 tag 名与全部检查器复跑结果）；随后立即打 annotated tag 并复跑全部检查器。除该通道与 3.5.3 钉扎面未复核例外外，其他提交不得 `--no-verify`。

2. **证据命令与粘贴位置（二选一并固定）**：该发布提交必须附 `python3 scripts/check_state.py` 的 rc=0 输出。粘贴位置**固定为 `CHANGELOG.md` 的 v0.9.0 发布批次条目新增「发布证据」行**，格式形如 `- **发布证据**：python3 scripts/check_state.py rc=0（输出摘录：发布一致性 manifest …）`。不选 STATE.md 发布记录：`STATE.md` 是文件状态台账，明写「本台账不记录历史批次」，承载发布证据与其用途冲突。trailer `Hook-Bypass-Verified` 同时承载 tag 名与全部检查器（含 check_state.py）复跑 rc=0 结果，作为权威留痕（`AGENTS.md` 3.5.1：trailer 是权威留痕，CHANGELOG 供人阅读，检查器不解析 CHANGELOG）。

3. **无证据不得打 tag；执行者与核对位置逐项写明**：
   - 执行者：人类责任方（或其授权的执行批）；执行方不得自行打标或宣告发布。
   - 核对位置一（trailer，权威留痕）：发布提交信息的 `Hook-Bypass-Verified` 行须含 v0.9.0 tag 名与全部检查器（含 check_state.py）复跑 rc=0 结果；由 `scripts/check_state.py` 机械核查（trailer 核对逻辑 L145 起，as-of 0168）。
   - 核对位置二（CHANGELOG，供人阅读）：`CHANGELOG.md` v0.9.0 发布条目「发布证据」行须含 `python3 scripts/check_state.py` rc=0 输出。
   - 核对位置三（manifest/tag 一致性）：`manifest.json` 的 package_version、release_tag 与最新 annotated tag 一致，由 `scripts/check_state.py` 的 manifest/tag 核对函数承接（L192–242，输出「发布一致性：manifest …」见 L359，as-of 0168）。
   - 门槛：check_state.py 的 manifest/tag 全量一致性须在打 annotated tag 后复跑取得 rc=0，该 rc=0 是 tag 生效的前提。**无 check_state.py rc=0 证据，不得保留或推送 tag、不得宣告发布完成**；复跑非零须撤销 tag 并整改，不得静默发布。

4. **另建检查器须另开 ADR**：若后续要把发布一致性从 check_state.py 拆出、另建独立发布检查器，须另开 ADR 裁定，不得以「以后再说」代替本节的承接动作。本节是 check_state.py 移出发布门禁后 D5 的最低承接，独立检查器是其可选升级而非前提。

## 本批不做的事

- 不改任何 pins（`scripts/checker-pins.json`、`scripts/spec-pins.json`）、钩子（`.githooks/pre-commit`）、检查器、`scripts/check_state.py`、`scripts/`、`contracts/`、`validation/`、`runtime/` 一字。
- 不删文件、不删检查器；不改 `GAP_LEDGER.md` 一字，不改 8 条 open 缺口的运行期/非运行期分组。
- 批次 0167/0168 未标 accepted；本 ADR 于批次 0169 由人类责任方接受（甲一）。接受不改任何 pins、钩子或检查器。
- 不补状态台账行（新 ADR 文件由 adr/ 目录默认值覆盖，状态台账对账不读文件内部状态标记）。
- 不改术语表生成块（本 ADR 与追记不引入新的术语使用位置）。
- 不关闭任何缺口，不改缺口状态、等级、处置出口；不虚构运行期清单（以批次 0164 清单为权威来源）。

## 效力声明

1. 本 ADR 于 2026-11-23 由人类责任方接受（甲一），状态 accepted；接受依据是批次 0168 修订后的盘点与甲一/甲二对比。实施须另开执行批，接受本身不产生任何文件改动。
2. 本批（0167）仅登记 ADR 与只读盘点，未实施任何缩减，未改任何钉扎面；三张盘点表为只读取证，判定依据均可按文件与调用链核对。
3. 缩减与门禁收敛的实施须另开执行批，按 3.5.3 走「执行批 + 非同源复核 + 收尾批」，不得一批了结。

## 修订记录

- 0168（2026-11-23）：补「宪法边界」小节，纠正 `check_no_raw_material.py` 的归类；候选集改为甲一（推荐）/甲二（备选）；新增「发布一致性承接（D5）」；状态仍为 proposed。
- 0169（2026-11-23）：状态 proposed → accepted；决策者记为人类责任方（用户）；接受甲一（12/3/5）。
- 0186（2026-12-11）：T-129 撤除 release-bootstrap 通道——D5 第 1 项的 `--no-verify` 与 `Hook-Bypass-Verified` 由 `Release-Target` + `.githooks/commit-msg` + `.githooks/pre-push` 取代；D5 第 2 项的 `check_state.py` rc=0 证据与 CHANGELOG「发布证据」粘贴位置不变。
