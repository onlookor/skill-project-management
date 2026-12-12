# ADR-0032: 来源落点「悬空 pending」判据与 CONSTITUTION 2.6 条对齐

- **状态**：accepted
- **裁定**：2026-12-12，人类责任方（裁定原文：「0031 与 0032 均 accept」）
- **日期**：2026-12-12
- **决策者**：人类责任方（已就本 ADR 的方向作出裁定；本 ADR 自身待 accept）
- **serves_charter**：服务于 C6（知识可检索、规则可检查）；不修改任何承诺
- **grounding_refs**：无（本 ADR 只对齐治理文件之间的判据文字，不引入来源断言）
- **affected_files**：`ROADMAP.md`（D3 行第三列、发布口径 7.9、M4 出口 2、发布点表 `v0.9.0` 行）、`adr/0032-landing-pending-criterion-alignment.md`（新增）、`CHANGELOG.md`（批次 0191，标 `pending-adr`）、`GLOSSARY.md`（仅第 4 节生成块）、`knowledge/glossary-usage.json`（术语使用位置基线重生成）

人类裁定：2026-12-12，裁定人＝人类责任方（裁定内容：改 `ROADMAP.md` 文字以消除判据冲突，不改落点事实、不改 `SOURCE_LEDGER.md`、不改检查器）。

## 背景

`ROADMAP.md` 的 D3 与 M4 出口 2 把「无悬空 `pending:T-xxx`」写成发布门槛，而 `CONSTITUTION.md` 2.6 条第 3 项把 `pending:<TODO 编号>` 定义为合法出口，`adr/0021` 与 `adr/0006` 也按合法出口处理。两者文字冲突，导致门槛不可判定：实测有 3 条 active 条目合法处于待落点——`SPRINGER-PMBOK-2024` → `T-112`；`NASA-NTRS-20200000301`、`NASA-NTRS-20180001499` → `T-151`。按旧文字，这 3 条会被读成「悬空」，从而把一个合法的治理状态判成 `fail`。

## 决定

把「悬空」显式定义为**缺少四条依据的 `pending`**；合法登记的待落点不算悬空。判据不放松——原四条依据缺一即 `fail`：

1. `TODO.md` 存在未关闭的对应项；
2. 写明解锁条件；
3. 该条未被任何 `grounding_ref` 引用；
4. 每个发布点复审一次并更新复审结论。

`ROADMAP.md` 四处文字按此对齐：D3 行第三列改写为完整判据；发布口径 7.9、M4 出口 2、发布点表 `v0.9.0` 行改为指向 D3 判据，并在 M4 出口 2 明确 `T-106` 只约束 ISO 21502:2020 一类外部来源的长期不可得处置。

## 考虑过的替代方案

- **直接删除「无悬空 `pending:T-xxx`」门槛**：会放松判据，使缺少依据的 `pending` 也能通过；否决。
- **把 3 条合法待落点全部改为真实落点**：`NASA` 两条非任何能力的主源（批次 0190 已核），`SPRINGER-PMBOK-2024` 正文不可得（`blocked-external`）；改落点等于伪造事实；否决。
- **只改 D3 一处，其余三处不动**：三处仍写「无悬空来源落点 / 来源无悬空」，与新判据脱节；否决。

## 结果

### 正面

- 门槛可判定：合法待落点与悬空 `pending` 在文字上可区分。
- 判据未放松：四条依据缺一即 `fail`，与 `CONSTITUTION.md` 2.6 条第 3 项一致。

### 负面

- 判定语义有一处变化：合法登记的待落点由 `fail` 变为 `pass`；其余判定不变。

### 需要跟进的事项

1. 本 ADR 状态 `proposed`，待人类责任方 accept；accept 前批次 0191 在 `CHANGELOG.md` 标 `pending-adr`，不得声称判据已生效。
2. 同类「悬空 pending」措辞仍存在于 `spec/M3_M4_PLAN.md`（第 46、196 行）与 `spec/M3_M4_DECISIONS.md`（第 59 行）；本批不扩改，由人类责任方决定是否另批。
3. `SPRINGER-PMBOK-2024` 的 `pending:T-112` 与两条 NASA 的 `pending:T-151` 仍须在每个发布点复审并更新复审结论。
