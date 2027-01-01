# ADR-0063: RG-07 关闭承接（冻结台账一次性例外：主表新增 G-031）

- **状态**：accepted
- **日期**：2027-01-01
- **决策者**：人类责任方
- **裁定**：2027-01-01 人类责任方在「补 WBS 判据后关闭」路线下，确认批次 0352 WBS 判据补全经同号 L1 复核与批次 0353 basis 转写完成后，裁定 RG-07（成本科目）状态为关闭（closed）；并选定「ADR＋主表新增 G-031 承接」路径
- **serves_charter**：不修改承诺；服务于可机械检查与可审计（C6）
- **grounding_refs**：无（治理自身的决策）
- **affected_files**：登记批（0354）为 `adr/0063-rg07-closure-via-g031.md`（新建）、`TODO.md`（追加 T-324）、`CHANGELOG.md`（追加批次 0354）；执行批（0355，本 ADR 采纳后）为 `GAP_LEDGER.md`（主表新增 G-031 关闭记录并追加 RG 节追记，不改 RG-07 状态列）、`knowledge/glossary-usage.json`（由 `check_glossary_usage.py --write` 重生成）、`TODO.md`（T-324 置 `done`）、`CHANGELOG.md`（追加批次 0355）

## 背景

RG-07（成本科目，CAP-19，L2）在 `GAP_LEDGER.md`「需求缺口（RG）与配置改判」表中的状态为 `open`。其「仍是缺口的部分」所列可判关系已由批次 0352 机械补齐：新增第 8 份工件契约 `runtime/artifacts/wbs.schema.json` 与 `wbs.structure`、`wbs.account_mapping`、`wbs.children_conserved` 三项检查，并在 `budget.wbs_reconciliation` 追加 WBS—成本交叉对账（工作包须挂叶子节点、叶子预算＝工作包合计、叶子科目＝工作包科目、根预算＝工作包总额、WBS 叶子预算与工作包科目上卷按 CFG-15 逐科目一致）；T02 任务与 `cost_baseline` 工序接入 `wbs` 输出槽位，演示输入新增 `runtime/demo/inputs/wbs.json`。改动经批次 0352 同号 L1 只读复核 PASS-WITH-NOTES（复核产物 `l1-0352-review.md`，sha256 `db883d1f4084ab4d521dff9b408360beaa259572820c73c113696049baf82962`，复核基线 `b682a5d4057c4899d740b5b5bbe6cc9cd1029d52`，阻塞缺陷 0，观察 O-1–O-6 备案），并由批次 0353 完成钉扎 basis 转写与无复核声明登记删除（T-322/T-323 关闭）。剩余唯一不判项为「科目编码取值合理性」——无权威来源，批次 0343/0352 已明文「取值合理性不判」，属范围外；L1 观察 O-3–O-6 为测试覆盖与边界观察，不构成阻塞，留待后续独立批补强。

人类责任方 2027-01-01 裁定 RG-07 关闭（closed）。但因为机制约束，关闭裁定目前无法被正确记录并被机械检查：`spec/GAP_LEDGER_MECHANISM.md` §3.6.6 与 `scripts/check_gap_ledger.py` 的 RG 表校验规定改判不得以 `closed` 收尾，关闭必须走缺口主表的常规关闭依据（外部复核路径＋sha256＋基线）；而缺口主表没有承接 RG-07 的条目，且 `GAP_LEDGER.md` 已按 ADR-0028 冻结（「新增缺口条目一律走 ADR」）。

## 决定

作为**仅适用于 RG-07 的一次性例外**（不改 RG 表校验规则、不改变 ADR-0028 冻结口径）：在 `GAP_LEDGER.md` 缺口主表新增一条 `closed` 记录 `G-031` 承接 RG-07 关闭，其关闭依据按 §3.6.6 写外部复核引用（`l1-0352-review.md`、sha256 `db883d1f4084ab4d521dff9b408360beaa259572820c73c113696049baf82962`、基线 `b682a5d4057c4899d740b5b5bbe6cc9cd1029d52`、caveat「科目编码取值合理性明文不判（无权威来源，范围外）；O-3–O-6 观察项备案（非阻塞，后续独立批补强）」）；同时在 RG 节追加批次 0355 追记，说明 RG-07 已由人类责任方裁定关闭并由 G-031 承接，RG 表状态按机制保持 `open`、不在「关联」列填 G 编号，RG-08（G-030）与本表其余 RG 不动。

## 考虑过的替代方案

1. **只在 `adr/` 新建 ADR 记录关闭裁定，不改冻结台账**：拒绝——台账 RG-07 仍显示 `open`，关闭没有可被 `check_gap_ledger.py` 校验的外部复核依据字段，审计链不完整。
2. **修改 `check_gap_ledger.py` 与机制文档，允许 RG 行以 `closed` 收尾**：拒绝——需改检查器、自测与机制文档，影响面过大，且与 §3.6.6「关闭走缺口主表关闭依据」的设计相冲突。
3. **暂缓关闭、先补 O-3–O-6 测试覆盖再关闭**：拒绝——O-3–O-6 为非阻塞观察，WBS 判据本身已经独立重放与探针核验通过；可机械判判据已补齐并经非同源复核，剩余仅明文不判项，继续挂账不符合「不允许无限挂账」的口径；测试补强若触及受钉脚本还须另走 §3.5.3 登记、同号 L1 复核与 basis 转写，按独立批次推进，不阻塞本次关闭。

## 结果

### 正面

- RG-07 的关闭有可机械校验的外部复核关闭依据（G-031），审计链完整；`check_gap_ledger.py` 仍可通过（closed 条目不要求被核查矩阵锚定），RG 表规则未被削弱，RG-08（G-030）不受影响。

### 负面

- 主表新增一条非「规则文本↔判定列」来源的记录（成因按 `implementation-defect` 就近归类：批次 0095/0343 未完成 WBS 工件 schema 与跨工件交叉对账，批次 0352 补齐）；O-3–O-6 测试覆盖与边界观察留待后续独立批补强；其它 RG 的关闭不得照抄本例外，仍须另开 ADR 裁定。

### 需要跟进的事项

- T-324：执行批（0355）——`GAP_LEDGER.md` 主表新增 G-031（closed，外部复核依据）并在 RG 节追加追记；`knowledge/glossary-usage.json` 由 `check_glossary_usage.py --write` 重生成；`TODO.md` 将 T-324 置 `done`。
- O-3–O-6（测试覆盖与边界观察）后续独立批补强；若触及 `scripts/test_pm_runtime.py` 等受钉对象，须另按 §3.5.3 登记并走同号 L1 复核与 basis 转写，不影响本次关闭成立。
