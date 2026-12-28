# ADR-0056: 第 10 套 C1 验收集预注册（K 集 72 条 K-001–K-072；K3 闭卷避让协议；禁词 40＋label 锚点豁免；判定档 ≥40 字；查重池 288；主配置 --c1-v3 一次性 ≥44/48）

- **状态**：accepted
- **日期**：2026-12-28
- **决策者**：人类责任方（既有裁定）；执行：批次 0327 全新独立执行会话
- **依据行**：依人类 2026-12-28 对 0326 结果处置裁定「换集＋新预注册（ADR-0056，第 10 套）」及三参数裁定（① K2 允许中文 label 锚点②判定档长度下限 ≥40 字③K3 闭卷池扩至 288）、以及同日对 PM 提请的「两条长 label（人类参与者 5 字、AI 参与者 6 字）与保留 LCS 上限冲突」的裁定「label 锚点豁免（推荐）」——计算两类 LCS 前先掩码查询中出现的 15 个允许 label，再按原阈值核对剩余文本。本 ADR 为既有裁定下的**执行性预注册，不新增人类裁定事项**；不修改 ADR-0051/0052/0053/0054/0055 原文与状态行。
- **serves_charter**：服务于 C1（小模型可用）——按 ADR-0044 F-2 的范围限定与分层口径，预注册冻结第 10 套未见验收集的规模、覆盖、路径与 ID 映射、键池口径、K3 闭卷避让协议（K2 修订为禁词 40＋15 label 锚点豁免〔掩码算法逐字冻结〕＋判定档长度下限 ≥40 字）、跨集查重池 288、判据与一次性验证程序（主配置 `--c1-v3`，ADR-0048 冻结 COMB3 参数；门槛与结构不变：72＝判定 48＋口语 24、≥44/48、口径甲 top-3 阈值 0.9、一次性 4 命令＋冒烟 4）；不修改 C1 承诺句与检查句；不修改任何既有测试集；不宣称 C1 达标。
- **grounding_refs**（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；sha256 为本执行会话开工实测并复核与 PM 实测一致，证据 `round157-artifacts/exec0327-baseline.txt`、`exec0327-k2-derived.txt`）：
  - `task-briefs/batch0327-adr0056-tenth-validation-set-prereg.md`（136 行 28987 B，本批执行单，同目录 `.sha256` 侧车 `sha256sum -c` 通过）sha256 6572c4e6d736138df9ec7e707e5546b495c3be4a422a12bbee5ff006209e6b9d；
  - `adr/0055-c1-ninth-validation-set-prereg.md`（221 行 27361 B）sha256 0f6e17497c59cc17ccf2b1cca75f1f4c36355e420654a3ecd5316a32df09bda3（决定一 K3/禁词 55/尾语 9 条原文；决定二第 2 款 J 表〔该文件第 87–158 行〕＝本 ADR K 表的逐行基准；决定三判据与统计披露）；
  - `adr/0052-c1-eighth-validation-set-prereg.md`（243 行 29469 B）sha256 07ceedf3fd879930699e42435aee2e2c8b8af23e9afd45c714666852f9160c71（决定二 K3 全文五款＝本 ADR K3 的承接基座）；
  - `adr/0053-corpus-enrichment-prereg.md`（142 行 22355 B）sha256 c58a967ee8638089df7c28b2aa4a4adcaf697fd9555860dff8d3dfadce112851（决定三预授权链与判据不变口径）；
  - `adr/0054-corpus-enrichment-scope-amendment.md`（74 行 11591 B）sha256 810e79ec6cfd47a75f8a17c469e61e96105d54196d3c54791fa59f166cabd40b（部分取代条款第 2/6 条：15/16 label_zh、编号让位先例）；
  - `adr/0046-c1-fifth-validation-set-prereg.md`（116 行 12525 B）sha256 155561fdf586b031a087b0178d1a564c82ff70af8f300521ec981d883fa9be2a（§4 条目字段文本定义、§5 预注册处置、§6 统计披露）；
  - `adr/0048-c1-retrieval-v3-freeze.md`（80 行 12955 B）sha256 d1117b39eeabf0255755980216f98fb2b4e0c0d155e5a13f99a0189de8fc57aa（v3 冻结 COMB3）；
  - `adr/0051-c1-seventh-validation-set-prereg.md`（225 行 26972 B）sha256 2c7c9a1ad43a6c069cf327fb2467be360e9e1973e5fd0eedcc6ef0c3f2d3bb87（§3 禁词原文、§4 禁用尾语 9 条、§6 判据）；
  - `knowledge/anchored-entries.jsonl`（16 行 11259 B，0322 冻结后未变）sha256 29d298cf0e88bf996ec1a3e0414c1c6f74c12319dc194e050b5cf8d7c6ed41e8；
  - `GLOSSARY.md`（804 行 78652 B，0322 冻结后未变）sha256 8131649d6ff6d45973d18c8e099e30cdab5f8f63f594d8e164f7b0879267afeb；
  - `knowledge/methods/registry-skeleton.md`（162 行 12595 B）sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb；
  - `round157-artifacts/pm-diagnosis-batch0326-regression.md`（仓库外，42 行 7194 B，不作达标依据）sha256 76cc1777f5bb49cc8beb235f78bd9b3e24cde8f88f70334bdb53427579161f31（0326 退步根因诊断，本 ADR 三参数＋豁免的事实依据）。
- **affected_files**（恰 3 个）：
  1. `adr/0056-c1-tenth-validation-set-prereg.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-301 一行，294→295 行，原 294 行逐字节不变，T-254 不动）；
  3. `CHANGELOG.md`（仅文末追加批次 0327 事实条目）。

## 背景

### 1. 现状与口径（如实登记）

- **C1 未达标**：第 9 套（J 集）一次性主配置 `--c1-v3` 实测 **37/48＝77.08%**（术语 21/32、方法 16/16；情境口语 15/24 仅披露）未达 ≥44/48，按 ADR-0055 决定三停机，一次性已消耗、永久退出开发与复验；第 5 套 42/48、第 8 套 42/48 均未达 ≥44/48，一次性已消耗、永久退出；第 6/7 套作废、永久降级；旧四套仅开发/回归用途，仅覆盖 18/24 检索条目、存在盲区且系统性乐观。冻结参数 v3 仅治理层生效，**不宣称 v3 有效**；M6 未 closed；T-254 open；v1.0.0/D6-v7 不变；manifest `release_state=development`。
- **退步根因**（引 PM 诊断记录 `round157-artifacts/pm-diagnosis-batch0326-regression.md`，如实转述不改结论）：K2 禁掉术语名与全部 label 锚点＋K3 池扩 216＋两类 LCS/尾语约束→查询更短更抽象（判定档均长 46.7 vs 第 8 套 61.5），与无语义字符 n-gram 通道不匹配；方法池 16/16 零退步，退步全在术语池；非执行事故、非通道退化、非 0322 补 label 所致。本 ADR 的三参数＋豁免即为对该根因的协议侧修正，**不宣称修正后必达 44/48**。
- **语料冻结面**（0322 后未变，本批开工实测与执行单一致，`exec0327-k2-derived.txt`）：`knowledge/anchored-entries.jsonl` 16 行 11259 B sha256 29d298cf0e88bf996ec1a3e0414c1c6f74c12319dc194e050b5cf8d7c6ed41e8；`GLOSSARY.md` 804 行 78652 B sha256 8131649d6ff6d45973d18c8e099e30cdab5f8f63f594d8e164f7b0879267afeb；`knowledge/methods/registry-skeleton.md` 162 行 12595 B sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb。`label_zh` 注册 **15/16** 条（Subject 无 label，缺口保留并继续登记）。
- **前批链**：0323 ADR-0055 预注册第 9 套 → 0324 撰写批 K3 闭卷交付 72 条（oracle 216 池版 `dafa467f…`）→ 0325 入库 `knowledge/fresh9-testset.jsonl`（72 行 32055 B sha256 85f9934f6cb69df53636db8c94db15c2be848f82875c3c8374a829bacb8a5881，本批仅度量未读正文）→ 0326 只读一次性验证 37/48 未达停机，执行→同号 L1（PASS）→PM 核收（ACCEPT）全链闭环并推送。本批开工基线 HEAD＝`origin/main`＝1f658b6a9c7fa084c26faf2db3996fb89e01a5db、porcelain 0、ahead 0。
- **冻结时点声明**：本 ADR 全部参数在未见任何第 10 套查询之前冻结——本批开工时 `knowledge/fresh10-testset.jsonl` 不存在；执行会话未读取任何测试集正文（含旧四套与第 5/6/7/8/9 套；对 `knowledge/fresh9-testset.jsonl` 与 `scripts/retrieve_knowledge.py` 仅 sha256/wc 度量）、未创建任何测试集、未撰写任何题面、未运行任何检索/计分。后续撰写、入库与一次性验证均在本预注册冻结（且同号 L1 复核通过、PM 核收）之后另批执行。

## 决定一：K3 协议与 K2 修订（禁词 40＋label 锚点豁免；不得沿用旧计数）

### 1. K3 适用范围与读面

- K3＝ADR-0052 决定二**全部条款**（K2 机械项＋闭卷避让门＋交稿硬门＋入库复跑＋口径声明），按本 ADR 修订后适用于第 10 套；旧集暴露面不扩大。
- 撰写方＝全新独立会话，未参与任何既有测试集撰写、检索机制开发与本轮预注册/复核/执行；**只读 3 个定义文件**（`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`、`GLOSSARY.md`）；禁读清单照 ADR-0055 决定一第 1 款（承 ADR-0052 决定二第 1 款：`scripts/**`、旧四套既有测试集、`knowledge/fresh-testset.jsonl`（第 5 套）、`fresh6-r157/**`、`fresh7-r157/**`、`fresh6/7/8` 目录、`knowledge/concept-bridges.jsonl`、`adr/**`、`CHARTER.md`、`TODO.md`、`CHANGELOG.md`、任何报告/诊断/历史轮次，及第 8 套 `knowledge/fresh8-testset.jsonl`、`fresh8-r157/**` 等第 8 套一切载体）**并增列第 9 套**（`knowledge/fresh9-testset.jsonl`、`fresh9-r157/**` 等第 9 套一切载体）。

### 2. 禁词由 55 改为 40 词（逐项列全；不得沿用旧计数）

依人类 2026-12-28 裁定①：15 个非空 `label_zh` 整体移出禁词面，允许在查询中出现（含整词）；仍禁英文术语名/方法编号/主名/`method_name` 整值与定义照抄。禁词＝原 55−15＝**40**。执行方已从冻结 JSONL/registry **独立提取核对**（`exec0327-k2-derived.txt`：16 术语行序、8 编号/8 主名/8 整值同单同序、40 词两两互异〔原文与归一形态〕、15 豁免 label 与 40 禁词无交集）：

1. **16 个术语英文名**（同 ADR-0055 决定一第 2 款第 1 项；anchored 行序）：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord；
2. **8 个方法编号**：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01；
3. **8 个方法主名**：三点估算（PERT）、WBS 工作分解、风险登记与评估、挣值分析、采购流程、项目章程制定、验收与缺陷处置、状态报告与偏差升级；
4. **8 个 `method_name` 整值原文**：三点估算（PERT：Program Evaluation and Review Technique）、WBS（Work Breakdown Structure，工作分解结构）、风险登记与评估（Risk Register and Assessment）、挣值分析（EVA：Earned Value Analysis）、采购流程（Procurement Process）、项目章程制定（Project Charter Development）、验收与缺陷处置（Acceptance and Defect Handling）、状态报告与偏差升级（Status Reporting and Deviation Escalation）。

命中判据不变：每条 `value` 中，上述 40 词**原文与 NFKC＋casefold 归一后均不得作为子串出现，双形态 0 命中**。

### 3. 15 个豁免 label（逐字列全＋字符长度登记）

取 `anchored-entries.jsonl` 的 `label_zh` 值原文（含其中空格；anchored 行序；长度按 Unicode 字符计，本批实测）：

1. 项目（2 字，Project）
2. 参与者（3 字，Actor）
3. 承诺（2 字，Commitment）
4. 交付物（3 字，Deliverable）
5. 约束（2 字，Constraint）
6. 成果（2 字，Outcome）
7. 断言（2 字，Assertion）
8. 问责人（3 字，Accountable）
9. 执行者（3 字，Responsible）
10. 人类参与者（5 字，HumanActor）
11. 法人实体（4 字，LegalEntity）
12. AI 参与者（6 字，AIActor；「AI」与「参与者」之间一个空格，逐字保留）
13. 合同（2 字，Contract）
14. 项目章程（4 字，ProjectCharter）
15. 裁剪记录（4 字，TailoringRecord）

**Subject 无 label**，该条目无锚点可用，缺口保留并披露。查询可含目标条目中文 label（含整词）；仍禁定义照抄（防照抄面由第 4 款掩码后 LCS 核对保持不变）。

### 4. 两类 LCS 的 label 锚点豁免（本次裁定，算法逐字冻结）

1. **掩码集＝上述 15 个 label 原文**；对每条 `value` 的**原文形态与 NFKC＋casefold 归一形态分别**执行：掩码集按字符长度降序（同长按 anchored 行序）排序，自左向右做**不重叠**子串命中，每处命中替换为**单个 U+0000（NUL）**断点字符（三定义文件与池文本均不含 NUL，掩码不引入新的连续匹配、不跨断点拼接）；归一形态下用归一后的掩码集同法处理。
2. 掩码后与所读 3 定义文件**全文（不掩码）**最大连续重合仍 **<6 字符**；与期望条目字段文本（不掩码；定义同 ADR-0046 §4：术语＝anchored-entries 该行整行＋GLOSSARY 对应条目块；方法＝registry-skeleton 对应 `#### M-` 条目块）最大连续重合仍 **≤4 字符**；双形态取严。**阈值不放宽，防定义照抄面不变。**撰写与入库核对均须按本 ADR grounding_refs 冻结后文本执行，不得按旧文本核对。
3. 跨集查重（<8）对草稿与池两侧同法掩码后计算；池 288 条均按旧 K2 撰写、15 label 双形态 0 命中（**入库批须机械验证并登记**），池侧掩码为无操作。
4. 集内完全重复判定按**原文 value**（不掩码）；`value` 不得含 U+0000（入库机械核对项）。
5. oracle 回显的一切连续重合读数统一按本掩码规则计算。

### 5. 长度与文风（裁定②＋沿 ADR-0055 原文）

- **判定档（K-001–K-048）每条 ≥40 字符（硬下限，新增）**；上限无硬上限、建议区间沿 ADR-0055「建议 30–120」（判定档实际建议 40–120）。
- **口语档（K-049–K-072）沿 ADR-0055 原文：每条 ≥20 字符、建议 30–120**。
- 长度按原文 value 计（含 label）。各条独立撰写、不套统一句式模板；同一条目的 2 条定义改写型须为不同句干/不同切入点的独立改写（互异，不得互为近乎重复）；口语型不得与定义改写型重复。
- 分档定义沿用 ADR-0044：定义改写型＝全句为概念/方法定义的特征改写、定义式设问收尾、无 S1–S3 特征（第一人称亲历、具体情境叙述、口语求助/选择疑问句）；情境口语型＝满足 S1–S3 任一。
- **禁用尾语 9 条逐字沿用** ADR-0055 决定一第 3 款（校对时 NFKC＋casefold 归一、忽略末尾标点后作后缀匹配，出现任一后缀即不合格，不得以标点/语序/全半角变体规避）：`概念指的是什么`、`这一概念如何定义`、`指的是什么`、`的做法指的是什么`、`应如何定义`、`如何定义`、`如何界定`、`指什么`、`是什么`。
- **跨集 <8 与集内无完全重复**：新集 72 条 `value` 与基准池 288 条（见决定二第 3 款）两两最大连续重合 **<8 字符**（Unicode、NFKC＋casefold 双形态取严，掩码规则同第 4 款），**≥8 阻断入库**；集内两两不得出现完全相同的 `value`（按原文 value）。
- 72 条全部产出、无 impasse；撰写会话须交 source-note.md（仓库外，随撰写批交付），逐条登记独立性声明、只读/未读清单、依据范围、产出清单、自查结果。

### 6. K3 闭卷避让门（oracle 须由 PM 按新池 288＋本掩码规则重封）

沿用 ADR-0055 决定一第 4 款，并按本 ADR 重封：

- **PM 封签只读 oracle**（路径 `round157-artifacts/k3-dedup-oracle.py`）**按新池 288 条＋第 4 款掩码规则重封**（先例 0324：改 `POOL_FILES`/`EXPECT_TOTAL` 并实现掩码；现行 216 池版 `dafa467f…` 不得用于第 10 套），其 sha256 由 PM 钉入第 10 套撰写单；**封签前撰写批不得启动**；撰写方不得改动脚本。
- oracle 只读池仅 `value/track/query_id/expected` 四字段；**只回显**作者自身草稿每条对既有池的 max LCS、≥6/≥8 对计数、命中 ≥6 的自身片段（仅截取作者自己草稿的子串）与长度、既有集名/query_id 定位、批内两两读数；**不输出任何既有 query 文本或对照串**；一切连续重合读数统一按第 4 款掩码规则计算。
- 作者可反复运行 oracle 改写自身草稿；不得改脚本、不得绕过 oracle 直读既有集、不得改变 key/expected/映射；改写仍须满足 K2 全部机械项（禁词 40、两条 LCS〔掩码后〕、长度〔判定档 ≥40、口语档 ≥20〕、互异、尾语、跨集<8、集内不重复）。
- 交稿硬门：跨集 **0 对 ≥8**、0 完全重复、批内 0 重复；source-note 须登记 oracle 调用轮次、最终读数、脚本 sha 与「未读既有集文本」声明。
- 入库批仍按原口径独立复跑跨集查重（阈值 <8 不放宽）；**oracle 读数与入库复跑不一致或触发 ≥8 → 停 S4** 交 PM/人类裁定（不得改数据/调阈值/豁免）。

### 7. 撰写期静态 n-gram 重叠预检（新增指引，非硬门）

为核对查询与期望条目词面重叠同通道能力的匹配（0326 教训），撰写批可使用 PM 封签的仓库外只读静态预检工具：

- `import scripts/retrieve_knowledge.py` 仅使用 `load_methods(rk.METHODS_PATH)`/`load_ontology`/`_fs1_text`/`_ngrams_from_normalized` 装载与特征函数，**禁止调用 `search`/`_v3_lexical_scores` 及任何打分/检索入口**；不消耗一次性。
- 工具 sha 由 PM 钉入撰写单，撰写方只运行不得改动；工具输出无 `expected` 字段，由撰写方按固定映射表自补映射。
- 预检读数仅作撰写参考（代理指标，不等价通道得分），不作判据、不驱动阈值/标记。

## 决定二：第 10 套预注册（K 集；本批不创建、不得创建）

### 1. 目的与规模

第 10 套未见验收集（K 集）预注册；按 ADR-0044 F-2 对 C1 定义改写型档以主配置 `--c1-v3`（COMB3 冻结参数，ADR-0048）做**一次性（one-shot）**验证。本 ADR 不创建测试集、不运行检索、不宣称达标。

72 条＝24 条目×（2 条定义改写型〔判定档，48 条〕＋1 条情境口语型〔披露档，24 条〕）。24 条目及顺序同 ADR-0055 决定二＝16 术语（`knowledge/anchored-entries.jsonl` 行序：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord）＋8 方法（`knowledge/methods/registry-skeleton.md` 中 `^#### M-` 出现序：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01）。池即全量本体（16）＋方法（8），24 条目全覆盖，无新增未覆盖条目；第 10 套须为全新独立撰写，不得复用旧四套、第 5/6/7/8/9 套任何 query 文本/素材。

### 2. 路径、ID 与行序（72 行固定映射表）

- 集文件 `knowledge/fresh10-testset.jsonl`（本批不创建、不得创建；由后继撰写批独立撰写、经 PM 核收与入库批机械核对后入库并登记；STATE.md/锚点等随入库批按规则处理）。
- `query_id` 前缀 **`K-`**（不复用 F/Q/V/C/G/H/I/J），共 72 行 `K-001`–`K-072`，固定映射如下表；**逐行与 ADR-0055 决定二第 2 款 J 表（该文件第 87–158 行）同序、同 key、同 expected，仅 J→K**（机械比对证据 `exec0327-mapping-check.txt`）：`K-001`–`K-032` 术语定义改写型（16 术语×2，`key=term`）、`K-033`–`K-048` 方法定义改写型（8 方法×2，`key=method_name`）、`K-049`–`K-064` 术语情境口语型（16 术语×1，`key=term` 走本体池）、`K-065`–`K-072` 方法情境口语型（8 方法×1，`key=scenario`）。键池口径按 ADR-0047 §7 澄清，不追溯既有集。

| query_id | 分档 | key 池 | expected |
|---|---|---|---|
| K-001 | 定义改写型 | `term` | Project |
| K-002 | 定义改写型 | `term` | Project |
| K-003 | 定义改写型 | `term` | Actor |
| K-004 | 定义改写型 | `term` | Actor |
| K-005 | 定义改写型 | `term` | Commitment |
| K-006 | 定义改写型 | `term` | Commitment |
| K-007 | 定义改写型 | `term` | Deliverable |
| K-008 | 定义改写型 | `term` | Deliverable |
| K-009 | 定义改写型 | `term` | Constraint |
| K-010 | 定义改写型 | `term` | Constraint |
| K-011 | 定义改写型 | `term` | Outcome |
| K-012 | 定义改写型 | `term` | Outcome |
| K-013 | 定义改写型 | `term` | Assertion |
| K-014 | 定义改写型 | `term` | Assertion |
| K-015 | 定义改写型 | `term` | Accountable |
| K-016 | 定义改写型 | `term` | Accountable |
| K-017 | 定义改写型 | `term` | Responsible |
| K-018 | 定义改写型 | `term` | Responsible |
| K-019 | 定义改写型 | `term` | Subject |
| K-020 | 定义改写型 | `term` | Subject |
| K-021 | 定义改写型 | `term` | HumanActor |
| K-022 | 定义改写型 | `term` | HumanActor |
| K-023 | 定义改写型 | `term` | LegalEntity |
| K-024 | 定义改写型 | `term` | LegalEntity |
| K-025 | 定义改写型 | `term` | AIActor |
| K-026 | 定义改写型 | `term` | AIActor |
| K-027 | 定义改写型 | `term` | Contract |
| K-028 | 定义改写型 | `term` | Contract |
| K-029 | 定义改写型 | `term` | ProjectCharter |
| K-030 | 定义改写型 | `term` | ProjectCharter |
| K-031 | 定义改写型 | `term` | TailoringRecord |
| K-032 | 定义改写型 | `term` | TailoringRecord |
| K-033 | 定义改写型 | `method_name` | `M-EST-01` |
| K-034 | 定义改写型 | `method_name` | `M-EST-01` |
| K-035 | 定义改写型 | `method_name` | `M-DEC-01` |
| K-036 | 定义改写型 | `method_name` | `M-DEC-01` |
| K-037 | 定义改写型 | `method_name` | `M-RISK-01` |
| K-038 | 定义改写型 | `method_name` | `M-RISK-01` |
| K-039 | 定义改写型 | `method_name` | `M-EV-01` |
| K-040 | 定义改写型 | `method_name` | `M-EV-01` |
| K-041 | 定义改写型 | `method_name` | `M-PROC-01` |
| K-042 | 定义改写型 | `method_name` | `M-PROC-01` |
| K-043 | 定义改写型 | `method_name` | `M-CHAR-01` |
| K-044 | 定义改写型 | `method_name` | `M-CHAR-01` |
| K-045 | 定义改写型 | `method_name` | `M-QUAL-01` |
| K-046 | 定义改写型 | `method_name` | `M-QUAL-01` |
| K-047 | 定义改写型 | `method_name` | `M-STATUS-01` |
| K-048 | 定义改写型 | `method_name` | `M-STATUS-01` |
| K-049 | 情境口语型 | `term` | Project |
| K-050 | 情境口语型 | `term` | Actor |
| K-051 | 情境口语型 | `term` | Commitment |
| K-052 | 情境口语型 | `term` | Deliverable |
| K-053 | 情境口语型 | `term` | Constraint |
| K-054 | 情境口语型 | `term` | Outcome |
| K-055 | 情境口语型 | `term` | Assertion |
| K-056 | 情境口语型 | `term` | Accountable |
| K-057 | 情境口语型 | `term` | Responsible |
| K-058 | 情境口语型 | `term` | Subject |
| K-059 | 情境口语型 | `term` | HumanActor |
| K-060 | 情境口语型 | `term` | LegalEntity |
| K-061 | 情境口语型 | `term` | AIActor |
| K-062 | 情境口语型 | `term` | Contract |
| K-063 | 情境口语型 | `term` | ProjectCharter |
| K-064 | 情境口语型 | `term` | TailoringRecord |
| K-065 | 情境口语型 | `scenario` | `M-EST-01` |
| K-066 | 情境口语型 | `scenario` | `M-DEC-01` |
| K-067 | 情境口语型 | `scenario` | `M-RISK-01` |
| K-068 | 情境口语型 | `scenario` | `M-EV-01` |
| K-069 | 情境口语型 | `scenario` | `M-PROC-01` |
| K-070 | 情境口语型 | `scenario` | `M-CHAR-01` |
| K-071 | 情境口语型 | `scenario` | `M-QUAL-01` |
| K-072 | 情境口语型 | `scenario` | `M-STATUS-01` |

- `track` 全为 `paraphrase`；每行恰 6 字段（`query_id,key,value,expected,derivation,track`），键序同既有集，文件末尾单个换行；`derivation` 统一固定文案，由撰写单在撰写前逐字给出（须声明第 10 套、K3 闭卷避让协议〔含 label 锚点豁免〕、非同源独立撰写会话、未读既有测试集文本；沿 ADR-0051 §2/ADR-0052 决定三/ADR-0055 决定二先例）。

### 3. 跨集查重池扩为 288 条（裁定③）

- **跨集查重基准池＝288 条 paraphrase＝旧四套 72＋第 5 套 72＋第 8 套 72＋第 9 套 72**（人类 2026-12-28 裁定③冻结）；第 6/7 套作废、不入池。
- 阈值 **<8 字符**、**≥8 阻断入库**、集内无完全重复（Unicode、NFKC＋casefold 双形态取严，掩码规则同决定一第 4 款）。
- **第 9 套仅入查重基准池**（已曝光，入池用于防复现），不得复用其任何 query 文本/素材；第 5/8/9 套一次性已消耗、永久退出开发与复验、不得作素材或调参来源。

## 决定三：判据与一次性验证（沿 ADR-0055 决定三，不得改值）

- 判定档＝定义改写型 48 条（`K-001`–`K-048`，按 `query_id` 统计）；口径＝口径甲（`paraphrase` 档、每查询 top-3、条目级召回、命中＝`expected ∈ matched`）；主配置＝`--c1-v3`（ADR-0048 冻结 COMB3，命令：`python3 scripts/retrieve_knowledge.py --testset knowledge/fresh10-testset.jsonl --c1-v3 --report` 计分，并保存 `--json`）**只运行一次**；阈值 0.9 不变 → 判定门槛：命中 **≥44/48**（44/48＝0.9167；43/48＝0.8958 未达）。
- 一次性：主配置只运行一次；不得因结果重跑、换工具、改参数或改判据；`--report` 与 `--json` 原始输出存原件并列 sha；一次性消耗不因结果改变。冒烟预检仅允许对 `knowledge/retrieval-testset.jsonl`（54 行）按撰写/验证单指定次数运行，不消耗一次性、不参与判定。
- 披露配置（各只运行一次、不参与判定）：① 默认通道（不带 `--c1-v2`、`--c1-v3`）；② `--c1-v2`；③ `--c1-v3 --concept-bridges`；均对定义改写型 48 条与情境口语型 24 条读数披露。
- 情境口语型 24 条（`K-049`–`K-064`、`K-065`–`K-072`）：**只披露**，不设阈值、不驱动标记、不计入判定。
- 结果处置预注册：主配置 ≥44/48 → 仅在本预注册口径（定义改写型档＋口径甲＋主配置 `--c1-v3`）下达标，**任何达标宣称、标记复评、检查器口径切换须另批由人类裁定并走 L1**；<44/48 → 未达标，立即停机、不得宣称、不得同集调参或改判据；换集须全新预注册（不设次数上限）；已曝光/作废集永久降级：**第 5、6、7、8、9 套永久退出、不得作素材或调参来源**。
- 运行失败处置（同 ADR-0049/ADR-0052/ADR-0055）：若主配置运行报错或输出不完整，记录异常并按「未取得有效验证」处理，不得重跑补测；如需修复，只能另建全新集并重新预注册。
- 统计披露（沿 ADR-0055 决定三原文）：判分档 n=48，门槛 44/48，容错 4 题，单题 2.08 个百分点；独立同分布二项近似下，真值 0.80 时误过 2.5%、真值 0.85 时误过 13.4%、真值 0.90 时通过 46.9%；通过点 95% CI（Wilson）[0.804, 0.967]（宽 16.3 个百分点）；同一期望条目的 2 条定义改写型共享条目文本，条目内相关使有效样本量小于 48，CI 可能更宽。本披露不改变判据。

## 决定四：冻结、修改与后继批

- 本 ADR 冻结后不得修改；如有修改须另立修正 ADR，并声明修改时未见任何第 10 套题面/结果。
- 后继批（均另批、另单、全新独立会话，且均待本批同号 L1 复核通过＋PM 核收后由 PM 出单）：
  1. **撰写批**：K3 闭卷＋label 锚点豁免下独立撰写 72 条，仓库外产出 `queries.jsonl`＋`source-note.md`；oracle 按 288 池＋掩码规则重封、静态预检工具封签，sha 均由 PM 钉入撰写单；交稿硬门 0 对 ≥8。
  2. **入库批**：PM 机械复核 schema/固定映射/禁词 40/15 label 豁免与掩码/长度（判定档 ≥40、口语档 ≥20）/两条 LCS/尾语/跨集<8/集内重复/池 288 label 0 命中验证/oracle 读数复跑/文件度量，通过后落盘 `knowledge/fresh10-testset.jsonl` 并处理 STATE/锚点/术语等登记；触发 ≥8 或读数不一致停 S4。
  3. **只读一次性验证与登记批**：独立会话；主配置 `--c1-v3` 一次＋披露三配置各一次；按决定三处置。
- 本 ADR 为新增 accepted 预注册 ADR，按 `AGENTS.md` 9.6 **须同号 L1 非同源复核**（PM 另出复核单）；未经复核通过不启动撰写批；执行方不得自宣已复核/已生效。

## 考虑过的替代方案

以下第 1–6 项均为拒绝项，仅作登记，不构成待选项；第 7 项为采纳方案：

1. **重跑/微调第 9 套**：第 9 套一次性已消耗（37/48 停机），ADR-0055 决定三禁止因结果重跑、换工具、改参数、改判据与同集调参；重跑或微调将开「一次性可反复消耗」先例，破坏预注册验证的统计与治理效力——拒绝。
2. **降低门槛或改判据/增加运行次数**：阈值 0.9、≥44/48、口径甲、top-3 均为冻结判据，人类 2026-12-28 裁定明示「门槛与结构不变」；事后降门槛或挑最好一次读数属对结果调参，使验证失去意义——拒绝。
3. **维持禁词 55 不放锚点**：PM 诊断证实零词面锚点是 0326 退步主因（查询更短更抽象、与字符 n-gram 通道不匹配，退步全在术语池）；裁定①已允许 label 锚点，维持 55 词等于无视已证实根因——拒绝。
4. **LCS 原值不做豁免**：人类参与者 5 字、AI 参与者 6 字整词出现即违反 ≤4/<6 阈值，锚点放宽对 HumanActor/AIActor 两个弱条目实际无效；人类已裁定「label 锚点豁免（推荐）」，掩码后按原阈值核对、防照抄面不变——拒绝。
5. **缩减条目/更换覆盖面**：判定设计冻结为 24 条目全量覆盖×2＝48 条（16 术语＋8 方法），0326 失分集中在术语池薄定义条目，缩减或轮换子集会掩盖薄弱面并使各套读数不可比——拒绝。
6. **沿用 216 池**：第 9 套题面已在撰写/复核/验证中曝光，若不入池，第 10 套可能无意复现第 9 套措辞而绕过查重（防复现失效）；裁定③已冻结 288——拒绝。
7. **换集＋ADR-0056＋禁词 40＋label 锚点豁免＋判定档 ≥40＋池 288**（采纳，即本 ADR）：判据与一次性纪律不变、防泄漏面随曝光集扩大、协议侧针对已证实根因修正（放开中文 label 锚点＋掩码豁免保住防照抄阈值＋判定档长度下限对冲过短查询），不新增人类裁定事项。

## 风险与局限（披露）

- 允许 label 锚点与 ≥40 字下限为协议侧修正，实际改善**未经实测**：不宣称第 10 套可达 44/48、不宣称 v3 有效。
- **Subject 无 label**，锚点放宽对该条目无效（缺口保留并披露），相关查询可能仍失分。
- 掩码规则增加撰写/入库/oracle 机械复杂度，读数须一致复跑；不一致即停 S4。
- 判定档 ≥40 与 LCS/尾语约束叠加可能推高撰写难度与 impasse 风险；K3 oracle 反馈可缓解但交稿硬门不放宽。
- 静态预检为代理指标，不等价通道得分，不作判据。
- 旧四套仅开发/回归用途且仅覆盖 18/24 条目，存在盲区、系统性乐观，不得作达标依据。
- n=48 统计功效有限（决定三统计披露）：真值 0.85 时误过 13.4%，通过点 CI 宽 16.3 个百分点且条目内相关可能使其更宽；一次性验证存在未达标的真实可能，未达标即停机、换集须全新预注册。
- oracle 与静态预检工具须 PM 重封并钉 sha，封签前撰写批不得启动。
- 本批未撰写、未入库、未检索、未计分；本 ADR 不构成任何达标或改善宣称。

## 钉扎面与复核要求

- 本批改动恰 3 路径：新建本 ADR＋`TODO.md`/`CHANGELOG.md` 仅文末追加；不改 `scripts/**`、`.githooks/**`、任何测试集、任何既有 ADR（含 ADR-0051/0052/0053/0054/0055）、`AGENTS.md`、`CHARTER.md`、`STATE.md`、`manifest.json`、`knowledge/**`、`spec/**`、`contracts/**`、`runtime/**`、`dist/**`、标记/阈值、`glossary-usage.json`；不创建任何测试集；不新增门禁。`check_checker_pins.py`/`check_spec_pins.py` 提交前后实测均通过（`exec0327-gates.txt`）。
- 同号 L1 非同源复核（PM 另出复核单）；未复核通过前不启动撰写批，执行方不得自宣复核通过/生效/达标。
- 不得写任何达标结论；理由只登记在本 ADR，`CHANGELOG.md` 批次 0327 只记批次、文件与事实。

## 结果

### 正面

- 第 10 套在撰写之前完成规模、固定映射、键池口径、K3（禁词 40＋15 label 锚点豁免〔掩码算法逐字冻结〕＋判定档 ≥40 字＋288 池闭卷避让）与判据的全量冻结；查重池纳入已曝光的第 9 套，防复现面完整；三参数＋豁免与人类 2026-12-28 裁定逐项对应，依据链（0326 停机→PM 诊断→人类裁定）登记清晰，不新增人类裁定事项。

### 负面

- 掩码规则与更长判定档使撰写与机械核对成本上升；一次性验证仍有未达标即停机的真实可能；本 ADR 仅预注册，C1 达标与否仍完全未定。
