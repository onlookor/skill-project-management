# ADR-0038: M6 方法声明出口改为「2 落盘 + 2 暂缓」

- **状态**：accepted
- **裁定**：2026-12-13，人类责任方；裁定原文「批准0038」。
- **日期**：2026-12-13
- **决策者**：人类责任方（2026-12-13 授权 PM 裁定「M6 方法条目和版本载体的范围」；本 ADR 对应的裁定原文见 `CHANGELOG.md` 批次 0211，待人类责任方批准后生效）
- **serves_charter**：不修改任何承诺；服务于 C1（小模型可用）与 C6（知识可检索、规则可检查）——声明编写聚焦有运行时路径的方法，不产出无消费方的逐条论证
- **grounding_refs**：无（治理自身的决策，不引入来源断言）
- **affected_files**：`spec/COMPILATION_METHODS.md`（CM-SKILL-CARD、CM-HUMAN-CHECK、CM-PACT、CM-NEURO-SYMB 四个 candidate 的 `spec` 字段）；`TODO.md`（T-060/T-061 说明追加，T-062/T-063 标 `dropped`）；`ROADMAP.md` M6 出口 4 的改写在本 ADR `accepted` 后另批执行，本批不动

## 背景

M6 出口 4 要求四个方法声明文件（`spec/methods/skill-card.md`、`human-checklist.md`、`pact-rules.md`、`neuro-symbolic.md`），每份须按 `spec/COMPILATION_META.md` 第 4 条格式逐条论证 P1–P6。但四个 candidate 方法的运行时现状不同：

- CM-SKILL-CARD 面向「AI 执行活动规程」场景，CM-HUMAN-CHECK 面向规则组 F、G 中需要人类判断的检查项——两者都有明确的消费场景，声明写出来即有读者。
- CM-PACT 依赖 PACT 运行时，而本技能按 `AGENTS.md` 第 7 条「无 PACT 时，技能自身完备」设计，当前部署没有 PACT 运行时；为它逐条论证 P1–P6，产出的是一份没有执行载体的声明。
- CM-NEURO-SYMB 自登记起（`TODO.md` T-063）就声明 v0.1 不评估启用，`spec/COMPILATION_METHODS.md` 的候选理由明言它只是「未来方法形态的占位」。

`adr/0035-ontology-dormant.md`（accepted）已确立同逻辑先例：运行期尚无消费者的资产不计为运行期收益，不进入发布门槛，但保留复活开关、休眠不等于废弃。把同一逻辑用于方法声明，结论是：为无部署路径的方法编写完整声明，属于无消费方产出，且会使 M6 出口指向没有读者的文件而不是可验收的能力。

## 决定

M6 出口 4 修订为「2 落盘 + 2 暂缓」：CM-SKILL-CARD 与 CM-HUMAN-CHECK 的声明文件落盘（各逐条论证 P1–P6）；CM-PACT 与 CM-NEURO-SYMB 暂缓登记（`spec/COMPILATION_METHODS.md` 的 `spec` 字段标暂缓），暂缓方法的候选资格保留，对应运行时出现（PACT 部署）或启用评估重启（神经符号）后另启声明编写。

## 考虑过的替代方案

- **维持四份声明全部落盘**：拒绝理由——CM-PACT 无运行时、CM-NEURO-SYMB 不评估启用，两份声明的 P1–P6 论证没有消费方；出口条件会指向无读者的产出（同 `adr/0035` 拒绝「计入 v0.9.0 门槛」的理由）。
- **将 CM-PACT、CM-NEURO-SYMB 标 `retired` 或删除登记**：拒绝理由——暂缓不等于废弃（同 `adr/0035` 的状态语义边界）；两者的可映射项分析（CM-PACT）与占位价值（CM-NEURO-SYMB）仍然成立，删除后重建成本高于保留候选资格。

## 结果

### 正面

- 声明文件编写工作量减半，M6 出口 4 指向有消费场景的两份声明。
- T-071/T-072 一致性检查的对象相应为 3 份落盘声明（含既有 `spec/methods/deterministic-checker.md`），检查规格不必为无运行时的方法虚构判据。
- 暂缓登记沿用 `adr/0035` 的「休眠不删」边界：候选资格与注册表登记保留，重启条件明确。

### 负面

- `ROADMAP.md` M6 出口 4 的原文与本决定在 `accepted` 前存在口径差，须待批准后另批改写；期间不得据本 ADR 宣称出口 4 已修订生效。
- 暂缓是终态还是中间态由运行时条件决定，注册表须如实保持 `candidate` 状态，不得把暂缓表述为淘汰。

### 需要跟进的事项

1. `T-060`、`T-061`：落盘路径已确认（`spec/methods/skill-card.md`、`spec/methods/human-checklist.md`），声明文件编写另轮执行，状态保持 `open`。
2. `T-062`、`T-063`：标 `dropped`，理由为暂缓登记依本 ADR；运行时条件出现后按「决定」节另启（届时新登记工作项，不复用已 dropped 编号）。
3. `ROADMAP.md` M6 出口 4 改写：待本 ADR `accepted` 后另批执行。
4. `T-071`、`T-072`：一致性检查项建立时按 3 份落盘声明的口径设计（本 ADR 不改其状态）。