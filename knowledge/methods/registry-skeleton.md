## 方法注册表骨架

**权威关系**：方法条目是知识层内容，不是成文法。它们受 `CONSTITUTION.md` 第 2、3 条约束（来源锚定），但不进入 `GRAMMAR.md`。方法条目的消费者是 `AGENTS.md` 第 6 条工作流的第 4 步（知识查询）。

### 条目格式

```
method = {
  method_id:        // 唯一标识，格式 M-{类别}-{序号}
  method_name:      // 方法名
  category:         // estimation | decomposition | risk | earned_value | procurement | charter | quality | status
  when_to_use:      // 适用场景（条件式）
  steps:            // 步骤列表（每步一句话）
  inputs:           // 所需输入
  outputs:          // 产出
  scale_applicability: // small | medium | large（适用项目规模）
  grounding_ref:    // 指向 SOURCE_LEDGER.md 的条目
  provenance_note:  // 形式化边界
}
```

### 方法条目（8 条，批次 0211 补齐 M6 出口 1 口径）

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
| `status` | `unusable_at_small_scale` |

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
| `status` | `unusable_at_small_scale` |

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
| `status` | `unusable_at_small_scale` |

### 待填充类别

| 类别 | 待填充方法 | 登记于 |
|---|---|---|
| `estimation` | 类比估算、参数估算、自下而上估算 | `TODO.md` |
| `decomposition` | 按阶段分解、按地理分解 | `TODO.md` |
| `risk` | 蒙特卡洛模拟、决策树 | `TODO.md` |
| `earned_value` | 燃尽图、累积流量图 | `TODO.md` |
| `procurement` | 合同类型选择（固定价/成本补偿/工料合同） | `TODO.md` |
| `stakeholder` | 干系人分析（权力-利益矩阵） | `TODO.md` |
| `communication` | 沟通计划编制 | `TODO.md` |
| `quality` | 质量审计、因果图 | `TODO.md` |

### 检索接口

方法条目的检索按 `category`、`method_name`、`scale_applicability` 三个键进行。检索结果为条目全文（结构化字段）。检索不依赖嵌入相似度，不依赖生成模型的参数记忆。
