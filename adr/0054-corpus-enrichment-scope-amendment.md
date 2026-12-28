# ADR-0054: 路线 A 语料充实范围修订（仅补 label_zh；0320 S3 停点处置）

- **状态**：accepted
- **日期**：2026-12-28
- **决策者**：人类责任方
- **裁定行（逐字）**：2026-12-28，人类责任方在 0320 S3 停点核验选项表中选择 A「仅补 label_zh（推荐）」
- **裁定依据文书**（sha256 为本批执行会话开工实测，证据 `round157-artifacts/exec0321-baseline.txt`）：
  - `round157-artifacts/pm-review-batch0320-stop.md`（41 行 5147 B）sha256 f708683ff22cb75bb0bc1cbdfc0d162ed99a412b0f4eeef6d540393fa130da26；
  - `round157-artifacts/pm-ruling-batch0320-s3-label-only.md`（26 行 4132 B）sha256 7a100507d4584ce49087089d0548bce86ebee9a585686cd5e8c0b844e7bb5888；
  - `round157-artifacts/STOP-batch0320-s3-unusable.json` sha256 1b13c9ece957cb0ae706a20a2ca3cda9f3c97a8556fb6c48e2a3249419b9047b；
  - `task-briefs/batch0320-corpus-enrichment-exec.md`（96 行 23317 B）sha256 7ec58b8452577322118939c9f792b5c69de1c8b07849f99410d6482cdddaa9a4（已停点用毕，不再重派）。
- **serves_charter**：服务于 C1（小模型可用）——修订路线 A 的语料充实执行范围（ADR-0053 决定一部分条款）；不修改 C1 承诺句与检查句；不改 `CHARTER.md`；不宣称 C1 达标。
- **grounding_refs**：无新增 SOURCE_LEDGER 条目（治理自身的决策）。依据文书与相关基线文件如下（治理记录均在仓库外 `/home/wgz/projects/skills/2026-12-10/`，不作达标依据；行数/字节/sha256 为本批执行会话开工逐项 sha256sum 实测，证据 `round157-artifacts/exec0321-baseline.txt`）：
  - 裁定依据文书四件（见上「裁定依据文书」，sha256 同处逐字记录）；
  - `adr/0053-corpus-enrichment-prereg.md`（142 行 22355 B）sha256 c58a967ee8638089df7c28b2aa4a4adcaf697fd9555860dff8d3dfadce112851；
  - `adr/0043-c1-concept-bridges-prereg-amendment.md`（91 行 10515 B）sha256 49b5f08d2c258be5cf7e3823caec66368f8efcce12b395204b498afde899464a；
  - `knowledge/anchored-entries.jsonl`（16 行 11115 B）sha256 1b79d4185e14e57ec780e06341d27fd80620827107edebef10ed7147157177ca（开工核对：9 条有 `label_zh`，7 条缺：Constraint、Assertion、Responsible、Subject、HumanActor、LegalEntity、AIActor）；
  - `GLOSSARY.md`（798 行 78496 B）sha256 cb161802b9396cc1ecc0d9ed1127813ca2423ce334e0372b5ce38a931b6a6567；
  - `knowledge/methods/registry-skeleton.md`（162 行 12595 B）sha256 b3509278884478e433672977c9b668936a2f6034ceb768f7fea9ad2504fd82bb；
  - `knowledge/concept-bridges.jsonl`（60 行 13637 B）sha256 1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432；
  - `scripts/check_concept_bridges.py`（222 行 9151 B）sha256 4fcd36ac4a3a7e177bec4d842ee74548c4de21c0fbbed9d4da440c4e9d4993b4；
  - `scripts/retrieve_knowledge.py`（810 行 40317 B）sha256 db2f36b68331602926fd4539273fb96ac3ed4c041d73710c4d3898e8beaa0385；
  - `scripts/check_glossary_usage.py`（345 行 13280 B）sha256 af780d97cad10579ea946ca094ba69ba0871223671c5cc672bd44b21ddd4f6ac；
  - `scripts/checker-pins.json`（62 行 8506 B）sha256 8111e3b6d7325d618b5479c64bd409109b4bb17a80e5b8376376fda32624ea56；
  - `scripts/spec-pins.json`（90 行 8559 B）sha256 a20452666a467ab33dfe67dd2fcd56c5d95e326ca0493a849161f0464b4d1e63；
  - `contracts/schema/knowledge-entry.schema.json`（320 行 7625 B）sha256 27d11b114499edb8c17e589f7f14753648870ad55ee1385acc02ec3b898bdd55；
  - `CHARTER.md`（83 行 11405 B）sha256 50d12f15d6ce85847cf0c9aa98ec1d01b9cbf9208e30441af0fa41be2cd987c4；
  - `CONSTITUTION.md`（353 行 35095 B）sha256 d3817523b22dc247804cd1f24430bbb310cb665a9c18a6178234b5ebc52668cf；
  - `SOURCE_LEDGER.md`（285 行 32474 B）sha256 0a246458eeba277d2214018ca9d5c23c79f3116803a42acdd802269a7a7073c1。
- **affected_files**（恰 3 个，与本批提交 `git show --numstat` 一致）：
  1. `adr/0054-corpus-enrichment-scope-amendment.md`（本 ADR，新建）；
  2. `TODO.md`（仅文末追加 T-296 一行，289→290 行，前缀 289 行 269864 B 逐字节不变）；
  3. `CHANGELOG.md`（仅文末追加批次 0321 事实条目，前缀 997 行 445799 B 逐字节不变）。

## 背景

因为批次 0320 按 ADR-0053 决定一执行全量定义改写时，`check_unusable_at_small_scale` 于工作树 rc=1（默认口径并集判定集合 {Actor, M-EST-01, M-QUAL-01, M-STATUS-01, Outcome, Responsible} 与冻结的 4 条标记 {Deliverable, M-EST-01, M-QUAL-01, M-STATUS-01} 不一致），且 PM 独立复测显示旧四套 v2/v3 多处回退（holdout 四配置均 −2/18；validation v2 −4、v3 −3；retrieval v3 −1），路线 A 的全量定义改写无法在不触发门禁停点与旧四套回归的前提下被正确执行：执行方按 S3 停点未提交未推送（`STOP-batch0320-s3-unusable.json`）。PM 另在 `/tmp` 副本独立试算仅补 6 条 `label_zh`（定义/relations 不动）：该门禁 rc=0，且旧四套四配置 16 项回归读数与 `0dc4199` 基线逐项相同（零回归；仅作为裁定依据，本批不运行检索）。经人类裁定选择 A（见裁定行），废止 definition/relations 大改写，路线 A 缩小为仅补 `label_zh`。0320 未提交草稿与 5 文件工作树（`GLOSSARY.md`、`knowledge/anchored-entries.jsonl`、`knowledge/concept-bridges.jsonl`、`knowledge/glossary-usage.json`、`scripts/check_concept_bridges.py`）已由 PM 回退至 `0dc4199c8eaeaf099e938a58b158d9f37e37d70d`，`porcelain=0`，5 文件恢复基线哈希（本批开工逐项复核相符）。0320 执行报告存在准确性缺陷（O-1…O-4，以 `pm-review-batch0320-stop.md` §2 为准），本 ADR 事实一律以 PM 核验文书与执行单为准，不引用该报告数字。

## 部分取代条款（逐条列明；不回改 ADR-0053 原文与状态行，沿 ADR-0045 部分取代先例）

1. **撤销 ADR-0053 决定一 R1–R3、R5 的统一改写授权**：撤销关于 16 条 `definition`/`relations`/`provenance_note` 统一改写与预算加长的授权；`definition`/`relations`/`provenance_note`/`evidence`/`status`/16 行行序全部保持 `0dc4199` 基线不变；8 方法零改动。
2. **修订 R4（仅补 6 条 `label_zh`）**：Constraint→约束、Assertion→断言、Responsible→执行者、HumanActor→人类参与者、LegalEntity→法人实体、AIActor→AI 参与者；Subject 不补（0320 S4 认定候选「断言对象」为造词、允许读面无依据；缺口保留并继续登记），注册 `label_zh` 由 9 条增至 **15/16** 条。
3. **修订 R6（GLOSSARY 镜像）**：`GLOSSARY.md` 仅补 6 条 `label_zh` 镜像行（A 类 16 条定义不动）；§4 生成块按 `check_glossary_usage` 只读结果决定：rc=0 不写，rc≠0 则恰 1 次 `--write`。
4. **承接 R7（桥接重冻，范围随 R4 缩小）**：`knowledge/concept-bridges.jsonl` 重冻 60→**63 行**——3 个既有 def-phrase 同表面行改标 `derived:label-zh`（人类参与者→HumanActor、法人实体→LegalEntity、ai 参与者→AIActor）；新增 3 个 `derived:label-zh`（约束→Constraint、断言→Assertion、执行者→Responsible）；manual 6 行与其余行内容不动，按 `(entry_id,surface,concept)` 排序；`scripts/check_concept_bridges.py` 仅替换两常量为新表字节 sha 与新 `source_lock()` 值，逻辑零改动；旧值 `TABLE_SHA256=1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432`、`SOURCE_LOCK_SHA256=4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098`；重冻后须 PASS（行 63/manual 6/冲突 0）。重冻授权沿 ADR-0053 决定二（ADR-0042 §4 人类裁定通道），仅此一次（供 0322）、不转授权。
5. **承接 R8 禁改面与 ADR-0053 决定四（0322 允许面随范围缩小）**：0322 允许改 `knowledge/anchored-entries.jsonl`（仅补 6 条 `label_zh` 字段）、`GLOSSARY.md`（仅加 6 条 `label_zh` 镜像行与 §4 `--write` 必要）、`knowledge/concept-bridges.jsonl`、`scripts/check_concept_bridges.py`（仅两常量）、`knowledge/glossary-usage.json`（仅 `--write` 必要）、`TODO.md`、`CHANGELOG.md`；阈值 0.9／口径甲／top-3／键池／`--c1-v2` `--c1-v3` 默认值／`retrieve_knowledge.py`／schema／测试集／4 条 `unusable_at_small_scale` 标记／`CHARTER.md`／`manifest.json`／`v1.0.0`／dist 不动；不新建测试集。
6. **承接 ADR-0053 决定三（第 9 套预注册参数继续有效；编号让位）**：池 216、LCS 约束、oracle 重封、第 9 套 J-001–J-072＝72 条（48 定义改写型＋24 口语披露）、`--c1-v3` 仅 1 次、判定档 ≥44/48、口语只披露等参数全部继续有效；因 0321 占用 ADR-0054，**第 9 套预注册另立 ADR-0055**（原 ADR-0053「第 9 套须另立 ADR-0054」的编号指引由本条让位）；K2 禁词按最终 15 条 `label_zh` 计为 **55**（原 49＋6；Subject 缺口不再计），以 ADR-0055 实测冻结为准。
7. **0322 的执行门禁硬约束**：`check_unusable_at_small_scale` 必须 rc=0；若 rc≠0 → 停 S3 交人类，不得改标记/CHARTER/回退或调参规避；旧四套四配置回归只登记不调参（盲区 18/24）。

## 决定

路线 A 语料充实范围缩小为「仅补 6 条 `label_zh`＋桥接 60→63 重冻＋GLOSSARY 镜像」，不改 `definition`/`relations`/`provenance_note`/`evidence`/`status`；0321 只建本 ADR 与登记，0322 一次性执行。

## 考虑过的替代方案

1. **按 R2 重写精简版定义**——拒绝：0320 已证全量改写系统性影响默认通道与旧四套 v2/v3，返工仍有触发 `check_unusable_at_small_scale` 与回归风险。
2. **授权更新 4 条不可用标记/CHARTER**——拒绝：属治理面变更且不解决旧四套回退。
3. **中止路线 A 不改语料**——拒绝：仅补 6 条 `label_zh` 试算零回归且直击 6 条缺失标签，保留低成本改善路径。

## 影响/后果

- 正面：以最小改动面补齐 6 条缺失中文标签，PM 试算显示门禁稳定（rc=0）且旧四套零回归；定义/relations 大改写废止，避免已实证的系统性回退；治理记录（人类裁定、部分取代条款）先于 0322 执行冻结。
- 负面：薄定义（HumanActor/LegalEntity/AIActor 等）保持原状，P1 词汇鸿沟仅经标签通道缓解；第 9 套将检验标签补齐是否足够；若仍不达标，须再经人类裁定另立 ADR；不宣称标签补齐可过 ≥44/48。Subject 的 `label_zh` 缺口保留（15/16）。

## 钉扎面复核要求

本 ADR 为路线 A 执行依据修订（立法层实质变更），须同号 L1 非同源复核（复核单由 PM 另出）；未复核通过并推送前不得启动 0322、不得宣称修订生效；本批只 commit 不 push。本批 3 路径为新建 ADR 与 TODO/CHANGELOG 文末追加，不改 `scripts/checker-pins.json` 与 `scripts/spec-pins.json`（开工哈希实测与基线一致）。

## 需要跟进的事项

无（0322 执行批与 ADR-0055 第 9 套预注册批由 PM 另出单；本 ADR 不新增未登记 TODO 编号）。现有关联编号：T-254（保持 open）、T-296（本批批次 0321 登记 done）。

## 非声称

不宣称 C1 达标、M6 closed、v3 有效、旧四套证明改善；不修改任何规范承诺/语法/来源/标记；0320 草稿废止不采纳。C1 仍未达标（第 8 套 42/48 未达、一次性已消耗；第 5 套已消耗；第 6/7 套作废；旧四套仅开发/回归且 18/24 盲区）；T-254 open；T-293/T-294/T-295 done；T-296 本批登记；v1.0.0/D6-v7 不变；manifest `release_state=development`。
