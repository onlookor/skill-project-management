## 辅助脚本

**性质**：本目录存放技能的辅助检查脚本及其规格。除 `check_glossary_sync` 仍为规格（实现登记于 `TODO.md` T-090）外，本目录列出的检查器均已实现且可直接运行。

### 脚本清单

**批次 0170（ADR-0029 甲一）起**，提交前门禁固定 **5 条**（见下表与 `.githooks/pre-commit`）；其余检查器退出门禁，转**维护期按需**运行，对应脚本一律保留。钉扎面：`checker-pins.json` 登记 **14 个对象**（含 `.githooks/pre-commit`、`.githooks/commit-msg`、`.githooks/pre-push`）；`spec-pins.json` 只钉 **3 个运行期契约区段**（`contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、`runtime/artifacts/deviation-report.schema.json`），其余规格区段（含 `AGENTS.md` 3.5）退出钉扎、转人工审阅。**新增运行期契约 schema 必须人工加入 `check_spec_pins.py` 的 `SECTIONS` 并登记 `spec-pins.json`；检查器自本批起不再自动发现 schema**（默认模式 rule 2 已整段删除）。责任方：人类责任方（改动者同批登记并安排非同源复核）。触发条件：新增或改动运行期契约 schema。

#### 门禁 5 条（`.githooks/pre-commit` 固定顺序）

| 脚本 | 用途 | 规格文件 | 实现状态 |
|---|---|---|---|
| `test_pm_runtime.py` | 运行期解释器与七能力正反例自测（批次 0095 起为门禁第 1 条） | 无独立规格（运行期事实源见 `runtime/`） | 已实现 |
| `check_no_raw_material.py` | 按目录分区执行原始资料准入（`CONSTITUTION.md` 第 13.3 条）：未归类路径 fail-closed；数据区必须过 schema 与字段配额；散文区只执行硬约束；本体区按 13.6 的谓词分档。形态推断判据（行长/行数/句末标点/空格比例）已退役 | `CONSTITUTION.md` 第 13 条、`spec/ACCESS_ZONES.md` | 已实现 |
| `check_checker_pins.py` | 检查器绑定：以 `scripts/checker-pins.json` 的 `scripts` 键为**唯一作用域**（批次 0170 起 12 个对象；批次 0232 起 14 个对象，增 `.githooks/commit-msg` 与 `.githooks/pre-push`，含本脚本与 `.githooks/pre-commit`），比对登记哈希与工作区对象；**不再 `git ls-files` 全仓枚举，`--write` 也不自动新增键**，维护期脚本未钉扎（信息行不计错误）。例外登记表 `scripts/no-review-declarations.json` 不在内容钉扎面内（ADR-0026：派生物钉状态不钉内容），由 `check_ledger_invariant.py` 校验键集合不变量。改动须 `--write --basis`：`basis` 只接受两类——五要素齐全的非同源复核记录（`复核产物：` 在仓库外真实存在、`sha256：` 实算一致、`复核基线：` 是 `HEAD` 的祖先提交且**该基线处的对象内容与当前工作区字节一致**、`区段：` 精确等值且只一条、结论词后只能是行尾或 `；`/`。`），或固定字面量 `无复核声明（不构成认可，不放行）`。**后者可写入但不放行**：默认模式仍退出 1，只能走 `--no-verify`（`AGENTS.md` 3.5.3）。任何自由文本一律拒绝（退出 2）。默认模式还交叉校验登记表，并校验验收快照 `validation/pinned/checker.py` 与工作区副本一致（漂移检测，不是权限分离）。负例见 `test_checker_pins.py` | `adr/0014-validation-chain-self-attestation.md`、`adr/0026-ledger-invariant-not-content.md`、`AGENTS.md` 3.5.3 | 已实现 |
| `check_spec_pins.py` | 规格区段绑定：硬编码 `SECTIONS` **3 个运行期契约区段**（`contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、`runtime/artifacts/deviation-report.schema.json`），区段清单与数量以 `scripts/spec-pins.json` 登记为准；**不再自动发现 `contracts/schema/` 下文件**（默认模式 rule 2 已整段删除，ADR-0029），新增运行期契约 schema 须人工加入 `SECTIONS` 并登记。`AGENTS.md` 3.5 及其余规格区段已退出钉扎、转人工审阅。区段新增或改动须 `--write --basis`，`basis` 与 `check_checker_pins` 同一标准（五要素 + 基线须为 `HEAD` 祖先 + **基线处的同一区段文本与当前一致** + 结论词后只能行尾或 `；`/`。`，仓库内转录件只作索引）；或固定字面量 `无复核声明（不构成认可，不放行）`——可写入但不放行，只能 `--no-verify`（`AGENTS.md` 3.5.3）。**改动留痕**：每个登记项持内容锚 `anchor`；内容变动时 `--write` 只追加 `history`（`section`/`path`/`from`/`to`/`reason`/`at`/`commit`/`summary`，旧指纹永不丢弃），basis 为无复核字面量时还必须显式 `--change-reason`，否则 rc=2；`evaluate` 核对历史链，无复核声明下的变更以“已变更 N 次”持续报错。负例见 `test_spec_pins.py`（SP37–SP40 覆盖内容锚与变更历史） | `adr/0014-validation-chain-self-attestation.md`、`adr/0029-pin-shrink-and-release-path.md`、`AGENTS.md` 3.5.3 | 已实现 |
| `check_ledger_invariant.py` | 台账不变量（ADR-0026）：`no-review-declarations.json` 的 `checker` / `spec` 两组键集合必须恰好等于两个 pins 中 basis 仍为 `无复核声明（不构成认可，不放行）` 的对象集合；多一条、少一条、组别错位都报差集（具体键名与方向）。不读台账内容哈希、不要求复核产物。退出码：0 一致；1 不一致；4 程序自身不可用（pins 或台账缺失/不可解析/条目缺字段）。`--self-test` 内置正负例（一致/多/少/错位/缺字段/缺失/不可解析） | `adr/0026-ledger-invariant-not-content.md` | 已实现（已登记进 checker-pins） |

#### 维护期按需（退出门禁，对应脚本一律保留）

| 脚本 | 命令 | 原用途 | 运行时机 |
|---|---|---|---|
| `check_state.py` | `python3 scripts/check_state.py` | 以 `git ls-files` 核对 `STATE.md`（漏登/悬空/非法状态），核对 `manifest.json` ↔ 最新 annotated tag、识别 `Release-Target` 待发布声明（批次 0186，T-129）。**自批次 0170 起不再复跑维护期或门禁检查器**（解耦，ADR-0029），仍是 D5 发布证据的 rc=0 来源 | 改动 `STATE.md`/`manifest.json`/发布点后；提交前手工 |
| `check_anchors.py` | `python3 scripts/check_anchors.py` | 全仓锚点校验（禁行号 locator、可解析、`grounding_ref`/`source_id` 指向 active 来源、指纹未漂移）；扫描基准为 git 跟踪文件，dist/ 等未跟踪/gitignore 路径不参与（批次 0210）；规格 `spec/ANCHOR_SPEC.md` | 改动规则/来源锚点后（`--write-baseline` 重冻） |
| `check_ledger_landings.py` | `python3 scripts/check_ledger_landings.py` | `SOURCE_LEDGER.md` active 来源编译落点存在性（`CONSTITUTION.md` 2.6）+ `review` 复审记录校验 R1–R8（`adr/0037`，批次 0210） | 改动来源落点或 review 记录后 |
| `check_three_table.py` | `python3 scripts/check_three_table.py` | 三表机械对照（正文 ↔ 判定列 ↔ schema），ADR-0013 交付物；**自批次 0170 起不再被 pre-commit 与 `check_state.py` 调用**，转维护期 | 改动规则/判定列/输入 schema 后 |
| `check_coverage_gate.py` | `python3 scripts/check_coverage_gate.py` | 覆盖闸门（`coverage.json` 正负例归属与原因码，ADR-0014） | 改动 `coverage.json`/子句后 |
| `check_glossary_usage.py` | `python3 scripts/check_glossary_usage.py` | 术语使用位置基线 `knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节位置表（`AGENTS.md` 5bis.1） | 新增/删除/移动文件后 `--write` 同批提交 |
| `check_inline_terms.py` | `python3 scripts/check_inline_terms.py` | B 类机制术语在 `GRAMMAR.md`、`spec/` 全局首次出现处的内联定义或 `GLOSSARY.md#term_id` 指向检查（批次 0334 按 T-093 建立；非门禁、不进 pins、不接钩子；`--root` / `--self-test`） | 术语/规范文档变更后或发布点前手工 |
| `check_method_registry.py` | `python3 scripts/check_method_registry.py` | T-071 方法注册表与声明文件一致性（5 项判定：spec 路径/名称标识/状态/scope 字母集合/启用字段；批次 0221，非门禁、不进 pins） | 方法登记/声明文件变更后 |
| `check_method_p6.py` | `python3 scripts/check_method_p6.py` | T-072 META 第 4 条 11 节标题与 P1–P6 覆盖（论证块阈值 ≥40 非空白字符；批次 0221，非门禁、不进 pins） | 声明文件变更后 |
| `check_changelog_archive.py` | `python3 scripts/check_changelog_archive.py <归档批的父提交> <截止批次>` | CHANGELOG 滚动归档的字节守恒五项核对（`AGENTS.md` 3.1「滚动归档」） | 每次归档后 |
| `check_gap_ledger.py` | `python3 scripts/check_gap_ledger.py` | 缺口台账核查；**已冻结（ADR-0028）**，仅作历史核查工具 | 历史核查手工 |
| `check_dependency_pins.py` | `python3 scripts/check_dependency_pins.py` | 外部校验依赖三重指纹（版本/wheel sha256/安装树，ADR-0019） | 升级依赖后（`--write --artifact`） |
| `check_clause_basis.py` | `python3 scripts/check_clause_basis.py` | 条款依据逐字提取比对（`spec/clause-registry.json`）；只证文字一致，不证语义覆盖 | 改动条款/源文件后（`--write`） |
| `check_runtime_objects.py` | `python3 scripts/check_runtime_objects.py --check` | 运行期对象清单校验（E01–E08/W01–W03，**仍钉扎**） | `runtime/` 事实源变更后手工 |
| `validate_ontology.py` | `python3 scripts/validate_ontology.py --matrix` | `rdflib`+`pyshacl` 校验本体与 24 条 SHACL 形状（可选依赖） | 改动本体后 |
| `config_codes.py` | `python3 scripts/config_codes.py --self-check` | 配置层错误分类与配置摘要、配置 schema 四条设计约束自核 | 改动配置 schema 后 |
| 原型快检（6 扫描） | `python3 validation/checker-prototype/checker.py --quiet` 及 `--aggregation-order`/`--missing-key-sweep`/`--null-sweep --quick`/`--nested-missing-sweep`/`--enum-sweep` | T-107 最小原型 69 条样例与关键扫描 | 改动原型/子句后 |
| `check_glossary_sync` | —（未实现，T-090） | `GLOSSARY.md` A 类条目与 `knowledge/anchored-entries.jsonl` 定义一致性 | 实现后 |
| `check_unusable_at_small_scale.py` | `python3 scripts/check_unusable_at_small_scale.py` | `unusable_at_small_scale` 标记与 C1 阈值 0.9 分层口径一致性（第 10 套验收集一次性冻结基准：24 条目 2/2 判定表；读取 `knowledge/fresh10-testset.jsonl`、两条知识数据源与 `CHARTER.md` C1 当前状态；不调用检索、不重跑第 10 套；批次 0238 建立、0242 并集口径、0331 改分层冻结基准口径，非门禁、不进 pins）；0333 按 ADR-0060 允许方法库扩充（冻结 24 条目不变、新增方法不得带标记） | 标记/阈值/验收记录变更后或发布点前手工 |
| `check_concept_bridges.py` | `python3 scripts/check_concept_bridges.py` | 概念桥接表 schema/排序/唯一性/来源白名单/证据逐字回指/表 sha256 与语义源锁一致性（批次 0245 建立，ADR-0042 冻结锁；非门禁、不进 pins、不接钩子；0333 按 ADR-0060 随方法条目 8→22 重冻语义源锁一次（表锁/逻辑不变）；`--root` 支持副本负例） | 桥接表/label_zh/语义源变更后或发布点前手工 |

#### 维护期核查清单

- **触发型**：上表各行按「运行时机」列同批运行；责任方＝执行方；rc 逐条写进回执。
- **周期型**：每个发布点前（打 annotated tag 的那个提交之前）对上表**全部行**逐条运行一次（`check_glossary_sync` 未实现，记「不适用」）；责任方＝执行方运行、人类责任方核对；结果表逐条记入发布批次的 CHANGELOG 条目。
- **退出门禁的 18 个规格区段**：自批次 0170 起无机械指纹核查，变更走人工审阅与 ADR 通道，不设周期项。区段清单（18 个键）：

```
GRAMMAR.md
spec/methods/deterministic-checker.md#A.2
spec/methods/deterministic-checker.md#A.1
spec/CHECKER_INPUT_SCHEMA.md
AGENTS.md#3.5
validation/checker-prototype/coverage.json
contracts/schema/knowledge-entry.schema.json
contracts/schema/pilot-conflict.schema.json
contracts/schema/pm-slot-contract.schema.json
contracts/schema/package-manifest.schema.json
contracts/schema/ontology-fixtures-manifest.schema.json
contracts/schema/pilot-artifact.schema.json
contracts/schema/pilot-id-map.schema.json
spec/ACCESS_ZONES.md
spec/D6_REBASELINE_PROPOSAL.md
AGENTS.md#1bis
GLOSSARY.md#T-F-015
spec/clause-registry.json
```

- **新增运行期契约 schema**的人工登记责任句已在 0170 写明，本处只引用，不重复。

数据文件（非检查器）：`anchor_baseline.json`（`check_anchors.py` 指纹基线，`rule:*` 与 `source:*`，内容变更后重冻，规格 `spec/ANCHOR_SPEC.md` 第 5 节）；`no-review-declarations.json`（钉扎面无复核例外登记表，`checker`/`spec` 两分区，每项 `reason`/`missing_review`/`due`/`owner`/`todo`；**本身不纳入内容钉扎**，ADR-0026，键集合不变量由 `check_ledger_invariant.py` 校验，改表须与对应 pins 改动同批提交；通道规则见 `AGENTS.md` 3.5.3 / 3.5.2）。

构建工具（非检查器）：`build_dist.py`（技能分发包构建，批次 0208）。从 `git ls-files` 白名单复制文件到 `dist/`，在 dist/ 内生成场景索引 LOADSET.md、配置模板 runtime-config.template.json（旁附同名 .md 说明）与构建指纹 dist-manifest.json（含逐文件 sha256 与 source_commit）；`python3 scripts/build_dist.py` 构建（幂等），`python3 scripts/build_dist.py --check` 校验既有 `dist/` 与重新构建逐字节一致（漂移 rc=1）。产物 `dist/` 已 gitignore，不入库；**不入门禁、不入钉扎面**，模板生成时以 `contracts/schema/runtime-config.schema.json` 与 `scripts/config_codes.py` 的 `CFG_IDS` 交叉断言。

### 测试脚本与执行入口

`scripts/test_*.py` 是检查器的负例/正例测试。**批次 0170（ADR-0029 甲一）起**，门禁只固定 5 条命令，其中 `test_pm_runtime.py`（运行期解释器与七能力正反例自测）为门禁第 1 条；其余测试退出钩子，转维护期按需运行（改动对应检查器后手工跑）。本仓库无 CI 配置。

| 测试 | 对应检查器 | 接入情况 |
|---|---|---|
| `test_pm_runtime.py` | 运行期解释器（七能力） | 门禁第 1 条（批次 0095 起） |
| `test_checker_pins.py` | `check_checker_pins.py` | 维护期（批次 0170 退出钩子） |
| `test_dependency_pins.py` | `check_dependency_pins.py` | 维护期（批次 0170 退出钩子） |
| `test_spec_pins.py` | `check_spec_pins.py` | 维护期（批次 0170 退出钩子） |
| `test_coverage_gate.py` | `check_coverage_gate.py` | 维护期（批次 0170 退出钩子） |
| `test_check_table_mutations.py` | `check_three_table.py` | 维护期（批次 0170 退出钩子） |
| `test_state.py` | `check_state.py` | 维护期（改动 `check_state.py` 后手工） |
| `test_method_consistency.py` | `check_method_registry.py` | 维护期（5 变异负例；改动 `check_method_registry.py` 后手工，批次 0221） |
| `test_method_p6.py` | `check_method_p6.py` | 维护期（4 变异负例；改动 `check_method_p6.py` 后手工，批次 0221） |
| `validate_ontology.py --matrix` | 本体与负例样例 | 维护期（缺 `rdflib`/`pyshacl` 时退出 2，按“无法评估”阻断） |

`validate_ontology.py --matrix` 的依赖按 `scripts/dependency-pins.json` 登记版本、wheel sha256 与逐文件安装树；缺依赖不是“跳过”，而是阻断。

### 运行方式

```
python3 scripts/check_state.py
python3 scripts/check_ledger_landings.py
python3 scripts/check_anchors.py
python3 scripts/check_no_raw_material.py
python3 scripts/check_gap_ledger.py
python3 scripts/check_gap_ledger.py --self-test
python3 scripts/check_three_table.py
python3 scripts/check_coverage_gate.py
python3 scripts/check_checker_pins.py
python3 scripts/check_ledger_invariant.py
python3 scripts/check_ledger_invariant.py --self-test
python3 scripts/check_dependency_pins.py
python3 scripts/check_spec_pins.py
python3 scripts/config_codes.py --self-check
python3 scripts/check_glossary_usage.py
python3 scripts/validate_ontology.py --matrix
```

**外部依赖**：仅数据区 schema 校验使用 `jsonschema`（ADR-0019）。安装、取 wheel 与核对：

```
python3 -m pip install --user jsonschema==4.26.0
python3 -m pip download --no-deps --no-cache-dir jsonschema==4.26.0 -d ~/.local/share/pm-governance/wheels
python3 scripts/check_dependency_pins.py
```

`check_dependency_pins.py` 退出码：`0` 通过；`1` 版本、安装树或分发产物指纹不符；`2` 依赖缺失、分发产物缺失、分发产物存在但不可读取或逐文件数据不可核对，或 `scripts/dependency-pins.json` 不可解析——按“无法评估”处理，不得视为通过（同一次运行既命中“指纹不符”又无法核对逐文件数据时，按 `2` 处理）。wheel 不提交进 git；`JSONSCHEMA_WHEEL=<wheel>` 可覆盖默认目录。升级依赖必须同批 `--write --artifact <wheel>` 记录新 sha256。

`check_gap_ledger.py` 退出码：`0` 通过；`1` 结构非法或存在到期未裁定（含规则/判定文件与台账未同批暂存）；`2` 台账或方法注册表无法解析。输出首行给出总数、`open`/`closed`、按级与到期计数、核查矩阵 `consistent` 比例。`--staged` 原用于 pre-commit，ADR-0028 冻结后不再接入钩子；独立运行时省略该参数。只有 `open` 缺口必须被核查矩阵引用——`closed` 缺口已记录处置出口，不再锚定矩阵，否则矩阵永远无法达到撤除条件要求的 17/17 `consistent`。

`check_three_table.py` 退出码：`0` 通过；`1` 对照失败（规则未映射到 `check_id`、`check_id` 无判定行或无 schema 输入域、子句未被引用、机制术语未定义、判定列含叙述性短语、G-B1 写了枚举条件、G-B2#1 未写枚举、原因码未在 schema 定义或与子句不一致）；`2` 三张表之一无法解析。输出首行给出规则数、`check_id` 数、子句数与 schema 输入域数；失败时逐条列出关系与对象。它是 ADR-0013 的交付物；**自批次 0170（ADR-0029）起退出 pre-commit 与 `check_state.py` 调用链**，转维护期按需运行（改动三表后手工），失败仍阻断该次手工核查。**它不保证语义闭合**：绿字只表示结构、枚举、子句归属与原因码映射一致；规则正文是否被子句忠实表达，仍须由非同源复核或人工逐条签收（`AGENTS.md` 3.6.6）。

`check_glossary_usage.py` 退出码：`0` 通过（零使用术语只输出警告）；`1` 校验失败（基线中的位置不存在、行号越界、该行不含术语、生成块被手改、术语集合与 `GLOSSARY.md` 不一致）；`2` 无法解析 `GLOSSARY.md` 或基线。`--write` 重生成基线与生成块，位置按 `path:line` 排序且幂等。新增、删除、移动文件或改行后必须 `--write` 并与改动同批提交；该检查器与缺口台账不是平行机制——它只做引用完整性核对，不承担语义裁定。

`validate_ontology.py` 退出码：`0` 通过；`1` 出现非预期结果（本体不通过或某条形状未被 fixture 判出）；`2` 缺少 `rdflib`/`pyshacl` 或结构无法解析——此时必须报“无法评估”，不得视为通过。

`check_state.py` 退出码：`0` 通过（开发态下“HEAD 领先于 tag”只输出警告）；`1` 存在错误（逐条列出）；`2` `STATE.md` 或 `manifest.json` 结构无法解析、缺少字段、`release_state` 非法，或不在 git 仓库中。`release_state` 缺失按 `released` 严格处理；`development` 不豁免 tag 名、版本号、annotated 与祖先关系判断。默认模式同时识别 HEAD 提交信息中的 `Release-Target: <tag>` 待发布声明：与 manifest 一致且目标 tag 尚未创建时只输出警告，目标 tag 已存在却不指向 `HEAD` 仍报错。`--declaration-file <path>` 为提交阶段入口（供 `.githooks/commit-msg` 调用），只核对给定提交信息文件中的声明——无声明即 `rc=0` 且不输出阻断信息；声明与 manifest 不一致、目标 tag 已存在、或带 `Hook-Bypass: release-bootstrap` / `Hook-Bypass-Verified:` 即 `rc=1`。

发布路径自批次 0186（T-129）起改为 `Release-Target` 待发布声明 + `.githooks/commit-msg`（提交阶段）+ `.githooks/pre-push`（推送阶段），发布提交不再使用 `--no-verify`；发布引导 trailer 已随通道撤除（批次 0186）；`pin-review-debt` trailer 仍由 `check_state.py` 按 HEAD 快照核对（批次 0187 起明确限定为该取值）。`pin-review-debt` 的留痕规则仍适用（`AGENTS.md` 3.5.1 / 3.5.3，撤除条件见 3.5.2 与 `TODO.md` T-149），历史提交里的 `release-bootstrap` trailer 保留、不追溯。

`check_ledger_landings.py` 退出码：`0` 通过（可有待落点警告与 R6/R7 复审警告）；`1` 存在错误（含 R1–R5 复审记录错误）；`2` 登记表结构无法解析。R1–R8 规则清单见脚本头注（依据 `adr/0037`）：R7 只报警告不升级——pending 未签署在日常开发中是合法状态，发布点判定属 D3④/`check_state.py` 路径。

`check_anchors.py` 退出码：`0` 通过（可有警告/提示）；`1` 存在错误；`2` 结构或基线无法解析。规则/来源被有意修改后，用 `--write-baseline` 重冻基线，并把基线变更与内容变更同批提交。`--root` 可指向副本，用于插行负例演练。扫描与文件名回退解析以 `git ls-files` 跟踪集为基准（对齐 `check_no_raw_material.py`）；非 git 目录的 `--root` 副本回退为全量 rglob。

`check_no_raw_material.py` 退出码：`0` 通过；`1` 发现违规（逐条列出规则码与位置，提交应被阻断）；`2` 无法评估——不在 git 仓库中，或 `spec/ACCESS_ZONES.md` 的归区表/准入登记表缺失、不可解析，或 `jsonschema` 无法导入。导入成功但运行时行为探测失败不属于退出 2：它按逐文件 `RM-SCHEMA`/`RM-SCHEMA-LINT` 报错并整体退出 1（实测 24 条），两者都不视为通过。`--self-test` 只返回 `0/1`：全部用例为合成数据，不依赖本地 PDF 资源，不存在“无法评估”分支，也不存在把“无法评估”当成通过的路径。判定按目录分区执行（`CONSTITUTION.md` 13.3，归区表 `spec/ACCESS_ZONES.md`）：

| 规则码 | 判定 |
|---|---|
| `RM-ZONE` | 路径未归区（fail-closed，D-1）；或区的扩展名与文件形态不符（O 区非本体序列化、P 区非散文、C 区非代码/配置） |
| `RM-MAGIC` | 文件头是 PDF/ZIP/GZIP/PNG/JPEG/GIF/TIFF/RAR/7Z/PostScript/OLE/DjVu（先于扩展名判断，改名无效） |
| `RM-EXT` | 被跟踪文件扩展名属于文档/电子书/扫描件/压缩包 |
| `RM-BINARY` | 出现 NUL 字节或无法按 UTF-8 解码 |
| `RM-SIZE` | 单文件超过 512 KiB |
| `RM-CONTROL` | 出现除制表符/换行外的 C0 控制字符 |
| `RM-MOJIBAKE` | 出现 U+FFFD 替换字符 |
| `RM-BASE64` | 出现 256 字符以上的 base64 形态长串，或 64 字符以上且解码后是已知二进制魔数（全区分） |
| `RM-SCHEMA` | 数据区文件未在准入登记表登记；解析失败；未知键、必填/类型/枚举不通过；schema 文件缺 `$schema`/`type`；schema 未通过官方元 schema；schema 内含无法解析的本地 `$ref`；缺少 `jsonschema`（导入失败）时按“无法评估”退出 2，导入成功但运行时行为探测失败时逐文件报本码、整体退出 1，不降级为跳过。**指针由本仓库恢复**（`additionalProperties` → `$.x`、`$.a.x`；`propertyNames` → `$.m.<键>`），**消息文本取自库的英文诊断**（`oneOf` 另加中文前缀） |
| `RM-FIELD` | 数据区字段超长或模式不符；按 schema 的 `x-prose-fields` 逐路径计量超上限（数组元素按出现值分别计量）；单条散文字段总和超过 `x-prose-budget`；单文件散文字段合计超过 32 KiB；集合字段超过 `maxItems`；`relations` 超过 `maxProperties` |
| `RM-SCHEMA-LINT` | schema 自身不完整：数组缺 `maxItems`/`items`（`items` 不接受 `true`/`false` 或元组）、字符串缺 `maxLength`（`enum`/`const` 不豁免）、对象缺 `additionalProperties: false`（或 `maxProperties` + `propertyNames` 映射）、关键字不在支持白名单、使用未支持的关键字、`$ref` 与同级断言关键字并用、`$ref` 指向不存在的 `$defs`、`pattern` 超过 512 字符（只限长度，不做回溯形态启发式）、嵌套超过 64 层（深嵌套 RecursionError）、`x-prose-fields` 路径在 schema 结构中解析不到、未通过官方元 schema |
| `RM-ONTO-HEADER` | 本体文件（`.ttl`/`.nt`/`.n3`/`.owl`/`.rdf`/`.jsonld`）前 40 行缺少 `self-authored`、`source_id:` 或 `source_pages:` 头注释（`source_pages` 取页码范围或 `n/a`；声明 `n/a` 时还须有 `source_pages_basis:`，缺该项同样按本码阻断） |
| `RM-ONTO-LITERAL` | 本体文件的 `skos:definition`/`rdfs:comment`/`dcterms:description` 字面量超过 2000 字符，或其他字面量超过 400 字符 |
| `RM-ONTO-COMMENT` | 本体文件的单行 `#` 注释超过 800 字符 |
| `RM-ONTO-PAGESEQ` | 页码序列转储：连续 12 行以上页码三元组（`ex:pN pm:page N .`）、12 个以上逗号分隔页码、或 12 个以上裸页码数字。真实 TTL 的最长连续三元组为 1 行，故对 5 份真实文件召回 0；299 行三元组转储与裸数字转储均命中（实测见 `spec/ACCESS_ZONES.md` 第 6 节） |
| `RM-ONTO-PROVENANCE` | 按块核对：含定义谓词、页码定位或 `dcterms:source` 的块必须交代来源与页码——术语级（`dcterms:source` / `pm:sourcePage` 等）或文件头统一声明（`source_id` / `source_pages`）。头注释写 `source_pages: n/a` 但正文含页码值 → 声明矛盾，阻断；`n/a` 未附可机械核验的 `source_pages_basis:`（非空、非占位符、含仓库内真实存在的 `adr/NNNN-*.md` 引用且另有自写理由）→ 视为页码未交代，阻断 |
| `RM-LONGLINE` | P/C 区单行超过 8192 字符 |
| `RM-QUOTE` | P 区单条引用超过 400 字符，或连续引用块超过 800 字符 |
| `RM-DOTLEADER` | P/O 区单行出现 30 个以上连续点（目录转储） |

**分区与准入**：D 区（数据）只收 `ACCESS_ZONES.md` 第 2 节登记的结构化文件，按 `contracts/schema/*.schema.json` 校验（`jsonschema==4.26.0`，ADR-0019；依赖缺失即“无法评估”，不跳过），并把 schema 的 `x-prose-fields`（逐路径上限，按出现值计量）与 `x-prose-budget`（单条总和兜底）用于配额；schema 自身先过完整性 lint 与官方元 schema，数组缺 `maxItems`/`items`（`items` 不接受 `true`/元组）、字符串缺 `maxLength`（`enum`/`const` 不豁免）、对象缺 `additionalProperties: false`、出现白名单外或未支持的关键字、`$ref` 带同级断言关键字或指向不存在的 `$defs`、`pattern` 超过 512 字符、嵌套超过 64 层、`x-prose-fields` 路径解析不到，均报 `RM-SCHEMA-LINT`。`contracts/schema/` 的发现是**递归**的，子目录里的 schema 同样 lint、同样要求登记为规格区段。未登记的数据区文件直接 `RM-SCHEMA`，不降级为文本扫描（D-1）。O 区按 13.6 执行谓词分档字面量与注释上限。P 区只执行与 13.1/13.2 直接对应的硬约束，不做页形态推断。C 区执行同一组硬约束（不含引证与目录点线两项散文判据）。未归类路径一律 `RM-ZONE` 阻断；新增顶层目录不会获得默认放行。

**已退役判据**：`RM-PROSEBLOCK`、`RM-PAGEDUMP`、`RM-PAGESEQ` 已删除，自测中也不保留依赖它们的样例。退役理由与实测数字见 `spec/RAW_MATERIAL_ADMISSION.md` 第 1 节；替代保护是数据区 schema + 配额、散文区硬约束、仓库外指纹与人工评审。**未命中不等于合规。**

**结构化数据边界**：JSONL 逐行解析、JSON 数组逐元素过 schema；解析前先剥 UTF-8 BOM；`.yaml` 用安全加载后过同一份契约 schema。键白名单改由 schema 的 `additionalProperties: false` 表达，不再在检查器里维护手写键表。配额只挡“单条整页”与最明显的滥用，不证明来源；均分切块仍可能落在配额内，这是已登记的残余风险。

**自测**：`python3 scripts/check_no_raw_material.py --self-test` 覆盖 83 项合成用例——合法 15 条 JSONL 与 BOM、退役启发式不再误杀长散文/硬换行/中文页/长定义、对象包裹的 `text`/`content`/`chunk` 被 schema 拦下、未知键/缺必填/超长字段/单文件配额、30 万字符单行、base64 PDF 头、单条长引用、PDF/gzip 魔数改名、禁止扩展名、未归类与未登记 fail-closed、本体定义分档与注释上限、页码序列与来源存在性、全本体扩展名头注释、归区最长前缀与全仓覆盖；复核补漏的 13 项覆盖 300 KB 散文塞 manifest、5 万字符契约字段与 statement、200 键 `relations`、100 条 `evidence`/`claim_mapping`、非法 `definitionStatus`、合法 2800 字符定义不被误杀、归区表与契约 schema 已退出规格指纹（ADR-0029 甲一，zone-pin 用例断言反转）；r3 补漏的 12 项覆盖仓库内 7 份 schema 的完整性 lint、`package-manifest` 削弱为 `additionalProperties: true` 的 lint 与 fail-closed、三类缺上限各报一条、拼错与未实现关键字、`$ref` 同级关键字、`oneOf` 排他、3 条假设 × 1400 与 12 条 `notes`（6200）不被误杀、`positions` 300×400 与 `recorded_fields` 200×120 被拦；`source_pages: n/a` 的 7 项覆盖“只写 n/a 无依据”“依据为空串”“占位符”“指向不存在的 ADR”均阻断，附自写理由与仓库内 ADR 引用放行，`n/a` 与正文页码值矛盾仍阻断；r4 补漏的 11 项覆盖 `items: true` 与元组 `items` 被 lint 拦下、`enum`/`const` 不跳过 `maxLength`、`x-prose-fields` 路径拼错即报错、子目录 schema 同样被 lint、schema 未过官方元 schema 即失败、依赖缺失 fail-closed 并给出安装命令、20 条假设（28,000）与 8 条 `positions`（3,200）不再被单文件配额与路径预算误杀；r5 补漏的 6 项覆盖缺失本地 `$ref` 报错而不抛 `_WrappedReferencingError`、1500 层嵌套转为可诊断失败、空实现校验器被运行时探测拦下（`sitecustomize` 类替换）、`additionalProperties` 指针恢复为 `$.x`/`$.a.x`、`propertyNames` 指针恢复为 `$.m.<键>`；r6 改写 1 项、新增 1 项：撤掉 `pattern` 嵌套量词启发式后，官方 semver、dotted-id、dotted-version、list-of-pairs 与 `^(a|aa)+$` 五种写法全部放行，仍只按 512 字符上限拒绝超长 `pattern`。全部用例不依赖外部资源。

提交前接入：每个克隆需自行执行 `git config core.hooksPath .githooks`（只对当前克隆生效）；`.githooks/commit-msg` 与 `.githooks/pre-push` 随 `core.hooksPath` 一并生效，`pre-commit` 仍固定 5 条、未新增门禁。**批次 0170（ADR-0029 甲一）起**钩子固定运行门禁 5 条（顺序固定），任一失败即阻断提交：

```
python3 scripts/test_pm_runtime.py
python3 scripts/check_no_raw_material.py
python3 scripts/check_checker_pins.py
python3 scripts/check_spec_pins.py
python3 scripts/check_ledger_invariant.py
```

其余检查器、准入自测（`check_no_raw_material.py --self-test`）与原型快检退出门禁，转维护期按需运行（清单与运行时机见上文「维护期按需」表）。

未启用钩子时，在 `git add` 前手工按上述顺序运行，效果等价。检查器命中时不得用 `--no-verify` 绕过；唯一的例外是 `AGENTS.md` 3.5.3 的钉扎面未复核例外，必须携带 `Hook-Bypass: pin-review-debt` + Reason + Items，并逐对象登记到期项。发布路径自批次 0186（T-129）起不再使用 `--no-verify`（改用 `Release-Target` + `.githooks/commit-msg` + `.githooks/pre-push`）。新增其他例外须走 ADR 并在脚本中登记路径豁免。

### 脚本的定位

- 脚本是**辅助工具**，不是技能的核心规范。它们的缺失不构成技能不完备（`CHARTER.md` 承诺 C4 的延伸）。
- 脚本的执行结果是**证据工件**，可用于 `spec/GROUNDING_CRITERIA.md` G4 的验证。
- 脚本的规格（如 `check_glossary_sync.md`）是**规范性的**——脚本实现必须与规格一致；规格与实现冲突时以规格为准。
