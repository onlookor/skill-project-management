# ADR-0053: 语料层统一充实预注册＋概念桥接表重冻授权（路线 A；统一规则 R1–R8；供 0320 执行批一次性授权）

- **状态**：accepted
- **日期**：2026-12-27
- **决策者**：人类责任方
- **裁定行（逐字）**：2026-12-27，人类责任方回应 `pm-0319-c1-improvement-research.md` §5 选项表，选 **A「语料层充实先行（推荐）」**；四问答复（逐字）：①先 ADR 后执行（推荐）②既有来源＋技能自身表述（推荐）③判据不变、池扩 216（推荐）④先闭环 0318 再启动（推荐）。完整转录见 `round157-artifacts/pm-0319-corpus-enrichment-proposal.md` §6。
- **裁定依据文书**：`pm-0319-c1-improvement-research.md`（研究备忘与选项表）、`pm-0319-corpus-enrichment-proposal.md` §6（裁定转录）、`pm-acceptance-batch0318-l1.md`（0318 核收 ACCEPT）、`pm-0318-push.txt`（0318 推送记录）、`batch0318-l1-review.md`（0318 L1 结论 PASS，O-1…O-5 非阻塞）；sha256 见 grounding_refs。
- **serves_charter**：服务于 C1（小模型可用）——第 8 套一次性验证 42/48 未达 ADR-0052 §4 预注册门槛后，按人类裁定选路线 A，预注册冻结语料层统一充实规则（R1–R8）与概念桥接表重冻授权，供 0320 执行批一次性使用；不修改 C1 承诺句与检查句；不改任何数据文件、阈值、口径、标记；不宣称 C1 达标。
- **grounding_refs**（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；sha256 为执行会话开工实测，证据 `round157-artifacts/prereg0319-baseline.txt`）：
  - `round157-artifacts/pm-0319-corpus-enrichment-proposal.md`（78 行 14997 B）sha256 0dd9f671ae3048389640814e1c793c13ad3ec32ea09bb3242168c90b588158f7；
  - `round157-artifacts/pm-0319-c1-improvement-research.md`（54 行 9982 B）sha256 000825659dbbcd1a40338c5c59f9bd0eb84b5ebcac75a58bc3aa9f36432233ae；
  - `round157-artifacts/batch0318-l1-review.md`（147 行 16041 B）sha256 331f09a9413ddd5b370959343d19896d6f270a8f9e7ee49444f2e693fb546d3a；
  - `round157-artifacts/pm-acceptance-batch0318-l1.md`（29 行 4478 B）sha256 d90e72ac5c3e71344418ea50293e3ed455e57884f0b01da9b3037a03b251ad79；
  - `round157-artifacts/pm-0318-push.txt`（9 行 735 B）sha256 99c8dd0a7055cafb73366a807603d996f1f016a6e77c0b427bc40e50b588e129；
  - `task-briefs/batch0319-corpus-enrichment-prereg.md`（130 行 31492 B）sha256 855c0c3d1803474034d395a3c3788d4a7b988932fb10bdd0fddf3a4a92a249f3；
  - `adr/0039-anchored-core-terms-sync.md`（67 行 8244 B）sha256 9482ad4e3a2e33413291b5875701798e63135f03a479d1f3284bd62ab246eb73；
  - `adr/0042-c1-concept-bridges-prereg.md`（119 行 14059 B）sha256 10bcfdba2d501fa7accfd46f940d6109208f86edd079b30dd1c8987a65727391（§4：表/语义源任何漂移使检查器 FAIL，重冻须人类裁定另立批次）；
  - `adr/0043-c1-concept-bridges-prereg-amendment.md`（91 行 10515 B）sha256 49b5f08d2c258be5cf7e3823caec66368f8efcce12b395204b498afde899464a；
  - `adr/0044-c1-scope-and-stratified-metric.md`（193 行 16390 B）sha256 a7493008e34671dfd879cccba171f6dbc4318313f1183d83096f9969774e525e；
  - `adr/0045-c1-retrieval-v2-prereg.md`（146 行 17222 B）sha256 db31bc213f24a846020ac3d8311ffd53d8b0057e7f4a7d715d655100a410aefd；
  - `adr/0047-c1-retrieval-v3-improvement-prereg.md`（112 行 15241 B）sha256 35480c4e2ac5472788ccb69bf8cfd3eb0862eba33ee069c03f8e07d2b223376c；
  - `adr/0048-c1-retrieval-v3-freeze.md`（80 行 12955 B）sha256 d1117b39eeabf0255755980216f98fb2b4e0c0d155e5a13f99a0189de8fc57aa；
  - `adr/0052-c1-eighth-validation-set-prereg.md`（243 行 29469 B）sha256 07ceedf3fd879930699e42435aee2e2c8b8af23e9afd45c714666852f9160c71；
  - `knowledge/anchored-entries.jsonl`（16 行 11115 B）sha256 1b79d4185e14e57ec780e06341d27fd80620827107edebef10ed7147157177ca；
  - `GLOSSARY.md`（798 行 78496 B）sha256 cb161802b9396cc1ecc0d9ed1127813ca2423ce334e0372b5ce38a931b6a6567；
  - `knowledge/methods/registry-skeleton.md`（162 行 12595 B）sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb；
  - `knowledge/concept-bridges.jsonl`（60 行 13637 B）sha256 1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432；
  - `scripts/check_concept_bridges.py`（222 行 9151 B）sha256 4fcd36ac4a3a7e177bec4d842ee74548c4de21c0fbbed9d4da440c4e9d4993b4；
  - `scripts/retrieve_knowledge.py`（810 行 40317 B）sha256 db2f36b68331602926fd4539273fb96ac3ed4c041d73710c4d3898e8beaa0385；
  - `scripts/checker-pins.json`（62 行 8506 B）sha256 8111e3b6d7325d618b5479c64bd409109b4bb17a80e5b8376376fda32624ea56；
  - `scripts/spec-pins.json`（90 行 8559 B）sha256 a20452666a467ab33dfe67dd2fcd56c5d95e326ca0493a849161f0464b4d1e63；
  - `knowledge/glossary-usage.json`（6895 行 156099 B）sha256 c57c2f3bdbbb3856c5768a3389b13fdfc25986479b36a01d518c85c3427e66b3。
- **affected_files**（恰 3 个）：
  1. `adr/0053-corpus-enrichment-prereg.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-295 一行，288→289 行，原 288 行逐字节不变，T-254 不动）；
  3. `CHANGELOG.md`（仅文末追加批次 0319 事实条目）。

## 背景

- **0318 读数与停机处置**：第 8 套一次性验证（批次 0318）主配置 `--c1-v3` 定义改写型 **42/48＝87.50%**（术语 26/32、方法 16/16），未达 ADR-0052 §4 预注册门槛 ≥44/48；情境口语型 22/24（仅披露）；披露配置：默认 41/48·21/24、`--c1-v2` 42/48·21/24、`--c1-v3 --concept-bridges` 42/48·22/24。按 ADR-0052 §4 未达标停机：不得重跑/改参/改判据/同集调参；第 8 套一次性已消耗；换集须全新预注册；后续由人类裁定。0318 已闭环：L1 结论 PASS（`batch0318-l1-review.md`，O-1…O-5 非阻塞）、PM 核收 ACCEPT（`pm-acceptance-batch0318-l1.md`）、已推送（`pm-0318-push.txt`，`6638fb7..97b1b03`），开工实测 `origin/main=97b1b039504f45689634654b6ed2f8c82a2ccb76`、ahead 0。
- **PM 研究诊断摘要**（`pm-0319-c1-improvement-research.md`）：失分集中在 4 个薄定义本体条目（Outcome、HumanActor、LegalEntity、AIActor）；机理三条——P1 词汇鸿沟（通用中文称谓缺席）、P2 对比子句反向投票、P3 薄条目＋模板句＋父条目夺票；方法块厚（596–1422 字）全中；旧四套仅覆盖 18/24 条目，存在开发盲区。人类据选项表选路线 A（语料层充实先行）及四裁定（见裁定行）。
- **冻结时点声明**：本 ADR 冻结规则时**未见任何第 9 套题面**（第 9 套尚不存在，本批不创建）；R1–R8 为通用机械规则，适用于全量 24 条目，**不得以第 5/8 套的具体题面词表为设计输入**，不得把任何「失分词表」当设计输入。本批执行会话未读取任何测试集题面文本（含 `knowledge/fresh-testset.jsonl`、`knowledge/fresh8-testset.jsonl` 的 `value`），未运行任何检索/计分。
- **语料层现行事实**（开工实测核对）：`knowledge/anchored-entries.jsonl` 16 行（字段 `term/definition/relations/provenance_note/evidence`；9 条有 `label_zh`，7 条缺：Constraint、Assertion、Responsible、Subject、HumanActor、LegalEntity、AIActor；schema `additionalProperties:false`、无 `aliases` 字段、`definition`≤2000、`provenance_note`≤800、单条散文预算 2800、`relations` 47 个白名单键/≤12 键/单值≤120 字；evidence 来源均 active）；`knowledge/concept-bridges.jsonl` 60 行（9 行 `derived:label-zh`；3 个表面已以 `derived:def-phrase` 挂同条目：人类参与者→HumanActor、法人实体→LegalEntity、ai 参与者→AIActor）；`scripts/check_concept_bridges.py` 内嵌冻结常量 `TABLE_SHA256`、`SOURCE_LOCK_SHA256`（值见决定二）；`scripts/retrieve_knowledge.py` FS1 取 `term/definition/label_zh/relations`。
- **本批不改数据**：本批只写本 ADR＋TODO＋CHANGELOG；0320 执行批待本批同号 L1 复核通过＋PM 核收后由 PM 另出。

## 决定一：路线 A 统一规则（R1–R8，供 0320 执行批且仅此一次授权；冻结后修改须另立修正 ADR）

- **R1 范围与防特判**：24 个检索条目全量按同一完整性标准评估（16 本体逐条改写/核对；8 方法评估后零改动并登记评估表）；**不得按任何测试集/失败记录筛选条目或词表**；禁止把「失分条目清单/失分词表」写入 0320 规格。
- **R2 definition 三要素**：①属＋种差（保留既有 grounded 属句与来源主张，不改其声称的含义、不删弱已锚定内容）；②至少一处使定义自足可读的中文通用称谓/同义/上位表述——若为技能自身表述须在 `provenance_note` 明示「技能自身表述，非来源原文」，若引来源须回指既有 active `source_id` 的既有 locator，**不新增 source_id、不改现有 `evidence`**；③正面区分句（以肯定句说明与父类/兄弟/关联条目的边界，不靠堆砌他条关键词定义自身）。
- **R3 去模板与职责归位**：子类/薄条目不得仅由「X 的子类，Y。可承担…」模板句构成；共性职责/权限条款优先归位 `relations`；只用 schema 既有 47 个白名单键、≤12 键、单值 ≤120 字；不新增键、不改 schema。
- **R4 `label_zh` 补齐**：16/16 本体具备 ≤120 字中文规范标签；无定义/仓内依据者不造词，登记缺口。候选与逐条依据如下（行号为开工实测）：
  - **Constraint→约束**：`GRAMMAR.md` L36「**G-A2（约束的显式登记）**」、L38「无约束锚定」、L98「规则组 D：变更必须追溯到约束」；`GLOSSARY.md` L83–84 Constraint 条目既有中文语境。
  - **Assertion→断言**：`GRAMMAR.md` L74「规则组 C：交付物的可断言性」、L76「G-C1（交付物必须可断言）」、L81「交付物—断言」；`GLOSSARY.md` L126「断言的可区分性」。
  - **Responsible→执行者**：`GRAMMAR.md` L124「**G-E1（问责锚定与执行分离）**」、L126「Responsible（执行者）」（GRAMMAR 原文 Responsible 为代码格式，此处转写为纯文本，避免在本批新增术语使用位置）；`GLOSSARY.md` L121 Responsible 条目 provenance_note「'执行责任'与'最终责任'的区分来自 PRINCE2」。
  - **Subject→断言对象**：`knowledge/anchored-entries.jsonl` 第 10 行 Subject.definition 首句「断言所关于的对象」之缩略（`GLOSSARY.md` L126 同句）。**范围如实记述**：「主体」一词在 `GLOSSARY.md`、`GRAMMAR.md`、`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md` 四文件内 0 命中（PM 所称「仓内 0 处」在此四文件范围成立）；全仓其它文件（TODO.md、CHANGELOG-archive.md、spec、ontology、测试集文件等）另有「主体」字样，但均非 Subject 条目的中文标签释义（测试集仅文件名级核对，未读题面）。「断言对象」为定义首句缩略候选，须按 S4 复核：若判为造词则登记缺口不补，桥接行相应不增，K2 计数由 ADR-0054 按冻结后文本重述。
  - **HumanActor→人类参与者**：条目定义既有同位释义「Actor 的子类，人类参与者」（anchored-entries.jsonl 第 11 行）；已为桥接表 `derived:def-phrase` 表面（concept-bridges.jsonl 第 20 行），按决定二处理。
  - **LegalEntity→法人实体**：条目定义既有同位释义「Actor 的子类，法人实体」（第 12 行）；已为桥接表 `derived:def-phrase` 表面（第 22 行），按决定二处理。
  - **AIActor→AI 参与者**：条目定义既有同位释义「Actor 的子类，AI 参与者」（第 13 行）；已为桥接表 `derived:def-phrase` 表面「ai 参与者」（第 1 行，归一化形态），按决定二处理。
- **R5 预算/自足**：`definition` ≤2000、`provenance_note` ≤800、两者合计 ≤2800；不得空话凑字。
- **R6 GLOSSARY 镜像**：A 类 16 条定义与 `label_zh` 与 JSONL 语义一致；§4 生成块经 `--write`；`check_glossary_usage` rc=0（首跑非 0 时同批恰 1 次 `--write`）。
- **R7 概念桥接表重冻**：见决定二。
- **R8 不改面**：阈值 0.9／口径甲／top-3／键池映射／`--c1-v2` 与 `--c1-v3` 默认值／`retrieve_knowledge.py` 代码／schema／任何测试集／4 条 `unusable_at_small_scale` 标记／`CHARTER.md`／`manifest.json`／`v1.0.0`／`dist/**`；不新建测试集。只改数据不触 ADR-0042/0045/0048 冻结常量（桥接除外，见决定二）。

## 决定二：概念桥接表重冻授权（依 ADR-0042 §4「重冻须人类裁定另立批次」）

人类 2026-12-27 裁定（选 A 及四问①）即 ADR-0042 §4 所要求的人类裁定；本 ADR 据此授权 **0320 执行批一次性**重冻，不得转授权、不得二次重冻。

1. **表改动**（`knowledge/concept-bridges.jsonl`）：新增 `derived:label-zh` 行——Constraint/Assertion/Responsible/Subject 四条（若某条 `label_zh` 因 S4 缺口未补则相应不增）；对现有以 `derived:def-phrase` 挂在 HumanActor/LegalEntity/AIActor 的 3 个同表面（人类参与者、法人实体、ai 参与者）改标为 `derived:label-zh`，其 evidence 同步改为指向对应 `label_zh` 注册（沿既有 `derived:label-zh` 行的 evidence 格式）。既有 `manual:curated-alias` 行（含「ai参与者」无空格变体）不改。重冻后 `derived:label-zh` 行数应为 16（9 既有＋4 新增＋3 改标；若 Subject 缺口未补则 15），与注册 `label_zh` 一一对应、每条 `label_zh` 恰 1 行；总行数预计 64（Subject 未补则 63），以实测登记为准。
2. **证据回指**：既有 6 条本体 `derived:def-phrase` 证据片段——Constraint 的「目标类/环境类/方案类」（表第 12–14 行）与三子类的「人类参与者/法人实体/AI 参与者」（表第 20/22/1 行）——必须仍能在改写后的定义文本中逐字回指；若因改写不可回指，须同步更新 evidence 保留定位依据并在 0320 报告列明。
3. **检查器改动面**：`scripts/check_concept_bridges.py` **仅改 `TABLE_SHA256`、`SOURCE_LOCK_SHA256` 两个常量**，检查器逻辑零改动。旧值（逐字，开工实测与 ADR-0042 §4 一致）：
   - `TABLE_SHA256` 旧值 `1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432`；
   - `SOURCE_LOCK_SHA256` 旧值 `4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098`。
   新值由 0320 按**不变的源锁算法**（ADR-0042 §4 逐字冻结：anchored 按文件行序取每条 `term`、`definition`、`label_zh`（缺省空串）以 U+001F 连接；registry 按块序取 `method_id` 与 `method_name`、`when_to_use`、`steps`、`inputs`、`outputs`（缺省空串）以 U+001F 连接；两段序列以 U+001E 连接后取 UTF-8 字节的 SHA-256）对冻结后文本计算，新旧值逐字记录于 0320 报告与 CHANGELOG。
4. **重冻后门禁**：`check_concept_bridges` PASS（行数与 manual/冲突计数按实测登记，manual≤30、冲突 0）；不得放宽检查规则或改逻辑。重冻仅授权 0320 一次。

## 决定三：K2/K3 影响与第 9 套预注册后置（本批不撰写新集）

- **K2 禁词**：补 7 条 `label_zh` 后禁词由 49→**56**（新增 7 个 `label_zh` 原文；若 Subject 因 S4 缺口未补则相应为 55）；3 定义文件全文增长使 LCS<6/≤4 约束更紧——均须在下一套预注册 ADR-0054 中重述并按冻结后文本核对，**不得沿用旧计数**。
- **第 9 套（J 集，须另立 ADR-0054，本批不创建）**：72 条＝24 条目×3（2 条定义改写型＝判定档 48＋1 条情境口语型＝披露档 24），前缀 **`J-001`–`J-072`**（F/G/H/I 已用，G/H 作废）；K3 闭卷避让协议沿用（ADR-0052 决定二）；判据与第 8 套预注册口径一致不变：主配置 `--c1-v3` 仅一次、判定档 48 条按 `query_id` ≥44/48、口径甲（paraphrase/top-3/条目级召回/expected∈matched）、阈值 0.9；披露默认/`--c1-v2`/`--c1-v3 --concept-bridges` 各一次；情境口语只披露；**跨集查重池扩为 216 条 paraphrase＝旧四套 72＋第 5 套 72＋第 8 套 72**（第 6/7 套作废不入池），阈值 <8 字符、≥8 阻断入库、集内无完全重复不变；PM 封签 oracle 按新池重封并钉 sha。
- **顺序**：本批 L1 通过＋PM 核收＋推送 → 0320 语料层执行批（另单，L1）→ ADR-0054 预注册批 → 撰写/入库/一次性验证批（各另单）。

## 决定四：0320 执行批授权边界与验证口径（本批不执行）

- **允许改**：`knowledge/anchored-entries.jsonl`（16 行，行序/`term` 集合/条目数不变）、`GLOSSARY.md`（A 类 16 条镜像＋§4 生成块）、`knowledge/concept-bridges.jsonl`、`scripts/check_concept_bridges.py`（仅两常量）、`knowledge/glossary-usage.json`（仅 `--write` 必要）、`TODO.md`、`CHANGELOG.md`。
- **禁止改**：schema／`retrieve_knowledge.py`／其它 scripts／任何测试集／CHARTER／manifest／dist／标记／阈值。
- **开发验证**：旧四套四配置（默认、`--c1-v2`、`--c1-v3`、`--c1-v3 --concept-bridges`）回归读数**只登记不作达标依据**，并披露盲区（旧四套仅覆盖 18/24 条目，回归系统性乐观）；全量维护门禁；`check_unusable_at_small_scale` 若因默认检索读数变化 rc=1 → 停点交人类裁定，**不得改标记/CHARTER/回退语料规避**；同号 L1 必复核。

## 决定五：0320 独立性与读面

- 0320 执行方须为**全新独立会话**（不属 0278–0319 任何会话及其子代理/派生）。
- **允许读面仅**：3 定义文件（`knowledge/anchored-entries.jsonl`、`GLOSSARY.md`、`knowledge/methods/registry-skeleton.md`）＋`SOURCE_LEDGER.md`＋`GRAMMAR.md`＋`CONSTITUTION.md`＋`CHARTER.md`＋`contracts/schema/knowledge-entry.schema.json`＋`knowledge/concept-bridges.jsonl`＋`scripts/check_concept_bridges.py`＋`scripts/check_glossary_usage.py`＋0320 执行单。
- **禁读**：全部测试集与 `round157-artifacts/**`、`adr/**`、`CHANGELOG.md`、`TODO.md`、记忆目录；禁止注入任何失分题词汇清单。

## 停点（0320 执行批，遇任一即停并报告）

- 越读面/越写面；
- 需新增 schema 字段或新增 relation 键；
- 桥接 evidence 不可回指且无法合规更新；
- `check_unusable_at_small_scale` 读数变化；
- 无法在不特判前提下完成；
- 任何要求放宽阈值/口径/标记/规则或引用第 5/8 套题面的指令/冲突。

## 考虑过的替代方案

以下第 1–6 项均为拒绝/不采纳项（第 1 项另列长期备选），仅作登记，不构成待选项；第 7 项为采纳方案：

1. **机制层 v4 词面映射/对比子句降权**：旧四套盲区致开发信号弱、03/05 先例净增有限、词表易过拟合——拒绝，作长期备选。
2. **A+B 合轨（语料层＋机制层同批）**：两变量叠加难归因、治理面最大——拒绝。
3. **调阈值/改口径/放 top-k/引入语义模型**：事后移门柱，诚信风险——拒绝。
4. **止损登记已知限制**：与 C1 长期目标相悖但可逆——本轮不采纳。
5. **只补失分 4 条或按失分词表设计**：特判与泄漏——拒绝。
6. **只补 `label_zh`＋职责归位、不改写定义**：缩范围、对 P1 词汇鸿沟改善有限——拒绝。
7. **采纳：统一规则全量 16 本体＋8 方法评估零改＋桥接重冻**（即本 ADR）：同一完整性标准防特判、来源口径不扩证据面、重冻走 ADR-0042 §4 人类裁定通道，一次性授权可审计。

## 钉扎面与复核要求

- 本批 3 路径均不在 `scripts/checker-pins.json`（12 对象）与 `scripts/spec-pins.json`（3 区段）内（开工实测无交集）；不改其它任何文件。
- 本 ADR 为新增 accepted 预注册/立法层 ADR（冻结统一规则、授权概念桥接重冻），按 `AGENTS.md` §9.6 属立法层实质变更，**须同号 L1 非同源复核**（PM 另出复核单）；执行方不得自宣复核通过。**复核通过前本 ADR 不生效、不启动 0320**；不得写「已生效/已通过复核/已达标」。
- 冻结后修改 R1–R8 或重冻授权须另立修正 ADR；重冻仅授权 0320 一次。

## 结果

### 正面

- 语料层充实以全量统一标准预注册，防特判/防泄漏纪律（R1、冻结时点声明、决定五读面）先于执行冻结；桥接重冻走 ADR-0042 §4 人类裁定通道，检查器逻辑零改动、仅两常量，审计面最小；第 9 套判据不变、查重池扩 216，一次性与停机纪律延续。

### 负面

- 语料充实对检索读数的实际改善未经实测，不宣称可达 44/48；旧四套回归存在 18/24 覆盖盲区、系统性乐观；3 定义文件增长使后续撰写 LCS 约束更紧；Subject 标签存在造词争议须 0320 复核；重冻后若 `check_unusable_at_small_scale` 读数变化须停点交人类裁定。

### 需要跟进的事项

- T-295（本批 done）：本 ADR 的批次 0319 登记；同号 L1 复核待 PM 另出。
- T-254（保持 open）：0320 执行批、ADR-0054 预注册批与撰写/入库/一次性验证批均待本批同号 L1 复核通过＋PM 核收＋推送后由 PM 另出；达标宣称、标记复评与检查器口径切换须另批由人类裁定并走 L1。

## 影响

仅预注册治理文书：本批不改任何数据文件、脚本、schema、测试集、标记、阈值与口径；不创建第 9 套；默认检索行为与输出不变；0320 未执行、语料未改、数据未动；未验证前不产生任何对外能力宣称。

## 非声称

ADR-0053 仅预注册/冻结路线 A 规则与重冻授权（0320 未执行、语料未改、数据未动）；0318 已闭环推送；C1 仍未达标（第 8 套 42/48 未达门槛；第 5 套一次性已消耗退出；第 6/7 套作废永久降级；第 8 套一次性已消耗）；v3 冻结生效仅治理层、不宣称 v3 有效；不宣称语料充实后可达 44/48；旧四套仅开发/回归；M6 未 closed；T-254 open；T-293/T-294 done；T-295 本批 done；v1.0.0/D6-v7 不变；manifest `release_state=development`（发布点未重定，发布时须更新 release_state 与 tag）。
