# ADR-0048: C1 检索通道 v3 最终参数冻结（COMB3＝双集并集＋单字权重 0.25；--c1-v3 默认关闭；冻结桥接组合；移除开发期选择器）

- **状态**：accepted
- **日期**：2026-12-27
- **决策者**：人类责任方
- **裁定**：2026-12-27，人类责任方在 0305 开发批完成、PM 核收、同号 L1 非同源复核 PASS-WITH-NOTES（阻塞 0）并 PM 核收后，对选型请示作出裁定（裁定行逐字如下）。
- **裁定行（逐字）**：「选定 COMB3，直接出冻结批」
- **登记解读（＝人类裁定记录 round157-artifacts/human-ruling-0305-comb3-freeze.md 登记解读 1–2 两项，按补单 01 更正 3）**：
  1. **选型＝COMB3**：C1 检索通道 v3 最终参数取 0305 预声明候选 COMB3（H1A 双集并集＋H3A 单字权重 0.25；旧四套读数 99/108＝retrieval 54/54〔paraphrase 18/18〕/holdout 18/18/validation 15/18/confirmation 12/18，按预声明排序规则居首）。冻结参数以 0305 预声明 COMB3 公式为唯一最终形态。
  2. **直接出冻结批（批次 0306）**：跳过单独签收转录批；冻结批内容＝另立本 ADR 冻结 v3 最终参数全文（含与 --concept-bridges 组合规则沿用 ADR-0045 A-3）/实现冻结形态（--c1-v3 单开关、移除开发期 --c1-v3-variant 选择器）/顺带补 ADR-0047 末尾换行并登记新 sha/CHANGELOG 依据行转录 0305 L1 结论；完成后同号 L1 复核。
- **serves_charter**：服务于 C1（小模型可用）——按 ADR-0044 F-2 的范围限定与分层口径，冻结检索通道 v3 的最终参数全文（词表沿用、权重、边界规则、与 --concept-bridges 组合规则）与 CLI 冻结形态，为第 6 套预注册批提供先冻结后验证的治理基础；不修改 C1 承诺句与检查句；不修改四套既有测试集与第 5 套集；不宣称 C1 达标。
- **grounding_refs**：无（治理自身的决策；前置依据均为仓库外只读记录，开发读数仅旧四套开发/回归参考、不作达标依据、不作本冻结之外的参数来源）：
  - 人类裁定记录 round157-artifacts/human-ruling-0305-comb3-freeze.md（1713 B，sha256 2234cdba8548835bb8b65c97d15ca3008aa1c465edbbfa02cd879b850a458080）；
  - 0305 执行报告 round157-artifacts/batch0305-exec-report.md（14769 B，sha256 2dd6a6b274d4afc2dc41ec1f23de070fc8ed58d936bcb551180a07a716bcd3aa）；
  - 0305 预声明 round157-artifacts/dev0305-predeclaration.md（8824 B，sha256 f0a05f17e697bdf78441c0c125bfa65fe1167c5111a333ef00bc03d88233787e）；
  - 0305 PM 核收 round157-artifacts/pm-acceptance-batch0305.md（sha256 4fc8302ea315fe68b7bd330e0bedfc5a50a1fa0efd47660a1c1c6d770ffeef9c）；
  - 0305 同号 L1 round157-artifacts/batch0305-l1-review.md（29763 B，sha256 c396779803d778e2425c948fcec8b2c10571a9c87dbb46c256eec5bb7dddd5eb，PASS-WITH-NOTES 阻塞 0，观察 O-1～O-4）；
  - 0305 L1 PM 核收 round157-artifacts/pm-acceptance-batch0305-l1-review.md（sha256 0747bab81b8c9ad3f846fae6ca0c6871d566f98c05d3ca621b8e74d375333def）；
  - 0304 执行报告 round157-artifacts/batch0304-exec-report.md（sha256 d4605f3be73896b76a05da110ce3fcfc7bbfe579733bec400c8c06892dbd3369）、0304 同号 L1 round157-artifacts/batch0304-l1-review.md（sha256 60a22a8bd5b5501d1feda4a7b3743279e06de360dffee19242d3207be23ec3b7，其 O-1＝ADR-0047 末尾无换行）、0304 L1 PM 核收 round157-artifacts/pm-acceptance-batch0304-l1-review.md（sha256 2b17cb0ade70fd64b5a9853f5680f36f5ab35af411b07eee45c0494d596e72f6）、0304 PM 核收 round157-artifacts/pm-acceptance-batch0304.md（sha256 9d6ad81683cec2d9f0a207a3392c0f21c15d3f0946028e3aa6f611ecc94ce6e3）；
  - 本批执行单 task-briefs/batch0306-freeze-v3-comb3.md（sha256 64bf568b01ace7e2deca7961c05c1d99e0f6996e22eb952923b6f6d0eca51527）、补单 01 task-briefs/batch0306-freeze-v3-comb3-supplement-01.md（sha256 cfd285a14e1443db5dab2b49105b62657a37c9682cf05fe2092519829369e0a8）、S3 停点 PM 裁定 round157-artifacts/pm-ruling-batch0306-s3-t07.md（3830 B，sha256 ded1cfa0c68c59a71690967de27777251d06bdf070f6c6b69ec442a7c9002ed3）。
- **affected_files**（恰 6 个，与批次 0306 提交 numstat 一致）：
  1. `adr/0048-c1-retrieval-v3-freeze.md`（本 ADR，新建）；
  2. `adr/0047-c1-retrieval-v3-improvement-prereg.md`（仅末尾补单个换行符，15240→15241 B，条款内容逐字节不变）；
  3. `scripts/retrieve_knowledge.py`（v3 冻结形态实现＋开发期选择器/常量移除）；
  4. `scripts/test_retrieve_knowledge.py`（T05–T07 改写冻结语义、新增 T09；T01–T04 与 T08 逐字节不变）；
  5. `TODO.md`（仅文末追加 T-286 一行，279→280 行，原 279 行逐字节不变，T-254 不动）；
  6. `CHANGELOG.md`（仅文末追加批次 0306 事实条目）。

## A. 背景与选型

- 0305 开发批（ADR-0047 阶段一；预声明 10 候选、旧四套开发对照）：COMB3 旧四套读数 99/108＝retrieval 54/54（paraphrase 18/18）／holdout 18/18／validation 15/18／confirmation 12/18，按预声明排序规则居首；同号 L1 PASS-WITH-NOTES（阻塞 0，O-1～O-4 非阻塞，其中 O-1＝预声明封存时点与侧车 mtime 约 8.7 s 口径差，已留档）；人类裁定选 COMB3，直接冻结。
- 旧四套为已曝光开发/回归集（ADR-0043），读数不构成达标依据；不得据此宣称 v3 有效、不得宣称任何候选可达 44/48。第 5 套一次性已消耗、永久退出开发与复验；本冻结批未对第 5 套运行任何检索/评分/单题、未读取其题面。
- 本 ADR 为 ADR-0047 阶段二门要求的冻结文书：冻结后 v3 参数不得再改；冻结批须同号 L1 非同源复核；L1 核收前不宣称 v3 冻结生效、不得启动第 6 套预注册/撰写批。

## B. 冻结公式（v3 默认模式：--c1-v3 且无 --concept-bridges）

- **触发**：仅当精确与子串匹配均无命中（降级路径）；精确/子串语义、排序与 rank_rule 与默认/v2 完全一致；exact/substr 命中时 v3 不改变结果。
- **查询 n-gram 集**：`q = _v2_query_ngrams(value) ∪ _ngrams_from_normalized(normalize(value))`（「冻结剥离后 n-gram」并「归一化未剥离 n-gram」，集合去重）；冻结虚词表/剥离顺序沿用 ADR-0045 A-1（`V2_STOPWORDS`/`V2_STOPWORD_ORDER` 一字不动）。
- **条目侧**：FS1 字段集（本体 term/definition/label_zh/relations，方法 method_name/when_to_use/steps/inputs/outputs）、`_fs1_text` 拼接、归一化与 n-gram 提取沿用 ADR-0045 A-1 不变。
- **权重冻结**：二元 1.0、单字 0.25（`V3_BIGRAM_WEIGHT = 1.0`、`V3_UNIGRAM_WEIGHT = 0.25`；不改 `V2_BIGRAM_WEIGHT`/`V2_UNIGRAM_WEIGHT`）。
- **打分**：df(g)＝池内 FS1 文本含 g 的条目数（每条目计一次），idf(g)=ln(1+N/df(g))，N＝池条目数（本体 16／方法 8）；条目得分＝对其 FS1 集合含有的查询 n-gram（按字符串升序）以 `math.fsum` 求和 w(g)×idf(g)；score>0 入候选；排序键 (-score, entry_id)，取前 3（`FALLBACK_TOP_K` 不变）。
- **rank_rule 逐字冻结**：
  `v3 降级：FS1 字段 IDF 加权字符 n-gram（二元1.0/单字0.25，idf=ln(1+N/df)，查询 n-gram＝冻结虚词剥离 ∪ 未剥离）得分降序，同分按 entry_id 升序取前 3`

## C. 冻结桥接组合规则（--c1-v3 --concept-bridges）

- 语义与 ADR-0045 A-3 同构：精确 100／子串 60／桥接 40（每条目计一次，`EXACT_WEIGHT`/`SUBSTR_WEIGHT`/`BRIDGE_WEIGHT` 不变）加和，再加冻结 v3 词面得分（恒计算，不因任一类命中旁路；词面得分即 B 款公式）；禁跨池：桥接命中行 entry_id 不在本查询键对应池内者不计分、不入候选，但 trace 仍记录全部命中行（含跨池，供审计）；桥接命中规则（最长表面匹配、包含区间丢弃、同长并列保留）与桥接表两锁不变；合并排序 (-score, entry_id) 取前 3；输出每结果附 bridges trace（结构不变）。
- **rank_rule 逐字冻结**：
  `v3 桥接模式：精确100/子串60/桥接40 加和＋v3 冻结词面得分（二元1.0/单字0.25，查询 n-gram＝冻结虚词剥离 ∪ 未剥离；恒计算，禁跨池）降序，同分按 entry_id 升序取前 3`

## D. CLI 冻结形态与清理

- `--c1-v3`（store_true，默认关闭）：唯一 v3 开关；启用即用 B/C 冻结参数。
- `--c1-v3-variant` 移除（传之被 argparse 拒为未识别参数 rc=2）；开发期常量/分支移除：V3_VARIANTS、V3_BM25_B、V3_FIELD_WEIGHTS_ONTOLOGY、V3_FIELD_WEIGHTS_METHOD、_v3_field_text、_v3_rank_rule、q_mode 分支、候选分支；脚本内不残留 --c1-v3-variant、V3_VARIANTS、V3_BM25_B、V3_FIELD_WEIGHTS、_v3_rank_rule 与候选 ID H1A/H1B/H2A/H2B/H3A/H3B/COMB1/COMB2/COMB4 字样（COMB3 仅作为冻结机制简称出现在 epilog/注释）。
- 互斥/组合：--c1-v3 与 --c1-v2 同开 → rc=2（stderr 说明互斥）；--c1-v3 --concept-bridges 合法（走 C 款桥接组合）；--concept-bridges 单开、--c1-v2 --concept-bridges 行为不变。
- `search(key, value, methods, ontology, c1_v2=False, c1_v3=False)`：新增 c1_v3 布尔参数（默认 False，替换原 c1_v3_variant=None）；c1_v2 与 c1_v3 同为真时抛 `DataError`；未传新参时与改前逐字节行为一致（T08 固化）。
- 新增 `search_bridged_v3(key, value, methods, ontology, bridges)`：按 C 款实现，返回 (matched, rank_rule, trace)；`search_bridged`/`search_bridged_v2` 不动。
- 实现：`_v3_query_ngrams(value)`（无 q_mode，恒 union）、`_v3_lexical_scores(key, value, entries)`（冻结权重与 q；其余同 `_v2_lexical_scores` 结构）；常量 `V3_BIGRAM_WEIGHT = 1.0`、`V3_UNIGRAM_WEIGHT = 0.25`、`RANK_RULE_V3_FALLBACK`、`RANK_RULE_V3_BRIDGE`（逐字同 B/C 款）。
- epilog「检索 v3」段改为冻结说明（ADR-0048 冻结：COMB3＝双集并集＋单字 0.25；仅降级路径；--c1-v3 默认关闭；与 --concept-bridges 组合规则；读数仅开发/回归参考、不宣称达标）；--c1-v3 argparse help 同步更新。
- 仅 stdlib；冻结面不变：V2_*、FS1_*、normalize、_fs1_text、_ngrams_from_normalized、_v2_query_ngrams、_v2_lexical_scores、_fallback_search、search_bridged、search_bridged_v2、bridge_hit_surfaces、load_*、build_report、load_testset、KEYS/KEY_FIELD、权重常量 100/60/40/3。

## ADR-0047 末尾换行补正登记（0304 L1 O-1）

- 归属（按补单 01 更正 2）：ADR-0047 末尾无换行系 0304 同号 L1 的 O-1（§4 裁量留待后续批补正），于本批补正；0305 同号 L1 的 O-1 为预声明封存时点与侧车 mtime 约 8.7 s 口径差（不阻塞，已留档），与本换行补正无关。
- 改动：仅在 `adr/0047-c1-retrieval-v3-improvement-prereg.md` 末尾追加单个换行符，15240→15241 B；sha256 旧 dc3f10aa6813f9215d2ed38fc30bb72629d5e7d87d18fb6fb310fec2630f201b → 新 35480c4e2ac5472788ccb69bf8cfd3eb0862eba33ee069c03f8e07d2b223376c。ADR-0047 全部条款内容逐字节不变，冻结语义不受影响。

## 测试转录更正登记（补单 01）

- 原单 §3.3 T07② 期望得分笔误：池 {A=甲乙、B=甲乙丙丁戊己庚辛}、查询「甲乙丙」，B 期望更正为 1.5·ln2+1.25·ln3（丙 单字 0.25·ln3＋乙丙 二元 1.0·ln3；＝2.412986131675055），排序 [B, A]；原单写 1.5·ln2+ln3 漏计单字「丙」贡献，系转录笔误，冻结公式本身无误（PM 独立复算见 pm-ruling-batch0306-s3-t07.md）。测试按更正后期望固化。
- 原单 §3.1「登记解读＝§1 人类裁定 ①–④ 含义」系编号笔误，按人类裁定记录登记解读 1–2 两项执行（见头部）；不虚构 ③④ 项。

## 非声称与口径

不宣称 v3 有效、不宣称 C1 达标、不宣称任何候选可达 44/48；旧四套读数仅开发/回归参考；--c1-v3 --concept-bridges 四套读数仅披露、无预设门槛、不构成达标依据；第 5 套一次性已消耗停机、永久退出；阈值 0.9、口径甲、top-k 3、4 条标记、键池映射未动；--c1-v2 默认关闭且冻结参数不变；M6 未 closed；T-254 保持 open；v1.0.0 与 D6-v7 状态不受影响。

## 结果与跟进

- 正面：v3 最终参数在实现与验收之前全文冻结（词表沿用 ADR-0045、权重/边界/组合规则写死），开发期选择器与候选分支全部移除，无开关与 --c1-v2 行为逐字节不变由 32 条 cmp 与 T08 固化；ADR-0047 换行缺陷闭环。
- 负面：COMB3 仅在已曝光旧四套上对照，改进可能无效；第 6 套一次性验收存在未达标即停机的真实可能（沿 ADR-0047 第 9 款统计披露）。
- 跟进：T-286（done）登记本批；本 ADR 属立法层支撑变更，须同号 L1 非同源复核（PM 另出）；L1 核收前不宣称冻结生效；第 6 套预注册/撰写/一次性验证批须人类裁定后由 PM 另出（本 ADR 不授权启动）；T-254 保持 open。
