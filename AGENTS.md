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
- **滚动归档（ADR-0029 跟进，批次 0170 首次执行、0173 成文）**：`CHANGELOG.md` 体积使下一批次条目无法满足 `RM-SIZE`（512 KiB，以 `scripts/check_no_raw_material.py` 现行阈值为准）时，把**早于截止批次**的条目按原顺序逐字搬入 `CHANGELOG-archive.md`；**不调阈值、不改写、不重排、不修正**。文件头（标题与登记规则行）与指针行留在 `CHANGELOG.md`，`CHANGELOG.md` 仍是唯一追加区，归档文件不得手改。截止批次由执行该归档的批次决定并记入 CHANGELOG，原则是现文件保留不少于最近 20 个批次。每次归档后必须运行 `python3 scripts/check_changelog_archive.py <归档批的父提交> <截止批次>`（五项全过、rc=0）与 `python3 scripts/check_no_raw_material.py`，并在当批 CHANGELOG 条目贴出输出。**分卷（2026-12-23 人类责任方裁定，批次 0261 成文）**：现归档卷在 `RM-SIZE` 阈值下的剩余容量不足以容纳本次旧段时，新建续卷 CHANGELOG-archive-NNN.md（NNN 为三位序号，自 002 起递增），旧卷冻结不得再改，旧段按原顺序逐字搬入续卷；指针行列明各卷及其批次区间；核对脚本按卷序（卷1 在前、续卷按序号升序）拼接后做五项核对，守恒语义不变。新卷须同批登记入 `scripts/check_anchors.py` 的历史文件集合，并经 `scripts/check_glossary_usage.py` --write 重生成使用基线与 GLOSSARY.md 生成块。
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
- 发布提交不再使用 `--no-verify`：提交信息写 `Release-Target: <tag>`，manifest 同步为 `released` 且 `release_tag` / `package_version` 与声明一致；`.githooks/commit-msg` 在提交阶段校验声明与 manifest 的一致性（目标 tag 尚未创建时放行，目标 tag 已存在即阻断），提交后立即打 annotated tag 并复跑全部检查器；`.githooks/pre-push` 在推送阶段严格拦截（tag 必须存在、annotated、指向 `HEAD`，禁止删除 tag）。除 3.5.3 的钉扎面未复核例外外，其他提交不得使用 `--no-verify`。
- 发布点仍只有一个：以 annotated tag 声明（ADR-0003）；`development` 只说明 `HEAD` 领先于最近发布点，不产生第二个发布点。

**提交前门禁（批次 0170 起，ADR-0029 甲一）**：`.githooks/pre-commit` 固定运行以下 5 条命令（顺序固定）：

```
run_check "运行期执行器自测" python3 scripts/test_pm_runtime.py
run_check "原始资料入库禁令" python3 scripts/check_no_raw_material.py
run_check "检查器绑定" python3 scripts/check_checker_pins.py
run_check "规格钉扎" python3 scripts/check_spec_pins.py
run_check "登记键不变量" python3 scripts/check_ledger_invariant.py
```

钉扎面计数：`checker-pins.json` 登记 **14 个对象**（含本脚本与 `.githooks/pre-commit`、`.githooks/commit-msg`、`.githooks/pre-push`）；`spec-pins.json` 只钉 **3 个运行期契约区段**——`contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、`runtime/artifacts/deviation-report.schema.json`；门禁 **5 条**。其余检查器与规格区段退出门禁，转维护期按需运行（清单见 `.githooks/pre-commit` 注释与 `scripts/README.md`）。`AGENTS.md` 3.5（含 3.5.1–3.5.3）自本批起**不再受 spec-pins 钉扎**，其变更转人工审阅。依据：`adr/0029-pin-shrink-and-release-path.md`（accepted）。维护期检查器的触发条件、周期与责任方见 `scripts/README.md`「维护期核查清单」。

##### 3.5.1 钉扎面未复核例外的绕过留痕（硬要求）

`--no-verify` 的合法用途只剩一种：钉扎面未复核例外（3.5.3）。发布引导通道已于批次 0186 撤除（见 3.5.2），发布提交不得再使用 `--no-verify`。git 不记录该标志（实测：提交对象只有 `tree` / `parent` / `author` / `committer` / `message`，没有任何钩子旁路标记），因此留痕改为固定 trailer：

```
Hook-Bypass: pin-review-debt
Hook-Bypass-Reason: <为什么 pre-commit 无法通过>
Hook-Bypass-Items: <T-xxx[,T-yyy]>                      # 必填
```

- 钉扎面例外提交只能携带 `Hook-Bypass: pin-review-debt`，且必须同时给出非空 `Hook-Bypass-Reason:` 与 `Hook-Bypass-Items:`；`Items` 中每个 `T-xxx` 必须在 `TODO.md` 存在且未关闭，否则错误。其他值一律错误。
- `Hook-Bypass: release-bootstrap` 与 `Hook-Bypass-Verified:` 已被 `.githooks/commit-msg` 拒绝（通道已撤除）；`Hook-Bypass: pin-review-debt` 仍被接受。
- 自批次 0187 起 `check_state.py` 继续机械核查 `pin-review-debt` 的 `Hook-Bypass-Reason:` / `Hook-Bypass-Items:` 与 `TODO.md`（HEAD 提交快照）中的到期项；发布引导的 trailer 强制已随通道撤除（批次 0186），历史提交不追溯。
- 历史提交里的 `release-bootstrap` trailer 保留，不追溯、不回填。
- trailer 是权威留痕；`CHANGELOG.md` 对应批次以 `**钩子绕过**` 字段引用同一提交与 `Items` 编号，供人阅读，检查器不解析 CHANGELOG。

##### 3.5.2 已撤除：发布引导通道（批次 0186 / T-129）

发布引导的 `--no-verify` 通道已于批次 0186 撤除，本节只记录撤除事实与替代机制。

- **撤除动作**（三项，缺一不算关闭 T-129）：① `scripts/check_state.py` 识别待发布声明——HEAD 提交信息含独立行 `Release-Target: <tag>`、manifest 为 `released` 且 `release_tag` / `package_version` 与声明一致、目标 tag 尚未创建时只告警不报错；目标 tag 已存在却不指向 `HEAD` 仍报错；`HEAD` 就是 tag 提交时不因声明放宽任何校验。新增 `--declaration-file <path>` 入口供 `commit-msg` 调用（目标 tag 只要已存在即报错，发布 tag 不可复用），并拒绝 `Hook-Bypass: release-bootstrap` 与 `Hook-Bypass-Verified:`。② 新增 `.githooks/commit-msg`，在提交阶段校验声明与 manifest 的一致性。③ 新增 `.githooks/pre-push`，在推送阶段严格校验 tag 存在、annotated、指向 `HEAD`，并禁止删除 tag。仅删除 `release-bootstrap` 的 trailer 强制与相关常量；`pin-review-debt` 的 trailer 核查保留（批次 0187 恢复）。
- **替代机制**：`Release-Target` 待发布声明 + `.githooks/commit-msg`（提交阶段）+ `.githooks/pre-push`（推送阶段）。
- **与原方向的差异**：原方向写“`check_state.py` 在 pre-commit 识别待发布声明”，但 `pre-commit` 钩子拿不到待提交的 commit message（只有 `commit-msg` 拿得到），因此提交阶段的识别落在 `commit-msg`；`pre-commit` 保持门禁 5 条不变，不新增门禁。
- **发布证据位置不变**：发布提交仍须附 `python3 scripts/check_state.py` 的 rc=0 输出，粘贴位置固定为 `CHANGELOG.md` 对应发布批次的「发布证据」行（ADR-0029 D5 第 2 项）。

**钉扎面通道的撤除条件**（与发布引导通道各自独立，见 3.5.3）：

- **到期即阻断（未实现；T-159 已按现状关闭，2026-12-30 批次 0338）**：设计意图是——例外登记项在 `scripts/no-review-declarations.json` 的 `due` 字段所声明的里程碑内未补出合格复核，则该里程碑关闭时机制冻结，`check_checker_pins.py` / `check_spec_pins.py` 的 rc 不得再被 `--no-verify` 视为可登记例外。**当前没有任何检查器实现该判据**：两个 pins 检查器只校验 `due` 字段非空，`check_state.py` 不读取登记表，也没有组件知道“当前里程碑”。因此本条现阶段**不构成已生效的阻断**，不得据它宣称“到期即冻结”。现登记表三组均为空、无任何登记对象，且钉扎面已按 `adr/0029` 缩减，故 T-159 按现状关闭；未来若登记表重新出现条目，另启条目实现机械判据，实现前的到期判定只能靠人工核对 `TODO.md` 里程碑字段。
- **不得续期**：`due` 只能随“补出复核”一次性地消失，不允许修改 `due` 字段延长；需要延期的，必须由人类责任方另开 ADR 记录理由。
- **关闭动作**：全部登记项补出复核并从登记表中删除后，删除 3.5.3 与 3.5.1 中的 `pin-review-debt` 取值，`check_state.py` 同步移除该通道，`TODO.md` T-149 标 `done` 并记 CHANGELOG。

#### 3.5.3 钉扎面未复核例外（临时通道）

**适用对象**：`scripts/checker-pins.json` 与 `scripts/spec-pins.json` 登记的对象。检查器侧以 `checker-pins.json` 的 `scripts` 键为**唯一作用域**（批次 0170 起 12 个对象；批次 0232 起 14 个对象，增 `.githooks/commit-msg` 与 `.githooks/pre-push`，含 `.githooks/pre-commit`）：`check_checker_pins.py` 不再 `git ls-files` 全仓枚举，`--write` 也不自动新增键，维护期脚本不在钉扎面内。规格侧只钉 `spec-pins.json` 登记的 **3 个运行期契约区段**（清单与数量以该文件为准）；新增运行期工件契约（`runtime/artifacts/*.schema.json`）时，必须在其 `x-checks` 落定后同步更新 `scripts/test_pm_runtime.py` 的绑定基线；工件契约正文**不做内容钉扎**（ADR-0030）。`contracts/schema/` 两份配置 schema 与 `runtime/artifacts/deviation-report.schema.json` 的既有钉扎不变。登记表 `scripts/no-review-declarations.json` 自身**不在内容钉扎面内**（ADR-0026：派生物钉状态，不钉内容），改由 `scripts/check_ledger_invariant.py` 校验键集合不变量。

**硬规则**：

1. 钉扎面上的改动**没有真复核时，两个 pins 检查器必须 rc≠0**，不得因任何自我声明放行。`--write --basis` 只接受两种输入：五要素齐全的非同源复核记录，或固定字面量 `无复核声明（不构成认可，不放行）`。后者只登记事实，**不放行**。
2. 因此，钉扎面改动未复核时**只能以 `git commit --no-verify` 提交**，并携带 `Hook-Bypass: pin-review-debt`、`Hook-Bypass-Reason:` 与非空 `Hook-Bypass-Items:`（格式见 3.5.1）。
3. 每次 `--no-verify` 必须在 `TODO.md` 新建一条到期项、并在 `scripts/no-review-declarations.json` 对应对象下登记，两处都须含：**改动对象**（`key`）、**缺哪份复核**（`missing_review`）、**到期里程碑**（`due`）、**责任人**（`owner`）。**不得批量豁免**：一个提交豁免多个对象时，每个对象各占一条登记，`Items` 列全部 T 编号；不得用“同批多个对象”折成一条。
4. 登记表由**两个 pins 检查器**（`check_checker_pins.py` 与 `check_spec_pins.py`）各自在加载登记表时机械交叉校验：登记项必须是受保护对象、字段齐全、已存在合格复核却仍登记即报错。另由 `scripts/check_ledger_invariant.py` 校验不变量：台账两组键集合必须恰好等于两个 pins 中仍无复核声明的对象集合（多、少、组别错位都报差集，ADR-0026）。`check_state.py` **不**做这项校验（它只核对 `pin-review-debt` trailer 与 `TODO.md` 到期项的存在性）。任一侧校验失败，对应检查器 rc≠0。
5. `--no-verify` 只跳过钩子，不改变 `check_checker_pins.py` / `check_spec_pins.py` 在发布前与每次 pre-commit 复跑中的 rc≠0 事实。**“已提交”不等于“已认可”**：登记项在 `due` 之前未补复核，应冻结本通道——但到期判据本身尚未实现（T-159 已按现状关闭，见 3.5.2；登记表为空时无到期对象，再现登记另启），现阶段由人工按 `TODO.md` 核对。

**规格区段「逐字比较」的归一化范围（T-162，2026-12-30 批次 0338）**：`scripts/check_spec_pins.py` 的 `section_text()` 在比较前逐行 `rstrip()` 去掉行尾空白，并裁掉区段首尾空行（整文件模式另去首尾换行）；行内字符、缩进与行序均不归一化。`METHOD#A.2` 另按 `validation/reviews/2026-11-15-a2-comparison-scope.md` 只排除那一条固定模板签收行。除上述范围外即为逐字节比较；本次只补口径说明，脚本未改。

**与既有机制的关系**：不新造豁免登记体系——沿用 3.5.1 的 trailer 留痕与 `TODO.md` 到期项，另加一份数据文件（`scripts/no-review-declarations.json`，不进内容钉扎、按 ADR-0026 校验键集合不变量）承载“哪个对象缺哪份复核”。三者分工：trailer 记录“哪个提交绕过了钩子”，TODO 记录“谁在什么时候补”，登记表记录“哪个对象当前无复核”。

#### 3.6 缺口台账与裁定（临时机制；正文已上收）

**依据**：`adr/0012-gap-ledger-and-adjudication.md`；冻结依据 `adr/0028-gap-ledger-freeze-and-runtime-exception.md`。台账仍为 `GAP_LEDGER.md`（**已转只读**），检查器仍为 `scripts/check_gap_ledger.py`（**已冻结**：移出 `.githooks/pre-commit` 与 `check_state.py` 的调用链，仅作历史核查工具手工运行）。提交前检查器清单与顺序以 `.githooks/pre-commit` 与 `scripts/README.md` 为准。**7.7 明文例外仍为硬约束**：凡影响运行期判定结果的缺口不得降级，必须按原等级裁定。

本节原有规则正文已按本文件开头的约定上收至执行层，**编号保持不变**，引用时以新文件为准：

- `spec/GAP_LEDGER_MECHANISM.md`：原 §3.6、3.6.1–3.6.6（登记入口、分级与停留上限、例行裁定点与到期后果、处置出口、机械核查与撤除条件、关闭证据同源性）。
- `spec/VALIDATION_CHAIN.md`：原 §3.6.7–3.6.8（A.2 改动的非同源签收、验证权绑定）。

本节不再承载机制细节；机制终态为**冻结**（ADR-0028），按 `spec/GAP_LEDGER_MECHANISM.md` 的 3.6.5 执行；该节的撤除条件已判定不可达、撤除动作不执行。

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
├── GAP_LEDGER.md                   # 缺口台账（临时机制，机制正文见 spec/GAP_LEDGER_MECHANISM.md）
├── REFERENCE_LEDGER.md             # 出口 2 引用登记表（批次 0197 建立）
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
│   ├── GAP_LEDGER_MECHANISM.md     # 缺口台账与裁定机制（原 AGENTS 3.6–3.6.6；临时机制，ADR-0012）
│   ├── VALIDATION_CHAIN.md         # 验证权绑定与 A.2 非同源签收（原 AGENTS 3.6.7–3.6.8，ADR-0014）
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
│   │   ├── runtime-config.schema.json     # 运行期配置实例（CFG-01～CFG-19）的准入 schema
│   │   └── runtime-config-lock.schema.json # 配置摘要与变更历史（config.digest/item_digests）的准入 schema
│   ├── resolver.md                 # 单层解析规则 + 多层合并语义（定义但不启用）+ PACT 适配节
│   └── examples/
│       ├── construction.pm-contract.yaml
│       └── software-engineering.pm-contract.yaml
│
├── knowledge/
│   ├── anchored-entries.jsonl      # 本体条目（term/definition/relations/grounding_ref）
│   ├── glossary-usage.json         # 术语使用位置基线（check_glossary_usage.py 生成）
│   ├── retrieval-testset.jsonl     # C1 检索召回率测试集（36 条查询；批次 0218 冻结为基线，只增不改）
│   ├── holdout-testset.jsonl       # C1 留出集（18 条 paraphrase 查询；批次 0241 预注册冻结，只增不改）
│   ├── validation-testset.jsonl    # C1 验证集（18 条 paraphrase 查询；批次 0244 预注册冻结，只增不改）
│   ├── concept-bridges.jsonl       # C1 概念桥接表（60 行冻结，批次 0245 预注册，只增不改；ADR-0042）
│   ├── confirmation-testset.jsonl  # C1 确认集（18 条 paraphrase 查询；批次 0247 预注册冻结，只增不改；ADR-0043）
│   ├── fresh-testset.jsonl       # C1 第 5 套验收集（72 条 paraphrase 查询；批次 0298 登记＋落盘，只增不改；ADR-0046）
│   ├── fresh8-testset.jsonl       # C1 第 8 套验收集（72 条 paraphrase 查询；批次 0317 登记＋落盘，只增不改；ADR-0052）
│   ├── fresh9-testset.jsonl       # C1 第 9 套验收集（72 条 paraphrase 查询；批次 0325 登记＋落盘，只增不改；ADR-0055）
│   ├── fresh10-testset.jsonl      # C1 第 10 套验收集（72 条 paraphrase 查询；批次 0329 登记＋落盘，只增不改；ADR-0056）
│   ├── methods/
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
│   ├── pre-commit                  # 提交前检查器 + 原型样例/关键扫描（清单见 scripts/README.md）
│   ├── commit-msg                  # 提交阶段：校验 Release-Target 待发布声明（批次 0186，T-129）
│   └── pre-push                    # 推送阶段：严格校验发布 tag（批次 0186，T-129）
│
├── scripts/
│   ├── README.md                   # 辅助脚本目录说明
│   ├── check_glossary_sync.md      # GLOSSARY/JSONL 同步检查规格
│   ├── check_ledger_landings.py    # 来源编译落点检查（可运行）
│   ├── check_anchors.py            # 锚点解析与校验（可运行）
│   ├── anchor_baseline.json        # 规则/来源文本块的指纹基线
│   ├── check_no_raw_material.py    # 原始资料/OCR/成段原文的阻断式检查（可运行）
│   ├── check_changelog_archive.py  # CHANGELOG 滚动归档字节守恒五项核对（可运行）
│   ├── check_gap_ledger.py         # 缺口台账结构、覆盖、到期与暂存同步检查（可运行）
│   ├── check_three_table.py        # 正文 ↔ 判定列 ↔ 输入 schema 三表机械对照（可运行）
│   ├── check_clause_basis.py       # 条款依据逐字提取比对（可运行）
│   ├── check_coverage_gate.py      # A.2 每子句 1 正 1 负的覆盖矩阵闸门（子句级取证，可运行）
│   ├── check_checker_pins.py       # 检查器哈希登记（全仓 .py + 自身 + pre-commit）与验收快照漂移检测（可运行）
│   ├── check_ledger_invariant.py   # 台账键集合不变量校验（ADR-0026；含 --self-test，可运行）
│   ├── check_spec_pins.py          # GRAMMAR/A.2/A.1/schema 整文件/coverage 指纹与复核记录绑定（可运行）
│   ├── check_dependency_pins.py    # 外部校验依赖三重指纹（ADR-0019，可运行）
│   ├── config_codes.py             # 配置层错误分类、配置摘要与配置 schema 自检（可运行）
│   ├── checker-pins.json           # 检查器脚本 sha256 与 basis 登记
│   ├── spec-pins.json              # 规格区段指纹登记（区段数量以该文件为准）
│   ├── dependency-pins.json        # 外部校验依赖版本、wheel sha256 与安装树登记
│   ├── estimation-calibration.json # 估算校准数据：批次锚、D6 锚、阶段计划/实际/偏差（见 spec/ESTIMATION_METHOD.md）
│   ├── no-review-declarations.json # 钉扎面无复核例外登记（键集合不变量校验，ADR-0026；见 3.5.3）
│   ├── test_check_table_mutations.py   # A.2 固定变异集 + 签收正负例（可运行）
│   ├── test_coverage_gate.py       # 覆盖闸门四条负例（可运行）
│   ├── test_checker_pins.py        # 检查器绑定 CP01–CP25 正负例（可运行）
│   ├── test_dependency_pins.py    # 依赖指纹检查器正负例（可运行）
│   ├── test_spec_pins.py           # 规格区段绑定正负例（条数以该文件为准，可运行）
│   ├── test_state.py               # STATE 对账脚本正负例（可运行）
│   ├── test_method_consistency.py  # check_method_registry.py 的 5 变异负例（可运行）
│   ├── test_method_p6.py           # check_method_p6.py 的 4 变异负例（可运行）
│   ├── check_glossary_usage.py     # 术语使用位置生成与陈旧引用校验（可运行）
│   ├── check_method_registry.py    # 方法注册表与声明一致性（T-071；非门禁、不进 pins，可运行）
│   ├── check_method_p6.py          # META 第 4 条格式与 P1–P6 覆盖（T-072；非门禁、不进 pins，可运行）
│   ├── validate_ontology.py        # 本体与 SHACL 形状校验，含逐形状负例矩阵（可选依赖）
│   ├── build_dist.py               # 技能分发包构建工具（非检查器，不入门禁；产物 dist/ 已 gitignore）
│   ├── retrieve_knowledge.py       # 知识条目检索通道（term/method_name/scenario；非检查器，不入门禁、不进 pins）
│   ├── check_unusable_at_small_scale.py  # unusable_at_small_scale 标记与 C1 阈值判定一致性（非门禁、不进 pins，可运行）
│   ├── check_concept_bridges.py    # 概念桥接表冻结锁维护检查（非门禁、不进 pins、不接钩子，可运行；ADR-0042）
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

树外注：`dist/` 为 gitignore 的构建产物目录（由 `scripts/build_dist.py` 从 git 跟踪文件生成，不入库、不列入本树）。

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
| `spec/GAP_LEDGER_MECHANISM.md` | 交付方 | 台账机制调整（临时机制） | CHANGELOG；撤除按 3.6.5 |
| `spec/VALIDATION_CHAIN.md` | 交付方 | 验证链、签收与检查器绑定规则调整 | 结构性变更需 ADR |
| `contracts/` | 交付方 | 槽位定义变化、样例更新 | 结构性变更需 ADR |
| `knowledge/` | 任何执行者 | 条目新增/变更（受 `CONSTITUTION.md` 第 2、3 条约束） | 随来源治理 |
| `ontology/` | 交付方 | 自建本体的内容与格式（受 `CONSTITUTION.md` 第 13.6 条约束） | CHANGELOG（内容/格式）；提升为来源或编译方法时需 ADR |
| `adr/` | 任何执行者 | 治理决策发生 | 状态 `proposed` 即时登记，`accepted` 需人类责任方 |
| `validation/` | 交付方 | 规则变化时由 `spec/COMPILATION_META.md` + 启用的方法声明重建 | 随规则演进 |
| `validation/test-cases/` | 交付方 | 用例新增/修正 | 随用例更新 |
| `scripts/` | 交付方 | 脚本规格变化；新增/修改检查器须同步接入 `.githooks/pre-commit`、`scripts/README.md` 与 `check_state.py` | 随规格更新 |
| `scripts/README.md` | 交付方 | 脚本清单、门禁与维护期核查清单变化 | 随规格更新 |
| `.githooks/` | 交付方 | 钩子接线与发布路径判定变化 | 发布路径判定变化时随 CHANGELOG；改变判定语义时需 ADR |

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

**与缺口台账、既有检查器的关系**：这不是一套平行机制。缺口台账记录“规则正文 ↔ 判定列”的语义不一致（入口见 3.6）；术语使用位置检查记录“术语条目 ↔ 仓库实际引用”的引用完整性。前者需要人工裁定，后者完全机械；后者仍由 `check_state.py` 在发布前调用，前者（缺口台账）已按 ADR-0028 冻结、不再接入 `check_state.py`。两者均遵守“改动同批更新、命中即阻断”的纪律（冻结对象仅限手工核查）。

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
4. **提交前门禁固定 5 条**（批次 0170 起，ADR-0029 甲一）：`test_pm_runtime.py`、`check_no_raw_material.py`、`check_checker_pins.py`、`check_spec_pins.py`、`check_ledger_invariant.py`（顺序与逐字命令见 3.5 门禁段与 `.githooks/pre-commit`）。其余检查器（`check_anchors.py`、`check_ledger_landings.py`、`check_three_table.py`、`check_coverage_gate.py`、`check_glossary_usage.py`、`check_state.py` 等）与 `validation/checker-prototype/checker.py` 的原型快检（69 条样例、`--aggregation-order`、`--missing-key-sweep`、`--null-sweep --quick`、`--nested-missing-sweep`、`--enum-sweep`）退出门禁，转维护期按需运行（时机见 `scripts/README.md`）。本仓库已提供 `.githooks/pre-commit`，每个克隆需自行执行 `git config core.hooksPath .githooks` 启用；未启用钩子的部署必须在 `git add` 前手工逐个运行门禁 5 条，等价命令见 `scripts/README.md`。
5. **检查器命中即停止提交**，不得用 `--no-verify` 绕过。唯一的例外是 3.5.3 的钉扎面未复核例外，该提交必须携带 `Hook-Bypass: pin-review-debt` + `Hook-Bypass-Reason:` + `Hook-Bypass-Items:`，并在 `TODO.md` 与 `scripts/no-review-declarations.json` 逐对象登记到期项；该通道按 3.5.2 的钉扎面撤除条件关闭（`TODO.md` T-149）。发布路径自批次 0186 起不再使用 `--no-verify`（改用 `Release-Target` + `.githooks/commit-msg` + `.githooks/pre-push`，见 3.5.2 与 `TODO.md` T-129）。确需新增其他例外（例如将来要提交一张合法图片资产），走 ADR 并在检查器中登记路径豁免，而不是删除规则或放宽阈值。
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

### 9. 两条腿工作法与复核循环

**适用范围**：任何改动钉扎面（3.5.3）或需要非同源复核的批次。本节是执行约定，**不新增豁免通道**，不改变 3.5.1、3.5.3、3.6.6、3.6.8 的任何语义；与既有条款冲突时，以被引用条款为准。触发判定见 9.6。

#### 9.1 两条腿

- **执行腿**：改仓库、跑检查器、按 3.5 提交、把复核记录逐字转写为 `basis`、关闭到期项。执行腿可以读复核产物，但不得改其结论，也不得替复核方补写证据。
- **复核腿**：只读取证，不写仓库、不落 `basis`、不改判据、不调期望值。产物落在仓库外的**持久**位置（3.6.6），`/tmp` 不算。
- **分单**：每轮两张单，执行单与复核单分开成文、分开运行；执行方不得同时充当本轮复核方。
- **非同源**：按复核方或会话是否独立判断，不以模型型号、是否支持指定子任务模型判断。

#### 9.2 固定顺序（不可颠倒）

1. 出执行单：锁定工作区、分支、对象、基线候选、期望计数与停点。
2. 执行腿实施；钉扎面未复核时按 3.5.3 以 `--no-verify` 提交，并携带 3.5.1 的 `Hook-Bypass` / `Hook-Bypass-Reason:` / `Hook-Bypass-Items:`。
3. 以该提交（或指定的 HEAD 祖先）为基线出复核单，运行复核腿。
4. 复核腿产出六项齐全的记录：`非同源复核：`、`复核产物：`、`sha256：`、`复核基线：`、唯一精确等值的 `区段：`、行尾结论词。
5. 执行腿只**逐字转写**该记录为 `basis`，落盘前用对应 pins 检查器的 `valid_basis()` 回灌为真，同批删除 `no-review-declarations.json` 的对应条目。
6. 复跑检查器，按 3.5.3 关闭到期项。

**为什么不能先复核后落 `basis`**：`basis` 的 `复核基线` 必须是仓内已存在的提交，且该处区段内容须与当前逐字一致（3.6.8）。因此只能“先提交（带令牌）→ 以该提交为基线复核 → 重冻补 `basis`”。反过来做会结构性失败，不是流程偏好。

#### 9.3 复核记录与产物

- 3.6.8 称“五要素”，但实际列举六项；本节按实际校验的**六项**书写（末项为行尾结论词）。旧称不改变校验语义。
- 产物内 `区段：` **恰好一次**，且逐字等于 `key`；结论词只能是 `认可` / `通过` / `实质收敛`，该行结论词后只能是行尾或 `；`/`。`，不得跟括号或补充说明；否定结论写 `不认可`，不得落 `basis`。
- 产物不得自指自身 `sha256`；哈希由执行腿用 `sha256sum` 记入同名旁文件或 `basis`。
- 复核产物可用于 `basis` 落盘，**不等于**可用于缺口关闭。缺口关闭证据仍按 3.6.6，只能写 `外部复核：<路径>；sha256：<64 位十六进制>；基线：<提交号>`，且不得由执行方转录。
- 复核腿判“不认可”时，执行腿不得以任何理由落 `basis`；应开新一轮执行，并按 3.5.3 新建到期项。

#### 9.4 停点与轮次边界

- 执行单必须写显式停点，至少覆盖：环境或分支不符、基线与当前内容不一致、期望计数不符、检查器出现预期之外的错误、出现需要裁决的新事实。
- 命中停点即停：不改期望值、不降判据、不修检查器、不落 `basis`；把实测值交回出单人。
- 执行单信息遗漏或中途需要裁决时，**只重写受影响对象**的复核单，不整体作废；其余对象已产出的合格记录继续有效。
- 每轮 `--no-verify` 必须按 3.5.3 第 3 条新建到期项，不得复用上一轮的 `T-xxx`。
- **关闭时序**：`check_state.py` 只把 `Hook-Bypass-Items` 与**同一 HEAD 提交中的 `TODO.md` 快照**对齐（T-207），不再对照工作区；因此「关闭上一绕过提交引用的到期项」可在下一批直接完成，无需插入过渡批。工作区那份在提交之后才生效。

#### 9.5 与既有条款的口径边界

- 本节不产生第三种绕过理由；`--no-verify` 仍只允许 3.5.3 的钉扎面未复核一种（发布引导通道已于批次 0186 撤除，见 3.5.2）。
- “复核记录合格”与“缺口可关闭”是两把锁：前者由两个 pins 检查器判，后者由 3.6.6 判；不得用前者替代后者。
- 引用形态缺陷（如 `check_anchors.py` 报的缺失文件锚点）属独立技术债，须单独登记与修复，不能作为复核循环的豁免理由。
- 原 `AGENTS.md` §3.6.1–3.6.6 已迁至 `spec/GAP_LEDGER_MECHANISM.md`，§3.6.7–3.6.8 已迁至 `spec/VALIDATION_CHAIN.md`；编号保持不变，路径以新文件为准。

#### 9.6 复核触发标准

本节回答「什么时候需要哪一级复核」，只新增触发判定，不新增豁免通道。依据：人类责任方 2026-12-13 裁定原文「按此方案落地」（CHANGELOG 批次 0213）。

##### 9.6.1 判定原则

复核的必要性 = 改动影响判定结果的程度 × 产出正确性能否机械验证。对判定结果影响越大、正确性越难机械验证的改动，复核级别越高；反之越低。

##### 9.6.2 三级触发表

| 级 | 触发条件 | 要求 |
|---|---|---|
| L1 必复核 | ① 钉扎面改动（3.5.3 现行通道）；② 判定语义改动：`validation/checker-prototype/checker.py` 的判定逻辑、原因码、verdict 分支，`spec/methods/deterministic-checker.md` 判定列，A.1 样例期望值；③ 立法层实质变更 | 两条腿全流程：非同源复核方、六要素记录、`basis` 逐字转写（按 9.3） |
| L2 抽查复核 | ① 检查器本体非语义改动（输出格式、扫描基准等）；② 运行期工件 schema 的 `x-checks`/正负例；③ 判据口径改写（ROADMAP 出口类，依已 accepted ADR 的落地改写） | 对账式：复核单抽查关键 diff + 独立复跑，结论记 CHANGELOG，不落 `basis` |
| L3 免复核 | ① 状态迁移/裁定行转录（验收判据即逐字一致）；② 纯登记（CHANGELOG/TODO/ERRATA 注记）；③ 构建工具、gitignore、指针类；④ 只读取证单 | 以单据验收判据为准，报告留痕 |

##### 9.6.3 边界规则

1. 一轮混合多级时按**最高级**定。
2. PM 出单时必须在单据抬头**显式标注本轮复核级别**（抬头字段「复核级别：L1/L2/L3」）；未标注时执行方按停点处理——报缺失，不自行判级。
3. 「免复核」不等于「免验收」——验收判据照旧。
4. 本标准只新增触发判定，**不改变** 9.1–9.5 的任何语义：非同源定义（9.1）、固定顺序与六要素（9.2、9.3）、停点纪律（9.4）、口径边界（9.5）原样。

##### 9.6.4 与既有条款的关系

- 第 9 条「适用范围」句已补指针「触发判定见 9.6」，原句其余文字不动。
- 钉扎面通道（3.5.3）仍是 L1 的子集，两者不互斥：钉扎面改动既按 3.5.3 留痕与登记到期项，也满足本节 L1 的两条腿要求；本节不放宽 3.5.3 的任何硬规则。

#### 9.7 硬阻断治理：角色边界与交付纪律

本节为立法层硬规则，与 9.1–9.6 并行，不放宽旧条。依据：人类责任方 2026-12-27 裁定行逐字「采纳硬阻断」（出单裁定「批准1、2」）→ ADR-0050（`adr/0050-hard-block-governance.md`）；并引 pm-hardblock-adoption-0308.md（sha256 d99bf435b1c4dfd8db5215f2a642ed81a30455a98149cdbcb99c4ac157d674bd）。

- **H1 环境只读隔离**：执行方/复核方的可写面仅限各自证据目录、`/tmp/**` 与执行单获批的仓库文件；`task-briefs/**`、`round157-artifacts/pm-*`、`pm-acceptance*`、`l1-*`、`accept*` 对非 PM 会话一律禁写；每份 PM 执行单/L1 单头部必带「角色边界卡」逐项写明只读、只写、禁写面；平台级沙箱写白名单由环境方按角色配置。
- **H2 角色不可自派生**：执行方不得派生 subagent、不得委托他人代写治理文书；L1 复核仅由 PM/人类在独立会话直接派发，复核会话亦不得再派生；独立性自证以会话 ID／agent ID＋派发记录为据；执行报告不得含 PM 核收／L1 复核单模板段落或代跑 PM 复测输出。
- **H3 时序硬门＋交付即锁**：执行批默认只 commit 不 push，推送由 PM 在同号 L1 通过＋PM 核收后执行或另出推送批；执行报告交付即终止会话，不得续写、不得弹窗请求下一批；下一单一律由 PM 另行出具。
- **H4 写入审计**：PM 首次核收前必做日志作者核验；非 PM 会话写入的 `pm-acceptance*`、`task-briefs/**`、非 PM 派发的 L1 单/报告、`accept*` 一律无效并记入违规台账（append-only）；平台级非 PM 写入拒绝/标红由环境方落实。
- **H5 越权零追认**：越权即本批治理链条冻结、该批不推进、越权文书零追认；技术成果默认不沿用，须由全新执行方在干净基线上重做；同一执行模板/代理再犯，不得再向其派发治理批。
- **H6 模板与引用面硬化**：PM 执行单/L1 单统一前置「角色边界卡」；执行报告模板删除 PM/L1/核收段；PM 核收与 L1 单仅 PM 会话出具并带出具会话字段与 sha 侧车；复核单只引 PM 自己的核收/合规记录、执行单、执行报告与仓库对象；命名偏差按 O-PM-1 在报告登记可接受；禁用「自证即生效」措辞。

**角色边界卡必含五项**：

1. 独立资格自证（含会话/agent ID、非既有会话及其派生）；
2. 禁派生 subagent/委托；
3. 只读写面与禁写面清单；
4. 交付即止（不得推下一批/弹窗请求）；
5. 无效件隔离（列明或指向 PM 合规记录）。

**落地状态**：PM 侧规则自 2026-12-27 生效（首例：0308 同号 L1 重审单）；平台级 H1/H4 待环境方配置；执行批默认只 commit 不 push；执行报告不得含 PM/L1/核收段。
