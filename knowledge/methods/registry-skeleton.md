## 方法注册表骨架

**权威关系**：方法条目是知识层内容，不是成文法。它们受 `CONSTITUTION.md` 第 2、3 条约束（来源锚定），但不进入 `GRAMMAR.md`。方法条目的消费者是 `AGENTS.md` 第 6 条工作流的第 4 步（知识查询）。

### 条目格式

```
method = {
  method_id:        // 唯一标识，格式 M-{类别}-{序号}
  method_name:      // 方法名
  category:         // estimation | decomposition | risk | earned_value | procurement | stakeholder | communication | charter | quality | status
  when_to_use:      // 适用场景（条件式）
  steps:            // 步骤列表（每步一句话）
  inputs:           // 所需输入
  outputs:          // 产出
  scale_applicability: // small | medium | large（适用项目规模）
  grounding_ref:    // 指向 SOURCE_LEDGER.md 的条目
  provenance_note:  // 形式化边界
}
```

### 方法条目（22 条，批次 0333 补齐待填充类别）

#### M-EST-01 三点估算（PERT）

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EST-01` |
| `method_name` | 三点估算（PERT：Program Evaluation and Review Technique） |
| `category` | `estimation` |
| `when_to_use` | 任务持续时间或成本存在不确定性，且可获得乐观/最可能/悲观三个估计值时 |
| `steps` | 1. 对每个任务收集乐观值 O、最可能值 M、悲观值 P；2. 计算期望值 E = (O + 4M + P) / 6；3. 计算标准差 σ = (P − O) / 6；4. 汇总期望值与方差；5. 记录估计依据与假设 |
| `inputs` | 任务清单、三个估计值、估计依据（历史数据/专家判断） |
| `outputs` | 期望值、标准差、置信区间 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证；具体公式为通用运筹学方法，本技能不宣称其为 PMBOK 原文） |
| `provenance_note` | PERT 公式为通用运筹学方法；本条目将其作为估算方法登记，不宣称 PMBOK 原文包含该公式。`grounding_ref` 指向 PMBOK 仅用于原则层一致性检查。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-DEC-01 WBS 工作分解

| 字段 | 内容 |
|---|---|
| `method_id` | `M-DEC-01` |
| `method_name` | WBS（Work Breakdown Structure，工作分解结构） |
| `category` | `decomposition` |
| `when_to_use` | 需要把项目范围分解为可管理的工作包时 |
| `steps` | 1. 以 Deliverable 为导向确定第一层分解；2. 逐层分解至工作包（8–80 小时规则为常见准则，非强制）；3. 为每个工作包分配唯一标识；4. 检查 100% 规则（子层之和覆盖父层全部范围）；5. 登记每个工作包的 Accountable 与 Responsible |
| `inputs` | 项目范围陈述、Deliverable 清单 |
| `outputs` | WBS 层级结构、工作包清单 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | WBS 为通用项目管理方法；本条目登记其步骤，不宣称 PMBOK 原文的逐字表述。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-RISK-01 风险登记与评估

| 字段 | 内容 |
|---|---|
| `method_id` | `M-RISK-01` |
| `method_name` | 风险登记与评估（Risk Register and Assessment） |
| `category` | `risk` |
| `when_to_use` | 项目启动时及每个阶段关口 |
| `steps` | 1. 识别风险（来源：项目事实、历史项目、专家判断）；2. 评估概率与影响（定性：高/中/低；定量：若数据可得）；3. 计算风险值 = 概率 × 影响；4. 为每个风险指定应对策略（规避/转移/减轻/接受）；5. 指定风险 owner（Responsible）；6. 登记触发条件与监测指标 |
| `inputs` | 项目背景、历史数据、专家判断 |
| `outputs` | 风险登记册、应对计划、监测指标 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 风险登记为通用项目管理方法；本条目登记其步骤。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-EV-01 挣值分析

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EV-01` |
| `method_name` | 挣值分析（EVA：Earned Value Analysis） |
| `category` | `earned_value` |
| `when_to_use` | 项目执行阶段需要量化进度与成本偏差时 |
| `steps` | 1. 计算 PV（Planned Value，计划价值）；2. 计算 EV（Earned Value，挣值）；3. 计算 AC（Actual Cost，实际成本）；4. 计算 SV = EV − PV（进度偏差）；5. 计算 CV = EV − AC（成本偏差）；6. 计算 SPI = EV / PV（进度绩效指数）；7. 计算 CPI = EV / AC（成本绩效指数）；8. 记录数据来源与计算时点 |
| `inputs` | 工作包计划价值、完成百分比、实际成本 |
| `outputs` | SV、CV、SPI、CPI、预测（EAC、ETC） |
| `scale_applicability` | `medium` / `large`（小项目数据粒度可能不足） |
| `grounding_ref` | `GAO-20-195G`（能力① ② ③ ⑤ 主源）、`AACE-RP-82R-13`（能力④ 主源）、`DOE-G-413.3-10A`（能力⑥ 主源）；`PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 挣值分析为通用项目管理方法；本条目登记其公式与步骤。**主源章节定位（批次 0190，PDF 页码）**：① 指标定义与公式 → `GAO-20-195G` 第 19 章 p282 表 22、p288、p293 表 23，术语表 p476–p477；② 偏差与绩效指数的判定用途 → `GAO-20-195G` 第 19 章 p288–p295、p305、p307 表 25；③ EAC/ETC 三法 → `GAO-20-195G` 第 19 章 p301–p304（单源，不与其他来源混用）；④ EIA-748 准则编号映射 → `AACE-RP-82R-13` §2 p5–p13（准则 1–32 逐条编号表）与 §4–§8 p14、p16、p19、p20；⑤ WBS—成本映射 → `GAO-20-195G` 第 7 章 p90–p91、第 18 章 p259–p261、附录 VI p402；⑥ EVM 数据有效性检查 → `DOE-G-413.3-10A` SECTION IV p34–p43、SECTION III p25–p33、附录 D p61–p62、附录 H p69–p70。**EIA-748 原文未核验（付费），仅核验其公开转述**。**别名映射**：主名固定为 PV/EV/AC；政府文件惯用的 BCWS/BCWP/ACWP 分别为 PV/EV/AC 的别名（`GAO-20-195G` 术语表 p476–p477），同一工件不得出现两套指标名。`NASA-NTRS-20200000301` 与 `NASA-NTRS-20180001499` 的已核章节仅作对照，未作主源，不得作为本条目的 `grounding_ref` |

#### M-PROC-01 采购流程

| 字段 | 内容 |
|---|---|
| `method_id` | `M-PROC-01` |
| `method_name` | 采购流程（Procurement Process） |
| `category` | `procurement` |
| `when_to_use` | 项目需要外部采购商品或服务时 |
| `steps` | 1. 制定采购计划（自制或外购分析）；2. 编制采购文档（SOW、RFQ/RFP）；3. 获取卖方响应；4. 选择卖方（评估标准与权重）；5. 签订合同（关联 G-F3 的 Contract 节点）；6. 管理合同履行（验收、变更、支付）；7. 合同收尾 |
| `inputs` | 项目范围、预算、采购需求 |
| `outputs` | 采购计划、合同、验收记录 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `ISO21502-2020`（采购主题组的领域无关表述） |
| `provenance_note` | ISO 21502:2020 将采购作为项目管理主题之一；本条目登记其步骤，具体步骤的细化程度为技能自身贡献。**待核验 ISO 21502:2020 采购主题组的具体过程要素**（登记于 `TODO.md`）。 |

#### M-CHAR-01 项目章程制定

| 字段 | 内容 |
|---|---|
| `method_id` | `M-CHAR-01` |
| `method_name` | 项目章程制定（Project Charter Development） |
| `category` | `charter` |
| `when_to_use` | 项目进入启动阶段，需要正式授权并对目标、边界与权责建立共识时 |
| `steps` | 1. 收集立项理由与业务目标（Outcome 陈述）；2. 识别高层级范围与关键约束（Constraint）；3. 指定项目问责人（Accountable）与启动授权断言；4. 形成章程文件并与项目关联；5. 提交授权方评审批准并留痕 |
| `inputs` | 立项理由、业务目标、高层级需求、约束清单、授权方意向 |
| `outputs` | 项目章程（关联 Outcome、Constraint、Accountable 与启动授权断言） |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目，`grounding_ref` 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述。支撑关系：章程要素对应 `PROJECT_CHARTER_EXISTENCE`（G-F1）的检查子句（执行阶段 Project 有 ProjectCharter；章程关联 Outcome、Constraint、Accountable、启动授权）。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-QUAL-01 验收与缺陷处置

| 字段 | 内容 |
|---|---|
| `method_id` | `M-QUAL-01` |
| `method_name` | 验收与缺陷处置（Acceptance and Defect Handling） |
| `category` | `quality` |
| `when_to_use` | 交付物完成需要验收判定，或验收发现缺陷需要处置时 |
| `steps` | 1. 对照验收判据逐项核对交付物；2. 形成验收/移交断言并关联 Deliverable；3. 判据为「已验收」时由具名 Accountable 引用签收（布尔 true 不构成签收）；4. 登记缺陷并指定处置路径（返工/让步接收/拒收）；5. 返工后复验并留痕 |
| `inputs` | 交付物、验收判据、缺陷记录 |
| `outputs` | 验收/移交断言、具名签收记录、缺陷处置记录 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目，`grounding_ref` 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述。支撑关系：对应 `CLOSURE_ACCEPTANCE_LINK`（G-F2）的检查子句（每个 Deliverable 有验收/移交断言；「已验收」断言由具名 Accountable 引用签收）。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-STATUS-01 状态报告与偏差升级

| 字段 | 内容 |
|---|---|
| `method_id` | `M-STATUS-01` |
| `method_name` | 状态报告与偏差升级（Status Reporting and Deviation Escalation） |
| `category` | `status` |
| `when_to_use` | 需要按约定周期向干系人报告项目状态，或偏差超出约定阈值需要升级时 |
| `steps` | 1. 按运行配置的采样频率与口径采集实际进度与成本；2. 对照基线计算偏差（阈值与分档来自运行配置，不内置默认值）；3. 为时间承诺关联依据断言，形成可追溯的状态证据；4. 生成状态快照与偏差报告；5. 偏差超阈值时按配置升级至决策角色并留痕 |
| `inputs` | 基线计划、实际进度/成本数据、运行配置（采样频率、偏差阈值与分档） |
| `outputs` | 状态快照、偏差分档报告、升级记录 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目，`grounding_ref` 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述。支撑关系：状态证据对应 `SCHEDULE_EVIDENCE_LINK`（G-F4，时间承诺关联依据断言）；偏差报告与状态快照对应运行期工件契约 `runtime/artifacts/deviation-report.schema.json` 与 `runtime/artifacts/status-snapshot.schema.json`。**待补充更精确的来源锚定**（登记于 `TODO.md`）。 |

#### M-EST-02 类比估算

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EST-02` |
| `method_name` | 类比估算（Analogous Estimating） |
| `category` | `estimation` |
| `when_to_use` | 当缺乏详尽的任务级数据、但存在与当前项目相似的历史项目记录时 |
| `steps` | 1. 选取与当前项目在范围、规模与复杂度上相似的历史项目；2. 对比两者的关键参数并标出差异；3. 以历史实际值结合调整系数得到估算；4. 记录调整依据与假设 |
| `inputs` | 历史项目数据、当前项目关键参数、差异说明 |
| `outputs` | 类比估算值、调整系数、假设记录 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-EST-03 参数估算

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EST-03` |
| `method_name` | 参数估算（Parametric Estimating） |
| `category` | `estimation` |
| `when_to_use` | 当可识别与工作量或成本相关的可量化参数、且有可用的单位费率或统计关系时 |
| `steps` | 1. 确定驱动工作量的可量化参数（如规模、数量、复杂度）；2. 选取并核验单位费率或参数模型；3. 用参数乘以单位费率计算估算值；4. 记录参数来源与模型假设；5. 对结果给出区间说明 |
| `inputs` | 量化参数、历史单位费率或模型、参数依据 |
| `outputs` | 参数估算值、单位费率、假设与区间 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-EST-04 自下而上估算

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EST-04` |
| `method_name` | 自下而上估算（Bottom-Up Estimating） |
| `category` | `estimation` |
| `when_to_use` | 当范围已分解到工作包、且各工作包可分别估算时 |
| `steps` | 1. 以分解结构的最低层工作包为估算单元；2. 逐个估算各工作包的工作量与成本；3. 自下而上汇总并检查层级一致性；4. 计入应急储备并记录依据；5. 与高层级校验结果比对 |
| `inputs` | 工作分解结构、工作包规格、单价与资源假设 |
| `outputs` | 工作包级估算、汇总估算、储备与依据 |
| `scale_applicability` | `medium` / `large`（分解充分时适用；小项目可能精度过剩） |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-DEC-02 按阶段分解

| 字段 | 内容 |
|---|---|
| `method_id` | `M-DEC-02` |
| `method_name` | 按阶段分解（Decomposition by Phase） |
| `category` | `decomposition` |
| `when_to_use` | 当项目生命周期可分阶段交付、且各阶段的范围与出口判据清晰时 |
| `steps` | 1. 识别项目生命周期的阶段边界；2. 为每个阶段确定可交付成果与出口判据；3. 将阶段成果进一步分解为工作包或活动；4. 核验阶段间依赖与移交点；5. 登记阶段分解与范围基线的对应关系 |
| `inputs` | 项目生命周期定义、范围陈述、阶段出口判据 |
| `outputs` | 阶段分解结构、阶段成果清单、阶段依赖 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-DEC-03 按地理分解

| 字段 | 内容 |
|---|---|
| `method_id` | `M-DEC-03` |
| `method_name` | 按地理分解（Decomposition by Geography） |
| `category` | `decomposition` |
| `when_to_use` | 当项目工作分布在多个地点或区域、且地点影响范围与责任划分时 |
| `steps` | 1. 确定地理划分单元（区域、站点或地点）；2. 将各地点承担的范围对应到分解结构节点；3. 标注跨地点的接口与移交关系；4. 为每个地点单元指定责任人与交付物；5. 核验各地理单元覆盖全部范围 |
| `inputs` | 地点清单、各地范围与责任初稿、跨地点依赖 |
| `outputs` | 地理分解结构、地点责任矩阵、接口清单 |
| `scale_applicability` | `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-RISK-02 蒙特卡洛模拟

| 字段 | 内容 |
|---|---|
| `method_id` | `M-RISK-02` |
| `method_name` | 蒙特卡洛模拟（Monte Carlo Simulation） |
| `category` | `risk` |
| `when_to_use` | 当多个风险或活动的不确定性可量化为概率分布、且需要评估整体结果分布时 |
| `steps` | 1. 为关键输入确定概率分布与参数；2. 建立输入与结果之间的计算模型；3. 设定抽样次数并重复抽样计算；4. 汇总结果分布与置信区间；5. 记录模型假设并做敏感性分析 |
| `inputs` | 概率分布假设、计算模型、相关性假设 |
| `outputs` | 结果概率分布、置信区间、敏感性结论 |
| `scale_applicability` | `medium` / `large`（需足够数据与建模投入） |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-RISK-03 决策树分析

| 字段 | 内容 |
|---|---|
| `method_id` | `M-RISK-03` |
| `method_name` | 决策树分析（Decision Tree Analysis） |
| `category` | `risk` |
| `when_to_use` | 当风险应对存在若干互斥方案、且结果可按概率与收益比较时 |
| `steps` | 1. 列出决策点与备选方案；2. 标出机会节点、各结果及其概率；3. 估算各结果的收益或损失；4. 自末端向决策点回算各方案的期望值；5. 选择期望值较优的方案并记录假设 |
| `inputs` | 备选方案、结果概率、收益与损失估计 |
| `outputs` | 决策树、各方案期望值、选择建议 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-EV-02 燃尽图

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EV-02` |
| `method_name` | 燃尽图（Burn-down Chart） |
| `category` | `earned_value` |
| `when_to_use` | 当需要按迭代或阶段跟踪剩余工作量随时间的下降趋势时 |
| `steps` | 1. 确定跟踪单元与初始总工作量；2. 在每个统计时点记录已完成工作量与剩余量；3. 绘制剩余量随时间变化的曲线；4. 绘制理想燃尽参考线；5. 识别偏离并记录原因与应对 |
| `inputs` | 初始工作量、各时点完成量、迭代或阶段期限 |
| `outputs` | 燃尽图数据、剩余量曲线、偏差说明 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-EV-03 累积流量图

| 字段 | 内容 |
|---|---|
| `method_id` | `M-EV-03` |
| `method_name` | 累积流量图（Cumulative Flow Diagram） |
| `category` | `earned_value` |
| `when_to_use` | 当需要观察工作项在各流程状态间的分布与流动瓶颈时 |
| `steps` | 1. 定义工作项的状态序列；2. 按统计时点记录各状态的工作项数量；3. 绘制各状态累积量随时间变化的堆叠图；4. 计算在制品数量与各状态停留时间；5. 识别瓶颈与排队异常并记录 |
| `inputs` | 状态定义、各时点工作项状态计数、统计周期 |
| `outputs` | 累积流量图数据、在制品读数、瓶颈观察 |
| `scale_applicability` | `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-PROC-02 合同类型选择

| 字段 | 内容 |
|---|---|
| `method_id` | `M-PROC-02` |
| `method_name` | 合同类型选择（Contract Type Selection） |
| `category` | `procurement` |
| `when_to_use` | 当采购需求的范围明确程度与风险分担偏好需要转化为合同计价类型时 |
| `steps` | 1. 评估采购需求的范围清晰度与变更可能性；2. 比较固定价、成本补偿与工料合同的风险分担；3. 结合风险承受能力选择合同类型；4. 在合同中写明计价、变更与支付条款；5. 记录选择理由与依据 |
| `inputs` | 采购需求、范围清晰度评估、风险分担偏好 |
| `outputs` | 合同类型选择记录、计价与变更条款要点 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-STK-01 权力-利益矩阵

| 字段 | 内容 |
|---|---|
| `method_id` | `M-STK-01` |
| `method_name` | 权力-利益矩阵（Power-Interest Matrix） |
| `category` | `stakeholder` |
| `when_to_use` | 当需要识别干系人并据此确定其参与方式与沟通强度时 |
| `steps` | 1. 识别干系人清单及其代表；2. 评估每个干系人的权力与利益水平；3. 将干系人映射到权力-利益矩阵象限；4. 为各象限制定参与策略；5. 定期复核矩阵并更新策略 |
| `inputs` | 干系人清单、影响与利益评估、项目背景 |
| `outputs` | 干系人矩阵、分象限参与策略、复核记录 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-COM-01 沟通计划编制

| 字段 | 内容 |
|---|---|
| `method_id` | `M-COM-01` |
| `method_name` | 沟通计划编制（Communication Planning） |
| `category` | `communication` |
| `when_to_use` | 当项目需要明确干系人信息需求、沟通方式与频率并形成约定时 |
| `steps` | 1. 识别干系人的信息需求与期望；2. 确定沟通内容、渠道与频率；3. 明确每类沟通的发出者与接收者；4. 形成沟通计划并纳入项目安排；5. 按计划执行并定期复核调整 |
| `inputs` | 干系人清单、信息需求、可用沟通渠道 |
| `outputs` | 沟通计划、沟通记录、复核结论 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-QUAL-02 质量审计

| 字段 | 内容 |
|---|---|
| `method_id` | `M-QUAL-02` |
| `method_name` | 质量审计（Quality Audit） |
| `category` | `quality` |
| `when_to_use` | 当需要独立核查项目过程与产物是否符合既定质量要求时 |
| `steps` | 1. 确定审计范围与适用准则；2. 收集过程记录与产物证据；3. 对照准则逐项核查并记录符合性；4. 形成审计发现与改进建议；5. 跟踪整改并复核关闭情况 |
| `inputs` | 审计范围、质量准则、过程与产物证据 |
| `outputs` | 审计报告、发现与建议清单、整改跟踪记录 |
| `scale_applicability` | `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

#### M-QUAL-03 因果图

| 字段 | 内容 |
|---|---|
| `method_id` | `M-QUAL-03` |
| `method_name` | 因果图（Cause-and-Effect Diagram） |
| `category` | `quality` |
| `when_to_use` | 当质量问题或缺陷的成因需要系统梳理并与团队达成共识时 |
| `steps` | 1. 明确要分析的质量问题（结果）；2. 确定主要成因类别（如人、机、料、法、环）；3. 逐类展开次级原因并记录；4. 讨论确认关键原因并标注依据；5. 针对关键原因制定验证或改进措施 |
| `inputs` | 问题陈述、过程信息、团队经验 |
| `outputs` | 因果图、关键原因清单、改进措施 |
| `scale_applicability` | `small` / `medium` / `large` |
| `grounding_ref` | `PMBOK8-2025`（仅原则层交叉验证） |
| `provenance_note` | 通用方法学条目；grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解）。 |

### 待填充类别

无（原列 14 条待填充方法已于批次 0333 按 ADR-0060 补齐；覆盖 estimation/decomposition/risk/earned_value/procurement/stakeholder/communication/quality）。

### 检索接口

方法条目的检索按 `category`、`method_name`、`scale_applicability` 三个键进行。检索结果为条目全文（结构化字段）。检索不依赖嵌入相似度，不依赖生成模型的参数记忆。
