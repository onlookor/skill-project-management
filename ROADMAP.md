# 路线图

**性质**：调度层的计划与验收文档。它只回答四个问题：**先做什么、做到什么算完成、哪些可以并行、何时发布**。

**边界**：

- 不定义任何规则内容，不改变 `CHARTER.md`、`CONSTITUTION.md`、`GRAMMAR.md`、`SOURCE_LEDGER.md` 的语义。
- 不登记单点工作项的状态——那是 `TODO.md` 的职责。
- 不登记文件当前状态——那是 `STATE.md` 的职责。
- 不登记已发生的变更——那是 `CHANGELOG.md` 的职责。
- 不记录现状诊断与决策理由——那是 ADR-0011 的职责。

**当前基线**：`v1.0.0`（2026-12-26，已推送 origin）。

## 1. 目标与完成判据

| 编号 | 目标 | 完成判据（可验证） |
|---|---|---|
| D1 | 检查可执行 | 至少 5 个 `check_id` 有可运行实现，输出 `pass` / `fail` / `cannot_evaluate`，附输入快照标识与 `rule_status`；同一输入重复运行结论一致 |
| D2 | 反例可判 | 每个 `active` 或 `block` 的 `check_id` 至少有 1 个应通过用例与 1 个应失败用例；用例矩阵按预期 100% 命中 |
| D3 | 来源可追溯 | `SOURCE_LEDGER.md` 每个 active 条目的 `compilation_landing` 均为 `CONSTITUTION.md` 2.6 条第 2 项定义的真实落点（`rule:` / `knowledge:` / `method:` / `check:`），或为 2.6 条第 3 项允许的 `pending:<TODO 编号>`；后者须同时满足四条：① `TODO.md` 存在未关闭的对应项；② 写明解锁条件；③ 该条未被任何 `grounding_ref` 引用；④ 每个发布点复审一次并更新复审结论。不满足上述依据的 `pending` 记为悬空，判 `fail`。复审记录的载体与签署角色见 `adr/0037`（accepted）：`SOURCE_LEDGER.md` 每条来源的 `review` 字段，`signer_role` 仅限人类责任方。 |
| D4 | 调度一致 | `ROADMAP.md`、`TODO.md`、`STATE.md`、`CHANGELOG.md` 的权威划分写入 `AGENTS.md`；提交前门禁 5 条通过（`test_pm_runtime.py`、`check_no_raw_material.py`、`check_checker_pins.py`、`check_spec_pins.py`、`check_ledger_invariant.py`；清单以 `.githooks/pre-commit` 为准）；`manifest.json` 与最新 annotated tag 一致 |
| D5 | 可发布 | 打出至少一个发布点，其提交同时满足：全部检查器通过、`CHANGELOG.md` 有对应批次、`manifest.json` 与 tag 一致 |
| D6 | 技能自足运行 | 技能使 **26%** 的能力完全脱离模型（机械可算，模型不参与也不影响结论）、使 **43%** 的能力降为“受约束填槽”（骨架与校验由技能给，模型只填值）、使 **31%** 的判断显式外置并留痕（含 4 项 M+J+H、6 项 M+H、3 项 J+H）。**出口待定**：验收要件已裁定（基准模型、任务集、阈值、可配置性见下），但基准尚未跑出结果，D6 记为“未验收” |

**D6 的说明**：

- **原话与改写的关系（裁定 7.1）**：用户原话意图是“agent 挂上本技能即可完成各类项目管理任务，而不依赖背后超大规模参数模型”。42 项原子能力分档统计后，原话对 26% 的能力成立、对 43% 部分成立、对 31% 不适用，故目标陈述改写为分档口径（26% / 43% / 31%），这是**按能力归属分档**，不弱化为“降低依赖”，也不扩大到“全部能力可脱离模型”。
- 相对 D1–D5 的关系：D1–D5 验证的是**技能产物的内部一致性**（可执行、可判、可追溯、调度一致、可发布）；D6 验证的是**能力归属**——这些能力是否由技能承担，而不是由模型规模补足。D6 是 D1–D5 的上位意图，但**不由 D1–D5 的通过率代替**：现有检查器全部通过只说明产物自洽，不说明任务可被小模型完成。

**D6 验收要件（已裁定，7.2–7.5；并含“技能可配置”要求）**：

1. **基准模型**：必须写成三要素——**模型族 + 量化位宽 + 上下文长度**；弱档与对照档各一组，同族不同规模。**每次大版本重测一次**，模型档位变更须记 CHANGELOG，不得用旧结果宣称新档位达标。
2. **任务集**：来源定为**公开案例改造**；**真实 ≥20 题、合成 ≤10 题**（合计 ≥30 题）。题目与改造记录一并留档，不得只留汇总分数。
3. **阈值（配置项，不是技能常量）**：机械项 ≥90%、人评项 ≥70%、控制臂差值 ≥20 个百分点是**本次验收配置的取值**，不是内置默认值；须写入验收配置快照并随任务集记录。更换取值需另行裁定并记 CHANGELOG。**必须同时报错题清单**（题号、失败项、失败原因），不得只报通过率。未配置阈值即 `cannot_evaluate`。
4. **运行期形态（7.5）**：纳入**最小执行器**——6 个算子解释器 `fill_schema` / `compute` / `lookup` / `check` / `human_approve` / `render`。两条边界：**任务卡、工序卡、工件契约用 JSON，不用 YAML**；最小形态只验收**过程正确性**（工序可执行、可机械核对），**不含模型自动填槽闭环**。
5. **技能可配置（新增，元规则见 `AGENTS.md` 1bis）**：技能应用到不同项目时必须可配置——偏差按科目分档、状态采样按里程碑计划进度周期的分数（如 1/2、1/3、1/5）或按自然日/周/月/小时、阈值与科目表等，**均由项目在挂载时约定**，属运行契约层。验收时：**配置随任务集记录，双臂锁同一配置快照**；报告须带配置快照指纹；**跨配置不得比较**；未配置的参数对应检查返回 `cannot_evaluate`，不得回落为通过。

**D6 相关的既有资产处置（已裁定，7.6–7.7）**：

- **本体休眠（7.6）**：309 条定义、92 类、24 条 SHACL 按裁定休眠，文件状态以 `STATE.md` 为唯一落点（依据 T-152）——**不删**，保留可重新接上的开关（`validate_ontology.py` 与 fixtures 保留）。休眠期间**不再计为运行期收益**，也不得用于论证 D6 达标。
- **维保降级（7.7）**：缺口台账与全量钉扎降为**维护期**，不挂在运行期发布路径上。**明文例外：凡影响运行期判定结果的缺口不得降级**——此类缺口必须按原等级裁定，不得以“维护期”名义冻结或降级。缺口台账已按 ADR-0028 冻结（检查器移出 pre-commit 与 `check_state.py`，台账转只读），「到期未裁定即阻断」的效力**只对档案层缺口**适用；影响运行期判定结果的缺口转 `v0.9.0` 发布门槛清单，仍按原等级裁定并保留阻断效力。
- **范围边界（7.8）**：只做**通用项目管理工件**；**领域判断、法律效力、多人协作执行**明确不做。任务集与阈值只在这个边界内解释。

- **目标确定出口后，会直接影响以下既有里程碑，需人类责任方在裁定出口时一并处置**：
  - **M3 本体定义**：309 条自写定义（124 工件 + 185 工具与技术，T-126）目前按“人可读、可核对”标准撰写；7.6 已裁定休眠，M3 不再按原出口投入，仅在复活时重估定义粒度与术语闭合度。
  - **M4 来源收口**：来源落点与 `grounding_ref` 的粒度决定模型能否在少量上下文内定位依据；若出口限定上下文预算（7.2 的上下文长度即该预算），需重新评估落点切分。
  - **M3/M4 的内容工作**（T-138 试点、T-139 字段语义统一）：试点产物的“可被模型直接执行”程度需按出口重判。
  - **技能运行期形态**：当前技能以 Markdown 规则 + 检查器脚本交付；7.5 裁定纳入最小执行器后，需新增运行期契约（任务卡/工序卡/工件契约）与 `pm_check` 入口。
- **本目标属目标层，不写入 `CONSTITUTION.md` 约束层**：`CONSTITUTION.md` 登记的是对产物的禁令与准入（原始资料、访问分区、本体谓词等），D6 是对技能能力边界的期望，不产生可机械判定的约束；在出口未定前写成条款会制造无法评估的强制项。出口确定后若产生约束，再按 `AGENTS.md` 的规则变更流程补条款。

**发布口径（裁定 7.9）**：下一发布点为 `v0.9.0`，门槛为：无 `pending_reanchor` 规则；无悬空来源落点（判据同 D3）；D2 的用例矩阵覆盖全部 17 个 `check_id`；治理四文档口径一致；D6 状态明示为“未验收”。

`v1.0.0` 在 `v0.9.0` 门槛之上**保留并必须满足 D6 验收要求**（分档口径、基准模型三要素、任务集、阈值、错题清单）。**1.0 的含义是“证明过了”**：发布说明里的文字不能替代测量结果；D6 未验收时不得打 `v1.0.0`。

**v0.9.0 运行期缺口发布门槛（ADR-0028 决定二定稿，T-153）**

**门槛含义**：

- 打 annotated tag `v0.9.0` 前，下表 5 条缺口必须全部 `closed`；任一未关闭即不得打标。
- 本清单是 ADR-0028 对「冻结后到期判据停止」的承接，**替代**按里程碑的机械到期；「到期未裁定即阻断」不再按里程碑适用于这 5 条。
- 不得以「维护期」名义降级或关闭这 5 条（7.7 硬约束）；变更清单只能由人类责任方另开 ADR。
- 关闭依据仍按 `spec/GAP_LEDGER_MECHANISM.md` §3.6.6：**仓库外**非同源复核产物（路径 + sha256 + 基线 + 区段 + 结论）或人工签收；同源重跑不构成关闭证据。

**发布门槛表（5 条）**：

| 编号 | 等级 | 所涉运行期对象（清单 id） | 现状 | 处置出口 | 关闭所需证据 | 裁定人 |
|---|---|---|---|---|---|---|
| G-023 | L2 | 工件 `status-snapshot`、`evm-record`；检查 `status.*` / `evm.*`（含 `status.currency_match`、`evm.currency_match`）与 `budget.currency_match`；配置 `CFG-09`；追加 `budget.total_conserved` | `closed`（2026-12-10）：四条原判据 + 第 5 条币种前置判据均已实现；`budget.total_conserved` 在比较 EVM `bac` 前先做八步币种前置（缺配置/缺币种/跨币种/与 CFG-09 不一致 → `cannot_evaluate`；不在 `CFG-16.currencies` → `violation`），不引入汇率；第五十七轮非同源复核两对象均认可（0 阻断、0 需修、2 提示） | `check-change`（已实施） | 币种字段进入 `status-snapshot` / `evm-record`，且 `CFG-09` 被这两类工件的检查消费；schema 属钉扎面，改动须另走复核；仓库外非同源复核产物或人工签收（§3.6.6）；5) `budget.total_conserved` 在比较 EVM `bac` 前须做币种前置：任一工件缺 `currency`、币种不在 `CFG-16.currencies`、或与 `CFG-09` 不一致、或两工件币种不同，均不得给出数值比较结论（R1：跨币种一律 `cannot_evaluate`），并附该修复的仓库外非同源复核产物；修复复核：仓库外非同源复核产物 /home/wgz/projects/skills/2026-12-10/review-r57/REPORT_3f37777_pmcaps.md（sha256 2a11fa11538319e0b01f0c82278fab52e364aebf8b9721cb8152a183e75a0540）与 REPORT_3f37777_testpmruntime.md（sha256 b7929dd87106f372bb1c86af98d06ee600b4b362847d052c67ed4ed8fb26ff06），复核基线 3f37777，区段 scripts/pm_caps.py、scripts/test_pm_runtime.py，结论「认可」 | 人类责任方批准关闭，执行方取证（2026-12-10 裁定方案 A；第五十七轮复核认可后关闭） |
| G-024 | L2 | 工件 `dependency-graph`；检查 `schedule.critical_path` | `closed`（2026-12-10）：契约不再写死上限，阈值改由 `CFG-17 duration_limit_days` 在运行时比较（契约 0129、运行时 0130、修订 0132） | `check-change`（已实施） | 仓库外非同源复核产物 `/home/wgz/projects/skills/2026-12-10/review-g024/REPORT_2369d5.md`，sha256 `dca17b166ced50a2807e2fbb38464d748d7b021c319abcf0fdcfe819d2c65ea6`，复核基线 `2369d59`，区段 `runtime/artifacts/dependency-graph.schema.json`，结论「认可」 | 人类责任方（2026-12-10 确认维持下沉） |
| G-027 | L2 | 配置 `CFG-03`；检查 `deviation.thresholds_configured`、`deviation.dimensions`、`deviation.custom_metric`；方法 `deviation.map` | `closed`（2026-12-10）：deviation-report 契约绑定 `deviation.thresholds_configured` / `deviation.dimensions` / `deviation.custom_metric` / `deviation.band_consistent`，任务卡 `D6-PUB-23` 与实现一致；第五十六轮非同源复核认可（0 阻断、0 需修、1 提示） | `check-change`（已实施） | 外部复核：/home/wgz/projects/skills/2026-12-10/review-r56/REPORT_addb1fc_g027.md；sha256：b68136e4a49e2d8c9824e07bb2d5c0bbf07f4d3b54cd9e393d2d2b8232638af1；基线：addb1fc；区段：runtime/artifacts/deviation-report.schema.json；结论：认可 | 人类责任方（2026-12-10 批准关闭） |
| G-028 | L3 | 配置 `CFG-14`；检查 `risk.scale_in_range`、`risk.band_consistent`；方法 `risk.ranking` | `closed`（2026-12-10）：补题 `D6-PUB-24` + band 标签仅展示；第五十六轮非同源复核认可（0 阻断、0 需修、2 提示） | `check-change`（已实施） | 外部复核：/home/wgz/projects/skills/2026-12-10/review-r56/REPORT_addb1fc_g028.md；sha256：c8cdc795591f518401ab29cb24046ff252c06b2544ead753cc4a1e8cc1f21ce7；基线：addb1fc；区段：runtime/artifacts/risk-register.schema.json；结论：认可 | 人类责任方（2026-12-10 批准关闭） |
| G-029 | L2 | 工件 `dependency-graph`；检查 `dep.wbs_mapping`、`schedule.critical_path` | `closed`（2026-12-10）：契约保持 `wbs_node_ids` / `lag` 可选（0129），严格度交 `CFG-19`（默认 `strict`：缺字段入口拒绝 2；`lenient`：判 `cannot_evaluate` 3），运行时实现见 0130/0132 | `check-change`（已实施） | 仓库外非同源复核产物 `/home/wgz/projects/skills/2026-12-10/review-g029/REPORT_2369d5.md`，sha256 `fd6c834edd954d1bd5ab6c7af77eca2dd887c689690fd8e6e6939972b2c0e3cc`（整文件；同目录侧车 `REPORT_2369d5.md.sha256` 同值），复核基线 `2369d59`，区段 `runtime/artifacts/dependency-graph.schema.json`、`contracts/schema/runtime-config.schema.json`、`scripts/pm_check.py`、`runtime/demo/config.lock.json`，结论「认可」 | 人类责任方（2026-11-18 裁定 R4；2026-12-10 复核认可） |

**非门槛表（3 条）**：

| 编号 | 等级 | 涉及对象 | 为何不进门槛 | 处置 | 裁定人 |
|---|---|---|---|---|---|
| G-017 | L2 | `scripts/check_three_table.py`（不在运行期清单） | 检查器能力边界：三表检查器不做全文语义等价，不改变运行期判定输出 | 维护期待办，等级保持 L2 | 架构负责人 |
| G-025 | L3 | `risk-register`、`risk.*`（**在清单内**） | 对象在清单内不等于缺口涉运行期判定；判定结果为不涉运行期，属已接受的表示层限制。台账原句：「登记即可，不扩枚举——扩展会改动受钉扎 schema 并影响既有正负例。后续题目按现有五类就近归类，并在案例台账注明改写方式。」 | `accepted` 候选，等级保持 L3 | 架构负责人 |
| G-026 | L3 | 32 题模型臂（S0/S1）、`validation/d6/acceptance.json`（不在运行期清单） | 本地权重口径已移出主档位、由 T-179 独立承接，不阻断编译主流程与最终发布 | `accepted` 候选，等级保持 L3 | 验收负责人 |

**与既有口径的衔接**：

- 发布口径 7.9 的五项条件**继续有效**，本清单为**追加**条件，不替代。
- 冻结依据：`adr/0028-gap-ledger-freeze-and-runtime-exception.md` 与 `runtime/runtime-objects.json`。
- 清单定稿依据：批次 0164 的清单（`runtime/runtime-objects.json`，sha256 `5a9191a38f7efc66ef06e5eb3ad3906132d852a83cd8a3f2910c6b1afaf5aa38`）+ 批次 0165 的复核（产物 /home/wgz/projects/skills/2026-11-23/review-b31/REPORT_eca77cb.md，sha256 `586bdb575c5123f9c77c72e7d4c8ee89eb007473a4c576f68b4bc0d61ca1b64f`，基线 `eca77cb`，结论认可）。
- 本批为纯文档定稿：`GAP_LEDGER.md` 只读未动，8 条 `open` 缺口的状态、等级与处置出口列均未改。
- **台账与本表的状态口径**：`GAP_LEDGER.md` 已按 ADR-0028 冻结为只读，其 `G-0NN` 状态行保留冻结时取值（含 `open`），**不再更新**；缺口的现行状态一律以本表「现状」列为准。G-024 是第一条按此口径关闭的门槛缺口。

## 2. 里程碑

里程碑按依赖排序。每个里程碑的出口条件都必须是可运行的命令、可打开的文件或可核对的计数，不接受“完成编写”一类表述。工作量量级见第 5 节。

### M0 基线与发布卫生

- **目标**：让现有产物不再自相矛盾，并建立第一个可回退的发布点。
- **工作项**：T-111、T-116、T-127、T-128（均已完成）。T-110 已完成（批次 0021：`scripts/check_state.py` 已核对 `manifest.json` 与最新 annotated tag）。
- **出口条件**：
  1. `validation/CHECKLIST.md` 与 `spec/methods/deterministic-checker.md` 中，规则组 B 不再出现 `pending_reanchor`，且与 ADR-0008 的结论一致；规则组 F、G 的 `assumption` 标注按实际状态保留（T-127）。
  2. `validation/CHECKLIST.md` 含 `source_commit` 字段，值等于生成时的提交标识（T-111）。
  3. `python3 scripts/check_state.py`、`python3 scripts/check_ledger_landings.py`、`python3 scripts/check_anchors.py`、`python3 scripts/check_no_raw_material.py` 均为 0（T-110、T-116）。
  4. `manifest.json` 的 `package_version` 与 `release_tag` 和 `git describe --tags --exact-match` 一致（T-110、T-128）。
  5. 存在指向该提交的 annotated tag：M0 初版为 `v0.5.0`（批次 0022），关闭点为 `v0.5.1`（批次 0024）。
- **状态**：已关闭（2026-11-13，批次 0024）。关闭点 `v0.5.1`；`manifest.json` 为 `0.5.1` / `v0.5.1` / `released`，tag 指向关闭提交。
- **关闭证据**：
  - 出口 1–2：规则组 B 三处签注均为 `active`；`validation/CHECKLIST.md` 的 `source_commit = b16e3b8`（批次 0022）。
  - 出口 3–4：四个检查器 0 错误（含 pre-commit 接入后的正例提交）；`manifest 0.5.1 ↔ v0.5.1`。
  - 出口 5：annotated tag `v0.5.1` 指向关闭提交（`git describe --tags --exact-match` 输出 `v0.5.1`）。
- **依赖**：无。**并行**：可与 M3、M4 同时开始，但 M1 要等它的 `source_commit` 口径落地。

### M1 可执行校验器 v0

- **目标**：把“检查清单是规格”推进到“检查可以运行”，并用少量 `check_id` 证明判定逻辑可被程序实现。
- **工作项**：T-011、T-041、T-042、T-100、T-103、T-107、T-081、T-130、T-131。
- **出口条件**：
  1. 新增可执行检查器对不少于 5 个 `check_id` 输出三值结论；`cannot_evaluate` 只由缺失输入触发，不得被当作 `pass`。
  2. 输出包含 `check_id`、`rule_status`、`severity`、输入快照标识与失败位置。
  3. 同一输入快照连续运行两次，结论与证据一致；回放记录的存放位置与比对方法已定义（T-103）。
  4. `ROLE_MINIMAL_COMPLETENESS` 的 warn/block 拆分有 ADR，且用例分别覆盖“问责结构缺失”与“角色合并声明缺失”（T-100）。
  5. 退化路径（`runtime: deterministic-checker/human-fallback`）有运行记录，P1–P6 逐条给出满足或不可满足的结论（T-081）。
  6. `python3 scripts/check_gap_ledger.py` 退出 0：核查矩阵覆盖 17/17 个 `check_id`；L1 级缺口在里程碑推进到 M2 前裁定或显式降级（`AGENTS.md` 3.6）。ADR-0013 已把 L1 缺口全部裁定，M1 出口 6 的缺口侧条件已满足，M1 关闭仍取决于其余出口。
- **依赖**：M0（已关闭 2026-11-13）。**并行**：无（关键路径）。

### M2 表示层收口

- **目标**：把判定层从“一规则一句”的松散表述收口为**可机械对照的表示规范**——正文、判定列、输入 schema 三表同构；子句级覆盖、枚举封闭、量词与跨对象相关性、引用完整性、assumption 时效、路径可达、适用性状态机均有明确载体。
- **输入**：独立复核 T-133 的比对结论、G-001–G-017，以及复核报出的 P1–P8 与九条新问题（G-009–G-017）；全部作为 ADR-0013 修订的裁定输入。
- **工作项**：T-080、T-101、T-133（T-100、T-130、T-131、T-134–T-136 因首轮关闭被推翻而回到 `in-progress`，见 `TODO.md`）。
- **出口条件**：
  1. `python3 scripts/check_three_table.py` 退出 0：覆盖“正文 ↔ 判定列”“判定列 ↔ schema”“正文 ↔ schema”三对关系，子句闭合、枚举封闭、判定列不含叙述性短语、G-B1/G-B2 条件归属正确、原因码与子句映射一致。**该检查器只保证结构与已列举的语义短语规则，不保证全文语义等价**；语义闭合需外部复核，暂不作为本里程碑关闭条件。
  2. 判定列子句覆盖 100%：A.2 每条子句有承接 `check_id` 或标 `not-checked` 并写理由（由出口 1 自动核对）。
  3. 表示规范在 schema 有载体：三态空值、量词、关系路径（含 `steps[].target_id`）、值域封闭（含 `subject_group` 17 项）、全局引用完整性、assumption 时效与批准资格、路径可达、适用性状态机、四值结论均有对应条款（由出口 1 的“判定列 → schema”与“正文 → schema”机械核对）。
  4. 原型对改动后的判定列重跑：`python3 validation/checker-prototype/checker.py` 输出 60/60 样例、17/17 `check_id`，`--null-sweep` 225/225、`--missing-key-sweep` 43/43、`--nested-missing-sweep` 53/53、`--enum-sweep` 4/4 全部 `cannot_evaluate` 且无崩溃，`--aggregation-order` 的 A2/E2 全部排列各收敛为 1 个结论；上述样例与快检在 pre-commit 中执行。
  5. 清单清零：`python3 scripts/check_gap_ledger.py` 退出 0 且 `open=0`（18 条全部 `closed`，每条 `关闭依据` 为 `外部复核：<路径>；sha256：<64hex>`，由复核方下一轮核哈希）。**该出口受阻于外部基础设施，暂不关闭**：本机无法自证复核真实性，`open=0` 只说明台账字段齐备，不代表实质收敛。
  6. 覆盖闸门绿：`python3 scripts/check_coverage_gate.py` 退出 0，A.2 的 41 个子句各有至少 1 个正例与 1 个负例；负例声明单一 `expected_clause`，由生产 `evaluate_trace()` 核对 verdict/reason 与子句归属，样例 reason 必须登记在 A.2 该子句原因码列；入口归一化与无子句的全局枚举样例登记在 `global_normalization` 分区（`expected_clause: null`），不挂子句但必须被消费；每个样例被子句或全局分区之一引用。`scripts/test_coverage_gate.py` 的 N01–N04 全部阻断。
  7. 验证权绑定生效：`check_checker_pins.py`（检查器哈希，含根检查器自身与 `.githooks/pre-commit`）、`check_spec_pins.py`（`GRAMMAR.md` 全文、A.2、A.1、schema §2bis/§3/§4、`coverage.json` 指纹）、验收快照漂移检测。前三项在 pre-commit 中阻断；快照只做漂移检测。
- **残余风险与外部控制**：即便上述出口全部满足，仍有两项风险**无法由本仓库内部机制消除**：(a) 连接收复核结论的转录件也可以伪造——机器只能核对路径与 sha256，不能验证复核是否真实发生；(b) 同一方拥有写权限——检查器、规格、样例、复核记录、`checker-pins.json` 都在同一工作区，同一方可以同改。两项均交由**外部控制**：真 CI 在受保护分支上执行验证、复核方独立持有工具链与提交权限。`checker-pins.json`、复核产物与根检查器本身就是新的信任根，仓库内无法自保。
- **不构成出口的项**：原型 60/60、任一检查器退出 0、同批修改样例后的自证、哈希校验冒充的“版本分离”。
- **状态**：**受阻于外部基础设施，暂不关闭**。停止新增门禁；M2 关闭不再作为当前里程碑的推进条件，改由 ADR-0015 记录止损理由。出口 1–4、6–7 可继续满足，出口 5 的 `open=0` 不构成关闭依据。
- **依赖**：M1。**并行**：无（关键路径）。

### M3 本体定义（已裁定休眠，见 D6 说明 7.6）

- **状态**：已裁定休眠（见 D6 说明 7.6）（决策记录：`adr/0035`，accepted，批次 0196）；文件状态以 `STATE.md` 为唯一落点（依据 T-152），本文件不复写状态值。**不删**，保留可重新接上的开关（`validate_ontology.py` 与 fixtures 保留）；休眠期间不再计入运行期收益，M3 出口不进入 `v0.9.0` 门槛。复活条件见 T-152。
- **目标**：把本体的“结构完整”推进到“定义可用”。
- **工作项**：T-126、T-132。
- **出口条件**：
  1. 124 个工件与 185 个工具与技术中，完成自写定义的数量与显式 `pending` 清单同时给出；`pending` 必须写明原因，不得以原文改写填充。
  2. `python3 scripts/validate_ontology.py --matrix` 通过，24 条形状仍由对应 fixture 判出。
  3. “形状 ↔ 规则文本”的 P1c 对照由 T-125 完成，结论落 ADR；本里程碑只提供形状侧输入。
  4. 本体换版维护程序（触发条件、需重跑的命令、`STATE.md` 的处理方式）在 T-008 的换版结论后写入 `ontology/README.md`。
  5. 无到期未裁定的缺口（`python3 scripts/check_gap_ledger.py` 退出 0）；T-132 的撤除评估完成，临时机制撤除或按台账规则冻结（`AGENTS.md` 3.6.5）。
- **依赖**：出口 3 依赖 M4 的 T-125；出口 4 依赖 T-008。**并行**：T-126 可与 M1、M2、M4 同时进行。

### M4 来源收口

- **目标**：让每个来源条目都有明确状态、核验方式与落点，外部不可得时有规则可依。
- **工作项**：T-001、T-002、T-003、T-004、T-005、T-006、T-007、T-008、T-052、T-094、T-106、T-112、T-115、T-119、T-121、T-123、T-125。
- **出口条件**：
  1. `SOURCE_LEDGER.md` 每个 active 条目都有 `status`、`verification_method`、`allowed_uses`、`compilation_landing`，且落点真实存在。
  2. 无悬空 `pending:T-xxx`（悬空判据同 D3）；确实不可得的条目按 `CONSTITUTION.md` 2.6 条第 3 项标记并写明解锁条件；`T-106` 仅约束 ISO 21502:2020 一类外部来源的长期不可得处置。
  3. G-B1/G-B2、G-F1–G-F4、G-G1–G-G3 的锚定结论落 ADR，`GRAMMAR.md` 的状态注与结论一致。
  4. T-123 有 ADR 结论（修订或不修订 `PMBOK8-2025` 的用途），T-125 的 P1c 对照结论同步落 ADR。；P1c 本体对照随 M3 休眠终止（`adr/0035`，accepted），T-123 结论（`adr/0016`）保留，T-125 据此关闭
  5. T-121 的人工发送结果如实记录；未发送不得记为已发送。
- **依赖**：M0。**并行**：与 M1、M2、M3 并行；T-125 依赖 T-123。

### M5 接口、契约与跨技能

- **目标**：证明槽位定义在真实流动中可用，并给多层合并、PACT 适配一个可复核的结论。
- **工作项**：T-010、T-012、T-013、T-030、T-031、T-104、T-105、T-118。
- **出口条件**：
  1. 一条端到端走查落盘：领域产物 → 槽位 → 检查输出，含输入、契约、检查结果与至少一个失败分支。
  2. 第三个领域样例落盘，且不引入领域词进入 `GRAMMAR.md`。
  3. `contracts/resolver.md` 含参考实现伪代码，覆盖 `null`、必填与冲突三类分支。
  4. T-012、T-013 若因外部条件不满足，状态为 `blocked-external`，并写明解锁条件；不得以“未评估”留在 `open`。
  5. T-118 有结论（升为 `block` 或保持 `advisory`），且 `validation/CHECKLIST.md` 同步。
- **依赖**：M1（检查输出格式）、M4（槽位来源证据）。**并行**：T-010、T-030、T-031 可提前。

### M6 知识层与术语

- **目标**：把方法注册表从骨架推进到可检索、可判定召回率的知识层，并消除术语与 JSONL 的漂移。
- **工作项**：T-020、T-021、T-022、T-023、T-024、T-025、T-026、T-027、T-028、T-029、T-040、T-050、T-060、T-061、T-062、T-063、T-071、T-072、T-090、T-091、T-092、T-093。
- **`v0.9.0` 范围说明**：出口 1 的「8 类方法条目」与出口 4 的「四个方法声明文件」属内容条数要求，自本批起不作为 `v0.9.0` 门槛（依 `adr/0036`，accepted）。上述内容条数已补齐（批次 0333，`adr/0060`），M6 已于批次 0335 关闭（出口证据见本节），出口条件原文不变。
- **出口条件**：
  1. 8 类方法条目入库，每条含检索键、定义与 `grounding_ref`，且来源落点存在。
  2. 检索测试集跑出召回率，阈值写入 `CHARTER.md` 承诺 C1 的“当前状态”（按 ADR）；低于阈值的条目标 `unusable_at_small_scale`。
  3. `GLOSSARY.md` A 类与 `knowledge/anchored-entries.jsonl` 的同步检查 0 错误；T-028、T-029、T-092 的重复登记合并为一次执行。
  4. 两个方法声明文件落盘（CM-SKILL-CARD、CM-HUMAN-CHECK），各逐条论证 P1–P6；CM-PACT、CM-NEURO-SYMB 暂缓登记，候选资格保留（依 `adr/0038`，accepted）；`spec/COMPILATION_METHODS.md` 的登记与声明一致。
  5. T-071、T-072 的一致性检查项可运行，或给出可复核的检查规格并登记未实现原因。
- **状态**：已关闭（2026-12-30，批次 0335；人类责任方 2026-12-30 裁定「关闭 M6」）。出口 1–5 均已满足，关闭证据见下；本次不发布 tag（`v0.8.0` 属发布点，另行裁定），`manifest.json` 保持 `development`。
- **关闭证据**：
  - 出口 1：`knowledge/methods/registry-skeleton.md` 方法条目 22 条，覆盖 8 类（`estimation` 4、`decomposition` 3、`risk` 3、`earned_value` 3、`procurement` 2、`stakeholder` 1、`communication` 1、`quality` 3），另含 `charter` 1、`status` 1；每条含检索键（`category`/`method_name`/`scale_applicability`）、定义（`method_name`/`when_to_use`/`steps`）与 `grounding_ref`（22 条均指向 `SOURCE_LEDGER.md` active 条目：21 条含 `PMBOK8-2025`，`M-PROC-01` 为 `ISO21502-2020`，`M-EV-01` 另含 `GAO-20-195G`、`AACE-RP-82R-13`、`DOE-G-413.3-10A`）；`python3 scripts/check_ledger_landings.py` 输出「13 个条目，12 个 active，0 个错误，1 个警告」（警告为未被引用的 `SPRINGER-PMBOK-2024`）。
  - 出口 2：`CHARTER.md` 承诺 C1 当前状态已写入阈值 0.9、`paraphrase` 档条目级召回（每查询取前 3 候选）、分层口径（`adr/0044-c1-scope-and-stratified-metric.md`）与第 10 套主配置 `--c1-v3` 一次性实测结论（`adr/0057`、`adr/0058`）；`python3 scripts/check_unusable_at_small_scale.py` 退出 0（`标记集合 0 条`）。
  - 出口 3：`check_glossary_usage.py` 退出 0（122 条术语、0 错误）；T-090 的 S1–S5 同步检查 overall=pass、0 错误（2026-12-14 批次 0226 执行记录，`scripts/check_glossary_sync.md` 为规格）；T-028、T-029、T-092 已于批次 0226 合并执行（`adr/0039`）。
  - 出口 4：`spec/methods/skill-card.md`（CM-SKILL-CARD）与 `spec/methods/human-checklist.md`（CM-HUMAN-CHECK）两份声明文件落盘并逐条论证 P1–P6；`python3 scripts/check_method_p6.py` 退出 0（3 份声明文件，27 条判定，PASS 27/FAIL 0）；`python3 scripts/check_method_registry.py` 退出 0（5 个方法，17 条判定，PASS 17/FAIL 0）；CM-PACT、CM-NEURO-SYMB 依 `adr/0038` 暂缓登记（T-062、T-063 `dropped`），`spec/COMPILATION_METHODS.md` 登记与声明一致。
  - 出口 5：T-071、T-072 的一致性检查项可运行（`scripts/check_method_registry.py`、`scripts/check_method_p6.py` 及各自负例 `scripts/test_method_consistency.py`、`scripts/test_method_p6.py`）；T-093 内联定义检查 `scripts/check_inline_terms.py` 退出 0（22 条 B 类术语、通过 20、缺席 2、失败 0）。
- **依赖**：M4（来源）、M1（输出格式）。**并行**：T-060–T-063 可提前；T-020–T-027 可分批。

### M7 治理收口与 v0.9.0

- **目标**：补齐治理记录的缺口，冻结第一个完整版本（`v0.9.0`）；`v1.0.0` 留待 D6 验收通过。
- **工作项**：T-051、T-102、T-117、T-120、T-129、T-150、T-151、T-152、T-153、T-154、T-209。
- **出口条件**：
  1. ADR 记录“被拒绝方案”，至少为 ADR-0001、ADR-0002 补录拒绝理由，并给出 ADR 合格性评审清单。
  2. 引用登记表清空，或每项都有落点与负责人；`SKILL.md` 一类宿主文件不再以“计划”身份悬空。
  3. 历史清理有决策 ADR（即使结论是不重写历史），影响范围与协作者同步方式写明。
  4. T-051 有结论并落 ADR。
  5. 第 1 节的 D1–D5 全部满足；`v0.9.0` 的发布口径写明 D6 状态为“未验收”；打 annotated tag `v0.9.0`，`manifest.json` 同步。；打 tag 前须按 `adr/0037` 完成当场全部 `pending` 来源的复审签署，缺失即 `cannot_evaluate`，不得回落为满足
  6. T-129 撤除 `--no-verify` 通道：提交阶段（`.githooks/commit-msg`）识别 `Release-Target: <tag>` 待发布声明，`.githooks/pre-push` 严格校验 tag 存在、annotated、指向 HEAD；通道已于批次 0186–0188 撤除，豁免 0 次（细则见 `AGENTS.md` 3.5.2）。
  7. D6 的验收要件（T-150）、最小执行器（T-151）、本体休眠（T-152）、维保降级与运行期缺口例外（T-153）均有落盘记录；`v1.0.0` 门槛文本已含 D6 验收（T-154）。`v1.0.0` 本身不在本里程碑出口内，须待 D6 验收通过。；对 T-150 的「有落盘记录」采弱读法（人类责任方 2026-12-13）：进展与状态记录落盘、发布说明明示「D6 未验收」即满足，双臂实测留 `v1.0.0`
- **依赖**：M2 的机械交付物（出口 1–4、6–7：三表对照、子句覆盖、schema 载体、原型样例全绿、覆盖闸门、验证权绑定），**不依赖 M2 关闭**；M2 出口 5（台账 `open=0` 与外部复核真实性）已按 ADR-0015 止损、受阻于仓库外基础设施，不作为 M7 前置，其残余缺口按 T-153 的“运行期缺口不得降级”例外处置。另需 M4 的出口；M6 仅需其机械交付物（方法注册表结构、`method_id` 命名与登记规则、声明文件模板），内容条数不作前置（依 `adr/0036`，accepted）。**并行**：无（收口）。

## 3. 关键路径与并行

```
M0 ─→ M1 ─→ M2 ──────────────→ M7 ─→ v0.9.0 ─→ v1.0.0（须 D6 验收通过）
 │                ↑              ↑
 ├─→ M3（T-126）──┼──────────────┤
 │                │              │
 └─→ M4 ──────────┴─→ M5 ───────┤
        │                       │
        └─→ M6 ─────────────────┘
```

- **图示读法**：M2 已按 ADR-0015 止损、不再关闭；图中 `M2 → M7` 表示 M2 的机械交付物流向 M7，不表示“M2 关闭后才能做 M7”。
- **关键路径**：M0 → M1 →（M2 的机械交付物）→ M7。M2 不再关闭，关键路径按交付物流出计；M2 机械部分或 M7 任一环延迟都直接推迟 `v0.9.0`；`v1.0.0` 另需 D6 验收通过（T-150/T-151 完成并跑出达标结果）。
- **可并行**：M3（T-126）与 M4 可在 M0 之后独立推进；M6 的方法声明（T-060–T-063）可在 M1 完成前开始。
- **汇合点**：M5 需要 M1 的输出格式与 M4 的来源证据；M6 的方法条目需要 M4 的来源；M7 需要 M2 的机械交付物（反例用例矩阵、子句覆盖、三表对照），不需要 M2 关闭。

## 4. 与 T-xxx 的映射

下表覆盖 `TODO.md` 当前全部未完成条目与在 M0 中已完成的发布检查项；每条只归属一个里程碑。已关闭的一般条目保留在 `TODO.md`，不进入本表。

| 里程碑 | 工作项 | 出口关联 |
|---|---|---|
| M0 | T-111、T-116、T-127、T-128（T-110 已完成，批次 0021） | 出口 1–5 |
| M1 | T-011、T-041、T-042、T-100、T-103、T-107、T-081、T-130、T-131 | 出口 1–6 |
| M2 | T-080、T-101、T-133 | 出口 1–5 |
| M3 | T-126、T-132 | 出口 1–5 |
| M4 | T-001、T-002、T-003、T-004、T-005、T-006、T-007、T-008、T-052、T-094、T-106、T-112、T-115、T-119、T-121、T-123、T-125 | 出口 1–5 |
| M5 | T-010、T-012、T-013、T-030、T-031、T-104、T-105、T-118 | 出口 1–5 |
| M6 | T-020、T-021、T-022、T-023、T-024、T-025、T-026、T-027、T-028、T-029、T-040、T-050、T-060、T-061、T-062、T-063、T-071、T-072、T-090、T-091、T-092、T-093 | 出口 1–5 |
| M7 | T-051、T-102、T-117、T-120、T-129、T-150、T-151、T-152、T-153、T-154、T-209 | 出口 1–7 |

`ERRATA.md` 的未决项按以下方式挂钩：E-004 对应 T-100（M1），E-016 与 V-003 对应 T-119（M4），V-004 对应 T-004（M4）。

## 5. 工作量量级

按文件数、条目数与人工判断量给出量级，不给工时。

| 里程碑 | 主要产出 | 规模量级 | 人工判断量 | 外部依赖 |
|---|---|---|---|---|
| M0 | 3 处状态文本、1 个字段、1 次发布 | 小：约 5 个文件改动 | 低 | 无 |
| M1 | 1 个检查器脚本、5 个输入样例、1 条 ADR、1 份回放记录模板 | 中：脚本约 300–500 行 | 中高（判定语义） | 无 |
| M2 | 约 20–25 份用例、1 个矩阵登记 | 中：用例数量主导 | 中 | 无 |
| M3 | 309 条定义 | 大：309 条逐条自写 | 高 | 无 |
| M4 | 约 17 个来源条目字段更新、5–8 份外部核对、2–3 条 ADR | 中：条目多、单条短 | 高（事实核验） | 高：ISO 全文、论文附录、外部通信 |
| M5 | 2 个契约样例、1 份走查、1 节伪代码、1 条决策 | 中 | 中高 | PACT 可用性、第三个领域技能 |
| M6 | 8 个方法条目、11 个术语、4 个方法声明、2 个检查规格 | 大：条目数量主导 | 中高 | 方法来源可用性 |
| M7 | 4 份文档或 ADR、1 次发布 | 小 | 中 | 无 |

## 6. TODO.md 的处置

**建议：保留为执行层逐条台账，不收缩为索引。**

理由：

1. `scripts/check_anchors.py` 以 `TODO.md` 行首的 `| T-xxx |` 解析待办编号。收缩为索引会同时破坏锚点解析与历史编号的可追溯性。
2. 项目纪律要求“不静默删除工作项”。索引化后，条目的状态与证据没有落脚点。
3. 计划层需要的是顺序与验收，不是条目正文；把两者塞进一个文件会让 `TODO.md` 同时承担计划与台账。

**迁移方式**（保持编号与内容，只改组织方式）：

1. 章节从“批次 / ADR 来源”改为“M0–M7”，标题即里程碑名。
2. 每行增加 `里程碑` 列；同一里程碑内按依赖排序，跨里程碑不重复登记。
3. 状态取值统一为 `open` / `in-progress` / `blocked-external` / `done` / `dropped`；关闭项保留行，附证据指针（CHANGELOG 批次、ADR 编号或检查器输出）。
4. `AGENTS.md` 的 3.2 按此口径改写：删除“完成时移出 TODO”，保留“保留编号、标 `done`、附证据”。
5. 需要追踪的条目入口不变：先登记 `TODO.md`，再在 `ROADMAP.md` 的里程碑中引用，不得只在计划里出现；不分配编号的计划级动作按第 8 节处理。
6. 迁移后用 `python3 scripts/check_anchors.py` 验证 `todo:` 引用与编号集合未减少。
7. 迁移本身不改变任何条目的状态，也不删除任何行；`done` 项维持原样。

## 7. 发布与定版

`v0.4.0` 之后的 11 个提交包含：ADR-0005 至 ADR-0011、来源表收缩与重新锚定、原始资料禁令与阻断式检查、全量本体与 SHACL 形状、检查脚本与文档修订。按版本规则判断：

- **不是 patch**：新增了 ADR、规范文件、脚本与本体工件。
- **不是 major**：没有规范条文或契约 schema 的向后不兼容变更。
- **定为 minor**：`v0.5.0`。

发布节奏与里程碑绑定：

| 发布点 | 触发 | 主要内容 |
|---|---|---|
| `v0.5.0` | M0 出口 | 状态签注一致、`source_commit` 落地、发布一致性可核对 |
| `v0.5.1` | M0 关闭 | 开发态豁免、pre-commit 四检查器、M0 收口（patch） |
| `v0.6.0` | M2 的机械交付物（出口 1–4、6–7；不依赖 M2 关闭，与第 2 节 M7 依赖同口径） | 判定层表示收口：三表机械对照、子句覆盖与同源缺口零新增 |
| `v0.7.0` | M4 出口 | 来源收口与本体接地对照结论 |
| `v0.8.0` | M6 出口 | 方法条目、术语同步与召回率阈值 |
| `v0.9.0` | M7 出口 | 全部检查可执行、来源落点无悬空（判据同 D3）、治理口径一致；发布口径写明 D6 为“未验收” |
| `v1.0.0` | D6 验收通过后 | `v0.9.0` 门槛 + D6 验收：分档口径、基准模型三要素、任务集 ≥30 题、阈值达标、错题清单齐备 |

每次发布必须同时满足：提交前门禁 5 条 rc=0（清单以 `.githooks/pre-commit` 为准）、`CHANGELOG.md` 有对应批次、`manifest.json` 的 `package_version` 与 `release_tag` 和 tag 一致（由 `scripts/check_state.py` 核对）。`scripts/check_state.py` 不调用其他检查器；三表对照（`check_three_table.py`）、术语使用位置（`check_glossary_usage.py`）与其余维护期检查器按 `scripts/README.md`「维护期核查清单」的触发条件运行，不计入门禁；缺口台账（`scripts/check_gap_ledger.py`）已按 ADR-0028 冻结，仅作历史核查。

## 8. 本文件的维护

- 维护责任：交付方。里程碑的增删、顺序调整与出口条件变更，记入 `CHANGELOG.md` 批次；里程碑内部的进度更新不记 CHANGELOG，只改 `TODO.md` 的状态。
- 里程碑内允许不分配 T 编号的计划级动作（整理、一次性命令、核对）；需要跨里程碑追踪的动作，必须在越过该里程碑前登记为 `TODO.md` 条目（ADR-0011）。
- 关闭里程碑必须附出口证据：命令与结论、文件路径、计数。没有证据的关闭视为未关闭。
- 不得静默删除里程碑或工作项；不再需要的里程碑标 `dropped` 并写明理由，编号不复用。
- 本文件不承载版本号；发布点以 annotated tag 为准。

## 9. 暂不纳入

- 不新增编译方法，不改任何 `check_id` 的绑定。
- 不修改 `GRAMMAR.md` 的 `grounding_ref`；本体在 T-123 决策前不作为来源。
- 不做历史重写，除非 T-120 的决策 ADR 明确要求。
- 不把 `TODO.md` 拆分为多文件；拆分会让现有锚点解析与编号追溯同时失效。
- 不做**领域判断**（行业法规裁量、专业结论）、不产出**具法律效力**的合同文本、不承担**多人协作的任务分派与进度追踪执行**；范围只限通用项目管理工件（见第 1 节 D6 的范围边界）。
- 不在本文件记录现状诊断；诊断与理由见 ADR-0011。
