# ADR-0051: 第 7 套 C1 验收集预注册＋第 6 套作废（72 条 H-001–H-072；K2 严格协议＋跨集查重<8＋问句套语撰写规范；主配置 --c1-v3 一次性验证）

- **状态**：accepted
- **日期**：2026-12-27
- **决策者**：人类责任方
- **裁定**：2026-12-27，人类责任方对第 6 套处置与第 7 套预注册作出裁定（裁定行逐字如下）。
- **裁定行（逐字）**：「第六套作废并另立新预注册ADR」
- **登记**：同次人类指令「推送310。第六套作废并另立新预注册ADR」中的推送部分已由 PM 执行完成——`git push origin main` 成功 `4a62c3f..3a1f573`，远端 main＝`3a1f5730f18c6d598b2b2cf3f6a1d6804ec797f3`、ahead 0；本 ADR 办理其中「第六套作废并另立新预注册ADR」部分。
- **登记解读**（逐项登记）：
  1. 第 6 套 C1 验收集（G 集）作废并永久降级，不入库、不验证、不计分、不作第 7 套素材或调参来源；
  2. 另立本 ADR 作为第 7 套未见验收集（H 集）的全新预注册；
  3. 第 7 套沿 ADR-0049 框架与阈值：72 条＝判定 48＋披露 24、主配置 `--c1-v3` 一次性、门槛 ≥44/48、口径甲/top-3/阈值 0.9、三披露配置、K2 严格协议、跨集查重 <8；`query_id` 前缀改为 `H-`；
  4. 新增问句套语撰写规范（仅约束第 7 套撰写，不放宽任何机械查重阈值）。
- **serves_charter**：服务于 C1（小模型可用）——按 ADR-0044 F-2 的范围限定与分层口径，预注册冻结第 7 套未见验收集的规模、覆盖、路径与 ID 映射、键池口径、防泄漏协议、问句套语撰写规范、判据与一次性验证程序（主配置 `--c1-v3`，ADR-0048 冻结 COMB3 参数），并登记第 6 套作废；不修改 C1 承诺句与检查句；不修改任何既有测试集；不宣称 C1 达标。
- **grounding_refs**（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；sha256 为执行会话开工实测）：
  - `round157-artifacts/pm-acceptance-batch0311-s4.md`（6247 B）sha256 f360464d3cc5f360a4c2886aa1c59e7642ffe7f7af6bd7badb123fda9f90e77d；
  - `round157-artifacts/STOP-batch0311-S4.json`（9171 B）sha256 360532ede494c7d1c45a682184f60f3d6ea8b562849f55bfe8ffc6079ffd2ff6；
  - `round157-artifacts/pm-acceptance-batch0309-closure.md`（7551 B）sha256 1fca93e5c6fa741cbccbaaed37d279a756a9200f4eb79af348044a618049f4bb；
  - `round157-artifacts/pm-compliance-0309.md` sha256 4f85c6184f0c40c04b958b19c6b2284f23f8335fe7e4167ff05b483abd64919a；
  - `round157-artifacts/pm-acceptance-batch0310-l1-review.md`（4576 B）sha256 423ed15dc6a8363ed444f34bf6c7eb00a2750d59058e3c190a6d95bbf6c3cfd6；
  - `round157-artifacts/pm-acceptance-batch0310.md` sha256 7690bafeecd697dbdf6100a5123434e8fbce14169d5896ac080dcebc8ec89a79；
  - `round157-artifacts/pm-hardblock-adoption-0308.md` sha256 d99bf435b1c4dfd8db5215f2a642ed81a30455a98149cdbcb99c4ac157d674bd；
  - `round157-artifacts/pm-compliance-0308-l1.md` sha256 a2a99cd4cef4f213e8dba3b90b3cca3541b4beed3474e7af2d2480eb3176d649；
  - `round157-artifacts/pm-rca-batch0308-overreach.md` sha256 e8ecc433d68dfe1b5a24aa5ba2c15e7a802254d77a000196baa11c5fe8584c10；
  - `task-briefs/batch0309-sixth-set-authoring.md` sha256 13103e1385fa671930ea229b203dec84f08e597f69fa227053ac3084b1a584f6（第 6 套撰写单，其 §3 为 G 集 72 行固定映射表，本 ADR H 表与之同序同 key/同 expected，仅 G→H）；
  - `task-briefs/batch0311-fresh6-ingest.md` sha256 14c00ac2427c12a042aaff7cba2d02bbb143dfcd12dd2411f5a8aeb26026c828；
  - `task-briefs/batch0312-seventh-set-prereg.md`（本批执行单）sha256 0065f42bfceccab55b989c61e091c5542cb395bdd88a00960ed250365351dfad；
  - `adr/0047-c1-retrieval-v3-improvement-prereg.md`（112 行 15241 B）sha256 35480c4e2ac5472788ccb69bf8cfd3eb0862eba33ee069c03f8e07d2b223376c；
  - `adr/0048-c1-retrieval-v3-freeze.md` sha256 d1117b39eeabf0255755980216f98fb2b4e0c0d155e5a13f99a0189de8fc57aa；
  - `adr/0049-c1-sixth-validation-set-prereg.md`（126 行 15869 B）sha256 f7d45e55c9a07cba547c6ae9b1c549a1014dde26b5d0b73df7d6f87db37c356f；
  - `adr/0050-hard-block-governance.md` sha256 601f34d85bfd59d92f436ffd908f084584928c40f4ff0e03ab64b80535906419；
  - `round157-artifacts/fresh6-r157/queries.jsonl`（32228 B，仅 sha 核对、未读题面）sha256 7724dd3eb209d421b744e3deb73a890697aa604c18b62a4313e78cfbbee58a6e。
- **affected_files**（恰 3 个）：
  1. `adr/0051-c1-seventh-validation-set-prereg.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-291 一行，284→285 行，原 284 行逐字节不变，T-254 不动）；
  3. `CHANGELOG.md`（仅文末追加批次 0312 事实条目）。

## 背景

- C1 现状：阈值 0.9、口径甲（`paraphrase` 档、每查询 top-3 候选、条目级召回，命中＝expected ∈ matched）；第 5 套一次性主配置 `--c1-v2` 实测 42/48＝87.50%，未达 ≥44/48 门槛，按 ADR-0046 §5 预注册处置立即停机；第 5 套一次性已消耗、永久退出开发与复验；C1 未达标。v3 演进：0305 开发（旧四套 COMB3 合计 99/108，仅开发/回归用途）→ 0306 ADR-0048 冻结（`--c1-v3` 默认关闭）→ 0306 重审 L1 PASS-WITH-NOTES＋PM 核收后 v3 冻结自 2026-12-27 生效（仅治理层；不宣称 v3 有效）。
- 第 6 套事件链：ADR-0049 预注册（0308 批，accepted）→ 0309 独立撰写批产出 `fresh6-r157/queries.jsonl`（72 行 32228 B；撰写会话越权件经人类裁定「309产出只作废不合规的部分」作废，PM 收尾核收 `pm-acceptance-batch0309-closure.md` 判技术交付 ACCEPT，结论不含入库资格）→ 0311 入库批机械核对停在 S4：72 条新 value × 144 条既有 paraphrase value（旧四套 72＋第 5 套 72）＝10368 对，**max LCS＝10、≥6＝192 对、≥8＝18 对、完全重复 0**（执行方读数经 PM 自写 DP 脚本独立复算逐项一致）；分集 max/≥8 对数：retrieval 8/1、holdout 7/0、validation 9/1、confirmation 6/0、第 5 套 10/16；18 对 ≥8 中 14 对为问句套语尾（如「概念指的是什么?」8 字、「,这一概念如何定义?」10 字、「的做法,指的是什么?」10 字），4 对为实词片段（「只能由自然人或法人」9、「把可能出岔子的地方」9、「、管到哪、谁批的」8、「陈述所指向的那个」8）。
- 按 ADR-0049 §4「跨集最大连续重合 <8 字符，≥8 阻断入库」，第 6 套不得入库：0311 批 0 提交、未入库、未运行检索、未计分、未曝光于验证；PM 核收 `pm-acceptance-batch0311-s4.md` 判 0311 执行 ACCEPT（合规、S4 成立、回退完整），处置待人类裁定。
- 人类责任方 2026-12-27 裁定「第六套作废并另立新预注册ADR」：第 6 套作废并永久降级，另立本 ADR 预注册第 7 套；针对 0311 暴露的问句套语尾重合形态，在撰写规范层新增禁用尾语清单（仅约束第 7 套撰写），机械查重阈值保持 <8 不放宽。
- **冻结时点声明**：本 ADR 全部参数在未见任何第 7 套查询之前冻结——本批开工时第 7 套查询尚不存在（`knowledge/fresh7-testset.jsonl` 不存在），执行会话未读取或创建任何第 7 套查询内容；本批不读第 5 套 `knowledge/fresh-testset.jsonl` 与第 6 套 `fresh6-r157/queries.jsonl` 题面正文（仅用其 sha、STOP 读数与 PM 记录）、不运行任何检索/计分。后续撰写与一次性验证均在本预注册冻结（且同号 L1 复核通过、PM 核收）之后。

## 决定一：第 6 套作废并永久降级

- 第 6 套 C1 验收集（G 集，ADR-0049 预注册、0309 撰写产出）正式状态：**作废／永久降级**。
- 不得入库（`knowledge/fresh6-testset.jsonl` 不存在且本批不创建、后续任何批次不得创建）；不得对其运行一次性验证或任何检索/计分；不得作为第 7 套或任何后续集的素材、改写底稿或调参来源。
- `round157-artifacts/fresh6-r157/` 仅作审计留存，不得移入 `knowledge/`；其 sha256 登记于 grounding_refs 供审计核对。
- 第 6 套题面曾在撰写/入库核对环节曝光（未运行检索计分），按已曝光集永久退出开发与复验，与第 5 套同等处置。
- ADR-0049 文本保留不删不改（历史预注册留痕）；其预注册的验证程序自本 ADR 起对 G 集不再执行，G 集相关后继批（入库/验证）不再出单。

## 决定二：第 7 套预注册（未见集；撰写/入库/验证均另批）

预注册并冻结**第 7 套未见验收集（H 集）**的规模、覆盖、路径与 ID 映射、键池口径、防泄漏协议、问句套语撰写规范、判据与一次性验证程序。以下各款全部冻结写死，无待调项；可增补说明，不得缺项、不得改值。

### 1. 目的与规模

第 7 套未见验收集（H 集）预注册；按 ADR-0044 F-2 对 C1 定义改写型档以主配置 `--c1-v3`（COMB3 冻结参数，ADR-0048）做**一次性（one-shot）**验证。本 ADR 不创建测试集、不运行检索、不宣称达标。

72 条＝24 条目×（2 条定义改写型〔判分档，48 条〕＋1 条情境口语型〔披露档，24 条〕）。24 条目＝16 术语（`knowledge/anchored-entries.jsonl` 行序：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord）＋8 方法（`knowledge/methods/registry-skeleton.md` 中 `^#### M-` 出现序：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01）。池即全量本体（16）＋方法（8），24 条目全覆盖，无新增未覆盖条目；第 7 套须为全新独立撰写，不得复用第 5 套、第 6 套或旧四套任何 query 文本/素材。

### 2. 路径、ID 与行序（72 行固定映射表）

- 集文件 `knowledge/fresh7-testset.jsonl`（尚未创建，本批不得创建；由后继撰写批独立撰写、经 PM 核收与入库批机械核对后入库并登记；STATE.md/锚点等随入库批按规则处理）。
- `query_id` 前缀 `H-`（不复用 F/Q/V/C/G），共 72 行 `H-001`…`H-072`，固定映射如下表；逐行与 ADR-0049 §2/§3 固定行序及其 0309 撰写单 §3 G 表同序、同 key、同 expected，仅 G→H：`H-001`–`H-032` 术语定义改写型（16 术语×2，`key=term`）、`H-033`–`H-048` 方法定义改写型（8 方法×2，`key=method_name`）、`H-049`–`H-064` 术语情境口语型（16 术语×1，`key=term` 走本体池）、`H-065`–`H-072` 方法情境口语型（8 方法×1，`key=scenario`）。键池口径按 ADR-0047 §7 澄清，不追溯既有集。

| query_id | 分档 | key 池 | expected |
|---|---|---|---|
| H-001 | 定义改写型 | `term` | Project |
| H-002 | 定义改写型 | `term` | Project |
| H-003 | 定义改写型 | `term` | Actor |
| H-004 | 定义改写型 | `term` | Actor |
| H-005 | 定义改写型 | `term` | Commitment |
| H-006 | 定义改写型 | `term` | Commitment |
| H-007 | 定义改写型 | `term` | Deliverable |
| H-008 | 定义改写型 | `term` | Deliverable |
| H-009 | 定义改写型 | `term` | Constraint |
| H-010 | 定义改写型 | `term` | Constraint |
| H-011 | 定义改写型 | `term` | Outcome |
| H-012 | 定义改写型 | `term` | Outcome |
| H-013 | 定义改写型 | `term` | Assertion |
| H-014 | 定义改写型 | `term` | Assertion |
| H-015 | 定义改写型 | `term` | Accountable |
| H-016 | 定义改写型 | `term` | Accountable |
| H-017 | 定义改写型 | `term` | Responsible |
| H-018 | 定义改写型 | `term` | Responsible |
| H-019 | 定义改写型 | `term` | Subject |
| H-020 | 定义改写型 | `term` | Subject |
| H-021 | 定义改写型 | `term` | HumanActor |
| H-022 | 定义改写型 | `term` | HumanActor |
| H-023 | 定义改写型 | `term` | LegalEntity |
| H-024 | 定义改写型 | `term` | LegalEntity |
| H-025 | 定义改写型 | `term` | AIActor |
| H-026 | 定义改写型 | `term` | AIActor |
| H-027 | 定义改写型 | `term` | Contract |
| H-028 | 定义改写型 | `term` | Contract |
| H-029 | 定义改写型 | `term` | ProjectCharter |
| H-030 | 定义改写型 | `term` | ProjectCharter |
| H-031 | 定义改写型 | `term` | TailoringRecord |
| H-032 | 定义改写型 | `term` | TailoringRecord |
| H-033 | 定义改写型 | `method_name` | `M-EST-01` |
| H-034 | 定义改写型 | `method_name` | `M-EST-01` |
| H-035 | 定义改写型 | `method_name` | `M-DEC-01` |
| H-036 | 定义改写型 | `method_name` | `M-DEC-01` |
| H-037 | 定义改写型 | `method_name` | `M-RISK-01` |
| H-038 | 定义改写型 | `method_name` | `M-RISK-01` |
| H-039 | 定义改写型 | `method_name` | `M-EV-01` |
| H-040 | 定义改写型 | `method_name` | `M-EV-01` |
| H-041 | 定义改写型 | `method_name` | `M-PROC-01` |
| H-042 | 定义改写型 | `method_name` | `M-PROC-01` |
| H-043 | 定义改写型 | `method_name` | `M-CHAR-01` |
| H-044 | 定义改写型 | `method_name` | `M-CHAR-01` |
| H-045 | 定义改写型 | `method_name` | `M-QUAL-01` |
| H-046 | 定义改写型 | `method_name` | `M-QUAL-01` |
| H-047 | 定义改写型 | `method_name` | `M-STATUS-01` |
| H-048 | 定义改写型 | `method_name` | `M-STATUS-01` |
| H-049 | 情境口语型 | `term` | Project |
| H-050 | 情境口语型 | `term` | Actor |
| H-051 | 情境口语型 | `term` | Commitment |
| H-052 | 情境口语型 | `term` | Deliverable |
| H-053 | 情境口语型 | `term` | Constraint |
| H-054 | 情境口语型 | `term` | Outcome |
| H-055 | 情境口语型 | `term` | Assertion |
| H-056 | 情境口语型 | `term` | Accountable |
| H-057 | 情境口语型 | `term` | Responsible |
| H-058 | 情境口语型 | `term` | Subject |
| H-059 | 情境口语型 | `term` | HumanActor |
| H-060 | 情境口语型 | `term` | LegalEntity |
| H-061 | 情境口语型 | `term` | AIActor |
| H-062 | 情境口语型 | `term` | Contract |
| H-063 | 情境口语型 | `term` | ProjectCharter |
| H-064 | 情境口语型 | `term` | TailoringRecord |
| H-065 | 情境口语型 | `scenario` | `M-EST-01` |
| H-066 | 情境口语型 | `scenario` | `M-DEC-01` |
| H-067 | 情境口语型 | `scenario` | `M-RISK-01` |
| H-068 | 情境口语型 | `scenario` | `M-EV-01` |
| H-069 | 情境口语型 | `scenario` | `M-PROC-01` |
| H-070 | 情境口语型 | `scenario` | `M-CHAR-01` |
| H-071 | 情境口语型 | `scenario` | `M-QUAL-01` |
| H-072 | 情境口语型 | `scenario` | `M-STATUS-01` |

- `track` 全为 `paraphrase`；每行恰 6 字段（`query_id,key,value,expected,derivation,track`），键序同既有四套，文件末尾单个换行；`derivation` 统一固定文案，由撰写单在撰写前逐字给出（须声明第 7 套、K2 严格协议、非同源独立撰写、未读既有测试集；沿 ADR-0049 §3 先例）。

### 3. 防泄漏严格协议（K2，沿 ADR-0049 §4，不放宽）

- **撰写方**＝全新独立会话，未参与任何既有测试集撰写、检索机制开发与本轮预注册/复核/执行；**只读 3 个定义文件**（`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`、`GLOSSARY.md`）；禁读其他一切（`scripts/**`、四套既有测试集、`knowledge/fresh-testset.jsonl`（第 5 套）、`fresh6-r157/**`（第 6 套）、`knowledge/concept-bridges.jsonl`、`adr/**`、`CHARTER.md`、`TODO.md`、`CHANGELOG.md`、任何报告/诊断/历史轮次）。
- **禁词 49 词（确认集最保守口径；原文与 NFKC＋casefold 归一后均不得作为子串出现，双形态 0 命中）**：
  1. 16 个术语英文名：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord；
  2. 9 个非空 `label_zh`：`项目`、`参与者`、`承诺`、`交付物`、`成果`、`问责人`、`合同`、`项目章程`、`裁剪记录`；
  3. 8 个方法编号：`M-EST-01`、`M-DEC-01`、`M-RISK-01`、`M-EV-01`、`M-PROC-01`、`M-CHAR-01`、`M-QUAL-01`、`M-STATUS-01`；
  4. 8 个方法主名（标题文本原文）：`三点估算（PERT）`、`WBS 工作分解`、`风险登记与评估`、`挣值分析`、`采购流程`、`项目章程制定`、`验收与缺陷处置`、`状态报告与偏差升级`；
  5. 8 个 `method_name` 字段整值原文：`三点估算（PERT：Program Evaluation and Review Technique）`、`WBS（Work Breakdown Structure，工作分解结构）`、`风险登记与评估（Risk Register and Assessment）`、`挣值分析（EVA：Earned Value Analysis）`、`采购流程（Procurement Process）`、`项目章程制定（Project Charter Development）`、`验收与缺陷处置（Acceptance and Defect Handling）`、`状态报告与偏差升级（Status Reporting and Deviation Escalation）`。
- **连续重合（Unicode 字符计，NFKC＋casefold 双形态取严）**：每条 `value` 与所读 3 文件全文的最大连续重合 **<6 字符**；与期望条目字段文本的最大连续重合 **≤4 字符**（条目字段文本定义同 ADR-0046 §4：术语＝anchored-entries 该行整行＋GLOSSARY 对应条目块；方法＝registry-skeleton 对应 `#### M-` 条目块）。
- **长度与文风**：每条 ≥20 字符、建议 30–120；各条独立撰写，不套统一句式模板；同一条目的 2 条定义改写型须为不同句干/不同切入点的独立改写（互异，不得互为近乎重复）；口语型不得与定义改写型重复。
- **分档定义沿用 ADR-0044**：定义改写型＝全句为概念/方法定义的特征改写、定义式设问收尾、无 S1–S3 特征（第一人称亲历、具体情境叙述、口语求助/选择疑问句）；情境口语型＝满足 S1–S3 任一。
- 72 条全部产出、无 impasse；撰写会话须交 source-note.md（仓库外，随撰写批交付），**逐条登记** source-note（独立性声明、只读/未读清单、依据范围、产出清单、自查结果）。

### 4. 问句套语撰写规范（新增；仅约束第 7 套撰写，不放宽机械查重）

- 定义改写型（H-001–H-048）与情境口语型（H-049–H-072）的问句结尾须多样化；**禁止以通用问句套语结尾**。
- **预注册禁用尾语清单**（校对时 NFKC＋casefold 归一、忽略末尾标点后作后缀匹配；出现任一后缀即视为不合格，撰写机械自检须逐条核对）：`概念指的是什么`、`这一概念如何定义`、`指的是什么`、`的做法指的是什么`、`应如何定义`、`如何定义`、`如何界定`、`指什么`、`是什么`。
- 不得以标点变体、语序变体或全半角变体规避后缀匹配；正文内容改写仍须满足第 3 款 K2 泄漏阈值与第 5 款跨集查重。
- 本规范仅约束第 7 套及以后新集的撰写；不追溯第 5 套/第 6 套判定，不改变任何机械查重阈值（跨集 <8 保持不动）。

### 5. 跨集与集内查重（预注册机械核对，口径不变）

- 第 7 套 72 条 `value` 与旧四套＋第 5 套全部 paraphrase `value`（共 144 条）两两最大连续重合 **<8 字符**（Unicode，NFKC＋casefold 双形态取严）；**≥8 阻断入库**（沿批次 0298 K2 机械核对口径）；集内两两不得出现完全相同的 `value`。
- 明确：**不因第 6 套失败而放宽/豁免阈值**；第 7 套入库批若触发 ≥8 仍按停点阻断并交 PM/人类裁定（不得改数据/调阈值）。第 6 套作废后其 value 不加入查重基准池（基准池仍为旧四套＋第 5 套共 144 条；第 6 套已作废、不得作素材，撰写方禁读）。

### 6. 判据与一次性验证（预注册，沿 ADR-0049 §5/§6）

- **判定档**＝定义改写型 48 条（H-001–H-048，按 `query_id` 统计）；**口径**＝口径甲（`paraphrase` 档、每查询 top-3、条目级召回、命中＝`expected ∈ matched`）；**主配置＝`--c1-v3`**（命令：`python3 scripts/retrieve_knowledge.py --testset knowledge/fresh7-testset.jsonl --c1-v3`，取 `--report` 计分，并保存 `--json`）；阈值 0.9 不变 → **判定门槛：命中 ≥44/48**（44/48＝0.9167；43/48＝0.8958 未达）。
- **一次性**：主配置**只运行一次**；不得因结果重跑、换工具、改参数或改判据；`--report` 与 `--json` 原始输出存原件并列 sha；一次性消耗不因结果改变。
- **披露（各只运行一次、不参与判定）**：① 默认通道（不带 `--c1-v2`、`--c1-v3`）；② `--c1-v2`；③ `--c1-v3 --concept-bridges`；均对定义改写型 48 条与情境口语型 24 条读数披露。
- 情境口语型 24 条（H-049–H-072）：只披露，不设阈值、不驱动标记、不计入判定。
- **结果处置预注册**：主配置 ≥44/48 → C1 在「定义改写型档＋口径甲＋主配置 `--c1-v3`（ADR-0048 冻结 COMB3）」下达标，但任何达标宣称、标记复评、检查器口径切换须另批由人类裁定并走 L1；<44/48 → 未达标，立即停机、不得宣称、不得同集调参或改判据；换集须全新预注册（不设次数上限；已曝光/作废集永久降级：第 5 套、第 6 套永久退出、不得作素材或调参来源）。
- **运行失败处置**（同 ADR-0049）：若主配置运行报错或输出不完整，记录异常并按「未取得有效验证」处理，不得重跑补测；如需修复，只能另建全新集并重新预注册。
- **统计披露**（沿 ADR-0046 §6 原文）：判分档 n=48，门槛 44/48，容错 4 题，单题 2.08 个百分点；独立同分布二项近似下，真值 0.80 时误过 2.5%、真值 0.85 时误过 13.4%、真值 0.90 时通过 46.9%；通过点 95% CI（Wilson）[0.804, 0.967]（宽 16.3 个百分点）；同一期望条目的 2 条定义改写型共享条目文本，条目内相关使有效样本量小于 48，CI 可能更宽。本披露不改变判据。

### 7. 冻结与修改规则

本 ADR 冻结后不得修改；如有修改须另立修正 ADR，并声明修改时未见任何第 7 套题面/结果。后继批：撰写批（另批，全新独立撰写会话；仓库外产出 queries.jsonl＋source-note.md；经 PM 核收）→ 入库批（PM 机械核对 schema、固定映射、禁词、长度、两条 LCS、问句套语后缀、跨集/集内查重、文件度量后落盘 `knowledge/fresh7-testset.jsonl`，并处理 STATE/锚点/术语等登记）→ 只读一次性验证与登记批（独立会话；主配置 `--c1-v3` 一次＋披露三配置各一次）。各后继批均待本批同号 L1 复核通过并 PM 核收后由 PM 另出；同号 L1 复核按 `AGENTS.md` 9.6 判定与 PM 另出单。

## 考虑过的替代方案

以下第 1–5 项均为拒绝项，仅作登记，不构成待选项；第 6 项为采纳方案：

1. **保留 ADR-0049 原样、仅作废第 6 套，不另立新 ADR**：无法为第 7 套提供冻结预注册（ID 前缀、路径、套语规范均无落点），撰写与验证将失去先冻结后验证的治理锚——拒绝。
2. **对第 6 套修改数据/放宽阈值后补入库**：违反预注册冻结与防后验调参原则，K2 阈值字面已冻结、不得后验豁免——拒绝。
3. **放宽跨集查重阈值或免除套语重合**：削弱防泄漏且属事后放宽；替代做法＝在撰写规范层新增禁用尾语清单（决定二第 4 款），机械阈值保持 <8 不动——拒绝。
4. **复用/改写第 6 套题面为 H 集**：素材污染且第 6 套题面已曝光，违反全新独立撰写与已曝光集永久降级——拒绝。
5. **第 7 套改规模/改判据/改主配置**：无依据漂移（72＝48＋24、≥44/48、`--c1-v3` 均为既有裁定参数）——拒绝。
6. **保留 ADR-0049 框架与阈值、更换 query_id 前缀为 H 并新增问句套语撰写规范**：既维持防泄漏与判据冻结，又针对 0311 暴露的套语尾重合形态在撰写层治理——采纳（即本 ADR）。

## 钉扎面与复核要求

- 本批 3 路径均不在 `scripts/checker-pins.json` 与 `scripts/spec-pins.json` 内（开工实测：14 个钉扎对象与 3 个规格区段的登记键与本批 3 路径无交集）；不改 `.githooks`；不新增门禁；不创建 `knowledge/fresh7-testset.jsonl`、不改任何脚本/知识文件/测试集/标记/阈值/既有 ADR（ADR-0044–0050 一字不动）/CHARTER/AGENTS/STATE/manifest/knowledge。
- 本 ADR 为新增 accepted 预注册 ADR 并作废既有验收集，按 `AGENTS.md` 9.6 属立法层实质变更，**须同号 L1 非同源复核**（PM 另出复核单）；执行方不得自宣复核通过。未复核通过前不得宣称本预注册生效、不得启动第 7 套撰写批。
- 不得写任何达标结论；理由只登记在 ADR，`CHANGELOG.md` 批次 0312 只记批次、文件与事实。

## 结果

### 正面

- 第 6 套按预注册阻断结论作废并永久降级，杜绝改数据/放宽阈值补入库的后验调参路径；第 7 套在撰写之前完成规模、固定映射、键池口径、防泄漏协议、问句套语规范与判据的全量冻结；问句尾语多样化在撰写层治理 0311 暴露的套语重合形态，机械查重阈值不放宽。

### 负面

- n=48 的统计功效有限（决定二第 6 款披露）：真值 0.85 时误过概率 13.4%，通过点 CI 宽 16.3 个百分点且条目内相关可能使其更宽；一次性验证存在未达标的真实可能，未达标即停机、换集须全新预注册。
- 撰写、入库、验证、标记统一复评均未发生；C1 仍未达标；v3 冻结生效仅治理层，不宣称 v3 有效。

### 需要跟进的事项

- T-291（done）：本 ADR 的批次 0312 登记；同号 L1 复核待 PM 另出。
- T-254（保持 open）：第 7 套撰写批、入库批与只读一次性验证批须待本批同号 L1 复核通过并 PM 核收后另出；达标宣称、标记复评与检查器口径切换须另批由人类裁定并走 L1。

## 影响

仅预注册治理文书与作废登记：不改任何脚本、知识文件、测试集、标记、阈值与口径；不创建 `knowledge/fresh7-testset.jsonl`；默认检索行为与输出不变；未验证前不产生任何对外能力宣称。

## 非声称

本 ADR 不创建测试集、不运行检索、不宣称 C1 达标、不宣称 v3 有效、不宣称可达 44/48；C1 未达标；v3 冻结生效仅治理层；第 5 套一次性已消耗停机并永久退出；第 6 套作废、永久降级退出；旧四套仅开发/回归；4 条标记、阈值 0.9、口径甲、top-3、键池映射、`--c1-v2` 默认关闭均未动；M6 未 closed；T-254 保持 open；T-289 done；T-290 done；T-291 done；v1.0.0/D6-v7 不变；manifest `release_state=development`（发布点未重定，发布时须更新 release_state 与 tag）。
