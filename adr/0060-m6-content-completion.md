# ADR-0060: M6 内容补齐（方法条目 14 条＋术语 16 条）与两检查器最小同步

- **状态**：accepted
- **日期**：2026-12-30
- **决策者**：人类责任方
- **人类裁定（逐字）**：2026-12-30 人类责任方：补齐内容
- **裁定原文（内容）**：「补齐内容」
- **人类裁定（逐字）**：2026-12-30 人类责任方：授权同步适配
- **裁定原文（同步适配）**：「授权同步适配（推荐）」（就 r1 的 S2/S4 零写入停点选择）
- **serves_charter**：C2（表达经济性与术语沉淀）；M6（内容与出口）
- **grounding_refs**：无新增外部来源（知识层通用方法学条目与术语定义；不新增 `SOURCE_LEDGER.md` 条目）；14 条方法 `grounding_ref` 指向 `PMBOK8-2025`（`SOURCE_LEDGER.md` active 条目）仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述
- **affected_files**（本批实际改动路径，恰 10 个）：
  1. `adr/0060-m6-content-completion.md`（本 ADR，新建）
  2. `knowledge/methods/registry-skeleton.md`（方法条目 8→22，格式注释枚举补全，待填充类别清空）
  3. `GLOSSARY.md`（新增 16 术语，第 6 节待补充清空，生成段重渲染）
  4. `knowledge/glossary-usage.json`（由 `check_glossary_usage.py --write` 恰 1 次重生成）
  5. `scripts/retrieve_knowledge.py`（仅头注 1 行「方法条目（8 条）」→「方法条目（22 条）」）
  6. `scripts/check_unusable_at_small_scale.py`（最小同步：方法 ID 唯一校验；冻结表校验前 16 术语行序＋8 冻结方法顺序不变）
  7. `scripts/check_concept_bridges.py`（仅 `SOURCE_LOCK_SHA256` 按原算法重冻一次，docstring 一句）
  8. `scripts/README.md`（仅 check_unusable_at_small_scale.py 与 check_concept_bridges.py 两行说明）
  9. `TODO.md`（T-020–T-027 与 T-091 状态改 done；T-254 状态改 dropped；文末追加 T-306）
  10. `CHANGELOG.md`（仅文末追加批次 0333 块）
- **supersedes**：不回改 ADR-0042、ADR-0053、ADR-0054、ADR-0057、ADR-0058；仅在 ADR-0042 §4 通道下按本次人类明确授权执行同步适配

## 决定

### 1. 内容补齐（知识层）

- 方法条目：`knowledge/methods/registry-skeleton.md` 方法条目由 8 条扩至 22 条，新增 14 条（`TODO.md` T-020–T-027 状态改 done），10 字段同构（`method_id`、`method_name`、`category`、`when_to_use`、`steps`、`inputs`、`outputs`、`scale_applicability`、`grounding_ref`、`provenance_note`），`when_to_use` 均为单句条件句，`steps` 均为 3–7 步单句列表；`category` 枚举补全为 `estimation | decomposition | risk | earned_value | procurement | stakeholder | communication | charter | quality | status`，待填充类别清空。
  - M-EST-02 类比估算（`estimation`）／M-EST-03 参数估算（`estimation`）／M-EST-04 自下而上估算（`estimation`）
  - M-DEC-02 按阶段分解（`decomposition`）／M-DEC-03 按地理分解（`decomposition`）
  - M-RISK-02 蒙特卡洛模拟（`risk`）／M-RISK-03 决策树分析（`risk`）
  - M-EV-02 燃尽图（`earned_value`）／M-EV-03 累积流量图（`earned_value`）
  - M-PROC-02 合同类型选择（`procurement`）
  - M-STK-01 权力-利益矩阵（`stakeholder`）
  - M-COM-01 沟通计划编制（`communication`）
  - M-QUAL-02 质量审计（`quality`）／M-QUAL-03 因果图（`quality`）
- 术语：`GLOSSARY.md` 新增 16 术语（`TODO.md` T-091 状态改 done），第 6 节「待补充」清空，不生造未决术语：
  - B 类（框架自创机制术语）：`T-B-021` `merge: append`、`T-B-022` `immutable`；定义与 `contracts/resolver.md` 实际合并语义一致。
  - C 类（规格定义技术术语／编译域执行失败分类）：`T-C-016` `checker_error`、`T-C-017` `input_missing`、`T-C-018` `schema_mismatch`、`T-C-019` `rule_status_unknown`；定义与 `spec/methods/deterministic-checker.md` 第 8.2 节一致。
  - D 类（治理术语）：`T-D-025` `proposed`、`T-D-026` `accepted`、`T-D-027` `retired`；定义与 `CONSTITUTION.md` 第 4 条 ADR 状态及 `spec/COMPILATION_METHODS.md` 方法状态语义一致。
  - E 类（通用行业缩写）：`T-E-011` `SLA`、`T-E-012` `SLO`、`T-E-013` `RPO`、`T-E-014` `RTO`、`T-E-015` `CI/CD`、`T-E-016` `API`、`T-E-017` `IDL`；`grounding_ref` 均为「无（行业通用缩写，非本技能规则锚定）」，按 T-091 治理路径 E 类走 CHANGELOG。
- 术语使用位置：由 `scripts/check_glossary_usage.py --write` 恰 1 次重生成 `GLOSSARY.md` 生成段与 `knowledge/glossary-usage.json`；因 `CHANGELOG.md` 须同时满足不超过 524288 字节的体积阈值，批次 0333 块最终收敛后，按 `check_glossary_usage.py` 同一生成函数在内存重算并同步两份生成物（未再次调用 `--write`），生成结果与生成器输出逐字一致；只读复核 `rc=0`（122 术语/1532 位置/25 警）。

### 2. 同步适配决定（人类本次明确授权）

- 依据：r1 停点文件 STOP-batch0333-S2-registry-gate-conflict.json（仓库外证据）记录 `scripts/check_unusable_at_small_scale.py` 将方法数硬编码为 8 导致失败。本批人类责任方决定「授权同步适配（推荐）」，构成 ADR-0042 §4 通道下本次明确授权，仅限本批一次，不转授权；不回改 ADR-0042、ADR-0053、ADR-0054、ADR-0057、ADR-0058。
- `scripts/check_unusable_at_small_scale.py`（最小同步，逻辑不变）：
  1. 文档字符串补充批次 0333（ADR-0060）冻结基准不变与新增方法不得带标记的说明，其余原句保留。
  2. `knowledge_sources()` 移除「方法块数须等于 8」的硬断言，改为校验方法 ID 唯一；方法条目的 `status` 不得含 `unusable_at_small_scale` 标记，汇总口径按全部方法块。
  3. `check_frozen()` 核冻结表：`terms` 必须等于 `FROZEN_ENTRY_HITS` 前 16 键；冻结方法键＝后 8 键；8 个冻结方法须全部存在且相对顺序不变；其余汇总、`flagged` 复算、`total==2`、合计 48/48 与 `flagged` 须为空集等逻辑不变。
  4. `main()` 的 `marked = marked_onto | marked_methods` 与 `missing/extra` 差集检查不变。
  - 结果：冻结基准 24 条目不变（16 术语＋8 冻结方法），新增 14 方法不带标记；检查器仍不调用检索、不重跑、不写文件。
- `scripts/check_concept_bridges.py`（最小同步，表锁／逻辑不变）：
  - 仅按原算法（anchored-entries.jsonl 的 term＋definition＋label_zh 与方法块 method_name、when_to_use、steps、inputs、outputs）对 22 条方法重冻语义源锁一次：`SOURCE_LOCK_SHA256` 由 dbafb271c4896b0126be2f5e00e5838eabd18c820b15b2ae77925009c7b9d538 更新为 48210c952ae1cc4507b12565c2039d75cae239482c9fe77e95a645a4f782e3ec；docstring 增补一句说明。
  - `TABLE_SHA256` 不变、`knowledge/concept-bridges.jsonl` 逐字节不变、解析／合并／匹配逻辑不变。
- 两检查器均非门禁、不进 `scripts/checker-pins.json` 与 `spec` 锁；`scripts/README.md` 仅更新这两行说明（行位不变）。

## 来源与边界

- 14 条方法为通用方法学知识层条目，`grounding_ref` 指向 `PMBOK8-2025` 仅作原则层一致性检查，不宣称 PMBOK 原文包含本条目的步骤表述；更精确来源锚定未完成/待补（T-020–T-024 对应 T-004/T-002；T-025–T-027 来源待定未解，不宣称具体来源）；T-002、T-004、T-094 等来源补强工作项仍按 `TODO.md` 跟踪。
- 不新增任何未登记外部来源；不引入长段外部原文引用；16 术语定义与仓库实际使用一致。
- 本批不改 C1 限定口径、检索算法、阈值 0.9、口径甲、top-3、分层口径、默认值、任何测试集与标记；不运行检索／计分／重跑；不宣称语义检索、不宣称 M6 closed（T-093 仍 open）、不关闭 T-093；不宣称通过／生效／达标。
- 不回改 ADR-0057、ADR-0058 与任何历史 CHANGELOG 档案记录；历史「T-254 保持 open」为记录时点陈述（T-254 终止另见 `adr/0059-t254-termination.md`）。

## 后果

- 方法条目 22 条、术语 122 条；`glossary-usage` 生成段与 JSON 由唯一一次 `--write` 捕获全部使用位置。
- 冻结基准 24 条目继续有效，新增方法不参与 C1 标记判定；如未来再扩充方法或改方法语义字段，须按 ADR-0042 §4 通道另行取得人类授权。
