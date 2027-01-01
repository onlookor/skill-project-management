# ADR-0062: G-F2#2 判定类型改判为 proxy（T-189 名实裁定）

- **状态**：accepted
- **日期**：2027-01-01
- **决策者**：人类责任方
- **裁定**：2027-01-01 人类责任方授权 PM 对 T-189 作出裁定：在三个候选方案中选定方案①「改成 `proxy` 并给出代理字段路径」；`G-F2#2` 由 `human` 改判 `proxy`，代理字段为 `assertions[].accountable_confirmation` 与 `actors[].type`，真实问责签收语义仍由人类评审复核。同日另裁定 RG-07 移出第 3 档、归入第 4 档高成本类（本 ADR 不涉及 RG-07 落账）。
- **serves_charter**：不修改承诺；服务于可机械检查与可审计（C6），并保持规则名实一致（C5 的问责语义仍由人类评审保留）
- **grounding_refs**：无（治理自身的判定类型裁定）
- **affected_files**：登记批（0349）为 `adr/0062-g-f2-2-proxy-amendment.md`（新建）、`TODO.md`（T-189 追加裁定追记；追加 T-320）、`CHANGELOG.md`（追加批次 0349）；实施批（0350，本 ADR 采纳后）为 `spec/methods/deterministic-checker.md`（A.2 `G-F2#2` 行改 `proxy` 与代理依据；A 表 `CLOSURE_ACCEPTANCE_LINK` 指纹由 `--write` 重建；A.2 签收行待同号 L1 复核后另批更新）、`spec/PREDICATION_DESIGN.md`（规则 6 与 §6 `G-F2#2` 处置）、`spec/PREDICATION_PLAN.md`（§2.2 追加 T-189/ADR-0062 更正）、`spec/methods/human-checklist.md`（§1/§3/§4 表述）、`spec/methods/skill-card.md`（不可映射项与人类判定说明）、`spec/COMPILATION_METHODS.md`（CM-SKILL-CARD unmappable 表述）、`scripts/check_three_table.py`（名义谓词白名单与规则 14 注释）、`scripts/test_check_table_mutations.py`（M15/M20 同步）、`validation/checker-prototype/checker.py`、`validation/pinned/checker.py`（`G-F2#2` 注释同步，逻辑不变）、`TODO.md`（追加复核到期项并更新 T-189/T-320 状态）、`CHANGELOG.md`（追加批次 0350）

## 背景

T-184 P0（批次 0117，A.2 判定登记）把 `G-F2#2` 标为 `human`：当时其契约只把 `accountable_confirmation` 视为布尔，布尔无法代理"问责确认"，机器只记 `pending_human`。批次 0117 之后的原型实现已接受具名字符串引用（HumanActor/LegalEntity 且 `actors[].type` 合法时 `G-F2#2` 可通过；布尔 true、引用缺失或非法类型返回 `cannot_evaluate`/`pending_human`），机器可对 `G-F2#2` 输出 `pass`，与 A.2 的 `human` 登记名实不符（T-184 复核方指出，T-189 挂账）。按 `spec/PREDICATION_DESIGN.md` §2.1，`proxy` 检查的正是规范语义的代理（存在/枚举/状态自报），语义本身仍须人读；`G-F2#2` 机器所核只是具名引用这一代理字段，真实签收是否成立仍由人类评审复核。

## 决定

采纳方案①：`G-F2#2` 在 A.2 的判定类型由 `human` 改判 `proxy`，代理依据为 `assertions[].accountable_confirmation`、`actors[].type`；判定条件改为不带"判据："前缀的同一句判据（存在"已验收"断言时，由具名 Accountable 引用签收；布尔 true 不构成签收）；`reason` 仍为 `pending_human`，verdict 语义与既有样例不变（合法具名引用 pass；缺失/布尔/非法类型 `cannot_evaluate`/`pending_human`）。`scripts/check_three_table.py` 的名义谓词白名单同步把 `G-F2#2` 从 `human` 改为 `proxy`（7 条名义谓词均为 `proxy`）；规则 12 对 `human` 的"判据："校验保留，供未来新增 human 子句使用。改动须经同号 L1 非同源复核并由复核后批次更新 A.2 签收行，不得以本 ADR 代替复核。

## 考虑过的替代方案

1. **方案②：保留 `human`，把机器可判部分拆成独立 `mechanical` 子句，`human` 只留签收确认**：拒绝——需新增子句与 check_id/算子/覆盖条目（41→42 子句口径与多处计数、样例、覆盖表联动），且现有 schema 没有独立于具名引用的人类签收记录字段，`human` 子句将长期只能 `cannot_evaluate`；改动面远大于名实修正。
2. **方案③：维持 `human`，明确机器只出候选结论、签收后才生效**：拒绝——需要新增签收记录字段/流程并把现有"合法具名引用可 pass"改为只能候选，改变既有 verdict 语义与样例期望；超出 T-189 范围，且同样未消除"机器已对命名引用作出可 pass 求值"的名实问题。
3. **不改 A.2、仅改原型为永远 `cannot_evaluate`**：拒绝——直接破坏 A.1 样例既有正例与 69 样例回归口径，且与设计"代理字段可检查"的分层相冲突。

## 结果

### 正面

- `G-F2#2` 的名实一致：A.2 判定类型与实际机器检查范围一致（`proxy` 只核具名引用代理字段）；不改 verdict、reason、severity、样例期望，回归面最小。
- 人类评审义务不被削弱：`spec/methods/human-checklist.md` 仍保留 `CLOSURE_ACCEPTANCE_LINK` 评审点复核签收语义，并明确"代理通过不等于语义签收已核实"。

### 负面

- A.2 内容变动须走同号 L1 非同源复核与签收行基线更新；复核完成前 `check_three_table.py` 会因 A.2 签收未同步报错，实施批须按 3.5.3 以 `--no-verify` 登记复核到期项，不得宣称复核通过或生效。
- A.2 当前没有 `human` 子句；规则 12 仅保留给未来新增 human 子句，当前变异测试须改为用构造的 human 负例验证该规则。

### 需要跟进的事项

- T-320：实施批（0350）——按本 ADR 执行 A.2、设计文档、方法文档、白名单与变异测试同步；提交时以无复核声明登记 A.2 复核到期项。
- 同号 L1 非同源复核：复核 0350 后另批更新 A.2 签收行（基线、日期、新指纹）并关闭 T-320、T-189；T-184 关闭条件随之解除。
