# ADR-0031: EVM 五条来源的正文核验与落点回填

- **状态**：accepted
- **裁定**：2026-12-12，人类责任方（裁定原文：「0031 与 0032 均 accept」）
- **日期**：2026-12-12
- **决策者**：人类责任方（待裁定）
- **serves_charter**：服务于 C6（知识可检索、规则可检查）与 C3（自包含）；不修改任何承诺
- **grounding_refs**：`GAO-20-195G`、`AACE-RP-82R-13`、`DOE-G-413.3-10A`（已按所引章节核验并落 `method:M-EV-01`）；`NASA-NTRS-20200000301`、`NASA-NTRS-20180001499`（已核章节但非主源，仍 `pending:T-151`，不得被引用）
- **affected_files**：`SOURCE_LEDGER.md`（五条的 `local_path` / `verification_method` / `verified_date` / `claim_mapping` / `compilation_landing` / 核验状态，以及「EVM 来源的使用条件」下的落地警告）、`knowledge/methods/registry-skeleton.md`（`M-EV-01` 的 `grounding_ref` 与 `provenance_note`）、`CHANGELOG.md`（批次 0190，标 `pending-adr`）、`TODO.md`（`T-155` 状态）

## 背景

EVM 五条来源自入表起只有章节级元数据，`local_path` 为「无」、`verification_method=authority_page`、落点为 `pending:T-151`，并被明文禁止用于任何 `grounding_ref`（`adr/0021`：`pending:T-151` 是 `CONSTITUTION.md` 2.6 条第 3 项的合法出口，正文核对并回填 `verification_method` 后才能改为真实落点）。批次 0190 在 `resources/pm/` 取得五份本地全文并逐页核验，事实如下：

| id | 题名页（机构、编号、日期） | 页数 | sha256 | 文本层 |
|---|---|---|---|---|
| `GAO-20-195G` | U.S. Government Accountability Office，GAO-20-195G，March 2020 | 517 | `fbf94cecd68e30566e4898c84aa4391aa467b24a0adc45dfd7bcb59f9fcd20ef` | 可抽取 |
| `DOE-G-413.3-10A` | DOE G 413.3-10A，Approved 3-13-12，Chg 1 (Admin Chg) 10-22-2015 | 76 | `40118da2df9dce1738a7c75715e6805dda3c3a6a977b1aa9f64eca7c4090b23c` | 可抽取 |
| `AACE-RP-82R-13` | AACE International Recommended Practice No. 82R-13（TCM Framework 7.1–7.2） | 22 | `4e0a2d3de97b89ed3f954da8fe92bdd4a0aa0dd9547a3c6e6ef022c50dbb576e` | 可抽取 |
| `NASA-NTRS-20200000301` | NASA/SP-2019-3708，2019-11-01 | 39 | `40fdcad07fba56b4f9b73c5a1ae732d9229dc8a5f70b9731e6665ea6b2dcf5a0` | 可抽取 |
| `NASA-NTRS-20180001499` | NASA/SP-2018-599，January 2018 | 70 | `c5e14e051b42ce22e02c3d11f129c2ae14362b7f7a629806b85dcb9712af2550` | 可抽取 |

核验暴露的事实与原先的主源设想不同：`AACE-RP-82R-13` 全文 `SPI`、`CPI` 零命中，没有 SV/CV/SPI/CPI 算式，EAC 只见准则 27 的编制要求而无算式与方法命名；逐条 EIA-748 准则编号只有 `AACE-RP-82R-13`（§2，PDF p5–p13）与 `NASA-NTRS-20180001499`（附录 E，p51–p55）具备；指标公式、EAC 方法与 WBS—成本映射在 `GAO-20-195G` 第 19、7、18 章最完整；数据有效性检查在 `DOE-G-413.3-10A` SECTION III/IV 与附录 D、H 最完整。若不按证据指定主源，六项能力会在多源之间产生口径分叉。

## 决定

1. **核验字段回填**：五条的 `local_path` 写 `pm/<逐字文件名>`（含空格与括号，不改名）、`verification_method=local_copy_check`、`verified_date=2026-12-12`，核验状态按实际写「本地全文已核（所引章节）」；`AACE-RP-82R-13` 另注「使用许可仍未核」。
2. **六项能力各固定一个主源，落点 `method:M-EV-01`**：① 指标定义与公式、② 偏差与绩效指数的判定用途、③ EAC/ETC 三法、⑤ WBS—成本映射 → `GAO-20-195G`；④ EIA-748 准则编号映射 → `AACE-RP-82R-13`；⑥ EVM 数据有效性检查 → `DOE-G-413.3-10A`。EAC 三法单源为 `GAO-20-195G` 第 19 章 p301–p304，**不与其他来源混用**。
3. **非主源不落点**：`NASA-NTRS-20200000301` 与 `NASA-NTRS-20180001499` 的已核章节写入 `claim_mapping` 作对照定位，`compilation_landing` 保持 `pending:T-151`。
4. **方法条目同步**：`M-EV-01` 的 `grounding_ref` 增加三条主源；`provenance_note` 写入逐能力章节定位、EIA-748 声明与别名映射（主名 PV/EV/AC，BCWS/BCWP/ACWP 为别名，见 `GAO-20-195G` 术语表 p476–p477）。`steps` 公式内容不改、不新增术语、不改 `GLOSSARY.md`。
5. **推翻一条原主源建议**：能力① 原建议 `AACE-RP-82R-13`，实测该条无算式，改由 `GAO-20-195G` 承担；理由与证据见背景与 `SOURCE_LEDGER.md` 该条 `claim_mapping`。
6. **落地警告更新**：台账「EVM 来源的使用条件」下的落地警告改为按本决定区分三条已落点与两条仍 pending，并重申「仅限各自 `claim_mapping` 所列章节」。

## 考虑过的替代方案

- **五份全部作主源并落 `method:M-EV-01`**：违反「一项能力只固定一个主源」，且 NASA 两条的 `allowed_uses` 与六项能力不逐一对应；否决。
- **只回填核验字段、落点全部保持 `pending:T-151`**：证据已取得却不落点，`T-155` 无法推进；否决。
- **以 `DOE-G-413.3-10A` 附录 B Gold Card（p47）作能力① ③ 主源**：算式最集中，但该条 `allowed_uses` 列的是 EVMS 实施与审查要求、数据有效性检查，未列指标定义与公式；且与 GAO 的 EAC 三法并存会构成跨源混用；否决。

## 结果

### 正面

- 六项能力各有唯一主源与章节页码，`M-EV-01` 的公式与主源算式一致（GAO p293 的 CPI、SPI 与 DOE p47 的 CV、SV、SPI 经代入别名后与 `steps` 一致）。
- 台账的「正文未核」限制按证据解除，但限制范围精确到章节，其余未核章节仍不得引用。
- EIA-748 原文未核验（付费）这一事实被显式保留在 `provenance_note` 与三条核验状态中。

### 负面

- `AACE-RP-82R-13` 的使用许可仍未核，若许可不允许，能力④ 的主源需更换。
- 能力⑤ ⑥ 落 `method:M-EV-01` 属于「支撑该方法既有字段」的映射（⑤→`inputs` 的归集口径；⑥→`steps` 第 8 步的数据有效性前提），并非该方法自身新增步骤；范围扩大须另开 ADR。
- 别名映射只写入 `provenance_note`，未进入 `GLOSSARY.md`，术语治理层暂未覆盖。

### 需要跟进的事项

1. 本 ADR 接受前，批次 0190 在 `CHANGELOG.md` 标 `pending-adr`，不得声称落点已生效。
2. `T-155` 转 `in-progress`：剩余为 NASA 两条的落点、别名映射是否入术语表、以及 `T-151` `compute` 算子落地后的运行期落点。
3. `AACE-RP-82R-13` 许可复核：若不可再分发，能力④ 改由 `NASA-NTRS-20180001499` 附录 E（p51–p55）承担，并同步台账与 `M-EV-01`。
4. 复核本批的章节页码（`SOURCE_LEDGER.md` 与 `M-EV-01` 的 `provenance_note`）与 PDF 实际一致。
