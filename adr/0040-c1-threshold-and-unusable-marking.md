# ADR-0040: CHARTER C1 阈值与口径落定及小模型不可用条目标记

- **状态**：accepted
- **裁定**：2026-12-16，人类责任方；裁定原文「A：口径甲+0.9（推荐）」（第 113 轮选项单第 4 节裁定记录；配套程序包同意：标记落点/机械检查在 ADR/执行单定形，决策者与裁定行按人类责任方记录，跟进项登记 TODO 并入本 ADR，不宣称 M6 closed）。
- **裁定行（逐字）**：2026-12-16 人类责任方：A：口径甲+0.9（推荐）
- **日期**：2026-12-16
- **决策者**：人类责任方
- **serves_charter**：服务于 C1（小模型可用）——在 `CHARTER.md` C1 当前状态写入阈值与口径，并按 C1 检查句标记低于阈值条目；不修改 C1 承诺句与检查句。
- **grounding_refs**：无（治理自身的决策，不引入来源断言）
- **affected_files**：
  1. `adr/0040-c1-threshold-and-unusable-marking.md`（本 ADR，新建）；
  2. `CHARTER.md`（仅 C1「当前状态」一行改写，承诺句与检查句逐字不动）；
  3. `knowledge/anchored-entries.jsonl`（仅 Deliverable 行追加 `"status":"unusable_at_small_scale"`，其余 15 行逐字节不变）；
  4. `knowledge/methods/registry-skeleton.md`（仅 `M-EST-01`、`M-QUAL-01` 两条目表各追加一行 `status` 标记，其余文本不变）；
  5. `scripts/check_unusable_at_small_scale.py`（新建，维护期机械检查，非门禁、不进 pins）；
  6. `scripts/README.md`（维护期按需表加一行）；
  7. `AGENTS.md`（目录树 `scripts/` 清单加一行）；
  8. `TODO.md`（T-050、T-245 结案为 done，新增 T-253、T-254）；
  9. `CHANGELOG.md`（末尾追加批次 0238，标「待第一百一十四轮同号 L1 非同源复核」）；
  10. `knowledge/glossary-usage.json`（`python3 scripts/check_glossary_usage.py --write` 重生成，仅行号随三处中插行更新；术语/文件/形态集合与 1261 位置总数不变；本批经第 114 轮执行补单授权仅此一次；`GLOSSARY.md` 生成块零变化）。

## 背景

- 因为 C1 检查句要求「在给定的检索测试集上……召回率不低于声明阈值；低于阈值的条目标记为 `unusable_at_small_scale` 并触发 ADR」，而 `CHARTER.md` C1 当前状态仍为「方法注册表为骨架，阈值待首批条目入库后确定」、知识条目无状态标记落点，`ROADMAP.md` M6 出口 2 的阈值与标记要求无法被正确检查、低于阈值条目无法被登记。
- 因为批次 0236 复测给出 `paraphrase` 档 top-3 候选条目级召回 15/18 = 0.8333（exact 18/18、derived 18/18，失败 Q-101/Q-107/Q-112），人类责任方已在第 113 轮选项单 round113-t050-c1-threshold-options-v2.md 裁定路径 A（口径甲 + 阈值 0.9，严格判定未达标、标 3 条），修改 C1 当前状态须以 accepted ADR 为依据，否则该改写无法被正确执行。

## 决定

定 C1 主口径为 `paraphrase` 档（18 个条目各 1 条查询、每查询取前 3 候选）的条目级召回，阈值 0.9；按 15/18 = 0.8333 < 0.9 严格判定当前未达标；将当前测试集低于阈值的 `M-EST-01`、`M-QUAL-01`、Deliverable 3 条标记为 `unusable_at_small_scale`，把阈值/口径/实测/限制写入 `CHARTER.md` C1 当前状态，并以维护期检查脚本 `scripts/check_unusable_at_small_scale.py` 机械核对「被标记集合 = 按阈值 0.9 与口径甲判定的低于阈值条目集合」；不改 C1 承诺句与检查句，不改检索匹配语义，不改测试集，不宣称 C1 达标，不宣称 M6 closed。

## 考虑过的替代方案

- **B：口径甲 + 阈值 0.8（样本内形式上达标）**：拒绝理由——样本内 15/18 为同一测试集设定与复测（L2 复核观察项 O2），降阈值规避严格判定且易被误读为 C1 达标。
- **C：口径乙 top-1 首位命中 + 阈值 0.8/0.9**：拒绝理由——放弃候选列表召回，须标 7 条，与人类裁定 A 不符且扩大标记面。
- **D：暂缓定值与口径，先建留出集**：拒绝理由——人类已裁定 A，且继续挂起会使 C1 检查无阈值、低于阈值条目无标记；留出集泛化验证作为跟进项 T-253 保留。

## 结果

### 正面

- C1 检查有可判的阈值、口径、实测值与标记落点，`ROADMAP.md` M6 出口 2 的阈值与标记要求落地。
- `M-EST-01`、`M-QUAL-01`、Deliverable 3 条不可用小模型消费的知识条目不再无标记；机械检查可复核标记集合与判定集合一致。

### 负面

- 15/18 为样本内观测（观察项 O2）；检索为确定性词面重叠降级而非语义检索（观察项 O3）；判定仅覆盖测试集 18 条目——6 个本体条目中 Actor 以外未入测试集者不在本次判定与标记范围，不影响其未标记状态。
- 本批涉立法层支撑变更，L1 非同源复核完成前不得据本 ADR 宣称 C1 达标、标记生效或 M6 closed。

### 需要跟进的事项

1. T-253（C1 留出集验证）：建立独立留出集或预注册查询，按本 ADR 阈值与口径复测以检验样本内 15/18 的泛化性，并据此复评标记集合（回应观察项 O2）；本批登记为 `open`。
2. T-254（C1 检索降级改进）：改进确定性词面降级排序/字段权重或引入可复核的非词面匹配，改进后须按本 ADR 的阈值与口径复评 `unusable_at_small_scale` 标记集合（回应观察项 O2/O3）；本批登记为 `open`。
3. T-050、T-245：由本批闭合为 `done`（执行记录见 `CHANGELOG.md` 批次 0238）。
4. T-248 不在本 ADR 范围。

## 钉扎面与复核要求

- 本批 10 路径均不在 `scripts/checker-pins.json` 14 对象与 `scripts/spec-pins.json` 3 区段内；不改 `.githooks` 下任何钩子；新增检查脚本为维护期用途，非门禁、不进 pins、不接入钩子。
- 因修改 `CHARTER.md`、新增 accepted ADR 并给知识条目加 `unusable_at_small_scale` 强语义状态标记（`CONSTITUTION.md` 已登记语义），按 `AGENTS.md` 9.6 属立法层支撑变更，于提交后另派第 114 轮同号 L1 非同源复核；未复核前不得据本 ADR 宣称 C1 达标、标记生效或 M6 closed。
- 本 ADR 不引入未登记来源或术语；理由只登记在本 ADR，`CHANGELOG.md` 批次 0238 只记批次、文件与实测事实，不重复叙述「为什么」。

## 勘误补记（2026-12-16，第一百一十六轮）

- 原文负面结果句「6 个本体条目中 Actor 以外未入测试集者不在本次判定与标记范围，不影响其未标记状态」措辞含混且与实际不符：6 个未入 paraphrase 测试集的本体条目为 HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord，其中不含 Actor（Actor 属测试集 18 个条目之一，已有覆盖）。本补记仅更正该句文字描述；本 ADR 的状态、裁定行、决定、阈值 0.9、口径甲、标记集合（3 条）与 affected_files 逐字不变，第一百一十四轮 L1 非同源复核「通过」结论与批次 0239 转录不受影响。
