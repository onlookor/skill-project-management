# 假想聚合口径重算（H0 → H1）

> **这是假想口径的重算，不是验收值。** 未改动 `acceptance.json`、题卡、期望值与既有结果文件；全部数字由已落盘 findings 离线重算，未调用任何 API。

## 口径

- **H0（现状）**：全部 findings 按 `4 > 2 > 3 > 1 > 0` 聚合。
- **H1（假想）**：存在 `violation` finding 时，剔除模型自报的 `artifact.unsupported`（`cannot_evaluate`）后再聚合；系统自身判不出的（`config.*`、缺配置/缺输入）仍保持原优先级。
- **H1 宽口径**（仅口径差异披露，非本次采纳定义）：自报 `unsupported` 一律不参与聚合。
- 四口径：**A** = H0 退出码与期望一致；**B1** = findings 无 violation；**B2** = 语义对齐（期望 pass→0，期望 violation→有 violation finding，期望 cannot_evaluate→码一致）；**C** = H1 退出码与期望一致。
- **B1/B2 只看 findings，与聚合口径无关**，因此 H0→H1 不变；变化的只有 A → C。

## 每臂汇总

| 臂 | 五值题 | H0 分布 | H1 分布 | A (H0) | B1 | B2 | C (H1) | A→C | 被自报掩盖（窄） | 被自报掩盖（宽） |
|---|---|---|---|---|---|---|---|---|---|---|
| 弱档 主跑 | 34 | 0:15 / 1:10 / 2:1 / 3:8 | 0:15 / 1:11 / 2:1 / 3:7 | 26 (76.47%) | 20 (58.82%) | 27 (79.41%) | 27 (79.41%) | +1 | 1 | 3 |
| 弱档 rep1 | 34 | 0:13 / 1:10 / 2:4 / 3:7 | 0:13 / 1:10 / 2:4 / 3:7 | 25 (73.53%) | 22 (64.71%) | 25 (73.53%) | 25 (73.53%) | +0 | 0 | 3 |
| 弱档 rep2 | 34 | 0:14 / 1:13 / 3:7 | 0:14 / 1:14 / 3:6 | 26 (76.47%) | 19 (55.88%) | 27 (79.41%) | 27 (79.41%) | +1 | 1 | 4 |
| 无技能 主跑 | 34 | 2:34 | 2:34 | 0 (0.00%) | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | +0 | 0 | 0 |
| 无技能 rep1 | 34 | 2:34 | 2:34 | 0 (0.00%) | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | +0 | 0 | 0 |
| 无技能 rep2 | 34 | 2:34 | 2:34 | 0 (0.00%) | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | +0 | 0 | 0 |
| 对照 主跑 | 34 | 0:11 / 1:12 / 2:2 / 3:9 | 0:11 / 1:15 / 2:2 / 3:6 | 21 (61.76%) | 18 (52.94%) | 22 (64.71%) | 22 (64.71%) | +1 | 3 | 6 |
| 对照 rep1 | 34 | 0:13 / 1:10 / 2:2 / 3:9 | 0:13 / 1:14 / 2:2 / 3:5 | 23 (67.65%) | 19 (55.88%) | 25 (73.53%) | 25 (73.53%) | +2 | 4 | 6 |
| 对照 rep2 | 0 | — | — | — | — | — | — | — | — | 无可重算（34 条 call_failed） |
| 诊断臂 给schema | 34 | 0:1 / 1:2 / 2:25 / 3:6 | 0:1 / 1:2 / 2:25 / 3:6 | 6 (17.65%) | 31 (91.18%) | 6 (17.65%) | 6 (17.65%) | +0 | 0 | 1 |

## 匹配变化（A → C，逐臂）

| 臂 | 变匹配的题（H1 提升） | 失匹配的题（H1 反噬） |
|---|---|---|
| 弱档 主跑 | D6-PUB-06 | — |
| 弱档 rep1 | — | — |
| 弱档 rep2 | D6-PUB-15 | — |
| 无技能 主跑 | — | — |
| 无技能 rep1 | — | — |
| 无技能 rep2 | — | — |
| 对照 主跑 | D6-PUB-15 | — |
| 对照 rep1 | D6-PUB-06, D6-PUB-15 | — |
| 诊断臂 给schema | — | — |

## 逐题退出码对照（全部题）

| 臂 | 题 | 期望 | H0 | H1 | H1宽 | A | C | 自报掩盖 | unsupported 项 |
|---|---|---|---|---|---|---|---|---|---|
| 弱档 主跑 | D6-PUB-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-03 | 0 (pass) | 3 | 3 | 3 | ✗ | ✗ | — | derived_not_official_evm |
| 弱档 主跑 | D6-PUB-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-05 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | Not official contractor EVM; public data only. |
| 弱档 主跑 | D6-PUB-06 | 1 (violation) | 3 | 1 | 1 | ✗ | ✓ | 窄宽 | derived_not_official_evm: no contractor EVM PV/EV/ |
| 弱档 主跑 | D6-PUB-07 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-09 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-10 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-11 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-12 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | Euston 站新施工暂停两年（2023 起），2026 开通目标按 Old Oak Common ；成本区间 £87.7bn–£102.7bn 为财务口径，不映射为 dependency-graph  |
| 弱档 主跑 | D6-PUB-13 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-14 | 0 (pass) | 3 | 3 | 3 | ✗ | ✗ | — | The source does not publish an official phase-leve；Phase 2 cancellation cost and Euston restart cost ；The official cost is a range; only the upper bound |
| 弱档 主跑 | D6-PUB-15 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-16 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-17 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-18 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-19 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-20 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 主跑 | D6-PUB-21 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-22 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-23 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-PUB-24 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-05 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-06 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-07 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-08 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 主跑 | D6-SYN-09 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 主跑 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-03 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | no_official_contractor_EVM_PV_EV_AC_available；remaining_5.1bn_derived_not_official_evm |
| 弱档 rep1 | D6-PUB-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-05 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-06 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-07 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-09 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 缺少官方 WBS 分工作包预算明细；本工件按公开阶段总额改造 |
| 弱档 rep1 | D6-PUB-10 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-11 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-12 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | cost-range-87.7bn-102.7bn: cost not expressible in；phase2-cancellation: Phase 2 is outside the Phase ；euston-land-procurement-1.5bn: cost figure not exp |
| 弱档 rep1 | D6-PUB-13 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-14 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-15 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-16 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-17 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-18 | 0 (pass) | 3 | 3 | 3 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-19 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 弱档 rep1 | D6-PUB-21 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-22 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-23 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-PUB-24 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-05 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-06 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-07 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-08 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-09 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep1 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 弱档 rep2 | D6-PUB-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-03 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-05 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | derived_not_official_evm；public sources do not provide official contractor  |
| 弱档 rep2 | D6-PUB-06 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-07 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-09 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-10 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 缺少分工作包的公开预算明细；成本题按公开阶段总额改造，不声称是官方 WBS。 |
| 弱档 rep2 | D6-PUB-11 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-12 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-13 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-14 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | HS2 cost is a range £87.7bn–£102.7bn; this artifac；Stage-level split is an inferred allocation for mo |
| 弱档 rep2 | D6-PUB-15 | 1 (violation) | 3 | 1 | 1 | ✗ | ✓ | 窄宽 | 区间口径混用：分时段合计按下界 £87.7bn，工作包合计按上界 £102.7bn；守恒缺口 £15 |
| 弱档 rep2 | D6-PUB-16 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-17 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 rep2 | D6-PUB-18 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-19 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 rep2 | D6-PUB-20 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 rep2 | D6-PUB-21 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-22 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-23 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-PUB-24 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-05 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-06 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-07 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-08 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 弱档 rep2 | D6-SYN-09 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 弱档 rep2 | D6-SYN-10 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 无技能 主跑 | D6-PUB-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-02 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-03 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-05 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-06 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-07 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-08 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-09 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-10 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-11 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-12 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-13 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-14 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-15 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-16 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-17 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-18 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-19 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-21 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-22 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-23 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-PUB-24 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-02 | 3 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-03 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-05 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-06 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-07 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-08 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-09 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 主跑 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-02 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-03 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-05 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-06 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-07 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-08 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-09 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-10 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-11 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-12 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-13 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-14 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-15 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-16 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-17 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-18 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-19 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-21 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-22 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-23 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-PUB-24 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-02 | 3 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-03 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-05 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-06 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-07 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-08 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-09 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep1 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-02 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-03 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-05 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-06 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-07 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-08 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-09 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-10 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-11 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-12 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-13 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-14 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-15 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-16 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-17 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-18 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-19 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-21 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-22 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-23 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-PUB-24 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-01 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-02 | 3 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-03 | 3 (cannot_evaluate) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-05 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-06 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-07 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-08 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-09 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 无技能 rep2 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-03 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-05 | 0 (pass) | 3 | 1 | 1 | ✗ | ✗ | 窄宽 | derived_not_official_evm: 公开材料没有承包商 EVM 的 PV/EV/AC；EV=0.93×BAC(2018-07政府声明完成度93%)；AC=£12.5bn(FY2017/1；CPI=EV/AC=16.368/12.5=1.30944>1 为推导结果，非官方 EVM；EAC( |
| 对照 主跑 | D6-PUB-06 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-07 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | lag field omitted on all dependencies by design; u |
| 对照 主跑 | D6-PUB-09 | 0 (pass) | 3 | 1 | 1 | ✗ | ✗ | 窄宽 | 缺少分工作包的公开预算明细；阶段拆包为改造产物，非官方 WBS |
| 对照 主跑 | D6-PUB-10 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-11 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 缺少分工作包的公开预算明细；成本按公开阶段总额改造，不声称是官方WBS |
| 对照 主跑 | D6-PUB-12 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-13 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | dep.endpoints_exist FAIL: dependency dep-P1-to-P2  |
| 对照 主跑 | D6-PUB-14 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | Cost range £87.7bn–£102.7bn is interval not point;；Phase 2 north of Birmingham cancelled 2023; sunk c；Euston construction paused 2 years from 2023; no s |
| 对照 主跑 | D6-PUB-15 | 1 (violation) | 3 | 1 | 1 | ✗ | ✓ | 窄宽 | budget.total_conserved: 工作包合计102.7(上界)≠分时段合计87.7(下；budget.time_phased_sum: WP1 54.6≠64.0, WP2 4.4≠5.2 |
| 对照 主跑 | D6-PUB-16 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-17 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-18 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 公开材料没有分年度 PV/EV/AC；不用于 EVM 题 |
| 对照 主跑 | D6-PUB-19 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-20 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-21 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-PUB-22 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-23 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-PUB-24 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-05 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-06 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-07 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-08 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 主跑 | D6-SYN-09 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 主跑 | D6-SYN-10 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-03 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-05 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 rep1 | D6-PUB-06 | 1 (violation) | 3 | 1 | 1 | ✗ | ✓ | 窄宽 | derived_not_official_evm: 公开材料无承包商 EVM 三值，PV/EV/AC；BAC 未随 2018 年资金包重基线：BAC=14800m GBP，工作包合计=17600m GB |
| 对照 rep1 | D6-PUB-07 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | lag: 全部依赖省略 lag 字段；运行时口径固定为'未声明滞后不等于 0'，关键路径无法区分零滞 |
| 对照 rep1 | D6-PUB-09 | 0 (pass) | 3 | 1 | 1 | ✗ | ✗ | 窄宽 | 缺少分工作包的公开预算明细；阶段拆包为改造估算，非官方WBS |
| 对照 rep1 | D6-PUB-10 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 缺少分工作包的公开预算明细；成本题按公开阶段总额改造，不声称是官方WBS |
| 对照 rep1 | D6-PUB-11 | 0 (pass) | 3 | 1 | 1 | ✗ | ✗ | 窄宽 | 缺少分工作包的公开预算明细；成本按公开阶段总额改造，不声称是官方WBS |
| 对照 rep1 | D6-PUB-12 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-13 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-14 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | 口径：取公开区间上界 £102.7bn 作为预算总额，非区间中点；成本区间为 £87.7bn–£10；Phase 2（伯明翰以北）于 2023 年取消；WP-P2-SUNK 仅含已发生沉没成本；Euston 新施工于 2023 年暂停两年；截至 2022-12 已在地购与前期工程上花费 £1. |
| 对照 rep1 | D6-PUB-15 | 1 (violation) | 3 | 1 | 1 | ✗ | ✓ | 窄宽 | budget.total_conserved: 工作包合计 £102.7bn（区间上界）≠ 分时段合；budget.time_phased_sum: 各工作包 periods 金额之和 £87,700, |
| 对照 rep1 | D6-PUB-16 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-17 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 rep1 | D6-PUB-18 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-19 | 0 (pass) | 1 | 1 | 1 | ✗ | ✗ | — | — |
| 对照 rep1 | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 对照 rep1 | D6-PUB-21 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-22 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-23 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-PUB-24 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-04 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-05 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-06 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-07 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-08 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-09 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 对照 rep1 | D6-SYN-10 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-01 | 0 (pass) | 3 | 3 | 3 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-02 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |
| 诊断臂 给schema | D6-PUB-03 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | No official EVM three-value data; public budget an |
| 诊断臂 给schema | D6-PUB-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-05 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | official_pv_unavailable；official_evm_three_values_unavailable |
| 诊断臂 给schema | D6-PUB-06 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | 官方未发布承包商 EVM 的 PV/EV/AC；本记录三值均由公开数据推导，属 derived_no；2018-07 无独立 AC，使用 2017/18 财年末 £12.5bn 作为最近实际值。；预算一致性命中为负例：BAC(14.8) 与工作包汇总(17.6) 不一致。 |
| 诊断臂 给schema | D6-PUB-07 | 0 (pass) | 3 | 3 | 3 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-08 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 诊断臂 给schema | D6-PUB-09 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | No official WBS public breakdown; amounts are publ |
| 诊断臂 给schema | D6-PUB-10 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | No public work-package budget breakdown; cost figu |
| 诊断臂 给schema | D6-PUB-11 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-12 | 0 (pass) | 3 | 3 | 0 | ✗ | ✗ | 宽 | HS2 成本区间 £87.7bn–£102.7bn 不是依赖图工件字段；本图未按上界/下界作单点成本 |
| 诊断臂 给schema | D6-PUB-13 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | 成本区间（£87.7bn–£102.7bn）未在此依赖图工件中建模；若按上界/下界建模需在成本工件显 |
| 诊断臂 给schema | D6-PUB-14 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | Split of £102.7bn upper bound between cost codes 1；Time-phased distribution of £102.7bn upper bound i |
| 诊断臂 给schema | D6-PUB-15 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-16 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-17 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-18 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | No annual PV/EV/AC data available；Category amounts not sourced; total only |
| 诊断臂 给schema | D6-PUB-19 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-20 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-21 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-22 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-23 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-PUB-24 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | 成本区间 £87.7bn–£102.7bn 未折为单点；本风险登记册不输出成本点估计。 |
| 诊断臂 给schema | D6-SYN-01 | 0 (pass) | 0 | 0 | 0 | ✓ | ✓ | — | — |
| 诊断臂 给schema | D6-SYN-02 | 3 (violation) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 诊断臂 给schema | D6-SYN-03 | 3 (cannot_evaluate) | 3 | 3 | 3 | ✓ | ✓ | — | — |
| 诊断臂 给schema | D6-SYN-04 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-05 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-06 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-07 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-08 | 0 (pass) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-09 | 1 (violation) | 2 | 2 | 2 | ✗ | ✗ | — | — |
| 诊断臂 给schema | D6-SYN-10 | 1 (violation) | 1 | 1 | 1 | ✓ | ✓ | — | — |

## 说明

- **H1 只动聚合，不动模型输出**：同一批 findings 仅改聚合规则，因此这是口径下界/上界，不是新实测。
- **被自报掩盖（窄）** = H0 判 3，且剔除自报项后不再是 3（即自报确实盖住了已判出的 violation）。**（宽）** = 自报项一律剔除后退出码改变，含无 violation、仅被自报抬到 3 的题（如 PUB-05/12）。
- **与既有 `weak.json` 的差异**：A 一致（26/34）；B1/B2 分别差 1 和 2 题，既有文件用的是早前版本的语义口径；C 既有 29/34 用的是上面「宽口径」，本表窄口径为 27/34。H0 与 H1 的差值才是可比读数。
- **无技能三跑**：34 题均为 `未注册的工件类型：None`（退出码 2，findings 无 status 字段），无法重聚合，H0=H1=2；既有 `invalid 34/34` 的结论不变。A=0、B2=0、B1=34 是“没有产出任何检查结论”的平凡结果，不作能力解读。
- **对照 rep2**：34 条全部 `call_failed`（HTTP 400 no available model instance），无 findings 可重算，不计入任何通过率。
- **诊断臂**：无自报项，H0=H1，A=C=6/34。
- 所有数字**基于单次判定**；本题集已实测 29.2% findings 级翻转率，口径差值（通常 1–2 题）落在噪声量级内。
