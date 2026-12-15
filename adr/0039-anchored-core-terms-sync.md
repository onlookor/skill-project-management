# ADR-0039: GLOSSARY A 类与 JSONL 同步落地（6 条独立条目 + provenance_note 补齐 + 来源映射补齐）

- **状态**：accepted
- **裁定**：2026-12-14，人类责任方；裁定原文「批准0039」。
- **裁定行（逐字）**：2026-12-14 人类责任方：批准0039
- **日期**：2026-12-14
- **决策者**：人类责任方
- **serves_charter**：不修改任何承诺；服务于 C1（小模型可用）与 C6（知识可检索、规则可检查）——本体条目补齐后检索通道与同步检查才有完整的数据面
- **grounding_refs**：无（治理自身的决策，不引入来源断言）
- **affected_files**：
  1. `adr/0039-anchored-core-terms-sync.md`（本 ADR，新建）；
  2. `knowledge/anchored-entries.jsonl`（末尾追加 `HumanActor`、`LegalEntity`、`AIActor`、`Contract`、`ProjectCharter`、`TailoringRecord` 6 条独立条目，10→16 行；原 10 行逐字节不动）；
  3. `GLOSSARY.md`（T-A-011–016 共 6 处 `anchored_entry` 指针清理；T-A-001–016 共 16 条 A 类补 `provenance_note` 行；第 4 节生成块仅经 `check_glossary_usage.py --write` 改变）；
  4. `SOURCE_LEDGER.md`（仅 `ISO21502-2020` 与 `PRINCE2-2023` 两块的 `claim_mapping` / `compilation_landing` 四个字段行：ISO 补 `Contract`，PRINCE2 补 `ProjectCharter`、`TailoringRecord`）；
  5. `TODO.md`（仅 T-028、T-029、T-090、T-092 四行状态列回写 `done`）；
  6. `scripts/retrieve_knowledge.py`（仅第 7 行 docstring 的「10 行」→「16 行」，不改逻辑）；
  7. `CHANGELOG.md`（末尾追加批次 0226，标「待 L1 非同源复核」）；
  8. `knowledge/glossary-usage.json`（仅 `check_glossary_usage.py --write` 产物）；
  9. `contracts/schema/knowledge-entry.schema.json`（依 2026-12-15 人类裁定纳入允许面：`relations` 白名单按字母序追加 `subclass_of`、`delegated_to`、`anchors`、`requires`、`records`、`forbids` 六键，均 `"$ref": "#/$defs/relation_value"`，其余零改动，见下方裁定补记）。

## 背景

- 因为 `knowledge/anchored-entries.jsonl` 只有 10 行（实测），`GLOSSARY.md` T-A-011–016 的 `anchored_entry` 指向的 6 个独立条目不存在（子类内联在 `Actor` 条目内；指针行位于 GLOSSARY 第 118/125/132/139/146/153 行），按 `scripts/check_glossary_sync.md` 的 S1 同步检查无法通过，T-090 所建检查项无法产出「0 错误」结果。
- 因为 GLOSSARY A 类现有 16 条均无 `provenance_note` 字段，S5 必然 fail，违反 `CONSTITUTION.md` 3.2 的形式化边界说明要求。
- 因为 `SOURCE_LEDGER.md` 中 `ISO21502-2020` 的 `claim_mapping`（第 49 行）缺 `Contract`、`PRINCE2-2023` 的 `claim_mapping`（第 83 行）缺 `ProjectCharter` 与 `TailoringRecord`，而 GLOSSARY 对应条目的 `grounding_ref` 指向这两个来源，违反 `CONSTITUTION.md` 11.6「来源 `claim_mapping` 必须包含本术语」；两来源的 `compilation_landing`（第 50/84 行）也相应缺 `knowledge:` 落点。

## 决定

为 `HumanActor`、`LegalEntity`、`AIActor`、`Contract`、`ProjectCharter`、`TailoringRecord` 6 个 A 类术语新增 JSONL 独立条目、为 16 条 A 类补齐与 JSONL 逐字一致的 `provenance_note`、补齐 `ISO21502-2020` 与 `PRINCE2-2023` 两来源的 `claim_mapping` 与 `compilation_landing`，并以此闭合 T-028/T-029/T-090/T-092 与 M6 出口 3 的同步检查落地项；不改任何现有术语定义，不改 `GRAMMAR.md` 规则、方法条目与检查器逻辑（唯一脚本改动是 `scripts/retrieve_knowledge.py` 第 7 行 docstring 的行数描述）。schema `relations` 白名单扩入六个关系键依 2026-12-15 人类裁定执行，见裁定补记。

## 考虑过的替代方案

- **维持 6 个术语内联在 `Actor` 条目、不新增 JSONL 独立条目**：拒绝理由——S1 的 `anchored_entry` 无独立条目可指，S2/S3 无法逐条校验，且不符合「T-028、T-029、T-092 合并为一次执行」的既登记要求。
- **删除 GLOSSARY A 类 6 条目的 `grounding_ref` 或将其改为「无」**：拒绝理由——`Contract` 有 `ISO21502-2020` 采购实践（7.17）、`ProjectCharter` 与 `TailoringRecord` 有 `PRINCE2-2023` 授权链与裁剪原则的真实依据，删除会丢失已登记来源锚定，且 T-029 要求补齐条目与来源映射而非降级。

## 结果

### 正面

- S1–S5 同步检查可在完整的 16 条数据面上执行并产出 `overall=pass`、0 错误，M6 出口 3 的落地项有可复查的执行记录（T-090）。
- 16 条 A 类的 `provenance_note` 满足 `CONSTITUTION.md` 3.2 的形式化边界说明；两来源 `claim_mapping` 与术语 `grounding_ref` 恢复互核一致（11.6）。
- 检索通道数据面由 10 条增至 16 条，6 个子类/锚定节点术语可被独立检索（服务 C1、C6）。

### 负面

- GLOSSARY A 类人类可读摘要与 JSONL 定义在既有 10 条上仍存在文本差异（S3 逐条记录差异供后续统一），本批不改既有定义，差异短期保留。
- 本批涉立法层支撑文件，L1 非同源复核完成前不得据本 ADR 宣称 M6 出口 3 生效。

### 需要跟进的事项

1. T-028、T-029、T-090、T-092：由本批闭合为 `done`（执行记录见 `CHANGELOG.md` 批次 0226 与 round99-exec-report.md）。
2. T-091（待补充 B 类术语）与 T-093（B 类内联定义检查）：仍 `open`，不在本 ADR 范围。
3. T-050（C1 阈值裁定）：仍 `open`，阈值归人类责任方；本批不宣称 C1 达标。

## 裁定补记（2026-12-15，停点 S4 处置）

- 停点事实：本批 8 路径改动完成后，门禁 `check_no_raw_material.py` rc=1，报 10 个 RM-SCHEMA 错误——新 6 条 JSONL 条目的 `relations` 键 `subclass_of`、`delegated_to`、`anchors`、`requires`、`records`、`forbids` 不在准入 schema `contracts/schema/knowledge-entry.schema.json` 的 `relations` 白名单（`additionalProperties: false`）内；schema 不在执行单 §0 原 8 路径允许面内，按执行单 §9/§11 停点 S4 上报（证据见 round99-exec-report.md）。
- 人类裁定（2026-12-15，选项 A）：将 `contracts/schema/knowledge-entry.schema.json` 纳入本批允许面，在 `relations` 白名单按字母序追加上述六键（均 `"$ref": "#/$defs/relation_value"`）；数据契约变更的治理依据并入本 ADR（本节），不另立 ADR；复核级别仍 L1。2026-12-14 裁定行「2026-12-14 人类责任方：批准0039」逐字保持不变（见文首裁定行）。
- 口径修订：本批提交由 8 路径扩为 9 路径，`affected_files` 已补第 9 条；执行单以末尾裁定附录同步修订，不改原文。
- 钉扎核实与实测：该 schema 不在 `scripts/spec-pins.json` 3 区段与 `scripts/checker-pins.json` 12 对象内，修改不触 pins；修 schema 后 `check_no_raw_material.py` 复跑 rc=0（368 个跟踪文件，0 错误），schema diff +18/−0（仅六键各 3 行）。
- 未采纳的替代选项（2026-12-15 选项 A 裁定，事实见 round99-exec-report.md §8；2026-12-15 人类责任方选定第 102 轮 F1 补录，批次 0228 补录）：选项 B（改 JSONL `relations` 键）——`subclass_of` 等无白名单等价键（`specialized_by` 方向相反、`instance_of` 语义不符），必然偏离执行单 §2 固定语义，构成重大偏离；选项 C（回滚本批）——放弃已完成的落地，待执行单修订后重开。均未被裁定采纳。

## 钉扎面与复核要求

- 本决策不涉及 `scripts/checker-pins.json`（12 对象）与 `scripts/spec-pins.json`（3 区段）的钉扎对象；`scripts/retrieve_knowledge.py` 不在两钉扎面内，本批仅改其第 7 行 docstring。
- 本批修改立法层支撑文件（`GLOSSARY.md`、`SOURCE_LEDGER.md`、`knowledge/anchored-entries.jsonl`）并新增治理决策，按 `AGENTS.md` 9.6 于提交后另派 L1 非同源复核；未复核前不得据本 ADR 宣称 M6 出口 3 生效，不得宣称 M6 closed。
- 本 ADR 仅引用已登记来源 `ISO21502-2020`、`PRINCE2-2023`、`ProjectCO-2024` 与既存术语，不引入未登记来源或术语；理由只登记在本 ADR，`CHANGELOG.md` 批次 0226 只记批次、文件与实测事实。
