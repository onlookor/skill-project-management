# ADR-0052: 第 8 套 C1 验收集预注册＋第 7 套作废（K3 闭卷避让协议；72 条 I-001–I-072；主配置 --c1-v3 一次性验证）

- **状态**：accepted
- **日期**：2026-12-27
- **决策者**：人类责任方
- **裁定**：2026-12-27，人类责任方就同源趋同的机制问题与第 7 套处置作出裁定（裁定行逐字如下）；先于该裁定的人类指令逐字如下。
- **裁定行（逐字）**：「选1」
- **前序人类指令（逐字）**：「先解决同源趋同的机制问题，然后回头评估第7套是否可改进」
- **登记解读**（逐项登记，即 `pm-0314-convergence-mechanism.md` §4 选项 1 文本）：
  1. 第 7 套作废、永久降级留档（`fresh7-r157/` 审计留存，不入库、不得作素材）；
  2. 另立本 ADR-0052＝K3 闭卷避让协议＋第 8 套预注册（`I-001…I-072`，同 24 条目、同表同序、同判据 `--c1-v3` 一次性、≥44/48）；
  3. 全新独立会话在 K3 下撰写 → 入库 → 一次性验证。
- **serves_charter**：服务于 C1（小模型可用）——按 ADR-0044 F-2 的范围限定与分层口径，预注册冻结第 8 套未见验收集的规模、覆盖、路径与 ID 映射、键池口径、K3 闭卷避让协议（K2 全部条款不变＋新增闭卷避让门）、判据与一次性验证程序（主配置 `--c1-v3`，ADR-0048 冻结 COMB3 参数），并登记第 7 套作废、永久降级；不修改 C1 承诺句与检查句；不修改任何既有测试集；不宣称 C1 达标。
- **grounding_refs**（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；sha256 为执行会话开工实测）：
  - `round157-artifacts/pm-0314-convergence-mechanism.md`（10821 B）sha256 43f004526af1ba7b76ef9133beb0782ad8ce36b8ecfd897dfdac00fb89f90fc0；
  - `round157-artifacts/pm-acceptance-batch0314.md`（7792 B）sha256 e25188ccbb3b1b4ba38b2b2141b64a9f935b16fc2599c9ec6e1a86867c0f6b87；
  - `round157-artifacts/STOP-batch0314-S4.json`（4617 B）sha256 86670d5b732651530d2bffdc2b295352ae03d0a6acc7ffdf784f3390ef0c012c；
  - `round157-artifacts/batch0314-exec-report.md`（12375 B）sha256 1f69982b8d7cbb19cf648207c203940dff1cb3796f69fa585b34e0c0a534ac45；
  - `task-briefs/batch0314-seventh-set-ingest.md`（132 行 23507 B）sha256 6b34d3f0464b9e1bfd340cc0c42483078313983e840019e37770392831c46549；
  - `round157-artifacts/fresh7-r157/queries.jsonl`（31398 B，仅 sha/字节核对、未读题面正文）sha256 6f2e82f9532b0bb53b1879e9f97be5f41a706ccef393dff7937f85e41e661d8d；
  - `round157-artifacts/pm-acceptance-batch0313-r2.md`（6761 B）sha256 25ff9bb123ed2409d2b248ba565be79973325d81a325ba584eb94934d1adbb15；
  - `round157-artifacts/pm-acceptance-batch0311-s4.md`（6247 B）sha256 f360464d3cc5f360a4c2886aa1c59e7642ffe7f7af6bd7badb123fda9f90e77d；
  - `round157-artifacts/STOP-batch0311-S4.json`（9171 B）sha256 360532ede494c7d1c45a682184f60f3d6ea8b562849f55bfe8ffc6079ffd2ff6；
  - `round157-artifacts/pm-0315-dispatch-incident.md`（7299 B）sha256 21ec98208d740c997fca905f74b498125ea7ea9d61695be30085c746ee10a15f；
  - `round157-artifacts/STOP-batch0315-S1.json`（6066 B）sha256 2e90d51d0a294172603011634b3474b4382bf20c57871f5fbc29f235a1015cea；
  - `adr/0047-c1-retrieval-v3-improvement-prereg.md`（112 行 15241 B）sha256 35480c4e2ac5472788ccb69bf8cfd3eb0862eba33ee069c03f8e07d2b223376c；
  - `adr/0048-c1-retrieval-v3-freeze.md`（80 行 12955 B）sha256 d1117b39eeabf0255755980216f98fb2b4e0c0d155e5a13f99a0189de8fc57aa；
  - `adr/0049-c1-sixth-validation-set-prereg.md`（126 行 15869 B）sha256 f7d45e55c9a07cba547c6ae9b1c549a1014dde26b5d0b73df7d6f87db37c356f；
  - `adr/0050-hard-block-governance.md`（72 行 8199 B）sha256 601f34d85bfd59d92f436ffd908f084584928c40f4ff0e03ab64b80535906419；
  - `adr/0051-c1-seventh-validation-set-prereg.md`（225 行 26972 B）sha256 2c7c9a1ad43a6c069cf327fb2467be360e9e1973e5fd0eedcc6ef0c3f2d3bb87。
- **affected_files**（恰 3 个）：
  1. `adr/0052-c1-eighth-validation-set-prereg.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-292 一行，285→286 行，原 285 行逐字节不变，T-254 不动）；
  3. `CHANGELOG.md`（仅文末追加批次 0315 事实条目）。

## 背景

- C1 现状与非声称口径：阈值 0.9、口径甲（`paraphrase` 档、每查询 top-3 候选、条目级召回，命中＝expected ∈ matched）；第 5 套一次性主配置 `--c1-v2` 实测 42/48＝87.50%，未达 ≥44/48 门槛，按 ADR-0046 §5 预注册处置立即停机，第 5 套一次性已消耗、永久退出开发与复验；第 6 套因跨集查重阻断按 ADR-0051 作废、永久降级；C1 未达标。v3 演进：0305 开发（旧四套 COMB3 合计 99/108，仅开发/回归用途）→ 0306 ADR-0048 冻结（`--c1-v3` 默认关闭）→ 0306 重审 L1 PASS-WITH-NOTES＋PM 核收后 v3 冻结自 2026-12-27 起生效（仅治理层；不宣称 v3 有效、不宣称可达 44/48）。旧四套仅开发/回归；4 条标记、阈值 0.9、口径甲、top-3、键池映射、`--c1-v2` 默认关闭均未动。本 ADR 不创建测试集、不运行检索、不宣称达标。
- 第 7 套事件链：ADR-0051 预注册（225 行 26972 B 2c7c9a1a…）→ 0313 原单停 S5（0/72，`pm-acceptance-batch0313-s5.md` 7704 B bf780cb2…）→ 0313-r2 独立撰写批（单 d0eaa9247c5fa635aa278a444e6812086cdf6e8786d2e2c6b8f090297c057c81；产出 `fresh7-r157/queries.jsonl` 72 条 31398 B 6f2e82f9…；PM 复核 28 项 ALL PASS，`pm-acceptance-batch0313-r2.md` 6761 B 25ff9bb1…，判 ACCEPT）→ 0314 入库批（单 `batch0314-seventh-set-ingest.md` 132 行 23507 B 6b34d3f0…；停在 S4，`STOP-batch0314-S4.json` 4617 B 86670d5b…；报告 `batch0314-exec-report.md` 12375 B 1f69982b…；PM 核收 `pm-acceptance-batch0314.md` 7792 B e25188cc…，判 ACCEPT；PM 异构 DP 复算 `pm-0314-verify.py` 9973 B 7283dba6…／`.out` 2210 B b7b46959… 26 PASS/0 FAIL）。
- 0314 S4 读数（PM 已用异构 DP 独立复算一致）：72 条新 value × 144 条既有 paraphrase（旧四套 72＋第 5 套 72）＝10368 对；**总体 max LCS 12、≥6 39 对、≥8 10 对、完全重复 0**；分集 retrieval max10/≥6=5/≥8=1、holdout 7/2/0、validation 7/3/0、confirmation 7/1/0、fresh5 12/28/9；≥8 十对全为同条目趋同（expected 相同）：H-005×retrieval Q-111=10；H-019×fresh5 F-020=8；H-020×F-019=12；H-027×F-027=11；H-034×F-034=9；H-037×F-037=12；H-043×F-043=8；H-045×F-045=8；H-047×F-047=9；H-051×F-051=8——9/10 撞第 5 套、1 对撞旧四套 retrieval；形态为实词片段（非问句套语尾；第 7 套 9 条禁用尾语 0 命中）；批内两两 max 7；K2 机械核对全 PASS（禁词 0、三定义文件 LCS max 5、条目 LCS ≤4、长度 46–73、尾语 0）。按 ADR-0051 决定二第 5 款「≥8 阻断入库」，第 7 套未入库、未验证、未计分（0 提交）。
- 机制诊断（`pm-0314-convergence-mechanism.md` 10821 B 43f00452…）：趋同形态为实词片段；病因四条＝①语义被源定义钉死，自由度只剩措辞；②K2 的 LCS 约束只对源文本、不对同题旧题面（约束悖论）；③盲写（禁读既有集）与跨集避让要求结构性冲突，且跨集查重只在入库批事后一次性执行、不过即整集作废，无迭代回路；④池与对数随套数平方增长。方案 K3＝K2 全部条款不动＋新增闭卷避让门（PM 封签只读 oracle 只回显作者自身草稿的读数与片段，不输出任何既有 query 文本；交稿硬门 0 对 ≥8；入库仍复跑 <8 不放宽）。
- 人类裁定（2026-12-27 对话逐字）：「选1」——即选项 1：第 7 套作废留档；另立 ADR-0052＝K3 闭卷避让协议＋第 8 套预注册 I-001–I-072；全新独立会话 K3 撰写 → 入库 → 一次性验证。
- **0315 派发经过**（如实简述；详 `pm-0315-dispatch-incident.md` 7299 B 21ec9820…）：原 0315 单 `7d9af8e6…`（`batch0315-eighth-set-prereg.md`，已 SUPERSEDED）→ 首派会话 `6b30fde644713d6ee2c8af09` 写齐 3 文件暂存并跑提交前门禁后在提交前异常中断且无法重启（未提交、无报告/STOP；遗留 44 件由 PM 归档至仓库外 `aborted0315-residue/`，本 ADR 不引用、不采信）→ 次派会话 `6b31034b44713d6ee2c8af9a` 停 S1（`STOP-batch0315-S1.json` 6066 B 2e90d51d…；`batch0315-exec-report.md` 9384 B edbc328b…；PM 核收其 S1 判定 ACCEPT）→ PM 归档首派遗留并还原仓库至批次 0312 基线 → 原单 SUPERSEDED、出 r2 执行单 `batch0315-eighth-set-prereg-r2.md` → 由全新独立执行会话完成本 r2（即本 ADR 及 T-292／CHANGELOG 0315）。
- **冻结时点声明**：本 ADR 全部参数在未见任何第 8 套查询之前冻结——本批开工时第 8 套查询尚不存在（`knowledge/fresh8-testset.jsonl` 不存在），执行会话未读取或创建任何第 8 套查询内容；本批不读第 5 套 `knowledge/fresh-testset.jsonl` 与第 6 套 `fresh6-r157/queries.jsonl`、第 7 套 `fresh7-r157/queries.jsonl` 题面正文（仅用其 sha、字节、STOP 读数与 PM 记录），不读 `fresh6-r157/**`／`fresh7-r157/**` 任何文件，不读 `round157-artifacts/aborted0315-residue/**` 与已 SUPERSEDED 的原 0315 单及其遗留证据；不运行任何检索/计分、不创建任何测试集、不撰写任何测试集题面。后续撰写、入库与一次性验证均在本预注册冻结（且同号 L1 复核通过、PM 核收）之后。

## 决定一：第 7 套作废并永久降级

- 第 7 套 C1 验收集（H 集，ADR-0051 预注册、0313-r2 撰写交付）正式状态：**作废／永久降级**。
- 不得入库（`knowledge/fresh7-testset.jsonl` 不存在且不得创建）；不得对其运行一次性验证或任何检索/计分；不得作为第 8 套或后续任何集的素材、改写底稿或调参来源。
- `round157-artifacts/fresh7-r157/` 仅作审计留存，不得移入 `knowledge/`；其 `queries.jsonl` sha256 登记于 grounding_refs 供审计核对。
- 第 7 套题面已在撰写自查、0313-r2 PM 复核、0314 入库核对与 PM 机制诊断中曝光（未运行检索计分），按已曝光集永久退出开发与复验，与第 5 套、第 6 套同等处置。
- ADR-0051 文本保留不删不改（历史预注册留痕）；其预注册的验证程序自本 ADR 起对 H 集不再执行，H 集相关后继批（入库/验证）不再出单。
- 第 7 套 value 不加入跨集查重基准池（基准池仍为旧四套＋第 5 套共 144 条 paraphrase）。

## 决定二：K3 闭卷避让协议

K3 适用于第 8 套及以后新集，不追溯既有集；＝K2 全部条款不变＋新增闭卷避让门及配套治理。

### 1. K2 条款（沿 ADR-0051 决定二第 3/4 款，不变）

- **撰写方**＝全新独立会话，未参与任何既有测试集撰写、检索机制开发与本轮预注册/复核/执行；**只读 3 个定义文件**（`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`、`GLOSSARY.md`）；禁读其他一切（`scripts/**`、旧四套既有测试集、`knowledge/fresh-testset.jsonl`（第 5 套）、`fresh6-r157/**`（第 6 套）、`fresh7-r157/**`（第 7 套）、`fresh6/7/8` 目录、`knowledge/concept-bridges.jsonl`、`adr/**`、`CHARTER.md`、`TODO.md`、`CHANGELOG.md`、任何报告/诊断/历史轮次）。
- **禁词 49 词**（同 ADR-0051 §3 所列：16 个术语英文名原文、9 个非空 `label_zh` 原文、8 个方法编号、8 个方法主名原文、8 个 `method_name` 整值原文；原文与 NFKC＋casefold 归一后均不得作为子串出现，双形态 0 命中）。
- **连续重合（Unicode 字符计，NFKC＋casefold 双形态取严）**：每条 `value` 与所读 3 文件全文的最大连续重合 **<6 字符**；与期望条目字段文本的最大连续重合 **≤4 字符**（条目字段文本定义同 ADR-0046 §4：术语＝anchored-entries 该行整行＋GLOSSARY 对应条目块；方法＝registry-skeleton 对应 `#### M-` 条目块）。
- **长度与文风**：每条 ≥20 字符、建议 30–120；各条独立撰写，不套统一句式模板；同一条目的 2 条定义改写型须为不同句干/不同切入点的独立改写（互异，不得互为近乎重复）；口语型不得与定义改写型重复。
- **分档定义沿用 ADR-0044**：定义改写型＝全句为概念/方法定义的特征改写、定义式设问收尾、无 S1–S3 特征（第一人称亲历、具体情境叙述、口语求助/选择疑问句）；情境口语型＝满足 S1–S3 任一。
- **禁用尾语 9 条**（同 ADR-0051 §4 原文；校对时 NFKC＋casefold 归一、忽略末尾标点后作后缀匹配，出现任一后缀即不合格，不得以标点/语序/全半角变体规避）：`概念指的是什么`、`这一概念如何定义`、`指的是什么`、`的做法指的是什么`、`应如何定义`、`如何定义`、`如何界定`、`指什么`、`是什么`。
- **跨集 <8 与集内无完全重复**：新集 72 条 `value` 与基准池（旧四套 72＋第 5 套 72＝144 条 paraphrase）两两最大连续重合 **<8 字符**（Unicode、NFKC＋casefold 双形态取严），≥8 阻断入库；集内两两不得出现完全相同的 `value`。
- 72 条全部产出、无 impasse；撰写会话须交 source-note.md（仓库外，随撰写批交付），逐条登记 source-note（独立性声明、只读/未读清单、依据范围、产出清单、自查结果）。

### 2. 新增闭卷避让门（K3 新增）

- **PM 封签只读 oracle 脚本**（计划仓库外 `round157-artifacts/k3-dedup-oracle.py`，其 sha256 由 PM 钉入撰写单；撰写方不得改动脚本）。oracle 读既有 144 条 paraphrase（仅 `value/track/query_id/expected` 四字段），**只回显**：
  1. 作者自身草稿每条对既有池的 max LCS、≥6／≥8 对计数；
  2. 命中 ≥6 的**自身片段**（仅截取作者自己草稿的子串）与长度、既有集名/query_id 定位；
  3. 批内两两读数（可复用现有自查）。
- **不输出任何既有 query 文本或对照串**；不提供脚本内数据通道（作者不得改脚本、不得绕过 oracle 直读既有集、不得改变 key/expected/映射）。
- 作者可反复运行 oracle 改写自身草稿；改写仍须满足 K2 全部机械项（禁词、两条 LCS、长度、互异、尾语、跨集<8、集内不重复）。

### 3. 交稿硬门（撰写批）

- 跨集 **0 对 ≥8**、0 完全重复、批内 0 重复；建议作者自定更严目标（如跨集 max≤5 或 0 对 ≥6），为后续套留余量。
- source-note 须登记 oracle 调用轮次、最终读数、脚本 sha 与「未读既有集文本」声明。

### 4. 入库批

- 仍按原口径独立复跑跨集查重（阈值 <8 不放宽）；oracle 读数与入库复跑不一致或触发 ≥8 → 停 S4 交 PM/人类裁定（不得改数据/调阈值/豁免）。

### 5. 口径声明

- K3 下「未读既有测试集文本」「非同源独立撰写」仍成立（作者从未见旧题面）；旧集暴露面不扩大。
- oracle 输出除自身读数外不得作素材外传，也不得写入 source-note 之外的载体。

## 决定三：第 8 套预注册（未见集；撰写/入库/验证均另批）

预注册并冻结**第 8 套未见验收集（I 集）**的规模、覆盖、路径与 ID 映射、键池口径、K3 协议、判据与一次性验证程序。以下各款全部冻结写死，无待调项；可增补说明，不得缺项、不得改值。

### 1. 目的与规模

第 8 套未见验收集（I 集）预注册；按 ADR-0044 F-2 对 C1 定义改写型档以主配置 `--c1-v3`（COMB3 冻结参数，ADR-0048）做**一次性（one-shot）**验证。本 ADR 不创建测试集、不运行检索、不宣称达标。

72 条＝24 条目×（2 条定义改写型〔判分档，48 条〕＋1 条情境口语型〔披露档，24 条〕）。24 条目＝16 术语（`knowledge/anchored-entries.jsonl` 行序：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord）＋8 方法（`knowledge/methods/registry-skeleton.md` 中 `^#### M-` 出现序：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01）。池即全量本体（16）＋方法（8），24 条目全覆盖，无新增未覆盖条目；第 8 套须为全新独立撰写，不得复用第 5 套、第 6 套、第 7 套或旧四套任何 query 文本/素材。

### 2. 路径、ID 与行序（72 行固定映射表）

- 集文件 `knowledge/fresh8-testset.jsonl`（本批不创建、不得创建；由后继撰写批独立撰写、经 PM 核收与入库批机械核对后入库并登记；STATE.md/锚点等随入库批按规则处理）。
- `query_id` 前缀 `I-`（不复用 F/Q/V/C/G/H），共 72 行 `I-001`…`I-072`，固定映射如下表；逐行与 ADR-0051 §2 的 H 表同序、同 key、同 expected，仅 H→I：`I-001`–`I-032` 术语定义改写型（16 术语×2，`key=term`）、`I-033`–`I-048` 方法定义改写型（8 方法×2，`key=method_name`）、`I-049`–`I-064` 术语情境口语型（16 术语×1，`key=term` 走本体池）、`I-065`–`I-072` 方法情境口语型（8 方法×1，`key=scenario`）。键池口径按 ADR-0047 §7 澄清，不追溯既有集。

| query_id | 分档 | key 池 | expected |
|---|---|---|---|
| I-001 | 定义改写型 | `term` | Project |
| I-002 | 定义改写型 | `term` | Project |
| I-003 | 定义改写型 | `term` | Actor |
| I-004 | 定义改写型 | `term` | Actor |
| I-005 | 定义改写型 | `term` | Commitment |
| I-006 | 定义改写型 | `term` | Commitment |
| I-007 | 定义改写型 | `term` | Deliverable |
| I-008 | 定义改写型 | `term` | Deliverable |
| I-009 | 定义改写型 | `term` | Constraint |
| I-010 | 定义改写型 | `term` | Constraint |
| I-011 | 定义改写型 | `term` | Outcome |
| I-012 | 定义改写型 | `term` | Outcome |
| I-013 | 定义改写型 | `term` | Assertion |
| I-014 | 定义改写型 | `term` | Assertion |
| I-015 | 定义改写型 | `term` | Accountable |
| I-016 | 定义改写型 | `term` | Accountable |
| I-017 | 定义改写型 | `term` | Responsible |
| I-018 | 定义改写型 | `term` | Responsible |
| I-019 | 定义改写型 | `term` | Subject |
| I-020 | 定义改写型 | `term` | Subject |
| I-021 | 定义改写型 | `term` | HumanActor |
| I-022 | 定义改写型 | `term` | HumanActor |
| I-023 | 定义改写型 | `term` | LegalEntity |
| I-024 | 定义改写型 | `term` | LegalEntity |
| I-025 | 定义改写型 | `term` | AIActor |
| I-026 | 定义改写型 | `term` | AIActor |
| I-027 | 定义改写型 | `term` | Contract |
| I-028 | 定义改写型 | `term` | Contract |
| I-029 | 定义改写型 | `term` | ProjectCharter |
| I-030 | 定义改写型 | `term` | ProjectCharter |
| I-031 | 定义改写型 | `term` | TailoringRecord |
| I-032 | 定义改写型 | `term` | TailoringRecord |
| I-033 | 定义改写型 | `method_name` | `M-EST-01` |
| I-034 | 定义改写型 | `method_name` | `M-EST-01` |
| I-035 | 定义改写型 | `method_name` | `M-DEC-01` |
| I-036 | 定义改写型 | `method_name` | `M-DEC-01` |
| I-037 | 定义改写型 | `method_name` | `M-RISK-01` |
| I-038 | 定义改写型 | `method_name` | `M-RISK-01` |
| I-039 | 定义改写型 | `method_name` | `M-EV-01` |
| I-040 | 定义改写型 | `method_name` | `M-EV-01` |
| I-041 | 定义改写型 | `method_name` | `M-PROC-01` |
| I-042 | 定义改写型 | `method_name` | `M-PROC-01` |
| I-043 | 定义改写型 | `method_name` | `M-CHAR-01` |
| I-044 | 定义改写型 | `method_name` | `M-CHAR-01` |
| I-045 | 定义改写型 | `method_name` | `M-QUAL-01` |
| I-046 | 定义改写型 | `method_name` | `M-QUAL-01` |
| I-047 | 定义改写型 | `method_name` | `M-STATUS-01` |
| I-048 | 定义改写型 | `method_name` | `M-STATUS-01` |
| I-049 | 情境口语型 | `term` | Project |
| I-050 | 情境口语型 | `term` | Actor |
| I-051 | 情境口语型 | `term` | Commitment |
| I-052 | 情境口语型 | `term` | Deliverable |
| I-053 | 情境口语型 | `term` | Constraint |
| I-054 | 情境口语型 | `term` | Outcome |
| I-055 | 情境口语型 | `term` | Assertion |
| I-056 | 情境口语型 | `term` | Accountable |
| I-057 | 情境口语型 | `term` | Responsible |
| I-058 | 情境口语型 | `term` | Subject |
| I-059 | 情境口语型 | `term` | HumanActor |
| I-060 | 情境口语型 | `term` | LegalEntity |
| I-061 | 情境口语型 | `term` | AIActor |
| I-062 | 情境口语型 | `term` | Contract |
| I-063 | 情境口语型 | `term` | ProjectCharter |
| I-064 | 情境口语型 | `term` | TailoringRecord |
| I-065 | 情境口语型 | `scenario` | `M-EST-01` |
| I-066 | 情境口语型 | `scenario` | `M-DEC-01` |
| I-067 | 情境口语型 | `scenario` | `M-RISK-01` |
| I-068 | 情境口语型 | `scenario` | `M-EV-01` |
| I-069 | 情境口语型 | `scenario` | `M-PROC-01` |
| I-070 | 情境口语型 | `scenario` | `M-CHAR-01` |
| I-071 | 情境口语型 | `scenario` | `M-QUAL-01` |
| I-072 | 情境口语型 | `scenario` | `M-STATUS-01` |

- `track` 全为 `paraphrase`；每行恰 6 字段（`query_id,key,value,expected,derivation,track`），键序同既有四套，文件末尾单个换行；`derivation` 统一固定文案，由撰写单在撰写前逐字给出（须声明第 8 套、K3 闭卷避让协议、非同源独立撰写会话、未读既有测试集文本；沿 ADR-0051 §2 先例）。

### 3. K3 协议与跨集查重

- K3 协议＝决定二全部条款（含闭卷避让门）；撰写方在 K3 下完成第 8 套 72 条。
- 跨集查重：第 8 套 72 条 `value` 与基准池（旧四套 72＋第 5 套 72＝144 条 paraphrase；第 6、7 套作废不入池）两两最大连续重合 **<8 字符**（Unicode、NFKC＋casefold 双形态取严）；**≥8 阻断入库**；集内两两不得完全重复；不因第 7 套失败而放宽或豁免。

### 4. 判据与一次性验证（沿 ADR-0051 §6）

- 判定档＝定义改写型 48 条（`I-001`–`I-048`，按 `query_id` 统计）；口径＝口径甲（`paraphrase` 档、每查询 top-3、条目级召回、命中＝`expected ∈ matched`）；主配置＝`--c1-v3`（命令：`python3 scripts/retrieve_knowledge.py --testset knowledge/fresh8-testset.jsonl --c1-v3 --report` 计分，并保存 `--json`）；阈值 0.9 不变 → 判定门槛：命中 **≥44/48**（44/48＝0.9167；43/48＝0.8958 未达）。
- 一次性：主配置只运行一次；不得因结果重跑、换工具、改参数或改判据；`--report` 与 `--json` 原始输出存原件并列 sha；一次性消耗不因结果改变。
- 披露配置（各只运行一次、不参与判定）：① 默认通道（不带 `--c1-v2`、`--c1-v3`）；② `--c1-v2`；③ `--c1-v3 --concept-bridges`；均对定义改写型 48 条与情境口语型 24 条读数披露。
- 情境口语型 24 条（`I-049`–`I-072`）：只披露，不设阈值、不驱动标记、不计入判定。
- 结果处置预注册：主配置 ≥44/48 → C1 在「定义改写型档＋口径甲＋主配置 `--c1-v3`（ADR-0048 冻结 COMB3）」下达标，但任何达标宣称、标记复评、检查器口径切换须另批由人类裁定并走 L1；<44/48 → 未达标，立即停机、不得宣称、不得同集调参或改判据；换集须全新预注册（不设次数上限；已曝光/作废集永久降级：第 5 套、第 6 套、第 7 套永久退出、不得作素材或调参来源）。
- 运行失败处置（同 ADR-0049）：若主配置运行报错或输出不完整，记录异常并按「未取得有效验证」处理，不得重跑补测；如需修复，只能另建全新集并重新预注册。
- 统计披露（沿 ADR-0046 §6／ADR-0051 §6 原文）：判分档 n=48，门槛 44/48，容错 4 题，单题 2.08 个百分点；独立同分布二项近似下，真值 0.80 时误过 2.5%、真值 0.85 时误过 13.4%、真值 0.90 时通过 46.9%；通过点 95% CI（Wilson）[0.804, 0.967]（宽 16.3 个百分点）；同一期望条目的 2 条定义改写型共享条目文本，条目内相关使有效样本量小于 48，CI 可能更宽。本披露不改变判据。

### 5. 冻结与修改规则

本 ADR 冻结后不得修改；如有修改须另立修正 ADR，并声明修改时未见任何第 8 套题面/结果。后继批：撰写批（另批，全新独立撰写会话；K3 下撰写，仓库外产出 queries.jsonl＋source-note.md；经 PM 核收）→ 入库批（PM 机械核对 schema、固定映射、禁词、长度、两条 LCS、禁用尾语、跨集/集内查重、oracle 读数复跑与文件度量后落盘 `knowledge/fresh8-testset.jsonl`，并处理 STATE/锚点/术语等登记；触发 ≥8 或读数不一致停 S4）→ 只读一次性验证与登记批（独立会话；主配置 `--c1-v3` 一次＋披露三配置各一次）。各后继批均待本批同号 L1 复核通过并 PM 核收后由 PM 另出。

## 考虑过的替代方案

以下第 1–5 项均为拒绝项（第 4 项另列长期备选），仅作登记，不构成待选项；第 6 项为采纳方案：

1. **开卷读既有集避让**：破坏「未读既有集」独立声明、诱导抄旧题改字、旧集暴露面扩大——拒绝。
2. **放宽跨集阈值或豁免实词片段**：事后调门槛，破坏预注册冻结与防泄漏纪律——拒绝。
3. **缩小每套规模/轮换条目子集**：破坏 24 条目×2＝48 判定与 ≥44/48 的冻结设计——拒绝。
4. **改题型/换键池**：属验证设计重构、周期与风险大，列长期备选——本批拒绝。
5. **保留第 7 套并以 K3 改 10 条后入库**：技术上可过阈值但违反 ADR-0051 §7「修正须声明未见第 7 套题面」、与第 6 套先例不一致、开「门禁失败可改数据重交」先例——拒绝。
6. **K3 闭卷避让＋第 7 套作废＋第 8 套全新预注册**：既解决盲写与跨集避让的结构性冲突，又不开口子、不损防泄漏与一次性原则——采纳（即本 ADR）。

## 钉扎面与复核要求

- 本批 3 路径均不在 `scripts/checker-pins.json` 与 `scripts/spec-pins.json` 内（开工实测：14 个钉扎对象与 3 个规格区段的登记键与本批 3 路径无交集）；不改 `scripts/**`、`.githooks/**`、任何测试集、ADR-0044–0051、`AGENTS.md`、`CHARTER.md`、`ROADMAP.md`、`STATE.md`、`manifest.json`、`knowledge/**`、`runtime/**`、`dist/**`；不创建任何测试集；不新增门禁。
- 本 ADR 为新增 accepted 预注册 ADR、作废既有验收集并引入新撰写协议 K3，按 `AGENTS.md` 9.6 属立法层实质变更，**须同号 L1 非同源复核**（PM 另出复核单）；执行方不得自宣复核通过。未复核通过前本 ADR 不生效、不启动第 8 套撰写批。
- 不得写任何达标结论；理由只登记在 ADR，`CHANGELOG.md` 批次 0315 只记批次、文件与事实。

## 结果

### 正面

- 第 7 套按预注册阻断结论作废并永久降级，不开「门禁失败可改数据重交」先例；K3 把「盲抽」改为「带反馈的闭卷写作」，在不扩大旧集暴露面、不破「未读既有测试集文本」声明的前提下，于撰写期系统性清除跨集趋同；第 8 套在撰写之前完成规模、固定映射、键池口径、K3 协议与判据的全量冻结。

### 负面

- n=48 的统计功效有限（决定三第 4 款披露）：真值 0.85 时误过概率 13.4%，通过点 CI 宽 16.3 个百分点且条目内相关可能使其更宽；一次性验证存在未达标的真实可能，未达标即停机、换集须全新预注册。
- K3 oracle 为新增治理设施，须由 PM 封签并钉入撰写单，其实现与输出面合规性须在撰写批与入库批复核；撰写、入库、验证、标记统一复评均未发生；C1 仍未达标；v3 冻结生效仅治理层，不宣称 v3 有效。

### 需要跟进的事项

- T-292（本批 done）：本 ADR 的批次 0315 登记；同号 L1 复核待 PM 另出。
- T-254（保持 open）：第 8 套撰写批、入库批与只读一次性验证批须待本批同号 L1 复核通过并 PM 核收后另出；达标宣称、标记复评与检查器口径切换须另批由人类裁定并走 L1。

## 影响

仅预注册治理文书与作废登记：不改任何脚本、知识文件、测试集、标记、阈值与口径；不创建 `knowledge/fresh8-testset.jsonl`；默认检索行为与输出不变；未验证前不产生任何对外能力宣称。

## 非声称

本 ADR 不创建测试集、不运行检索、不宣称 C1 达标、不宣称 v3 有效、不宣称可达 44/48；C1 未达标；v3 冻结生效仅治理层；第 5 套一次性已消耗停机并永久退出；第 6 套作废、永久降级退出；第 7 套作废、永久降级退出；第 8 套仅预注册（未撰写未创建未验证）；旧四套仅开发/回归；4 条标记、阈值 0.9、口径甲、top-3、键池映射、`--c1-v2` 默认关闭均未动；M6 未 closed；T-254 保持 open；T-289/T-290/T-291 done；T-292 本批 done；v1.0.0/D6-v7 不变；manifest `release_state=development`（发布点未重定，发布时须更新 release_state 与 tag）。
