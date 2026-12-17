# ADR-0042: C1 概念桥接预注册（选项 C：人工注册中文别名 + 冻结桥接表 + opt-in 检索模式）

- **状态**：superseded
- **裁定**：2026-12-17，人类责任方；选项 C「人工注册中文别名后立项」；停机策略为阈值控制停机（不设次数上限）；本轮不使用外部词表。
- **裁定行（逐字）**：2026-12-17 人类责任方：选项 C：人工注册中文别名后立项
- **日期**：2026-12-17
- **决策者**：人类责任方
- **serves_charter**：服务于 C1（小模型可用）——预注册冻结中文概念桥接表与默认关闭的 opt-in 检索模式，为第四集（确认集）复测提供先冻结后撰写的机制基础；不修改 C1 承诺句与检查句，不修改三套既有测试集，不宣称 C1 达标。
- **grounding_refs**：无（治理自身的决策；桥接表逐行证据回指仓库内三个定义文件，见表 `evidence` 字段与检查器回指校验）
- **affected_files**（恰 12 个，与提交 numstat 一致）：
  1. `adr/0042-c1-concept-bridges-prereg.md`（本 ADR，新建）；
  2. `AGENTS.md`（仅目录树 +2 行：knowledge/ 区段 `concept-bridges.jsonl` 行、scripts/ 区段 `check_concept_bridges.py` 行）；
  3. `CHANGELOG.md`（仅末尾追加批次 0245 事实条目）；
  4. `GLOSSARY.md`（§1 字段表 +1 行 `label_zh` 说明；A 类 +9 行 `label_zh` 镜像行；§4 生成块由 `--write` 重建）；
  5. `knowledge/anchored-entries.jsonl`（仅 9 行在 `term` 后插入 `label_zh` 字段，其余逐字不动，16 行不变）；
  6. `knowledge/concept-bridges.jsonl`（新建，60 行冻结桥接表）；
  7. `knowledge/glossary-usage.json`（`check_glossary_usage.py --write` 恰好 1 次重建）；
  8. `scripts/check_concept_bridges.py`（新建维护期检查器，非门禁、不进 pins、不接钩子）；
  9. `scripts/README.md`（仅检查器表 +1 行）；
  10. `scripts/retrieve_knowledge.py`（新增默认关闭的 `--concept-bridges` 模式；默认路径行为与输出逐字节等价）；
  11. `spec/ACCESS_ZONES.md`（仅数据区准入 +1 行登记 `knowledge/concept-bridges.jsonl`）；
  12. `TODO.md`（仅 T-254 行状态单元格追加注记，保持 `open`）。

## 背景

- 因为第 125 轮探针（round125-probe-report.md，产物 /tmp/r125-probe/）对定义自派生桥接候选 116 行做了 100 条抽样审计：R1 身份名/主名、R2 括号展开、R4 子类同位释义、R5 GLOSSARY E 类注册名、R6 RACI 采用句核心零噪声；R3 定义括号短语仅「条目自身分类释义」正确（环境类/目标类审计判对；方案类未抽样但同定义同结构同规则）；R7 inputs/outputs 提取存在劫持（合同→应 Contract、交付物→应 Deliverable、项目章程→应 ProjectCharter）与过宽（52.4%），R8 首字母缩略重构同被排除。
- 因为唯一跨条目冲突为 raci→[Accountable, Responsible]（T-E-008 采用句同时映射两个本体条目），v1 规则对跨条目同 surface 冲突一律剔除。
- 因为 8 个检索条目（Project、Actor、Commitment、Deliverable、Outcome、Contract、ProjectCharter、TailoringRecord）缺少中文规范标签，中文查询无法经词面命中；人类裁定选项 C：人工注册中文别名后立项。
- 因为既有三套测试集（主/留出/验证）已冻结且其查询文本与失败诊断对执行方保密，任何新机制必须先冻结规则与参数、再由非同源独立撰写第四集复测，杜绝后验调参。

## 决定

### 1. 中文规范标签 `label_zh` 注册（9 条，均有定义依据）

`knowledge/anchored-entries.jsonl` 在 `term` 字段后插入 `label_zh`（schema `contracts/schema/knowledge-entry.schema.json` 已预留该可选字段，≤120 字符；本批全部 ≤4 字符）；`GLOSSARY.md` A 类对应条目加镜像行，§1 字段表加说明行。

| 条目 | label_zh | 定义依据 |
| --- | --- | --- |
| Project | 项目 | definition「由一组协调的活动组成的独特过程…」；ISO21502/GB-T 37507 项目定义的标准中文名；registry 通篇以「项目」指称 |
| Actor | 参与者 | definition「参与项目的实体」；子类同位释义「人类参与者」「AI 参与者」 |
| Commitment | 承诺 | definition「Actor 对 Outcome 的承诺」 |
| Deliverable | 交付物 | definition「项目产生的可识别产物」；registry M-QUAL-01.inputs「交付物」 |
| Outcome | 成果 | definition「Actor 期望通过 Commitment 达成的结果」；「成果」为「期望达成的结果」的标准短中性形式，非口语长句 |
| Contract | 合同 | registry M-PROC-01.steps「签订合同（关联 G-F3 的 Contract 节点）」显式对应 |
| ProjectCharter | 项目章程 | registry M-CHAR-01.outputs「项目章程（关联…）」、method_name「项目章程制定」显式对应 |
| TailoringRecord | 裁剪记录 | definition「规则集裁剪的记录」 |
| Accountable | 问责人 | registry M-CHAR-01.steps「指定项目问责人（Accountable）」显式对应（可选补，依据成立故补） |

Responsible 不补：definition 仅「执行 Commitment 的角色」，仓库内无已注册中文短标签（「执行角色/执行人」均属造词），按 S4 不造词原则不补；其已知局限见第 6 节。

### 2. 冻结桥接表 `knowledge/concept-bridges.jsonl`（60 行）

- 恰 7 字段：`surface`、`concept`、`entry_id`、`source`、`evidence`、`lang`、`note`，全部字符串。
- `lang` 固定 `zh`（本表为中文桥接资源；surface 可为 GLOSSARY 已注册的英文缩写/全称，其证据回指中文注册句）。
- `surface`：归一化形态存储，2–20 字符，禁单字。
- `concept`：条目规范名（本体=term；方法=method_name 中文主名）。
- `source` 白名单（5 值）：
  - `derived:variant`（22 行）：本体 term 身份名 16；GLOSSARY E 类注册缩写（WBS/PERT/EVM/EVA/SOW/RFQ/RFP）与英文全称（Request for Proposal、Statement of Work）。
  - `derived:term-split`（10 行）：registry method_name「中文主名（括号展开）」拆分的主名与括号片段（超长英文片段按 2–20 规则剔除）。
  - `derived:def-phrase`（13 行）：R3 仅限条目自身分类释义（Constraint.definition 的 方案类/环境类/目标类，「X类」模式）；R4 子类同位释义 3（AI 参与者/人类参与者/法人实体）；R5 中文释义 7（工作分解结构/计划评审技术/挣值管理/挣值分析/工作说明书/建议书邀请/询价书）。
  - `derived:label-zh`（9 行）：与已注册 label_zh 一一对应。
  - `manual:curated-alias`（6 行，上限 30）：工作分解→M-DEC-01、计划评审→M-EST-01、风险登记→M-RISK-01、状态报告→M-STATUS-01、缺陷处置→M-QUAL-01、ai参与者→AIActor；均为注册释义/主名的审校短形式或写法变体，依据写入 `note` 与 `evidence`。
- 排除：R7/R8 全部（劫持与过宽）；超长表面 8 个（program evaluation and review technique、work breakdown structure、risk register and assessment、earned value analysis、project charter development、acceptance and defect handling、status reporting and deviation escalation、request for quotation）。
- 去重：(surface, entry_id) 唯一；重复时按 (surface, entry_id, source, evidence) 升序取首行。
- 冲突剔除清单（v1 一律剔除）：`raci` → [Accountable, Responsible]（2 行剔除）。
- `evidence`：逐字回指定义文本或 label_zh 值，格式「源文件 定位「逐字片段」」；片段须可在所指源文件原文或归一化文本中找到（检查器强制）。
- 排序：(entry_id, surface, concept) 升序。
- 覆盖：24 个检索条目全覆盖；Responsible 无中文 surface（label_zh 未补、raci 剔除），为已知局限，不为它放宽冲突规则。

### 3. 检索机制冻结（`scripts/retrieve_knowledge.py`，默认关闭）

- 开关：`--concept-bridges`（CLI）；默认模式不读取桥接表，行为与输出逐字节等价（本批以合成样例 cmp 验证）。
- 归一化（与默认模式同一函数）：Unicode NFKC → 去首尾空白 → 连续空白折叠为单空格 → casefold。
- 最长表面匹配（逐字冻结）：取归一化查询中全部 surface 出现区间 (start, end)；按（长度降序, 起点升序, surface 升序）扫描；被更长已保留区间严格包含（ka ≤ a 且 b ≤ kb 且长度严格更大）的区间丢弃；同长并列与部分重叠均保留；命中 surface 集合去重。
- 计分（数值参数冻结，无待调项）：精确匹配 100（EXACT_WEIGHT）、子串匹配 60（SUBSTR_WEIGHT）、桥接命中 40（BRIDGE_WEIGHT，每条目计一次，不按命中行数累加）；三类加和。精确/子串仍按现键池（term→本体，method_name/scenario→方法）；桥接扩展可跨池引入条目。
- 排序：总分降序，同分按 entry_id 升序，取前 3（BRIDGE_TOP_K=3）；无任何命中时沿用现有词面重叠降级（字符二元组覆盖率降序取前 3）。
- 追溯：桥接模式每结果附 `bridges` 行（surface/entry_id/source/evidence，按 (surface, entry_id) 升序）；人读输出逐行打印。
- rank_rule（桥接模式，逐字）：「桥接模式：精确100/子串60/桥接40 加和降序，同分按 entry_id 升序取前 3；无命中时沿用词面重叠降级」。

### 4. 哈希冻结锁

- 表 sha256（冻结常量，写入 `scripts/check_concept_bridges.py`）：
  `1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432`
- 语义源锁（冻结常量，同写入检查器）：
  `4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098`
- 语义源锁算法（逐字冻结）：对 `knowledge/anchored-entries.jsonl` 按文件行序取每条 `term`、`definition`、`label_zh`（缺省空串）以 U+001F 连接；对 `knowledge/methods/registry-skeleton.md` 按块序取 `method_id` 与 `method_name`、`when_to_use`、`steps`、`inputs`、`outputs`（缺省空串）以 U+001F 连接；两段序列以 U+001E 连接后取 UTF-8 字节的 SHA-256。方法块解析口径与 `retrieve_knowledge.py` 相同。
- 表或语义源任何漂移都使检查器 FAIL；重冻须人类裁定另立批次。

### 5. 维护期检查器 `scripts/check_concept_bridges.py`（非门禁）

只读、纯标准库、确定性；不接入 `.githooks`、不进 `checker-pins.json`。检查：存在/可解析；恰 7 字段且全字符串；lang=zh；surface 2–20 且为归一化形态；source 白名单；entry_id 属 24 条目；evidence 非空且「片段」可逐字回指所指源文件；无 query_id；(surface, entry_id) 唯一；跨条目同 surface 冲突=0；(entry_id, surface, concept) 升序；manual ≤30 行且 note 非空；derived:label-zh 与注册 label_zh 一一对应；表 sha256 与语义源锁等于冻结常量。退出码 0/1/2；`--root` 支持 /tmp 复制品负例演练。

### 6. 第四集（确认集）预注册协议——先冻结，再撰写

- 路径：`knowledge/confirmation-testset.jsonl`（本批不创建；待本 ADR 与桥接表冻结提交后另立撰写轮次）。
- 撰写独立性：非同源独立会话撰写，只读三个定义文件（`GLOSSARY.md`、`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`）；不得读桥接表、检索脚本、三套既有测试集、探针产物与任何失败诊断；不得迎合检索规则。
- 覆盖口径甲：18 个条目各 1 条 paraphrase 查询，每查询取前 3 候选，条目级召回；impasse 计入报告不计入分母。
- 达标阈值：hit/18 ≥ 0.9，即 ≥17/18 = 0.9444（16/18 = 0.8889 < 0.9 判未达）。
- 停机策略：阈值控制停机（不设次数上限）——未达阈值即停、报告并交人类裁定，不以重试次数封顶。
- 旧三集回归底线（桥接模式复测时）：主集 ≥15/18、留出集 ≥16/18、验证集 ≥9/18；`unusable_at_small_scale` 标记不新增（复评须人类另行裁定并走 L1）。
- 非宣称口径：本批与第四集复测均不宣称 C1 达标、不改 `CHARTER.md`、不改标记；达标宣称须人类裁定并走 L1 非同源复核。
- 已知局限：Responsible 无中文 surface；raci 表面被冲突规则剔除；英文长全称（>20 字符）不入表。

## 替代方案（拒绝理由）

1. **外部词表（WordNet/同义词典等）**：许可与覆盖不可控、中文 PM 义项噪声大，且人类已裁定本轮不用外部词表——拒绝。
2. **纯算法表面变体（R7 inputs/outputs 提取、R8 缩略重构）**：探针审计证实劫持（合同/交付物/项目章程错配）与过宽（52.4%），会把错误映射冻结进表——拒绝。
3. **直接对测试集调检索权重/字段权重**：违反预注册与反后验调参红线（不得逐条针对测试集调参），且失败诊断对执行方保密——拒绝。
4. **为 raci/Responsible 放宽冲突规则（保留多映射）**：v1 冲突规则的价值在于确定性单义；放宽须另立裁定，本批不放宽——拒绝。

## 冻结参数汇总（无待调项）

EXACT_WEIGHT=100；SUBSTR_WEIGHT=60；BRIDGE_WEIGHT=40；BRIDGE_TOP_K=3；SURFACE_MIN=2；SURFACE_MAX=20；MANUAL_MAX=30；阈值 0.9（≥17/18）；回归底线 15/16/9；归一化与最长匹配算法如第 3 节逐字；表排序 (entry_id, surface, concept)；去重取 (surface, entry_id, source, evidence) 首行；冲突一律剔除。

## 验证与停点

- 本批验证（不触任何测试集评测）：检查器 PASS；/tmp 复制品负例 ≥4 类 rc=1；默认模式合成样例逐字节等价；桥接模式合成样例确定性自测（/tmp/r126-selftest/）；门禁 5 条与维护检查全 rc=0。
- 冻结前不得用新桥接模式在任何测试集跑评测；第四集撰写与复测另立轮次。
- 停点：S1 基线不符；S2 越界或需读测试集；S3 检查失败或确定性不成立；S4 标签无定义依据不造词。
