# ADR-0043: C1 概念桥接预注册 L1 阻塞项修订（取代 ADR-0042 治理条款）

- **状态**：accepted
- **日期**：2026-12-17
- **决策者**：人类责任方
- **裁定**：2026-12-17 人类责任方对第 126 轮 L1 复核 F7 裁定「采用 paraphrase 口径并披露」；对 F1–F6、F8 要求按 L1 复核意见修复后重新提交同号 L1 非同源复核。
- **裁定行（逐字）**：「采用 paraphrase 口径并披露」（2026-12-17 人类责任方对 F7 所选选项文字；对 F1–F6、F8 的处置为按 L1 复核意见修订后重新提交同号 L1 非同源复核，无其他逐字引语）。
- **serves_charter**：服务于 C1（小模型可用）——修复批次 0245 预注册治理文书并再冻结；不修改 C1 承诺句与检查句，不改 `CHARTER.md`，不宣称 C1 达标。
- **grounding_refs**：无（治理自身的决策）。
- **affected_files**（恰 3 个，与批次 0246 提交 `git show --numstat` 完全一致）：
  1. `adr/0043-c1-concept-bridges-prereg-amendment.md`（本 ADR，新建）；
  2. `adr/0042-c1-concept-bridges-prereg.md`（仅状态行 accepted→superseded，正文不改）；
  3. `CHANGELOG.md`（清理批次 0245 理由短句 + 末尾追加批次 0246 事实条目）。

## 背景

因为批次 0245 的 ADR-0042 治理条款缺少第 126 轮执行单 §6 要求冻结的多项必备条款并含 1 处事实错误（第 126 轮同号 L1 非同源复核 `review-artifacts/r126-batch0245-l1-review.md` 结论「不认可」，阻塞项 F1–F8），预注册验收无法被正确执行：停机规则五要素、非宣称口径与生效前置、钉扎面复核要求节、「结果」「影响」与跟进事项、第四集 query schema/ID 前缀预注册信息缺项或不完整（F1–F3、F5、F6），`derived:variant` 组成描述与表实测不符（F4），全量 value 机械碰撞需口径裁定与披露（F7），CHANGELOG 批次 0245 含与 ADR 重复的理由短句（F8）。第四集撰写与复测因此无法启动。批次 0245 的技术资产（label_zh、桥接表、检查器、默认等价、门禁）经该 L1 实测全部通过，不需要重新冻结。

## 决定

本 ADR 取代 ADR-0042 的治理条款并补齐 F1–F6、F8 修订，同时确认 F7 的 paraphrase 查重口径与披露；批次 0245 的技术资产不重新冻结、不修改。

### 技术资产不变（逐项，实测哈希）

- `knowledge/concept-bridges.jsonl` 60 行，表 sha256=`1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432`；
- 语义源锁=`4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098`；
- `label_zh` 9 条、`scripts/retrieve_knowledge.py`（默认关闭、默认输出逐字节等价）、`scripts/check_concept_bridges.py` 均不改；
- 三套冻结测试集（主/留出/验证）不改；`CHARTER.md`、标记、TODO 不改；T-254 保持 `open`。

### 引用旧编号

ADR-0042 状态改为 superseded，其技术冻结内容（第 1–5 节：label_zh、桥接表、检索机制、哈希锁、检查器）由本 ADR 原样承接，治理条款以本 ADR 为准；ADR-0042 原文保留作为历史记录（含第 58 行 F4 事实错误的历史原文，不回改；更正以本 ADR「F4 桥接表来源组成更正」节为准）。

### F1：阈值控制停机规则（完整五要素，逐字冻结）

1. **达标即停并转落地**：第四集命中 ≥17/18（=0.9444，≥0.9 口径甲）即停，不得再用该集调参，转入落地程序（更新 `CHARTER.md`、标记复评、切换默认模式等须另立轮次并走 L1 非同源复核）；
2. **未达标不得宣称/落地**：未达阈值即停，不得宣称 C1 达标、M6 closed、语义检索或改进有效，不得落地任何默认行为/标记/CHARTER 改动，报告并交人类裁定；
3. **不得同集迭代调参**：不得在同一已曝光测试集上增删桥接/改权重/改匹配排序/改归一化/改字段或任何逐查询特判；
4. **换全新未见集重新预注册继续**：未达标后若继续，必须换全新未见集，先冻结资源与规则（预注册）再独立撰写、再只读验证；**不设固定尝试次数上限**（阈值控制停机，不以重试次数封顶）；
5. **已曝光集永久降级**：任何已曝光测试集永久降级为回归/开发用途，不得作为达标宣称依据。

### F2：非宣称口径与生效前置

- 本预注册及第四集复测均不宣称：C1 达标、M6 closed、语义检索能力、改进有效；
- 不改 `CHARTER.md`、不改 `unusable_at_small_scale` 标记、不改三套既有测试集；
- 达标后任何落地改动（CHARTER/标记/默认模式/新 ADR）须另立轮次并走 L1 非同源复核；
- **本 ADR 与批次 0245 预注册须经第 127 轮同号 L1 非同源复核通过后方生效；未通过前不得宣称预注册生效、不得撰写 `knowledge/confirmation-testset.jsonl`、不得用桥接模式对任何测试集运行评测。**

### F4：桥接表来源组成更正（实测事实）

更正 ADR-0042 第 58 行的事实错误，正确组成为：`derived:variant` 22 行 = 16 个本体词变体（AIActor/Accountable/Actor/Assertion/Commitment/Constraint/Contract/Deliverable/HumanActor/LegalEntity/Outcome/Project/ProjectCharter/Responsible/Subject/TailoringRecord）+ 4 个缩写（EVM、RFP、RFQ、SOW）+ 2 个英文全称（Request for Proposal、Statement of Work）；**WBS、PERT、EVA 不在 `derived:variant`**，而在 `derived:term-split`（该来源共 10 行，另含主名/括号片段表面：项目章程制定、三点估算、procurement process、采购流程、验收与缺陷处置、风险登记与评估、状态报告与偏差升级）。其余来源行数保持实录：`derived:term-split`=10、`derived:def-phrase`=13、`derived:label-zh`=9、`manual:curated-alias`=6（≤30）；总 60 行、24 条目全覆盖。

### F6：第四集预注册协议（完整）

- 路径 `knowledge/confirmation-testset.jsonl`（本轮不创建；须本 ADR 经 L1 通过后再另立撰写轮次）；
- 非同源独立会话撰写，只读三个定义文件（`GLOSSARY.md`、`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`）；不得读桥接表、检索脚本、三套既有测试集、探针产物与任何失败诊断；不得迎合检索规则；
- 口径甲：18 条目各 1 条 paraphrase 查询，每查询取前 3 候选、条目级召回；impasse 计入报告不计入分母；
- **query schema 沿用既有 6 字段：`query_id`、`key`、`value`、`expected`、`derivation`、`track`；ID 前缀沿用既有约定并在后续撰写单中预注册（本 ADR 不锁定具体前缀字符，由撰写单先行写明后再撰写）**；
- 阈值 ≥17/18=0.9444；阈值控制停机五要素见 F1 节；旧三集回归底线主 ≥15/18、留出 ≥16/18、验证 ≥9/18，标记不新增（复评须人类另行裁定并走 L1）。

### F7：泄漏审计口径与披露（按人类裁定固定）

- 口径：防泄漏机械查重沿用第 121/122 轮同口径——仅对照三套冻结测试集的 `paraphrase` 查询 `value`（NFKC+casefold 双形态取严，LCS≤6 且无全等）；实测 `surface` 与 `evidence` 对 paraphrase 均 **0 行超阈值、0 行全等**。
- 披露（如实转录第 126 轮 L1 复核第 4 节机械结果）：按三套测试集**全量 `value`** 机械核对，`surface` 有 14 行 LCS>6、`evidence` 有 28 行 LCS>6、`surface` 有 11 行与主集 `value` 归一化后全等；全部命中只在主集 `knowledge/retrieval-testset.jsonl` 的 exact/derived 术语/派生行，对留出集、验证集全量 0 命中。原因：桥接表由三个定义文件派生，exact/derived 查询本身即术语查询，属术语同形并非读取测试集泄漏；无读取/复制测试集证据。
- 处置：本表不因全量口径碰撞调整，60 行与哈希不变；上述 paraphrase 口径与全量披露同时写入本 ADR，作为后续 L1 复核与第四集验收的固定口径。

## 钉扎面与复核要求

- 本批 3 路径均不在 `scripts/checker-pins.json` 与 `scripts/spec-pins.json` 内；不改 `.githooks` 任何钩子；不新增门禁；`check_concept_bridges.py` 仍为维护期检查器（非门禁、不进 pins、不接钩子）。
- 因新增 accepted ADR、修改既有 ADR 状态并冻结语义桥接预注册条款，按 `AGENTS.md` 9.6 属立法层支撑变更，于提交后另派第 127 轮同号 L1 非同源复核；未复核通过前不得宣称预注册生效，不得宣称 C1 达标、M6 closed、语义检索或改进有效。
- 本 ADR 不引入未登记来源或术语；理由只登记在 ADR-0043，`CHANGELOG.md` 批次 0246 只记批次、文件与实测事实，不重复叙述「为什么」；历史批次 0245 条目中的理由短句按 F8 清理，事实与哈希不动。

## 考虑过的替代方案与拒绝理由

1. 保持 ADR-0042 原样仅补执行说明——拒绝：F1–F6 缺项仍在，不能启动第四集。
2. 直接回改 ADR-0042 正文并保留 accepted——拒绝：违反 `adr/README.md`「ADR 正文不回改历史结论」，且 `affected_files` 无法与提交 numstat 对齐。
3. 按全量 value 碰撞收紧重制桥接表——拒绝：人类已裁定 paraphrase 口径并披露；重制会删掉标准术语且触发哈希/语义源锁/检查器常量再冻结，无泄漏证据支撑。
4. 停机规则改为固定尝试次数上限（如仅 1 次）——拒绝：人类已明确选择阈值控制停机、不设尝试次数上限。

## 结果

- 正面：批次 0245 技术资产（label_zh 9 条、桥接表 60 行、检查器、默认逐字节等价、门禁 5 条）经第 126 轮 L1 非同源复核实测通过；本 ADR 补齐 F1–F6、F8 全部修订并固定 F7 口径与披露，治理条款再冻结。
- 负面：ADR-0042 文书缺项与事实错误致第 126 轮 L1「不认可」；第四集撰写与复测尚未启动；本 ADR 经 L1 通过前预注册不生效。

### 需要跟进的事项

- T-254（保持 `open`）：跟进第四集撰写轮（本 ADR 经 L1 通过后另派非同源独立撰写）、只读复测（桥接模式 + 旧三集回归）、人类裁定与同号 L1 非同源复核；达标后落地改动须另立轮次。

## 影响

仅治理文书更正与 ADR 状态变更：不改技术资产哈希、不改三套测试集与 CHARTER/标记、不新增依赖、不改变默认检索行为；未生效前不产生任何对外能力宣称。
