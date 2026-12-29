# ADR-0057: C1 标记复评与维护期检查器分层口径切换（撤销 4 条 unusable_at_small_scale 标记；检查器改第 10 套冻结基准口径）

- **状态**：accepted
- **日期**：2026-12-29
- **决策者**：人类责任方
- **人类裁定（逐字）**：2026-12-29 人类责任方：按方案②执行，启动标记复评和检查器口径切换批
- **serves_charter**：C1（小模型可用）；本 ADR 不改 C1 承诺句，仅收尾检查句尾旧过渡句与当前状态行
- **grounding_refs**：无新增外部来源（治理层决策，不新增 SOURCE_LEDGER.md 条目）
- **依据与上游**：`adr/0044-c1-scope-and-stratified-metric.md`（F-2 与决定 5／Q5 裁定）、`adr/0040-c1-threshold-and-unusable-marking.md`（初标 3 条）、`adr/0041-c1-holdout-union-marking.md`（并集追加 1 条）、`adr/0056-c1-tenth-validation-set-prereg.md`（决定三：复评与口径切换须另批人类裁定并走 L1）、0330 第 10 套一次性验证读数（提交 4c05fb69a9dccf3e52f238c9329020041c53dcf7）、本批执行单 batch0331-marker-reeval-checker-switch-r2.md（仓库外，2026-12-29 r2 封签版）
- **affected_files**（本批实际改动路径，恰 10 个；按执行单 §2.6 `check_glossary_usage.py --write` 实际结果，`GLOSSARY.md` 仅生成块内 grounding_ref 术语的文件列表 1 行变化，入提交）：
  1. `adr/0057-c1-marker-reeval-and-checker-stratified-switch.md`（本 ADR，新建）
  2. `CHARTER.md`（C1 检查句尾与当前状态行整行替换；承诺句与其余全文不动）
  3. `knowledge/anchored-entries.jsonl`（Deliverable 行删除行尾 status 标记子串）
  4. `knowledge/methods/registry-skeleton.md`（删除 M-EST-01、M-QUAL-01、M-STATUS-01 三块内各 1 行状态行）
  5. `scripts/check_unusable_at_small_scale.py`（按决定二重写为分层口径＋冻结基准）
  6. `scripts/README.md`（检查器所在表格行替换）
  7. `knowledge/glossary-usage.json`（--write 恰 1 次刷新）
  8. `GLOSSARY.md`（仅生成块内术语文件列表 1 行变化）
  9. `TODO.md`（文末追加 T-304，done）
  10. `CHANGELOG.md`（文末追加批次 0331 块）

## 背景（事实与依据）

4 条既有 `unusable_at_small_scale` 标记＝ADR-0040 初标 3 条（`M-EST-01`、`M-QUAL-01`、Deliverable）＋ADR-0041 并集追加 `M-STATUS-01`，当时依据为主集 15/18、留出集 16/18（旧四套全 paraphrase 档并集口径）。ADR-0044 Q5 裁定「4 条既有标记本批不动，待第 5 套验收集后统一复评；分层判定口径在第 5 套验收集复评时生效，检查器口径切换须另立实现批并走 L1」。0330 第 10 套一次性主配置 `--c1-v3` 定义改写型档 48/48＝1.0000，24 条目各 2/2 ≥ 0.9，低于阈值条目 0 条（原始输出 validate0330-primary.json（仓库外证据，纯文本书写、不加反引号）37998 B sha256 `4ecfc2b5dcf9db64687f796ab7099f2178d3f350472d2157d36e37ec7da23daf`）；第 10 套一次性已消耗、永久退出、不得重跑。

因为旧并集口径检查器仍按已曝光的旧四套重跑检索判定标记，标记集合与分层口径下的最新一次性验收事实脱节：维护期检查无法正确反映「哪些条目在预注册未见集上低于阈值」，且继续重跑旧集会把已曝光集误当验收依据。本 ADR 按人类裁定收尾这一不一致。

## 决定

### 决定一 标记复评（撤销 4 条）

标记判定基准＝**最近一次完整预注册并一次性完成的 C1 验收集之定义改写型档、主配置 `--c1-v3`、口径甲 top-3、条目级召回、阈值 0.9**（本批即第 10 套）。计算：24 条目（16 术语＋8 方法）每条目 2 条定义改写型题，命中＝`expected ∈ matched[:3]`，24 条目均 2/2＝1.0000 ≥ 0.9 → **低于阈值条目集合＝∅**；按「标记集合＝低于阈值条目集合」：**撤销全部 4 条既有 `unusable_at_small_scale` 标记**（Deliverable、`M-EST-01`、`M-QUAL-01`、`M-STATUS-01`），**不新增任何标记**，当前标记条目 0 条。情境口语型 24 条只披露、不驱动标记；披露配置（默认通道、`--c1-v2`、`--c1-v3 --concept-bridges`）的读数不作为标记判定依据。本决定**不构成 C1 达标宣称**；C1 达标宣称仍待人类另行裁定。

### 决定二 维护期检查器口径切换（分层口径＋第 10 套一次性冻结基准，不重跑）

`scripts/check_unusable_at_small_scale.py` 由「主集＋留出集全 paraphrase 档并集（重跑检索）」改为「分层口径＋第 10 套定义改写型档冻结基准」：

① 基准表＝24 条目逐条目命中/总数（`FROZEN_ENTRY_HITS`，全部 2/2，逐项列全如下），来源于 0330 一次性主配置原始输出（validate0330-primary.json，仓库外证据，纯文本书写、不加反引号；sha256 同上；仅条目标识与命中计数，无题面）：

| 条目 | 命中/总数 | 条目 | 命中/总数 |
|---|---|---|---|
| Project | 2/2 | AIActor | 2/2 |
| Actor | 2/2 | Contract | 2/2 |
| Commitment | 2/2 | ProjectCharter | 2/2 |
| Deliverable | 2/2 | TailoringRecord | 2/2 |
| Constraint | 2/2 | M-EST-01 | 2/2 |
| Outcome | 2/2 | M-DEC-01 | 2/2 |
| Assertion | 2/2 | M-RISK-01 | 2/2 |
| Accountable | 2/2 | M-EV-01 | 2/2 |
| Responsible | 2/2 | M-PROC-01 | 2/2 |
| Subject | 2/2 | M-CHAR-01 | 2/2 |
| HumanActor | 2/2 | M-QUAL-01 | 2/2 |
| LegalEntity | 2/2 | M-STATUS-01 | 2/2 |

② 检查器**不再调用检索、不 import retrieve_knowledge、不起子进程、不重跑第 10 套**，只读 `knowledge/fresh10-testset.jsonl`（核 sha256/72 行/K-001–K-072 连续无重/`track` 全 paraphrase/判定档 K-001–K-048 每 24 条目各 2 条）、两条知识数据源（`knowledge/anchored-entries.jsonl` 16 术语、`knowledge/methods/registry-skeleton.md` 8 方法）与 `CHARTER.md`；

③ 由冻结基准复算 flagged = {条目 | 命中/总数 < 0.9}（须为 ∅），核对知识条目 `status` 标记集合（`knowledge/anchored-entries.jsonl` 中 status 值为 `unusable_at_small_scale` 的条目，与 registry 中 `status` 值为 `unusable_at_small_scale` 的行所属 `#### M-` 块）**恰等于** flagged；

④ 核对 `CHARTER.md` C1「检查」「当前状态」行含阈值 0.9、分层口径、第 10 套、48/48、24 条目均 2/2、低于阈值条目 0 条、不构成 C1 达标宣称、ADR-0057 引用等要素且不含旧过渡语句；

⑤ 通过 rc=0、读数不一致 rc=1、解析/读取失败 rc=2；

⑥ 仍为非门禁、不进 `scripts/checker-pins.json` 与 `scripts/spec-pins.json`、不接 `.githooks`；

⑦ 冻结基准及其来源 sha 的变更须另立 ADR、另批实现并走同号 L1，执行方与检查器不得自行回写基准或绕过。

### 决定三 边界与不改面

不修改 ADR-0040/0041/0044/0056 及任何既有 ADR 原文与状态行；不修改 C1 承诺句与检查句前半（只改检查句尾旧过渡句与当前状态行）；不改阈值 0.9、口径甲、top-3、分层范围、键池映射、`scripts/retrieve_knowledge.py`、`--c1-v2`/`--c1-v3` 默认值、任何测试集、`manifest.json`、`v1.0.0`、`dist/**`；不重跑第 10 套、不重跑任何验证集、不计分、不调参；旧四套仅开发/回归（18/24 覆盖盲区、系统性乐观）、不作标记判定依据；第 5/8/9/10 套一次性已消耗、永久退出、不得重跑或作素材/调参来源；第 6/7 套作废；冻结参数 v3 仅治理层生效，不宣称 v3 有效；M6 未 closed；T-254 保持 open；T-253 done；本批登记 T-304 done；v1.0.0/D6-v7 不变；manifest `release_state=development`。

## 考虑过的替代方案

- **A 检查器继续调用 retrieve 重跑第 10 套重算** → 违反一次性/永久退出，拒绝。
- **B 改按旧四套定义改写型档并集维持 4 条标记** → 旧四套已曝光仅开发/回归，与分层口径「验收须在新建预注册未见集上进行」及复评目的相悖，拒绝。
- **C 只改文档不收尾检查器（保留旧并集口径）** → 口径与实现不一致，拒绝。
- **D 顺带宣称 C1 达标或切默认口径** → 未获人类裁定授权，拒绝。

## 结果

### 正面

标记集合与最近一次预注册未见集的一次性事实一致（0 条标记）；维护期检查不再重跑任何验收集，消除一次性消耗品被反复消费的风险；CHARTER C1 当前状态、知识条目状态与检查器实现三者口径一致。

### 负面

冻结基准是静态快照：知识条目或检索通道后续变更后，标记判定不会自动反映新事实，须另立 ADR 更新基准并走同号 L1；第 10 套永久退出后，下一次复评须新建预注册未见集。

### 钉扎面与复核

本批改动面不在 `scripts/checker-pins.json` 与 `scripts/spec-pins.json` 对象内（开工实测确认）；`CHARTER.md` 变更属立法层支撑变更，按 `AGENTS.md` 9.6 须同号 L1 非同源复核（PM 另出）；执行方不得自宣复核通过/生效/达标。

### 需要跟进的事项

T-304（本批登记 done，执行记录）；T-254 保持 open（检索降级改进）；C1 达标宣称待人类另行裁定（本批不出单、不授权）。