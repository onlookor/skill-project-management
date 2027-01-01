# 运行期工件契约说明（非权威）

**性质**：本文件解释 `runtime/artifacts/*.schema.json` 的边界，不替代 schema 本身的机械约束，也不构成任何认可依据。schema 是受钉扎的判据来源；本文件不改变任何检查行为。

## deviation-report（CAP-16 偏差阈值）

- 分档维度由 CFG-01 决定：要求 `cost_account` 时 `data.work_packages` 必须非空；要求 `wbs_node` 时条目必须带 `wbs_ref`。
- 偏差值由工件给出的 `pv`/`ev`/`ac` 按 CFG-03.metric 复算，本契约不接受工件自报的偏差值。
- 档位标签必须是 CFG-02.labels 的成员，且必须等于 CFG-03.boundaries 的映射结果；边界位移或标签集变化都会改变判定。
- 绑定检查：`deviation.thresholds_configured`、`deviation.dimensions`、`deviation.custom_metric`、`deviation.band_consistent`。

## risk-register 的 `band` 标签（doc-only，不参与判定）

- `risk-register.schema.json` 不定义 `band`/`band_order` 字段；分档判定只使用 CFG-14.bands 检查初始评分是否落在某个连续区间，**不比对标签**。
- 若生产者或展示层自行附加 `band` 标签，该标签**仅展示、不参与判定**；本契约不要求、不校验，也不据该标签给出任何通过结论。
- 后果（谁能据此伪造什么）：
  - 生产者可任意填写或省略 `band` 标签而仍通过 `risk.band_consistent`；因此不能用标签证明分档口径正确。
  - 展示层可把高风险标成任何名称，检查器不会发现；只读标签的审计方会得到与现实分档不一致的叙述。
  - CFG-14.bands 的标签改动不可验证：改标签不改变任何检查结论，故无法据标签审计配置变更。
  - 可机械验证的只有刻度尺寸（`risk.scale_in_range`，取值 4–5 可观测）与评分是否落入连续分档；标签正确性必须由人工签收或非同源复核承接。

### 期限与工期上限

依赖图的 `activities[].duration_days` 与 `activities[].due_day` 只由契约规定形状（整数、单位天、`due_day` 从项目开始日计），**契约不设上限**；上限是项目参数，取 `CFG-17 duration_limit_days`（推荐 36500 天，无 schema 默认值）。超限判违规（退出码 1，报实际值与阈值）；`CFG-17` 缺失判 `cannot_evaluate`（退出码 3）。依据：`spec/PREDICATION_RULINGS.md` §3（R2 / G-024）。

## wbs（CAP-19 / RG-07）

- `data.nodes[]` 为单根节点树：`id`、`parent_ref`（根为 `null`）、`budget`；叶子节点声明 `account_code`，非叶子节点不得声明 `account_code`。
- 绑定检查：`wbs.structure`（id 唯一、父节点存在、单根、无环且全部可达）、`wbs.account_mapping`（叶子科目均登记于 CFG-15）、`wbs.children_conserved`（非叶子节点预算＝直接子节点预算之和）。
- 交叉对账：当同一工序槽位提供 `wbs` 与 `cost-budget` 工件时，`budget.wbs_reconciliation` 追加校验——工作包须挂在已定义的叶子节点，叶子声明预算＝该节点工作包合计，叶子声明科目＝工作包科目，根预算＝工作包总额，且 WBS 叶子预算按 CFG-15 上卷的科目合计与工作包科目上卷一致；缺 `cost-budget` 工件时保持预算工件原先的单一科目归属判定，缺 CFG-15 时交叉对账判 `cannot_evaluate`。

### 契约严格度（CFG-19）

`dependency-graph` 的 `data.wbs_node_ids` 与 `dependencies[].lag` 在契约里**保持可选**，必填性由项目配置 `CFG-19 artifact_strictness` 决定：`strict`（缺失等价此档）下缺任一字段即入口拒绝（退出码 2，finding `artifact.strict_required` 列出全部缺失路径）；`lenient` 下不拒绝，由 `dep.wbs_mapping` / `schedule.critical_path` 判 `cannot_evaluate`（3）。依据：`spec/PREDICATION_RULINGS.md` §5、§7（R4 / G-029）。

## `limitations` 与 `unsupported` 的分工

- **`unsupported`**（8 个工件 schema 共有）：技能能力未覆盖、无法机械判定的项。模型自报后产生 `artifact.unsupported` finding（`cannot_evaluate`），按既有优先级参与聚合。
- **`limitations`**（8 个工件 schema 共有，可选数组）：数据与素材局限的显式披露。**不改判定、不产生 finding、不参与聚合**；填写与否不改变任何退出码。
- **H1 聚合窄改（D6-v4 裁定 r143）**：存在 `violation` finding 时，模型自报的 `artifact.unsupported` 不参与聚合（被排除的 finding 仍保留在输出 `findings` 中，带 `aggregation: excluded_violation_present` 留痕）。H1 **仅覆盖 `artifact.unsupported` 一条**；`config.*` 与缺配置/缺输入/缺人签产生的 `cannot_evaluate` 维持原优先级 `4 > 2 > 3 > 1 > 0`，`PRECEDENCE` 常量本身不改。
- 本节解释语义，不替代 schema 与检查器。
