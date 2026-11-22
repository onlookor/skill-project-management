## 执行约定

**本文件不构成立法**。它记录的是**每次运行时的操作约定**：怎么找资料、怎么留痕、怎么维护项目自身的文档、怎么分工、怎么不把操作噪声写进项目文件。约定本身不携带规则内容，也不改变 `CHARTER.md`、`CONSTITUTION.md`、`GRAMMAR.md`、`SOURCE_LEDGER.md` 的任何语义。约定可以被调整，不需要 ADR；一旦某条约定被证明具有规范意义，它应当被上收到对应的立法文件，而不是留在这里。

本文件同时是**目录结构的唯一权威**（第 4 条）。`README.md` 中的文件地图只是面向读者的导航指针，与本节冲突时以本节为准。

### 1. 资料获取纪律：本地优先，联网为兜底

编译与使用本技能时，参考资料的获取顺序是**固定**的：

1. **本地资源目录优先**。本技能约定的本地参考资料根目录为 `resources/`（与本技能目录同级或按部署约定挂载）。任何需要查阅来源、核对版本、提取方法元数据的动作，**第一步必须是本地检索**。
2. **本地缺失才联网**。只有在本地资源目录中确认不存在该来源（或存在但版本不足以支撑当前断言）时，才允许联网检索。
3. **联网结果一律留痕**。联网检索必须记录：检索目标、使用的检索入口、命中的权威页面地址、访问日期、核验结论。留痕写入当次运行的临时台账，**不写入任何项目文件**。
4. **联网发现的新来源不自动登记**。若联网检索发现了本地没有、但值得长期使用的来源，正确动作是提出 `SOURCE_LEDGER.md` 的新增提案（走 ADR），而不是当场把它塞进登记表或成文法。
5. **本地有更新版本时使用更新版本**。同一来源的多个本地版本并存时，以版权页/版本声明为准取最新，旧版本在引用时标注为历史版本，不得作为当前断言的唯一依据。

**为什么这些规则写在这里而不写进项目文件**：资料获取是**每次运行的环境事实**，不是技能的规范内容。把它写进 `CONSTITUTION.md` 或 `GRAMMAR.md` 会让“立法文件”混入操作细节，稀释立法文件的权威性，并使立法文件随环境变化而无谓变更。写在这里，它约束的是执行者，不约束技能本身。

### 1bis 可配置优先：先判可配置性，再决定是否请人裁定

**元规则（对所有后续约定与实现生效）**：每当要向用户确认某个选择，**先判断它能否做成技能配置项**；能，就做成配置项，由使用技能的 agent 在挂载时与项目用户约定，而不是让本次执行者替所有项目定死。

顺序固定为三步：

1. **先判可配置性**：这个选择是否随项目而变（偏差按科目分档、状态采样频率与口径、阈值、科目表、日历与工作日定义等）。随项目而变的，一律是配置项。
2. **再决定归属**：配置属**运行契约层**，不是规则正文。项目参数在挂载技能时约定，写入该项目的运行配置，并随任务集与产出工件留痕（同一份工件必须能追溯到生成它的配置快照）。
3. **只有确实不可配置的**才请人裁定：属于技能自身口径、跨项目必须一致、或会改变判定语义的选择。请人裁定时必须写明“为什么不能做成配置”。

配套硬约束：

- **不写死、不设默认值**：偏差阈值、采样频率（如里程碑间 15 个工作日取 1/2、1/3、1/5 的分数采样，或按自然日/周/月/小时）等**不得成为技能常量**，技能也不内置默认值。未约定即“未配置”。
- **未配置即 `cannot_evaluate`**：任何依赖未配置参数的检查，返回 `cannot_evaluate`，**不得回落为通过**，也不得用“常见做法”顶替。
- **跨配置不得比较**：不同配置下的通过率、偏差判定、状态结论互不可比；报告必须带配置快照指纹，缺指纹的结果不得用于验收或对外宣称。
- **边界**：本条只定原则与顺序，具体配置 schema 由运行契约层另行设计；本条不得被用来发明未经约定的字段。

### 2. 检查机械化：谁执行什么

| 动作 | 执行者 | 禁止事项 |
|---|---|---|
| 槽位填充（领域语义的实例化） | 生成模型（含小型本地 LLM） | 不得自行发明槽位名或填充来源未声明的内容 |
| 局部判断（“这条断言与这条规则是否相容”） | 生成模型 | 不得代替确定性校验器宣称“检查通过” |
| 自然语言表述（面向人类层的解释） | 生成模型 | 不得在表述中引入未登记的来源或断言 |
| 规则检查（`validation/CHECKLIST.md` 的逐项执行） | **确定性校验器**（由宿主提供，可以是 Datalog 规则、JSON 条件清单或 PACT 准入规则） | **生成模型不得“读清单逐条核对”后宣称合规** |
| 契约解析（槽位合并、`null` 处理、必填校验） | **宿主运行时** | 生成模型不得参与优先级判断或合并裁决 |
| 批准状态写入、`assumption` 与 `grounded` 的边界裁定 | 人类批准角色 / 运行时机械规则 | 生成模型不得写入批准状态，不得把 `assumption` 表述为事实 |

**统一理由**：凡是“几个 B 的模型无法稳定正确执行、且可以用确定性程序执行”的动作，一律外化。生成模型保留的是它仍然擅长的部分：**局部判断与自然语言表述**。这条分工的理由与 `CONSTITUTION.md` 第 1 条的执行职能定义一致。

### 3. Schedule 纪律：ROADMAP.md、CHANGELOG.md 与 TODO.md

技能项目自身有三个**调度文档**，其存在不构成立法，但其纪律对本仓库的执行者具有约束力。三者分工固定：`ROADMAP.md` 回答“先做什么、做到什么算完”，`CHANGELOG.md` 回答“已经发生了什么”，`TODO.md` 回答“每个单点工作项现在什么状态”。

#### 3.1 CHANGELOG.md —— 变更历史的唯一登记处

- **登记范围**：规范层（`CHARTER.md`、`CONSTITUTION.md`、`GRAMMAR.md`、`SOURCE_LEDGER.md`）的任何实质变更；执行层（`spec/`、`contracts/`、`validation/`）中改变已有规则编译结果的结构性变更；知识层（`knowledge/`）条目的新增、删除或语义变更；`adr/` 中 ADR 的新增与状态迁移。
- **不登记**：错别字修正、排版调整、`README.md` 与 `AGENTS.md` 自身的措辞微调（除非改变其约束范围）。
- **格式**：按批次追加。每批包含：`{批次号, 日期, 涉及文件, 变更摘要, 关联 ADR 编号（若有）}`。
- **纪律**：**禁止改写已登记批次**。发现登记错误时，追加一条更正条目并引用原批次，不改原批次。批次号一经发布永不复用。批次号由发布里程碑统一分配；已占用但未形成条目的编号不复用（批次 0017 为既有先例）。
- **版本载体**：文件不写版本号、不携带版本头；包版本只有一个，以 annotated tag 声明发布点（ADR-0003）。外部引用读根目录 `manifest.json`。
- **与 ADR 的分工**：ADR 记录的是“为什么这样治理”；CHANGELOG 记录的是“什么时候、哪些文件、以什么批次被修改了”。一条实质性变更通常同时产生一条 ADR 和一个 CHANGELOG 批次；CHANGELOG 批次引用 ADR 编号，ADR 不引用 CHANGELOG 批次号（避免双向维护）。

#### 3.2 TODO.md —— 单点工作项台账

- **登记范围**：尚未完成的单点工作项，包括方法注册表种子条目填充、`pending_reanchor` 条目的重新锚定、`spec/` 尚未定稿的章节、样例契约的补充、验证套件的第一轮执行、已识别的缺口与待办。
- **不登记**：顺序、里程碑与出口条件（归 `ROADMAP.md`）；文件当前状态（归 `STATE.md`）；纯想法（想法先进入 `adr/` 的 `proposed` 状态，被接受后才进入 TODO 作为执行项）。已完成的工作不移出，保留行并标 `done`。
- **格式**：每条包含 `{编号, 里程碑, 性质, 治理路径, 前置依赖, 完成状态}`。编号一经分配续用，**不得删除条目、不得重排**；不再需要时标 `dropped` 并附理由。
- **状态取值**：`open` / `in-progress` / `blocked-external` / `done` / `dropped`。`blocked-external` 表示依赖仓库外条件（外部全文、第三方系统、人工发送等），必须在条目中写明解锁条件。该状态仅用于调度，不进入 `CONSTITUTION.md` 第 9 条的状态标记清单。
- **性质分类**：`规范层补丁` / `执行层补丁` / `知识层填充` / `样例与示例` / `验证` / `治理` / `发布`。每类对应的治理路径不同（规范层走 ADR，执行层走结构性变更判定，知识层走来源治理，样例走随样例更新，验证走结果登记，发布走 tag 与 CHANGELOG）。
- **纪律**：每项工作开始时登记状态为 `in-progress`，完成或放弃时更新状态并说明原因。**不得静默删除工作项**。顺序与出口条件以 `ROADMAP.md` 为准；两者冲突时先修 `ROADMAP.md` 的汇总，不改变单点状态。

#### 3.3 调度文档的写入权限

- **CHANGELOG.md**：任何执行者可在完成一次实质性变更后追加批次。追加即生效，不需批准；但如果对应变更本身需要 ADR（`CONSTITUTION.md` 第 4 条），则在 ADR 被 `accepted` 之前，CHANGELOG 批次标记为 `pending-adr`，不得声称变更已生效。
- **TODO.md**：任何执行者可登记工作项与更新状态。**关闭**（标记 `done`）需要附完成证据（对应的 CHANGELOG 批次号、ADR 编号或验证结果指针）。
- **ROADMAP.md**：交付方维护。里程碑的增删与顺序变更追加 CHANGELOG 后生效；里程碑内部的进度更新不记 CHANGELOG；关闭里程碑需附出口证据。

#### 3.4 ROADMAP.md —— 计划与验收的唯一登记处

- **登记范围**：目标与完成判据；里程碑的目标、工作项映射与可验证出口条件；关键路径与并行关系；发布点与定版。
- **不登记**：单点工作项状态（归 `TODO.md`）；文件当前状态（归 `STATE.md`）；已发生的变更（归 `CHANGELOG.md`）；现状诊断与决策理由（归 `adr/`）。
- **格式**：里程碑用 `M0`–`M7` 连续编号；每个里程碑必须写明出口条件，出口条件必须能由命令、文件或计数核对。
- **计划级动作**：里程碑内允许不分配 T 编号的计划级动作（整理、一次性命令、核对）；需要跨里程碑追踪的动作，必须在越过当前里程碑前登记为 `TODO.md` 条目，再在本文件引用。
- **纪律**：里程碑增删与顺序变更记 `CHANGELOG.md`；进度更新不记；关闭里程碑必须附出口证据（命令与结论、文件路径、计数）；不得静默删除里程碑，取消的里程碑标 `dropped` 并写明理由。本文件不承载版本号，发布点以 annotated tag 为准。

#### 3.5 发布态声明与开发态豁免

`manifest.json` 的 `release_state` 是发布闸门的**显式开关**，只允许两个值：

- `released`：最新 annotated tag 必须指向 `HEAD`；领先、落后或分叉均为错误。
- `development`：仍严格校验 tag 是否为 annotated、`release_tag` 与 `package_version` 是否和 tag 一致、tag 是否为 `HEAD` 的祖先；仅当 tag 是 `HEAD` 的祖先时，把“`HEAD` 领先于 tag”降为警告。分叉仍为错误。

纪律：

- **不得自动推断**。缺省（字段缺失）按 `released` 严格处理；非法值按结构错误（退出码 2）处理。不得根据分支名、提交数量或人工口头说明推断状态。
- 状态切换必须写入 `manifest.json` 并随提交生效，不得只改工作区。
- 发布提交的引导顺序固定：tag 只能指向已存在的提交，因此“把 `release_state` 改为 `released` 并递增版本”的提交需以 `git commit --no-verify` 提交，随后立即打 annotated tag 并运行十个检查器。除发布引导提交与 3.5.3 的钉扎面未复核例外外，其他提交不得使用 `--no-verify`。
- 发布点仍只有一个：以 annotated tag 声明（ADR-0003）；`development` 只说明 `HEAD` 领先于最近发布点，不产生第二个发布点。

##### 3.5.1 绕过留痕（硬要求）

`--no-verify` 的合法用途只有两种：发布引导提交（本节）与钉扎面未复核例外（3.5.3）。git 不记录该标志（实测：提交对象只有 `tree` / `parent` / `author` / `committer` / `message`，没有任何钩子旁路标记），因此留痕改为固定 trailer，由 `check_state.py` 机械核查：

```
Hook-Bypass: release-bootstrap | pin-review-debt
Hook-Bypass-Reason: <为什么 pre-commit 无法通过>
Hook-Bypass-Verified: <tag 名；十个检查器的复跑结果>      # 仅 release-bootstrap
Hook-Bypass-Items: <T-xxx[,T-yyy]>                      # 仅 pin-review-debt，必填
```

- `v0.5.2` 及以后的发布提交必须齐备前三项，且 `Hook-Bypass` 的值固定为 `release-bootstrap`；缺失任一项即错误。
- 非发布提交只能携带 `Hook-Bypass: pin-review-debt`，且必须同时给出非空 `Hook-Bypass-Reason:` 与 `Hook-Bypass-Items:`；`Items` 中每个 `T-xxx` 必须在 `TODO.md` 存在且未关闭，否则错误。其他值一律错误。
- `v0.5.1` 及以前为机制引入前的历史发布，不追溯、不回填。
- trailer 是权威留痕；`CHANGELOG.md` 对应批次以 `**钩子绕过**` 字段引用同一提交与 `Items` 编号，供人阅读，检查器不解析 CHANGELOG。

##### 3.5.2 撤除条件（可判定）

通道不能永久存在。目标：发布引导提交本身能通过钩子，取消 `--no-verify`。

- **方向**：发布点校验拆成两段。`check_state.py` 在 pre-commit 识别显式待发布声明——提交信息含 `Release-Target: <tag>`，且 manifest 为 `release_state=released` / `release_tag=<tag>`；目标 tag 尚不存在时只告警，不报错。`.githooks/pre-push` 运行严格检查：tag 必须存在、annotated、指向 `HEAD`，否则阻断推送。
- **关闭时点**：不晚于 `v0.5.2` 的发布提交；若 `v0.5.2` 仍使用 `--no-verify`，通道在该发布后立即冻结，下一次发布前必须先完成撤除。
- **关闭动作**：删除本条 `--no-verify` 例外（3.5 与 7bis 第 5 条）；新增 pre-push 钩子与待发布识别；移除 `Hook-Bypass` trailer 强制（历史提交保留）；`TODO.md` T-129 标 `done` 并记 CHANGELOG。
- **次数上限**：机制生效后最多允许 1 次豁免（即 `v0.5.2`）；第 2 次豁免即违规，必须先完成撤除再发布。

**钉扎面通道的撤除条件**（与发布引导通道各自独立，见 3.5.3）：

- **到期即阻断（未实现，登记为待办 T-159）**：设计意图是——例外登记项在 `scripts/no-review-declarations.json` 的 `due` 字段所声明的里程碑内未补出合格复核，则该里程碑关闭时机制冻结，`check_checker_pins.py` / `check_spec_pins.py` 的 rc 不得再被 `--no-verify` 视为可登记例外。**当前没有任何检查器实现该判据**：两个 pins 检查器只校验 `due` 字段非空，`check_state.py` 不读取登记表，也没有组件知道“当前里程碑”。因此本条现阶段**不构成已生效的阻断**，不得据它宣称“到期即冻结”。机械判据连同实现落在 T-159；实现前的到期判定只能靠人工核对 `TODO.md` 里程碑字段。
- **不得续期**：`due` 只能随“补出复核”一次性地消失，不允许修改 `due` 字段延长；需要延期的，必须由人类责任方另开 ADR 记录理由。
- **关闭动作**：全部登记项补出复核并从登记表中删除后，删除 3.5.3 与 3.5.1 中的 `pin-review-debt` 取值，`check_state.py` 同步移除该通道，`TODO.md` T-149 标 `done` 并记 CHANGELOG。

#### 3.5.3 钉扎面未复核例外（临时通道）

**适用对象**：`scripts/checker-pins.json` 与 `scripts/spec-pins.json` 登记的一切对象——检查器脚本（全仓 `.py` 除 `PY_EXCLUDE`）、`.githooks/pre-commit`，以及 `scripts/spec-pins.json` 登记的全部规格区段（清单与数量以该文件为准）。登记表 `scripts/no-review-declarations.json` 自身**不在内容钉扎面内**（ADR-0026：派生物钉状态，不钉内容），改由 `scripts/check_ledger_invariant.py` 校验键集合不变量。`contracts/schema/` 下新增文件由检查器自动发现并纳入，区段数随 schema 增加而增加，不写死。

**硬规则**：

1. 钉扎面上的改动**没有真复核时，两个 pins 检查器必须 rc≠0**，不得因任何自我声明放行。`--write --basis` 只接受两种输入：五要素齐全的非同源复核记录，或固定字面量 `无复核声明（不构成认可，不放行）`。后者只登记事实，**不放行**。
2. 因此，钉扎面改动未复核时**只能以 `git commit --no-verify` 提交**，并携带 `Hook-Bypass: pin-review-debt`、`Hook-Bypass-Reason:` 与非空 `Hook-Bypass-Items:`（格式见 3.5.1）。
3. 每次 `--no-verify` 必须在 `TODO.md` 新建一条到期项、并在 `scripts/no-review-declarations.json` 对应对象下登记，两处都须含：**改动对象**（`key`）、**缺哪份复核**（`missing_review`）、**到期里程碑**（`due`）、**责任人**（`owner`）。**不得批量豁免**：一个提交豁免多个对象时，每个对象各占一条登记，`Items` 列全部 T 编号；不得用“同批多个对象”折成一条。
4. 登记表由**两个 pins 检查器**（`check_checker_pins.py` 与 `check_spec_pins.py`）各自在加载登记表时机械交叉校验：登记项必须是受保护对象、字段齐全、已存在合格复核却仍登记即报错。另由 `scripts/check_ledger_invariant.py` 校验不变量：台账两组键集合必须恰好等于两个 pins 中仍无复核声明的对象集合（多、少、组别错位都报差集，ADR-0026）。`check_state.py` **不**做这项校验（它只核对提交 trailer 与 `TODO.md` 到期项的存在性）。任一侧校验失败，对应检查器 rc≠0。
5. `--no-verify` 只跳过钩子，不改变 `check_checker_pins.py` / `check_spec_pins.py` 在发布前与每次 pre-commit 复跑中的 rc≠0 事实。**“已提交”不等于“已认可”**：登记项在 `due` 之前未补复核，应冻结本通道——但到期判据本身尚未实现（见 3.5.2 与 T-159），现阶段由人工按 `TODO.md` 核对。

**与既有机制的关系**：不新造豁免登记体系——沿用 3.5.1 的 trailer 留痕与 `TODO.md` 到期项，另加一份数据文件（`scripts/no-review-declarations.json`，不进内容钉扎、按 ADR-0026 校验键集合不变量）承载“哪个对象缺哪份复核”。三者分工：trailer 记录“哪个提交绕过了钩子”，TODO 记录“谁在什么时候补”，登记表记录“哪个对象当前无复核”。

#### 3.6 缺口台账与裁定（临时机制）

**依据**：`adr/0012-gap-ledger-and-adjudication.md`。台账为 `GAP_LEDGER.md`，本条的规则只约束台账的登记、分级、到期与核查，不改变任何规则语义；它本身是临时机制，撤除条件见 3.6.5。

##### 3.6.1 入口：什么必须登记

以下五类情形**任一成立即必须登记**，不得只留在讨论、提交信息或临时台账里。判定标准必须能机械套用：

| 成因 | 机械判据 |
|---|---|
| `undefined-object` | 规则正文或判定列出现的节点类型、关系或字段名，在 `spec/INTERFACE_CONTRACT_SPEC.md` 与附录 A 的“输入”列中均无定义（取两处词表的并集，差集非空即登记） |
| `rule-stricter` | 规则正文按“且 / 或 / 除非 / 附带 / 不得 / 必须”切分后，存在规范性子句在判定列中没有对应谓词或参数 |
| `severity-mismatch` | 附录 A 的 `severity` 与 `validation/CHECKLIST.md` 同行不一致，或同一判定列同时容纳“声明缺失”与“结构缺失”两种应分级不同的失败情形 |
| `representation-defect` | 判定层的表示规范自身有缺陷（路径、枚举、格式、聚合、封闭性），不对应某一条规则的具体条款 |
| `implementation-defect` | 原型或检查器的实现与其声明口径不一致（崩溃、漏检、只做结构不做语义） |

登记字段固定为：`编号 / 状态 / 成因 / 等级 / 影响面 / 是否阻断 / 待裁定方 / 登记里程碑 / 处置出口 / 关联 T / 说明 / 关闭依据`。编号 `G-NNN` 连续分配，不复用；关联的独立工作项保留原 `T-NNN` 编号，不合并。

**机械保证**：台账的核查矩阵必须逐行覆盖附录 A 全部 `check_id`，结论只能是 `consistent` 或缺口编号；任何对 `GRAMMAR.md` 或附录 A 判定列的改动，若未在同一提交更新 `GAP_LEDGER.md`，`scripts/check_gap_ledger.py --staged` 退出 1。人工判断仍负责“子句是否对应”，但“未复核”不再可能静默通过。

##### 3.6.2 分级与停留上限

| 等级 | 含义 | 最长停留 | 默认处置 |
|---|---|---|---|
| L1 | 阻断错判：合法产物被判失败或非法产物被判通过，且阻断工作 | 1 个里程碑 | `check-change` |
| L2 | 漏判：规则正文的条件未进入判定列 | 2 个里程碑 | `check-change` |
| L3 | 语义不可判定：规则引用未定义的判定对象，无法机械判定 | 2 个里程碑 | `doc-only` |

到期里程碑 = 登记里程碑 + 最长停留。**不允许无限挂账**：缺口必须在当前里程碑跨过到期里程碑之前被裁定，或显式降级一次。显式降级＝改写等级并在说明中写“降级理由：”，同时记 `CHANGELOG.md`；每条缺口最多降级一次。

**明文例外（运行期缺口不得降级）**：本机制整体降为维护期（`ROADMAP.md` D6 说明 7.7、`TODO.md` T-153）后，**凡影响运行期判定结果的缺口不得降级、不得冻结、不得以“维护期”或“已随台账降级”为由关闭**——此类缺口必须按原等级裁定并到期。判定标准：该缺口的判定结果会被运行期工件校验（`pm_check` / 任务卡 / 工件契约）引用，或决定某个 `check` 算子返回 `fail` / `cannot_evaluate`。不影响运行期判定的档案层缺口才适用维护期处置。

##### 3.6.3 例行裁定点与到期后果

- **裁定点绑定里程碑**：`GAP_LEDGER.md` 头部必须写 `**当前里程碑**：M#`；推进里程碑时同步更新该字段。
- **到期未裁定**：`python3 scripts/check_gap_ledger.py` 退出 1；`check_state.py` 调用该检查器并把非零结果转为错误，从而阻断发布；pre-commit 同样阻断提交。
- **裁定记录**：处置出口与说明写回台账，`status` 改为 `closed`；关闭证据写入 `CHANGELOG.md`。

##### 3.6.4 处置出口

每条缺口关闭时只能落到以下四种之一，不允许“沉默”：

- `rule-change`：改规则正文，使其与判定列或输入 schema 一致。
- `check-change`：改判定列，使其覆盖规则正文。
- `doc-only`：降为文档约束，并在说明中明确写“不检查”。
- `accepted`：接受现状，说明中必须写“理由：”并附批准依据。

`check_gap_ledger.py` 对上述字段做枚举校验；`accepted` 缺“理由：”、`doc-only` 缺“不检查”、`open` 却填了处置出口均报错退出 1。

##### 3.6.5 机械核查与临时性

- **检查器**：`scripts/check_gap_ledger.py` 统计总数、按级计数、按到期计数，并输出核查矩阵的 `consistent` 比例；到期未裁定或结构非法时退出 1。`--staged` 额外要求规则/判定文件与台账同批暂存。检查器与其余九个脚本共同构成十个提交前检查器。
- **撤除条件**（全部满足）：连续两个发布点 `open=0` 且核查矩阵 17/17 为 `consistent`；第二个发布周期无新增缺口；裁定方完成一次全量“规则正文 ↔ 判定列”对照，确认无 `rule-stricter` 遗留。
- **硬约束**：不晚于 M3 关闭前评估撤除（`TODO.md` T-132）。M3 关闭时仍有 `open` 缺口则机制冻结：新增缺口须经 ADR，所有 `open` 缺口必须在 M4 前裁定。
- **撤除动作**：删除 `GAP_LEDGER.md` 与 `scripts/check_gap_ledger.py`；移除本条、7bis 的钩子项与 `check_state.py` 的调用；T-132 标 `done` 并记 `CHANGELOG.md`。
- **维护期例外**：机制降为维护期后，本条所有“到期未裁定即阻断”的效力**只对档案层缺口**适用；影响运行期判定结果的缺口按 3.6.2 的明文例外，仍必须按原等级裁定，并保留阻断效力。降级与冻结的具体范围由 `TODO.md` T-153 的 ADR 界定，不得以“整体降级”概括处理。

##### 3.6.6 关闭证据的同源性要求（硬要求）

**缺口不得以同源运行结果关闭。** 同源结果包括：自家原型对自家样例通过、自家脚本退出 0、在同一提交内同时修改样例与实现后用修改后的样例自证、以及任何形式的“自查通过”。这些结果只能证明“实现与样例一致”，不能证明“判定列忠实于规则正文”。

**复核结论不得由执行方转录为依据。** `validation/reviews/` 下的文件只是历史转录件，标为“非权威、不构成关闭依据”；把复核结论写成仓库内 Markdown 再引用它关闭缺口，等同于自证。

关闭一条缺口，`关闭依据` 列只能写成外部产物引用：

```
外部复核：<路径>；sha256：<64 位小写十六进制>；基线：<提交号>
```

- `<路径>` 是复核方产物的真实路径（不得是本仓库内的转录件），**必须位于仓库外的持久位置**（如 `/home/<user>/projects/skills/<date>/pm-governance-review/`）。`/tmp` 下的产物随系统清理失效，**不得作为关闭依据**；已登记在 `/tmp` 的依据必须在清理前迁出并重述路径与哈希。
- `sha256` 由执行方记录，复核方下一轮核对；哈希只能证明“文件未被改动”，不能证明复核者身份。迁移到持久位置后必须重新计算并更新登记值（字节级复制时哈希不变，仍应复算确认）。
- `基线` 是复核针对的提交号，便于对照。
- 可选 `；caveat：<残留>` 记录已知但不影响关闭的残留。
- 可选 `；报告章节：<§x（G-xxx）>` 指向报告里支撑该条的具体章节；只写“复核通过”而不指章节视为不合格依据。

`scripts/check_gap_ledger.py` 机械核查：`closed` 缺关闭依据、前缀不是 `外部复核：`、路径不存在、路径不是文件、sha256 不符、缺 sha256 字段，均退出 1。正负例：`python3 scripts/check_gap_ledger.py --self-test` 的 E01–E05（E02 路径不存在、E03 哈希不符、E04 伪造路径指向目录、E05 缺 sha256）。另有 R01–R05 覆盖“需求缺口（RG）与配置改判”表：改判列与剩余缺口列非空、状态合法且**不得为 `closed`**（关闭只能走本条的关闭依据）、`RG→CFG` 引用必须指向配置 schema 中真实存在的键、RG 行引用 `G-NNN` 时必须与缺口主表状态一致。`open` 条目填写关闭依据同样报错。该检查与 3.6.4 的处置出口校验并列，不互相替代。

##### 3.6.7 A.2 改动的非同源签收（硬要求）

**A 表由 A.2 派生后，A.2 的任何改动必须由非同源复核签收。** 原因：改 A.2 再跑 `scripts/check_three_table.py --write` 可以重建出与 A.2 自洽的 A 表，派生一致性检查无法区分“合法规格修订”与“绕过检查”；这一步只能靠评审。它与 3.6.6 是同一把锁：3.6.6 锁缺口关闭证据，本条锁判定条件本身的改动。

- **签收落点**：方法文件 A.2 **区段尾部**（最后一条非空行）的“复核签收”行，格式固定为
  `> 复核签收：外部复核基线 `<7–40 位十六进制>`；<YYYY-MM-DD>；A.2 指纹 `<12 位十六进制>``。
  行内不得含任何自由文本；说明性文字落到 `validation/reviews/` 记录里。不符合该模板的行
  **不参与排除**，按普通正文比较。
- **签收人资格**：复用 3.6.6 的 `非同源复核：<复核者/会话>，<日期>` 语义——签收人未参与本次 A.2 改动的实现。
- **A.2 指纹**：全部子句指纹（见方法文件）按 clause id 排序后的 sha256 前 12 位；由 `scripts/check_three_table.py` 计算。
- **机械阻断**：`scripts/check_three_table.py` 规则 8 比对签收行指纹与当前 A.2 指纹。只改 A.2、不更新签收行 → 退出 1（即使已跑 `--write`）；改 A.2 并更新签收行与指纹 → 通过。`scripts/test_check_table_mutations.py` 的 S01/S02 是固定正负例。
- **边界**：检查器只能验证“签收记录与 A.2 同步”，不能验证签收人是否真的非同源；后者由提交评审与 3.6.6 的关闭证据共同约束。
- **基线例外**：本纪律引入时允许签收行标注“纪律基线（同源修订；非同源复核待提交后执行）”，仅此一次且已用尽；模板签收行不再承载任何标注文字。

##### 3.6.8 验证权绑定（检查器、规格区段、验收快照）

验证链不能自证：检查器、规格与样例都在同一工作区，同一方可以同时改“判定”和“被判定”。本条把可机械化的部分做成显式留痕，把不能机械化的部分写清边界（完整论证见 ADR-0014）。

- **检查器绑定**：`scripts/checker-pins.json` 登记**全仓 `.py`（`git ls-files` 含未跟踪未忽略者，减去 `PY_EXCLUDE`）**的 sha256 与 `basis`，**包含 `check_checker_pins.py` 自身**，并包含 `.githooks/pre-commit` 与 `validation/checker-prototype/checker.py`。例外登记表 `scripts/no-review-declarations.json` 不在内容钉扎面内（ADR-0026），由 `scripts/check_ledger_invariant.py` 校验键集合不变量。不匹配既有 glob 的新 helper 脚本默认受保护（当前 `PY_EXCLUDE` 仅含暂不登记的 `check_ledger_invariant.py`，T-205）。工作区哈希与登记不一致 → `scripts/check_checker_pins.py` 退出 1。改动检查器必须 `--write --basis "<非同源复核记录>"`；`basis` 只接受五要素齐全的复核记录（`非同源复核：`、`复核产物：<仓库外存在的路径>`、`sha256：<64 位小写十六进制>`、`复核基线：<HEAD 的祖先提交>`、唯一精确等值的 `区段：<key>`、行尾结论词），或固定字面量 `无复核声明（不构成认可，不放行）`。后者可写入但**不放行**；其他自由文本一律拒绝（退出 2）。**内容一致性**：除基线须为 HEAD 祖先外，`git show <复核基线>:<对象>` 必须与当前工作区字节一致——基线之后对象被改过，basis 即失效，须重新取证。
- **规格区段绑定**：规格区段以 `scripts/spec-pins.json` 登记为准（区段数量以该文件为准，构成见 3.5.3），本文不另行维护数量：`GRAMMAR.md` 全文、方法文件 A.2、方法文件 A.1 样例区段、`spec/CHECKER_INPUT_SCHEMA.md` **整文件**、**`AGENTS.md` §3.5（发布态声明、3.5.1–3.5.3 绕过规则、撤除条件）**、`contracts/schema/runtime-config.schema.json` 与 `contracts/schema/runtime-config-lock.schema.json` 全文、`validation/checker-prototype/coverage.json` 全文等。schema 不再只钉 §1.11/§2bis/§3/§4，文件末尾追加一行同样命中；`AGENTS.md` §3.5 纳入后，改宽 `--no-verify` 通道与改检查器同等受约束。区段相对 HEAD 有改动时，同一提交必须附合格复核记录（要素同上一款，结论词后只能是行尾或 `；`/`。`，不得跟 `（…）` 补充），否则 `scripts/check_spec_pins.py` 退出 1。**区段级内容一致性**同样适用：按该区段的定位规则从基线版本取出同一区段文本，与当前区段文本比较，不一致即 basis 失效，须重新取证。**改动留痕**：每个登记项持有内容锚 `anchor`，内容变动时 `--write` 只追加 `history`（`section`/`path`/`from`/`to`/`reason`/`at`/`commit`/`summary`，旧指纹永不丢弃；`summary` 写明何时、为何、从什么变成什么）；basis 为无复核字面量时还必须显式给出 `--change-reason`，否则退出 2。检查器核对 `anchor → history[].to → 登记指纹` 首尾相接，无复核声明下的变更以“已变更 N 次”持续报错，使“改动后重冻”与“未改动”可区分。
- **无复核例外的登记**：钉扎面改动缺复核时，`basis` 写无复核字面量，并在 `scripts/no-review-declarations.json` 逐对象登记 `reason` / `missing_review` / `due` / `owner` / `todo`。检查器交叉校验：登记项必须是受保护对象、字段齐全、已存在合格复核却仍登记即报错。该文件本身**不纳入内容钉扎**（ADR-0026：派生物钉状态，不钉内容）——其键集合必须恰等于两个 pins 中仍无复核声明的对象集合，由 `scripts/check_ledger_invariant.py` 校验；改表仍须与对应 pins 改动同批提交。通道规则见 3.5.3。
- **验收快照**：`validation/pinned/checker.py` 是工作区 `validation/checker-prototype/checker.py` 的只读快照；`check_checker_pins.py` 检测两者是否漂移。**这是漂移检测，不是权限分离**：两份文件仍在同一工作区，同一方可以同改；真正的分离需要 CI/受保护分支，本机无 CI 时做不到，ADR-0014 已记录该限制与残余风险。
- **不可机械化部分**：签收人身份、签收人与改动人是否同源、复核记录是否真实执行，机器都无法验证；只能靠 3.6.6/3.6.7 的评审流程与提交评审约束。**残余风险明确外置**：伪造复核记录、同一方持有写权限，均由外部控制（真 CI + 受保护分支 + 复核方独立持有工具链）承接，不以“打不穿”作为关闭条件。
- **正负例**：`scripts/test_checker_pins.py`（CP01–CP21：含无复核字面量、结论词括号补充、无关基线、基线内容已变、新增 helper 未登记、登记表改动不再阻断——台账已移出钉扎面，ADR-0026）与 `scripts/test_spec_pins.py`（每个规格区段至少一条，条数与清单以该文件为准：含自我声明、结论词括号补充、无关基线、基线区段内容已变、schema 末尾追加、登记表冲突、伪签收行、多行签收、签收行内注入叙述、签收行不在区段尾部）固定验证阻断与放行；SP37–SP40 覆盖内容锚与变更历史（未变可刷新、已变无理由拒绝、已变给理由追加、二次变更链完整）。
- **pre-commit 额外执行**：A.1 全部 69 条样例、聚合顺序无关性、缺键快检（43 键）、`null` 快检子集、嵌套缺键快检（53 项）、封闭枚举快检（5 项）。改 `aggregate()` 或入口归一化后，仅靠原有十个检查器无法全绿。

### 4. 目录结构（唯一权威）

本技能目录的完整结构如下。**本节是目录结构的唯一权威**；`README.md` 中的文件地图只是导航，与本节冲突时以本节为准。

```
project-management-grounding/
│
├── README.md                       # 入口导航：定位、文件地图（指针）、阅读路径
├── QUICKSTART.md                   # 快速开始：最小走查样例 + LLM 接合示例
├── ROADMAP.md                      # 计划与验收唯一登记处：目标、里程碑、出口条件、发布点（第 3.4 条）
├── AGENTS.md                       # 本文件：执行约定、目录结构权威、schedule 纪律
├── CHANGELOG.md                    # 变更历史唯一登记处（第 3.1 条）
├── TODO.md                         # 单点工作项台账（第 3.2 条）
├── ERRATA.md                       # 幻觉更正台账
├── GAP_LEDGER.md                   # 缺口台账（临时机制，第 3.6 条）
├── STATE.md                        # 逐文件当前状态台账
├── manifest.json                   # 包版本与契约 schema 版本（供外部技能引用）
├── .gitignore                      # Git 忽略规则
│
├── CHARTER.md                      # 意图层：可检验设计承诺 C1–C6、与领域技能的关系
├── CONSTITUTION.md                 # 治理层：三权分立、来源封闭性、自包含三级、可选插件、编译治理总纲（第 10 条）、术语治理（第 11 条）、接地治理（第 12 条）
├── GRAMMAR.md                      # 立法层：成文法规则组 A–G
├── SOURCE_LEDGER.md                # 立法层：封闭来源登记表（含论断级映射）
├── GLOSSARY.md                     # 立法层（支撑）：术语表与术语治理
│
├── spec/
│   ├── COMPILATION_META.md         # 编译元框架（方法无关）：P1–P6、准入条件、选择/共存/替换
│   ├── COMPILATION_METHODS.md      # 编译方法注册表：方法列表、启用状态、替换历史
│   ├── CONTEXT_ASSEMBLY.md         # 上下文装配规范：四场景加载集、token 预算、装配清单
│   ├── GROUNDING_CRITERIA.md       # 接地完成判据：六条判据、状态语义、判据记录
│   ├── ANCHOR_SPEC.md              # 锚点与引用规范：稳定 ID、标题路径、指纹、失效语义
│   ├── ESTIMATION_METHOD.md        # 本仓计划估算：token 预算 / 墙钟区间 / 闸门数、校准锚、回填、人日换算
│   ├── PREDICATION_DESIGN.md       # 谓词化设计稿：A.2 判定登记、强制规则、受限 DSL、设计与实现差异登记（ADR-0022）
│   ├── PREDICATION_PLAN.md         # 谓词化实施计划：P0–P3 阶段、各阶段闸门、T-184 非同源复核
│   ├── PREDICATION_RULINGS.md      # P1 待裁定项：币种、期限上限、风险类别闭集、契约必填字段
│   ├── ACCESS_ZONES.md             # 原始资料分区准入：路径归区表与数据区准入登记（唯一归区来源）
│   ├── ONTOLOGY_FEASIBILITY.md     # 自建本体的可行性评估与方案对比（评估报告，非规范）
│   ├── CHECKER_INPUT_SCHEMA.md      # 确定性校验器的谓词快照输入 schema（T-107 起的新样例必须遵循）
│   ├── methods/
│   │   └── deterministic-checker.md  # CM-DET-CHECKER 方法声明（含 check_id 注册表、翻译规范）
│   ├── ASSUMPTION_PROTOCOL.md      # assumption 协议（方法无关）
│   ├── INTERFACE_CONTRACT_SPEC.md  # 槽位定义、v1 单层解析、技能间信息流（方法无关）
│   └── pilot/                      # M3/M4 试点（example，authoritative: false）
│       ├── pilot-entries.json      # 15 条草稿条目（JSON 数组，字段同现有条目）
│       ├── pilot-id-map.json       # 草稿 ID → 候选 IRI → 正式 ID 占位；规则双向索引
│       ├── pilot-contract.yaml     # 试点领域契约（复用既有槽位）
│       ├── pilot-artifact.json     # 试点产物样例（机器可读源）
│       ├── pilot-artifact.md       # 试点产物样例（人类可读投影）
│       ├── pilot-conflicts.jsonl   # 3 组冲突样例
│       └── M3_M4_PILOT_REPORT.md   # 试点报告：7 判据 + 6 止损逐项判定
│
├── contracts/
│   ├── schema/
│   │   ├── pm-slot-contract.schema.json   # 接口契约的 JSON Schema
│   │   ├── knowledge-entry.schema.json    # 数据区条目（knowledge/*.jsonl）的准入 schema
│   │   ├── pilot-conflict.schema.json     # 数据区冲突样例（spec/pilot/pilot-conflicts.jsonl）的准入 schema
│   │   ├── package-manifest.schema.json   # 根目录 manifest.json 的准入 schema
│   │   ├── ontology-fixtures-manifest.schema.json  # 本体负例清单的准入 schema
│   │   ├── pilot-artifact.schema.json     # 试点检查单投影的准入 schema
│   │   ├── pilot-id-map.schema.json       # 试点 ID 映射的准入 schema
│   │   ├── runtime-config.schema.json     # 运行期配置实例（CFG-01～CFG-15）的准入 schema
│   │   └── runtime-config-lock.schema.json # 配置摘要与变更历史（config.digest/item_digests）的准入 schema
│   ├── resolver.md                 # 单层解析规则 + 多层合并语义（定义但不启用）+ PACT 适配节
│   └── examples/
│       ├── construction.pm-contract.yaml
│       └── software-engineering.pm-contract.yaml
│
├── knowledge/
│   ├── anchored-entries.jsonl      # 本体条目（term/definition/relations/grounding_ref）
│   ├── glossary-usage.json         # 术语使用位置基线（check_glossary_usage.py 生成）
│   └── methods/
│       └── registry-skeleton.md    # 方法注册表（估算、WBS、风险、挣值、采购；首批 5 条）
│
├── ontology/
│   ├── README.md                   # 自建本体：文件、格式、边界与检查规则
│   ├── pmbok8-vocab.ttl            # 92 类 / 35 对象属性 / 7 数据类型属性
│   ├── pmbok8-processes.ttl        # 7 域 / 5 焦点区 / 40 过程与 I/O
│   ├── pmbok8-artifacts.ttl        # 124 个工件个体
│   ├── pmbok8-tools.ttl            # 185 个工具与技术条目
│   ├── pmbok8-shapes.ttl           # 24 条 SHACL 形状
│   └── fixtures/                   # 1 个通过图 + 24 个违规图 + 清单
│
├── adr/
│   ├── README.md                   # ADR 格式说明（Nygard / MADR / Y-Statement）与必填治理字段
│   ├── ADR-TEMPLATE.md             # 治理决策模板（默认 Nygard 五要素 + 扩展字段）
│   ├── 0001-separate-grammar-from-governance.md
│   ├── 0002-compilation-meta-vs-methods.md
│   ├── 0003-version-and-state-governance.md
│   ├── 0004-artifact-baseline-by-commit.md
│   ├── 0005-source-ledger-scope.md
│   ├── 0006-knowledge-sources-vs-normative-basis.md
│   ├── 0007-anchor-discipline.md
│   ├── 0008-reanchor-dimension-rules.md
│   ├── 0009-no-raw-material-in-git.md
│   ├── 0010-self-authored-ontology-in-git.md
│   ├── 0011-schedule-layer-and-plan.md
│   ├── 0012-gap-ledger-and-adjudication.md
│   ├── 0013-unified-adjudication-of-check-semantics.md
│   ├── 0014-validation-chain-self-attestation.md
│   └── 0015-trust-root-external-infrastructure.md
│
├── .githooks/
│   └── pre-commit                  # 十个检查器 + 原型样例/关键扫描（CONSTITUTION 第 13 条）
│
├── scripts/
│   ├── README.md                   # 辅助脚本目录说明
│   ├── check_glossary_sync.md      # GLOSSARY/JSONL 同步检查规格
│   ├── check_ledger_landings.py    # 来源编译落点检查（可运行）
│   ├── check_anchors.py            # 锚点解析与校验（可运行）
│   ├── anchor_baseline.json        # 规则/来源文本块的指纹基线
│   ├── check_no_raw_material.py    # 原始资料/OCR/成段原文的阻断式检查（可运行）
│   ├── check_gap_ledger.py         # 缺口台账结构、覆盖、到期与暂存同步检查（可运行）
│   ├── check_three_table.py        # 正文 ↔ 判定列 ↔ 输入 schema 三表机械对照（可运行）
│   ├── check_coverage_gate.py      # A.2 每子句 1 正 1 负的覆盖矩阵闸门（子句级取证，可运行）
│   ├── check_checker_pins.py       # 检查器哈希登记（全仓 .py + 自身 + pre-commit）与验收快照漂移检测（可运行）
│   ├── check_ledger_invariant.py   # 台账键集合不变量校验（ADR-0026；含 --self-test，可运行）
│   ├── check_spec_pins.py          # GRAMMAR/A.2/A.1/schema 整文件/coverage 指纹与复核记录绑定（可运行）
│   ├── config_codes.py             # 配置层错误分类、配置摘要与配置 schema 自检（可运行）
│   ├── checker-pins.json           # 检查器脚本 sha256 与 basis 登记
│   ├── spec-pins.json              # 规格区段指纹登记（区段数量以该文件为准）
│   ├── estimation-calibration.json # 估算校准数据：批次锚、D6 锚、阶段计划/实际/偏差（见 spec/ESTIMATION_METHOD.md）
│   ├── no-review-declarations.json # 钉扎面无复核例外登记（键集合不变量校验，ADR-0026；见 3.5.3）
│   ├── test_check_table_mutations.py   # A.2 固定变异集 + 签收正负例（可运行）
│   ├── test_coverage_gate.py       # 覆盖闸门四条负例（可运行）
│   ├── test_checker_pins.py        # 检查器绑定 CP01–CP21 正负例（可运行）
│   ├── test_spec_pins.py           # 规格区段绑定正负例（条数以该文件为准，可运行）
│   ├── check_glossary_usage.py     # 术语使用位置生成与陈旧引用校验（可运行）
│   ├── validate_ontology.py        # 本体与 SHACL 形状校验，含逐形状负例矩阵（可选依赖）
│   └── check_state.py              # STATE 与 git 跟踪文件的对账脚本（可运行）
│
└── validation/
    ├── CHECKLIST.md                # CM-DET-CHECKER 的产物：检查清单（生成依据见正文）
    ├── independent-review-package.md  # T-133 只读验收包（不含原型源码）
    ├── checker-prototype/
    │   ├── checker.py              # T-107 最小原型：执行附录 A 的 69 个样例（纯标准库）
    │   └── coverage.json           # 41 子句 × 正负例的覆盖矩阵（check_coverage_gate.py 核对）
    ├── pinned/
    │   └── checker.py              # 验收检查器的只读快照（漂移检测，不等于权限分离）
    └── test-cases/
        ├── README.md               # 反例检验用例库说明
        ├── TC-A1-02.md
        ├── TC-C1-03.md
        └── TC-E1-04.md
```

**维护责任与更新频率**：

| 文件/目录 | 维护责任 | 更新触发 | 变更权限 |
|---|---|---|---|
| `README.md` | 交付方 | 文件地图变化、定位变化 | 随交付更新，不需 ADR |
| `manifest.json` | 交付方 | 包版本或契约 schema 版本变化 | 随发布更新；版本以 tag 为准（ADR-0003） |
| `AGENTS.md` | 交付方 | 执行约定变化、目录结构变化 | 随工作流调整，不需 ADR |
| `CHANGELOG.md` | 任何执行者 | 实质性变更发生时（第 3.1 条） | 追加即生效；需 ADR 的变更标 `pending-adr` |
| `TODO.md` | 任何执行者 | 工作项开始/完成/放弃时（第 3.2 条） | 登记即生效；关闭需完成证据 |
| `ROADMAP.md` | 交付方 | 里程碑、出口条件与发布点变化（第 3.4 条） | 里程碑增删与顺序变更追加 CHANGELOG；关闭需出口证据 |
| `STATE.md` | 任何执行者 | 文件新增、删除或状态变化时 | 随文件状态更新，不需 ADR |
| `QUICKSTART.md` | 交付方 | 走查样例更新、接合示例更新 | 随交付更新 |
| `ERRATA.md` | 任何执行者 | 发现错误、外部评审、待核验表述登记 | 追加即生效；标记 `closed` 需附修正证据 |
| `CHARTER.md` | 人类责任方 | 承诺调整（需 ADR，见 `CHARTER.md` 第 6 条） | ADR `accepted` |
| `CONSTITUTION.md` | 人类责任方 | 治理规则调整（需 ADR，见第 5 条） | ADR `accepted` |
| `GRAMMAR.md` | 人类责任方 | 规则增删改（需 ADR + `SOURCE_LEDGER.md` 支撑） | ADR `accepted` |
| `SOURCE_LEDGER.md` | 人类责任方 | 来源新增/弃用/状态变更（需 ADR） | ADR `accepted` |
| **`GLOSSARY.md`** | **人类责任方** | **术语增删改（A 类需 ADR + JSONL 同步；B/C/D 类需 ADR；E/F 类需 CHANGELOG）；第 4 节使用位置由脚本生成，不得手改** | **ADR `accepted`（A/B/C/D 类）；CHANGELOG（E/F 类）；生成块随 `check_glossary_usage.py --write` 重建** |
| **`spec/COMPILATION_META.md`** | **人类责任方** | **编译元框架调整（需 ADR，且 ADR 须论证具体编译失败）** | **ADR `accepted`** |
| **`spec/COMPILATION_METHODS.md`** | **人类责任方** | **方法的启用/淘汰/替换（需 ADR）；格式调整（需 CHANGELOG）** | **ADR `accepted`（启用/淘汰/替换）；CHANGELOG（格式）** |
| **`spec/methods/{method-id}.md`** | **交付方** | **方法声明调整** | **CHANGELOG；改变已有规则编译结果时升级为结构性变更（需 ADR）** |
| `spec/ASSUMPTION_PROTOCOL.md` | 交付方 | 协议调整 | 随协议调整；改变已有 assumption 处理结果时需 ADR |
| `spec/INTERFACE_CONTRACT_SPEC.md` | 交付方 | 槽位定义变化、连接实例格式变化 | 结构性变更需 ADR |
| `spec/CONTEXT_ASSEMBLY.md` | 交付方 | 装配场景变化、切片规则变化 | 结构性变更需 ADR；切片调整需 CHANGELOG |
| `spec/GROUNDING_CRITERIA.md` | 人类责任方 | 判据新增需 ADR；可查方式调整需 CHANGELOG | ADR（新增判据）；CHANGELOG（可查方式） |
| `spec/ANCHOR_SPEC.md` | 人类责任方 | 锚点形态、失效语义、指纹算法变化需 ADR；措辞澄清需 CHANGELOG | ADR；基线随规则/来源变更重冻 |
| `contracts/` | 交付方 | 槽位定义变化、样例更新 | 结构性变更需 ADR |
| `knowledge/` | 任何执行者 | 条目新增/变更（受 `CONSTITUTION.md` 第 2、3 条约束） | 随来源治理 |
| `ontology/` | 交付方 | 自建本体的内容与格式（受 `CONSTITUTION.md` 第 13.6 条约束） | CHANGELOG（内容/格式）；提升为来源或编译方法时需 ADR |
| `adr/` | 任何执行者 | 治理决策发生 | 状态 `proposed` 即时登记，`accepted` 需人类责任方 |
| `validation/` | 交付方 | 规则变化时由 `spec/COMPILATION_META.md` + 启用的方法声明重建 | 随规则演进 |
| `validation/test-cases/` | 交付方 | 用例新增/修正 | 随用例更新 |
| `scripts/` | 交付方 | 脚本规格变化；新增/修改检查器须同步接入 `.githooks/pre-commit`、`scripts/README.md` 与 `check_state.py` | 随规格更新 |

**为什么目录结构的权威放在本文件而非 README**：目录结构不是“给新读者的介绍”，而是“对执行者的约束”——它规定了哪些文件可以被修改、由谁修改、更新频率如何。这些属于执行约定，与第 1 条的资料获取纪律、第 2 条的检查机械化同层。`README.md` 的职责是**让读者尽快找到入口**，它保留一份导航表即可；两份文档的职责边界因此清晰：**README 回答“我该读什么”，AGENTS 回答“这个仓库怎么运转”**。

### 5. 输出结构约定

每次产出必须物理分离为两个区块：

- **`grounded` 区块**：每个命题携带非空 `grounding_ref`，指向 `SOURCE_LEDGER.md` 中的条目 ID。
- **`assumption` 区块**：每个命题携带 `grounding_ref: null`，并附带一个**可检验的验证条件**（在什么条件下该假设可以被确认为真或假），格式按 `spec/ASSUMPTION_PROTOCOL.md`。

**禁止**：把无来源断言写进 `grounded` 区块；把 `assumption` 当作事实前提继续推理；在 `assumption` 区块省略验证条件。

### 5bis. 术语引用纪律

输出中涉及术语时，遵循以下纪律：

1. **机制术语（`GLOSSARY.md` B、C、D 类）**：必须使用 `GLOSSARY.md` 中的定义义，不得另创同义词。首次出现时内联一句话定义，或指向 `GLOSSARY.md#term_id`。
2. **行业缩写（E 类）**：首次出现必须内联展开全称。
3. **领域无关核心概念（A 类）**：使用 `GLOSSARY.md` 或 `knowledge/anchored-entries.jsonl` 中的定义；二者冲突时以 JSONL 为准。
4. **不得使用未登记的同义词**：若某概念已有术语条目，不得用另一个词表达同一概念。
5. **术语定义缺失时**：阻断并报告缺失项，**不得自行推断或编造定义**（与槽位填充的纪律一致）。

**违反术语引用纪律的输出**：不构成成文法违规，但构成执行层缺陷，记录并修正。若某术语的定义在 `GLOSSARY.md` 中缺失而输出中使用了该术语，视为 `GLOSSARY.md` 的缺口，登记于 `TODO.md`。

##### 5bis.1 提交前术语扫描（硬要求）

**术语表不是只读文档，必须进入治理循环。** 每次提交前扫描**本次改动与新增的内容**（`git diff --cached` 与新增文件），逐条判断是否需要对 `GLOSSARY.md` 做新增、修改或删除；不要求全仓库重扫，但要求“本次引入或改变的概念”都有结论。

| 触发情形 | 必须动作 |
|---|---|
| 出现新概念：新的节点类型、关系、枚举值、判定对象、治理角色、机制名 | 在 `GLOSSARY.md` 新增条目并分配 `term_id`；A/B/C/D 类走 ADR，E/F 类走 CHANGELOG（`CONSTITUTION.md` 第 11 条） |
| 已有术语的含义、适用范围或判别口径发生变化 | 同步修改该条目定义；不得只改使用处、不改定义 |
| 术语被替代、废弃或合并 | 条目标 `deprecated` / `superseded` 并写明替代者或合并去向，**保留 term_id，不得删除** |
| 只改术语的使用位置，未改含义 | 不改定义；必须重生成使用位置清单并与改动同批提交 |

**机械核查（生成 + 冻结基线 + 变更时校验）**：

- `scripts/check_glossary_usage.py` 从 `git ls-files` 的 Markdown / JSONL 中扫描每条术语的使用位置，写入基线 `knowledge/glossary-usage.json`，并在 `GLOSSARY.md` 第 4 节的标记块内生成“使用位置”表。
- 默认模式逐项校验：基线中的位置存在、行号有效、该行确实包含该术语、`GLOSSARY.md` 生成块未被手改、术语集合与 `GLOSSARY.md` 一致。陈旧位置或手改 → 退出 1，pre-commit 阻断。
- `--write` 重生成，位置按 `path:line` 排序，幂等；同一仓库状态重复生成必得同一基线。新增、删除、移动文件或改行后，必须 `--write` 并与改动同批提交。
- 匹配只认三种形式：行内代码 `` `术语` ``、`GLOSSARY.md#term_id`、裸 `term_id`。**裸术语正文不作匹配依据**，以抑制同名异义与普通词语误命中；零使用术语输出警告，由作者判断是“尚未使用”还是“应废弃”。

**为什么选生成而不是手工清单**：`GLOSSARY.md` 现有 82 条术语、800 余处使用位置，手工维护必然在数次提交内陈旧，且无法机械核查“链接是否仍有效”。生成方式可重复、可核对，并能把未预期的漂移转成显式差异；代价是误匹配风险，已用上述三种匹配形式与“裸词不匹配”控制。

**与缺口台账、既有检查器的关系**：这不是一套平行机制。缺口台账记录“规则正文 ↔ 判定列”的语义不一致（入口见 3.6）；术语使用位置检查记录“术语条目 ↔ 仓库实际引用”的引用完整性。前者需要人工裁定，后者完全机械，两者都由 `check_state.py` 在发布前调用，并与其余检查器一起遵守“改动同批更新、命中即阻断”的同一条纪律。

### 6. 标准工作流（一次项目管理活动）

1. **输入解包**：把输入分为事实 / 目标 / 强加决策三类。每条事实检查出处（无出处者标为“待勘察”，不得作为决策依据）。
2. **槽位填充**：读取当前挂载的领域技能契约（`contracts/` 中的独立契约文件），填充 `Subject`、`Deliverable` 形态、`Constraint` 子类、`Assertion` 词汇。槽位未填充 → 阻断并报告缺失项，不做推断。
3. **规则适用性判定**：按 `GRAMMAR.md` 每条规则的 `applicability` 字段判断适用/不适用/待定。不适用降级为 `advisory`，待定按 `assumption` 处理并登记勘察义务。
4. **知识查询**：需要方法知识时，从 `knowledge/methods/` 按 `method_name` 或适用场景做确定性检索；不得凭参数记忆生成方法步骤。
5. **检查执行**：调用确定性校验器执行 `validation/CHECKLIST.md`；生成模型只负责把校验器的结论转述为人类可读表述。
6. **产出留痕**：`grounded` / `assumption` 分离；未通过检查项按 `severity` 处理（`block` 阻断、`warn` 记录、`advisory` 提示）。
7. **批准路由**：高影响产出交给批准角色；生成模型不写入批准状态。
8. **调度登记**：实质性变更追加 CHANGELOG 批次；识别出的未完成项登记 TODO。

### 6bis. 与 QUICKSTART、装配、接地的衔接

- **首次使用**：读 `QUICKSTART.md`，按第 2 节走一遍最小样例。
- **每次运行前**：宿主运行时按 `spec/CONTEXT_ASSEMBLY.md` 执行装配，产出装配清单。
- **每次运行后**：检查装配清单的 `degradations` 与 `blocked` 字段；若有降级或阻断，记录并报告。
- **部署前**：按 `spec/GROUNDING_CRITERIA.md` 执行接地判定；未接地时按 `CONSTITUTION.md` 第 12.3 条处理。
- **发现错误时**：登记 `ERRATA.md`（若属于本技能自身的表述错误）或 `CHANGELOG.md`（若属于文件变更）。

### 7. 与宿主运行时的分工

- **宿主提供**：确定性校验器、契约解析器、白板存储（若存在）、批准状态写入接口。
- **本技能提供**：规则、来源、方法条目、检查清单规格、契约 schema、`assumption` 协议。
- **PACT 若存在**：作为**可选的运行时准入层**，把本技能的规则编译为 `Token` 类型与 `Precondition`。**必须诚实声明不可映射项**（OR 分支、时钟相关规则、字段级问责写入）。无 PACT 时，技能自身完备。
- **外部领域本体若存在**：作为**可选的语义扩展**，填充约束分类维度。**无外部领域本体时，约束分类退回通用分类（目标/环境/方案）**。领域本体与该领域技能的映射关系在对应领域的契约中（如 `contracts/examples/software-engineering.pm-contract.yaml`）以 `assumption` 形式存在，附带验证条件（与该领域技能原文一致），不冒充已确认事实。
- **任何领域技能若存在**：作为**横向对等体**，通过契约文件填充槽位。**没有任何领域技能享有特殊地位**；需求工程、软件工程、建筑施工与任何未来领域技能，都是可声明的槽位填充者。技能间的具体连接实例（如需求→软件的产物流动）登记在 `contracts/examples/` 或部署配置中，不进入成文法。

### 7bis. 原始资料与提取产物的存放与提交纪律

**依据**：`CONSTITUTION.md` 第 13 条。本条只规定执行层面的存放位置与操作顺序，不改变禁令本身。

1. **提取产物一律落在仓库外**。约定目录为 `/tmp/pm-extract-<source-id>-<date>/`，存放 `pdftotext` 文本层输出、`pdftoppm` 渲染图、Tesseract OCR 结果与任何逐页转储。**不得**落在仓库目录内，也不得放进 `resources/`。
2. **`resources/` 只在本地只读使用**。不复制、不打包、不 `git add`；`.gitignore` 已忽略 `resources/` 与文档类扩展名，但忽略规则不是许可。
3. **引用外部文献只写可复核的定位与自己的话**。默认写法是“页码定位 + 自述摘要”；确需引证术语或条款措辞时，单条不超过一行或一句，并附来源 `id` 与页码（见 `CONSTITUTION.md` 第 13.2 条）。
4. **提交前必须运行十个检查器与原型快检**：`check_no_raw_material.py`、`check_anchors.py`、`check_ledger_landings.py`、`check_gap_ledger.py --staged`、`check_three_table.py`、`check_coverage_gate.py`、`check_checker_pins.py`、`check_spec_pins.py`、`check_glossary_usage.py`、`check_state.py`；外加 `validation/checker-prototype/checker.py` 的 69 条样例、`--aggregation-order`、`--missing-key-sweep`、`--null-sweep --quick`、`--nested-missing-sweep`、`--enum-sweep`。本仓库已提供 `.githooks/pre-commit`，每个克隆需自行执行 `git config core.hooksPath .githooks` 启用；未启用钩子的部署必须在 `git add` 前手工逐个运行，等价命令见 `scripts/README.md`。
5. **检查器命中即停止提交**，不得用 `--no-verify` 绕过。仅有的两个例外：一是第 3.5 条规定的发布引导提交（`release_state` 改为 `released` 并递增版本），该提交必须携带 3.5.1 的三项 `Hook-Bypass` trailer，并紧接 annotated tag 与十个检查器的复跑；二是 3.5.3 的钉扎面未复核例外，该提交必须携带 `Hook-Bypass: pin-review-debt` + `Hook-Bypass-Reason:` + `Hook-Bypass-Items:`，并在 `TODO.md` 与 `scripts/no-review-declarations.json` 逐对象登记到期项。两个通道分别按 3.5.2 的撤除条件关闭（`TODO.md` T-129 / T-149）。确需新增其他例外（例如将来要提交一张合法图片资产），走 ADR 并在检查器中登记路径豁免，而不是删除规则或放宽阈值。
6. **发现已跟踪内容违规时**：先报告文件与位置，再改为“页码定位 + 自述摘要”或移出仓库，并在 `ERRATA.md` 登记；不静默删除他人的内容。
7. **自建本体（`CONSTITUTION.md` 第 13.6 条）**：
   - 只放 `ontology/`；主格式为 Turtle（`.ttl`、`.shacl.ttl`），`.owl`/`.rdf`/`.nt`/`.n3`/`.jsonld` 仅作生成导出，仍受同一内容检查。
   - 每个文件头部必须写 `# self-authored: true`、`# source_id: <SOURCE_LEDGER id>`、`# source_pages: <定位>`；每个术语带 `dcterms:source` 与 `pm:sourcePage`。
   - 定义必须自写一句话；不得逐句对应原文，不得复制段落、列表、表格行、图注。写不出定义时省略定义并标 `definition_status: pending`，不得用原文改写凑数。
   - 本体是派生工件，不是来源；在 ADR 提升前不得作为 `grounding_ref`，不得直接充当规则依据；状态以 `STATE.md` 为准。
   - 提交前运行 `scripts/check_no_raw_material.py` 与 `scripts/validate_ontology.py --matrix`；本体文件命中 `RM-ONTO-*`，或任何文件命中分区准入规则（`RM-ZONE`/`RM-SCHEMA`/`RM-FIELD`），同样阻断提交；缺少 `rdflib`/`pyshacl` 时校验以退出码 2 报“无法评估”。

### 8. 不做的事

- 不生成 `SOURCE_LEDGER.md` 未登记的 `grounding_ref`。
- 不在 `GRAMMAR.md` 中写入领域特有对象名。
- 不在任何项目文件中记录本次运行的临时台账（检索记录、调试输出、试验数据）——临时台账只存在于当次运行，实质性结果按第 3 条登记到 CHANGELOG 或 TODO。
- 不把“检查器沉默”当作“检查通过”。
- 不以“更合理”“最佳实践”“业界共识”作为来源。
- 不在没有 ADR 的情况下修改 `CHARTER.md`、`CONSTITUTION.md`、`GRAMMAR.md`、`SOURCE_LEDGER.md` 的实质内容。
- 不静默删除 TODO 工作项；不改写已登记的 CHANGELOG 批次。
- 不在 `ROADMAP.md` 中登记单点工作项状态或文件状态。
- 不在 `TODO.md` 中定义里程碑顺序或出口条件。
- 不给任何领域技能设置“上游/下游”的特殊地位。
