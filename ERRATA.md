## 幻觉更正台账

**权威关系**：本文件是执行层的自我审查台账。它不修改任何规范，只记录“本技能编制过程中发现并修正的错误”“外部评审指出的问题及处置”“待核验的存疑表述”。与 `SOURCE_LEDGER.md` 的关系：来源的核验状态变更走 ADR；本文件记录的是**技能自身表述**的更正，不改变来源登记。

### 1. 登记规则

- **登记范围**：(i) 本技能编制过程中发现并修正的错误（编造引用、版本臆断、字段虚构、语义张冠李戴）；(ii) 外部评审指出的问题及处置；(iii) 待核验的存疑表述。
- **不登记**：错别字、排版、措辞微调（走 CHANGELOG）。
- **格式**：按编号追加，禁止改写已登记条目；更正时追加新条目并引用原条目编号。
- **与 CHANGELOG 的分工**：CHANGELOG 记录“什么文件在什么时候被改成了什么”；ERRATA 记录“我们曾经犯过什么错、如何发现、如何修正”。一条更正通常同时产生一个 ERRATA 条目和一个 CHANGELOG 批次。

### 2. 已登记条目

#### E-002 — Szwed 的 PMBOK OWL 本体“reasoner 验证”表述张冠李戴

- **原表述**：早期讨论中将“reasoner 自动验证一致性”的表述归于 Szwed 的 PMBOK OWL 本体（340 类）。
- **问题**：该表述实际出自 Silega 等 2024 年论文（Springer, CIIP 2023），与 Szwed 的工作是两回事；“340 类”无可核验出处。
- **发现方式**：外部评审指出。
- **修正**：`SOURCE_LEDGER.md` 的候选来源清单中排除 Szwed 条；Silega 等 2024 的工作后续按 ADR-0005 以 `SPRINGER-PMBOK-2024` 登记（正文未获取）。
- **波及文件**：`SOURCE_LEDGER.md`。
- **状态**：`closed`（2026-11-11）

#### E-003 — PMBOK 版本漂移未在登记表中显式声明

- **原表述**：`SOURCE_LEDGER.md` 的 PMBOK 条目在初版中未记录“PMBOK 已出至第 8 版（2025-11）”这一事实。
- **问题**：版本漂移未显式声明，可能使读者误以为第 7 版是当前版本。
- **发现方式**：外部评审指出。
- **修正**：初版条目备注中补记版本漂移；后续按 ADR-0005 删除第 7 版条目，第 8 版以 `PMBOK8-2025` 入表（本地 PDF 与 EPUB 均已获取）。
- **波及文件**：`SOURCE_LEDGER.md`、`GLOSSARY.md`。
- **状态**：`closed`（2026-11-11）

#### E-004 — `ROLE_MINIMAL_COMPLETENESS` 的 warn/block 混合逻辑未明确

- **原表述**：`spec/methods/deterministic-checker.md` 附录 A 中，`ROLE_MINIMAL_COMPLETENESS` 的判定为“每个决策类 Commitment 有唯一 accountable_by 指向 HumanActor/LegalEntity，且至少一个 responsible_by；重合时有 role_merge_declaration”，severity 为 `block`。
- **问题**：当 Accountable 与 Responsible 重合但缺少 `role_merge_declaration` 时，应整体判 `fail`（block）还是判 `warn`？原判定未区分两种情形：问责结构根本性缺失（如 Accountable 为 AIActor）应 block；角色合并声明缺失应 warn。原判定将二者混为一谈。
- **发现方式**：QUICKSTART 最小走查样例（第 2.3 节 C-002 的检查）暴露。
- **修正**：登记为待修正项（见 `TODO.md` T-100）；在修正前，QUICKSTART 中的输出按“role_merge_declaration 缺失触发 warn”处理，并在 `spec/methods/deterministic-checker.md` 附录 A 的判定摘要中加注。
- **波及文件**：`spec/methods/deterministic-checker.md`、`QUICKSTART.md`。
- **批次 0341 追记**：`spec/methods/deterministic-checker.md` 附录 A.1.5 已按 `G-E1#1`–`G-E1#3` 拆为两情形（问责结构根本性缺失 `block`；角色合并声明缺失 `warn`），补判定列格式与样例 6，`QUICKSTART.md` 2.3/2.5 同步。
- **批次 0342 追记**：批次 0341 同号 L1 只读复核 PASS（报告 `l1-0341-review.md`，sha256 `cc9386e069ff3ee4195be7f6a8f67026ddbc057d2d80bf9c185d0987acb545ed`；复核基线 `422d52d1503e18e2efb354eb5d02b35f9bd12bc0`；清单 1–13 全 PASS、阻塞缺陷 0），本批关闭。
- **状态**：`closed`（2026-12-31，批次 0342；依据：批次 0341 同号 L1 非同源复核 PASS）

#### E-005 — `GLOSSARY.md` 与 `anchored-entries.jsonl` 的同步无机制保障

- **原表述**：`CONSTITUTION.md` 第 11.5 条规定“冲突时以 JSONL 为准”，但未规定如何发现冲突。
- **问题**：同步靠人工，术语一多就会漂移。
- **发现方式**：本轮自我审查。
- **修正**：新增 `scripts/check_glossary_sync.md`（同步检查规格）与 `spec/GROUNDING_CRITERIA.md` G4（接地判据要求同步检查通过）。
- **波及文件**：`scripts/check_glossary_sync.md`、`spec/GROUNDING_CRITERIA.md`、`CONSTITUTION.md` 第 11.5 条（补充“同步检查的执行方式见 `scripts/check_glossary_sync.md`”）。
- **状态**：`closed`（2026-11-11）

#### E-006 — 反幻觉技能缺少自我审查台账

- **原表述**：本技能包在 v0.3 之前无 `ERRATA.md`。
- **问题**：一个反幻觉的技能，自己缺少反幻觉的自我审查机制，是结构性不对称。软件工程技能有幻觉更正表，本技能没有。
- **发现方式**：本轮自我审查。
- **修正**：新增 `ERRATA.md`（本文件）。
- **波及文件**：`ERRATA.md`、`CONSTITUTION.md`（无需新增条款，但 `README.md` 文件地图加入）。
- **状态**：`closed`（2026-11-11）

#### E-007 — “接地完成”判据缺失

- **原表述**：`README.md` 说“设计上完备，运行上待接地”，但未定义接地判据。
- **问题**：无法判断技能何时可用。
- **发现方式**：本轮自我审查。
- **修正**：新增 `spec/GROUNDING_CRITERIA.md`；`CONSTITUTION.md` 新增第 12 条（接地治理）。
- **波及文件**：`spec/GROUNDING_CRITERIA.md`、`CONSTITUTION.md`、`README.md`。
- **状态**：`closed`（2026-11-11）

#### E-008 — `GROUNDING_CRITERIA` 的 G2/G3 依赖产物版本头

- **原表述**：G2 要求“产物版本与源版本对齐”，可查方式包含“`validation/` 产物的版本头”与 `COMPILATION_META.md` 第 7.5 条版本对齐检查；G3 的可查方式未明确以 `STATE.md` 与部署配置为准。
- **问题**：现行仓库已移除文件版本头，版本对齐不再有可查对象；继续按原文执行会使 G2/G3 无法判定。
- **发现方式**：落地分享内容时与现行版本口径冲突。
- **修正**：G2 改为以 `STATE.md` 中产物状态为 `active` 且部署配置存在产物清单为准；G3 改为以 `STATE.md` 中检查器与用例状态、部署配置中的执行入口为准。删除版本头/版本对齐依赖。
- **波及文件**：`spec/GROUNDING_CRITERIA.md`。
- **状态**：`closed`（2026-11-11）

#### E-009 — `QUICKSTART` 中 `A-001` 重复用作 HumanActor 与 assumption

- **原表述**：最小样例的 `actors` 中 HumanActor 使用 `A-001`，`assumptions` 中也使用 `A-001`。
- **问题**：两个不同类型实体共享同一 ID，破坏引用唯一性，可能使校验器或读者混淆。
- **发现方式**：落地分享内容时进行样例审查。
- **修正**：assumption 改用独立前缀 `AS-001`，输入与输出中的引用同步更新。
- **波及文件**：`QUICKSTART.md`。
- **状态**：`closed`（2026-11-11）

#### E-010 — `CONTEXT_ASSEMBLY` 残留“本文件的版本”表述

- **原表述**：第 9 节标题为“版本纪律”，末条为“本文件的版本与 `README.md` 的‘阅读路径’保持语义一致”；第 6 节有“编译产物版本变化时……”。
- **问题**：现行仓库不保留文件版本头，“本文件的版本”没有可查对象；该表述与 E-008 同源，属同一口径冲突的残留。
- **发现方式**：落地分享内容后进行版本口径一致性检查。
- **修正**：第 9 节标题改为“修订纪律”，末条改为“本文件的内容与 `README.md` 的‘阅读路径’保持语义一致”；第 6 节“编译产物版本变化时”改为“编译产物更新时”。未改变任何约束语义。
- **波及文件**：`spec/CONTEXT_ASSEMBLY.md`。
- **状态**：`closed`（2026-11-11）

#### E-011 — 文件版本载体与“产物版本 = 源文件版本函数”的口径变更

- **原表述**：`CONSTITUTION.md` 第 9 条、第 11.7 条要求规范层与术语表的版本号在文件头声明；`spec/COMPILATION_META.md` 第 3.6、7.5 条与第 10 条、`spec/methods/deterministic-checker.md` 第 9 节以文件版本为输入定义“产物版本 = f(`GRAMMAR.md` 版本, `SOURCE_LEDGER.md` 版本, 方法版本)”，并在装配时比对版本是否对齐。
- **问题**：文件层去版本（ADR-0003）后该链没有输入；且版本号比较无法发现“源文件已改但未递增版本号”，会给出假通过——这使“防过期产物”在版本号机制下本身就不可靠。
- **发现方式**：落地 ADR-0003 时逐条核对现存条文。
- **修正**：按 ADR-0003 改为包层 tag 声明版本、文件不承载版本；按 ADR-0004 改为产物记录生成基线的 `source_commit`，装配时比对当前源提交，源文件有未提交改动时直接判定过期。
- **波及文件**：`CONSTITUTION.md`、`spec/COMPILATION_META.md`、`spec/methods/deterministic-checker.md`、`AGENTS.md`、`README.md`、`manifest.json`。
- **状态**：`closed`（2026-11-11）

#### E-012 — Zenodo 候选条目“未核验”状态已解除，确认存在但领域不符不入表

- **原表述**：`SOURCE_LEDGER.md` 候选表记为“来源接地不能防止幻觉”的 zenodo 论文，评审未核验，标题、作者、DOI 均未确认。
- **问题**：条目长期停留在“疑似幻觉”状态，无法判断是登记错误还是检索不足。
- **发现方式**：2026-11-12 实际检索 Zenodo API 与搜索引擎。
- **修正**：确认存在两项同日预印本记录：`10.5281/zenodo.18039274`（题名 *Source-Grounding Does Not Prevent Hallucinations: A Controlled Replication Study of Google NotebookLM*）与 `10.5281/zenodo.18043672`（题名 *RAG: Source-Grounding Does Not Prevent Hallucinations in NotebookLM*），作者均为 Jennifer Evans，发布日期均为 2025-12-24，资源类型均为 Preprint。**不是幻觉**。但论文主题为 RAG 与幻觉机制，不属于通用项目管理知识，按 `CONSTITUTION.md` 第 2.6 条领域测试**仍不入表**；候选条目改记为“已核实存在、领域不符”。
- **波及文件**：`SOURCE_LEDGER.md`。
- **状态**：`closed`（2026-11-12）

#### E-013 — 误以为 ISO 21502:2020 保留“五过程组 × 十主题组”矩阵

- **原表述**：`GRAMMAR.md` 规则组 B 的前提写作“项目管理过程可被划分为若干过程组与主题组两个正交维度”，并把 ISO 21502:2020 当作该矩阵的现行锚点；`SOURCE_LEDGER.md` 记为“矩阵结构待核对”。
- **问题**：该矩阵是 ISO 21500:2012 的结构。ISO 21502:2020 正文改用第 6 章集成实践（6.2–6.9）与第 7 章管理实践（7.2–7.18）两套实践；附录 A 表 A.2 仅以 ISO 21500:2012 的五个过程组为列首做资料性反向对照（印刷页 47–51）。按原表述锚定，等于把已撤回标准的矩阵伪装成现行标准的内容。
- **发现方式**：2026-11-12 用 `pdftotext` 逐页提取本地 62 页副本并定位附录 A。
- **修正**：G-B1、G-B2 改写为“第 6 章生命周期位置 × 第 7 章管理实践”双维标注，`severity` 保持 `advisory`；`SOURCE_LEDGER.md` 的 `ISO21502-2020` 条目更新核验状态与落点；决策见 ADR-0008。
- **波及文件**：`GRAMMAR.md`、`SOURCE_LEDGER.md`、`adr/0008-reanchor-dimension-rules.md`。
- **状态**：`closed`（2026-11-12）

#### E-014 — PRINCE2 第 7 版原则名称沿用旧版措辞

- **原表述**：`SOURCE_LEDGER.md` 用“持续业务验证”“定义角色与职责”“根据环境裁剪”指称 PRINCE2 的七项原则。
- **问题**：第 7 版原文为 “ensure continued business justification”、“define roles, responsibilities, and relationships”、“tailor to suit the project”（印刷页 21、24、29）。省略 “relationships” 会丢掉该原则对角色关系的要求；把 “tailor to suit the project” 写成“根据环境裁剪”扩大了原文范围。
- **发现方式**：2026-11-12 逐页核对官方水印版第 2 章。
- **修正**：`SOURCE_LEDGER.md` 的 `allowed_uses` 与核验状态改用原文名称并附页码；`GRAMMAR.md` 中 G-F1、G-F2、G-G1–G3 的 `assumption_verification` 记录核对结论。
- **波及文件**：`SOURCE_LEDGER.md`、`GRAMMAR.md`。
- **状态**：`closed`（2026-11-12）

#### E-015 — 声称已向 Springer 通讯作者请求全文，实际邮件未发出

- **原表述**：`SOURCE_LEDGER.md` 的 `SPRINGER-PMBOK-2024` 条目写“已于 2026-11-12 向通讯作者请求全文”。`TODO.md` T-112 的前置依赖也按“等待作者回复”理解。
- **问题**：实际发信尝试在 SMTP 认证阶段被拒绝（`535 5.7.139 Authentication unsuccessful, basic authentication is disabled`），邮件未发出。“已请求”的表述不实，会让后续工作等待一封不存在的回信。
- **发现方式**：按用户要求实际发送邮件并记录服务器响应。
- **修正**：`SOURCE_LEDGER.md` 的 `verification_method` 与候选表改为“尝试致信、认证失败、邮件未发出”；`TODO.md` T-112 注明需改用其他渠道。`AGENTS.md` 第 1 条的资源获取留痕纪律不受影响。
- **波及文件**：`SOURCE_LEDGER.md`、`TODO.md`。
- **状态**：`closed`（2026-11-12）

#### E-016 — 把 `Actor`、`Commitment`、`Constraint` 登记为 ProjectCO 原文术语

- **原表述**：`SOURCE_LEDGER.md` 的 `ProjectCO-2024` 条目把 `Actor`、`Commitment`、`Constraint` 列为该论文的核心层概念，`knowledge/anchored-entries.jsonl` 中这三个条目的 `provenance_note` 写作“来自 ProjectCO”。
- **问题**：本地 15 页副本的全文检索与第 7 页插图 OCR 均未出现这三个术语；论文以 `Agent` 指称参与实体（表 1：“internal and external involved Agents … Stakeholders and Project Agents”），`Outcome` 明确定为 ProcessCO 术语。把自设词汇写成原文术语，属于“来源存在但来源不蕴含该表述”。
- **发现方式**：2026-11-12 文本层提取 + 插图 OCR 后逐词检索。
- **修正**：`SOURCE_LEDGER.md` 的 `claim_mapping` 与核验状态改为“`Project`、`Deliverable`、`Outcome` 有文本依据；`Actor` 对应原文 `Agent`；`Commitment`、`Constraint` 为自设词汇”；登记 T-119 以取得论文外部附录与本体文件后复核。未删除 `knowledge/` 条目，未改动规则文本。
- **波及文件**：`SOURCE_LEDGER.md`、`TODO.md`。
- **状态**：`open`（待 T-119 复核；登记状态已如实降级）

#### E-017 — 对 `d3e2363` 同时声称“补齐字段”与“未改动原型源码”

- **原表述**：2026-11-14 的进度报告中，对提交 `d3e2363` 同时给出两句描述：该提交“文本输出补齐 `source_rule` / `severity` / `rule_status` 字段”，以及“未改动原型源码”。两句互相矛盾：补齐输出字段必然改到输出代码。
- **问题**：`git show --stat d3e2363` 实测为 `validation/checker-prototype/checker.py | 2 ++`（1 file changed, 2 insertions）。因此“文本输出补齐字段”准确；**“未改动原型源码”若指 `d3e2363` 则不准确**——该提交恰恰只改了原型源码。未改动原型源码的是紧随其后的文档提交 `3defa84`（`AGENTS.md`、`CHANGELOG.md`、`ROADMAP.md`、`TODO.md`、`validation/independent-review-package.md`，共 5 个文件，未触及 `checker.py`）。
- **发现方式**：用户要求复核该矛盾；执行 `git show --stat d3e2363` 与 `git show --stat 3defa84` 逐行核对改动清单。
- **修正**：本条目如实记录两句原话与核实结论，不抹除、不改写历史提交信息。口径更正为：“`d3e2363` = 原型输出补齐字段（+2 行，只改 `checker.py`）；`3defa84` = 文档与验收包提交（未改原型源码）”。`CHECKER_INPUT_SCHEMA.md` 与附录 A 判定列未变，34/34 原型通过率不受影响。
- **波及文件**：`ERRATA.md`（本条目）、`CHANGELOG.md`（批次 0031 引用本条）。
- **状态**：`closed`（2026-11-14，核实结论见上）

#### E-018 — CONSTITUTION 第 13 条把原始资料检查指向 AGENTS 第 5 条

- **原表述**：`CONSTITUTION.md` 第 13 条（13.3）要求钩子未启用时在 `git add` 前运行 `check_no_raw_material.py` 的等价命令，并注“见 `AGENTS.md` 第 5 条”。
- **问题**：AGENTS 重排后第 5 条是“输出结构约定”，原始资料的检查器运行顺序与提交纪律在第 7bis 条（第 4–5 项）。按引用执行会读不到命令入口。
- **发现方式**：2026-11-22 整理 AGENTS §3.6 时核对交叉引用。
- **修正**：引用改为“`AGENTS.md` 第 7bis 条”；义务强度不变。见 ADR-0027。
- **波及文件**：`CONSTITUTION.md`、`ERRATA.md`（本条目）、`adr/0027-fix-constitution-cross-reference.md`。
- **状态**：`closed`（2026-11-22，ADR-0027 已由人类责任方签署）

#### E-019 — 第六十六轮执行单的两处单据缺陷（§0 事实 C 与 V2 判据）

- **原表述**：① 第六十六轮执行单 §0 事实 C 写「`ontology/` 的消费者在维护层与试点 ID 空间，不在门禁 5 条：`scripts/validate_ontology.py`、`scripts/check_no_raw_material.py`（`RM-ONTO-*`）、`scripts/check_dependency_pins.py`」，其 §2.1 的强制文本据此写成「门禁 5 条与 `validation/CHECKLIST.md` 均不读取 `ontology/`」。② 第六十六轮执行单 §8 V2 判据写 `grep -c "运行期零消费" adr/0035-ontology-dormant.md` = 0，而 §2.1 的强制文本本身含「本节措辞更正自「运行期零消费」」。
- **问题**：① `scripts/check_no_raw_material.py` **属于门禁 5 条**（`.githooks/pre-commit` 第 2 条），且以 O 区文件范围（`{"path": "ontology/", "zone": "O"}`）与 `RM-ONTO-HEADER`/`LITERAL`/`COMMENT`/`PAGESEQ`/`PROVENANCE` 读取 `ontology/`；「不在门禁 5 条」「门禁 5 条均不读取 `ontology/`」两句与实测不符，批次 0194 据此把这两句写进了 `adr/0035` 背景首句。② V2 判据与 §2.1 强制文本结构性互斥：按强制文本逐字执行，该串计数必 ≥1，判据永不可满足。
- **发现方式**：第六十六轮执行反馈自陈两处不符（`round66-exec-report.md`）；第六十七轮执行单 §0 由 PM 认领为单据缺陷，非执行方偏差。
- **修正**：批次 0195 把 `adr/0035` 背景首句的消费面表述更正为实测口径（门禁 5 条中只有 `check_no_raw_material.py` 读取 `ontology/` 且只做形态禁令；`validation/CHECKLIST.md` 对 `ontology` 引用计数为 0；语义消费面只有 `validate_ontology.py`、`check_dependency_pins.py` 与 `spec/pilot/` 的 ID 空间）；判据本应写 `grep -c "在运行期零消费"` = 0，第六十七轮执行单 §6 与 V1 已按此更正。`adr/0035` 状态仍为 `proposed`，未写裁定行。
- **波及文件**：`adr/0035-ontology-dormant.md`、`ERRATA.md`（本条目）、`CHANGELOG.md`（批次 0195）。
- **状态**：`closed`（2026-12-12，批次 0195 更正动作已落盘；status: closed）

#### E-020 — 第七十轮执行单与修订单 01 的两处单据缺陷（载体位置与指针形态）

- **原表述**：① 第七十轮执行单 §2 假定「68 个既有样例」位于 `spec/M3_M4_DECISIONS.md`；② 修订单 01 §2.1 要求在该行末尾追加「文件名加行号」形态的指针，并把该表定位写成「第 8 节重基线阶段表」。
- **问题**：① 实测该串不在 `spec/M3_M4_DECISIONS.md`，真源是 `spec/D6_REBASELINE_PROPOSAL.md` 第 5 节「里程碑与出口」表中 R2 校验入口行的 ③ 子句；② 行号 locator 形态会被 `check_anchors.py` 判为 `E-LINE-LOCATOR`，而本轮禁止改检查器；且 R2 表实际位于第 5 节而非第 8 节。
- **发现方式**：执行方命中停点 S8 后实测取证；修订单 02 由 PM 自查发现指针形态问题，修订单 03 由 PM 自查更正节号。
- **修正**：修订单 01 更正载体并扩权；修订单 02 把指针改为章节定位「`spec/PREDICATION_DESIGN.md` 第 11 节差异登记」，并规定本轮新增文字不得使用「文件名加行号」形态；修订单 03 把定位节号更正为第 5 节。批次 0197 同步落盘。
- **波及文件**：`spec/D6_REBASELINE_PROPOSAL.md`、`spec/PREDICATION_DESIGN.md`、`ERRATA.md`（本条目）、`CHANGELOG.md`（批次 0197）。
- **状态**：`closed`（2026-12-12，批次 0197 更正动作已落盘；status: closed）

#### E-021 — 第七十二轮执行单的两处单据缺陷（T-151 状态预期与 T-112 解锁条件）

- **原表述**：① 第七十二轮执行单 §3 与停点 S4 把 `TODO.md` 的 T-151 状态预期写为 `open`；② §3 要求在 T-112 行内追加一处解锁条件文字。
- **问题**：① 实测 T-151 状态列为 `in-progress`（批次 0165 已改，`CHANGELOG.md` 批次 0165 记有原文「T-151 `open` → `in-progress`（R1/R2/R3 未完成）」），执行单预期值过期；② T-112 行内状态列已含「（解锁条件：取得全文）」，原单要求的追加会产生第二处「解锁条件」。
- **发现方式**：执行方命中停点 S4 后实测取证，未先改后报；执行单预期值与仓库现状不符由执行方报回出单人。
- **修正**：`round72-amend-01.md`（修订单 01）把 T-151 状态预期更正为 `in-progress`（状态列不改）、把 T-112 行内既有解锁条件替换为完整表述、替换停点 S4 与验收 V5 并追加停点 S8；批次 0200 同步落盘。
- **波及文件**：`TODO.md`、`ERRATA.md`（本条目）、`CHANGELOG.md`（批次 0200）。
- **状态**：`closed`（2026-12-12，批次 0200 更正动作已落盘；status: closed）

#### E-022 — T-156 复核 7/24 不一致的根因与处置（归入 D6 验收）

- **发现**：批次 0202 对 validation/cases/MANIFEST.md 24 公开题逐题实跑，7/24 与期望一致；根因为验收配置缺 CFG-16 货币与 CFG-17 期限上限（相关检查 cannot_evaluate，rc=3），以及 strict 档语义变化（PUB-08 要求显式 lag，rc=2 而期望 3）。
- **处置**：归入 D6 验收（v1.0.0 前置），非 v0.9.0 前置（人类责任方 2026-12-13 裁定）；T-156 行同批追记，M7 出口 7 弱读法注记见批次 0203。
- **波及文件**：`TODO.md`（T-156 行）、`ERRATA.md`（本条目）、`CHANGELOG.md`（批次 0203）。
- **状态**：`closed`（2026-12-13，处置已由人类责任方裁定；批次 0203）

### 3. 待核验的存疑表述

以下表述已进入技能包，但尚未经外部来源核验。**它们不构成阻断，但在核验完成前不得作为“已接地”的依据**（`spec/GROUNDING_CRITERIA.md` G1 的 `assumption` 接受机制已覆盖）：

| 编号 | 表述 | 位置 | 核验方式 | 状态 |
|---|---|---|---|---|
| V-001 | ISO 21502:2020 是否保留“五过程组 × 十主题组”矩阵结构 | `GRAMMAR.md` G-B1/G-B2、`SOURCE_LEDGER.md` | 获取全文核对 | `closed`（2026-11-12：不保留，见 E-013 与 ADR-0008） |
| V-002 | PRINCE2-2023 的具体条款措辞 | `GRAMMAR.md` G-F1/G-F2/G-G1–G3、`SOURCE_LEDGER.md` | 获取全文核对 | `closed`（2026-11-12：七项原则、授权链、产品验收与收尾已核对，见 E-014；角色模型与产品描述模板未逐条核对） |
| V-003 | ProjectCO-2024 的论文内部细节 | `SOURCE_LEDGER.md` | 获取全文核对 | `open`（2026-11-12：`Project`/`Deliverable`/`Outcome`/`Agent` 已核实；`Actor`/`Commitment`/`Constraint` 未见，见 E-016，T-119） |
| V-004 | 方法条目 `M-EST-01`、`M-DEC-01`、`M-RISK-01`、`M-EV-01` 的更精确来源 | `knowledge/methods/registry-skeleton.md` | 获取对应章节核对 | `open`（T-004） |

### 4. 不做的事

- 不把 ERRATA 当作第二套规范——它记录更正历史，不承载规则。
- 不改写已登记条目；更正时追加新条目并引用原编号。
- 不把“待核验”表述包装成“已核验”。
- 不因为某条更正是“自己发现的”就降低登记标准——自我审查与外部评审同样登记。
