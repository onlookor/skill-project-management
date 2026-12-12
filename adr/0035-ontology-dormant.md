# ADR-0035: 自建本体休眠不删

- **状态**：accepted
- **裁定**：2026-12-12，人类责任方（裁定原文：「批准 0035」）
- **日期**：2026-12-12
- **决策者**：人类责任方（本体休眠方向已按 `ROADMAP.md` D6 说明 7.6 与 `TODO.md` T-152 落档；本 ADR 自身待人类责任方核定）
- **serves_charter**：不修改任何承诺；服务于 C1（小模型可用）与 C6（知识可检索、规则可检查）——休眠期间本体不计入运行期收益，也不得作为 `grounding_ref`
- **grounding_refs**：无（治理自身的决策，不引入来源断言）
- **affected_files**：无。本 ADR 只补决策记录：`STATE.md`、`ROADMAP.md` M3 节、`TODO.md` T-138/T-139 的既有标注一律不改。

## 背景

309 条定义 / 92 类 / 24 条 SHACL 在**运行期尚无消费者**：门禁 5 条中只有 `check_no_raw_material.py` 读取 `ontology/`，且只做形态禁令（O 区文件范围与 `RM-ONTO-HEADER`/`LITERAL`/`COMMENT`/`PAGESEQ`/`PROVENANCE`），不消费本体语义；`validation/CHECKLIST.md` 对 `ontology` 的引用计数为 0。语义消费面只有两处：维护期脚本 `validate_ontology.py` 与 `check_dependency_pins.py`（均不在门禁），以及 M3/M4 试点的 ID 空间（`spec/pilot/` 内 87 处 `pm:` 引用、33 个唯一 IRI）。`STATE.md:31`、`:41` 已标 `dormant`，`ROADMAP.md` M3 节已标「已裁定休眠」，但缺决策 ADR。

本节措辞更正自「运行期零消费」，依据三点实测：① `spec/D6_REBASELINE_PROPOSAL.md` 的静态引用计数使用了不存在的 `pmbok8:` 前缀，而本体前缀为 `pm:`（`https://example.org/pm#`），该计数为假阴性；② `spec/pilot/` 的 `pm:` 引用在 `ontology/` 之外无前缀声明、无可解析校验，属悬空引用（`TODO.md` T-236）；前缀取值已于批次 0195 冻结并写入 ontology/README.md，见 T-236；对外可解析能力挂起于 T-239。③ 设计过的反向绑定 `pm:implementsRule` 与 `pm:anchoredEntry` 零实现（`TODO.md` T-237）。因此本 ADR 的休眠依据是「运行期尚无消费者 + 绑定未建立」，不是「资产无消费价值」。

因为没有决策记录，休眠期间本体能否计入运行期收益、能否作为 `grounding_ref`、M3 出口是否进入 `v0.9.0` 门槛都无从判定；`dormant` 也缺少「休眠不等于废弃」的状态语义边界。

## 决定

本体休眠不删：保留 `scripts/validate_ontology.py` 与 `ontology/fixtures/` 作为可重新接上的开关；休眠期间不计为运行期收益、不得作为 `grounding_ref`；M3 出口不进入 `v0.9.0` 门槛。

**复活条件**（逐字照 `TODO.md` T-152）：D6 验收后若仍需以本体作知识来源，重开 M3 并先做粒度重估。

## 考虑过的替代方案

- **删除本体**：拒绝理由——已投入资产，且 `validate_ontology.py` + fixtures 提供低成本复活开关，删除后重建成本远高于保留。
- **维持 `active` 并计入 `v0.9.0` 门槛**：拒绝理由——运行期尚无消费者，计入会使发布判据虚高——判据会指向一个没有消费者的资产，而不是指向可验收的能力。

## 结果

### 正面

- 休眠口径可判：不计为运行期收益、不得作为 `grounding_ref`、M3 出口不进入 `v0.9.0` 门槛。
- 复活开关保留（`scripts/validate_ontology.py` 与 `ontology/fixtures/`），复活条件逐字取自 `TODO.md` T-152。

### 负面

- 本体与规则层之间暂时失去双向校验。
- 状态语义边界：**休眠不等于废弃**——`dormant` 表示当前不消费、不计收益，但资产与开关保留，复活条件满足即可重开；不得据此宣称本体已作废或已被替代。

### 需要跟进的事项

1. `T-152`：本 ADR 状态为 `proposed`，待人类责任方核定正文后另批迁移状态，届时关闭 `T-152`。
2. `T-148`：D6 需求重审，是复活条件的前置；本 ADR 不改其状态。
3. `T-138`、`T-139`：既有标注一律不改，仅当 M3 复活时执行。
