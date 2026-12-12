# ADR-0033: 来源换版不新增「已修订」状态

- **状态**：proposed
- **日期**：2026-12-12
- **决策者**：人类责任方（裁定原文见本单 §0 第 1 项）
- **serves_charter**：不修改任何承诺；服务于 C3（来源封闭、可追溯）——来源状态取值保持三值封闭，换版以「新条目 + 旧条目标 `superseded`」表达
- **grounding_refs**：无（治理自身的决策，不引入来源断言）
- **affected_files**：无（不改 `CONSTITUTION.md`）

## 背景

`CONSTITUTION.md` 第 2 条给来源状态只定义了 `active` / `deprecated` / `superseded` 三个取值。`TODO.md` 的 `T-051` 在 M7 登记「评估是否需要在 `CONSTITUTION.md` 第 2 条增加『来源修订』状态」。至今 `SOURCE_LEDGER.md` 中没有任何条目需要「已修订但仍在引用」这一语义：换版事实由「旧条目标 `superseded` 并指向新条目」表达，引用方按条目 ID 迁移即可。

因为不记录本决策，后续执行者遇到来源换版时无法判断该新增状态还是该用 `superseded`，`T-051` 的评估结论也无处可查；同一问题会在每次换版时重新被提出。

## 决定

不新增来源状态；来源换版一律以「新条目 + 旧条目标 `superseded` 并指向新条目」表达，`CONSTITUTION.md` 第 2 条不改。

## 考虑过的替代方案

- **新增 `revision`（已修订）状态**：拒绝理由——会同时扩张 `SOURCE_LEDGER.md` 的状态取值、`check_ledger_landings.py` 的判定口径与 `GLOSSARY.md` 的术语；而「新条目 + `superseded`」已能表达同一事实，第四态换来的是状态机与检查器同步成本，且没有任何条目需要它。

## 结果

### 正面

- 状态取值保持三值封闭，`SOURCE_LEDGER.md`、`check_ledger_landings.py` 与 `GLOSSARY.md` 的状态口径不必同步扩张。
- 「考虑过、不采用」的理由与再评估条件留档，`T-051` 关闭后仍可复核当初为什么不扩。

### 负面

- 若将来出现「同一来源换版后新旧版本需并行引用、且旧版不得标 `superseded`」的情形，本决策不再适用，须重新评估。**再评估条件**：出现该情形且无法用「新条目 + 指向关系」表达时，另开 ADR 重议（本 ADR 不新增 `TODO.md` 编号）。

### 需要跟进的事项

1. `T-051`：本 ADR 状态为 `proposed`，待人类责任方核定正文后另批迁移状态，届时关闭 `T-051`。
