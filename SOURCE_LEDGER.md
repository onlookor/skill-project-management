## 来源登记表

本表为封闭枚举：任何 `grounding_ref` 必须指向本表中的 `id`。

**登记规则**：见 `CONSTITUTION.md` 第 2 条。本表只登记**服务于编译目标的通用项目管理知识来源**；ADR 格式、规范性措辞等治理自身使用的文献不入本表（见 `adr/README.md` 与 `CONSTITUTION.md` 第 3 条）。

### 字段说明

| 字段 | 含义 |
|---|---|
| `id` | 稳定标识，永不复用 |
| `citation` | 完整引用 |
| `version` | 被引用的具体版本 |
| `local_path` | 本地副本路径（存在时填写，相对于仓库上级目录的 `resources/`） |
| `status` | `active` / `deprecated`（附被谁取代）/ `superseded` |
| `authority_tier` | `international_standard` / `national_standard` / `peer_reviewed` / `preprint` / `official_doc` |
| `verified_date` | 最近一次核验日期 |
| `verification_method` | `local_copy_check`（本地版本核对）/ `authority_page`（权威页面访问）/ `cross_reference`（交叉印证）/ `pending`（待核验） |
| `allowed_uses` | 允许的用途范围 |
| `claim_mapping` | 论断级映射：本条目支持 `GRAMMAR.md` 或 `knowledge/` 中的哪些具体规则/条目 |
| `compilation_landing` | 编译落点：`rule:<规则号>` / `knowledge:<术语>` / `method:<方法号>` / `check:<check_id>`；正文未取得时写 `pending:<TODO 编号>` |
| `review` | `pending` 来源的复审记录（可选子字段）：`{date, verdict, signer_role, note}`；声明见下 |

**`review` 字段声明（批次 0204，依据 `adr/0037-pending-source-review-record.md`，accepted）**：

- **载体**：`pending` 来源的复审记录随条目登记，形如 `{date, verdict, signer_role, note}`；`date` 为 ISO 8601 `YYYY-MM-DD`。
- **`verdict` 取值闭集**：`satisfied` / `still_pending` / `withdrawn`；`still_pending` 必须在 `note` 写明解锁条件，否则记录不完整。
- **签署角色**：`signer_role` 只允许 `人类责任方`；执行方与复核方**不得**填写该字段。缺签署的复审记录视为不存在。
- **缺失语义**：未复审即字段缺失，**不得填默认值**；字段缺失不构成对既有来源结论的否定，D3④ 对其为 `cannot_evaluate`，不得回落为满足。
- **时点**：每个发布点（打 annotated tag 前）对当时全部 `pending` 来源复审一次。

---

### 条目表

#### ISO21502-2020

| 字段 | 内容 |
|---|---|
| `id` | `ISO21502-2020` |
| `citation` | ISO 21502:2020, *Project, programme and portfolio management — Guidance on project management*. International Organization for Standardization. |
| `version` | 2020 版 |
| `local_path` | `resources/pm/[ISO 21502_2020] Project, programme and portfolio management — Guidance on project management{ISO}(2020, ISO){108252832} libgen.li.pdf` |
| `status` | `active` |
| `authority_tier` | `international_standard` |
| `verified_date` | 2026-11-12 |
| `verification_method` | `local_copy_check`（62 页全文逐页提取；第 6、7 章与附录 A 已定位核对） |
| `allowed_uses` | 项目定义、约束管理、治理与业务论证（4.3）、采购实践（7.17）、进度管理实践（7.6）、收尾过程（6.8）与收尾后活动（6.9） |
| `claim_mapping` | `GRAMMAR.md`：G-A1、G-A2、G-B1、G-B2、G-D1、G-D2、G-F3、G-F4；`knowledge/`：`Project`、`Constraint`、`Outcome`、`Contract` 条目定义 |
| `compilation_landing` | `rule:G-A1`；`rule:G-A2`；`rule:G-B1`；`rule:G-B2`；`rule:G-D1`；`rule:G-D2`；`rule:G-F3`；`rule:G-F4`；`knowledge:Project`；`knowledge:Constraint`；`knowledge:Outcome`；`knowledge:Contract` |
| **核验状态** | **已逐页核对（2026-11-12）**。62 页均可提取文本层，仅封面与末页近空白。核对结论：ISO 21502:2020 **不含**“五过程组 × 十主题组”矩阵——正文由第 6 章“Integrated project management practices”（6.2–6.9，印刷页 18–26）与第 7 章“Management practices for a project”（7.2–7.18，印刷页 26–45）两套实践构成；附录 A（资料性）表 A.1 把 ISO 21500:2012 的 39 个过程映射到本文档实践，表 A.2 仅以 ISO 21500:2012 的五个过程组为列首做反向对照（印刷页 47–51）。G-B1、G-B2 已按此改写并解除 `pending_reanchor`（ADR-0008）。 |

#### GB-T-37507-2025

| 字段 | 内容 |
|---|---|
| `id` | `GB-T-37507-2025` |
| `citation` | GB/T 37507—2025《项目、项目群和项目组合管理 项目管理指南》。中国国家标准化管理委员会。等同采用 ISO 21502:2020。 |
| `version` | 2025 版 |
| `local_path` | 无（本地未提供） |
| `status` | `active` |
| `authority_tier` | `national_standard` |
| `verified_date` | 2026-11-11 |
| `verification_method` | `cross_reference`（评审方提供的信息；本环境无法直接访问全国标准信息公共服务平台） |
| `allowed_uses` | 作为 `ISO21502-2020` 的**中文锚点**，在中文环境部署时优先引用；内容语义与 ISO 21502:2020 一致，不构成独立来源 |
| `claim_mapping` | 同 `ISO21502-2020`；本条目是语言锚点，不扩展 `claim_mapping` 范围 |
| `compilation_landing` | `rule:G-A1`；`rule:G-A2`；`rule:G-D1`；`rule:G-D2`；`rule:G-F3`；`rule:G-F4`（与 `ISO21502-2020` 同一批落点） |
| **核验状态** | **交叉印证**。评审反馈确认存在且等同采用 ISO 21502:2020；本环境未独立访问。登记时标注为 `cross_reference`。 |

#### PRINCE2-2023

| 字段 | 内容 |
|---|---|
| `id` | `PRINCE2-2023` |
| `citation` | AXELOS. *Managing Successful Projects with PRINCE2*, 7th edition. The Stationery Office, 2023. |
| `version` | 7th edition (2023) |
| `local_path` | `resources/pm/Managing Successful Projects with PRINCE2® -Edition 7（原版带水印） - PeopleCert - 7, 2023 - PEOPLECERT INTERNATIONAL LIMITED - isbn139789925344505.pdf`（官方水印版） |
| `status` | `active` |
| `authority_tier` | `official_doc`（方法论官方手册；非国际标准，但为广泛接受的权威实践框架） |
| `verified_date` | 2026-11-12 |
| `verification_method` | `local_copy_check`（官方水印版；第 2 章原则、第 8 章质量实践、第 19 章收尾过程已逐页核对） |
| `allowed_uses` | 七项原则（ensure continued business justification、learn from experience、define roles, responsibilities, and relationships、manage by exception、manage by stages、focus on products、tailor to suit the project）；角色模型（最终责任不可委托）；产品验收与阶段/项目收尾；裁剪原则 |
| `claim_mapping` | `GRAMMAR.md`：G-C1（关注产品）、G-E1（定义角色与职责、问责不可委托）、G-E2（同上）、G-F1（持续业务验证 + 定义角色与职责）、G-F2（关注产品 + 阶段收尾）、G-G1、G-G2、G-G3（根据环境裁剪）；`knowledge/`：`Accountable`、`Responsible`、`Deliverable`、`ProjectCharter`、`TailoringRecord` 条目定义 |
| `compilation_landing` | `rule:G-C1`；`rule:G-E1`；`rule:G-E2`；`rule:G-F1`；`rule:G-F2`；`rule:G-G1`；`rule:G-G2`；`rule:G-G3`；`knowledge:Accountable`；`knowledge:Responsible`；`knowledge:Deliverable`；`knowledge:ProjectCharter`；`knowledge:TailoringRecord` |
| **核验状态** | **关键条款已核对（2026-11-12）**。七项原则在 7th edition 中的措辞为：ensure continued business justification（2.1，印刷页 21）、learn from experience（2.2，印刷页 22）、define roles, responsibilities, and relationships（2.3，印刷页 24）、manage by exception（2.4，印刷页 25）、manage by stages（2.5，印刷页 27）、focus on products（2.6，印刷页 28）、tailor to suit the project（2.7，印刷页 29）；并明确“unless all of them are applied, it is not a PRINCE2 project”（印刷页 20）。授权链：project mandate → project brief → 项目委员会 authorizing initiation（印刷页 58）→ 完整业务论证 → authorizing the project（印刷页 61）。产品验收：质量实践的 “accepting products”（印刷页 135、138）；收尾过程 Closing a project（第 19 章，印刷页 277 起）。问责与委派：“those accountable … delegated to those responsible”（印刷页 50）。**未逐条核对**：角色模型的全部章节、产品描述模板字段（不影响现有 G-F1、G-F2、G-G1–G3 的 `advisory` 判定）。 |
| **非官方镜像排除** | `resources/pm/Managing Successful Projects with PRINCE2®（无水印） - Andy Murray - 7, 2023 - PeopleCert International Limited - isbn139789925344505.pdf` 为未经授权的水印移除版本，按 `CONSTITUTION.md` 第 2.3 条**不得**作为 `grounding_ref` 的依据；仅官方水印版可用于核对。 |

#### ProjectCO-2024

| 字段 | 内容 |
|---|---|
| `id` | `ProjectCO-2024` |
| `citation` | Olsina, L., Becker, P., & Papa, M. F. (2024). The Project Management Ontology called ProjectCO: Architectural Aspects, Concepts, and Usefulness. *CIbSE 2024*, pp. 61–75. |
| `version` | 2024 会议论文版 |
| `local_path` | `resources/pm/The Project Management Ontology called ProjectCO Architectural Aspects, Concepts, and Usefulness（原稿，位图插图）.pdf` |
| `status` | `active` |
| `authority_tier` | `peer_reviewed` |
| `verified_date` | 2026-11-12 |
| `verification_method` | `local_copy_check`（15 页文本层全文提取；第 7 页插图另以 300 dpi 转图 + Tesseract eng OCR 复核） |
| `allowed_uses` | 本地副本中有文本依据的核心概念：`Project`、`Deliverable`、`Outcome`（Outcome 定义为 ProcessCO 术语）、参与实体的原文术语 `Agent`；核心概念的“cross-cutting, domain-independent”定位；“45 个核心术语”的数量陈述（印刷页 3） |
| `claim_mapping` | `GRAMMAR.md`：G-A1、G-A2、G-D1、G-E1；`knowledge/`：`Project`、`Deliverable`、`Outcome`（原文有依据）；`Actor`（对应原文 `Agent`，标签为本技能所取）；`Commitment`、`Constraint`（本技能自设词汇，本地副本未见该术语，待 T-119） |
| `compilation_landing` | `rule:G-A1`；`rule:G-A2`；`rule:G-D1`；`rule:G-E1`；`knowledge:Project`；`knowledge:Actor`；`knowledge:Commitment`；`knowledge:Deliverable`；`knowledge:Constraint`；`knowledge:Outcome` |
| **核验状态** | **已核对，部分术语不成立于本地副本（2026-11-12）**。表 1（概念摘录，PDF 第 6–8 页）与图 2（PDF 第 7 页，300 dpi 转图 + OCR 复核）确认 `Project`、`Deliverable`、`Outcome`、`Agent`；“45 core terms”见印刷页 3。**本地全文检索与插图 OCR 均未出现 `Actor`、`Commitment`、`Constraint` 作为 ProjectCO 术语**：该文以 `Agent` 指称参与实体（`Stakeholders` / `Project Agents`），`Outcome` 明确定为 ProcessCO 术语。因此本表中 `Actor`、`Commitment`、`Constraint` 不作为 ProjectCO 原文表述登记；三者在技能中的定义属自设核心词汇，取得论文外部附录（`bit.ly/ProjectCO_Appendices`）与本体文件后再核（T-119，ERRATA E-016）。G-A1 的四元组合取形式仍是技能自身贡献。 |

#### ThingFO-2021

| 字段 | 内容 |
|---|---|
| `id` | `ThingFO-2021` |
| `citation` | Olsina, L. (2023). ThingFO v1.3's Terms, Properties, Relationships and Axioms — Foundational Ontology for Things. arXiv:2107.09129（v1.3）。 |
| `version` | v1.3（2023-12；本地副本） |
| `local_path` | `resources/pm/Thing Foundational Ontology ThingFO v1.3’s Terms, Properties, Relationships and Axioms - arXiv 2107.09129v2.pdf` |
| `status` | `active` |
| `authority_tier` | `preprint` |
| `verified_date` | 2026-11-12 |
| `verification_method` | `local_copy_check`（10 页文本层全文提取；术语表与 Assertion 定义已定位） |
| `allowed_uses` | `Assertion` 作为“人类关于 Particulars 和 Universals 不同方面的陈述”的定义；断言的可区分性 |
| `claim_mapping` | `GRAMMAR.md`：G-C1、G-C2；`knowledge/`：`Assertion` 条目定义 |
| `compilation_landing` | `rule:G-C1`；`rule:G-C2`；`knowledge:Assertion`；`knowledge:Subject` |
| **核验状态** | **已核对（2026-11-12）**。10 页均为文本层。`Assertion` 在术语表中的定义为“Class or type that represents a positive and explicit statement or expression that somebody makes about something concerning Things, or their categories…”，并注明其可被理论/经验证据验证（PDF 第 3 页）；ThingFO 由 Thing、Thing Category、Assertion 三个主概念构成（PDF 第 1 页）。`authority_tier` 仍为 `preprint`，与其他 `peer_reviewed` 来源冲突时优先级较低。 |

#### PMBOK8-2025

| 字段 | 内容 |
|---|---|
| `id` | `PMBOK8-2025` |
| `citation` | Project Management Institute. *A Guide to the Project Management Body of Knowledge (PMBOK Guide)*, 8th Edition. PMI, 2025. |
| `version` | 8th Edition (2025-11) |
| `local_path` | `resources/pm/A Guide to the Project Management Body of Knowledge (PMBOK® - Project Management Institute PMI - 8, 2026 - isbn139781628258301.pdf`；`resources/pm/A Guide to the Project Management Body of Knowledge (PMBOK® - Project Management Institute Pmi - PMBOK® Guide, 8, 2026 - isbn139781628258295.epub` |
| `status` | `active` |
| `authority_tier` | `official_doc` |
| `verified_date` | 2026-11-12 |
| `verification_method` | `local_copy_check`（PDF 401 页文本层可提取；EPUB 可解包）；概念层页码已按 15 条试点逐条核对印刷页，未全文逐页核对 |
| `allowed_uses` | **概念层与原则层均可用（2026-11-14 用户授权，批次 0048）。** ① 原则层：检查本技能规则是否与广泛接受的项目管理原则相抵触；② 概念层：作为工件、工具与技术、过程、焦点区、绩效域等知识条目的术语名、定义结构与页码范围证据来源，写入条目的 `evidence[]`。**仍不包含**：成段摘录入库（`CONSTITUTION.md` 第 13 条）；以原文替代自写定义；未核页的批量引用；规则正文的直接锚定（规则仍须经本表 `claim_mapping` 显式包含）。 |
| `claim_mapping` | 无规则直接映射。本条目是“一致性检查与概念层证据来源”，不是“规则锚定来源”；概念层条目的来源归属写在各自 `evidence[]`，不进入本字段。 |
| `compilation_landing` | `method:M-EST-01`；`method:M-DEC-01`；`method:M-RISK-01`；`method:M-EV-01`（仅作为方法条目的原则层交叉验证依据） |
| **核验状态** | **本地副本已获取**。第 7 版已于本决策（ADR-0005）删除；如需引用具体原则表述，以本版为准。 |

#### SPRINGER-PMBOK-2024

| 字段 | 内容 |
|---|---|
| `id` | `SPRINGER-PMBOK-2024` |
| `citation` | Silega, N., Lapshin, V. S., Rogozov, Y. I., Castro Aguilar, G. F., Martillo Alcívar, I., & Faggioni, K. M. (2024). A Formal Representation of Standards for Project Management: Case PMBOK. In P. Y. Piñero Pérez et al. (Eds.), *Studies in Computational Intelligence*, pp. 327–337. Springer. https://doi.org/10.1007/978-3-031-50495-2_13 |
| `version` | Springer 章节版（© 2024） |
| `local_path` | 无（正文未获取） |
| `status` | `active`（**仅元数据可用**） |
| `authority_tier` | `peer_reviewed` |
| `verified_date` | 2026-11-12 |
| `verification_method` | `authority_page`（Springer 章节页可访问：题名、作者与机构、摘要、参考文献、通讯作者）；**正文未获取（付费墙）**。2026-11-12 曾尝试致信通讯作者，SMTP 认证被服务器拒绝（535 5.7.139），邮件未发出；不得据此声称已请求全文 |
| `allowed_uses` | PMBOK 的 OWL 本体化表示与基于 reasoner 的一致性检查（**在正文取得并核对前，不得作为任何规则的锚定依据**） |
| `claim_mapping` | 无。当前仅登记“该工作存在且主题为 PMBOK 的形式化表示”，不映射任何规则 |
| `compilation_landing` | `pending:T-112`（正文未获取，暂无落点；落点补齐前不得被任何 `grounding_ref` 引用） |
| `review` | {date: 2026-12-13, verdict: still_pending, signer_role: 人类责任方, note: 解锁条件不变：取得 Springer 章节全文并核对 OWL 本体与一致性检查结果；或由人类责任方裁定以元数据为终态（依据 adr/0005、adr/0006）。} |
| **核验状态** | **元数据核验，正文未获取**。摘要确认其构建了表示项目管理标准/指南的 OWL 本体；具体类、属性、公理与验证结果均未核对。 |

#### GAO-20-195G

| 字段 | 内容 |
|---|---|
| `id` | `GAO-20-195G` |
| `citation` | U.S. Government Accountability Office. *GAO Cost Estimating and Assessment Guide: Best Practices for Developing and Managing Program Costs* (GAO-20-195G). 2020-03. |
| `version` | GAO-20-195G（2020-03） |
| `local_path` | `pm/COST ESTIMATING AND ASSESSMENT GUIDE - Best Practices for Developing and Managing Program Costs (GAO-20-195G).pdf`（本地 `resources/pm/`，逐字文件名，未改名） |
| `status` | `active`（**仅章节级可用**） |
| `authority_tier` | `national_standard` |
| `verified_date` | 2026-12-12 |
| `verification_method` | `local_copy_check`（本地全文 517 页，文本层可抽取；题名页与所引章节按 PDF 页码逐页核对） |
| `allowed_uses` | **以章节为对象**：EVM 定义与指标、成本估算可靠性、WBS—成本映射。**明确排除**政府采购条款、合同条款、机构内部流程（属特定领域实践，不过 `CONSTITUTION.md` 第 2.6 条领域测试） |
| `claim_mapping` | **能力① 指标定义与公式**（主源）：第 19 章，PDF p282 表 22（BCWS/BCWP/ACWP 与 CV、SV、BAC、EAC、VAC 定义）、p288（CV/SV 的判定含义）、p293 表 23（CPI、SPI、TCPI 三式）、p476–p477 术语表（ACWP=AC、BCWP=EV、BCWS=PV 别名）；**能力② 偏差与绩效指数的判定用途**（主源）：第 19 章，PDF p288–p295、p305、p307 表 25；**能力③ EAC/ETC 三法**（主源，单源不混用）：第 19 章，PDF p301（通用式与效率指数可选集）、p302 表 24、p303（方法对比）、p304（自下而上综合 EAC），另第 2 章 p37（两类 EAC 之别）；**能力⑤ WBS—成本映射**（主源）：第 7 章「WBS and EVM」PDF p90–p91（WBS Concepts 自 p78 起）、第 18 章步骤 1–2 PDF p259–p261（控制账户位于 OBS 与 WBS 交点）、附录 VI p402。落点均为 `method:M-EV-01`（①→`steps` 的公式；②→`when_to_use` 与 `steps` 的判定用途；③→`outputs` 的 EAC/ETC 预测；⑤→`inputs` 的工作包计划价值与实际成本归集口径） |
| `compilation_landing` | `method:M-EV-01`（能力① ② ③ ⑤ 的主源；**仅限本条 `claim_mapping` 所列章节**可被 `grounding_ref` 引用，其余章节未核，不得引用） |
| **核验状态** | **本地全文已核（所引章节）**。题名页（U.S. Government Accountability Office，March 2020，GAO-20-195G）、总页数 517、文本层可抽取均已核对；所引章节（第 2、7、18、19 章与术语表、附录 VI）按 PDF 页码核对。第 17、20 章等其余章节未逐条核对；EIA-748 原文未核验（付费），仅核验其公开转述 |

#### NASA-NTRS-20200000301

| 字段 | 内容 |
|---|---|
| `id` | `NASA-NTRS-20200000301` |
| `citation` | National Aeronautics and Space Administration. *EVM Reference Guide for Project-Control Account Managers*. NASA Technical Reports Server，文档 ID 20200000301. |
| `version` | NTRS 20200000301 |
| `local_path` | `pm/Earned Value Management - Reference Guide for Project-Control Account Managers (NASA-NTRS-20200000301).pdf`（本地 `resources/pm/`，逐字文件名，未改名） |
| `status` | `active`（**仅章节级可用**） |
| `authority_tier` | `official_doc` |
| `verified_date` | 2026-12-12 |
| `verification_method` | `local_copy_check`（本地全文 39 页，文本层可抽取；题名页与所引章节按 PDF 页码核对） |
| `allowed_uses` | **以章节为对象**：EIA-748 准则映射、WBS 与挣值关系、EVM 术语。排除 NASA 采购与合同条款、中心内部流程 |
| `claim_mapping` | **非主源（对照定位，已核章节）**：能力① §15（PDF p30–p31）、§16.1（p33）、§11（p22–p23）；能力② §15.1/§15.2（p30–p32）；能力⑤ §3（p9）、§4（p11）、§6（p14）、§7（p15）、§10（p19）；能力⑥ §7（p15）、§11（p21–p22）、§13（p27）、§14（p28）、§15.2（p30）。能力③ 仅见 EAC=ACWP+ETC（p31）与 IEAC 概念（p33），无命名三法；能力④ 仅见「32 条准则→5 大类→NASA 10 流程」的说明（p9），无逐条编号。按「一项能力只固定一个主源」，本条不作任何能力的主源，故无落点 |
| `compilation_landing` | `method:M-EV-01`（非主源，仅作对照验证，不作任何能力的主源；**仅限本条 `claim_mapping` 所列章节**。能力①②⑤⑥ 经 T-151 对应运行期工件契约 `evm-record`/`deviation-report` 与 `runtime/task-catalog.json` T05/T06 的 `evm.*`/`deviation.*` 检查；能力口径见 `spec/D6_REBASELINE_PROPOSAL.md` §3/§5。批次 0204 回填） |
| **核验状态** | **本地全文已核（所引章节）**。题名页（NASA/SP-2019-3708，National Aeronautics and Space Administration，2019-11-01）、总页数 39、文本层可抽取均已核对；所引章节按 PDF 页码核对。EIA-748 原文未核验（付费），仅核验其公开转述 |

#### NASA-NTRS-20180001499

| 字段 | 内容 |
|---|---|
| `id` | `NASA-NTRS-20180001499` |
| `citation` | National Aeronautics and Space Administration. *EVM Implementation Handbook*. NASA Technical Reports Server，文档 ID 20180001499. |
| `version` | NTRS 20180001499 |
| `local_path` | `pm/EVM implementation handbook (NASA-NTRS-20180001499).pdf`（本地 `resources/pm/`，逐字文件名，未改名） |
| `status` | `active`（**仅章节级可用**） |
| `authority_tier` | `official_doc` |
| `verified_date` | 2026-12-12 |
| `verification_method` | `local_copy_check`（本地全文 70 页，文本层可抽取；题名页与所引章节按 PDF 页码核对） |
| `allowed_uses` | **以章节为对象**：EVM 实施要求、与 EIA-748 的合规路径、审计留痕要求。排除采购与合同条款 |
| `claim_mapping` | **非主源（对照定位，已核章节）**：能力① 附录 H（PDF p63、p64、p67、p68）、§4.2（p30）、§5.3（p36）；能力② §3.3.6（p25–p26）、§4.5（p31–p32）；能力③ 附录 H（p64）、§4.2（p30）、§4.5（p32）、§2.5（p16）；能力④ 附录 E（p51–p55，准则 1–32 编号清单）、附录 D（p48）；能力⑤ §3.3.3（p24）、§4.2（p27、p29、p30）；能力⑥ §2.5（p16）、§2.7（p17）、§3.3.6（p25）、§4.2（p30）、§4.6–§4.7（p32）、附录 C（p41–p45）、附录 D（p46–p50）。能力③ 无 CPI×SPI 型算式、无命名三法。按「一项能力只固定一个主源」，本条不作任何能力的主源，故无落点 |
| `compilation_landing` | `method:M-EV-01`（非主源，仅作对照验证，不作任何能力的主源；**仅限本条 `claim_mapping` 所列章节**。能力①②③④⑤⑥ 经 T-151 对应运行期工件契约 `evm-record`/`deviation-report` 与 `runtime/task-catalog.json` T05/T06 的 `evm.*`/`deviation.*` 检查；能力口径见 `spec/D6_REBASELINE_PROPOSAL.md` §3/§5。批次 0204 回填） |
| **核验状态** | **本地全文已核（所引章节）**。题名页（NASA/SP-2018-599，National Aeronautics and Space Administration，January 2018）、总页数 70、文本层可抽取均已核对；所引章节按 PDF 页码核对。EIA-748 原文未核验（付费），仅核验其公开转述 |

#### DOE-G-413.3-10A

| 字段 | 内容 |
|---|---|
| `id` | `DOE-G-413.3-10A` |
| `citation` | U.S. Department of Energy. *Earned Value Management System* (DOE G 413.3-10A). Office of Project Management. |
| `version` | DOE G 413.3-10A |
| `local_path` | `pm/DOE EVMS Guide (DOE-G-413.3-10A).pdf`（本地 `resources/pm/`，逐字文件名，未改名） |
| `status` | `active`（**仅章节级可用**） |
| `authority_tier` | `national_standard` |
| `verified_date` | 2026-12-12 |
| `verification_method` | `local_copy_check`（本地全文 76 页，文本层可抽取；题名页与所引章节按 PDF 页码核对） |
| `allowed_uses` | **以章节为对象**：以 ANSI/EIA-748-B 为认证基准的 EVMS 实施与审查要求、EVM 数据有效性检查。排除 DOE 合同条款与特定项目门槛 |
| `claim_mapping` | **能力⑥ EVM 数据有效性检查**（主源）：SECTION IV SURVEILLANCE（PDF p34–p43）、SECTION III CERTIFICATION（p25–p33）、附录 D CPR 核对清单（p61–p62）、附录 H EVMS 风险评估要素（p69–p70）；落点 `method:M-EV-01` 的 `steps` 第 8 步「记录数据来源与计算时点」的数据有效性前提。附录 B Gold Card（p47）的 CV/SV/SPI/EAC 算式**仅作对照**，不与 GAO 的 EAC 三法混用；能力④ 仅见「32 条准则／5 职能领域」层级说明（p65）与合规映射表要求（p63），无逐条编号 |
| `compilation_landing` | `method:M-EV-01`（能力⑥ 的主源；**仅限本条 `claim_mapping` 所列章节**可被 `grounding_ref` 引用，其余章节未核，不得引用） |
| **核验状态** | **本地全文已核（所引章节）**。题名页（DOE G 413.3-10A，Approved 3-13-12，Chg 1 (Admin Chg) 10-22-2015）、总页数 76、文本层可抽取均已核对；所引章节（SECTION III、IV 与附录 B、D、H）按 PDF 页码核对。EIA-748 原文未核验（付费），仅核验其公开转述 |

#### AACE-RP-82R-13

| 字段 | 内容 |
|---|---|
| `id` | `AACE-RP-82R-13` |
| `citation` | AACE International. *Earned Value Management Overview and Recommended Practices Consistent with EIA-748-C* (Recommended Practice 82R-13). |
| `version` | RP 82R-13 |
| `local_path` | `pm/Earned value management overview and recommended practices consistent with EIA-748C (AACE-RP-82R-13).pdf`（本地 `resources/pm/`，逐字文件名，未改名） |
| `status` | `active`（**仅章节级可用**） |
| `authority_tier` | `peer_reviewed`（行业协会推荐实践，经共识评审；非同行评议期刊。枚举中最接近项，特此注明） |
| `verified_date` | 2026-12-12 |
| `verification_method` | `local_copy_check`（本地全文 22 页，文本层可抽取；题名页与所引章节按 PDF 页码核对）；**使用许可仍待核**（公开 PDF 不等于可再分发） |
| `allowed_uses` | **以章节为对象**：与 EIA-748-C 对齐的实践、EVM 输出物清单、术语。排除商业培训材料与认证考试内容 |
| `claim_mapping` | **能力④ EIA-748 准则编号映射**（主源）：§2（PDF p5–p13，准则 1–32 逐条编号表）、§4–§8（p14、p16、p19、p20 各类别准则清单）；落点 `method:M-EV-01` 的 `provenance_note`（准则编号映射）。**能力① ③ 不采用本条**：实测全文 SPI、CPI 零命中，无 SV/CV/SPI/CPI 算式；EAC 仅见准则 27 的编制要求（p12、p19）与 ETC 提及（p20），无算式与方法命名。能力② 仅见偏差判定（p20、p12、p18），无绩效指数判定用途；能力⑤ 见 §4–§6（p14、p15、p17、p18、p19、p10）；能力⑥ 仅见基线完整性与变更可审计性（p20–p21），无检查程序章节 |
| `compilation_landing` | `method:M-EV-01`（能力④ 的主源；**仅限本条 `claim_mapping` 所列章节**可被 `grounding_ref` 引用，其余章节未核，不得引用） |
| **核验状态** | **本地全文已核（所引章节）**。题名页（AACE International Recommended Practice No. 82R-13，TCM Framework 7.1–7.2）、总页数 22、文本层可抽取均已核对；所引章节（§2、§4–§8）按 PDF 页码核对。**使用许可仍未核**；EIA-748 原文未核验（付费），仅核验其公开转述 |

#### EVM 来源的使用条件（批次 0081，用户已批）

上述五条（`GAO-20-195G`、`NASA-NTRS-20200000301`、`NASA-NTRS-20180001499`、`DOE-G-413.3-10A`、`AACE-RP-82R-13`）**只在以下三条同时成立时才可使用**；缺一条即不得被 `claim_mapping` 或 `grounding_ref` 使用：

1. **以章节为对象，不以整份文件为对象**。`allowed_uses` 已按此写死；引用时必须写明章节（如“第 3 章 §3.4”），不得以“该指南要求……”概括整份文件。
2. **一项能力只固定一个主源**。EAC 的三种算法（底向上、公式法、外推法）在不同文件中并存；本技能必须指定“采用哪一源的第几式”，其余只作对照。**跨源混用即为口径分叉**，判定为不可接受。
3. **`provenance_note` 记录与 EIA-748 准则编号的映射**，并显式声明：**“EIA-748 原文未核验（付费），仅核验其公开转述”**。这满足 `CONSTITUTION.md` 第 2.5 条的诚实义务，不构成对未核验内容的引用。

**已知口径差异**：政府文件惯用 `BCWP` / `BCWS` / `ACWP`，PMI 体系用 `EV` / `PV` / `AC`。技能只固定一套主名并给出别名映射（T-155），同一工件不得出现两套指标名。

**落地警告（批次 0205 更新）**：`GAO-20-195G`、`AACE-RP-82R-13`、`DOE-G-413.3-10A` 三条已按所引章节核验并落 `method:M-EV-01`，**仅限各自 `claim_mapping` 所列章节**可被引用；NASA-NTRS-20200000301 与 NASA-NTRS-20180001499 已于批次 0204 回填为 `method:M-EV-01`（非主源对照）；现行 pending 仅 SPRINGER-PMBOK-2024（`pending:T-112`，2026-12-13 复审 `still_pending`）。其余未核章节一律不得引用。

---

### 废止与重新锚定记录

| 记录 | 内容 |
|---|---|
| **G-B1、G-B2 的锚点撤回** | 原锚点 ISO 21500:2012 于 2021-03-16 撤回，由 ISO 21502:2020（指南）与 ISO 21500:2021（概述）取代。该来源条目已按 ADR-0005 删除，历史见 git。重新锚定于 2026-11-12 完成（ADR-0008）。 |
| **重新锚定结果** | 逐页核对确认 ISO 21502:2020 不含“五过程组 × 十主题组”矩阵（见 `ISO21502-2020` 条目的核验状态）。G-B1、G-B2 改为以第 6 章生命周期位置与第 7 章管理实践为两维，状态由 `pending_reanchor` 转为 `active`，`severity` 保持 `advisory`（双标签要求属自身形式化）。T-113 关闭；升级为 `block` 的评估登记为 T-118。 |
| **PMBOK 版本迁移** | 第 7 版条目已按 ADR-0005 删除；第 8 版以 `PMBOK8-2025` 入表，用途仍限于原则层交叉验证。 |

---

### 候选来源（未入表）

以下来源在讨论中被提及，但**未通过核验或不符合入表条件**，记录于此以防误用：

| 候选 | 未入表理由 |
|---|---|
| PMBOK 的 OWL 本体（Silega 等 2024 提出；早期讨论误记为“Szwed / 340 类”） | **有可靠来源但尚未获取**：Springer 章节页与摘要可查（见 `SPRINGER-PMBOK-2024`），正文未获取，致信尝试因 SMTP 认证失败未发出。“340 类”无出处，不得引用。 |
| “来源接地不能防止幻觉”的 zenodo 论文 | **已核实存在**：Jennifer Evans, *Source-Grounding Does Not Prevent Hallucinations: A Controlled Replication Study of Google NotebookLM*, Zenodo preprint, DOI `10.5281/zenodo.18039274`（2025-12-24）；同日另有标题略异的预印本 `10.5281/zenodo.18043672`。主题为 RAG 与幻觉机制，**不属于通用项目管理知识**，按 `CONSTITUTION.md` 第 2.6 条领域测试不入表。核查记录见 `ERRATA.md` E-012。 |
| 厂商博客、非官方镜像 PDF（含 `resources/pm/Managing Successful Projects with PRINCE2®（无水印） - Andy Murray - 7, 2023 - PeopleCert International Limited - isbn139789925344505.pdf`） | `CONSTITUTION.md` 第 2.3 条排除。 |

---

### 来源状态汇总

| 状态 | 条目 |
|---|---|
| `active`（本地副本已获取） | ISO21502-2020、PRINCE2-2023、ProjectCO-2024、ThingFO-2021、PMBOK8-2025 |
| `active`（仅权威页面/交叉印证） | GB-T-37507-2025、SPRINGER-PMBOK-2024 |
| 待核对项 | ProjectCO-2024 的 `Actor` / `Commitment` / `Constraint` 术语归属（T-119）；Springer 章节正文（请求信未发出，T-112）；PRINCE2 角色模型与产品描述模板的逐条核对 |
| 候选（未入表） | OWL 本体（未获取）、zenodo 条目（已核实存在但领域不符）、厂商/非官方镜像（排除） |
