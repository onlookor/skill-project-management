# ADR-0055: 第 9 套 C1 验收集预注册（J 集 72 条 J-001–J-072；K3 闭卷避让协议；K2 禁词按冻结后文本 55 词；查重池 216；主配置 --c1-v3 一次性 ≥44/48）

- **状态**：accepted
- **日期**：2026-12-28
- **决策者**：人类责任方（既有裁定）；执行：批次 0323 全新独立执行会话
- **依据行**：依人类 2026-12-27 路线 A 裁定选 A「语料层充实先行（推荐）」及四问答复（①先 ADR 后执行（推荐）②既有来源＋技能自身表述（推荐）③判据不变、池扩 216（推荐）④先闭环 0318 再启动（推荐））、2026-12-28 对 0320 S3 停点处置裁定 A「仅补 label_zh（推荐）」、以及 ADR-0053 决定三对第 9 套（J 集）的预授权（经 ADR-0054 部分取代条款第 6 条承接并编号让位）。本 ADR 为既有裁定下的**执行性预注册，不新增人类裁定事项**；不修改 ADR-0051/0052/0053/0054 原文与状态行。
- **编号顺延说明**：ADR-0053 决定三原写「第 9 套须另立 ADR-0054」；因 ADR-0054 已用于 0321 路线 A 范围修订，ADR-0054 部分取代条款第 6 条将第 9 套预注册编号让位为 **ADR-0055**（即本 ADR）。
- **serves_charter**：服务于 C1（小模型可用）——按 ADR-0044 F-2 的范围限定与分层口径，预注册冻结第 9 套未见验收集的规模、覆盖、路径与 ID 映射、键池口径、K3 闭卷避让协议（K2 按 0322 冻结后文本重述为 55 禁词＋LCS 更紧约束＋闭卷避让门）、跨集查重池 216、判据与一次性验证程序（主配置 `--c1-v3`，ADR-0048 冻结 COMB3 参数）；不修改 C1 承诺句与检查句；不修改任何既有测试集；不宣称 C1 达标。
- **grounding_refs**（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；sha256 为本执行会话开工实测，证据 `round157-artifacts/exec0323-baseline.txt`、`exec0323-k2-derived.txt`）：
  - `task-briefs/batch0323-adr0055-fresh9-prereg.md`（123 行 19002 B，本批执行单，同目录 `.sha256` 侧车 `sha256sum -c` 通过）sha256 9a1f738bd3cc1a555b025857315afa85a46d79cdfeae7ee375674bccd087dc50；
  - `adr/0046-c1-fifth-validation-set-prereg.md`（116 行 12525 B）sha256 155561fdf586b031a087b0178d1a564c82ff70af8f300521ec981d883fa9be2a（§4 条目字段文本定义、§5 预注册处置、§6 统计披露）；
  - `adr/0048-c1-retrieval-v3-freeze.md`（80 行 12955 B）sha256 d1117b39eeabf0255755980216f98fb2b4e0c0d155e5a13f99a0189de8fc57aa（v3 冻结 COMB3）；
  - `adr/0051-c1-seventh-validation-set-prereg.md`（225 行 26972 B）sha256 2c7c9a1ad43a6c069cf327fb2467be360e9e1973e5fd0eedcc6ef0c3f2d3bb87（§3 禁词原文、§4 禁用尾语 9 条、§6 判据）；
  - `adr/0052-c1-eighth-validation-set-prereg.md`（243 行 29469 B）sha256 07ceedf3fd879930699e42435aee2e2c8b8af23e9afd45c714666852f9160c71（决定二 K3 全文；决定三 I 表＝本 ADR J 表的逐行基准；第 4 款判据与统计披露）；
  - `adr/0053-corpus-enrichment-prereg.md`（142 行 22355 B）sha256 c58a967ee8638089df7c28b2aa4a4adcaf697fd9555860dff8d3dfadce112851（决定三第 9 套预授权、池 216、判据不变）；
  - `adr/0054-corpus-enrichment-scope-amendment.md`（74 行 11591 B）sha256 810e79ec6cfd47a75f8a17c469e61e96105d54196d3c54791fa59f166cabd40b（部分取代条款第 2/6 条：15/16 label_zh、编号让位 ADR-0055、禁词按 55 计以本 ADR 实测冻结为准）；
  - `knowledge/anchored-entries.jsonl`（16 行 11259 B，0322 冻结后）sha256 29d298cf0e88bf996ec1a3e0414c1c6f74c12319dc194e050b5cf8d7c6ed41e8；
  - `GLOSSARY.md`（804 行 78652 B，0322 冻结后）sha256 8131649d6ff6d45973d18c8e099e30cdab5f8f63f594d8e164f7b0879267afeb；
  - `knowledge/methods/registry-skeleton.md`（162 行 12595 B）sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb。
- **affected_files**（恰 3 个）：
  1. `adr/0055-c1-ninth-validation-set-prereg.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-298 一行，291→292 行，原 291 行逐字节不变，T-254 不动）；
  3. `CHANGELOG.md`（仅文末追加批次 0323 事实条目）。

## 背景

### 1. 现状与口径（如实登记）

- **C1 未达标**：第 5 套一次性主配置 `--c1-v2` 实测 42/48 未达 ≥44/48，一次性已消耗、永久退出开发与复验；第 8 套（I 集）一次性主配置 `--c1-v3` 实测 **42/48＝87.50%**（术语 26/32、方法 16/16）未达 ≥44/48，按 ADR-0052 决定三第 4 款停机，一次性已消耗、永久退出开发与复验；第 6/7 套作废、永久降级；旧四套仅开发/回归用途，仅覆盖 18/24 检索条目、存在盲区且系统性乐观。冻结参数 v3 仅治理层生效，**不宣称 v3 有效**；M6 未 closed；T-254 open；v1.0.0/D6-v7 不变；manifest `release_state=development`。
- **0322 后语料冻结面**（本批开工实测与执行单一致，`exec0323-k2-derived.txt`）：`knowledge/anchored-entries.jsonl` 16 行 sha256 29d298cf0e88bf996ec1a3e0414c1c6f74c12319dc194e050b5cf8d7c6ed41e8；`GLOSSARY.md` 804 行 sha256 8131649d6ff6d45973d18c8e099e30cdab5f8f63f594d8e164f7b0879267afeb；`knowledge/methods/registry-skeleton.md` 162 行 sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb。`label_zh` 注册 **15/16** 条（Subject 无 label，缺口保留并继续登记）。
- **前批链**：0319 ADR-0053 预注册路线 A 并预授权第 9 套 → 0320 执行批停 S3（定义大改写触发 `check_unusable_at_small_scale`，PM 回退，草稿废止）→ 0321 ADR-0054 范围修订（人类裁定 A「仅补 label_zh（推荐）」，已 L1 PASS 并推送）→ 0322 执行仅补 6 条 `label_zh`＋桥接 60→63 重冻＋GLOSSARY 镜像（已 L1 PASS、PM 核收 ACCEPT 并推送至 549292f5c0e8a7f1165080cd094b083458ec81a4）。本批开工基线 HEAD＝`origin/main`＝549292f5c0e8a7f1165080cd094b083458ec81a4、porcelain 0。
- **冻结时点声明**：本 ADR 全部参数在未见任何第 9 套查询之前冻结——本批开工时第 9 套尚不存在（`knowledge/fresh9-testset.jsonl` 不存在）；执行会话未读取任何测试集正文（含第 5/6/7/8 套与旧四套）、未创建任何测试集、未撰写任何题面、未运行任何检索/计分。后续撰写、入库与一次性验证均在本预注册冻结（且同号 L1 复核通过、PM 核收）之后另批执行。

## 决定一：K3 协议与 K2 按冻结后文本重述（禁词 55 词）

### 1. K3 适用范围与读面

- K3＝ADR-0052 决定二**全部条款**（K2 全部机械项＋闭卷避让门＋交稿硬门＋入库复跑＋口径声明），适用于第 9 套；旧集暴露面不扩大。
- 撰写方＝全新独立会话，未参与任何既有测试集撰写、检索机制开发与本轮预注册/复核/执行；**只读 3 个定义文件**（`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`、`GLOSSARY.md`）；禁读清单照 ADR-0052 决定二第 1 款（`scripts/**`、旧四套既有测试集、`knowledge/fresh-testset.jsonl`（第 5 套）、`fresh6-r157/**`、`fresh7-r157/**`、`fresh6/7/8` 目录、`knowledge/concept-bridges.jsonl`、`adr/**`、`CHARTER.md`、`TODO.md`、`CHANGELOG.md`、任何报告/诊断/历史轮次）**并增列第 8 套**（`knowledge/fresh8-testset.jsonl`、`fresh8-r157/**` 等第 8 套一切载体）。

### 2. 禁词由 49 改按冻结后文本实测为 55 词（逐项列全；不得沿用旧计数）

依 ADR-0053 决定三与 ADR-0054 部分取代条款第 6 条：0322 补 6 条 `label_zh` 后，禁词＝原 49＋6＝**55**（Subject 缺口不再计）。执行方已从冻结 JSONL/registry **独立提取核对**（`exec0323-k2-derived.txt`：15 条非空 `label_zh` 逐字、16 术语行序、8 编号/8 主名/8 整值同单同序、55 词两两互异）：

1. **16 个术语英文名**（同 ADR-0051 §3 原文；anchored 行序）：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord；
2. **15 个非空 `label_zh` 原文**（逐字取 `anchored-entries.jsonl` 值，含其中空格）：既有 9 条＝项目、参与者、承诺、交付物、成果、问责人、合同、项目章程、裁剪记录；0322 新增 6 条＝约束、断言、执行者、人类参与者、法人实体、AI 参与者（「AI 参与者」中 AI 与参与者之间有一个空格，逐字保留）；
3. **8 个方法编号**（同 ADR-0051 §3）：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01；
4. **8 个方法主名**（同 ADR-0051 §3）：三点估算（PERT）、WBS 工作分解、风险登记与评估、挣值分析、采购流程、项目章程制定、验收与缺陷处置、状态报告与偏差升级；
5. **8 个 `method_name` 整值原文**（同 ADR-0051 §3）：三点估算（PERT：Program Evaluation and Review Technique）、WBS（Work Breakdown Structure，工作分解结构）、风险登记与评估（Risk Register and Assessment）、挣值分析（EVA：Earned Value Analysis）、采购流程（Procurement Process）、项目章程制定（Project Charter Development）、验收与缺陷处置（Acceptance and Defect Handling）、状态报告与偏差升级（Status Reporting and Deviation Escalation）。

命中判据不变：每条 `value` 中，上述 55 词**原文与 NFKC＋casefold 归一后均不得作为子串出现，双形态 0 命中**。

### 3. 连续重合与文风（更紧约束声明）

- **连续重合（Unicode 字符计，NFKC＋casefold 双形态取严）**：每条 `value` 与所读 3 文件全文的最大连续重合 **<6 字符**；与期望条目字段文本的最大连续重合 **≤4 字符**（条目字段文本定义同 ADR-0046 §4：术语＝anchored-entries 该行整行＋GLOSSARY 对应条目块；方法＝registry-skeleton 对应 `#### M-` 条目块）。**3 定义文件经 0322 增长（label_zh 补齐＋GLOSSARY 镜像行），上述约束较前套更紧，撰写与入库核对均须按本 ADR grounding_refs 冻结后文本执行，不得按旧文本核对。**
- 长度与文风（沿 ADR-0052 决定二第 1 款）：每条 ≥20 字符、建议 30–120；各条独立撰写、不套统一句式模板；同一条目的 2 条定义改写型须为不同句干/不同切入点的独立改写（互异，不得互为近乎重复）；口语型不得与定义改写型重复。
- 分档定义沿用 ADR-0044：定义改写型＝全句为概念/方法定义的特征改写、定义式设问收尾、无 S1–S3 特征（第一人称亲历、具体情境叙述、口语求助/选择疑问句）；情境口语型＝满足 S1–S3 任一。
- **禁用尾语 9 条**（逐字沿用 ADR-0051 §4/ADR-0052 决定二；校对时 NFKC＋casefold 归一、忽略末尾标点后作后缀匹配，出现任一后缀即不合格，不得以标点/语序/全半角变体规避）：`概念指的是什么`、`这一概念如何定义`、`指的是什么`、`的做法指的是什么`、`应如何定义`、`如何定义`、`如何界定`、`指什么`、`是什么`。
- **跨集 <8 与集内无完全重复**：新集 72 条 `value` 与基准池 216 条（见决定二第 3 款）两两最大连续重合 **<8 字符**（Unicode、NFKC＋casefold 双形态取严），**≥8 阻断入库**；集内两两不得出现完全相同的 `value`。
- 72 条全部产出、无 impasse；撰写会话须交 source-note.md（仓库外，随撰写批交付），逐条登记独立性声明、只读/未读清单、依据范围、产出清单、自查结果。

### 4. K3 闭卷避让门（oracle 按新池 216 重封）

沿用 ADR-0052 决定二第 2–5 款，并按 ADR-0053 决定三重封：

- **PM 封签只读 oracle**（路径 `round157-artifacts/k3-dedup-oracle.py`）**按新池 216 条重封**，其 sha256 由 PM 钉入第 9 套撰写单；撰写方不得改动脚本。
- oracle 只读池仅 `value/track/query_id/expected` 四字段；**只回显**作者自身草稿每条对既有池的 max LCS、≥6/≥8 对计数、命中 ≥6 的自身片段（仅截取作者自己草稿的子串）与长度、既有集名/query_id 定位、批内两两读数；**不输出任何既有 query 文本或对照串**。
- 作者可反复运行 oracle 改写自身草稿；不得改脚本、不得绕过 oracle 直读既有集、不得改变 key/expected/映射；改写仍须满足 K2 全部机械项（禁词 55、两条 LCS、长度、互异、尾语、跨集<8、集内不重复）。
- 交稿硬门：跨集 **0 对 ≥8**、0 完全重复、批内 0 重复；source-note 须登记 oracle 调用轮次、最终读数、脚本 sha 与「未读既有集文本」声明。
- 入库批仍按原口径独立复跑跨集查重（阈值 <8 不放宽）；**oracle 读数与入库复跑不一致或触发 ≥8 → 停 S4** 交 PM/人类裁定（不得改数据/调阈值/豁免）。

## 决定二：第 9 套预注册（J 集；本批不创建、不得创建）

### 1. 目的与规模

第 9 套未见验收集（J 集）预注册；按 ADR-0044 F-2 对 C1 定义改写型档以主配置 `--c1-v3`（COMB3 冻结参数，ADR-0048）做**一次性（one-shot）**验证。本 ADR 不创建测试集、不运行检索、不宣称达标。

72 条＝24 条目×（2 条定义改写型〔判定档，48 条〕＋1 条情境口语型〔披露档，24 条〕）。24 条目及顺序同 ADR-0052 决定三＝16 术语（`knowledge/anchored-entries.jsonl` 行序：Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject、HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord）＋8 方法（`knowledge/methods/registry-skeleton.md` 中 `^#### M-` 出现序：M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01）。池即全量本体（16）＋方法（8），24 条目全覆盖，无新增未覆盖条目；第 9 套须为全新独立撰写，不得复用旧四套、第 5/6/7/8 套任何 query 文本/素材。

### 2. 路径、ID 与行序（72 行固定映射表）

- 集文件 `knowledge/fresh9-testset.jsonl`（本批不创建、不得创建；由后继撰写批独立撰写、经 PM 核收与入库批机械核对后入库并登记；STATE.md/锚点等随入库批按规则处理）。
- `query_id` 前缀 **`J-`**（不复用 F/Q/V/C/G/H/I），共 72 行 `J-001`–`J-072`，固定映射如下表；**逐行与 ADR-0052 决定三的 I 表同序、同 key、同 expected，仅 I→J**（机械比对证据 `exec0323-mapping-check.txt`）：`J-001`–`J-032` 术语定义改写型（16 术语×2，`key=term`）、`J-033`–`J-048` 方法定义改写型（8 方法×2，`key=method_name`）、`J-049`–`J-064` 术语情境口语型（16 术语×1，`key=term` 走本体池）、`J-065`–`J-072` 方法情境口语型（8 方法×1，`key=scenario`）。键池口径按 ADR-0047 §7 澄清，不追溯既有集。

| query_id | 分档 | key 池 | expected |
|---|---|---|---|
| J-001 | 定义改写型 | `term` | Project |
| J-002 | 定义改写型 | `term` | Project |
| J-003 | 定义改写型 | `term` | Actor |
| J-004 | 定义改写型 | `term` | Actor |
| J-005 | 定义改写型 | `term` | Commitment |
| J-006 | 定义改写型 | `term` | Commitment |
| J-007 | 定义改写型 | `term` | Deliverable |
| J-008 | 定义改写型 | `term` | Deliverable |
| J-009 | 定义改写型 | `term` | Constraint |
| J-010 | 定义改写型 | `term` | Constraint |
| J-011 | 定义改写型 | `term` | Outcome |
| J-012 | 定义改写型 | `term` | Outcome |
| J-013 | 定义改写型 | `term` | Assertion |
| J-014 | 定义改写型 | `term` | Assertion |
| J-015 | 定义改写型 | `term` | Accountable |
| J-016 | 定义改写型 | `term` | Accountable |
| J-017 | 定义改写型 | `term` | Responsible |
| J-018 | 定义改写型 | `term` | Responsible |
| J-019 | 定义改写型 | `term` | Subject |
| J-020 | 定义改写型 | `term` | Subject |
| J-021 | 定义改写型 | `term` | HumanActor |
| J-022 | 定义改写型 | `term` | HumanActor |
| J-023 | 定义改写型 | `term` | LegalEntity |
| J-024 | 定义改写型 | `term` | LegalEntity |
| J-025 | 定义改写型 | `term` | AIActor |
| J-026 | 定义改写型 | `term` | AIActor |
| J-027 | 定义改写型 | `term` | Contract |
| J-028 | 定义改写型 | `term` | Contract |
| J-029 | 定义改写型 | `term` | ProjectCharter |
| J-030 | 定义改写型 | `term` | ProjectCharter |
| J-031 | 定义改写型 | `term` | TailoringRecord |
| J-032 | 定义改写型 | `term` | TailoringRecord |
| J-033 | 定义改写型 | `method_name` | `M-EST-01` |
| J-034 | 定义改写型 | `method_name` | `M-EST-01` |
| J-035 | 定义改写型 | `method_name` | `M-DEC-01` |
| J-036 | 定义改写型 | `method_name` | `M-DEC-01` |
| J-037 | 定义改写型 | `method_name` | `M-RISK-01` |
| J-038 | 定义改写型 | `method_name` | `M-RISK-01` |
| J-039 | 定义改写型 | `method_name` | `M-EV-01` |
| J-040 | 定义改写型 | `method_name` | `M-EV-01` |
| J-041 | 定义改写型 | `method_name` | `M-PROC-01` |
| J-042 | 定义改写型 | `method_name` | `M-PROC-01` |
| J-043 | 定义改写型 | `method_name` | `M-CHAR-01` |
| J-044 | 定义改写型 | `method_name` | `M-CHAR-01` |
| J-045 | 定义改写型 | `method_name` | `M-QUAL-01` |
| J-046 | 定义改写型 | `method_name` | `M-QUAL-01` |
| J-047 | 定义改写型 | `method_name` | `M-STATUS-01` |
| J-048 | 定义改写型 | `method_name` | `M-STATUS-01` |
| J-049 | 情境口语型 | `term` | Project |
| J-050 | 情境口语型 | `term` | Actor |
| J-051 | 情境口语型 | `term` | Commitment |
| J-052 | 情境口语型 | `term` | Deliverable |
| J-053 | 情境口语型 | `term` | Constraint |
| J-054 | 情境口语型 | `term` | Outcome |
| J-055 | 情境口语型 | `term` | Assertion |
| J-056 | 情境口语型 | `term` | Accountable |
| J-057 | 情境口语型 | `term` | Responsible |
| J-058 | 情境口语型 | `term` | Subject |
| J-059 | 情境口语型 | `term` | HumanActor |
| J-060 | 情境口语型 | `term` | LegalEntity |
| J-061 | 情境口语型 | `term` | AIActor |
| J-062 | 情境口语型 | `term` | Contract |
| J-063 | 情境口语型 | `term` | ProjectCharter |
| J-064 | 情境口语型 | `term` | TailoringRecord |
| J-065 | 情境口语型 | `scenario` | `M-EST-01` |
| J-066 | 情境口语型 | `scenario` | `M-DEC-01` |
| J-067 | 情境口语型 | `scenario` | `M-RISK-01` |
| J-068 | 情境口语型 | `scenario` | `M-EV-01` |
| J-069 | 情境口语型 | `scenario` | `M-PROC-01` |
| J-070 | 情境口语型 | `scenario` | `M-CHAR-01` |
| J-071 | 情境口语型 | `scenario` | `M-QUAL-01` |
| J-072 | 情境口语型 | `scenario` | `M-STATUS-01` |

- `track` 全为 `paraphrase`；每行恰 6 字段（`query_id,key,value,expected,derivation,track`），键序同既有集，文件末尾单个换行；`derivation` 统一固定文案，由撰写单在撰写前逐字给出（须声明第 9 套、K3 闭卷避让协议、非同源独立撰写会话、未读既有测试集文本；沿 ADR-0051 §2/ADR-0052 决定三先例）。

### 3. 跨集查重池扩为 216 条

- **跨集查重基准池＝216 条 paraphrase＝旧四套 72＋第 5 套 72＋第 8 套 72**（ADR-0053 决定三冻结）；第 6/7 套作废、不入池。
- 阈值 **<8 字符**、**≥8 阻断入库**、集内无完全重复（Unicode、NFKC＋casefold 双形态取严）。
- **第 8 套仅入查重基准池**（已曝光，入池用于防复现），不得复用其任何 query 文本/素材；第 8 套一次性已消耗、永久退出开发与复验、不得作素材或调参来源。

## 决定三：判据与一次性验证（沿 ADR-0051 §6/ADR-0052 决定三第 4 款）

- 判定档＝定义改写型 48 条（`J-001`–`J-048`，按 `query_id` 统计）；口径＝口径甲（`paraphrase` 档、每查询 top-3、条目级召回、命中＝`expected ∈ matched`）；主配置＝`--c1-v3`（ADR-0048 冻结 COMB3，命令：`python3 scripts/retrieve_knowledge.py --testset knowledge/fresh9-testset.jsonl --c1-v3 --report` 计分，并保存 `--json`）**只运行一次**；阈值 0.9 不变 → 判定门槛：命中 **≥44/48**（44/48＝0.9167；43/48＝0.8958 未达）。
- 一次性：主配置只运行一次；不得因结果重跑、换工具、改参数或改判据；`--report` 与 `--json` 原始输出存原件并列 sha；一次性消耗不因结果改变。
- 披露配置（各只运行一次、不参与判定）：① 默认通道（不带 `--c1-v2`、`--c1-v3`）；② `--c1-v2`；③ `--c1-v3 --concept-bridges`；均对定义改写型 48 条与情境口语型 24 条读数披露。
- 情境口语型 24 条（`J-049`–`J-064`、`J-065`–`J-072`）：**只披露**，不设阈值、不驱动标记、不计入判定。
- 结果处置预注册：主配置 ≥44/48 → 仅在本预注册口径（定义改写型档＋口径甲＋主配置 `--c1-v3`）下达标，**任何达标宣称、标记复评、检查器口径切换须另批由人类裁定并走 L1**；<44/48 → 未达标，立即停机、不得宣称、不得同集调参或改判据；换集须全新预注册（不设次数上限）；已曝光/作废集永久降级：**第 5、6、7、8 套永久退出、不得作素材或调参来源**。
- 运行失败处置（同 ADR-0049/ADR-0052）：若主配置运行报错或输出不完整，记录异常并按「未取得有效验证」处理，不得重跑补测；如需修复，只能另建全新集并重新预注册。
- 统计披露（沿 ADR-0052 决定三第 4 款原文）：判分档 n=48，门槛 44/48，容错 4 题，单题 2.08 个百分点；独立同分布二项近似下，真值 0.80 时误过 2.5%、真值 0.85 时误过 13.4%、真值 0.90 时通过 46.9%；通过点 95% CI（Wilson）[0.804, 0.967]（宽 16.3 个百分点）；同一期望条目的 2 条定义改写型共享条目文本，条目内相关使有效样本量小于 48，CI 可能更宽。本披露不改变判据。

## 决定四：冻结、修改与后继批

- 本 ADR 冻结后不得修改；如有修改须另立修正 ADR，并声明修改时未见任何第 9 套题面/结果。
- 后继批（均另批、另单、全新独立会话，且均待本批同号 L1 复核通过＋PM 核收后由 PM 出单）：
  1. **撰写批**：K3 闭卷下独立撰写 72 条，仓库外产出 `queries.jsonl`＋`source-note.md`；oracle 按 216 池重封、sha 由 PM 钉入撰写单；交稿硬门 0 对 ≥8。
  2. **入库批**：PM 机械复核 schema/固定映射/禁词 55/长度/两条 LCS/禁用尾语/跨集<8/集内重复/oracle 新池 216 读数复跑/文件度量，通过后落盘 `knowledge/fresh9-testset.jsonl` 并处理 STATE/锚点/术语等登记；触发 ≥8 或读数不一致停 S4。
  3. **只读一次性验证与登记批**：独立会话；主配置 `--c1-v3` 一次＋披露三配置各一次；按决定三处置。
- 本 ADR 为新增 accepted 预注册 ADR，按 `AGENTS.md` 9.6 **须同号 L1 非同源复核**（PM 另出复核单）；未经复核通过不启动撰写批；执行方不得自宣已复核/已生效。

## 考虑过的替代方案

以下第 1–4 项均为拒绝项，仅作登记，不构成待选项；第 5 项为采纳方案：

1. **重跑/微调第 8 套**：第 8 套一次性已消耗（42/48 停机），ADR-0052 决定三禁止因结果重跑、换工具、改参数、改判据与同集调参；重跑或微调将开「一次性可反复消耗」先例，破坏预注册验证的统计与治理效力——拒绝。
2. **降低门槛或改判据/增加运行次数**：阈值 0.9、≥44/48、口径甲、top-3 均为 ADR-0051/0052/0053 冻结判据，人类四问答复③明示「判据不变」；事后降门槛或挑最好一次读数属对结果调参，使验证失去意义——拒绝。
3. **缩减条目/更换覆盖面**：判定设计冻结为 24 条目全量覆盖×2＝48 条（16 术语＋8 方法），失分恰集中在薄定义条目（Outcome/HumanActor/LegalEntity/AIActor），缩减或轮换子集会掩盖薄弱面并使各套读数不可比——拒绝。
4. **沿用旧 144 池或删去第 8 套入池**：ADR-0053 决定三已冻结池 216；第 8 套题面已在撰写/复核/验证中曝光，若不入池，第 9 套可能无意复现第 8 套措辞而绕过查重（防复现失效）；删池或缩池均违反冻结且扩大泄漏风险——拒绝。
5. **沿 ADR-0053 决定三＋K3＋池 216＋新预注册 ADR-0055**（采纳，即本 ADR）：判据与一次性纪律不变、防泄漏面随曝光集扩大、K2 按冻结后文本重述（55 词＋更紧 LCS）、闭卷避让门在撰写期系统性清除跨集趋同，不新增人类裁定事项。

## 风险与局限（披露）

- 语料充实（仅补 6 条 `label_zh`＋桥接 63）后检索实际改善**未经实测**：不宣称第 9 套可达 44/48、不宣称 v3 有效；0322 旧四套回归读数只登记不作改善证明。
- 旧四套仅开发/回归用途且仅覆盖 18/24 条目，存在盲区、系统性乐观，不得作达标依据。
- 3 定义文件经 0322 增长，LCS<6/≤4 约束较前套更紧，撰写难度与 impasse 风险上升；K3 oracle 反馈可缓解但交稿硬门不放宽。
- `label_zh` 仅 15/16（Subject 缺口保留），该条目的通用中文称谓仍缺席，相关查询可能仍失分。
- oracle 重封面扩大至 216 条，须 PM 重新封签并钉 sha；封签前撰写批不得启动。
- n=48 统计功效有限（决定三统计披露）：真值 0.85 时误过 13.4%，通过点 CI 宽 16.3 个百分点且条目内相关可能使其更宽；一次性验证存在未达标的真实可能，未达标即停机、换集须全新预注册。
- 本批未撰写、未入库、未检索、未计分；本 ADR 不构成任何达标或改善宣称。

## 钉扎面与复核要求

- 本批改动恰 3 路径：新建本 ADR＋`TODO.md`/`CHANGELOG.md` 仅文末追加；不改 `scripts/**`、`.githooks/**`、任何测试集、任何既有 ADR、`AGENTS.md`、`CHARTER.md`、`STATE.md`、`manifest.json`、`knowledge/**`、`runtime/**`、`dist/**`、标记/阈值、`glossary-usage.json`；不创建任何测试集；不新增门禁。`check_checker_pins.py`/`check_spec_pins.py` 提交前后实测均通过（`exec0323-gates.txt`）。
- 同号 L1 非同源复核（PM 另出复核单）；未复核通过前不启动撰写批，执行方不得自宣复核通过/生效/达标。
- 不得写任何达标结论；理由只登记在本 ADR，`CHANGELOG.md` 批次 0323 只记批次、文件与事实。

## 结果

### 正面

- 第 9 套在撰写之前完成规模、固定映射、键池口径、K3（55 禁词＋更紧 LCS＋216 池闭卷避让）与判据的全量冻结；查重池纳入已曝光的第 8 套，防复现面完整；编号顺延与依据链（ADR-0053 预授权→ADR-0054 承接让位）登记清晰，不新增人类裁定事项。

### 负面

- 约束更紧＋池更大使撰写成本与阻断概率上升；一次性验证仍有未达标即停机的真实可能；本 ADR 仅预注册，C1 达标与否仍完全未定。
