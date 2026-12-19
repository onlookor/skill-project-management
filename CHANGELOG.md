## 变更历史

**登记规则**：见 `AGENTS.md` 第 3.1 条。按批次追加，禁止改写已登记批次。

> 批次 < 0150 已归档至 CHANGELOG-archive.md（逐字保留，不再追加）。

### 批次 0150 — 2026-11-22 — 关闭 T-215

- **性质**：复核欠账收口，不改对象内容。
- **关闭 T-215**：`check_spec_pins.py` 与 `test_spec_pins.py` 的合格 basis 已在批次 0149 落盘（review-b25，基线 `50a60c7`，结论认可），台账 `checker` 组已清空；本条关闭 T-215。父提交 `69243ca` 不带 `Hook-Bypass` trailer，满足 T-207 时序约束。
- **检查器实测**：`check_checker_pins` rc=0；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_state` rc=0。
- **关联**：T-213（done）、T-215（done）。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

---

### 批次 0151 — 2026-11-22 — 修复 T-216：`check_checker_pins.py` 哈希未变时 basis 可升级

- **性质**：执行层工具补丁（需非同源复核），与 T-213 同构。
- **缺陷**：`check_checker_pins.py --write` 只在对象哈希变化时消费 `--basis`；哈希未变时提供合格复核记录会被静默忽略，导致“无复核声明 → 合格 basis”结构性不可达（T-213 修复仅及 `check_spec_pins.py`，本脚本仍有同缺口）。
- **修复**：新增 `upgrade_basis()`——哈希未变时，仅当旧 basis 为无复核声明或已失效，才用第一个合格（非无复核字面量）的 `--basis` 替换；只换 `basis`，不改 `sha256`、不动 `invalidated` 标记（显式失效只能人工增删）。旧 basis 已合格时不做无谓改写。`--write` 输出新增“basis 升级 N 个”。
- **测试**：`test_checker_pins.py` 新增 CP22（声明升级、指纹不变）、CP23（旧 basis 合格时不改写）、CP24（仅声明不误升级）；实测 24/24，钩子等价环境（`GIT_DIR`／`GIT_WORK_TREE`）亦 24/24、HEAD 不变。`test_spec_pins` 仍 56/56。
- **登记**：两文件均属钉扎面且改动无复核，`checker-pins.json` 写入无复核声明，`no-review-declarations.json` 的 `checker` 组登记两条（`due` 与 `todo` 指向 T-216）。
- **钩子绕过**：`Hook-Bypass: pin-review-debt`；`Hook-Bypass-Items: T-216`。原因：`check_checker_pins.py` 与 `test_checker_pins.py` 的修复尚无批次 0151 基线的非同源复核，`check_checker_pins` 按 3.5.3 必 rc≠0。
- **检查器实测**：`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_state` rc=0；`check_anchors` rc=0；`check_checker_pins` rc=1（仅两条 T-216 的无复核声明，预期）。
- **关联**：T-216（open，0152 落 basis，0153 关闭）。
- **状态**：提交（`--no-verify`，`pin-review-debt`，Items T-216）

---

### 批次 0152 — 2026-11-22 — 落 T-216 修复两份 basis（review-b26）

- **性质**：钉扎面复核落盘，不改对象内容。
- **复核产物**：`review-b26/check-checker-pins-basis-upgrade.md`（sha256 `e593df3d9535…`）与 `review-b26/test-checker-pins-cp22-24.md`（sha256 `3d387e4dba94…`），复核基线均为 `4cfde4979b41…`，结论“认可”；覆盖批次 0151 的 `upgrade_basis` 路径与 CP22–CP24。
- **落盘**：`scripts/checker-pins.json` 两对象 basis 由无复核声明替换为合格 basis（`sha256` 未动、未追加 history）；`scripts/no-review-declarations.json` 的 `checker` 组清空。因 `check_checker_pins.py --write` 的升级修复尚待自身复核（自指对象不能用自己的未复核代码为自己升级 basis），basis 按产物逐字手工写入，落前用 `valid_basis()` 回灌验证为真。
- **T-216 不关闭**：父提交 `4cfde49` 的 `Hook-Bypass-Items` 引用 T-216，按 T-207 须先落地一个不带该引用的批次，再由下一批（0153）关闭。
- **检查器实测**：`check_checker_pins` rc=0；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_state` rc=0；`check_anchors` rc=0。
- **关联**：T-216（open，0153 关闭）。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

---

### 批次 0153 — 2026-11-22 — 关闭 T-216

- **性质**：复核欠账收口，不改对象内容。
- **关闭 T-216**：`check_checker_pins.py` 与 `test_checker_pins.py` 的合格 basis 已在批次 0152 落盘（review-b26，基线 `4cfde49`，结论认可），台账 `checker` 组已清空；本条关闭 T-216。父提交 `2546e2c` 不带 `Hook-Bypass` trailer，满足 T-207 时序约束。
- **检查器实测**：`check_checker_pins` rc=0；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_state` rc=0。
- **关联**：T-216（done）。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

---

### 批次 0154 — 2026-11-22 — 修复 T-207：`check_state` 的 `Hook-Bypass-Items` 核对改读 HEAD 提交的 `TODO.md` 快照

- **性质**：执行层工具补丁（核对时序修复，需非同源复核）。
- **缺陷**：`scripts/check_state.py` 的 `check_debt_items()` 读**工作区** `TODO.md`，却与**HEAD 提交**的 `Hook-Bypass-Items` 比对。两者不同时点，导致「关闭上一绕过提交引用的到期项」的批次在钩子里必然误报（T-207 死锁：清偿批自身无法在不绕过钩子的情况下落地）。
- **修复**：`check_debt_items()` 改读 `git show HEAD:TODO.md`，让 trailer 与台账快照处于同一时点；解析、编号校验、行存在性、`done`/`dropped` 判定与错误文案（除「无法读取」一条）保持不变。不加豁免开关、不放宽规则、不改状态取值逻辑；`main()`／`check_release()`／退出码语义未动。
- **测试**：新增 `scripts/test_state.py`（TS01–TS06，只测 `check_debt_items()` 单元）：TS01 HEAD `open`＋工作区 `done` → `[]`（死锁解除，回归主证据）；TS02 HEAD 已 `done` → 1 条含「已关闭」；TS03 无该行 → 1 条含「不在」；TS04 两位编号 → 1 条含「非法编号」；TS05 HEAD 无 `TODO.md` → 1 条含「无法读取 HEAD 提交中的 TODO.md」且不抛异常；TS06 HEAD `open`＋工作区删行 → `[]`。常规与钩子等价环境（`GIT_DIR`／`GIT_WORK_TREE`）均 6/6，跑前跑后 HEAD 不变。旧实现对照（`/tmp/rev29` 载入 `37761e9` 版本）：同构造下旧版 1 条错误、新版 0 条。
- **接线**：`.githooks/pre-commit` 在 `scripts/check_state.py` 之前新增一行 `run_check "scripts/test_state.py" python3 scripts/test_state.py`。
- **文档**：`AGENTS.md` §9.4「关闭时序」改为「只与同一 HEAD 提交中的 `TODO.md` 快照对齐」；`scripts/README.md` 的 `check_state.py` 行追加 `--no-verify` 留痕核对口径。`AGENTS.md` §3.5 未触碰。
- **登记**：三对象（`scripts/check_state.py`、`scripts/test_state.py`、`.githooks/pre-commit`）均属钉扎面且改动无复核，`checker-pins.json` 写入无复核声明，`no-review-declarations.json` 的 `checker` 组逐对象登记 3 条（每条五字段，`due` 为「批次 0155 复核完成前」，`todo` 指向 T-217），`TODO.md` 新建 T-217（`open`）。
- **术语基线**：`TODO.md` 新增一行导致行号后移，`check_glossary_usage.py --write` 同批重生成 `knowledge/glossary-usage.json`（内容仅为行号平移）。
- **钩子绕过**：`Hook-Bypass: pin-review-debt`；`Hook-Bypass-Items: T-217`。同一提交即本批次；原因：三对象的修复尚无批次 0154 基线的非同源复核，`check_checker_pins` 按 3.5.3 必 rc≠0。
- **检查器实测**：`check_checker_pins` rc=1（恰 3 条，仅三对象的无复核声明，预期）；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_anchors` rc=0；`check_state` rc=0；`test_state` 6/6。
- **关联**：T-207（open，随本批修复；0155 复核落盘后与 T-217 同批关闭）、T-217（open，待批次 0155）。
- **状态**：提交（`--no-verify`，`pin-review-debt`，Items T-217）

---

### 批次 0155 — 2026-11-22 — 落批次 0154 三份复核 basis，同批关闭 T-207 与 T-217（全量钩子，不绕过）

- **性质**：复核结果落盘与欠账清偿（无代码改动）。
- **复核产物**（仓库外，基线均为 `57b84b0761f7856bf9c8033624ab43c8a646f061`，结论均为「认可」）：
  - `2026-11-22/review-b27/check-state-t207.md`（sha256 `5919de17797c5e5d80000921387df7cd39a2e52f22f87fa48c96b083ba586d4c`）→ `scripts/check_state.py`
  - `2026-11-22/review-b27/test-state-ts01-06.md`（sha256 `fb8dee6c9df4f9632ae101ba46b096ec537c1e08852069cedb5297cd16da877e`）→ `scripts/test_state.py`
  - `2026-11-22/review-b27/pre-commit-test-state-line.md`（sha256 `89635131626b0b7aa4bbb3a60a65ee1e16b2a1be4d0e839710f7ab31a7b79803`）→ `.githooks/pre-commit`
  三份 `.sha256` 旁证与实算逐一一致。
- **落盘**：先用 `check_checker_pins.valid_basis()` 对三条 basis 回灌验证（三条均 True），再经 `--write --basis` 逐字写入 `checker-pins.json`；`sha256` 三项均未变、未追加 `history`、未动 `invalidated`，diff 恰 3 行（`3 insertions(+), 3 deletions(-)`，全为 basis 字符串）。basis 升级 3 个，登记 28 个对象。
- **台账**：`scripts/no-review-declarations.json` 的 `checker` 组清空（3 条 → `{}`）；`check_ledger_invariant` rc=0（键集合与两 pins 无复核对象集合恰好相等）。
- **到期项**：`TODO.md` 的 T-207 与 T-217 **同批**改为 `done`，各追记关闭证据。这正是 T-207 修复要证明的事——清偿批不再需要过渡批。
- **检查器实测**（提交前）：`check_checker_pins` rc=0（问题 0）；`check_ledger_invariant` rc=0；`check_state` rc=0（HEAD=0154 的 trailer 引用 T-217，而 HEAD 快照中 T-217 仍 `open`，工作区已 `done` 不再误报）；`check_glossary_usage` rc=0；`test_state` 6/6。
- **提交**：正常提交，**未使用 `--no-verify`**，全量钩子通过；本批提交不带任何 `Hook-Bypass` trailer。
- **关联**：T-207（done）、T-217（done）。
- **状态**：提交（全量钩子）

---

### 批次 0156 — 2026-11-22 — T-205：登记 `check_ledger_invariant.py`，撤除 `PY_EXCLUDE` 唯一例外

- **性质**：执行层补丁（钉扎面改动，需非同源复核）。
- **代码**：`scripts/check_checker_pins.py` 四处（`5 insertions(+), 9 deletions(-)`）——① 删除 `PY_EXCLUDE` 常量与其两行注释；② `discover()` 的 `names = {name for name in candidates if name not in PY_EXCLUDE}` 改为 `names = set(candidates)`；③ 模块 docstring 与 `discover()` docstring 去掉 `PY_EXCLUDE` 字样，改为「无例外」；④ `--write` 写出的 `note` 中「全仓 .py（含本脚本，PY_EXCLUDE 除外）」改为「全仓 .py（含本脚本，无例外）」。发现命令、`EXTRA_PATHS`、哈希比对、`valid_basis`、`upgrade_basis`、`writable`、退出码语义均未动，无第五处改动。全仓 `.py` 自此无任何显式例外。
- **测试**：`scripts/test_checker_pins.py` 新增 **CP25**（临时仓放未登记的 `scripts/check_ledger_invariant.py`，期望默认模式 rc=1 且报「未登记」）与一行 docstring；既有 CP01–CP24 断言、期望值、退出码零改动。常规与钩子等价环境（`GIT_DIR`／`GIT_WORK_TREE`）均 **25/25**、rc=0，跑前跑后 HEAD 不变。`check_ledger_invariant --self-test` 8/8。
- **`check_ledger_invariant.py` 内容未改**（`git diff --quiet 0bbf1b5 -- scripts/check_ledger_invariant.py` rc=0），本批只首次登记。
- **规格**：`AGENTS.md` §3.5.3 适用对象一句「检查器脚本（全仓 `.py` 除 `PY_EXCLUDE`）」→「检查器脚本（全仓 `.py`，无例外）」，为该节唯一改动；区段指纹 `b2bea6941a81` → `81f5cc044625`，`history` 2 → 3 条，`anchor` 按设计保持链首 `a1dd58513b30`（`anchor` 是首次登记指纹，不随改动更新；更新的是 `sha256` 与 `history`）。
- **文档**：`scripts/README.md` 两行——`check_checker_pins.py` 行覆盖面改为「无例外（全仓 `.py` 一律受保护）」、负例数 21 → 25；`check_ledger_invariant.py` 行状态「已实现（暂不登记进 checker-pins，T-205）」→「已实现（已登记进 checker-pins）」。
- **冻结与登记**：`checker-pins.json` 登记 28 → **29**（新增 `scripts/check_ledger_invariant.py`，`sha256` `106c02844857…` 与实算一致），另两对象换指纹与 basis；其余 26 个对象逐条零改动。`spec-pins.json` 21 区段中仅 `AGENTS.md#3.5` 变更，其余 20 个零改动。四对象 basis 均为固定字面量 `无复核声明（不构成认可，不放行）`。
- **台账**：`no-review-declarations.json` 的 `checker` 组 3 条＋`spec` 组 1 条，每条五字段齐备，`due` 均为「批次 0157 复核完成前」，`todo` 均指向新建的 **T-218**（`open`）。`check_ledger_invariant` rc=0。T-205 保持 `open`（待 0157 与 T-218 同批关闭）。
- **术语基线**：`TODO.md` 新增一行导致行号后移，`check_glossary_usage.py --write` 同批重生成 `knowledge/glossary-usage.json`（仅行号平移）。
- **钩子绕过**：`Hook-Bypass: pin-review-debt`；`Hook-Bypass-Items: T-218`。原因：四对象的本批改动尚无批次 0156 基线的非同源复核，两 pins 检查器按 3.5.3 必 rc≠0。
- **检查器实测**：`check_checker_pins` rc=1（登记 29／工作区 29，错误恰 3 条，仅三对象声明）；`check_spec_pins` rc=1（3 条错误行，全部指向唯一对象 `AGENTS.md#3.5`：basis 不合格、无复核下已变更 3 次、区段改动缺同批复核记录）；`check_ledger_invariant` rc=0；`check_state` rc=0；`check_anchors` rc=0；`check_glossary_usage` rc=0。
- **遗留（本单范围外，未改动）**：`spec/VALIDATION_CHAIN.md` 第 25 行仍有两处 `PY_EXCLUDE` 表述（「减去 `PY_EXCLUDE`」「当前 `PY_EXCLUDE` 仅含暂不登记的 `check_ledger_invariant.py`，T-205」）。该文件属规格钉扎面，改它需第五个对象的重冻与复核，超出第三十轮执行单 §2/§4 授权范围，故本批不动，留待另批。`TODO.md`／`CHANGELOG.md`／`adr/0026` 中的 `PY_EXCLUDE` 均为历史记录，按原样保留。
- **关联**：T-205（open，本批实施）、T-218（open，待批次 0157）。
- **状态**：提交（`--no-verify`，`pin-review-debt`，Items T-218）

---

### 批次 0157 — 2026-11-22 — 落批次 0156 四份复核 basis，同批关闭 T-205 与 T-218，清 VALIDATION_CHAIN 遗留（全量钩子）

- **性质**：复核结果落盘与欠账清偿（无代码改动）。
- **复核产物**（仓库外 `2026-11-22/review-b28/`，复核基线均为 `c5c037c24aa809a4aa3b6567eb39f263ff5292ba`，末行均为「结论：认可」，`.sha256` 旁证与实算逐一一致）：
  - `check-checker-pins-py-exclude.md`（`f882d35d840c99b0a22f77b182a8f991f71411984396d2830f9b99976949e576`）→ `scripts/check_checker_pins.py`
  - `test-checker-pins-cp25.md`（`97a69e344f4457d4634809479b6587335f3a0d4d15f4a9673e602560e718244c`）→ `scripts/test_checker_pins.py`
  - `ledger-invariant-registration.md`（`5388b5a73e4c048688a4b858e6820a259829d9d2497b62792386a15c9473b949`）→ `scripts/check_ledger_invariant.py`
  - `agents-3-5-3-no-exception.md`（`384e871424f1788817e7d41286f18c17a881426e1a8089e57f8b96062e1f1086`）→ `AGENTS.md#3.5`
- **落盘**：四条 basis 先分别经 `check_checker_pins.valid_basis()`（三条）与 `check_spec_pins.valid_basis()`（一条）回灌验证，**四条均 True**，再经各自 `--write --basis` 逐字写入。两 pins **只动 `basis`**：`sha256`／`anchor`／`history` 全表逐项未动（程序化比对），checker-pins 变更 3 条、spec-pins 变更 1 条（`AGENTS.md#3.5`），其余对象零改动；diff 为 `3/3` 与 `1/1`。basis 升级 3＋1。
- **台账**：`no-review-declarations.json` 的 `checker`（3 条）与 `spec`（1 条）两组清空为 `{}`；`check_ledger_invariant` rc=0（键集合与两 pins 无复核对象集合恰好相等）。
- **到期项**：`TODO.md` 的 **T-205**（结构债，自批次 0139 挂起）与 **T-218** 同批改为 `done`，各追记实施与关闭证据。全仓 `.py` 自此无任何显式例外。
- **VALIDATION_CHAIN 遗留清理**：`spec/VALIDATION_CHAIN.md` 第 25 行两处 `PY_EXCLUDE` 表述改为「无例外」口径（`1 insertion(+), 1 deletion(-)`）。**已核实该文件不在 `spec-pins.json` 的 21 个区段内**（无任何 VALIDATION_CHAIN 区段），故本改动不触发钉扎、无需重冻或新欠账——改后 `check_spec_pins` rc=0、`check_checker_pins` rc=0 实测为证。批次 0156 CHANGELOG 记的「遗留」就此消除。
- **检查器实测**（提交前）：`check_checker_pins` rc=0（登记 29／工作区 29，问题 0）；`check_spec_pins` rc=0（区段 21，问题 0）；`check_ledger_invariant` rc=0；`check_state` rc=0；`check_glossary_usage` rc=0（TODO 为行内追记、行数未变，基线无需重生成）。
- **提交**：正常提交，**未使用 `--no-verify`**，全量钩子通过；本批提交不带任何 `Hook-Bypass` trailer。
- **关联**：T-205（done）、T-218（done）。
- **状态**：提交（全量钩子）

---

### 批次 0158 — 2026-11-22 — T-206：关键字容器形状校验统一进 `pm_schema` 预扫描

- **性质**：执行层补丁（内核形状校验，需非同源复核）。
- **缺陷**：`pm_schema._scan_schema` 对非对象的容器关键字静默跳过——`properties: []` 使属性约束全失效并滑到 rc=2，`$defs: []` / `definitions: []` 甚至假绿 rc=0。批次 0140 只在 `pm_check.validate_artifact` 对**选中契约的顶层**三键做局部预检，嵌套子 schema 与 `pm_config` 自带 schema 的同类问题未覆盖。
- **范围**（关键字容器形状）：对象容器 `properties`／`definitions`／`$defs`／`propertyNames`／`items`／`if`／`then`／`else` 必须为对象；数组容器 `allOf`／`anyOf`／`oneOf` 必须为数组且元素为对象，`required`／`enum` 必须为数组；`additionalProperties` 必须为布尔或对象。**不在本批**：标量关键字值类型、`required` 元素是否全为字符串、`$ref` 解析／枚举语义／深度限制、`pm_config.py`／`spec/`／`contracts/`／`validation/`（均零改动）。
- **代码**：
  - `scripts/pm_schema.py`：模块 docstring 追加容器形状一段；新增 `VALUE_ARRAY_KEYS = ("required", "enum")`；`_scan_schema()` 三段下钻循环改为「先判形状、再下钻」并追加 `VALUE_ARRAY_KEYS` 形状段；删除 `SUBSCHEMA_KEYS` 循环中 `elif key == "items" and isinstance(sub, list)` 的不可达分支。`_check_keywords`／`_resolve_ref`／`_type_ok`／`_validate` 其余逻辑、`validate()`／`contract_errors()` 签名与语义零改动；`_validate` 中「只实现对象形式的 items」防御性报错保留不动。
  - `scripts/pm_check.py`：删除 `validate_artifact()` 中批次 0140 的顶层三键局部预检（注释三行＋循环四行，原 L200–L207），原位留一行注释指向内核预扫描。顶部「工件顶层必须是对象」→ `InputInvalid`、`except (TypeError, AttributeError)` → `RuntimeBroken`、`main()` 的 `except SchemaError` → 4 三条出口均保留。
  - `scripts/test_pm_runtime.py`：新增 **9 条**断言——内核级 5（对象容器 8 键、数组容器 5 键、`additionalProperties`、嵌套子 schema、合法容器对照），CLI 级 4（嵌套三键 `:[]` → 4 三条＋嵌套容器坏时工件顶层非对象仍 → 2 对照）。既有 146 条一条不删、不改期望，总数 **146 → 155**。
- **事实基线**：本内核实际消费的 schema 共 **12 份**（`runtime/artifacts/` 7 份＋`contracts/schema/` 中 5 份不含 `x-prose-fields` 的），改动前后按范围表全量只读扫描均为「扫描 12 份，SchemaError 0」，零误伤。另 4 份含 `x-prose-fields` 的 `contracts/schema/*.json` 由 `check_no_raw_material.py` 用 `jsonschema` 校验，不经本内核，不纳入扫描（合计 16 份）。
- **登记**：三对象均属钉扎面且改动无复核，`checker-pins.json` 重写三项 `sha256` 与 `basis`（固定字面量），diff 恰 6 行（3 处 `sha256`＋3 处 `basis`），其余 26 项逐字节不变；`no-review-declarations.json` 的 `checker` 组逐对象登记 3 条（五字段齐备，`due` 均为「批次 0159 复核完成前」，`todo` 均指向 T-219），`spec`／`date_unverified` 保持 `{}`。`TODO.md` 新建 **T-219**（`open`），**T-206** 追记实施进展并保持 `open`。
- **术语基线**：`TODO.md` 新增一行导致行号后移，`check_glossary_usage.py --write` 同批重生成 `knowledge/glossary-usage.json`（仅行号平移，`GLOSSARY.md` 未变）。
- **钩子绕过**：`Hook-Bypass: pin-review-debt`；`Hook-Bypass-Items: T-219`。原因：三个受钉扎脚本内容变更后尚未取得非同源复核，两个 pins 检查器按 `AGENTS.md` 3.5.3 必然 rc≠0。
- **检查器实测**：`test_pm_runtime` 155/155；`check_checker_pins` rc=1（登记 29／工作区 29，错误恰 3 条，仅三对象声明）；`check_spec_pins` rc=0（区段 21，问题 0）；`check_ledger_invariant` rc=0；`test_checker_pins` 25/25；`test_spec_pins` 56/56；`test_state` 6/6；`check_state` rc=0；`check_glossary_usage` rc=0。
- **关联**：T-206（open，本批实施）、T-219（open，待批次 0159）。
- **状态**：提交（`--no-verify`，`pin-review-debt`，Items T-219）

---

### 批次 0159 — 2026-11-22 — 落 T-206 三条复核 basis，清账并关闭 T-206 / T-219（全量钩子）

- **性质**：复核结果落盘与欠账清偿（无代码改动）。
- **涉及文件**：`scripts/checker-pins.json`、`scripts/no-review-declarations.json`、`TODO.md`、`CHANGELOG.md`。术语基线未触发（TODO 为行内追记、行数未变，`check_glossary_usage` rc=0）。
- **复核产物**（仓库外 `2026-11-22/review-b29/`，复核基线均为 `4cfbb51597ac545b93437eee0b5fd0ef55fad726`，末行均为「结论：认可」，实算哈希与收尾单给定值逐一相符）：
  - `pm-schema-container-shapes.md`（`6b1a9ba92c16d01cedeefc075b390f37e007ad0d4d21eb84c547549916bec933`）→ `scripts/pm_schema.py`
  - `pm-check-precheck-removed.md`（`df755bcbe786d6723921e684dd68e6f924c9947e36da090c0c54499a2fd29d9b`）→ `scripts/pm_check.py`
  - `test-pm-runtime-shape-assertions.md`（`8f2bfcefc3a2c7d0d17846bfed55838c7a7f8073be56e6e8e8bc8fa3372ec80f`）→ `scripts/test_pm_runtime.py`
- **变更摘要**：
  - 三条 basis 落盘：落盘前逐条经 `check_checker_pins.valid_basis()` 回灌验证，**三条均 True**；`--write` 输出「已登记 29 个受保护对象（basis 升级 3 个）；快照已同步」。`checker-pins.json` diff 恰 `3/3`，**只动三对象的 `basis`**，`sha256` 全表逐项未动，其余 26 项零变动。
  - `no-review-declarations.json` 的 `checker` 组由 3 条清空为 `{}`；`spec`／`date_unverified` 保持 `{}`，`version`／`note` 未动。
  - `TODO.md`：**T-206** 与 **T-219** 同批改为 `done`，各追记关闭证据（T-206 记复核六项单位探针旧版假绿／新版 `SchemaError`、CLI 嵌套 `config_ref.properties:[]` 由 rc=2 转 rc=4；T-219 记 `check_checker_pins` 由 rc=1 转 rc=0、台账清空）。
  - **TODO 口径更正（16 → 12）**：T-206 行内追加更正段，不改 0158 原句——0158 追记中「现有 16 份 schema 全量扫描 0 处不合规」应为「内核实际消费的 12 份（`runtime/artifacts/` 7 份 + `contracts/schema/` 5 份不含 `x-prose-fields` 的）扫描 0 处不合规」；另 4 份含 `x-prose-fields` 的 contracts schema 由 `check_no_raw_material.py` 用 `jsonschema` 校验，不经本内核，新规则下扫描会报「未实现的 schema 关键字」，不纳入。批次 0158 的 CHANGELOG 条目本身已写对 12 份口径，未改写。
- **检查器实测**：`check_checker_pins` rc=0（登记 29／工作区 29，快照一致，问题 0）；`check_spec_pins` rc=0（区段 21，问题 0）；`check_ledger_invariant` rc=0（0 个无复核对象 == 空表）；`test_pm_runtime` 155/155；`test_checker_pins` 25/25；`test_spec_pins` 56/56；`test_state` 6/6；`check_glossary_usage` rc=0；`check_state` rc=0。
- **提交**：正常提交，**未使用 `--no-verify`**，全量钩子完整跑完；本批提交不带任何 `Hook-Bypass` trailer。
- **关联**：T-206（done）、T-219（done）。
- **状态**：提交（全量钩子）

---

### 批次 0160 — 2026-11-22 — ADR-0028 登记缺口台账冻结与运行期缺口例外（proposed）

- **性质**：治理裁定提案（ADR `proposed`），**无行为变更**。
- **涉及文件**：`adr/0028-gap-ledger-freeze-and-runtime-exception.md`（新建）、`TODO.md`、`CHANGELOG.md`、`knowledge/glossary-usage.json`（术语基线实测 rc=0，无需重生成，未入库）。
- **变更摘要**：
  - 新增 **ADR-0028**，状态 `proposed`，决策者为**待人类责任方（用户）裁定**。背景六项带出处：机制自 `033528f` 引入、`git tag --contains 033528f` 为 0、三个 tag 归档中两文件均不存在（**机制存在以来发布点数为 0**）；§3.6.5 三项撤除条件前件物理上不可能成立；当前 29 条（open 8 / closed 21）、矩阵 0/17，`rc=0` 不等于条件满足（检查器无撤除判据，矩阵比例不参与退出码）；8 条 open 均登记 M1、`LEVEL_MAX={L1:1,L2:2,L3:2}` 故到期均 M3，锚 M1 与 `ROADMAP.md` 的 M7 不一致，更正即 8 条全部逾期且 3.5.1 两个合法 `--no-verify` 通道均不覆盖；7.7 例外已存在；T-151 仍 `open`，运行期对象清单未产出。
  - 正面回答四问：**冻结含义**（移出钩子与 `check_state.py`、台账转只读、检查器保留为手工工具、逾期判据停止）；**8 条逾期处置**（按原等级裁定不得降级；G-023/024/027/028/029 涉运行期判定转 `v0.9.0` 发布门槛，G-017/025/026 转维护期待办但级别不变；关闭须仓库外非同源产物，G-027/028 已实现但明写待复核不得据实现关闭）；**锚处置**（不得改锚或改 `LEVEL_MAX` 换绿；冻结后锚不再参与判定、改为冻结标注并保留 M1 历史事实，同时显式记录冻结时 8 条按真实里程碑已全部逾期）；**撤除条件去向**（改写为「冻结即终态、撤除仅保留历史意义」，原条款保留并标注已判定不可达，改写只能由本 ADR 授权且采纳后另行落执行层）。
  - 备选方案 **4 个**（甲建议／乙回填真实锚／丙只声明冻结／丁借维护期降级），逐项写后果与拒绝理由；推荐甲。
  - 含「采纳后的待改清单」**7 项**（涉 8 个文件路径，其中 `.githooks/pre-commit`、`scripts/check_state.py`、`scripts/check_gap_ledger.py` 受钉扎，须另走两拍）与「未决项」3 条（T-151 未完成不虚构清单、8 条逐条处置留待采纳后执行单、T-132 保持 `open` 且本 ADR 不构成其关闭依据）。
  - `TODO.md`：**T-153** 与 **T-132** 状态均保持 `open`，各追加一句批次 0160 追记；不新增任务、不改其他行。
- **本批未做**：未改任何检查器、`GAP_LEDGER.md`、里程碑锚、`LEVEL_MAX`、钩子、pins 或任何钉扎区段；未实施冻结；未标 `accepted`。
- **检查器实测**：`check_gap_ledger` 首行与批次前完全一致（29／8／21／到期 0／0/17，锚未改）；`check_state` rc=0；`check_checker_pins` rc=0（29/29）；`check_spec_pins` rc=0（21 区段）；`check_anchors` rc=0；`check_glossary_usage` rc=0。
- **提交**：正常提交，**未使用 `--no-verify`**，全量钩子完整跑完；本批无待 ADR 的生效变更，**不加 `pending-adr`**，不带任何 `Hook-Bypass` trailer。
- **关联**：T-153、T-132。
- **状态**：提交（全量钩子）

---

### 批次 0161 — 2026-11-22 — 执行 ADR-0028：冻结缺口台账机制（accepted）

- **性质**：治理裁定的执行层落地（ADR-0028 由 `proposed` 转 `accepted`，人类责任方裁定）。
- **涉及文件**：`adr/0028-gap-ledger-freeze-and-runtime-exception.md`、`scripts/check_state.py`、`.githooks/pre-commit`、`scripts/README.md`、`spec/GAP_LEDGER_MECHANISM.md`、`AGENTS.md`、`ROADMAP.md`、`GAP_LEDGER.md`、`TODO.md`、`CHANGELOG.md`、`scripts/checker-pins.json`、`scripts/no-review-declarations.json`、`knowledge/glossary-usage.json`。
- **变更摘要**：
  - **ADR-0028 转 `accepted`**，决策者改为「人类责任方（用户）」；`affected_files` 区分登记批 0160 与执行批 0161；「决定」段的生效前置改为已采纳；「采纳后的待改清单」标注为已执行；效力声明同步更新。**未自行标记**——采纳由人类责任方作出。
  - **`scripts/check_state.py`**：删除 `check_gap_ledger()` 整个函数（23 行）与 `errors.extend(check_gap_ledger(root))` 调用行，共 `-25` 行、`+0` 行。其余检查器调用、STATE 对账、发布点校验、trailer 核对与退出码语义**一字未动**。
  - **`.githooks/pre-commit`**：删除 `run_check "scripts/check_gap_ledger.py --staged" …` 一行，`-1/+0`。其余检查器顺序与 `set -e` 语义未动。
  - **`spec/GAP_LEDGER_MECHANISM.md` §3.6.5**：撤除条件标注「已判定不可达，ADR-0028」并附不可达理由与判定依据（原文保留供审计）；撤除动作标注「不执行」；**新增「冻结（终态，ADR-0028）」条**，写明移出调用链、台账只读、到期判据停止、7.7 例外仍为硬约束。
  - **`AGENTS.md` 3.6**：依据段补冻结依据与「已转只读／已冻结」口径，删去「接线不变」表述；末段改为「机制终态为冻结」。7bis 第 4 条的手工等价清单同步删去 `check_gap_ledger.py --staged`。**钉扎区段 `#3.5` 与 `#1bis` 未触碰**（`check_spec_pins` rc=0 佐证）。
  - **`ROADMAP.md` 7.7**：追加冻结事实与「到期未裁定即阻断只对档案层缺口适用」，运行期缺口转 `v0.9.0` 发布门槛并保留阻断效力。
  - **`scripts/README.md`**：`check_gap_ledger.py` 行追加「已冻结（ADR-0028）」并把状态列改为「已实现（已冻结）」；退出码段的 `--staged` 说明改为「原用于 pre-commit，冻结后不再接入钩子」；手工等价命令清单删去该行。
  - **`GAP_LEDGER.md`**：头部新增**冻结声明**（含「冻结时 8 条 open 按真实里程碑 M7 计已全部逾期」与「此前到期 0 系锚停留 M1 所致」）；「当前里程碑」改为 `M1（机制冻结于批次 0161，本字段不再参与判定；真实推进见 ROADMAP.md）`——**保留 M1 历史事实，不回填 M7**；8 条 `open` 在**说明列**追加冻结处置标注（G-023/024/027/028/029 运行期→发布门槛；G-017/025/026 非运行期→维护期待办），**状态、等级、处置出口、关闭依据四列逐条未动**；文末撤除段标注终态为冻结。
  - **`TODO.md`**：T-153 转 `in-progress`（冻结已落地，余 T-151 清单与钉扎复核）；T-132 保持 `open` 并追记「实转为评估并冻结」；**新建 T-220**（`open`）承接本轮 `--no-verify` 到期项。
  - **钉扎登记**：`checker-pins.json` 重冻，diff `4/4`，**仅 `scripts/check_state.py` 与 `.githooks/pre-commit` 两对象的 `sha256` 与 `basis`**，其余 27 项逐字节不变，登记数仍 29；两条 basis 均为固定字面量「无复核声明（不构成认可，不放行）」。`no-review-declarations.json` 的 `checker` 组新增两条，五字段齐备，`due` 均为「批次 0162 复核完成前」，`todo` 均指 T-220。
- **未做**：`scripts/check_gap_ledger.py` **未改一字**（含 `LEVEL_MAX`），仍可手工运行；未删除台账或检查器；未关闭任何 `G-NNN`；未改任何缺口的状态与等级。
- **检查器实测**：`check_gap_ledger` rc=0（29／8／21／到期 0／0/17，与冻结前首行一致）；`--self-test` 与改动前一致；`test_state` 6/6；`check_state` rc=0；`check_spec_pins` rc=0（21 区段，问题 0）；`check_ledger_invariant` rc=0；`check_anchors` rc=0；`check_glossary_usage` rc=0（`--write` 重生成后）；`check_checker_pins` **rc=1，恰 2 条**，均为两对象的「basis 不合格：无复核声明」——**预期结果**。
- **钩子绕过**：本批以 `git commit --no-verify` 提交。原因：两个受钉扎对象内容变更后尚无非同源复核，`check_checker_pins` 按 3.5.3 必然 rc≠0。trailer：`Hook-Bypass: pin-review-debt`、`Hook-Bypass-Reason:`、`Hook-Bypass-Items: T-220`。到期项 T-220 与台账两条登记同批建立。
- **关联**：ADR-0028、T-153、T-132、T-220。
- **状态**：提交（`--no-verify`，钉扎面未复核例外）

---

### 批次 0163 — 2026-11-22 — 更正台账冻结表述并清偿 0161 钉扎复核债（收尾批，全量钩子）

- **性质**：0161 的文档更正与复核清偿（收尾批）。原计划批次 0162 作废未使用。
- **涉及文件**：`spec/GAP_LEDGER_MECHANISM.md`、`GAP_LEDGER.md`、`AGENTS.md`、`scripts/checker-pins.json`、`scripts/no-review-declarations.json`、`TODO.md`、`CHANGELOG.md`。术语基线实测 rc=0，无需重生成，未入库。
- **变更摘要**：
  - **文档更正（六 + 三 + 一）**：`spec` §3.6.5 检查器段、撤除条件证据路径（绝对路径→相对标签＋sha256）、硬约束段（将来时→已发生）、维护期例外段（T-153 界定→冻结口径）；§3.6.3 到期后果与 §3.6.1 机械保证改为「不再阻断、降为手工核查」；`GAP_LEDGER.md` 到期图例、锚行自注、入口机械保证同步；`AGENTS.md` 5bis 删去“缺口台账由 check_state 调用”的旧表述。
  - **落 basis（T-220 清偿）**：第三十三轮非同源复核产物（基线 `c93a442`，sha256 `d6f62c84…`，末行「认可」）按对象拆为两条写入 `checker-pins.json`（`sha256` 未动，仅换 `basis`）；`no-review-declarations.json` 的 `checker` 组清空；`check_ledger_invariant` rc=0。
  - **关任务**：T-220 `done`；T-132 `done`（评估完成、判定不可撤除、机制冻结）；T-153 **保持 `in-progress`**（钉扎面缩减与发布门槛清单未实施）。
  - **记录更正**：0161 条目中「`set -e` 语义未动」表述有误——钩子实际使用 `set -u` + `run_check` 失败即退；按登记规则不回改历史条目，在此注明。
- **检查器实测**：`check_checker_pins` **rc=0（登记 29，问题 0）**；`check_ledger_invariant` rc=0；`check_gap_ledger` 首行与冻结前一致；`check_state` rc=0；`test_state` 6/6；`check_spec_pins` rc=0；`check_anchors` rc=0；`check_glossary_usage` rc=0；**`bash .githooks/pre-commit` rc=0**（0161 以来的首次全绿）。
- **关联**：ADR-0028、T-132、T-153、T-220。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0164 — 2026-11-23 — T-151 第一阶段：产出运行期对象清单（只读盘点，--no-verify 例外）

- **性质**：T-151 第一阶段（运行期对象清单），只读盘点，不改运行期行为。
- **涉及文件**：新增 `runtime/runtime-objects.json`、`scripts/check_runtime_objects.py`；修改 `scripts/checker-pins.json`（仅新增 1 条登记）、`scripts/no-review-declarations.json`（checker 组增 1 条）、`TODO.md`（新建 T-221、T-151 追记）、`CHANGELOG.md`。术语基线实测 rc=0，无需重生成，未入库。
- **变更摘要**：
  - **清单规模**：tasks 7 / procedures 5 / artifacts 7 / checks 38（引用 34，未引用 4）/ methods 7 / gates 5 / config 19。清单以现有文件与注册表为唯一事实源，可再生成、逐字节可校验；字段级路径不内联，按工件名回查对应 schema。
  - **校验器**：`scripts/check_runtime_objects.py` 仅标准库，E01–E08 结构校验（缺工序、未登记工件、未实现检查/方法引用、counts 漂移、字节漂移）与 W01–W03 告警；`--write` / `--check` / `--self-test` / `--root` 四通道，自测在临时目录构造最小夹具、不读真实仓库文件。
  - **告警事实（W01 恰 4 条，不在本批接入）**：`evm.currency_match`、`risk.category_registered`、`schedule.duration_limit`、`status.currency_match` 已实现但未被任何任务或工序引用，指向 G-023/G-024/G-025 的关闭工作，属另一批；本批如实记录，不改源文件凑数。
  - **钉扎**：新增脚本以固定字面量「无复核声明（不构成认可，不放行）」登记（`check_checker_pins --write --basis`，30 对象、basis 升级 0），`no-review-declarations.json` checker 组增 T-221 条；未改任何既有钉扎对象，`validation/pinned/checker.py` 零 diff。按 AGENTS.md 3.5.3 以 `--no-verify` 提交（Hook-Bypass-Reason: pin-review-debt；Hook-Bypass-Items: T-221），复核债 T-221 到期「批次 0165 复核完成前」。
  - **TODO**：新建 T-221（`open`，结果登记（非同源复核），依赖「批次 0164 提交落地」）；T-151 追记清单产出、保持不关闭（R1/R2/R3 未完成）；T-153 未动。
- **检查器实测**：`check_runtime_objects --check` rc=0（汇总行与执行单 §2.5 逐字一致，W01 恰 4 条逐条列出）；`--self-test` 6/6；`check_checker_pins` rc=1（恰 1 条：新脚本无复核声明）；`check_ledger_invariant` rc=0；`check_state` rc=0；`test_state` 6/6；`check_anchors` rc=0；`check_spec_pins` rc=0（21 区段）；`check_glossary_usage` rc=0；`check_gap_ledger` rc=0（首行「缺口台账核查：29 条（open 8 / closed 21）；L1 12 / L2 11 / L3 6；到期 0；核查矩阵 0/17 consistent。」）。
- **关联**：T-151、T-153、T-221、ADR-0028。
- **状态**：生效（--no-verify 例外，复核债 T-221 未清偿）。

### 批次 0165 — 2026-11-23 — 第三十四轮收尾：落复核 basis 并关闭 T-221（全量钩子）

- **性质**：第三十四轮收尾，只落 basis 与状态，不改脚本、清单或运行期数据。
- **涉及文件**：`scripts/checker-pins.json`（仅 1 个对象的 `basis` 一行）、`scripts/no-review-declarations.json`（`checker` 组清空）、`TODO.md`（T-221 `done`、T-151 `in-progress`）、`CHANGELOG.md`。
- **变更摘要**：
  - **落 basis**：对象 `scripts/check_runtime_objects.py`，复核基线 `eca77cb`，产物 `/home/wgz/projects/skills/2026-11-23/review-b31/REPORT_eca77cb.md`（244 行，sha256 `586bdb575c5123f9c77c72e7d4c8ee89eb007473a4c576f68b4bc0d61ca1b64f`，末行「认可」），结论认可。`--write --basis` 报「basis 升级 1 个」，`checker-pins.json` 仅该对象 `basis` 一行变化（`sha256` 未动），`validation/pinned/checker.py` 零 diff。
  - **台账**：`no-review-declarations.json` 的 `checker` 组清空；`check_ledger_invariant` rc=0；`check_checker_pins` rc=0（30/30），由 0164 的 rc=1 恢复全绿。
  - **任务**：T-221 `done`；T-151 `open` → `in-progress`（R1/R2/R3 未完成）；T-153 未动。
  - **复核附注**：篡改磁盘 `counts` 时先由 E08（字节不一致）拦截；E07 只在再生成结果自身不自洽时触发，二者不重复，属设计内分工。
- **检查器实测**：pins rc=0、invariant rc=0、check_state rc=0、test_state 6/6、anchors rc=0、spec_pins rc=0、glossary rc=0、`check_runtime_objects --check` rc=0、`--self-test` 6/6。
- **关联**：T-151、T-153、T-221、ADR-0028。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0166 — 2026-11-23 — T-153 第二批：定稿 v0.9.0 运行期缺口发布门槛（纯文档，全量钩子）

- **性质**：T-153 第二批，纯文档定稿；不改缺口状态、不改钉扎、不关闭任何缺口。
- **涉及文件**：`ROADMAP.md`、`spec/GAP_LEDGER_MECHANISM.md`、`TODO.md`、`CHANGELOG.md`、`knowledge/glossary-usage.json`。
- **变更摘要**：
  - `ROADMAP.md` 新增「v0.9.0 运行期缺口发布门槛」小节（第 1 节，发布口径 7.9 与 v1.0.0 段之后、里程碑之前）：5 条运行期缺口（G-023/G-024/G-027/G-028/G-029）进门槛，3 条（G-017/G-025/G-026）维持原等级转维护期。
  - 分组取证：依据 `runtime/runtime-objects.json` 逐条落对象——G-023 命中 `status-snapshot`/`evm-record`、`status.*`/`evm.*`、`budget.currency_match`、`CFG-09`；G-024 命中 `dependency-graph`、`schedule.critical_path`；G-027 命中 `CFG-03`、`deviation.thresholds_configured`/`deviation.dimensions`/`deviation.custom_metric`、`deviation.map`；G-028 命中 `CFG-14`、`risk.scale_in_range`/`risk.band_consistent`、`risk.ranking`；G-029 命中 `dependency-graph`、`dep.wbs_mapping`/`schedule.critical_path`。G-017 对象 `scripts/check_three_table.py` 不在清单（检查器能力边界）；G-025 对象 `risk-register`/`risk.*` 在清单内但属已接受的表示层限制（台账：「登记即可，不扩枚举」）；G-026 的 32 题模型臂与 `validation/d6/acceptance.json` 不在清单（本地线已移交 T-179）。
  - `spec/GAP_LEDGER_MECHANISM.md` §3.6.5 段末追加一句指针；`TODO.md` T-153 追加批次 0166 追记（状态保持 in-progress，T-151 未动）。
  - 处置出口：G-023 `check-change`；G-027/G-028 `check-change`（修法已实现，待复核，仅凭非同源复核产物关闭）；G-024/G-029 待人类裁定（三选一 / 二选一）。
- **附加**：`check_glossary_usage.py --write` 重生成 `knowledge/glossary-usage.json`（ROADMAP 行号位移：删 12 处、增 12 处，均为 +34 行位移），`GLOSSARY.md` 生成块无变化（该块只列文件、不列行号），`spec-pins` 不进入改动面。
- **依据**：ADR-0028 决定二 + 批次 0164 清单（`runtime/runtime-objects.json`，sha256 `5a9191a3…`）+ 批次 0165 复核（基线 `eca77cb`，结论认可）。
- **未动**：`GAP_LEDGER.md` 一字未改，8 条 open 的状态/等级/处置出口列均未改；`GLOSSARY.md`、`runtime/runtime-objects.json`、两个 pins、ADR-0028、钩子、contracts、validation 均未动。
- **检查器实测**：check_glossary_usage rc=0、check_spec_pins rc=0（区段 21/21，问题 0）、anchors rc=0、runtime_objects --check rc=0、checker_pins rc=0（30/30）、invariant rc=0、check_state rc=0、全量钩子 rc=0。
- **关联**：T-153、T-151、ADR-0028。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0167 — 2026-11-23 — T-153 第三批：登记钉扎缩减与发布路径 ADR（proposed）+ 30/21/29 只读盘点（纯文档，全量钩子）

- **性质**：T-153 第三批，纯文档（ADR proposed + 只读盘点）；不改 pins、钩子、检查器，不关闭任何缺口。
- **涉及文件**：`adr/0029-pin-shrink-and-release-path.md`（新建）、`TODO.md`、`CHANGELOG.md`。
- **变更摘要**：
  - 新增 **ADR-0029**，状态 `proposed`，决策者为**待人类责任方裁定**。含 checker-pins 30 / spec-pins 21 / pre-commit 29 三张逐项盘点表（每行带可核对判定依据）；汇总 checker-pins 30→11、spec-pins 21→3、pre-commit 29→≤5；给出 5 个候选发布路径检查器（运行期自测 + 3 trust root + 运行期清单校验器）与理由；替代方案 4 个（甲建议／乙仅 4 条／丙保留 check_state／丁不缩减）逐项写后果与拒绝理由；含采纳后待改清单 6 项、与 T-149/T-159 的关系、「本批不做的事」与「效力声明」。
  - 盘点口径：以「对象漂移是否改变 pm_check 对运行期工件的退出码与 findings」为判据，依据运行期调用链（pm_check import config_codes/pm_caps/pm_config/pm_schema，读 runtime/ 工件与工序；pm_config/config_codes 读两份配置 schema；test_pm_runtime import 五模块）与 `runtime/runtime-objects.json`（批次 0164，sha256 `5a9191a3…`）。记「是」者：checker 6 项运行期执行器/自测、spec 3 个运行期 schema；trust root 4 项与运行期清单校验器保留。
  - `TODO.md` T-153 追加批次 0167 追记（状态保持 in-progress，T-151 未动）。
- **本批未做**：未改任何 pins、钩子、检查器、`scripts/check_state.py`、scripts/、contracts/、validation/、runtime/；未标 accepted；未补 STATE 行；未改 GLOSSARY 生成块；未关闭任何缺口。
- **检查器实测**：check_glossary_usage rc=0、check_spec_pins rc=0（21/21）、check_anchors rc=0、check_ledger_invariant rc=0、checker_pins rc=0（30/30）、check_state rc=0、全量钩子 rc=0。
- **依据**：ADR-0028 决定二 + 批次 0164 运行期对象清单 + 批次 0166 发布门槛定稿。
- **关联**：T-153、T-151、ADR-0028、ADR-0029。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0168 — 2026-11-23 — T-153 第四批：修订 ADR-0029（补宪法准入边界与 D5 承接，仍 proposed；纯文档，全量钩子）

- **性质**：T-153 第四批，纯文档（ADR proposed 修订）。摘要：修订 ADR-0029：补宪法准入边界与 D5 承接，状态仍 proposed；未改任何 pins、钩子、检查器。
- **涉及文件**：`adr/0029-pin-shrink-and-release-path.md`、`TODO.md`、`CHANGELOG.md`。
- **变更摘要**：
  - 新增「宪法边界」小节，纠正 `check_no_raw_material.py` 归类：它是 CONSTITUTION 第 13 条原始资料入库禁令在提交口的机械执行体（13.3 非零即阻断提交，L321），落在第 5 条保护清单（L125），13.5（L329）禁降 13.3 阻断强度；**因此本 ADR 不把该检查器按普通治理检查降级**，降低强度须走第 5 条特殊程序或本 ADR 内替代承接并显式裁定。
  - 候选发布路径改两案并列：**甲一（推荐）**门禁 5 条＝test_pm_runtime ＋ check_no_raw_material ＋ 3 trust root（均为现有钩子命令，无需新增接线）；check_runtime_objects 门禁转维护期但仍钉扎保留在 11 个运行期相关对象内，补偿三件（仍钉扎、维护期定期运行 --check、runtime/ 事实源变更后手工重跑 --check）；checker-pins 30→12（11 运行期相关＋宪法执行体）、spec-pins 21→3、pre-commit 29→5。**甲二（备选）**维持 0167 门禁集、check_no_raw_material 转维护期，明写「本仓把入库禁令的提交阻断降为人工核查，接受该风险」，须人类责任方按第 5 条以「显式接受降低」独立裁定（2026-11-15 分区准入裁定不构成先例，不得援引）。替代方案保留原乙/丙/丁，新增甲二。
  - 新增「发布一致性承接（D5）」小节，把「须另行承接」落成可核对动作：v0.9.0 打标走 release-bootstrap 通道；发布提交附 `python3 scripts/check_state.py` rc=0 输出，粘贴位置二选一并固定为 CHANGELOG 发布条目「发布证据」行（STATE.md 是文件状态台账、不记录历史批次，故不选）；无证据不得打 tag，执行者（人类责任方）与三处核对位置（trailer Hook-Bypass-Verified / CHANGELOG 发布证据行 / manifest-tag 一致性）逐项写明；另建独立发布检查器须另开 ADR。
  - 文末新增「修订记录」（0168 条目）；表一/表三对应行、汇总与候选清单、结果（正面/负面）、跟进事项同步对齐甲一。状态仍 proposed，决策者仍「人类责任方（待接受）」，未标 accepted。
  - `TODO.md` T-153 追加批次 0168 追记（状态保持 in-progress，T-151 未动）。
- **本批未做**：未改任何 pins、钩子、检查器、`scripts/check_state.py`、scripts/、contracts/、validation/、runtime/、AGENTS.md、CONSTITUTION.md；未标 accepted；未补 STATE 行；未改 GLOSSARY 生成块；未关闭任何缺口。
- **检查器实测**：check_glossary_usage rc=0、check_spec_pins rc=0（21/21）、check_checker_pins rc=0（30/30）、check_ledger_invariant rc=0、check_anchors rc=0、check_state rc=0、全量钩子 rc=0。
- **依据**：CONSTITUTION 第 13 条（13.3/13.5）与第 5 条保护清单 + ADR-0028 + 批次 0167 盘点。
- **关联**：T-153、ADR-0029、ADR-0028。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0169 — 2026-11-23 — T-153 第五批：接受 ADR-0029（甲一），状态改 accepted（纯文档，全量钩子）

- **性质**：T-153 第五批，纯文档（接受事实登记）。摘要：ADR-0029 由人类责任方接受（甲一），状态 proposed → accepted；未实施任何缩减。
- **涉及文件**：`adr/0029-pin-shrink-and-release-path.md`、`TODO.md`、`CHANGELOG.md`。
- **变更摘要**：
  - ADR-0029 头部：状态 proposed → accepted；决策者记为人类责任方（用户）；新增接受日期 2026-11-23（接受甲一）。
  - 「决定」首段、「本批不做的事」状态条、「效力声明」第 1 条同步为已接受：接受不等于实施，两个 pins、钩子、检查器与 check_state.py 仍未改动，落地须另开执行批，按 3.5.3 走「执行批 + 非同源复核 + 收尾批」。
  - 「修订记录」追加 0169 条；全文一致性甄别：「待接受/待裁定采纳」表述改为已接受，「采纳后另开执行批」等实施约束保留；甲一/甲二实体内容、盘点表数据、D5 承接动作未改；0168 修订记录「状态仍为 proposed」属历史记录，不改。
  - `TODO.md` T-153 追加批次 0169 追记（状态保持 in-progress，不关闭；剩余＝落地批：两个 pins 缩减、钩子压到 5 条、AGENTS.md 3.5/7bis 与 check_state.py 同步、维护期清单登记；须「执行 + 非同源复核 + 收尾」）。T-149、T-151、T-159 未动。
- **本批未做**：未实施任何缩减——未改任何 pins、钩子、检查器、`scripts/check_state.py`、scripts/、contracts/、validation/、runtime/、AGENTS.md、CONSTITUTION.md；未关闭 T-153；未补 STATE 行；未改 GLOSSARY 生成块；未关闭任何缺口。
- **检查器实测**：check_glossary_usage rc=0、check_spec_pins rc=0（21/21）、check_checker_pins rc=0（30/30）、check_ledger_invariant rc=0、check_anchors rc=0、check_state rc=0、全量钩子 rc=0。
- **依据**：人类责任方 2026-11-23 裁定接受甲一（钉扎 30→12 / spec 21→3 / 门禁 29→5；门禁＝运行期自测 + 宪法入库禁令 + 3 trust root；check_runtime_objects 转维护期但仍钉扎）。
- **关联**：T-153、ADR-0029、ADR-0028。
- **状态**：生效（全量钩子，未绕过）。

### 批次 0170 — 2026-11-23 — T-153 第六批：落地 ADR-0029 甲一（pins 30→12 / spec 21→3 / 门禁 29→5，--no-verify + pin-review-debt）

- **性质**：T-153 落地执行批（甲一）。摘要：checker-pins 收窄到 12 个运行期相关对象、spec-pins 收窄到 3 个运行期契约区段（`AGENTS.md#3.5` 退出钉扎）、pre-commit 门禁压到 5 条；两个 pins 检查器与钩子、入库禁令自测属受钉对象改动，未经非同源复核，按 AGENTS 3.5.3 走 `--no-verify` + `pin-review-debt` 三 trailer，登记 T-222–T-225 四条到期项；另含 CHANGELOG 滚动归档（新建 `CHANGELOG-archive.md`）与两个维护期检查器适配（`check_anchors`、`check_glossary_usage`，均不在钉扎面、不建债），并新增普通待办 T-226 追认归档规则。
- **涉及文件**（恰 16 文件）：`scripts/check_checker_pins.py`、`scripts/check_spec_pins.py`、`scripts/check_state.py`、`scripts/check_no_raw_material.py`、`scripts/check_anchors.py`、`.githooks/pre-commit`、`AGENTS.md`、`scripts/README.md`、`CHANGELOG-archive.md`（新建）、`scripts/checker-pins.json`、`scripts/spec-pins.json`、`GLOSSARY.md`、`knowledge/glossary-usage.json`、`scripts/no-review-declarations.json`、`TODO.md`、`CHANGELOG.md`。
- **变更摘要**：
  - `scripts/checker-pins.json` 30→12 键（保留 12 个运行期相关对象，删 18 个维护期键，含 `validation/checker-prototype/checker.py`、`validation/pinned/checker.py`、`check_state.py` 等）；`scripts/spec-pins.json` 21→3 区段（只留 `contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、`runtime/artifacts/deviation-report.schema.json`，`AGENTS.md#3.5` 及其余 18 区段退出钉扎，文件本身一律不删）。
  - `scripts/check_checker_pins.py`（债 T-222）：受保护对象枚举由全仓 `git ls-files` 收窄为 `checker-pins.json` 的 `scripts` 键唯一作用域；`--write` 不再自动新增键；保留「维护期脚本 N 个未钉扎」信息行；快照漂移检查保持原逻辑（实测「快照 一致」）；命令行选项未删。
  - `scripts/check_spec_pins.py`（债 T-224）：硬编码 `SECTIONS` 21→3；默认模式 rule 2（`contracts/schema` 全量自动发现强制登记）整段删除，`discover_schema_files` 函数与 evaluate 调用循环一并移除（`grep -rc discover_schema_files scripts/` 全 0）；三个保留区段的解析、指纹、`--write`、registry 校验与无复核声明处理一律未改；命令行选项未删。
  - `.githooks/pre-commit`（债 T-223）：门禁 29→5 条（固定顺序：运行期执行器自测 / 原始资料入库禁令 / 检查器绑定 / 规格钉扎 / 登记键不变量）；被移出的 24 条命令以注释逐条备查（名称＋原用途），对应脚本一律保留转维护期；`run_check` 函数与失败汇总逻辑未改。
  - `scripts/check_state.py`（解耦，不在 12 钉扎对象，不建债）：删除对 `check_three_table.py`（三表机械对照核查）与 `check_glossary_usage.py`（术语使用位置核查）的两处内部复跑及随之失效的 `check_external` 函数；**自本批起不再复跑维护期或门禁检查器**；D5 必需机械核对（`manifest.json` ↔ 最新 annotated tag、发布留痕 trailer ↔ `TODO.md` 到期项、跟踪文件合法性、调度文档口径）保留，rc=0，仍是 D5 发布证据来源。
  - `scripts/check_no_raw_material.py`（债 T-225）：仅改 `T-NRM-10[zone-pin]` 自测用例——原断言两个已删 spec 键（`spec/ACCESS_ZONES.md`、`contracts/schema/pm-slot-contract.schema.json`）必须被钉扎，反转为断言两键已退出 spec-pins 钉扎（本批后仍成立的事实）；主逻辑、`--root`/`--self-test` 选项与其他用例一律未改；`--self-test` 83/83 全绿（条数不变，用例改写非删除）。
  - `AGENTS.md` 3.5：新增「提交前门禁」段（5 条 `run_check` 逐字＋计数 12 对象 / 3 区段（三键全名）/ 5 条＋其余转维护期按需＋「`AGENTS.md` 3.5（含 3.5.1–3.5.3）自本批起不再受 spec-pins 钉扎，变更转人工审阅」＋依据 ADR-0029 accepted）；3.5.3 适用对象段改 checker 侧 registry 12 唯一作用域（不再全仓枚举、`--write` 不自动新增键）＋spec 侧只钉 3 运行期契约＋新增 schema 须人工加 `SECTIONS` 并登记（rule 2 已删），保留 ADR-0026 句；7bis 第 4 条改门禁 5 命令＋维护期按需口径，保留 `hooksPath` 启用句。硬规则 1–5 与 7bis 第 5 条逐字未动。
  - `scripts/README.md`：脚本清单拆「门禁 5 条 / 维护期按需」两段（维护期每条写命令＋原用途＋运行时机；补 `test_pm_runtime`、`check_runtime_objects`、原型 6 扫描行，保留 `config_codes` 与数据文件行）；写明 spec 只钉 3＋其余转人工＋人工登记句＋责任方（人类责任方，改动者同批登记并安排非同源复核）＋触发条件（新增/改动运行期契约 schema）；`check_checker_pins` 行删「全仓 `.py`」改 registry 12 唯一作用域，`check_spec_pins` 行删旧区段枚举与自动发现改 `SECTIONS` 3 硬编码＋人工登记；测试节改维护期口径（`test_pm_runtime` 门禁第 1 条、余测试出钩子、补 `test_state` 行）；「提交前接入」旧 18 命令块换 5 条门禁（保留 `hooksPath` 与 `--no-verify` 例外段）；`check_three_table` 与 `check_state` 解耦表述同步。
  - 数据重冻：`check_checker_pins.py --write` 登记 12 对象、无复核声明恰 4 条（`check_checker_pins.py`、`check_spec_pins.py`、`.githooks/pre-commit`、`check_no_raw_material.py`），其余 8 键沿用原非同源复核 basis（哈希未变）；`check_spec_pins.py --write` 登记 3 区段、本次新增或变更 0、basis 升级 0（三区段 basis 保留，S8 清）。
  - `TODO.md` 新建 T-222–T-225 四条 `open` 债（一对象一条，四要素齐：改动对象 / 缺哪份复核 / 到期 M7（0171 立即清）/ 责任人 人类责任方（指派非同源复核方），`判定口径裁定` 列不填）；`scripts/no-review-declarations.json` `checker` 组恰 4 键、`spec` 组 `{}`，每条 `reason`/`missing_review`/`due`/`owner`/`todo` 五字段；`check_ledger_invariant.py` rc=0（键集合精确相等）。`AGENTS.md#3.5` 不建 spec 债（已退出钉扎）。另新增 **T-226**（普通 `open`，非债务、不入 `no-review-declarations.json`）：把归档规则（截止批次、滚动周期、索引、校验命令）写入文档并接受审阅，不得以「已在 0170 做过」为由关闭。
  - **CHANGELOG 滚动归档**（§2.6 授权，不建债）：新建 `CHANGELOG-archive.md`，把批次号 < 0150 的条目按原顺序**逐字**搬入（首部 4 行说明：归档性质 / 截止批次 0149 / `CHANGELOG.md` 为唯一追加区 / 归档不再新增）；`CHANGELOG.md` 顶部留一行指针，其后接 0150–0170。**字节守恒**：以 `git show HEAD:CHANGELOG.md`（523354 字节）为基准，归档正文 472998 + 保留段（0150–0169）50356 = 523354，`diff` 空、两侧 `sha256sum` 均为 `36499955f35cfc2f4fe3457308038ea38c59ed0936a20f54cd915ebc56368541`；未整理、重排、修正任何历史条目。不改 `check_no_raw_material` 阈值与主逻辑。
  - **S12 维护期检查器适配**（§2.7 授权，两者均不在 12 钉扎对象、不建债、不重冻 pins）：① `scripts/check_anchors.py` 仅把 `CHANGELOG-archive.md` 加入 `HISTORICAL_FILES`（与 `CHANGELOG.md` 同级，享 I-AS-OF 豁免），其余规则与判定逻辑未改——归档触发的 91 条 E-FILE-MISSING 归零，`check_anchors` rc=0；② `scripts/check_glossary_usage.py` **未改代码**，跑 `--write` 重生成 `GLOSSARY.md` 第 4 节生成块与 `knowledge/glossary-usage.json` 随批提交，`check_glossary_usage` rc=0、`check_spec_pins` rc=0（S12 清，无需最小排除）。豁免只影响「文件是否存在」检查，归档正文仍逐字守恒。
- **本批未做**：未删任何脚本/文件/规格正文；未动 `contracts/`、`runtime/`、`validation/`、`GAP_LEDGER.md`（自验 #12 差集空）；未为使钩子变绿回填 basis、删债务检查或去掉 pins 调用（S3）；未关闭 T-153/T-149；未补 STATE 行；未关闭任何缺口；未改 `manifest.json`/发布点；未改 `check_no_raw_material` 阈值与主逻辑、未改 `check_glossary_usage` 代码（仅 `--write` 重生成基线）。
- **检查器实测**：`check_checker_pins` rc=1（登记 12 对象，无复核声明恰 4 条，**设计内**，待 0171 复核 + 0172 收尾恢复 rc=0）；`check_spec_pins` rc=0（区段 3，无复核声明 0）；`check_ledger_invariant` rc=0（checker 4 键 / spec 0 键）；`check_state` rc=0（开发态警告：HEAD 领先 v0.5.1）；`check_no_raw_material --self-test` 83/83 全绿；`check_anchors` rc=0（E-FILE-MISSING 0，仅 5 条既有 W-BASELINE-MISSING）；`check_glossary_usage` rc=0；快照「一致」；提交前 `bash .githooks/pre-commit` rc=1（阻断于门禁第 3 条检查器绑定，4 条无复核声明，预期，未回填 basis）。
- **钩子绕过**：本批以 `git commit --no-verify` 提交（提交＝本批提交）；`Hook-Bypass: pin-review-debt`、`Hook-Bypass-Reason: 钉扎面收缩与钩子收敛未复核，依 AGENTS 3.5.3 走临时通道`、`Hook-Bypass-Items: T-222,T-223,T-224,T-225`。到期项登记于 `TODO.md` T-222–T-225 与 `scripts/no-review-declarations.json`（逐对象一条，未批量豁免）。
- **依据**：ADR-0029（accepted，甲一）＋ AGENTS 3.5.3 钉扎面未复核例外通道 ＋ 人类责任方裁定（解耦 `check_state`、zone-pin 自测回归本批修）。
- **关联**：T-153、T-149、T-222、T-223、T-224、T-225、T-226、ADR-0029、ADR-0026。
- **状态**：生效（`--no-verify` + `pin-review-debt` 三 trailer；钉扎面未复核，T-222–T-225 待第四十轮复核 + 第四十一轮收尾）。

---

### 批次 0172 — 2026-11-24 — 第四十一轮收尾：落第四十轮复核 basis 并清偿 0170 复核债（全量钩子）

- **性质**：复核结果落盘与欠账清偿（无代码改动，无行为变更）。
- **涉及文件**（恰 4 文件）：`scripts/checker-pins.json`、`scripts/no-review-declarations.json`、`TODO.md`、`CHANGELOG.md`。
- **摘要**：四个对象（`.githooks/pre-commit`、`scripts/check_checker_pins.py`、`scripts/check_no_raw_material.py`、`scripts/check_spec_pins.py`）的 basis 由「无复核声明（不构成认可，不放行）」升级为第四十轮非同源复核记录（复核单 round40-review.md，独立取证，2026-11-24；产物 `2026-11-23/review-b40/REPORT_8837f2.md`，sha256 `1546140b7467742527527f57cc7a8750461a60234944be7895b300c72d826d1e`，复核基线 `8837f2745de9063004ead03fce96e895a559b779`，结论认可）；`no-review-declarations.json` 的 `checker` 组清空（`spec` 组保持 `{}`，其余键一字不动）；T-222–T-225 关闭；`check_checker_pins` 由 rc=1（4 条无复核声明）恢复 rc=0（12/12，问题 0）。`checker-pins.json` diff 恰 4 行 basis（4 增 4 删），四个 `sha256` 指纹未动、键数 12 不变、`validation/pinned/checker.py` 零 diff；落盘前 `valid_basis()` 回灌自检 4 键均 `(True, '')`。
- **两处记录更正**（来自第四十轮复核问题清单，按「历史不改写、偏差记新条」处理，0170 条目原文不动）：
  - 0170 条目写「91 条 E-FILE-MISSING」不准确：91 是归档触发的**全量错误行数**，其中 `E-FILE-MISSING` 55、`E-AMBIGUOUS` 28、`E-LINE-LOCATOR` 8（复核实测）。
  - 0170 单据与条目称 anchors 豁免「只影响文件存在性」不准确：`is_historical()` 是父提交已有的 as-of 降级，作用于行号定位、文件存在、稳定 ID 目标、ID 编号 4 处判定；0170 只把 `CHANGELOG-archive.md` 加入集合，未新增规则逻辑。
- **检查器实测**：`check_checker_pins` rc=0（登记 12 对象，维护期脚本 18 未钉扎，快照一致，问题 0）；`check_spec_pins` rc=0（区段 3，问题 0）；`check_ledger_invariant` rc=0（checker/spec 两组恰好相等）；`check_state` rc=0（开发态警告：HEAD 领先 v0.5.1）；`test_state` 6/6；`check_glossary_usage` rc=0（术语基线未刷新，无 `knowledge/glossary-usage.json` 改动）。
- **关联**：T-222、T-223、T-224、T-225、ADR-0029。
- **状态**：提交（常规提交，全量钩子绿，未走 `--no-verify`）

---

### 批次 0173 — 2026-11-24 — T-227 修复＋T-153 收口前置：归档规则成文、维护期核查清单、验证链表述同步

- **性质**：维护期脚本回归修复（T-227）＋ ADR-0029 文档尾账补齐（T-226 规则成文、维护期核查清单、验证链表述同步）。零受钉对象改动、零钉扎面改动；全量钩子常规提交。
- **涉及文件**（恰 12 文件）：`scripts/check_three_table.py`、`scripts/test_check_table_mutations.py`、`scripts/test_checker_pins.py`、`scripts/test_spec_pins.py`、`scripts/check_changelog_archive.py`（新增）、`scripts/README.md`、`AGENTS.md`、`spec/VALIDATION_CHAIN.md`、`CHANGELOG.md`、`TODO.md`、`GLOSSARY.md`、`knowledge/glossary-usage.json`（后两者为术语基线 `--write` 重生成）。
- **变更摘要**（§1–§5 各一句）：
  - §1：按上层定稿补丁（sha256 `191cec34fe8e84a742f06291902262391dae08958748ee19156894a0ebd8546e`，4 文件 560+/846−）修复 0170 致的四项维护期命令回归，不动钉扎面、不回退 0170 缩减。
  - §2：新增维护期脚本 `check_changelog_archive.py`（字节守恒五项核对，不入门禁、不进钉扎面），归档规则写入 `AGENTS.md` 3.1，恢复 `CHANGELOG.md` 文件头。
  - §3：`scripts/README.md` 登记 `check_changelog_archive.py` 行与「维护期核查清单」小节（触发型/周期型/责任方/退出门禁的 18 区段清单）。
  - §4：`spec/VALIDATION_CHAIN.md` §3.6.7/§3.6.8 五处与 `AGENTS.md` 3.5 附属清单一处表述同步至已落地事实。
  - §5：T-227 以 `done` 登记关闭；T-226 转 `in-progress` 待人工审阅；T-153 保持 `in-progress` 并补 ADR-0029 跟进事项逐条对照表（六条均有承接）。
- **T-227 发现经过与四项失败原因**：批次 0170（落地 ADR-0029 甲一）使四项维护期命令由 rc=0 变为运行失败；0170 自验、第四十轮复核与 0172 收尾都只核了门禁 5 条与四个受钉对象，未覆盖。基线实测：`281f402` 处维护期命令矩阵 24 行全部 rc=0；`4b0621c` 处四条失败——`scripts/check_three_table.py`（rc=1：规则 8 到 `scripts/spec-pins.json` 取已退钉的 A.2 登记项核对签收行）、`scripts/test_check_table_mutations.py`（rc=2：连带「基线未通过」）、`scripts/test_checker_pins.py`（rc=1：`KeyError: 'scripts/check_sample.py'`，旧「全仓 `.py` 一律登记」语义）、`scripts/test_spec_pins.py`（rc=1：`StopIteration`，目标区段已退 `SECTIONS`）。
- **修复方式（规则 8 新语义，逐字取自 T-227 行）**：规则 8 改为直接向 git 取证（基线须为 HEAD 祖先且基线处 A.2 区段文本与当前逐字一致，比较剔除那一条模板签收行并忽略区段末尾空行；日期仅校验格式；新增本地形状检查：模板签收行至多一行且为区段最后一条非空行）；三个测试脚本改为 ADR-0029 落地后语义（CP19 不阻断只报数、CP25 登记键哈希阻断、spec 测试钉三个保留区段 29 条、S 正负例 14 条）。
- **保障口径变化（逐字取自 T-227 行）**：A.2 签收行日期不再构成复核发生的证据（原证据核验在 `check_spec_pins.py`，随登记项失去对象）；形状违规若已提交进基线由本地形状检查阻断，不再依赖登记项。
- **四个测试脚本新条数**：`test_check_table_mutations` A.2 签收正负例 14 条、`test_checker_pins` 25 条、`test_spec_pins` 29 条；`test_check_table_mutations.py` 内置变异集 21 条全部被抓到、A.2 签收正负例 14 条符合预期（起草方另做的 3 项形状检查开发期反证未纳入脚本、不计入台账）。
- **维护期命令矩阵（改前，`4b0621c` 工作区，24 行，四条非 0）**：

```
rc=0 check_state
rc=0 check_anchors
rc=0 check_ledger_landings
rc=1 check_three_table
rc=0 check_coverage_gate
rc=0 check_glossary_usage
rc=0 check_gap_ledger
rc=0 check_dependency_pins
rc=0 check_clause_basis
rc=0 check_runtime_objects
rc=0 validate_ontology
rc=0 config_codes
rc=1 test_checker_pins
rc=1 test_spec_pins
rc=0 test_coverage_gate
rc=2 test_check_table_mutations
rc=0 test_dependency_pins
rc=0 test_state
rc=0 proto --quiet
rc=0 proto --aggregation-order
rc=0 proto --missing-key-sweep
rc=0 proto --null-sweep --quick
rc=0 proto --nested-missing-sweep
rc=0 proto --enum-sweep
```

- **维护期命令矩阵（改后，24 行全 rc=0）**：

```
rc=0 check_state
rc=0 check_anchors
rc=0 check_ledger_landings
rc=0 check_three_table
rc=0 check_coverage_gate
rc=0 check_glossary_usage
rc=0 check_gap_ledger
rc=0 check_dependency_pins
rc=0 check_clause_basis
rc=0 check_runtime_objects
rc=0 validate_ontology
rc=0 config_codes
rc=0 test_checker_pins
rc=0 test_spec_pins
rc=0 test_coverage_gate
rc=0 test_check_table_mutations
rc=0 test_dependency_pins
rc=0 test_state
rc=0 proto --quiet
rc=0 proto --aggregation-order
rc=0 proto --missing-key-sweep
rc=0 proto --null-sweep --quick
rc=0 proto --nested-missing-sweep
rc=0 proto --enum-sweep
```

- **归档脚本对 0170 归档实测输出（`python3 scripts/check_changelog_archive.py 281f402 150`，五项通过、rc=0）**：

```
[通过] 文件头（标题与登记规则）留在现文件，除指针行外未改
[通过] 旧段（截止批次之前）逐字在归档内
[通过] 保留段是现文件条目区的前缀
[通过] 归档不含截止批次及之后的条目
[通过] 现文件不含截止批次之前的条目
rc=0
```

  负例：`281f402 160` rc=1、`281f402 149` rc=1、`281f402 abc` rc=2、`deadbee 150` rc=2；`/tmp` 副本两变异（归档条目内插行、现文件 0150 条目正文改一字节）均 rc=1，分别报「旧段…」「保留段…」。
- **恢复文件头**：`CHANGELOG.md` 文件头 116 字节（「## 变更历史」＋登记规则行）已前置到指针行之前，`head -c 116` sha256 `2fb1967ff983c87458e864523fc9d0bbe21f921b80e52a1079aa09f49659d689` 与 `git show 281f402:CHANGELOG.md | head -c 116` 一致；指针行与全部条目不动，`CHANGELOG-archive.md` 未动。
- **检查器实测**：`check_checker_pins` rc=0（登记 12 对象，维护期脚本 19 未钉扎〔18→19 即新增归档脚本〕，快照一致，问题 0）；`check_spec_pins` rc=0（区段 3，问题 0）；`check_ledger_invariant` rc=0；`check_state` rc=0；`check_glossary_usage` 本批 `--write` 前 rc=1（43 项陈旧位置，AGENTS/README 插行致行号漂移）→ `--write` 重生成基线后 rc=0；`check_anchors` rc=0；`check_clause_basis`/`check_coverage_gate` rc=0（与改前同）。
- **关联**：T-153、T-226、T-227、ADR-0029。
- **状态**：提交（常规提交，全量钩子绿）

### 批次 0174 — 2026-11-24 — T-228 修复：规则 8 的 A.2 区段边界统一

- **性质**：维护期脚本回归修复（T-228）。只改 `scripts/check_three_table.py` 与 `scripts/test_check_table_mutations.py` 两个不在钉扎面的脚本，零受钉对象改动、零钉扎面改动；全量钩子常规提交。
- **涉及文件**（恰 4 文件）：`scripts/check_three_table.py`、`scripts/test_check_table_mutations.py`、`TODO.md`、`CHANGELOG.md`。
- **复核发现**：第四十三轮非同源复核（报告 `2026-11-24/review-r43/REPORT_0a9e92.md`，sha256 `150ef6200358ae27766a53e3f33f34437aaa04e91d3712ffe1a170c8b7fa6a9e`）判「不认可」。绕过复现命令（克隆副本中）：

```
# A.2 签收行前插 `### A.20 内插` 标题及其下新子句（`| `G-A1#9` | … |`）
python3 scripts/check_three_table.py --root "$PWD" --write   # 使 A 表自洽
# 再把签收行 `A.2 指纹` 替换为检查器报出的「当前 A.2 指纹」：
python3 scripts/check_three_table.py --root "$PWD"           # 旧实现 rc=0（放行）；新实现 rc=1（阻断）
```

  复核方只测「诱饵在签收行之前」；起草方另测「诱饵在签收行之后」，只收紧起始谓词仍放行。
- **根因**：签收行定位（遇 `### A.2` 前缀重进）、内容比较（下一个 `### ` 或前缀截断）、子句解析（全文件扫描）三处边界不一致。诱饵标题把新内容截到内容比较区段之外，同时把其下子句送进指纹与 A 表，形成「内容已改、指纹已同步」的假合规。
- **修法**（上层定稿补丁 sha256 `06a0a6ad38414b9e04b80caadc1a373fdfb972df11f0941b19edd063108a63c0`，15240 字节，2 文件 132+/42−）：新增 `a2_region` 一处定义 A.2 区段（严格 `### A.2` 标题起，至 `### A.1` 标题前，无 A.1 到文件尾），签收行定位、内容比较、子句解析、A 表重建共用；`is_a2_heading`/`is_a1_heading` 按标题判定而非 `### ` 前缀，`### A.20` 不算 A.2 标题；子句解析收敛到区段内；`git` 不可调用时输出可读错误并退出 1（原为 traceback）。
- **S11/S12**：`test_check_table_mutations.py` 增 S11（诱饵在签收行前）/S12（诱饵在签收行后），先 `--write` 后同步指纹，把判据收到规则 8。旧实现未阻断（rc=0），新实现阻断（rc=1，证据 `A.2 区段文本与当前不一致`）；A.2 签收正负例由 14 条增至 16 条，16/16 符合预期。
- **检查器实测**：`check_three_table` rc=0（指纹仍 `599889ae8c0e`，41 子句）；`test_check_table_mutations` 16/16；`test_checker_pins` 25/25；`test_spec_pins` 29/29。git 不可调用两次均 rc=1、`[错误] 无法调用 git` 开头、无 Traceback。克隆副本重演攻击 rc=1（证据含「A.2 区段文本与当前不一致」）。
- **维护期命令矩阵（24 行全 rc=0）**：

```
rc=0 check_state
rc=0 check_anchors
rc=0 check_ledger_landings
rc=0 check_three_table
rc=0 check_coverage_gate
rc=0 check_glossary_usage
rc=0 check_gap_ledger
rc=0 check_dependency_pins
rc=0 check_clause_basis
rc=0 check_runtime_objects
rc=0 validate_ontology
rc=0 config_codes
rc=0 test_checker_pins
rc=0 test_spec_pins
rc=0 test_coverage_gate
rc=0 test_check_table_mutations
rc=0 test_dependency_pins
rc=0 test_state
rc=0 proto --quiet
rc=0 proto --aggregation-order
rc=0 proto --missing-key-sweep
rc=0 proto --null-sweep --quick
rc=0 proto --nested-missing-sweep
rc=0 proto --enum-sweep
```

- **台账**：T-228 以 `done`（2026-11-24，批次 0174）登记关闭；T-227 状态不动（`done`），工作项追记复核发现与 0174 修复；T-153/T-226 不动（`in-progress`）。
- **关联**：T-228、T-227、ADR-0029。
- **状态**：提交（常规提交，全量钩子绿）。待第四十五轮复核（只覆 A2/A8/A10/A11/B1/B4/B7）。

### 批次 0175 — 2026-12-10 — 收口第四十五轮复核提示

- **性质**：维护期脚本的文档口径改写与用例收口。只改 `scripts/check_three_table.py` 与 `scripts/test_check_table_mutations.py` 两个不在钉扎面的脚本，零受钉对象改动、零钉扎面改动；全量钩子常规提交。三处均不改规则 8 的判定口径。
- **涉及文件**（恰 4 文件）：`scripts/check_three_table.py`、`scripts/test_check_table_mutations.py`、`TODO.md`、`CHANGELOG.md`。
- **复核报告**：第四十五轮非同源复核 `2026-11-24/review-t228/REPORT_694a47.md`（sha256 `5aa17cb3bfae48629c90237fc0404d6883b6e26a32e5396f24cc1311558822a1`），判「认可」，0 阻断 0 需修、6 条提示。
- **三处处置**：
  - P-1（docstring 共用关系口径）：`check_three_table.py` 的 docstring 第 8 条与 `a2_region` 说明改写为实际共用关系——`is_a2_heading` 一处判定、`a2_region` 据此给出区间；签收行定位、内容比较、子句解析共用 `a2_region`，A 表重建共用 `is_a2_heading`。无行为改动。
  - P-2（三闸零敏感）：`run_checker` 与 `signoff_case` 增加可选 `env`（默认 `GIT_ENV`）；`SIGNOFF_SCENES` 增 S13（真标题前插入 `### A.20 前置诱饵`、内容未变，期望通过）、S14（A.1 之下插入一行子句，期望通过）、S15（`PATH` 指向空目录，期望阻断且证据含 `无法调用 git`）。
  - P-3：A.2 签收正负例由 16 条增至 19 条。
- **检查器实测**：`check_three_table` rc=0（指纹仍 `599889ae8c0e`，41 子句）；`test_check_table_mutations` `19 条，符合预期 19 条`；`test_checker_pins` 25/25；`test_spec_pins` 29/29。S13 `通过/通过/0`、S14 `通过/通过/0`、S15 `阻断/阻断/1`（证据 `[错误] 无法调用 git（No such file or directory）；规则 8 依赖 git 取证，请确认 git 在 PATH 中`）。
- **三变异对应关系**（`/tmp` 克隆内单点变异，逐条还原后回到 19/19）：起点谓词退回前缀匹配 → 仅 S13 转「未通过」；子句解析退回全文件扫描 → 仅 S14 转「未通过」；去掉 git 捕获 → 仅 S15 转「未阻断」；三次计数均为 `19 条，符合预期 18 条` 且末行 `[失败]`。
- **维护期命令矩阵（24 行全 rc=0）**：

```
rc=0 check_state
rc=0 check_anchors
rc=0 check_ledger_landings
rc=0 check_three_table
rc=0 check_coverage_gate
rc=0 check_glossary_usage
rc=0 check_gap_ledger
rc=0 check_dependency_pins
rc=0 check_clause_basis
rc=0 check_runtime_objects
rc=0 validate_ontology
rc=0 config_codes
rc=0 test_checker_pins
rc=0 test_spec_pins
rc=0 test_coverage_gate
rc=0 test_check_table_mutations
rc=0 test_dependency_pins
rc=0 test_state
rc=0 proto --quiet
rc=0 proto --aggregation-order
rc=0 proto --missing-key-sweep
rc=0 proto --null-sweep --quick
rc=0 proto --nested-missing-sweep
rc=0 proto --enum-sweep
```

- **台账**：T-228 状态不动（`done`），工作项列追记第四十五轮复核结论与本批收口范围（P-1/P-2/P-3）；T-227/T-153/T-226 不动。
- **关联**：T-228。
- **状态**：提交（常规提交，全量钩子绿）。

### 批次 0176 — 2026-12-10 — 关闭 T-153 与 T-226（治理收口）

- **性质**：台账收口，不改任何受钉对象、脚本与规范正文。
- **关闭 T-153**：ADR-0029 六条跟进事项逐条承接（0170/0172/0173），0173 已按人类责任方裁定写明「待下一批关闭」；本批关闭。7.7 例外与 12 个受钉对象的复核要求不变。
- **关闭 T-226**：归档规则四项已成文（`AGENTS.md` 3.1、`CHANGELOG-archive.md` 文件头、`scripts/check_changelog_archive.py`）；人类责任方 `onlookor` 2026-12-10 审阅批准。
- **涉及文件**：`TODO.md`、`CHANGELOG.md`（若术语基线位移再加 `knowledge/glossary-usage.json`）。
- **关联**：T-153、T-226、ADR-0028、ADR-0029。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

### 批次 0177 — 2026-12-10 — 移除 TODO 末尾的 T-121 邮件附录

- **性质**：正文整理，不改变任何任务状态与判定口径。
- **改动**：`TODO.md` 删除末尾 33 行英文邮件正文（`#### 附录：T-121 邮件正文（英文）` 及其 `text` 围栏），并删掉该标题上方因此多余的 2 个连续空行（合计 35 行删除，`TODO.md` 257→222 行，末条非空行为 `| T-228 |` 表行，文件以单个换行结束）；T-121 行内「正文见下方附录」改为「正文原稿于 2026-12-10 按人类责任方要求从本文件移除，仓库内不再保留副本（历史版本仍可回溯）」。T-121 状态仍 `blocked-external`，收件人/发信人/失败码/解锁条件不变。
- **依据**：人类责任方 2026-12-10 指示。
- **涉及文件**：`TODO.md`、`CHANGELOG.md`（术语基线未位移，未加 `knowledge/glossary-usage.json`）。
- **关联**：T-121。
- **状态**：提交（常规提交，全量钩子绿，未走 `--no-verify`）

### 批次 0178 — 2026-12-10 — 关闭 G-024（期限上限下沉）并收口复核偏差

- **性质**：文档与案例说明收口，不改任何受钉对象、不改判定行为。
- **关闭 G-024**：第五十轮非同源复核认可（产物 `/home/wgz/projects/skills/2026-12-10/review-g024/REPORT_2369d5.md`，sha256 `dca17b166ced50a2807e2fbb38464d748d7b021c319abcf0fdcfe819d2c65ea6`，基线 `2369d59`，区段 `runtime/artifacts/dependency-graph.schema.json`，结论「认可」；0 阻断 3 需修 5 提示）；`GAP_LEDGER.md` 按 ADR-0028 保持只读、状态行不更新，现行状态以 `ROADMAP.md` 门槛表为准（该口径已写入该表下方说明）。
- **收口复核的三条需修**：M-2 `spec/PREDICATION_RULINGS.md` §3 首句改为历史叙述（§1 表 R2 裁定列同步记为「维持下沉（2026-12-10 人类责任方确认，按此关闭 G-024）」）；M-3 两件 UC 依赖图输入的 `provenance` 改写为「当时上限、已由批次 0129 下沉到 CFG-17」，同句过时断言在 `validation/cases/MANIFEST.md` 一并收口（该文件不在原单范围，经人类责任方裁定纳入）；M-1（四处「批次 0122」错号）**本批不修**——其中 `contracts/schema/runtime-config.schema.json` 在受钉面，须走「执行＋复核＋落 basis」，已登记为待办。
- **补记 H-2**：`runtime/artifacts/CONTRACTS.md` 增「期限与工期上限」一节。
- **涉及文件**（7 个）：`ROADMAP.md`、`spec/PREDICATION_RULINGS.md`、`runtime/artifacts/CONTRACTS.md`、`validation/cases/NAO-UNIVERSAL-CREDIT/inputs/dependency-graph.json`、`.../dependency-graph-no-lag.json`、`validation/cases/MANIFEST.md`、`CHANGELOG.md`（术语基线未位移，未加 `knowledge/glossary-usage.json`）。
- **关联**：G-024、T-150。
- **状态**：提交（常规提交，全量钩子绿，未走 `--no-verify`）

### 批次 0179 — 2026-12-10 — 关闭 G-029（契约严格度下沉到 CFG-19）

- **性质**：文档收口，不改受钉对象与判定行为。
- **关闭 G-029**：第五十二轮非同源复核认可（0 阻断、需修 2、提示 5；A1、B1/B2、B4、B5、B6、D2、D3 七项最低条件全满足）；证据见 `ROADMAP.md` 门槛表。`GAP_LEDGER.md` 保持 ADR-0028 只读，状态行不更新。
- **证据哈希口径**：G-029 行与复核报告引用均取**整文件** sha256 `fd6c834edd954d1bd5ab6c7af77eca2dd887c689690fd8e6e6939972b2c0e3cc`（`sha256sum` 可直接核对，与同目录侧车 `REPORT_2369d5.md.sha256` 同值）。报告表头自述的 `b3ef7fba…20de` 按其 §9 约定是「去掉该自哈希行后」的值，不作为关闭证据。
- **收口复核两条需修**：M-1 `ROADMAP.md` 的 G-029 行不再呈「待裁定」；M-2 `CONTRACTS.md` 增「契约严格度（CFG-19）」一节。
- **登记不复核的提示**：H-1（D6 验收配置无 `CFG-17`，当前 HEAD 下依赖图题全判 3）、H-2（`D6-PUB-08`/`D6-SYN-03` 由 3 变 2，题卡 `expected` 未加注）、H-3（`CFG-19` 缺失时 finding 的 `config_ref` 为空）、H-4（`wbs_node_ids: []` 被当缺失）、H-5（`config_drift` 退出码为 1，第五十二轮单卡误写 2）。**均不在本批修改**，H-1/H-2 随 D6 恢复批、H-3/H-4 按需另议。
- **涉及文件**：`ROADMAP.md`、`spec/PREDICATION_RULINGS.md`、`runtime/artifacts/CONTRACTS.md`、`CHANGELOG.md`（术语基线位移时加 `knowledge/glossary-usage.json`）。
- **关联**：G-029。
- **状态**：提交（常规提交，全量钩子绿，未走 `--no-verify`）。

### 批次 0180 — 2026-12-10 — 登记 ADR-0030（工件契约改由绑定拓扑断言保护）

- **性质**：治理决策登记，不改受钉对象、不改代码、不改判定行为。
- **决策**：工件契约默认不做内容钉扎；`spec-pins.json` 维持 3 个区段（两份配置 schema 与 `deviation-report`，不增不删）；7 个工件契约的 `x-checks` 绑定拓扑改由 `scripts/test_pm_runtime.py` 的三条断言保护（绑定完整、无死检查、绑定可执行）。
- **依据**：第五十轮复核实测"删掉 `dependency-graph` 的 `schedule.duration_limit` 绑定，五条门禁全部通过"；`git log -S'dependency-graph' -- scripts/spec-pins.json` 为空，确认 6 个工件契约从未被钉。
- **当前基线**：7 个契约 38 条绑定（`audit-trail` 5、`cost-budget` 5、`dependency-graph` 7、`deviation-report` 4、`evm-record` 6、`risk-register` 6、`status-snapshot` 5），`CHECK_REGISTRY` 38 项，双向无差集。
- **涉及文件**：`adr/0030-artifact-contract-binding-assertions.md`、`TODO.md`、`validation/cases/MANIFEST.md`、`CHANGELOG.md`。
- **关联**：`ADR-0030`；T-229/T-230/T-231（0181 执行批的绕过到期项）。
- **状态**：提交（常规提交，全量钩子绿，未走 `--no-verify`）
- **附带修正**：`validation/cases/MANIFEST.md` 第 34 行恢复 0178 规定措辞——原句把"已下沉到 CFG-17"插在"2028 目标无法表达"之前，使后者成为现在时断言，与 0129 后事实相反。

### 批次 0181 — 2026-12-10 — 绑定拓扑断言落地（ADR-0030）＋ G-024 批次号更正

- **性质**：受钉面改动，无现成复核，以「无复核声明」重写 pins 并登记。
- **实现 ADR-0030 决定 2**：`scripts/test_pm_runtime.py` 新增 9 条断言（契约集合一致、7 个契约绑定表逐条相等、绑定并集 == `CHECK_REGISTRY`），通过数 155 → 164。
- **批次号更正**：`runtime-config.schema.json`、`pm_caps.py`、`CHECKER_INPUT_SCHEMA.md` 三处「批次 0122」改为「批次 0129 契约 / 0130 运行时」。`runtime/demo/config.lock.json` 的历史 `reason` **按历史记录保留不改**，此处登记为已知错标。
- **文档同步**：`check_spec_pins.py` docstring 与 `AGENTS.md` 3.5.3 改为「工件契约不内容钉扎、绑定拓扑由断言保护」。
- **不改判定行为**：不新增/删除/改名任何检查，不改退出码，不改任何工件契约形状；`spec-pins.json` 仍 3 个区段。
- **涉及文件**：`contracts/schema/runtime-config.schema.json`、`scripts/pm_caps.py`、`scripts/test_pm_runtime.py`、`scripts/check_spec_pins.py`、`spec/CHECKER_INPUT_SCHEMA.md`、`AGENTS.md`、`TODO.md`、`scripts/checker-pins.json`、`scripts/spec-pins.json`、`scripts/no-review-declarations.json`、`CHANGELOG.md`（术语基线位移时加 `knowledge/glossary-usage.json`）。
- **钩子绕过**：`--no-verify`，`Hook-Bypass: pin-review-debt`，`Hook-Bypass-Items: T-229,T-230,T-231,T-232`；四个受钉对象均以「无复核声明（不构成认可，不放行）」登记，**不构成认可**，待第五十五轮复核后由收尾批落 basis。
- **关联**：ADR-0030、T-229、T-230、T-231、T-232。

### 批次 0182 — 2026-12-10 — 第五十五轮复核落盘并关闭 T-229–T-232

- **性质**：钉扎面复核落盘，不改任何受钉对象内容。
- **复核产物**：`review-r55/REPORT_c491db4_pm_caps.md`（`22f8902fff70…`）、`REPORT_c491db4_test_pm_runtime.md`（`aec17d4becab…`）、`REPORT_c491db4_check_spec_pins.md`（`7914e72fa488…`）、`REPORT_c491db4_runtime_schema.md`（`0aed9743a43c…`）；复核基线 `c491db4`，四对象结论均「认可」，0 阻断 / 0 需修 / 4 提示（提示不影响放行）。
- **落盘**：`scripts/checker-pins.json` 三对象与 `scripts/spec-pins.json` 一区段的 basis 由无复核声明替换为合格 basis；`sha256`、`anchor`、`history` 均未动。`scripts/no-review-declarations.json` 两组清空。
- **关闭**：T-229 / T-230 / T-231 / T-232 → done，证据为本条与四份复核产物。
- **检查器实测**：`test_pm_runtime` 164 通过；`check_checker_pins` rc=0；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_no_raw_material` rc=0；`check_state` rc=0。
- **关联**：ADR-0030；批次 0181。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

### 批次 0183 — 2026-12-10 — 第五十六轮复核落盘，关闭 G-027/G-028（G-023 并入币种前置后关闭）

- **性质**：调度文档收口 + 缺口关闭登记，不改受钉对象与判定行为。
- **关闭 G-027 / G-028**：第五十六轮非同源复核 3 份报告全 `认可`（0 阻断、0 需修、5 提示合计）；证据哈希取整文件，逐条抄第 2 节；`GAP_LEDGER.md` 按 ADR-0028 保持只读，不更新状态行。
  - G-027：外部复核：/home/wgz/projects/skills/2026-12-10/review-r56/REPORT_addb1fc_g027.md；sha256：b68136e4a49e2d8c9824e07bb2d5c0bbf07f4d3b54cd9e393d2d2b8232638af1；基线：addb1fc；区段：runtime/artifacts/deviation-report.schema.json；结论：认可
  - G-028：外部复核：/home/wgz/projects/skills/2026-12-10/review-r56/REPORT_addb1fc_g028.md；sha256：c8cdc795591f518401ab29cb24046ff252c06b2544ead753cc4a1e8cc1f21ce7；基线：addb1fc；区段：runtime/artifacts/risk-register.schema.json；结论：认可
- **G-023 处置**：人类责任方 2026-12-10 采纳方案 A（并入修法，不新开缺口、不走 ADR），保持 `open`，门槛表新增第 5 条判据；第五十七轮执行单见 `round57-exec.md`。
- **登记不复核的提示**（本批不修）：
  - G-023 P1：跨币种前置缺失（并入 G-023 修法，第五十七轮修复）；P2：`currency` 为可选字段，缺失判 3 依赖 `x-checks` 层，纯 schema 消费方看不到。
  - G-027 P1：退出码聚合 4>2>3>1>0，配置层 2 会遮蔽检查层 3，判定须读 `findings`。
  - G-028 P1：`probability_labels` / `impact_labels` 不参与判定（与「标签仅展示」一致）；P2：`D6-PUB-24` 任务卡 `checks` 只列 5 项，未列 `risk.category_registered`（契约实际绑定 6 项）。
- **涉及文件**：`ROADMAP.md`、`TODO.md`、`CHANGELOG.md`（术语基线位移时加 `knowledge/glossary-usage.json`）。
- **检查器实测**：`test_pm_runtime` 164 通过 0 失败；`check_no_raw_material` rc=0；`check_checker_pins` rc=0；`check_spec_pins` rc=0；`check_ledger_invariant` rc=0；`check_glossary_usage` rc=0（仅零使用术语警告）。
- **关联**：G-023、G-027、G-028；复核产物目录 `review-r56/`。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

### 批次 0184 — 2026-12-10 — G-023 跨币种前置（`budget.total_conserved` 对照 EVM `bac`）

- **性质**：运行期判定修复（受钉对象改动，走 §3.5.3 绕过通道）。
- **修复**：`_check_budget_total` 在 EVM `bac` 对照前增加币种前置（八步短路，见执行单 §2）；跨币种/缺币种/不在允许集合/与 `CFG-09` 不一致均不再给出数值结论；`CHECK_CONFIG_KEYS` 增 `budget.total_conserved → (CFG-09, CFG-16)`。
- **不改**：`_check_currency` 三处语义、任何 schema、任何契约 `x-checks`、退出码聚合规则。
- **依据**：人类责任方 2026-12-10 裁定方案 A（并入 G-023）；R1（`spec/PREDICATION_RULINGS.md` §2/§7）。
- **测试**：`test_pm_runtime` 164 → 168（N1–N4）。
- **钩子绕过**：`--no-verify`，`Hook-Bypass: pin-review-debt`，`Hook-Bypass-Items: T-233,T-234`；两对象以「无复核声明（不构成认可，不放行）」登记，**不构成认可**。
- **涉及文件**：`scripts/pm_caps.py`、`scripts/test_pm_runtime.py`、`TODO.md`、`scripts/checker-pins.json`、`scripts/no-review-declarations.json`、`CHANGELOG.md`（术语基线未位移，未加 `knowledge/glossary-usage.json`）。
- **检查器实测**：`test_pm_runtime` 168 通过 0 失败；`check_ledger_invariant` rc=0；`check_no_raw_material` rc=0；`check_runtime_objects` rc=0（4 条既有警告）；`check_spec_pins` rc=0；`check_checker_pins` rc=1（两个对象的无复核声明，预期为红）；`check_glossary_usage` rc=0。
- **关联**：G-023、T-233、T-234。
- **状态**：提交（`--no-verify`，`pin-review-debt`，Items T-233,T-234）

### 批次 0185 — 2026-12-10 — 第五十七轮复核落盘，关闭 G-023/T-233/T-234（v0.9.0 门槛 5 条全 closed）

- **性质**：调度收口 + 钉扎面 basis 落盘 + 缺口关闭；不改任何判定行为。
- **basis 落盘**：两对象由「无复核声明」升级为第五十七轮合格记录（逐字转写，`valid_basis()` 实测通过）；`no-review-declarations.json` `checker` 组清空；`check_ledger_invariant.py` rc=0。
- **关闭**：T-233、T-234 → `done`；G-023 → `closed`（5 条判据齐备，仓库外证据，基线 `3f37777`）。至此 v0.9.0 门槛 5 条全部 `closed`（G-024/G-029 早前关闭，G-027/G-028 批次 0183 关闭，G-023 本批关闭）。
- **提示登记（不修）**：
  - P1（本批口径修正）：第五十七轮复核单 §3「正文写整文件哈希」与「不写自哈希行」在自指上不可同时成立；本轮按后者执行，整文件哈希只落侧车，`basis` 的 `sha256` 取侧车值。后续单据一律写为「哈希只落侧车，basis 取侧车值」。
  - P2（既有口径）：配置层 `invalid`(2) 会遮蔽检查层 `cannot_evaluate`(3)，判定须读 `findings`；非本批引入。
- **涉及文件**：`ROADMAP.md`、`TODO.md`、`CHANGELOG.md`、`scripts/checker-pins.json`、`scripts/no-review-declarations.json`（术语基线未位移，未加 `knowledge/glossary-usage.json`）。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉脚本内容，`check_checker_pins` 应 rc=0）。
- **关联**：G-023、T-233、T-234、第五十七轮。
- **状态**：提交（常规提交，钩子全绿，未走 `--no-verify`）

### 批次 0186 — 2026-12-11 — 撤除发布引导 --no-verify 通道（T-129，M7 出口 6）

- **性质**：执行层补丁 + 钩子；关闭 T-129。
- **改动**：`scripts/check_state.py` 识别提交信息中的 `Release-Target: <tag>` 待发布声明（与 manifest 一致且目标 tag 尚未创建时只告警；目标 tag 已存在却不指向 `HEAD` 仍报错；`HEAD` 即 tag 提交时不因声明放宽），新增 `--declaration-file <path>` 提交阶段入口（目标 tag 只要已存在即报错，发布 tag 不可复用），并删除 trailer 强制（`check_bypass_trailer` / `parse_bypass_trailers` / `check_debt_items` 与 `BYPASS_*` / `TODO_FILE` / `BYPASS_POLICY_SINCE` 常量；`pin-review-debt` 的规则保留，改人工核对）；新增 `.githooks/commit-msg` 与 `.githooks/pre-push`（均 0755）；`AGENTS.md` 3.5 / 3.5.1 / 3.5.2 / 7bis 第 5 条 / §4 / §9.5 与 `scripts/README.md` 同步；`adr/0029-pin-shrink-and-release-path.md` 修订记录追加一条。
- **不改**：`scripts/checker-pins.json`、`scripts/spec-pins.json`、`scripts/no-review-declarations.json`、`.githooks/pre-commit`、`manifest.json`、门禁 5 条；`AGENTS.md` 3.5.3 与 ADR-0029 决定正文未动。
- **测试**：`scripts/test_state.py` 用例数 6 → 10（TS01–TS10，子进程调用、独立临时仓、剥离 `GIT_*`）；发布钩子在 `/tmp` 临时仓实测四组：annotated tag 指向 HEAD 且 manifest 同步 → `pre-push` rc=0；轻量 tag → rc=1；annotated tag 不指向 HEAD → rc=1；推送 tag 删除（sha 全 0）→ rc=1。`commit-msg`：带声明但 manifest 未同步 → rc=1；同步 → rc=0；带 `Hook-Bypass: release-bootstrap` → rc=1。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`.githooks/commit-msg`（+6/−0）、`.githooks/pre-push`（+44/−0）、`AGENTS.md`（+21/−18）、`TODO.md`（+2/−1）、`adr/0029-pin-shrink-and-release-path.md`（+1/−0）、`knowledge/glossary-usage.json`（+19/−19，`--write` 重生成，术语基线因 AGENTS.md 行号位移更新）、`scripts/README.md`（+5/−5）、`scripts/check_state.py`（+185/−116）、`scripts/test_state.py`（+173/−74）、`CHANGELOG.md`（本条）；逐文件 numstat 以 `git show --numstat` 为准，见第五十八轮执行反馈。
- **关联**：T-129、T-235、M7 出口 6、ADR-0029（D5）。

### 批次 0187 — 2026-12-11 — 纠正 0186 删除范围：恢复 pin-review-debt 机械核查 + 文档纠偏

- **性质**：执行层补丁（纠正）+ 文档纠偏；T-129 状态不回退。
- **纠正**：0186 按执行单 §2.3 删除了全部 trailer 核查，超出 T-129 范围（3.5.3 / T-149 未撤除）。本批从 `b56340b` 恢复 `parse_bypass_trailers` / `check_debt_items` / `check_bypass_trailer`，限定只接受 `pin-review-debt`，TODO 对照仍取 HEAD 快照（T-207）。**引用批次 0186，不改写其正文。**
- **恢复后的检查顺序**：提交信息无 `Hook-Bypass` 相关 trailer → 无错误、无警告；出现 `Hook-Bypass: release-bootstrap` 或 `Hook-Bypass-Verified:` → 错误（通道已撤除）；`Hook-Bypass` 值不是 `pin-review-debt` → 错误；`Hook-Bypass-Reason:` 为空/缺失 → 错误；`Hook-Bypass-Items:` 为空/缺失 → 错误；每个 `T-xxx` 在 HEAD 的 `TODO.md` 中不存在 → 错误、状态为 `done` / `dropped` → 错误；全部通过 → 无输出。未恢复 `BYPASS_VALUE` / `BYPASS_VERIFIED` / `BYPASS_POLICY_SINCE` 的发布引导语义，只看 HEAD、不追溯历史提交。
- **文档**：`AGENTS.md` 3.5.1 / 3.5.2 / 3.5.3；`ROADMAP.md` M7 出口 6 措辞改为 `commit-msg`（出口文本变更按 §3.4 记本批）；`scripts/README.md` L128。
- **接受 0186 的两处 fail-closed 收紧**：`Release-Target` 值格式不符判错、多条不一致判错；`pre-push` 删除判定以「`local sha` 全 0 且 local/remote ref 为 `refs/tags/*`」实现（git 删除时 `local ref` 为 `(delete)`，原条件命中不到）。
- **测试**：`test_state.py` 10 → 17（实测），新增 TS11–TS16 覆盖恢复后的核查与 T-207 回归；另加 TS17——TS12 的 `T-9999` 实测落在「非法编号」分支（`T-\d{3}` 不匹配四位），TS17 以 `T-998` 补「编号合法但不在台账」分支。
- **检查器**：`test_state.py` rc=0（17/17）；`check_state.py` rc=0（development 仅警告）；`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` rc=0；`check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py` rc=0；`check_glossary_usage.py` rc=0；`check_clause_basis.py` / `check_anchors.py` / `test_checker_pins.py`（25/25）/ `test_spec_pins.py`（29/29）rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`scripts/check_state.py`、`scripts/test_state.py`、`AGENTS.md`、`ROADMAP.md`、`scripts/README.md`、`CHANGELOG.md`（本条）；逐文件 numstat 以 `git show --numstat` 为准，见第五十九轮执行反馈。
- **关联**：T-129（`done`，不回退）、T-149、T-207、T-235、第五十八轮执行反馈 §9 观察 1–4。

### 批次 0188 — 2026-12-11 — 待发布声明提前返回前补齐 trailer 核查

- **性质**：执行层补丁（纠正 0187 的顺序缺口）；引用批次 0187，不改写既有批次。
- **缺陷**：`check_release()` 的 pending 分支先于 trailer 调用返回，`Release-Target` + `Hook-Bypass` 同时出现时 trailer 核查不执行；`--no-verify` 可同时跳过 `commit-msg`，故该缺口构成绕过面。
- **修法**：`check_bypass_trailer(root)` 前置为单次调用，错误并入所有返回路径；删除分支内两处调用。
- **测试**：`test_state.py` 17 → 20（实测），新增 TS18–TS20（待发布声明 + `release-bootstrap` → rc=1 且仍输出待发布声明警告；待发布声明 + `pin-review-debt` Items=`T-129`（HEAD 快照 `done`）→ rc=1；待发布声明 + `pin-review-debt` Items=`T-235`（`open`）→ rc=0）。另在 `/tmp` 临时仓做六场景修复前后对照：场景 3/4 修复前 rc=0、修复后 rc=1；场景 2/5 与 `HEAD == tag` 两个变体前后一致（无回退）。
- **检查器**：`test_state.py` rc=0（20/20）；`check_state.py` rc=0（development 仅警告）；`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py` / `check_glossary_usage.py` / `check_clause_basis.py` / `check_anchors.py` / `test_checker_pins.py`（25/25）/ `test_spec_pins.py`（29/29）rc=0。
- **未改**：`AGENTS.md` / `ROADMAP.md` / `scripts/README.md` / `TODO.md` / pins / 钩子 / `manifest.json`；`check_bypass_trailer()` 自身的检查顺序与措辞（七步）未动。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`scripts/check_state.py`、`scripts/test_state.py`、`CHANGELOG.md`（本条）；逐文件 numstat 以 `git show --numstat` 为准，见第六十轮执行反馈。
- **关联**：第五十九轮反馈 O2、T-129、T-149、T-207、T-235。

### 批次 0189 — 2026-12-11 — T-129 复核登账与提示 P1/P2 落实

- **性质**：收尾（复核登账 + 测试断言收紧 + 文档纠偏）；M7 出口 6 闭合证据。
- **复核**：`review-r58/` 四对象均 `认可`（`check_state.py` / `test_state.py` / `.githooks/commit-msg` / `.githooks/pre-push`），四侧车 `sha256sum -c` 通过；**未落 `basis`**（四对象未钉扎，报告留待 T-235 复用）。
- **P1**：TS12 断言加 `含非法编号`，并给出「分支退化 → TS12 变红」的自证；不改变被测行为。
- **P2**：`ROADMAP.md` M7 出口 6 删除已失效的 `v0.5.2` 期限与「最多 1 次豁免」，改为「已撤除，豁免 0 次」，指针保留。
- **P3**：接受不改（职责边界；提交阶段不校验 `pin-review-debt` 的 Reason/Items）。
- **P4**：复核单 §1 允许清单漏列 `adr/0029`（0186 修订记录）与 `knowledge/glossary-usage.json`（随 `AGENTS.md` 改行重生成），属 PM 单据缺陷，不判越界；后续复核单增「随动文件」项。
- **出口 6 证据**：T-129 `done`；`commit-msg` + `pre-push` 落地（0186），trailer 顺序缺口修复（0188），复核 `认可`（本批）；发布路径不再使用 `--no-verify`。
- **测试**：`test_state.py` 保持 20 例（仅 TS12 断言收紧）。
- **检查器**：`test_state.py` rc=0（20/20）；`check_state.py` rc=0（development 仅警告）；`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py` / `check_glossary_usage.py` / `check_clause_basis.py` / `check_anchors.py` / `test_checker_pins.py`（25/25）/ `test_spec_pins.py`（29/29）rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`CHANGELOG.md`、`TODO.md`、`ROADMAP.md`、`scripts/test_state.py`；逐文件 numstat 以 `git show --numstat` 为准，见第六十一轮执行反馈。
- **关联**：T-129、T-235、第五十八至六十轮合并复核（`review-r58/`）、M7 出口 6。

### 批次 0190 — 2026-12-12 — EVM 五条来源正文核验与落点回填（`pending-adr`）

- **状态**：`pending-adr`——对应 `adr/0031-evm-source-verification-and-landing.md`（`proposed`）；ADR 接受前不得声称落点已生效。
- **性质**：来源核验 + 落点回填；不新增规则、不新增术语、不改 `M-EV-01` 的 `steps` 公式。
- **核验事实**：五份本地全文（`resources/pm/`，逐字文件名，未改名、未入库）sha256 与页数逐字复核——`GAO-20-195G` 517 页、`DOE-G-413.3-10A` 76 页、`AACE-RP-82R-13` 22 页、`NASA-NTRS-20200000301` 39 页、`NASA-NTRS-20180001499` 70 页；文本层均可抽取；题名页（机构、编号、日期）已核。抽取产物只落 `/tmp/pm-extract-<source-id>-20261212/`。
- **台账回填**：五条 `local_path` = `pm/<逐字文件名>`、`verification_method` = `local_copy_check`、`verified_date` = `2026-12-12`、核验状态 = 「本地全文已核（所引章节）」；`AACE-RP-82R-13` 另注「使用许可仍未核」。台账「EVM 来源的使用条件」下的落地警告同步更新。
- **主源与落点**（一项能力一个主源，EAC 三法单源）：① 指标定义与公式、② 偏差与绩效指数的判定用途、③ EAC/ETC 三法、⑤ WBS—成本映射 → `GAO-20-195G`；④ EIA-748 准则编号映射 → `AACE-RP-82R-13`；⑥ EVM 数据有效性检查 → `DOE-G-413.3-10A`；六项均落 `method:M-EV-01`。`NASA-NTRS-20200000301` 与 `NASA-NTRS-20180001499` 已核章节写入 `claim_mapping` 作对照定位，落点保持 `pending:T-151`。
- **推翻单内主源建议**：能力① 原建议 `AACE-RP-82R-13`，实测全文 `SPI`、`CPI` 零命中、无 SV/CV/SPI/CPI 算式，改由 `GAO-20-195G` 承担。
- **方法条目**：`M-EV-01` 的 `grounding_ref` 增加三条主源；`provenance_note` 写入逐能力章节页码、EIA-748 声明（「EIA-748 原文未核验（付费），仅核验其公开转述」）与别名映射（主名 PV/EV/AC，BCWS/BCWP/ACWP 为别名）。
- **公式一致性**：GAO p293 的 CPI、SPI 与 DOE p47 的 CV、SV、SPI 代入别名后与 `M-EV-01` 的 `steps` 一致，未触发口径冲突。
- **TODO**：`T-155` 由 `open` 转 `in-progress`（剩余：NASA 两条落点、别名映射是否入术语表、`T-151` `compute` 算子落地后的运行期落点）；`T-151`、`T-112`、`T-115` 未动。
- **检查器**：`check_ledger_landings.py` rc=0（13 条目、12 active、0 错误、3 警告）；门禁 5 条 rc=0；`check_anchors.py` / `check_clause_basis.py` rc=0。**`check_glossary_usage.py` rc=1**（维护期，非门禁）：本批在 CHANGELOG 与 `M-EV-01` 新增了 `grounding_ref` 使用位置，且新增 `adr/0031` 纳入跟踪后还会带来新位置；按 `AGENTS.md` 5bis.1 须 `--write` 重生成基线，但该动作会改写 `knowledge/glossary-usage.json` 与 `GLOSSARY.md` 生成块，**不在本单允许修改清单内（`GLOSSARY.md` 明文禁止）**，故本批不执行，留待授权批处理。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`SOURCE_LEDGER.md`、`knowledge/methods/registry-skeleton.md`、`adr/0031-evm-source-verification-and-landing.md`（新增）、`TODO.md`、`CHANGELOG.md`（本条）；逐文件 numstat 以 `git show --numstat` 为准，见第六十二轮执行反馈。
- **关联**：T-155、T-151、T-112、T-115、ADR-0021、ADR-0031（proposed）。

### 批次 0191 — 2026-12-12 — ROADMAP 来源落点判据文字对齐（`pending-adr`）

- **状态**：`pending-adr`——对应 `adr/0032-landing-pending-criterion-alignment.md`（`proposed`）；ADR 接受前不得声称判据已生效。
- **性质**：只改判据文字 + 补 ADR + 修术语基线；不改任何落点事实、不改 `SOURCE_LEDGER.md`、不改检查器。
- **依据**：人类责任方 2026-12-12 裁定「改 `ROADMAP.md` 文字」，消除 D3/M4 出口 2 与 `CONSTITUTION.md` 2.6 条第 3 项、`adr/0021`、`adr/0006` 的文字冲突。
- **四处文字**（逐字落，未改写）：D3 行第三列改为「真实落点或 2.6 条第 3 项允许的 `pending:<TODO 编号>`，后者须同时满足四条依据，缺一即悬空判 `fail`」；发布口径 7.9 改为「无悬空来源落点（判据同 D3）」；M4 出口 2 改为「无悬空 `pending:T-xxx`（悬空判据同 D3）；确实不可得的条目按 `CONSTITUTION.md` 2.6 条第 3 项标记并写明解锁条件；`T-106` 仅约束 ISO 21502:2020 一类外部来源的长期不可得处置」；发布点表 `v0.9.0` 行改为「来源落点无悬空（判据同 D3）」。
- **ADR-0032**：新增，`proposed`；把「悬空」定义为缺少四条依据的 `pending`，合法待落点不算悬空，判据不放松。
- **术语基线**：运行 `check_glossary_usage.py --write`，只改写 `GLOSSARY.md` 第 4 节生成块与 `knowledge/glossary-usage.json`（补批次 0190 的欠账）；复跑默认模式 rc=0。
- **检查器**：`check_glossary_usage.py` rc=0（无 `[差异]` 行）；门禁 5 条 rc=0；`check_anchors.py` / `check_clause_basis.py` rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`ROADMAP.md`、`adr/0032-landing-pending-criterion-alignment.md`（新增）、`CHANGELOG.md`（本条）、`GLOSSARY.md`（仅第 4 节生成块）、`knowledge/glossary-usage.json`。
- **关联**：ADR-0032（proposed）、ADR-0021、ADR-0006、`CONSTITUTION.md` 2.6 条、T-112、T-151、批次 0190 的术语基线欠账。

### 批次 0192 — 2026-12-12 — ADR-0031/0032 裁定生效 + 三处旧措辞对齐

- **性质**：状态迁移 + 文字对齐；不改落点事实、不改判据内容、不改检查器。本批**不标** `pending-adr`。
- **ADR 状态迁移**：`adr/0031-evm-source-verification-and-landing.md` 与 `adr/0032-landing-pending-criterion-alignment.md` 由 `proposed` → `accepted`，并在状态行下各追加一行 `- **裁定**：2026-12-12，人类责任方（裁定原文：「0031 与 0032 均 accept」）`；两份正文其余内容一字未改。
- **旧批次解除**：批次 0190 与批次 0191 的 `pending-adr` 标记**自本批起解除**（按 `AGENTS.md` 3.1 不改写已登记批次，只在本批记录解除事实）。
- **三处旧措辞对齐**（历史记录保留原文并追加追记，活文档直接改写）：
  - `spec/M3_M4_PLAN.md:46`（M4 出口验收表第 2 行，活文档）：三列改为「无悬空 `pending:T-xxx`（悬空判据同 `ROADMAP.md` D3 四条依据）」｜「可机器验收：四条依据逐条可查」｜「原「按 T-106 标记」的指针已废止；`T-106` 仅约束 ISO 21502:2020 一类外部来源」。
  - `spec/M3_M4_PLAN.md:196`（D14 行「卡点」列）：原句保留，句末追加「（追记 2026-12-12，批次 0192：该判据已由 `ROADMAP.md` D3 四条依据与 `adr/0032` 取代，卡点解除）」。
  - `spec/M3_M4_DECISIONS.md:59`（D14 条目「卡点」）：原句保留，句末追加「（追记 2026-12-12，批次 0192：卡点解除——`ROADMAP.md` D3 已把「悬空」定义为缺四条依据的 `pending`，见 `adr/0032`）」。
- **检查器**：`check_glossary_usage.py` 默认模式 rc=0（本批新增术语使用位置已在提交前重生成基线）；门禁 5 条 rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0031-evm-source-verification-and-landing.md`、`adr/0032-landing-pending-criterion-alignment.md`、`CHANGELOG.md`（本条）、`spec/M3_M4_PLAN.md`、`spec/M3_M4_DECISIONS.md`；若触发术语基线 `--write`，另含 `GLOSSARY.md`（仅第 4 节生成块）与 `knowledge/glossary-usage.json`。
- **关联**：ADR-0031（accepted）、ADR-0032（accepted）、ADR-0021、ADR-0006、`CONSTITUTION.md` 2.6 条、批次 0190、批次 0191。

### 批次 0193 — 2026-12-12 — 三份 ADR 落稿（proposed）+ ADR 合格性评审清单 + 发布口径检查器对齐

- **性质**：文档新增 + 文字对齐；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批**不标** `pending-adr`。
- **三份新 ADR（均 `proposed`）**：`adr/0033-source-revision-status-not-added.md`（`T-051`：不新增来源状态，来源换版以「新条目 + 旧条目标 `superseded` 并指向新条目」表达）、`adr/0034-history-rewrite-decision.md`（`T-120`：不重写已发布历史，违规处置固定为移出跟踪 + `ERRATA.md` 登记 + 通知协作者三步，已发布 tag 不重打不删除）、`adr/0035-ontology-dormant.md`（`T-152`：本体休眠不删，保留 `scripts/validate_ontology.py` 与 `ontology/fixtures/` 作为复活开关，休眠期间不计为运行期收益、不得作为 `grounding_ref`、M3 出口不进入 `v0.9.0` 门槛）。三份均待人类责任方核定正文后另批迁移状态；本批不写 `accepted`、不写裁定行。
- **ADR 合格性评审清单**：`adr/README.md` 追加「### ADR 合格性评审清单」节（12 条可勾条目），节首明文「不引入新门禁、不接检查器」；本节为 `T-102` 的关闭依据。存量缺口 9 份 ADR 缺「考虑过的替代方案」（0008/0009/0010/0013/0014/0015/0016/0017/0030），本批只报数不修。
- **发布口径对齐**：`ROADMAP.md:22`（D4 行）与 `:295`（第 7 节「每次发布必须同时满足」段）由「七个检查器」改为「提交前门禁 5 条」，与 `AGENTS.md` 3.5 一致；裁定出处为第六十五轮执行单 §0 第 3 项。`T-209` ② 自本批关闭，③（`pm_contract_version` 口径）仍 `open`。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py`、`check_no_raw_material.py`、`check_checker_pins.py`、`check_spec_pins.py`、`check_ledger_invariant.py`）；`check_glossary_usage.py` 默认模式 rc=1 后按 `AGENTS.md` 5bis.1 执行 `--write`（只改 `GLOSSARY.md` 第 4 节生成块与 `knowledge/glossary-usage.json`），复跑默认模式 rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0033-source-revision-status-not-added.md`（新增）、`adr/0034-history-rewrite-decision.md`（新增）、`adr/0035-ontology-dormant.md`（新增）、`adr/README.md`、`ROADMAP.md`、`TODO.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `GLOSSARY.md`（仅第 4 节生成块）与 `knowledge/glossary-usage.json`。
- **关联**：T-051、T-102、T-120、T-152、T-209、M7 出口 1/3/4/7。

### 批次 0194 — 2026-12-12 — ADR-0033/0034 裁定生效 + ADR-0035 依据段更正 + T-236/T-237 登记

- **性质**：裁定生效 + 依据更正 + 台账登记；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批**不标** `pending-adr`。
- **ADR-0033 / ADR-0034 转 `accepted`**：两份各加一行 `- **裁定**：2026-12-12，人类责任方（裁定原文：「批准 33、34」）`，状态行由 `proposed` 改为 `accepted`；正文其余一字未改。`adr/0035` 状态保持 `proposed`，未写裁定行。
- **`adr/0035` 依据段更正（不改变状态）**：背景首句由「运行期零消费」改为「运行期尚无消费者」，并新增一段列三点实测——① `spec/D6_REBASELINE_PROPOSAL.md` 的静态引用计数用了不存在的 `pmbok8:` 前缀（本体前缀为 `pm:`，即 `https://example.org/pm#`），该计数为假阴性；② `spec/pilot/` 的 `pm:` 引用在 `ontology/` 之外无前缀声明、无可解析校验，属悬空引用（`T-236`）；③ 设计过的反向绑定 `pm:implementsRule` 与 `pm:anchoredEntry` 零实现（`T-237`）。休眠依据因此改为「运行期尚无消费者 + 绑定未建立」，不是「资产无消费价值」。替代方案「维持 `active` 并计入 `v0.9.0` 门槛」的拒绝理由同步改写。决定、复活条件、`affected_files` 一字未改。
- **T-236 / T-237 新登记**（`TODO.md` M3 段追加，编号续用，未重排、未删除既有行）：T-236「本体引用悬空」（治理路径：执行层补丁，若需在 `spec/pilot/` 落前缀声明则同属样例更新；前置：T-148 复测与命名空间取值裁定）；T-237「反向绑定未实现」（治理路径：执行层补丁；前置：T-236）。两条说明均写入事实 A–D 的实测数字与复跑命令。
- **§4 复跑命令与输出**：`grep -c "pm:" ontology/pmbok8-vocab.ttl` → 437（正控 > 0）；`grep -h "^@prefix pm:" ontology/*.ttl` → `@prefix pm: <https://example.org/pm#> .` ×5；`grep -rno "pm:[A-Za-z_][A-Za-z0-9_]*" spec/pilot/ | wc -l` → 87；`grep -rho "pm:[A-Za-z_][A-Za-z0-9_]*" spec/pilot/ | sort -u | wc -l` → 33；`grep -rn "@prefix pm:" --include=*.json --include=*.jsonl --include=*.yaml --include=*.md . | grep -v "^./ontology/" | wc -l` → 0；`grep -c "implementsRule\|anchoredEntry" ontology/pmbok8-shapes.ttl ontology/pmbok8-vocab.ttl` → 0 / 0；`grep -rln "ontology" --include=*.py scripts/` → `scripts/check_dependency_pins.py`、`scripts/check_no_raw_material.py`、`scripts/validate_ontology.py`。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py`、`check_no_raw_material.py`、`check_checker_pins.py`、`check_spec_pins.py`、`check_ledger_invariant.py`）；`check_glossary_usage.py` 默认模式 rc=1 后按 `AGENTS.md` 5bis.1 执行 `--write`（`GLOSSARY.md` 生成块无变化，仅 `knowledge/glossary-usage.json` 行号位移），复跑默认模式 rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0033-source-revision-status-not-added.md`、`adr/0034-history-rewrite-decision.md`、`adr/0035-ontology-dormant.md`、`TODO.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `knowledge/glossary-usage.json`（`GLOSSARY.md` 第 4 节生成块本批无变化）。
- **关联**：T-051（关闭）、T-120（关闭）、T-152（保持 `open`）、T-148（保持 `open`）、T-236、T-237。

### 批次 0195 — 2026-12-12 — 本体前缀声明与冻结 + ADR-0035 消费面事实更正

- **性质**：事实更正 + 前缀声明（冻结现有取值）+ 台账登记；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批无 ADR 待决标记。
- **PM 认领的两项单据缺陷**（第六十七轮执行单 §0，登记于 `ERRATA.md` E-019）：① 第六十六轮执行单 §0 事实 C 与 §2.1 强制文本把 `scripts/check_no_raw_material.py` 写成「不在门禁 5 条」「门禁 5 条均不读取 `ontology/`」，与实测不符；② 第六十六轮执行单 V2 判据 `grep -c "运行期零消费"` = 0 与 §2.1 强制文本（本身含「本节措辞更正自「运行期零消费」」）结构性互斥，判据本应写 `grep -c "在运行期零消费"` = 0。两项均属单据缺陷，不是执行方偏差。
- **`adr/0035` 更正前后对照**（状态仍 `proposed`，未写裁定行）：
  - 更正前（背景首句冒号后）：「门禁 5 条与 `validation/CHECKLIST.md` 均不读取 `ontology/`；该资产当前的消费面只在维护层（`validate_ontology.py`、`check_no_raw_material.py` 的 `RM-ONTO-*`、`check_dependency_pins.py`）与 M3/M4 试点的 ID 空间（`spec/pilot/` 内 87 处 `pm:` 引用、33 个唯一 IRI）。」
  - 更正后（背景首句冒号后）：「门禁 5 条中只有 `check_no_raw_material.py` 读取 `ontology/`，且只做形态禁令（O 区文件范围与 `RM-ONTO-HEADER`/`LITERAL`/`COMMENT`/`PAGESEQ`/`PROVENANCE`），不消费本体语义；`validation/CHECKLIST.md` 对 `ontology` 的引用计数为 0。语义消费面只有两处：维护期脚本 `validate_ontology.py` 与 `check_dependency_pins.py`（均不在门禁），以及 M3/M4 试点的 ID 空间（`spec/pilot/` 内 87 处 `pm:` 引用、33 个唯一 IRI）。」首句冒号前的规模与「运行期尚无消费者」定性未改。
  - 更正段第 ② 项末尾追加：「前缀取值已于批次 0195 冻结并写入 ontology/README.md，见 T-236；对外可解析能力挂起于 T-239。」第 ①③ 项与段末结论一字未改。
- **`ontology/README.md` 新增 `## 命名空间与前缀` 节**（插入于 `## 内容边界` 之前，六点摘要）：① 唯一命名空间 `@prefix pm: <https://example.org/pm#> .`，`ontology/` 下 5 个 `.ttl` 声明一致，不得自行引入第二种前缀；② `example.org` 是 IANA 保留的示例域名、不归属任何一方、不可解析，只用于保证不与外部 IRI 撞名，不是对外标识；③ `spec/pilot/*.json` 等处的 `pm:<local>` 短形式按本节展开规则解释；④ 取值于 2026-12-12 冻结，冻结含义是值不再变，将来若要对外可解析须另走 ADR 并整体迁移（87 处引用与 33 个唯一 IRI 同步重写）；⑤ 现状限制：引用目前不可机械解析（无解析校验），见 T-236 与 T-238，对外可解析能力挂起于 T-239；⑥ 本体是派生工件、不作 `grounding_ref`（`adr/0010` 第 6 条），本命名空间不承担来源标识职责。
- **试点报告追记**：`spec/pilot/M3_M4_PILOT_REPORT.md` 末尾追加一段（不删改任何既有内容），指向 `ontology/README.md`「命名空间与前缀」节的 `pm:` 短形式展开规则与前缀取值的冻结状态。
- **TODO**：T-236 追记「前缀已声明并冻结（`ontology/README.md`「命名空间与前缀」，批次 0195）；剩余未闭合部分＝无机械校验，转 T-238」，状态仍 `open`；新增 T-238（本体引用可解析性的机械校验；性质 `执行层补丁`；治理路径：需评估落点，涉及 `checker-pins.json` 或 `.githooks/pre-commit` 时须另批并走钉扎面流程；前置 T-236；`open`）与 T-239（命名空间归属与对外可解析能力；性质 `治理`；治理路径 `ADR`；前置：人类责任方裁定是否对外发布 IRI；`blocked-external`，解锁条件：人类责任方给出对外发布意图）；T-237 未动。
- **§6 实测命令与输出**：`grep -h "^@prefix pm:" ontology/*.ttl | sort -u` → `@prefix pm: <https://example.org/pm#> .`（5 个文件声明一致，去重后单行）；`grep -rno "pm:[A-Za-z_][A-Za-z0-9_]*" spec/pilot/ | wc -l` → 87；`grep -rho "pm:[A-Za-z_][A-Za-z0-9_]*" spec/pilot/ | sort -u | wc -l` → 33；`grep -c "在运行期零消费" adr/0035-ontology-dormant.md` → 0；`grep -c "check_no_raw_material.py" adr/0035-ontology-dormant.md` → 1；`sed -n '/## 命名空间与前缀/,/## 内容边界/p' ontology/README.md` → 输出新节六点与 `## 内容边界` 标题。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 345 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`check_glossary_usage.py` 默认模式 rc=1（TODO.md 行号位移导致陈旧位置，且生成块与重新生成内容不一致）后按 `AGENTS.md` 5bis.1 执行 `--write`，复跑默认模式 rc=0；`check_state.py` rc=0。
- **钩子**：常规提交，无绕过 trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0035-ontology-dormant.md`、`ontology/README.md`、`spec/pilot/M3_M4_PILOT_REPORT.md`、`TODO.md`、`ERRATA.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `GLOSSARY.md`（仅第 4 节生成块）与 `knowledge/glossary-usage.json`。
- **关联**：T-236、T-238、T-239、T-237（保持 `open`）、ADR-0035（保持 `proposed`）、ADR-0010、E-019。

### 批次 0196 — 2026-12-12 — ADR-0035 裁定生效 + M3 决策记录指针 + T-152 关闭

- **性质**：状态迁移 + 指针 + 台账关闭；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批无 ADR 待决标记。
- **ADR-0035 转 `accepted`**：状态行由 `proposed` 改为 `accepted`，状态行下紧邻追加 `- **裁定**：2026-12-12，人类责任方（裁定原文：「批准 0035」）`；正文其余一字未改——背景首句（`:13`）的消费面表述、后果段、决定段与复活条件均按批次 0195 现状保留。
- **`ROADMAP.md` M3 指针**：M3 节状态行「已裁定休眠（见 D6 说明 7.6）」之后追加 `（决策记录：`adr/0035`，accepted，批次 0196）`；只加这一处，M3 的目标、工作项与出口条件未改，M7 出口 7 的文字与状态未改。
- **T-152 关闭**：状态由 `open` 改为 `done`（2026-12-12），证据：`adr/0035` accepted（批次 0196）+ `ontology/README.md`「命名空间与前缀」+ T-236/T-238/T-239 承接后续。T-150、T-151、T-236、T-237、T-238、T-239 状态一律未改。
- **口径声明**：T-152 关闭不等于 M7 出口 7 已闭——出口 7 仍依赖 T-150（D6 双档双臂未跑）与 T-151（R1 7/10、R2 7/8）。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 345 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`check_glossary_usage.py` 默认模式 rc=1（`adr/0035` 新增裁定行导致行号位移、陈旧位置 13 项）后按 `AGENTS.md` 5bis.1 执行 `--write`，复跑默认模式 rc=0；`check_state.py` rc=0。
- **钩子**：常规提交，无绕过 trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0035-ontology-dormant.md`、`ROADMAP.md`、`TODO.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `GLOSSARY.md`（仅第 4 节生成块）与 `knowledge/glossary-usage.json`。
- **关联**：ADR-0035（accepted）、T-152（关闭）、T-150、T-151、T-236、T-237、T-238、T-239、ADR-0010、E-019。

### 批次 0197 — 2026-12-12 — 引用登记表落地 + R2 出口 ③ 数字同步 + 目录权威补齐 + T-117 关闭

- **性质**：新建登记表 + 数字同步 + 目录清单补齐 + 台账关闭；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批无 ADR 待决标记。
- **单据变更**：第七十轮执行单 §2（指向 `spec/M3_M4_DECISIONS.md`）作废，由修订单 01 更正载体并扩权；修订单 02 把指针形态改为章节定位，并规定本轮新增文字不得使用「文件名加行号」形态；修订单 03 更正 R2 表所在节号。三份修订单同批生效。
- **`REFERENCE_LEDGER.md` 新建**（仓库根目录）：出口 2 的唯一凭证表，七列表头逐字为「编号｜引用对象｜引用处｜类型｜落点｜负责人｜状态」，数据 106 行——I-PLANNED 96 条、I-EXTERNAL 10 条、`待判` 0 条；负责人分布为人类责任方 76、执行方 8、复核方 22；按「引用处」升序排列，编号 R-001 起连续、不删不重排。文件头含六点说明；本表不接检查器、不新增门禁，仅供人工评审。
- **R2 出口 ③ 数字同步**：`spec/D6_REBASELINE_PROPOSAL.md` 第 5 节「里程碑与出口」表中 R2 校验入口行的 ③ 子句由「68 个既有样例」改为「69 个既有样例」，其余文字逐字未动，同句末尾追加指针「（数值口径见 `spec/PREDICATION_DESIGN.md` 第 11 节差异登记）」。前置核对：`validation/checker-prototype/checker.py` 默认模式实跑「样例通过：69/69（100.0%）」。
- **差异登记指针**：`spec/PREDICATION_DESIGN.md` 第 11 节差异登记表中 T-151 R2 出口行的结论「已关闭」不改，仅在结论后追加「（原文已同步，批次 0197）」。
- **PM 缺陷两条**（登记于 `ERRATA.md` E-020，两条均 `closed`）：① 载体位置误指 `spec/M3_M4_DECISIONS.md`；② 指针形态写入「文件名加行号」且节号误写为「第 8 节」。两条同批更正。
- **`AGENTS.md` 第 4 条目录清单补齐**：根目录清单新增 `REFERENCE_LEDGER.md` 一行；`scripts/` 清单新增 6 个已跟踪文件（`check_changelog_archive.py`、`check_clause_basis.py`、`check_dependency_pins.py`、`test_dependency_pins.py`、`test_state.py`、`dependency-pins.json`）；维护责任表新增 `scripts/README.md` 一行。既有条目文字与顺序一字未改。
- **T-117 关闭**：状态由 `open` 改为 `done`，证据为 `REFERENCE_LEDGER.md`（批次 0197）与实跑条数 I-PLANNED 96、I-EXTERNAL 10、合计 106、`待判` 0。其余条目状态一律未改。
- **`STATE.md`**：例外表新增 `REFERENCE_LEDGER.md` 一行，状态 `active`，说明「出口 2 引用登记表，批次 0197 建立」。
- **本轮不触达**：D1 输入内容哈希、D3② 解锁条件、D3④ pending 复审结论、M6 出口口径四项均未触达，分别排入轮 71–73；`SOURCE_LEDGER.md`、`ROADMAP.md`、`adr/`、`manifest.json` 与任何 `scripts/*.py` 未改。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 346 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`check_glossary_usage.py` 默认模式 rc=1（`AGENTS.md` 等文件行号位移导致陈旧位置）后按 `AGENTS.md` 5bis.1 执行 `--write`（仅 `knowledge/glossary-usage.json`，`GLOSSARY.md` 第 4 节生成块无变化），复跑默认模式 rc=0；`check_state.py` rc=0；`check_anchors.py` rc=1 与改前一致（`E-LINE-LOCATOR` 仍为 2 条，I-PLANNED 96、I-EXTERNAL 10，提示 306 条，Markdown 文件由 132 增至 133）。
- **钩子**：常规提交，无绕过 trailer（本批不改受钉对象）。
- **涉及文件**：`REFERENCE_LEDGER.md`（新增）、`AGENTS.md`、`ERRATA.md`、`STATE.md`、`TODO.md`、`spec/D6_REBASELINE_PROPOSAL.md`、`spec/PREDICATION_DESIGN.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `knowledge/glossary-usage.json`。
- **关联**：T-117（关闭）、M7 出口 2、E-020、ADR-0029、ADR-0030。

### 批次 0198 — 2026-12-12 — 批次 0197 收尾：AGENTS 第 4 条目录清单排版更正

- **性质**：排版更正（执行方编辑失误，非单据缺陷）；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批无 ADR 待决标记。
- **缺陷**：批次 0197 在 `AGENTS.md` 第 4 条 `scripts/` 清单插入 5 个新条目时，编辑操作把 5 个既有条目的行尾注释串接到了新条目行尾（受影响既有条目：`check_three_table.py`、`check_spec_pins.py`、`spec-pins.json`、`test_checker_pins.py`、`test_spec_pins.py`），违反「不得改动第 4 条任何既有条目文字与顺序」。
- **更正**：5 处既有条目恢复原文字与原注释位置，新条目只保留自身注释；相对批次 0196 基线，`AGENTS.md` 现为纯新增 8 行、删除 0 行。
- **检查器**：门禁 5 条 rc=0；`check_glossary_usage.py` 默认模式 rc=0（`AGENTS.md` 行数未变，基线与工作区一致，无需 `--write`）；`check_state.py` rc=0；`check_anchors.py` rc=1 与改前一致（`E-LINE-LOCATOR` 2 条，I-PLANNED 96、I-EXTERNAL 10，提示 306 条）。
- **钩子**：常规提交，无绕过 trailer（本批不改受钉对象）。
- **涉及文件**：`AGENTS.md`、`CHANGELOG.md`（本条）。
- **关联**：批次 0197、T-117、M7 出口 2。

### 批次 0199 — 2026-12-12 — 两份 ADR 提案落稿（0036 / 0037，均 proposed）

- **性质**：文档新增（只写提案）；不改判据语义、不改检查器、不改钩子、不碰钉扎面。本批**不标** `pending-adr`。
- **两份新 ADR（均 `proposed`）**：`adr/0036-m6-content-out-of-v090-scope.md`、`adr/0037-pending-source-review-record.md`；两份均未写裁定行、未迁移状态、未自造 `TODO.md` 编号。
- **本轮不产生任何生效变更，`ROADMAP.md` 未改**（`git status` 与 `git diff --numstat` 均无该文件）；`SOURCE_LEDGER.md`、`TODO.md`、`AGENTS.md`、`spec/`、`contracts/`、`ontology/`、`validation/`、`manifest.json`、`.githooks/` 与任何 `scripts/*.py` 一律未改。
- **自检表结论**：按 `adr/README.md` 的 12 条评审清单逐条自检——`adr/0036` 满足 12 条、未满足 0 条；`adr/0037` 满足 11 条、未满足 1 条（第 11 条：新引入的 `review`、`verdict` 三值闭集与 `signer_role` 尚未在 `GLOSSARY.md` 登记；本轮单据未授权修改 `GLOSSARY.md`，登记义务已写入该 ADR 的跟进项并列入本轮反馈未完成项）。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 348 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`check_glossary_usage.py` 默认模式 rc=0（无需 `--write`）；`check_state.py` rc=0（348 个跟踪文件、16 条目录默认值、5 条例外）。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0036-m6-content-out-of-v090-scope.md`（新增）、`adr/0037-pending-source-review-record.md`（新增）、`CHANGELOG.md`（本条）。
- **关联**：T-060、T-061、T-062、T-063、T-112、T-151、ADR-0036（proposed）、ADR-0037（proposed）。

### 批次 0200 — 2026-12-12 — 0036 / 0037 转 accepted、ROADMAP 口径改写与 D3② 解锁条件

- **性质**：ADR 状态迁移 + 判据口径落地（依人类责任方 2026-12-12 裁定）；不改检查器、不改钩子、不碰钉扎面、不打 tag。本批不标 ADR 待决标记（两份 ADR 已 accepted）。
- **两份 ADR 转 `accepted`**：`adr/0036-m6-content-out-of-v090-scope.md`、`adr/0037-pending-source-review-record.md` 的状态字段由 `proposed` 改为 `accepted`，各追加一行裁定「`- **裁定**：2026-12-12，人类责任方；裁定原文「批准0036、0037」。`」；两份 ADR 正文其余内容一字未改（相对批次 0199：删除 2 行、新增 4 行）。
- **`ROADMAP.md` 四处改写（逐条列依据）**：
  1. M6 段在出口条件列表之前插入「`v0.9.0` 范围说明」（出口 1 的 8 类方法条目与出口 4 的四个方法声明文件属内容条数要求，自本批起不作为 `v0.9.0` 门槛；M6 不得因此标 `closed`，出口条件原文不变）——依 `adr/0036`（accepted）。
  2. M7 依赖行「另需 M4、M6 的出口」改为「另需 M4 的出口；M6 仅需其机械交付物（方法注册表结构、`method_id` 命名与登记规则、声明文件模板），内容条数不作前置」——依 `adr/0036`（accepted）。
  3. 第 1 节 D3 行四条之后追加复审记录载体与签署角色指针（`SOURCE_LEDGER.md` 每条来源的 `review` 字段，`signer_role` 仅限人类责任方）——依 `adr/0037`（accepted）。
  4. M7 出口条件 5 句末追加执行步骤（打 tag 前须完成当场全部 `pending` 来源的复审签署，缺失即 `cannot_evaluate`，不得回落为满足）——依 `adr/0037`（accepted）。
  - 未改动：发布口径（裁定 7.9）段、运行期缺口 5 条门槛表、M0–M5 出口、第 3 节关键路径图。
- **`TODO.md` 两行补解锁条件（D3② 的载体）**：T-112 行内既有「（解锁条件：取得全文）」替换为完整表述（取得全文并核对 OWL 本体与一致性检查结果；或由人类责任方裁定以元数据为终态，依据 adr/0005、adr/0006），状态列改前改后均为 `blocked-external`；T-151 仅在「说明」内追加解锁条件（本条目完成并给出两条非主源来源的 `method:` 落点），状态列改前改后均为 `in-progress`。两行「解锁条件」各出现 1 次；其余 TODO 行未动。
- **D3④ 口径声明**：自本批起 **D3④ 可判**；`v0.9.0` 打标前须由人类责任方完成当时全部 `pending` 来源的复审签署，未签即 `cannot_evaluate`，不回落为满足。
- **PM 缺陷更正**：`ERRATA.md` 新增 E-021（第七十二轮执行单把 T-151 状态预期写为 `open`、漏查 T-112 行内已有解锁条件文字），由 `round72-amend-01.md`（修订单 01）更正。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 348 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`check_glossary_usage.py` 默认模式 rc=1（31 项陈旧位置，`ERRATA.md` 与 `ROADMAP.md` 行号位移）后按 `AGENTS.md` 5bis.1 执行 `--write`（产物限于 `knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节生成块），复跑默认模式 rc=0；`check_state.py` rc=0（348 个跟踪文件、16 条目录默认值、5 条例外）。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`adr/0036-m6-content-out-of-v090-scope.md`、`adr/0037-pending-source-review-record.md`、`ROADMAP.md`、`TODO.md`、`ERRATA.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `knowledge/glossary-usage.json`。
- **关联**：ADR-0036（accepted）、ADR-0037（accepted）、T-112、T-151、E-021、round72-amend-01。

### 批次 0201 — 2026-12-12 — D1③ 输入快照标识落地（两路径 `input_snapshot` + `evaluate_trace()` 补 `rule_status`）

- **性质**：执行层补丁（原型与快照同步）；不改判据文字、不改 `ROADMAP.md`、不改检查器、不改钩子、不碰钉扎面、不打 tag。本批无 ADR 待决标记。
- **裁定记录**：人类责任方 2026-12-12 裁定 D1③ 采**严格**读法，原文「严格：必须可机械核验」——输入快照标识必须是可机械核验的输入摘要/指纹，样例编号不算。
- **实现摘要**：`validation/checker-prototype/checker.py` 新增 `input_snapshot(data)`，`run_case()` 的 `actual` 与 `evaluate_trace()` 的输出对象各增一键 `input_snapshot`，结构为 `{"predicates": "sha256:<64 位十六进制>", "version_vector": "spec/methods/deterministic-checker.md@<该文件 sha256 前 12 位>"}`。`predicates` 取该次判定实际传入的输入映射的确定性 JSON 序列化（`sort_keys=True`、`separators=(",", ":")`、`ensure_ascii=False`）按 UTF-8 编码后的 sha256；`version_vector` 运行时按文件字节实算方法声明 sha256 取前 12 位，不硬编码。两条路径对同一输入给出同一 `predicates`（`check_id` 不纳入哈希，它已是输出自带字段）。不含时间戳、随机数、进程信息，`finding_id` 未动。
- **`evaluate_trace()` 补 `rule_status`**：与 `run_case()` 同源取 `SPEC[check_id][2]`（A 表判定列的 `rule_status`）；17 个 `check_id` 实测全部非 `null`（`active` / `assumption` 两值）。`source_rule` 按本轮范围不加。
- **欠账登记**：方法文件 §5.1 证据七要素中的 `checker_version` 与 `executor` 未实现（D1 判据未要求；版本载体从 tag 还是文件头来需人类责任方裁定），登记为 `TODO.md` T-240（`open`，里程碑 M7，前置依赖 T-150）。
- **`validation/pinned/checker.py`**：同步为与原型逐字节一致的副本，`diff -q` rc=0（漂移检测，非权限分离）。`scripts/checker-pins.json` 未改——原型与快照自批次 0170 起已退出 12 个钉扎对象，本批不触发 pins 哈希变化。
- **验收实测**：69/69 样例通过、17/17 `check_id` 全通过（rc=0）；`--json` 双跑 `diff` 为空；`--aggregation-order`、`--missing-key-sweep`、`--null-sweep --quick`、`--nested-missing-sweep`、`--enum-sweep` 全部 rc=0 且偏离 0；两路径 `input_snapshot` 结构与形态逐条合规；同输入双跑 `input_snapshot` 逐字节相同；改动任一谓词值后 `predicates` 不同。
- **检查器**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 348 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 台账键集合与两个 pins 的无复核声明对象集合恰好相等）；`test_check_table_mutations.py` rc=0；`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、全局归一化 2、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_glossary_usage.py` 默认模式 rc=1（本条 CHANGELOG 新增行导致使用位置变化）后按 `AGENTS.md` 5bis.1 执行 `--write`（产物限于 `knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节生成块），复跑 rc=0；`check_state.py` rc=0。
- **钩子**：常规提交，无 `Hook-Bypass` trailer（本批不改受钉对象）。
- **涉及文件**：`validation/checker-prototype/checker.py`、`validation/pinned/checker.py`、`TODO.md`、`CHANGELOG.md`（本条）；触发 `--write`，另含 `knowledge/glossary-usage.json` 与 `GLOSSARY.md`（第 4 节生成块）。
- **关联**：第七十四轮执行单、D1③、T-240、T-150。

---

### 批次 0202 — 2026-12-13 — T-151 部分达标（R2/R3①）+ R2 判据修订 + T-156 复核实测（S3/S5 停点呈报）

- **性质**：执行层填充与判据修订（提案 §5 R2 行，凭人类责任方裁定）；不改 `TODO.md` T-150/T-151 状态列、不改 `ROADMAP.md`、立法层、`GLOSSARY.md`、`manifest.json`；`scripts/test_pm_runtime.py` 未改（钉扎面，168 项不变，避免 S4）；不打 tag、不使用 `--no-verify`。本批无 ADR 待决标记。
- **裁定记录**（人类责任方 2026-12-13，第七十六轮执行单抬头原文。执行单 §6 写「四项裁定记录」，但抬头正文只给出两条裁定原文；本批只登记有原文的两条，不发明其余两条）：
  1. 「M7 出口 7 采弱读法：T-150 有进展落盘记录 + 发布说明明示『D6 未验收』即算（本轮只登记裁定，不改出口文本——文本处置在第 77 轮）。」
  2. 「T-151 R2 判据由『8 类』修订为『提案实枚举的 7 类』（第 8 类身份无文本答案，不得发明）。」
- **判据修订位置**：`spec/D6_REBASELINE_PROPOSAL.md` §5 R2 行（L443）「8 类」改「7 类」，句末追加裁定注记「（第 8 类未在提案枚举，经人类责任方 2026-12-13 裁定按实枚举 7 类执行）」；只改这一处，退出码判据（正例 0/3、负例 1/2）保留。该文件 grep -c "8 类" 基线与当前均为 1，不上升（V2）。
- **R1 实测（未达标，停点 S3）**：新增 T08（communication 域，复用既有工序 `runtime/procedures/status_review.json` 与 status-snapshot schema，checks 覆盖其输出工件），任务数 7→8，域覆盖 C/D/E/I/J/H 六域。A（立项与治理）/B（范围）/F（质量）/G（采购）四域在提案正文与既有运行期文件中无 schema/检查/能力支撑，缺口清单：A 缺章程、问责、承诺、假设工件契约；B 缺 WBS schema 与检查；F 缺验收/缺陷工件契约；G 缺采购工件契约。按执行单 §2.1 不得凭常识编造工序，报缺口即停；任务总数 ≥10 与十域各 ≥1 本轮未达成，留待提案补充细节后补齐。
- **R2 达标**：7 类工件各 ≥1 正例（全部 rc=0，落在 0/3 允许集）与 ≥1 负例（dependency-graph 类 rc=2，其余 6 类 rc=1，落在 1/2 允许集）。夹具 8 份位于 `runtime/demo/r2/`，逐类路径、单点变异与 rc 见 `runtime/demo/out/r2-run-record.md`（配置摘要 sha256:9d17098fcacc9725807f9c2b6a3f89993971efd61e9db952b65cb4382b1755e7，与全部输入同代）。记录文件按 `spec/ACCESS_ZONES.md` 落 P 区 `runtime/demo/out/`（`runtime/demo/r2/` 属 C 区，只允许代码与配置扩展名）。
- **R3① 达标**：T01/T02/T03 无模型端到端（工序 → 工件 → 校验）全部 rc=0；完成记录（任务 ID、input_snapshot 形态标识：确定性 JSON sha256 + 版本向量 spec/methods/deterministic-checker.md@3336224f5054、各工件校验 rc）追加至既有记录 `runtime/demo/out/schedule-baseline.md`、`runtime/demo/out/cost-baseline.md`、`runtime/demo/out/risk-review.md`，未新建平行台账。三份记录的配置摘要行随本次渲染更新为 demo 配置同代指纹。
- **T-156 复核（停点 S5，未追记 TODO）**：`validation/cases/MANIFEST.md` 24 公开题逐题实跑，7/24 与期望一致（PUB-10/16/20/21/22/23/24），17 题 rc≠期望。根因：acceptance-config（CFG-01–15，摘要 sha256:228bcbd6c6bd4f95869de18650e5dc0acd3de204ffc49ad2846ddb3af10abe8c）缺 CFG-16 货币与 CFG-17 期限上限，schedule.duration_limit、status.currency_match 等检查 cannot_evaluate → rc=3；PUB-08 因 strict 档现要求显式 lag，artifact.strict_required invalid → rc=2（期望 3）。配置与期望值位于 `validation/d6/`，不在本轮允许修改清单，未改配置、未改期望值；按执行单 §5.2 不在 `TODO.md` T-156 行追加「复核通过」。逐题清单见第七十六轮执行报告。另实测 PUB-07/08/09 的 task-set 标 input_status=planned 但输入文件存在（陈旧标记，如实呈报）。
- **派生面冲突呈报（不越权）**：T08 新增后 `scripts/check_runtime_objects.py --check` rc=1，E08：`runtime/runtime-objects.json` 与再生成结果字节不一致。该派生文件不在执行单 §7 允许清单，本批不再生成、不修改，呈报实测值；另有 W01 警告 3 条（risk.category_registered、schedule.duration_limit、status.currency_match 已实现但未被任何任务或工序引用）。该检查器不在门禁 5 条与 V6 维护期清单内，不影响本批提交。
- **检查器实测**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 357 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 键集合恰好相等）。维护期：`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_glossary_usage.py` rc=0；`check_state.py` rc=0（357 个跟踪文件；开发态警告：HEAD 领先 v0.5.1）；`check_ledger_landings.py` rc=0（13 条目、0 错误、3 警告均为既有落点待定）。
- **钩子**：常规提交，无 Hook-Bypass trailer（本批不改受钉对象）。
- **涉及文件**：`runtime/task-catalog.json`、`runtime/demo/out/schedule-baseline.md`、`runtime/demo/out/cost-baseline.md`、`runtime/demo/out/risk-review.md`、`runtime/demo/out/r2-run-record.md`（新增）、`runtime/demo/r2/` 夹具 8 份（新增）、`spec/D6_REBASELINE_PROPOSAL.md`（仅 §5 R2 行）、`CHANGELOG.md`（本条）。`TODO.md` 本批未改（S5 触发，不满足追记条件）。
- **关联**：第七十六轮执行单、T-151（R1 缺口 S3、R2/R3① 达标）、T-156（S5）、T-150（裁定 1 登记，状态列未动）。

### 批次 0203 — 2026-12-13 — 治理文档批：R1 判据修订 + 8 份 ADR 补节 + 出口注记 + TODO 处置（T-125 关闭）

- **性质**：全部文档级变更（第七十七轮执行单）；不改运行期工件、schema、脚本逻辑（`runtime/runtime-objects.json` 为 E08 派生清单按官方用法再生，非事实源改动）；不改立法层、`SOURCE_LEDGER.md`、`GLOSSARY.md` 正文、`manifest.json`、`adr/0013`；不打 tag、不使用 `--no-verify`。本批无 ADR 待决标记。
- **裁定记录**（人类责任方 2026-12-13，第七十七轮执行单抬头原文）：
  1. 「T-151 R1 判据对齐实有 6 域（与 R2 8→7 同性质：判据对齐运行期实有能力）。」
  2. 「T-156 复核 7/24 不一致归入 D6 验收（v1.0.0 前置）。」
  3. 前轮已裁事项承接（无独立裁定原文，依第七十七轮执行单 §0 第 3 项承接，仿批次 0202 诚实登记先例不发明原文）：M7 出口 7 对 T-150 采弱读法（裁定原文见批次 0202 裁定记录第 1 条）；8 份 ADR 补齐「考虑过的替代方案」节；M4 出口 4 随 M3 休眠修订。
- **R1 判据修订**：`spec/D6_REBASELINE_PROPOSAL.md` §5 R1 行（L442）「任务类 ≥10，覆盖第 3 节 A–J 十个域各 ≥1」改为「任务数 ≥8，覆盖提案 §3.2 十域中运行期已有工件契约支撑的域各 ≥1（现行 6 域：C/D/E/H/I/J）（A/B/F/G 四域无运行期工件契约，经人类责任方 2026-12-13 裁定判据对齐实有能力；四域契约补齐后恢复十域口径）」；只改这一处，前后「① 」「；②」保留。修订后 R1 达标：任务 8 ≥ 8，C/D/E/H/I/J 六域各 ≥1（域覆盖表见第七十六轮执行报告 §2）。
- **E08 派生清单再生**：按 `scripts/check_runtime_objects.py` 官方用法（`--write` 规范化生成并写盘，`--check` 核对）先 `--write` 再生 `runtime/runtime-objects.json`（rc=0），复跑 `--check` rc=0，消除批次 0202 呈报的派生面冲突。该文件为派生物非内容钉扎（ADR-0026），不在 12 钉扎对象内。清单计数：tasks 8 / procedures 5 / artifacts 7 / checks 38（引用 34、未引用 4）/ methods 7 / gates 5 / config 19。W01 警告实测 4 条（evm.currency_match、risk.category_registered、schedule.duration_limit、status.currency_match 已实现但未被引用；批次 0202 记 3 条系当时未含 evm.currency_match），警告不影响 rc，如实登记。
- **8 份 ADR 补「考虑过的替代方案」节**（节名统一 `## 考虑过的替代方案`）：`adr/0008`（插「## 结果」前，4 条）、`adr/0009`（插「## 结果」前，3 条）、`adr/0010`（插「## 结果」前，4 条）、`adr/0014`（插「## 6. 后果与 M2 出口」前，3 条）、`adr/0015`（插「## 3. 考虑过的选项」前，4 条）、`adr/0016`（插「## 3. 后果」前，3 条）、`adr/0017`（插「## 3. 考虑过的选项」前，3 条）、`adr/0030`（插「## 后果」前，2 条）。取证方式：只从各 ADR 既有文本（背景/决定/结果/被否方案/考虑过的选项）整理「替代方案 → 未采纳理由」，无虚构备选，无「无独立备选登记」项；`adr/0010` 既有「## 被否方案」、`adr/0015`/`adr/0017` 既有「## 3. 考虑过的选项」节保留不动；状态行、裁定行与既有段落未动；`adr/0013` 无改动。
- **ROADMAP 两处句末追加**：M4 出口 4（L164）追加「；P1c 本体对照随 M3 休眠终止（`adr/0035`，accepted），T-123 结论（`adr/0016`）保留，T-125 据此关闭」；M7 出口 7（L204）追加「；对 T-150 的『有落盘记录』采弱读法（人类责任方 2026-12-13）：进展与状态记录落盘、发布说明明示『D6 未验收』即满足，双臂实测留 `v1.0.0`」。numstat 2/2，其余出口与 D1–D6 行一字未动。
- **TODO 四行处置**：T-125（L128）说明追加「P1c 对照随 M3 休眠终止（adr/0035），依 M4 出口 4 修订关闭」，状态 `open` → `done`（2026-12-13；证据：adr/0035 accepted + 批次 0203）；T-150（L184）追记批次 0203 注记（出口 7 分量按弱读法满足：进展记录已落盘（批次 0195 起），发布说明须明示 D6 未验收），状态列 `open` 未动；T-151（L185）追记（R1/R2/R3① 达标（批次 0202 + 0203 判据修订）；余 NASA×2 method: 落点回填（下一批）），状态列 `in-progress` 未动；T-156（L190）追记（2026-12-13 复核 7/24 与期望一致；根因为验收配置缺 CFG-16/17 与 strict 档语义变化，归入 D6 验收（v1.0.0 前置）；24/24 输入文件就绪已核（批次 0202 §5）），状态列 `open` 未动。numstat 4/4，仅此四行。
- **ERRATA 新条目 E-022**：T-156 复核 7/24 不一致的根因（验收配置缺 CFG-16/17 与 strict 档语义变化）与处置（归入 D6 验收（v1.0.0 前置），非 v0.9.0 前置，人类责任方 2026-12-13 裁定）；状态 `closed`（处置已裁定）。
- **检查器实测**：门禁 5 条 rc=0（`test_pm_runtime.py` 通过 168 项、失败 0 项；`check_no_raw_material.py` 357 个跟踪文件 0 错误；`check_checker_pins.py` 登记 12 个对象、快照一致、问题 0；`check_spec_pins.py` 区段 3、已登记 3、问题 0；`check_ledger_invariant.py` 键集合恰好相等）。维护期：`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_glossary_usage.py` 首跑 rc=1（33 项错误全为 ADR/ROADMAP/TODO 插行引起的行号位移类陈旧位置，无新增术语需求，S4 未触发）→ 按执行单 §8 条件授权 `--write` rc=0 → 复跑默认模式 rc=0（103 条术语、1034 个使用位置、0 错误、39 个警告均为既有零使用警告）；`--write` 产物仅 `knowledge/glossary-usage.json`，`GLOSSARY.md` 本身未变；`check_state.py` rc=0（357 个跟踪文件；开发态警告：HEAD 领先 v0.5.1）；`check_ledger_landings.py` rc=0（13 条目、0 错误、3 警告均为既有落点待定）。
- **钩子**：常规提交，无 Hook-Bypass trailer（本批不改受钉对象）。
- **涉及文件**：`spec/D6_REBASELINE_PROPOSAL.md`（仅 §5 R1 行）、`runtime/runtime-objects.json`（E08 再生）、`adr/0008/0009/0010/0014/0015/0016/0017/0030`（仅新增补节）、`ROADMAP.md`（仅两处句末追加）、`TODO.md`（仅四行）、`ERRATA.md`（E-022）、`knowledge/glossary-usage.json`（条件授权 `--write` 产物）、`CHANGELOG.md`（本条）。
- **遗留观察**：`spec/D6_REBASELINE_PROPOSAL.md` L451「R1 只要求 10 个域各 ≥1」与 `TODO.md` T-151 说明内旧 R1 口径未动（执行单只授权改 L442 一处与四行追加），呈报待后续批次处置。
- **关联**：第七十七轮执行单、T-125（done）、T-150/T-151/T-156（追记，状态列未动）、`adr/0035`（accepted）、`adr/0016`、E-022。

## 批次 0204 — 2026-12-13（SOURCE_LEDGER 批：NASA×2 落点回填 + review 字段生效 + 配套残留，第七十八轮）

- **涉及文件**：`SOURCE_LEDGER.md`（两条 NASA 的 `compilation_landing` 行 + 字段说明区新增 `review` 声明）、`spec/VALIDATION_CHAIN.md`（文末无编号追加段）、`spec/D6_REBASELINE_PROPOSAL.md`（仅 L451）、`GLOSSARY.md`（三条新术语 + 生成块重建）、`knowledge/glossary-usage.json`（`--write` 产物）、`TODO.md`（仅 T-151 行）、`CHANGELOG.md`
- **关联 ADR**：`adr/0037-pending-source-review-record.md`（accepted，批次 0198）——本批为其生效批，不新增决策
- **A4 NASA×2 编译落点回填（T-151 解锁条件）**：两条均由 `pending:T-151` 回填为 `method:M-EV-01`，锚形态逐字对齐批次 0190 先例（`git show 2c5fb4e`）。对应关系取证（仓内文本链）：两条 `claim_mapping` 已把 NASA 章节映射到能力编号（20200000301 = NASA/SP-2019-3708：①②⑤⑥，§15/§16.1/§11/§15.1/§15.2/§3/§4/§6/§7/§10/§13/§14；20180001499 = NASA/SP-2018-599：①②③④⑤⑥，附录 H/§4.2/§5.3/§3.3.6/§4.5/§2.5/附录 E/附录 D/§3.3.3/§2.7/§4.6–§4.7/附录 C），能力口径在 `spec/D6_REBASELINE_PROPOSAL.md` §3/§5；T-151 产出 `runtime/artifacts/evm-record.schema.json`（x-checks：`evm.formulas`/`evm.ev_measurement`/`evm.eac_method`/`evm.budget_consistent` 等）与 `runtime/task-catalog.json` T05（earned_value→evm-record）、T06（deviation→evm-record+deviation-report，`deviation.*` 检查）承接这些能力。NASA 为**非主源、仅作对照验证**，落点括注限定「仅限 claim_mapping 所列章节、不作任何能力的主源」；两条其余字段零改动。`check_ledger_landings.py` rc=0，pending 警告 **3→1**（仅剩 SPRINGER `pending:T-112`）
- **A5 review 字段生效（三处）**：① `SOURCE_LEDGER.md` 字段说明表新增 `review` 行 + 声明块（结构 `{date, verdict, signer_role, note}`、`date` ISO 8601 `YYYY-MM-DD`、`verdict` 闭集 `satisfied`/`still_pending`/`withdrawn`、`signer_role` 唯一合法值 `人类责任方`、未复审即字段缺失不得填默认值、缺失即 `cannot_evaluate`、每发布点复审一次），内容取自 adr/0037 决定第 1–4 项；**未给任何来源填 review 值**（签署是人类责任方动作，下一批出签署单）。② `spec/VALIDATION_CHAIN.md` 文末追加无编号段（D3④/发布点复审载体与签署权依 adr/0037）。**单据偏差裁定**：单据 §3.2 所指「VALIDATION_CHAIN.md §3.6.6」在该文件不存在（该文件仅 §3.6.7–3.6.8；§3.6.6 实在 `spec/GAP_LEDGER_MECHANISM.md`，主题不同且为 ADR-0028 冻结对象），经出单方裁定（2026-12-13 本轮对话）改为文末无编号追加段，既有文字零改动。③ `GLOSSARY.md` 新增 **T-D-022 review / T-D-023 verdict / T-D-024 signer_role**，分类判断：**D 治理类**——三者是复审记录与签署权的治理机制（与 T-D-020 豁免、T-D-021 补偿控制同族），非领域无关核心概念（A）、非框架产出区块机制（B）、非编译域（C），不触发 JSONL 同步（S3 未触发）；term_id 顺延 D 类实测最大号 T-D-021。`check_glossary_usage.py --write` 重建基线并同批提交，三术语均有使用位置（无新增零使用警告）
- **遗留观察两条处置（批次 0203 呈报项）**：① D6 提案 L451「R1 只要求 10 个域各 ≥1」改为与 L442 一致的现行口径「R1 要求任务数 ≥8、实有 6 域（C/D/E/H/I/J）各 ≥1（口径随批次 0203 R1 修订同步）」，只改此一处。② TODO T-151 行批次 0203 追记后追加「历史追记中的 ≥10 任务/十域口径已由批次 0203 修订为 ≥8 任务/实有 6 域。」，历史追记原文未改写
- **T-151 关闭**：状态 `in-progress`→`done`；关闭证据：R1/R2/R3① 达标（批次 0202/0203）+ NASA×2 落点回填（批次 0204）+ 判据修订裁定（2026-12-13）
- **门禁 5 条（pre-commit，全 rc=0）**：`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`
- **维护期检查器（全 rc=0）**：`check_coverage_gate.py` / `test_coverage_gate.py` / `check_glossary_usage.py`（默认模式：106 条术语、1068 个使用位置、0 错误、38 警告，均为既有零使用项）/ `check_state.py` / `check_ledger_landings.py`（13 条目、12 active、0 错误、1 警告）
- **遗留观察（新增，呈报下一轮）**：`SOURCE_LEDGER.md` L242 区「落点警告（批次 0190 更新）」段仍写「NASA-NTRS-20200000301 与 NASA-NTRS-20180001499 仍为 pending:T-151」，与本批回填后的事实不符；该段不在本轮单据 §7 允许修改范围（仅两条落点行 + review 声明），未动，留待下一批处置

## 批次 0205 — 2026-12-13（SPRINGER 复审签署落盘 + 遗留观察处置 + 发布前只读预检，第七十九轮）

- **涉及文件**：`SOURCE_LEDGER.md`（仅 SPRINGER 条目 `review` 行 + L252「落地警告」段）、`TODO.md`（仅 T-112 行说明列追记）、`knowledge/glossary-usage.json`（`check_glossary_usage.py --write` 产物，条件授权）、`CHANGELOG.md`
- **关联 ADR**：`adr/0037-pending-source-review-record.md`（accepted）——本批为首个 `review` 记录实例落盘，不新增决策
- **A1 SPRINGER 复审签署（人类责任方 2026-12-13 裁定原文「按原文签」）**：`SPRINGER-PMBOK-2024` 条目表内新增 `review` 行，四字段逐字转录：`date: 2026-12-13`、`verdict: still_pending`、`signer_role: 人类责任方`、`note: 解锁条件不变：取得 Springer 章节全文并核对 OWL 本体与一致性检查结果；或由人类责任方裁定以元数据为终态（依据 adr/0005、adr/0006）。`。载体为条目表单行（批次 0204 声明区只落字段结构 `{date, verdict, signer_role, note}`，无实例样例，表行与条目表格式一致，S2 未触发）；条目其余字段零改动，其余来源无 `review` 值。`still_pending` = 经复审 pending 状态仍成立且解锁条件在案
- **A2 T-112 追记（状态列不动）**：说明列末尾追记「2026-12-13 发布点复审：`still_pending`（人类责任方签署，批次 0205）。」；状态列逐字保持 `blocked-external`（解锁条件：取得全文并核对 OWL 本体与一致性检查结果；或由人类责任方裁定以元数据为终态，依据 adr/0005、adr/0006）
- **A3 遗留观察处置（批次 0204 呈报项）**：「落地警告」段批次号 0190→0205，NASA×2 旧表述「仍为 `pending:T-151`，不得被任何 `grounding_ref` 引用」更新为「NASA-NTRS-20200000301 与 NASA-NTRS-20180001499 已于批次 0204 回填为 `method:M-EV-01`（非主源对照）；现行 pending 仅 SPRINGER-PMBOK-2024（`pending:T-112`，2026-12-13 复审 `still_pending`）。」；GAO/AACE/DOE 前半与末句「其余未核章节一律不得引用。」保留。**单据微差呈报**：单据 §3 称该段为「落点警告」，实际段名为「落地警告」，保留实际段名只改批次号与 NASA 表述（S3 未触发，原文已贴执行报告）
- **A4 D3④ 状态变化（`cannot_evaluate` → 满足）**：签署前 SPRINGER 无 `review` 记录，D3④ 按 adr/0037 缺失语义为 `cannot_evaluate`；本批签署后 D3 四条件逐项判定（P4）：① `TODO.md` T-112 存在且未关闭（`blocked-external`）✓；② 解锁条件在状态列与 `review.note` 双处写明 ✓；③ 全仓 `git grep`：`knowledge/` 零命中 SPRINGER，无任何 `grounding_ref` 引用（adr/0018 的 grounding_refs 列表为治理受影响对象枚举、`scripts/anchor_baseline.json` 为锚点指纹登记，均非引用）✓；④ `review` 记录在位且 `signer_role: 人类责任方` ✓。**D3 由 `cannot_evaluate` 判为「满足」**。M7 出口 5 五项判定：D1–D5 全满足（D1/D2/D4 引第 73–75 轮既有证据，D5 读法 A：v0.5.1 annotated 发布点已在案）；「v0.9.0 发布口径写明 D6 未验收」「打 annotated tag v0.9.0」「manifest 同步」三项为第 80 轮发布批动作，当前待执行；「打 tag 前全部 pending 来源复审签署」本批满足（pending 集合 = {SPRINGER}，唯一项已签）
- **A5 发布前只读预检 P1–P8（rc 全表）**：P1 门禁 5 条固定顺序全 rc=0（`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`）；P2 维护期 5 检查器：`check_coverage_gate.py` rc=0、`test_coverage_gate.py` rc=0、`check_glossary_usage.py` 默认 rc=1（31 项错误均为行号位移与授权编辑引起的既有术语位置增删，无新增术语需求，S5 未触发；条件授权 `--write` 后复跑 rc=0，106 条术语、1068 个使用位置、0 错误、38 警告均为既有零使用项）、`check_state.py` rc=0、`check_ledger_landings.py` rc=0（13 条目、12 active、0 错误、**1 警告 = SPRINGER**，符合期望）；P3 `check_ledger_landings.py` 全文无 `review` 字样——**无 review 校验入口**，报脚本现状，未改脚本（review 记录的机械校验当前仅由 adr/0037 声明区语义与本批人工转录核对承载）；P4 见 A4；P5 `grep -c '^#### '` = 13（12 个来源条目 + 1 个「EVM 来源的使用条件」节，与检查器口径一致），12 active + 1 pending（SPRINGER），pending 集合与 A3 一致；P6 manifest = 0.5.1 / v0.5.1 / development，tags = v0.4.0、v0.5.0、v0.5.1，v0.5.1 为 annotated，`git rev-list v0.5.1..HEAD --count` = 192（本批提交后 193）；P7 `git rev-list main..p1-1 --count` = 13（本批提交后 14）；P8 发布批动作清单已列（只列不执行，全文见第七十九轮执行报告）：manifest 三字段改值（0.9.0 / v0.9.0 / released）、CHANGELOG 发布批次含 D6「未验收」口径与「发布证据」行、提交信息独立行 `Release-Target: v0.9.0`（`.githooks/commit-msg` 校验）、提交后立即 `git tag -a v0.9.0`、复跑全部检查器（门禁 5 条 + 维护期清单 + 原型快检 6 扫描）、`check_state.py` rc=0 输出贴发布批次「发布证据」行（adr/0029 D5 第 2 项）、main 快进（`--ff-only`）与推送（`.githooks/pre-push` 严格校验）。本批**不**改 manifest、**不**打 tag
- **门禁 5 条（pre-commit，全 rc=0）**：同 P1
- **关联**：第七十九轮执行单、T-112（追记，状态列未动）、`adr/0037`、`adr/0029` D5、`AGENTS.md` 3.5

## 批次 0206 — 2026-12-13（v0.9.0 发布批：manifest 0.9.0/released + 发布说明欠账三项 + 发布证据，第八十轮）

- **涉及文件**：`manifest.json`（仅三字段）、`TODO.md`（仅 T-241 新条目）、`knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节生成块（`check_glossary_usage.py --write` 产物，条件授权）、`CHANGELOG.md`（本条）
- **关联**：第八十轮执行单、`adr/0029` D5 第 2 项、`adr/0036`（accepted）、`adr/0037`（accepted）、T-241、T-150；M7 出口 5 判据 D1–D5 全满足（批次 0205 P4）；pending 集合 = {SPRINGER}，已签 `still_pending`（批次 0205）
- **manifest 三字段**：`package_version` `0.5.1`→`0.9.0`、`release_tag` `v0.5.1`→`v0.9.0`、`release_state` `development`→`released`；其余字段与结构零改动
- **发布说明（欠账明示，三项逐条）**：
  1. **D6 状态：未验收**（M7 出口 5 弱读法裁定，批次 0203；双臂实测留 `v1.0.0`，T-150）。
  2. **方法条目数与声明文件数未达 M6 出口原口径**（`adr/0036`，accepted；条目补齐排 `v0.9.0` 之后）。
  3. **`review` 字段机械校验入口未实现**（T-241；签署记录已按 `adr/0037` 落盘，批次 0205）。
- **T-241 新条目**：编号实测最大号 T-240 +1 = T-241，追加于 `TODO.md` 末行；工作项＝check_ledger_landings.py 无 review 字段消费入口（adr/0037 决定项 4 实现缺口；批次 0205 P3 发现；签署记录已落盘，机械校验待补），治理路径＝执行层，前置依赖＝T-240，状态 `open`。**单据微差呈报**：单据 §1.1 示例行列序（编号|里程碑|性质|治理路径|前置依赖|状态|工作项）与 `TODO.md` 实际表头（编号|里程碑|性质|工作项|治理路径|前置依赖|状态）不符，按实际表头落行，字段内容与单据一致。
- **发布路径（单据 §3/§5）**：发布提交信息独立行 `Release-Target: v0.9.0`（`.githooks/commit-msg` 校验）→ 提交后立即 annotated tag `v0.9.0` → 复跑全部检查器（门禁 5 条 + 维护期 10 条 + 原型快检 6 扫描）→ 发布证据回填走 **amend+重打 tag 路径**（单据 §5 S5 授权：`check_state.py` released 模式要求 tag 指向 HEAD，追记提交必然 rc≠0，故不产生追记提交；删除未推送的 `v0.9.0` → 回填发布证据与 rc 全表 → `--write` 重建术语基线 → amend 发布提交（原信息）→ 重打 annotated tag → 复跑全量并核对输出与前次逐字一致）。全程未用 `--no-verify`，无 Hook-Bypass trailer。
- **发布证据**（`python3 scripts/check_state.py`，打 tag 后复跑 rc=0 实跑输出；`adr/0029` D5 第 2 项，位置固定）：

（待回填：check_state rc=0 实跑输出）

- **检查器 rc 全表（打 tag 后复跑）**：

（待回填：门禁 5 条 + 维护期 10 条 + 原型快检 6 扫描 rc 全表）

## 批次 0207 — 2026-12-13（锚点定位写法修复 + v0.9.0 重打与发布证据，第八十一轮）

- **涉及文件**：`TODO.md`（仅 T-209、T-237 两行行内写法替换，行内其余文字零改动）、`CHANGELOG.md`（本条）
- **关联**：第八十一轮执行单（S4 放行）、`AGENTS.md` 9.5（引用形态缺陷单独登记与修复）、`adr/0029` D5 第 2 项；承批次 0206 的发布提交 `baf4d85` 与发布说明（欠账三项见该批，不重复）
- **S4 触发经过（第八十轮）**：批次 0206 打 tag 后复跑 21 条检查器，20 条 rc=0，`check_anchors.py` rc=1，报 2 处 `E-LINE-LOCATOR` 错误——`TODO.md` T-209 行内指向 `ROADMAP.md` 的「文件:行」定位、T-237 行内指向 `spec/ONTOLOGY_FEASIBILITY.md` 的「文件:行」定位。只读证实为**既有欠账**：基线 `6647629` 的临时克隆（`/tmp/r80-baseline-check`，未触碰工作现场）实跑同检查器同样 rc=1，两条错误逐字相同；批次 0206 的 diff 仅追加 T-241 一行，未触及报错行。PM 裁定：修复批插在 tag 之前，不 amend 批次 0206（避免改写已登记批次）。
- **两处写法修复（不跨行改写）**：
  1. T-209 行内指向 `ROADMAP.md` 的「文件:行」定位 → 「`ROADMAP.md` 第 1 节判据表 D4 行」；同行 `:295` 写法按单据零改动保留（非本次 `E-LINE-LOCATOR` 报错项）。
  2. T-237 行内指向 `spec/ONTOLOGY_FEASIBILITY.md` 的「文件:行」定位 → 「`spec/ONTOLOGY_FEASIBILITY.md` 反向绑定设计段（`pm:implementsRule` / `pm:anchoredEntry`）」。
  修复后 `check_anchors.py` 复跑 rc=0（0 错误、6 警告、312 提示；警告为 SPRINGER 指纹漂移与 5 来源缺基线，均既有）。
- **tag 删除与重打**：取证确认 `v0.9.0` 从未推送（`git ls-remote` 远程无该 tag，无远程分支含 `baf4d85`）；`git tag -d v0.9.0` 删除本地 tag（原 tag 对象 `142af50`，指向 `baf4d85`）；本批提交后 `git tag -a v0.9.0 -m "v0.9.0"` 重打，新 tag 指向本批 HEAD，`baf4d85` 为其父。全程未用 `--no-verify`，无 Hook-Bypass trailer。
- **发布证据**（`python3 scripts/check_state.py`，本批 HEAD 重打 tag 后复跑 rc=0 实跑输出；`adr/0029` D5 第 2 项，位置固定）：**发布点 v0.9.0 = 本提交，承批次 0206 的发布提交与发布说明（欠账三项见该批）**。批次 0206 的两处「待回填」占位行逐字保留（禁止改写已登记批次），发布证据以本批为准。

```
STATE 对账：357 个跟踪文件，16 条目录默认值，5 条例外，状态取值 6 个
发布一致性：manifest 0.9.0 ↔ v0.9.0（released）
[通过] 全部跟踪文件均有合法状态，例外表无悬空条目；发布点一致。
```

## 批次 0208 — 2026-12-13（技能分发包 dist：构建工具 + 挂载就绪产物，第八十二轮）

- **涉及文件**：`scripts/build_dist.py`（新增，纯标准库，非检查器）、`.gitignore`（+dist/ 一段）、`scripts/README.md`（+「构建工具（非检查器）」一段）、`AGENTS.md`（§4 目录树 scripts/ 段 +1 行 build_dist.py、树代码块后 +1 行树外注，其余行零改动）、`GLOSSARY.md` 第 4 节生成块与 `knowledge/glossary-usage.json`（`check_glossary_usage.py --write` 产物，条件授权）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 构建产物，不入库。
- **三项设计裁定**（人类责任方 2026-12-13，第八十二轮执行单抬头原文）：构建脚本+产物目录（gitignore，不入库）；全量收录+场景索引；带运行期配置模板。
- **收录与排除**（只收 `git ls-files` 跟踪文件，显式白名单）：根 17 文件 + 目录 `spec/`、`contracts/`、`knowledge/`、`validation/`、`adr/`、`ontology/`、`scripts/`；排除 `.gitignore`、`.githooks/`（3 钩子）、`resources/`（不在 git 内）与任何未跟踪文件。**S5 处置**：分类时发现白名单未覆盖的跟踪文件 `LICENSE`、`README.en.md`、`runtime/`（44 文件），经裁定（2026-12-13）扩入收录表，最终告警清单为空。基线实测 `git ls-files` = **357**（前轮摘要的 354 为陈旧估算，以实测为准）：include 353 + exclude 4 + warn 0；include 分布 root 19 / adr 37 / contracts 12 / knowledge 3 / ontology 32 / runtime 44 / scripts 36 / spec 30 / validation 140。提交前 dist = 357 文件（353 收录 + 4 生成），`file_count` = 356；本批提交 `build_dist.py` 后应为 tracked 358、include 354、dist 358、`file_count` 357。
- **生成物 4 件**（均在 dist/ 内，此处以普通文字记名）：LOADSET.md（首句声明唯一权威 = 包内 `spec/CONTEXT_ASSEMBLY.md` §3，四场景速查表只引用文号与预算，不复制正文定义；挂载入口 entrypoint=README.md 取自源 manifest）、runtime-config.template.json（CFG-01～19 占位骨架，值为 null/空数组/骨架元素，**不设任何默认值**，CFG-10/11 不取 schema default；构建时以 `contracts/schema/runtime-config.schema.json` 全文与 `scripts/config_codes.py` 的 `CFG_IDS` 交叉断言，键集合不符即 rc=2/S2）、runtime-config.template.md（旁附说明：schema 各层 additionalProperties=false，S7 不触发，占位须挂载方与项目约定后填写并按 runtime-config-lock.schema.json 生成摘要留痕）、dist-manifest.json（dist_format=1、source_commit=构建时 HEAD 完整 sha、source_release_tag/package_version 取自源 manifest 非硬编码、file_count、逐文件 sha256）。
- **幂等与 --check**：无时间戳/构建次数/随机序；连续两次构建 `diff -r` 为空（V2）；`--check` 三态实测：未改动 rc=0 → 人为追加 dist/README.md 一行 rc=1 且列名「漂移（内容异）：README.md」→ 重建还原 rc=0（V3）。V4 全量 356 个 sha256 实算核对不一致 0，file_count 集合断言通过。
- **措辞修正（执行中发现即改）**：`scripts/README.md` 新增段初稿以行内代码引用 LOADSET.md 等 3 个 dist 内生成文件名，`check_anchors.py` 按仓内文件引用解析报 3 条 E-FILE-MISSING；改为普通文字表述后消除（属 §7 允许修改范围内的措辞修正，非检查器改动）。
- **门禁 5 条（提交前实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（357 个跟踪文件 0 错误；dist/ 未跟踪不入扫；提交钩子时为 358）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0；build_dist.py 属维护期脚本不入钉扎面，S3 未触发）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器**：`check_glossary_usage.py` 默认 rc=0（106 条术语、1076 个使用位置、0 错误；警告均为既有零使用项；AGENTS/README 加行触发行号位移，条件授权 `--write` 重建基线，无新增术语需求，S6 未触发）；`check_state.py` rc=0（357 个跟踪文件；manifest 0.9.0 ↔ v0.9.0 released 一致）；`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_ledger_landings.py` rc=0（13 条目、12 active、0 错误、1 警告=SPRINGER 既有）；`check_anchors.py` **无 dist 时 rc=0**（136 个 Markdown、0 错误、6 警告、312 提示，与批次 0207 一致）。
- **遗留观察（呈报下一轮）**：`check_anchors.py` 按文件系统扫描、不识别 gitignore——dist/ 存在时 rc=1（1958 条 E-AMBIGUOUS：1573 条位于 dist/ 副本内，385 条为仓内文件名引用因副本产生二义）；移开 dist/ 复跑即 rc=0，因果已实测隔离。该检查器属维护期、不在门禁与本批 V8 清单，本批不改检查器（§7 禁止）；建议后续批次裁定其扫描面是否应排除 gitignore 目录。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；提交后 HEAD 领先 v0.9.0，`check_state.py` released 严格模式 rc≠0 属预期（发布点仍为 v0.9.0 = `9a6d0fa`），执行报告说明。提交后以新 HEAD 重建 dist/（source_commit 更新，358 文件 / file_count 357）并复跑 `--check` rc=0。
- **关联**：第八十二轮执行单、`spec/CONTEXT_ASSEMBLY.md` §3（一字未动）、`manifest.json`（零改动）、AGENTS 1bis（模板无默认值）。

## 批次 0209 — 2026-12-13（发布后开发态恢复 + check_anchors 欠账登记，第八十三轮）

- **涉及文件**：`manifest.json`（仅 `release_state` 一字段，diff 仅一行）、`TODO.md`（+T-242 一行）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。
- **发布态切换**：`release_state` `released` → `development`。裁定原文「切回 development（推荐）」（人类责任方 2026-12-13），依据 AGENTS 3.5：状态切换为显式声明、随本提交生效，非推断。`package_version` `0.9.0` 与 `release_tag` `v0.9.0` 逐字未变；`v0.9.0`（`9a6d0fa`）仍是最新 annotated tag 与唯一发布点。`development` 语义 = HEAD 领先于最近发布点，领先降为警告，`check_state.py` 恢复 rc=0；下次发布时再按 AGENTS 3.5 切回 `released`。
- **T-242 登记**（M7 / 执行层补丁 / `open`；编号 = 改前实测最大号 T-241 + 1）：`check_anchors.py` 扫描未排除 gitignore 目录。批次 0208 实测因果：dist/ 存在时 rc=1（1958 条 E-AMBIGUOUS，其中 1573 条位于 dist/ 副本内、385 条为仓内文件名引用因副本产生二义）；移开 dist/ 复跑即 rc=0。修复方向为排除未跟踪/gitignore 路径；本批不改检查器本体（执行单 §6 禁止），修复另批执行。
- **门禁 5 条（提交前实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（358 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、维护期脚本 20 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器**：`check_state.py` 提交前（工作区已为 development）rc=0，输出含「manifest 0.9.0 ↔ v0.9.0（development）」一致确认与开发态 HEAD 领先警告；提交后复跑应 rc=0（全输出贴第八十三轮执行报告）。`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_ledger_landings.py` rc=0（13 条目、12 active、0 错误、1 警告=SPRINGER 既有）；`check_glossary_usage.py` rc=0（106 条术语、1076 个使用位置、0 错误，警告均为既有零使用项；TODO 追加行位于文件尾、CHANGELOG 追加批次不移动既有使用位置，基线无需重建）。
- **同轮收尾（执行单 §5，PM 预授权）**：main 快进合并 p1-1（非快进即停）；以新 HEAD 重建 dist/（source_commit 更新）并 `--check` rc=0、幂等复核；push origin main p1-1（无 tag 动作）。结果与证据见第八十三轮执行报告。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`，不产生第二个发布点。
- **关联**：第八十三轮执行单、AGENTS 3.5、批次 0208「遗留观察」（本批将其转为 T-242 正式欠账）。

## 批次 0210 — 2026-12-13（T-241 review 消费入口 R1–R8 + T-242 anchors 排除未跟踪路径，第八十四轮）

- **涉及文件**：`scripts/check_ledger_landings.py`（+review 校验）、`scripts/check_anchors.py`（扫描基准改 git 跟踪集）、`TODO.md`（仅 T-241/T-242 两行关闭）、`scripts/README.md`（两脚本描述行与退出码说明更新）、`GLOSSARY.md` 第 4 节生成块与 `knowledge/glossary-usage.json`（`check_glossary_usage.py --write` 产物，条件授权）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。两脚本均为维护期检查器，不在钉扎面 12 对象内（改前取证确认），pins 检查器 rc=0，S2 未触发。
- **T-241（`check_ledger_landings.py`）**：新增 `parse_review()`（伪字典单元格按 key 正则解析）与 `review_findings()`（R1–R8），嵌入主循环、在 active 过滤前对全部条目执行，沿用既有错误/警告计数。规则逐条锚定 `adr/0037`（accepted）：R1 verdict 闭集 satisfied/still_pending/withdrawn，第四值错误；R2 signer_role 只允许「人类责任方」，其他值错误；R3 date 须为可解析的 ISO 8601 YYYY-MM-DD，不符错误；R4 still_pending 的 note 非空且含「解锁条件」，否则错误；R5 satisfied 与 pending 落点矛盾即错误；R6 withdrawn 与条目 status 不一致报警告；R7 pending 落点且无 review 报警告（不升级——日常开发未签署合法，发布点判定属 D3④/`check_state.py` 路径）；R8 非 pending 条目缺 review 静默。R5/R6 与 ADR 原文语义相容，S3 未触发。单据抬头「决定项 4」系笔误：ADR「决定」节实为 3 项，review 载体为决定项 1，按原文实现。
- **T-241 实测（/tmp 假根：脚本副本 + 改造 SOURCE_LEDGER 副本 + 符号链接 GRAMMAR/knowledge/CHECKLIST/方法声明）**：正例（现行库原样）rc=0，13 条目、12 active、0 错误、1 警告（SPRINGER 既有落点警告，非 R7）；六负例：verdict=blocked → R1 错误 rc=1；signer_role=执行方 → R2 错误 rc=1；date=2026/12/13 → R3 错误 rc=1；still_pending note 空 → R4 错误 rc=1；satisfied 且落点 pending:T-112 → R5 错误 rc=1；删 review 行 → R7 警告 rc=0（2 警告）。全部命中预期，输出含规则编号。
- **T-242（`check_anchors.py`）**：扫描基准改为 `git ls-files -z` 跟踪集（对齐 `check_no_raw_material.py` 的 `tracked_files()` 做法）；`markdown_files()` 只收跟踪集内 .md；`resolve_doc()` 确切路径解析沿用既有语义（含 pathlib 绝对路径拼接行为，保持 CHANGELOG-archive 既有 I-AS-OF 提示不变），文件名回退解析只在跟踪集内匹配，消除 dist/ 副本二义；非 git 目录的 `--root` 副本回退全量 rglob（保留插行负例演练能力）。
- **T-242 三态实测**：改前基线（dist 移开）rc=0，136 个 Markdown、17 条规则、12 个来源、24 个基线锚点、0 错误、6 警告、312 提示；状态 A（改后无 dist）输出与基线逐字一致（diff 为空）；状态 B（`build_dist.py` 重建 dist=358 文件后）rc=0 且与基线逐字一致；状态 C（dist/ 内放含行号 locator 写法的临时 .md）rc=0、该文件不被报、输出与基线逐字一致；移除临时文件后重建还原。S4 未触发（实现过程中曾把确切路径解析也限制进跟踪集，致 1 条既有 I-AS-OF 提示漂移为 313，已回调为沿用既有确切路径语义，最终三态逐字一致）。
- **门禁 5 条（提交前实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（0 错误）/ `check_checker_pins.py`（登记 12 个对象、维护期脚本 20 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器**：`check_state.py` rc=0（开发态 HEAD 领先警告属预期，发布点仍 v0.9.0）；`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_ledger_landings.py` rc=0（0 错误、1 警告=既有）；`check_anchors.py` rc=0（三态见上）；`check_glossary_usage.py` 首跑 rc=1（3 项位置陈旧，scripts/README 描述行更新所致），条件授权 `--write` 重建后 rc=0（106 条术语、1077 个使用位置、0 错误，警告均为既有零使用项；无新增术语需求，S6 未触发）。
- **关闭**：T-241、T-242 标 `done`，证据行内登记（改前状态列均为 `open`，原值见第八十四轮执行报告）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。
- **关联**：第八十四轮执行单、`adr/0037`（accepted）、批次 0208「遗留观察」、批次 0209 T-242 登记。

## 批次 0211 — 2026-12-13（M6 补齐：3 条方法条目 + ADR-0038 提案 + checker 版本载体，第八十五轮）

- **涉及文件**：`knowledge/methods/registry-skeleton.md`（+3 条目、category 枚举列全 8 类、头注更新）、`adr/0038-m6-declaration-scope.md`（新增，proposed）、`spec/COMPILATION_METHODS.md`（仅四个 candidate 的 `spec` 字段四处）、`TODO.md`（仅 T-060/061/062/063/240 五行）、`validation/checker-prototype/checker.py` 与 `validation/pinned/checker.py`（一致副本，diff -q rc=0）、`knowledge/glossary-usage.json`（`check_glossary_usage.py --write` 产物，条件授权）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。checker.py 不在钉扎面 12 对象内（改前取证确认），pins 检查器 rc=0，S4 未触发。
- **三项裁定原文**（人类责任方 2026-12-13 授权 PM 裁定「M6 方法条目和版本载体的范围」，PM 同日裁定，执行单抬头逐字转录）：
  - **裁定 A**：8 类 = 现有 5 类 + `charter`（M-CHAR-01）/ `quality`（M-QUAL-01）/ `status`（M-STATUS-01），对准运行期工件契约与 check_id 已有支撑的域；grounding_ref 均指 `PMBOK8-2025`。
  - **裁定 B**：M6 出口 4 修订为「2 落盘 + 2 暂缓」——CM-SKILL-CARD、CM-HUMAN-CHECK 落盘声明文件；CM-PACT、CM-NEURO-SYMB 暂缓（无运行时/无消费方，与 `adr/0035` 同逻辑），走 **ADR-0038（proposed）**，待人类责任方批准后生效；本轮不写两份声明文件正文（另轮）。
  - **裁定 C**：`checker_version` = `validation/checker-prototype/checker.py@<sha256 前 12 位>`（对齐 version_vector 形态）；`executor` = `checker-prototype`；`executed_at` 不实现（保 D1④ 逐字节一致，欠账销账并注记理由）。
- **裁定 A 落地（registry）**：新增 M-CHAR-01 项目章程制定（charter）、M-QUAL-01 验收与缺陷处置（quality）、M-STATUS-01 状态报告与偏差升级（status），十字段与既有 5 条逐字段同构；when_to_use/steps 为通用方法学常识层（与 M-EST-01 的 PERT 同性质），provenance_note 声明「通用方法学条目，grounding_ref 指向 PMBOK8-2025 仅作原则层一致性检查，不宣称 PMBOK 原文包含」，并写明与 check_id 的支撑关系（M-CHAR-01 ↔ PROJECT_CHARTER_EXISTENCE、M-QUAL-01 ↔ 验收/缺陷处置检查项、M-STATUS-01 ↔ 状态报告/偏差升级检查项）；category 枚举列全 8 类去掉省略号；头注改为「方法条目（8 条，批次 0211 补齐 M6 出口 1 口径）」。
- **裁定 B 落地（ADR-0038，`pending-adr`）**：新增 adr/0038-m6-declaration-scope.md，状态 `proposed`——M6 出口 4 修订为「2 落盘 + 2 暂缓」，暂缓方法（CM-PACT、CM-NEURO-SYMB）候选资格保留，运行时条件出现后另启声明编写；同逻辑先例引 `adr/0035`；T-071/072 一致性检查对象相应为 3 份落盘声明（含既有 deterministic-checker）。`ROADMAP.md` M6 出口 4 的改写待本 ADR `accepted` 后另批执行，本批不动。`spec/COMPILATION_METHODS.md` 四处 `spec` 字段同步：CM-SKILL-CARD 与 CM-HUMAN-CHECK 标「编写中，批次 0212 起；文件待编写」（落盘路径 spec/methods/skill-card.md、spec/methods/human-checklist.md）；CM-PACT 与 CM-NEURO-SYMB 标「暂缓（依 `adr/0038`，proposed）……声明文件尚未创建」（措辞按修订单 01，见下方 PM 缺陷留痕）。除四处 `spec` 字段外该文件零改动（diff 核对）。
- **TODO 五行处置**（改前状态列均为 `open`，diff 减号行即原文，全文见第八十五轮执行报告）：T-060/T-061 说明追加落盘路径确认（批次 0211），声明文件编写另轮，状态列不动；T-062/T-063 → `dropped` 附理由（暂缓登记依 adr/0038（proposed），候选资格保留，运行时/评估重启后另启并新登记工作项，不复用已 dropped 编号）；T-240 → `done` 附裁定 C 要点与实测证据（本批销账）。
- **裁定 C 落地（checker 版本载体）**：`evaluate_trace()` 全部 5 个 return 与 `run_case()` actual 各加 `checker_version` 与 `executor` 两键——checker_version 运行时实算本文件 sha256 前 12 位（不硬编码，形态对齐批次 0201 的 `_METHOD_SHA256` 先例），executor 固定字符串 checker-prototype。**不加** executed_at、方法文件 §5.1 对应行不加注；欠账销账注记写于本条与 checker.py 头注（理由：时间戳破坏 D1④ 逐字节一致）。实测：现行 version = validation/checker-prototype/checker.py@49b7605b1d61（与 sha256sum 前 12 位一致）；`--quiet` + 5 扫描（--aggregation-order / --missing-key-sweep / --null-sweep --quick / --nested-missing-sweep / --enum-sweep）rc=0；`--json` 双跑 diff 为空（确定性验证）；防伪对（/tmp 副本改一字节，不落仓库）version 变为 @7f8746976644 且与改后文件 sha256sum 前 12 位一致，S5 未触发；pinned 副本 diff -q rc=0。
- **PM 缺陷留痕（两项，修订单 01）**：① 执行单 §2.2 初稿措辞未含计划标记，`check_anchors.py` 对四处 `spec` 字段报 4 条 E-FILE-MISSING（停点 S7）；PM 裁定（2026-12-13）采选项 1——在规定措辞内补「文件待编写」「声明文件尚未创建」标记（均在 `PLANNED_MARKERS` 现行闭集内），语义不变，不修检查器、不扩闭集；补后 `check_anchors.py` rc=0（4 条缺失消除）。② 执行单 §1.5「头注『首批 5 条』」与文件实况不符（实际头注为「### 首批方法条目」），执行方按实况处理，改为 8 条口径头注。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（0 错误）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测）**：`check_anchors.py` rc=0（136 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、316 提示——基线 312 与本批一致，另 4 条为本条正文计划标记命中的 I-PLANNED 提示，非缺失）；`check_state.py` rc=0（开发态 HEAD 领先警告属预期，发布点仍 v0.9.0）；`check_coverage_gate.py` rc=0（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py` rc=0（负例 4 条全部阻断）；`check_ledger_landings.py` rc=0（0 错误、1 警告=SPRINGER 既有）；`check_glossary_usage.py` 条件授权 `--write` 重建基线后 rc=0（无新增术语需求，S6 未触发）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。提交后以新 HEAD 重建 dist/ 并复跑 `--check` rc=0。
- **关联**：第八十五轮执行单与修订单 01、`adr/0038`（proposed，pending-adr）、`adr/0035`（同逻辑先例）、T-240 销账。

## 批次 0212 — 2026-12-13（ADR-0038 生效 + ROADMAP M6 出口 4 改写，第八十六轮）

- **性质**：ADR 状态迁移 + 判据口径落地（依已 accepted 的 `adr/0038`）；不新增规则、不新增术语、不改检查器、不碰钉扎面。本批**不标** `pending-adr`。
- **依据**：人类责任方 2026-12-13 裁定原文「批准0038」（第八十六轮执行单抬头逐字转录）。
- **ADR-0038 转 `accepted`**：`adr/0038-m6-declaration-scope.md` 状态行由 `proposed` → `accepted`，状态行下追加一行 `- **裁定**：2026-12-13，人类责任方；裁定原文「批准0038」。`；正文其余一字未改（diff：删除 1 行 = 状态行，新增 2 行 = 状态行 + 裁定行）。
- **ROADMAP M6 出口 4 改写**（依 `adr/0038` 生效条件，accepted 后另批执行）：
  - 改前原文：「4. 四个方法声明文件落盘，每个逐条论证 P1–P6；`spec/COMPILATION_METHODS.md` 的登记与声明一致。」
  - 改后：「4. 两个方法声明文件落盘（CM-SKILL-CARD、CM-HUMAN-CHECK），各逐条论证 P1–P6；CM-PACT、CM-NEURO-SYMB 暂缓登记，候选资格保留（依 `adr/0038`，accepted）；`spec/COMPILATION_METHODS.md` 的登记与声明一致。」
  - 仅此一 hunk；M6 其余出口（1–3、5）、`v0.9.0` 范围说明行、其他里程碑零改动（`git diff -U0` 逐 hunk 核对，见第八十六轮执行报告）。
- **批次 0211 `pending-adr` 解除**：ADR-0038 已 `accepted`，批次 0211 的 `pending-adr` 标记**自本批起解除**，M6 出口 4 口径修订自此有效。按 `AGENTS.md` 3.1 不改写已登记批次，只在本批记录解除事实（先例：批次 0192 解除批次 0190/0191）。
- **TODO 生效注记**：T-062、T-063 说明列各追加「`adr/0038` 已 accepted（批次 0212），本条目 dropped 生效。」；状态列 `dropped`（含批次 0211 理由文字）逐字不动；其余 TODO 行零改动。
- **声明文件正文本批不写**：`spec/methods/skill-card.md`、`spec/methods/human-checklist.md` 的编写（T-060/T-061，保持 `open`）另轮执行。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（359 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（开发态 HEAD 领先警告属预期，发布点仍 v0.9.0）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（0 错误、1 警告=SPRINGER 既有）；`check_anchors.py`（137 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、324 提示——137 较批次 0211 所报 136 多 1，因 adr/0038 于该批维护期运行后才入跟踪集，属计数时点差）；`check_glossary_usage.py` 默认模式 rc=0，条件授权 `--write` 已执行、零变化（本批无新增术语使用位置）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。提交后以新 HEAD 重建 dist/ 并复跑 `--check` rc=0。
- **涉及文件**：`adr/0038-m6-declaration-scope.md`、`ROADMAP.md`（仅出口 4 一行）、`TODO.md`（仅 T-062/063 两行说明列）、`CHANGELOG.md`（本条）。术语基线 `--write` 已执行、零变化，`knowledge/glossary-usage.json` 与 `GLOSSARY.md` 本批未改。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第八十六轮执行单、`adr/0038`（accepted）、批次 0211（标记解除）、T-060/T-061（保持 open）、T-062/T-063（dropped 生效）。

## 批次 0213 — 2026-12-13（复核触发标准成文：AGENTS 9.6 三级 L1/L2/L3 + checker.py 追溯复核准备，第八十七轮）

- **性质**：执行约定成文（AGENTS 9.6，不属立法层，不需 ADR）+ 追溯复核的执行方准备（只读取证 + 登记）。本条为两提交批次的第一提交（提交信息 `批次 0213a`）；复核结论到达后追记 `批次 0213b`，本条不含复核结论。
- **依据**：人类责任方 2026-12-13 裁定原文「按此方案落地」（对 PM 提出的三级复核标准与追溯评估方案，第八十七轮执行单抬头逐字转录）。
- **标准成文（AGENTS 9.6）**：新增「复核触发标准」小节——判定原则（复核必要性 = 改动影响判定结果的程度 × 产出正确性能否机械验证）；三级触发表：L1 必复核（钉扎面改动／判定语义改动：checker.py 判定逻辑、原因码、verdict 分支、deterministic-checker.md 判定列、A.1 样例期望值／立法层实质变更 → 两条腿全流程 + 六要素 + basis 逐字转写）、L2 抽查复核（检查器非语义改动／运行期工件 schema 的 x-checks 与正负例／判据口径改写 → 对账式抽查 + 独立复跑，结论记 CHANGELOG 不落 basis）、L3 免复核（状态迁移与裁定行转录／纯登记／构建工具与指针类／只读取证单 → 以单据验收判据为准，报告留痕）；边界四条：混合多级按最高级定、PM 出单必须在抬头显式标注「复核级别：L1/L2/L3」（未标注即停点，执行方不自行判级）、免复核不等于免验收、不改变 9.1–9.5 任何语义。第 9 条「适用范围」句仅追加指针「触发判定见 9.6。」，原句其余文字不动；钉扎面通道（3.5.3）仍是 L1 子集，两者不互斥。
- **追溯评估触发理由**：批次 0201（A.2 判定登记相关 checker 改动）与批次 0211（checker_version/executor 版本载体）两次 `validation/checker-prototype/checker.py` 改动，按本节新标准属 L1（判定语义面文件的改动）而当时未做两条腿复核——属标准缺失，非有意跳过；据裁定补做追溯复核（T-243）。checker.py 本体本批零改动。
- **复核包取证（执行方准备，§3.2）**：`git archive af4ff79 | tar -x -C /tmp/r87-review-pkg`；包内 checker.py sha256 = `49b7605b1d610df75bdd6476247629c69928ad9f5424940d681d950d1d89db3c`（与 HEAD 工作区副本 diff -q 一致）；包内实测 69/69 样例通过、17/17 check_id 全通过（清单与哈希见第八十七轮执行报告）；包含 `spec/methods/deterministic-checker.md`（A.1 附录）与 `validation/checker-prototype/coverage.json`。复核腿由 PM 另出复核单交非同源第三方执行，执行方不参与；**待复核结论**，到达后追记 0213b。
- **TODO**：新增 T-243（治理，open，待复核结论）；T-241/T-242 已关不动；其余行零改动。
- **遗留观察（超出本轮允许修改面，交 PM 另轮处置）**：9.6 引入机制名「复核触发标准」与级别标记 L1/L2/L3，按 5bis.1 应登记 GLOSSARY（B 类，走 ADR）；GLOSSARY.md 属立法层（支撑），在本轮禁改清单内，故本批不登记，留待 PM 另轮。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（359 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、维护期脚本 20 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（开发态 HEAD 领先 v0.9.0 5 个提交属预期警告，发布点仍 v0.9.0）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（0 错误、1 警告=SPRINGER 既有）；`check_anchors.py`（137 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、324 提示，与批次 0212 基线一致）；`check_glossary_usage.py` 默认模式 rc=0（术语使用位置与基线一致，无需 `--write`）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。提交后以新 HEAD 重建 dist/ 并复跑 `--check` rc=0。
- **涉及文件**：`AGENTS.md`（仅 9.6 追加 + 适用范围句指针）、`TODO.md`（仅 T-243 一行）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第八十七轮执行单（复核级别 L3）、AGENTS 9.6、批次 0201/0211（追溯对象）、T-243（open）、0213b（待追记）。

## 批次 0213b — 2026-12-13（追溯复核结论转录：实质收敛 + T-243 关闭 + T-244 登记，第八十七轮 b）

- **性质**：L1 追溯复核结论的六要素转录 + 登记（本批复核级别 L3：判定语义零改动，验收判据即逐字一致）。批次 0213a 不改写；本条为其预告的 0213b 追记。checker.py 不在钉扎面 12 对象内，本条不落 `basis`（复核产物 §9 亦声明只用于 L1 复核记录，不用于缺口台账关闭）。
- **六要素逐字转录**（产物 `2026-12-10/review-artifacts/r87-checker-review.md`，PM 已验、执行方转录前复核实测一致）：
  - 非同源复核：独立复核会话（未参与批次 0201/0211 的实现、未编写本轮执行单与复核单），与本轮执行腿非同源，只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r87-checker-review.md
  - sha256：见同名侧车 r87-checker-review.md.sha256（正文不内嵌自身哈希，由发单方以 sha256sum 核对）；侧车值 = `65536eeafef2f1735d04429fdedb917ae45268174453b4fd90973eaf3a0121ca`，`sha256sum -c` 实测「成功」。
  - 复核基线：af4ff79
  - 区段：validation/checker-prototype/checker.py@af4ff79（产物全文恰好 1 次，grep 实测计数 = 1）
  - 结论：实质收敛（行尾结论词，后无括号或补充说明）
- **复核摘要（A1–A6 全过）**：A1 69/69 样例独立复跑通过（17/17 check_id）；A2 五扫描偏离 0（missing-key 43/43、null 266/266、nested-missing 53/53、enum 5/5、aggregation-order 两 check_id 各 6 排列 → 1 结论）；A3 抽查 6 个 check_id 判定分支与判定列逐条对照一致（含 2 个 assumption 态、1 个 human 子句）；A4 cannot_evaluate 触发条件抽查 3 例（删必需键 / null / 非法枚举）均符合预期；A5 `--json` 双跑 diff 空（确定性）+ 谓词变更实验符合判定列；A6 checker_version / version_vector / executor 与文件哈希一致，附加字段不参与判定。
- **两条待修项**（复核方发现，摘要逐字转录自产物 §7，全文以产物为准）：
  - 发现 1：A 表 `DUAL_DIMENSION_ANNOTATION` 原因码列缺 `undefined_enum_value`（schema §1.11 有依据、A.2 说明要求登记——文档口径缺口）。
  - 发现 2：`md:376` `undefined_object_type` 与 A.2/A.1/实现三处不一致（应为 `undefined_enum_value`——措辞未同步）。
  - 两者均不改变判定分支语义与样例结论；修正属方法文件判定列相关行 → 按 AGENTS 9.6 L1 走两条腿，另批执行（T-244 登记）。
- **结论**：实质收敛；批次 0201/0211 两次 checker.py 改动的追溯复核闭环，T-243 关闭（证据 = 复核产物 + 本条）。
- **TODO**：T-243 → `done`（说明追加关闭证据，「待复核结论」标记随关闭移除）；新增 T-244（执行层补丁，open，前置 T-243；改前最大号实测 T-243，+1 = T-244）；其余行零改动。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（359 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（开发态 HEAD 领先警告属预期，发布点仍 v0.9.0）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（0 错误、1 警告=SPRINGER 既有）；`check_anchors.py`（137 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、325 提示——较批次 0213a 多 1，为本条六要素引言中仓库外复核产物相对路径命中的 I-AS-OF 提示，冻结文件按当时版本保留，非缺失）；`check_glossary_usage.py` 默认模式 rc=0（无需 `--write`）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。复核产物与侧车一字未动（转录前后 sha256 逐字节核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`TODO.md`（仅 T-243 状态与说明 + T-244 一行）。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第八十七轮执行单 b（复核级别 L3）、复核产物 r87-checker-review.md（实质收敛）、批次 0213a（预告追记）、T-243（done）、T-244（open，另批 L1 两条腿）。

## 批次 0214 — 2026-12-13（A.2 三处修正：T-244 L1 执行腿第一提交，待复核签收，第八十八轮修订单）

- **性质**：执行层补丁（方法文件文档口径修正，实现零改动）。复核级别 L1 两条腿：本批为执行腿第一提交；复核腿由 PM 另出复核单做签收级复核（非同源、六要素、产物落持久位置），合格后执行腿第二轮提交更新签收行 + 三表 rc=0 + 关闭 T-244。原单 round88-t244-docfix.md 作废（其 §1.1/§1.2 与 `check_three_table.py` 规则 4/8 结构性冲突，PM 缺陷，执行方 S8 取证有效），按修订单 round88-amend-01.md 执行。
- **依据**：r87 复核产物 §7 发现 1/2（`/home/wgz/projects/skills/2026-12-10/review-artifacts/r87-checker-review.md`，批次 0213b 已逐字转录）；语义 = `management_items[].node_type` 非法值经 schema §1.11 全局归一化返回 `cannot_evaluate` / `undefined_enum_value`。
- **三处改前改后逐字**（均在 `spec/methods/deterministic-checker.md`，共四行）：
  1. G-B1#1/#2 子句行（:325/:326）原因码列：改前 `` `missing_dimension` `` → 改后 `` `missing_dimension / undefined_enum_value` ``。登记措辞与 G-B2#2 子句（:328）原因码列 `` `invalid_subject_group_extension / undefined_enum_value` `` 的风格一致（原因码列直接追加，子句正文及其余各列不动）。
  2. md:376 G-A2#2 可达性段：改前「提供且不在 `management_node_type` 内 → `cannot_evaluate` / `undefined_object_type`；」→ 改后「提供且不在 `management_node_type` 内 → `cannot_evaluate` / `undefined_enum_value`；」，该句其余文字不动。
  3. A 表 DUAL_DIMENSION_ANNOTATION 行（:294）原因码列：改前 `missing_dimension` → 改后 `missing_dimension / undefined_enum_value`。**未加括注**（集合由子句生成，括注会破坏逐格一致；原单括注设计作废）。
- **预期漂移声明**：**A.2 签收漂移为预期，check_three_table rc≠0 待复核腿签收后恢复；T-244 保持 open**。`check_three_table.py` 实测 rc=1，3 项错误逐字：①「DUAL_DIMENSION_ANNOTATION 的子句指纹与 A.2 生成结果不一致：文件 b621e731337d，生成 f23ac7a6e3b8」——G-B1 子句文本改动后生成指纹必然漂移，`--write` 用 A.2 重建 A 表时同步该列，与签收漂移同根因；②「A.2 已改动但复核签收未同步：签收行 c3632d7 / 2026-11-21 / `599889ae8c0e`，当前 A.2 指纹 `c4297dd2671d`；改 A.2 后必须由非同源复核更新签收行，不得只跑 --write」；③「A.2 签收行基线 `c3632d7` 处的 A.2 区段文本与当前不一致；改 A.2 后须以含当前内容的提交为新基线重新签收，不得只更新签收行指纹」。无其他类型错误（规则 4 逐格一致、schema 对照均通过）。此状态持续到复核腿签收后（第二轮提交），期间三表不用于验收。签收行本体（:378）本批未改（复核腿动作）；A 表子句指纹列本批未改（不在修订单三处内，留待第二轮 `--write`）。
- **样例零变化**：`validation/checker-prototype/checker.py --quiet` 实测「样例通过：69/69（100.0%）」「按 check_id：17/17 全通过」rc=0，与基线 `102e60f` 一致；`undefined_object_type` 全文件 grep 计数 = 0。
- **门禁 5 条（固定顺序，全 rc=0；追加本条后复跑仍全 rc=0）**：`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`。
- **glossary**：`check_glossary_usage.py` 默认模式 rc=0（术语使用位置与基线一致，生成块未被手改，无需 `--write`；两条零使用警告为既有）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；main 快进 / dist / push 留到签收后的收尾单。发布点仍为 `v0.9.0` = `9a6d0fa`。
- **涉及文件**：`spec/methods/deterministic-checker.md`（仅上述三处四行）、`CHANGELOG.md`（本条）、`TODO.md`（仅 T-244 说明追加，状态列 open 不动）。
- **关联**：第八十八轮修订单 round88-amend-01.md（复核级别 L1）、r87 复核产物 §7 发现 1/2、批次 0213b（T-244 登记）、T-244（open，待复核签收）。

## 批次 0215 — 2026-12-13（A.2 签收更新 + 三表恢复 + 残留 1 补齐 + T-244 关闭，第八十八轮收尾单）

- **性质**：L1 执行腿第二提交（收尾）。复核级别 L3：转录 + 机械重建 + 一处登记补码，判定语义零改动。依据：合格签收级复核产物 r88-a2-signoff.md（结论：实质收敛；六要素 PM 已核，执行方转录前复核实测一致）。A.2 判定列相关改动已在批次 0214 完成并获非同源签收；本批不改 checker.py、不改 A.2 子句正文。
- **六要素逐字转录**（产物 `/home/wgz/projects/skills/2026-12-10/review-artifacts/r88-a2-signoff.md`）：
  - 非同源复核：独立复核会话（未参与批次 0214 的实现、未编写本轮执行单与复核单），与本轮执行腿非同源，只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r88-a2-signoff.md
  - sha256：见同名侧车 r88-a2-signoff.md.sha256（正文不内嵌自身哈希，由发单方以 sha256sum 核对）；侧车值 = `dd50ae7779312e08f707e649b128e10a1e6a49cb5bab2b24a8e04a26685527ff`，`sha256sum -c` 实测「成功」；侧车文件自身 sha256 = `4d0211ff1c6548ad4f5a7c099bac36c746fb45e5335a5e165aca72a41118eac7`。
  - 复核基线：c7b1de1
  - 区段：spec/methods/deterministic-checker.md A.2 区段@c7b1de1（产物全文恰好 1 次，grep 实测计数 = 1）
  - 结论：实质收敛（行尾结论词，后无括号或补充说明）
- **复核摘要（B1–B5 全过）**：B1 69/69 样例（17/17 check_id）与 r87 零变化；B2 三处修正逐字落实（A 表 :294、G-B1#1/#2 :325-326、可达性段 :376），本文件 `undefined_object_type` 归零；B3 G-B1 行原因码集合与子句派生集合逐项相等（{missing_dimension, undefined_enum_value}），A.2 指纹实测 `c4297dd2671d`；B4 非法 `node_type` 返回 `cannot_evaluate / undefined_enum_value` 且归属 DUAL_DIMENSION_ANNOTATION，合法/省略值不误触发；B5 A.2 仅 3 hunk，其余区段零改动。残留 1（schema :186 原因码列登记遗漏）按复核方建议纳入本批补齐。
- **签收行改前改后逐字**（`spec/methods/deterministic-checker.md:378`）：改前 ``> 复核签收：外部复核基线 `c3632d7`；2026-11-21；A.2 指纹 `599889ae8c0e` `` → 改后 ``> 复核签收：外部复核基线 `c7b1de1`；2026-12-13；A.2 指纹 `c4297dd2671d` ``。
- **--write 改动清单**：`check_three_table.py --write` 仅改写 A 表 DUAL_DIMENSION_ANNOTATION 行（md:294）子句指纹列：`b621e731337d` → `f23ac7a6e3b8`；判定列/原因码列/正文零改动（停点 S2 未触发）。
- **残留 1 改前改后**（`spec/CHECKER_INPUT_SCHEMA.md:186` DUAL_DIMENSION_ANNOTATION 行失败原因码列）：改前 `missing_dimension` → 改后 `missing_dimension / undefined_enum_value`（与同文件 CONSTRAINT_ANCHOR_REQUIRED 行风格一致）；该文件其余零改动。
- **三表恢复**：`check_three_table.py` 复跑 rc=0（正文 17 条规则、判定列 17 个 check_id / 41 个子句、schema 17 个输入域；A.2 指纹 `c4297dd2671d`；签收与指纹同步、基线处区段文本一致）。**批次 0214 的「三表 rc≠0 预期漂移」自本批起显式解除。**
- **T-244 关闭**：状态 open → done；关闭证据 = r88-a2-signoff.md（实质收敛，六要素齐备）+ 批次 0214（修正）/ 0215（签收 + 残留补齐）；签收基线 c7b1de1。
- **样例与扫描零变化**：`checker.py --quiet` 69/69、17/17，rc=0；5 扫描全 rc=0 偏离 0（--aggregation-order 两 check_id 各 6 排列 → 1 结论；--missing-key-sweep 43/43；--null-sweep --quick 80/80；--nested-missing-sweep 53/53；--enum-sweep 5/5）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（359 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（开发态 HEAD 领先 v0.9.0 8 个提交属预期警告，发布点仍 v0.9.0）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（0 错误、1 警告=SPRINGER 既有）；`check_anchors.py`（137 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、327 提示——较批次 0214 多 2，为本条签收行/残留 1 两处 `文件:行号` 冻结证据引用的 I-AS-OF 提示，按 as-of 保留，非缺失）；`check_glossary_usage.py` 默认模式 rc=0（106 条术语、1083 个使用位置，0 错误、38 个零使用警告均为既有，无需 `--write`）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`。提交后 main 快进、dist 重建并 `--check` rc=0、push。复核产物与侧车一字未动（V8 转录前后逐字节核对一致）。
- **涉及文件**：`spec/methods/deterministic-checker.md`（仅 md:294 指纹列 + :378 签收行）、`spec/CHECKER_INPUT_SCHEMA.md`（仅 :186 一行）、`CHANGELOG.md`（本条）、`TODO.md`（仅 T-244 一行）。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第八十八轮收尾单 round88-final-signoff.md（复核级别 L3）、复核产物 r88-a2-signoff.md（实质收敛）、批次 0214（修正提交）、T-244（done）。

## 批次 0216 — 2026-12-14（两份方法声明文件落盘：skill-card.md + human-checklist.md，第八十九轮 L2 执行单）

- **性质**：内容编写（两份方法声明文件新建 + 三处登记）。复核级别 L2：对账式复核由 PM 另发抽查单（核对事实一致性与术语纪律，结论记 CHANGELOG，不落 basis），执行方不参与复核腿。依据：第八十九轮执行单 round89-declaration-files.md；`adr/0038`（accepted，批次 0212）的出口 4 口径「两个落盘 + 两个暂缓」。
- **落盘对象**：`spec/methods/skill-card.md`（CM-SKILL-CARD 声明文件）、`spec/methods/human-checklist.md`（CM-HUMAN-CHECK 声明文件）。两文件均为新建，正文自写，不含来源文件整段复制。
- **skill-card.md 节清单（7 节）**：技能定位 / 输入 / 输出 / 加载集 / 方法入口 / 边界与限制 / 版本与完整性。
- **human-checklist.md 节清单（5 节）**：核对对象清单 / 批准边界 / 配置未约定时 / 复核义务 / 检查器沉默≠通过。
- **写作依据逐节来源**：
  - skill-card.md：技能定位 ← `CHARTER.md` 第 3 条（承诺 C1–C6）；输入 ← `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节（契约文件格式见第 4 节）+ `contracts/schema/runtime-config.schema.json`；输出 ← `runtime/artifacts/deviation-report.schema.json`（输出槽位见 `spec/INTERFACE_CONTRACT_SPEC.md` 第 2 节）；加载集 ← `spec/CONTEXT_ASSEMBLY.md` 第 1、3、4、5 节；方法入口 ← `spec/methods/deterministic-checker.md` 第 2、4.4、5.1、5.2 节与附录 A、A.2 + `spec/CHECKER_INPUT_SCHEMA.md` 第 4 节 + `validation/checker-prototype/checker.py`（模块头注与命令行参数）；边界与限制 ← `spec/methods/deterministic-checker.md` 第 1.2、4.2、4.4、4.5、8.2、10 节与附录 A、A.2 + `CONSTITUTION.md` 第 1 条；版本与完整性 ← `manifest.json` + `scripts/build_dist.py`（模块头注用法段）+ `spec/methods/deterministic-checker.md` 第 9 节。
  - human-checklist.md：核对对象清单 ← `GRAMMAR.md` 使用说明的 severity 语义 + `validation/CHECKLIST.md` + `spec/methods/deterministic-checker.md` 第 4.5 节与附录 A.2；批准边界 ← `spec/ASSUMPTION_PROTOCOL.md` 第 2、6、7、8、9 节 + `CONSTITUTION.md` 第 1、4、6、12.3 条；配置未约定时 ← `AGENTS.md` 1bis + `CONSTITUTION.md` 第 10 条（机械落点 `contracts/schema/runtime-config.schema.json`）；复核义务 ← `AGENTS.md` 第 9.6 节（指针，边界语义见第 9.1–9.5 节）；检查器沉默≠通过 ← `AGENTS.md` 第 8 条 + `spec/ASSUMPTION_PROTOCOL.md` 第 5 节 + `spec/methods/deterministic-checker.md` 第 4.2、8.2 节。
- **写作纪律实测**（脚本逐项核对）：术语引用 24 个 term_id 全部存在于 `GLOSSARY.md`；机械标识 125 项（槽位名、CFG 号、schema 字段名、原因码、`check_id`、场景名、CLI 开关等）与来源逐字一致；两文件行号 locator 0 处、版本号与日期 0 处；反引号文件路径 25 个全部存在。自创术语 0；来源文件已定义但 `GLOSSARY.md` 无独立 term_id 的名称（技能卡片方法、人类检查单方法、装配清单、加载集、检查执行记录、原因码、偏差分档报告、人类责任方、签批角色、宿主运行时、生成模型、确定性校验器）均为来源既有名称，非本批新造。
- **术语基线重建**：`check_glossary_usage.py` 默认模式在 `--write` 前 rc=1（22 项差异：两新文件新增使用位置 + `GLOSSARY.md` 生成块与重新生成内容不一致）→ **触发 `--write`**；重建后默认模式 rc=0（106 条术语、1151 个使用位置，0 错误，28 个零使用警告）。`GLOSSARY.md` 仅第 4 节生成块变动，术语定义零改动；`knowledge/glossary-usage.json` 与本批同批提交。
- **登记**：`spec/COMPILATION_METHODS.md` 中 CM-SKILL-CARD 与 CM-HUMAN-CHECK 两行 `spec` 字段改前改后逐字如下。
  - 改前：编写中，批次 0212 起；文件待编写
  - 改后：已落盘，批次 0216
  - `TODO.md` 的 T-071/T-072 说明列追加「对象已落盘（批次 0216）」，状态列 `open` 不动。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（361 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、矩阵条目 41、正例 43、负例 48、全局归一化 2、样例 69、问题 0）；`check_ledger_landings.py`（13 个条目、12 个 active、0 错误、1 警告=SPRINGER 既有）；`check_anchors.py`（139 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、317 提示——较批次 0215 的 327 少 10：8 条为 CHANGELOG 与 `adr/0002`、`adr/0038` 中指向两份声明文件的 I-AS-OF，文件落盘后引用转为可解析；2 条为 `spec/COMPILATION_METHODS.md` 两行 `spec` 字段的 I-PLANNED，改口径后消失；本批未新增提示）；`check_three_table.py`（正文 17 条规则、判定列 17 个 check_id / 41 个子句、schema 17 个输入域；A.2 指纹 `c4297dd2671d`，无漂移）；`validation/checker-prototype/checker.py --quiet`（17/17）与 5 扫描（`--aggregation-order` / `--missing-key-sweep` / `--null-sweep --quick` / `--nested-missing-sweep` / `--enum-sweep`）全 rc=0、偏离 0。
- **dist**：`python3 scripts/build_dist.py` 重建 rc=0（361 个文件，含 dist-manifest.json，file_count=360；`dist/spec/methods/skill-card.md` 与 `dist/spec/methods/human-checklist.md` 均入包并登记于 dist-manifest.json）；`python3 scripts/build_dist.py --check` rc=0（逐字节一致）。
- **M6 口径**：**M6 出口 4 达标判定留待出口 2/5 评估单，本批不自行宣称 M6 closed。**
- **本批未做（留 PM 裁定）**：
  - ① 两文件按本单 §1.1/§1.2 的节结构编写；`spec/COMPILATION_META.md` 第 4 条的声明格式（0–10 节，其中第 3–7 节为 P1–P6 逐条论证）不在本单结构内，本批未扩写——T-072 所指「各方法声明文件第 3–7 节」的覆盖检查项仍无对象。
  - ② `REFERENCE_LEDGER.md` 的 R-065/R-066 登记的是 `spec/COMPILATION_METHODS.md` 两行原 `spec` 字段的 I-PLANNED 引用；本批改后该前提不再成立，该表第 3 条要求同批更新，但本单 §4 允许修改清单未含该文件，未动。
  - ③ T-060/T-061 的说明仍为原口径（声明文件未落盘），不在本单允许范围（T-071/T-072 之外），未动；相关文件为 `TODO.md`。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0`。main 快进 / push 不在本单范围。
- **涉及文件**：`spec/methods/skill-card.md`（新建）、`spec/methods/human-checklist.md`（新建）、`spec/COMPILATION_METHODS.md`（仅两行 `spec` 字段）、`TODO.md`（仅 T-071/T-072 说明列）、`GLOSSARY.md`（仅第 4 节生成块）、`knowledge/glossary-usage.json`（`--write` 重建）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第八十九轮执行单 round89-declaration-files.md（复核级别 L2）、第八十九轮取证报告 round89-recall-report.md（L3，出口 2 取证，结论「不可判」）、`adr/0038`（accepted）、T-071/T-072（open，说明已追记）。

## 批次 0217 — 2026-12-14（两份方法声明文件按 META 第 4 条重写为 §0–§10，第九十轮 L2 执行单 A）

- **性质**：内容重写（结构对齐 + P1–P6 逐条论证补齐 + 登记同步）。复核级别 L2：PM 另发抽查复核单（P1–P6 论证事实性 + 编号真实性 + 非套模板），结论记 CHANGELOG，不落 basis，执行方不参与复核腿。依据：第九十轮执行单 round90a-declaration-rewrite.md；人类责任方 2026-12-14 裁定「按规范 0–10 节重写」；`spec/COMPILATION_META.md` 第 4 条。
- **PM 缺陷认领**：批次 0216 的节结构（skill-card 7 节 / human-checklist 5 节）出自 PM 单据自造，与 META 第 4 条冲突；实测两文件 `P1|P2|P3` 出现次数均为 0，出口 4 未达标。本批按 META 第 4 条重写，缺陷责任在 PM 单据，不在执行方。
- **重写对象与节清单**：`spec/methods/skill-card.md`（244 行）与 `spec/methods/human-checklist.md`（219 行）均为 `# {方法名}（{method-id}）` + §0–§10 共 11 节，节标题逐字按 META 第 4 条代码块：0. 定位 / 1. 适用范围 / 2. 运行时目标 / 3. 忠实性论证（P1） / 4. 可判定性与结论封闭性（P2 / P3） / 5. 证据保全（P4） / 6. 自包含（P5） / 7. 假设与事实分离（P6） / 8. 失败处理 / 9. 基线纪律 / 10. 无插件完备性。无增删节、无改标题、无合并。
- **P1–P6 论证要点（skill-card.md）**：P1a 卡片步骤均可回溯规则陈述/条款/来源条目，给 G-D1、G-C1、G-E1 三例证；P1b 覆盖 A、C、D、E 组 8 条规则的活动规程形态，不可映射 4 项列明承担方法，启用集仅 CM-DET-CHECKER（ADR-0002）覆盖 A–G 17 规则无悬空；P1c 以卡片步骤与规则陈述的结构对应表论证（条件前件→触发条件、义务谓词→动作步骤、封闭枚举→动作枚举、禁止子句→失败分支、字段集→完整性清单、severity/规则状态→元数据逐字携带）。P2/P3 混合执行（AI 执行 + 人类复核兜底），卡片步骤结论封闭枚举三值逐项定义，输入缺失不是结论值。P4 卡片执行证据七字段集 + 依据可复核，机器部分委托 CM-DET-CHECKER 逐字节重放。P5 三级自包含落到卡片，外引部分显式列出且全部指向仓内。P6 assumption/pending_reanchor 不编译为阻断步骤、假设块八字段、物理分离、条件式引用、验证与过期五条。
- **P1–P6 论证要点（human-checklist.md）**：P1a 评审点均可回溯规则陈述，给 G-G1、G-F2、G-F2#2 三例证；P1b 覆盖 F、G 组人类判断子层 7 评审点 + G-F2#2，不可映射 3 项列明承担方法，机械子句由已启用 CM-DET-CHECKER 覆盖无悬空；P1c 以评审点与规则陈述的结构对应表论证（字段集→逐项列名人判充分性、确认记录→具名引用签收、不可裁剪集→逐字列名、重评估条件→触发处置核对、severity/规则状态→评审记录逐字携带）。P2/P3 人类执行，评审结论封闭枚举四值逐项定义，无法判断≠符合，不改写机器 verdict。P4 评审记录八字段集 + 依据可复核，与复核记录六要素区分对象。P5 三级自包含落到评审点，外引全部仓内。P6 七种不得签情形逐字承接 ASSUMPTION_PROTOCOL，assumption 级 fail 只能转述「未满足（假设级）」，接地未完成处置引 CONSTITUTION 第 12.3 条。
- **复用与重写比例**：统计法为规范化空白后按 ≥20 字符行逐字匹配批次 0216 原文（`git show 8fc1958:spec/methods/…`）。skill-card.md 复用 51/137 行 = 37%，human-checklist.md 复用 41/121 行 = 34%；其余为按 META 结构新写的论证与定义。第一次重写曾测得 26%/1%，暴露 0216 已成文事实被丢弃，违反执行单 §3.1；第二次重写已逐字恢复（七种不得签、七要素字段集、原型 `executed_at` 未实现与销账注记批次 0211、`checker_version` 取 sha256 前 12 位、`rule_status_unknown` 阻断直至补登、分派表五行、读 severity 位置等），本条比例为第二次重写后重算值。
- **本文定义（随本批登记）**：① 运行时标识 `runtime: skill-card-host`（skill-card.md §2）与 `runtime: human-review`（human-checklist.md §2）——`spec/CONTEXT_ASSEMBLY.md` 与 `spec/COMPILATION_METHODS.md` 均无字面标识，按执行单 §2 要求声明为本文定义。② 卡片步骤结论封闭枚举 `{executed, not_applicable, requires_human_judgment}`（skill-card.md §4）；输入缺失不是结论值，走 §8 失败处理对应 `cannot_evaluate`/`missing_input`。③ 人类评审结论封闭枚举 `{符合, 不符合, 不适用, 无法判断}`（human-checklist.md §4）；无法判断≠符合。④ 卡片执行证据字段集 `card_id`/`source_commit`/`executor`/`executed_at`/`input_snapshot`/`step_conclusions`/`reason`（skill-card.md §5）与评审记录字段集 `reviewer_role`/`reviewed_at`/`review_point`/`conclusion`/`basis`/`evidence_location`/`rule_status`/`config_ref`（human-checklist.md §5）——`runtime/artifacts/` 现无对应 schema，两字段集均为本文定义，schema 落盘另批。
- **写作纪律认账**：skill-card.md §4「原因码语义」段含 1 处「例如」，为批次 0216 原文该段的逐字恢复（执行单 §3.1 不得丢弃已成文事实优先）；该处是原因码举例、非假设陈述，自检脚本对该处豁免，本条认账。
- **登记（改前改后）**：`TODO.md` 四行——T-060/T-061 状态 `open` → `done`（2026-12-14，批次 0217；证据 = 本批提交 + 两文件 §0–§10 齐备），说明列改「批次 0216 首次落盘，批次 0217 按 META 第 4 条重写为 §0–§10」；T-071/T-072 说明列「对象已落盘（批次 0216）」→「对象已按 META 第 4 条落盘（批次 0217）」，状态列 `open` 不动（检查项实现另批）。`REFERENCE_LEDGER.md` 两行——R-065/R-066 落点由 `spec/COMPILATION_METHODS.md#CM-SKILL-CARD`/`#CM-HUMAN-CHECK` 改为 `spec/methods/skill-card.md`/`human-checklist.md`（§0–§10，批次 0217），状态由 `planned` 改「已落盘（批次 0217；原 I-PLANNED 引用随批次 0216 的 spec 字段改写消失，本批按第 3 条更新）」；其余行零改动。批次 0216「本批未做」①②③ 三项遗留就此消除。
- **术语基线**：两文件重写后 `check_glossary_usage.py --write` 重建 `knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节生成块（术语定义零改动），追加本条后复跑 `--write` 无位置变化（本条未新增术语使用位置）；默认模式 rc=0（106 条术语、1207 个使用位置，0 错误，28 个零使用警告均为既有）。
- **门禁 5 条（全 rc=0）**：`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`。
- **维护期检查器（全 rc=0）**：`check_state.py`（开发态 HEAD 领先警告属预期）；`check_three_table.py`（方法文件未动，A.2 指纹无漂移）；`check_coverage_gate.py`；`check_ledger_landings.py`（1 警告=SPRINGER 既有）；`check_anchors.py`（139 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、315 提示——批次 0216 为 317，本批重写后实测 315）；`check_glossary_usage.py` 默认模式 rc=0；`validation/checker-prototype/checker.py --quiet`（17/17）与 5 扫描（`--aggregation-order` / `--missing-key-sweep` / `--null-sweep --quick` / `--nested-missing-sweep` / `--enum-sweep`）全 rc=0。
- **自检 V1–V9**：脚本逐项核对 ALL OK（V1 节标题逐字、V2 P1a–P6 字样与实质内容、V3 编号逐字对照、V4 无新增文件:行形态、V5 无 ≥3 句连续雷同、V6–V7 检查器 rc、V8 登记 diff 限于允许范围且无「M6 closed」宣称、V9 提交纪律）；实测明细见 round90a-exec-report.md。
- **出口 4 达标判定：本批提供对象，判定留待 T-071/T-072 检查项可运行后。本批不自行宣称 M6 closed。**
- **dist**：`python3 scripts/build_dist.py` 重建 rc=0（361 个文件，含 dist-manifest.json，file_count=360；两声明文件入包）；`python3 scripts/build_dist.py --check` rc=0（逐字节一致）。本批无新增跟踪文件，文件数与批次 0216 一致。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0`。main 快进 / push 不在本单范围。本批提交号见 round90a-exec-report.md。
- **涉及文件**：`spec/methods/skill-card.md`（重写）、`spec/methods/human-checklist.md`（重写）、`TODO.md`（仅 T-060/061/071/072 四行）、`REFERENCE_LEDGER.md`（仅 R-065/R-066 两行）、`GLOSSARY.md`（仅第 4 节生成块）、`knowledge/glossary-usage.json`（`--write` 重建）、`CHANGELOG.md`（本条）。`dist/` 为 gitignore 重建产物，不入库。
- **关联**：第九十轮执行单 round90a-declaration-rewrite.md（复核级别 L2）、批次 0216（首次落盘）、`adr/0038`（accepted）、T-060/T-061（done）、T-071/T-072（open，说明已更新）。

## 批次 0218 — 2026-12-14（T-040 检索通道与召回率测试集，第九十轮 L2 执行单 B）

- **性质**：新增测量组件（检索通道 + 测试集 + 实测召回率）。复核级别 L2：PM 另发抽查复核单（独立复算召回率 + 抽查 derivation 真实性 + 确认度量口径未被放宽），结论记 CHANGELOG，不落 basis，执行方不参与复核腿。依据：第九十轮执行单 round90b-retrieval.md；人类责任方 2026-12-14 裁定「先建检索通道与测试集」；`ROADMAP.md` M6 出口 2（检索测试集跑出召回率，阈值按 ADR 写入 `CHARTER.md` C1）；`CHARTER.md` C1（按 `term`、`method_name`、适用场景的键值检索）。
- **两项人类裁定（本批按豁免执行）**：
  - **S1 豁免**：执行单单写基线为 `8fc1958`，实际 HEAD=`71482b1`（批次 0217，即 90A 提交，其父提交恰为 `8fc1958`），工作区干净；人类裁定顺接执行，S1 不按触发处理。
  - **S5 预豁免**：`knowledge/retrieval-testset.jsonl` 属 `spec/ACCESS_ZONES.md` 第 1 节 D 区（`knowledge/` 目录），其机读载体须在第 2 节登记；人类裁定例外允许在第 2 节加一行。改前：无该行；改后：`| knowledge/retrieval-testset.jsonl | jsonl | 生成器 scripts/retrieve_knowledge.py |`（插于 glossary-usage.json 行之后，实际文件中路径带反引号）。此为本批唯一 spec/ 改动，其余 spec/ 未动；登记后 `check_no_raw_material.py` rc=0。
- **组件 `scripts/retrieve_knowledge.py`（新建）**：纯标准库、确定性、无模型调用。数据源只读两文件：`knowledge/methods/registry-skeleton.md`（8 条方法）与 `knowledge/anchored-entries.jsonl`（10 条本体），不读取其他任何数据。查询键与 C1 逐字对应：`term` → 本体条目 `term` 字段；`method_name` → 方法条目 `method_name` 字段；`scenario` → 方法条目 `when_to_use` 字段。匹配语义（已写进 `--help`）：归一化 Unicode NFKC → 去首尾空白 → 连续空白折叠 → casefold（中文不受影响）；`term`/`method_name` 先精确后子串、两条都命中时精确优先、组内按 entry_id 升序；`scenario` 仅子串。输出 JSON 行 `{query_id, key, value, matched, rank_rule}`。接口：`--query 键=值`（可重复）/ `--testset <path>` / `--report` / `--json`（机读）。rc 语义：0=运行成功（**召回率不作门禁**）、2=数据/用法错误（badkey 与不存在测试集实测均 rc=2）。本脚本非检查器：不入门禁 5 条、不纳入 pins（pins 固定 12 对象）。
- **测试集 `knowledge/retrieval-testset.jsonl`（新建，36 行 Q-001…Q-036）**：覆盖全部 18 条目（8 方法 + 10 本体）各 2 条，每条目精确类 + 派生类齐备。方法 8×2（Q-001…Q-016）：第一条 `method_name` 精确类＝字段逐字全值；第二条派生类——7 条取 `when_to_use` 条件短语（`scenario` 键）、1 条（Q-010）取 `method_name` 括注英文片段「Procurement Process」（`method_name` 子串）。本体 10×2（Q-017…Q-036）：奇数行 `term` 精确类＝逐字值；偶数行派生类＝casefold 归一化变体。`derivation` 必填且机械可复核：36 个「」引用片段全部在对应条目文本中逐字存在（独立校验脚本，不 import 检索脚本）。**提交即基线，只增不改**；查询与匹配范围跑前冻结，跑后未调整任何行。局限如实声明：`scenario` 按 C1 只搜方法 `when_to_use`（不含英文本体词），本体派生查询只能取归一化变体而非语义别名，本测试集对跨表述别名召回覆盖有限，1.0000 不应外推为任意自然语言查询的召回率。口径差异说明：`registry-skeleton.md` 文末「检索接口」节写的是 `category`/`method_name`/`scale_applicability` 三键，本批按执行单以 CHARTER C1 三键为准，该文件未动（禁改面）。
- **实测召回率**（命令、rc、逐条目表见 round90b-recall-run.md）：**总 36/36 = 1.0000**；`term` 20/20、`method_name` 9/9、`scenario` 7/7（三分键命中数相加 20+9+7 = 36 = 总命中数）。失败清单空（未命中数 = 36 − 36 = 0），失败原因分类机制在位（归一化问题 / 匹配语义 / 条目文本不含该表述 / 其他）。独立统计脚本复算与脚本报告逐项一致；同一测试集双跑输出 `cmp` 逐字节一致。**本数值仅为 C1 召回率的实测候选值；阈值由 T-050 的 ADR 裁定（属人类责任方），本批不选值、不宣称 C1 达标、不宣称 M6 closed。**
- **登记（改前改后摘要）**：`TODO.md` 仅两行——T-040 状态 `open` → `done`（2026-12-14，批次 0218；证据 = 本批提交 + round90b-recall-run.md（实测召回率 36/36）+ 测试集基线）；T-050 状态列 `open` 不动，说明列追加「T-040 已完成，可据此定阈值（批次 0218）」。`AGENTS.md` 仅第 4 条目录树两行——knowledge 段 glossary-usage.json 行后插 retrieval-testset.jsonl 行（methods/ 连接符 └→├）；scripts 段 build_dist.py 行后插 retrieve_knowledge.py 行（注明非检查器、不入门禁、不进 pins）；其余文字零改动。`spec/ACCESS_ZONES.md` 仅第 2 节一行（见上 S5 预豁免）。`CHANGELOG.md` 本条。
- **glossary**：新文件 `git add` 后 `check_glossary_usage.py` 默认模式 rc=1（43 项差异，均为 TODO/AGENTS/ACCESS_ZONES 插行导致的既有术语位置行号漂移）→ `--write` 重建 rc=0 → 默认模式 rc=0（106 条术语、1207 个使用位置，0 错误，28 个零使用警告均为既有）。`knowledge/glossary-usage.json` 24+/24−（纯行号漂移，位置总数不变）；`GLOSSARY.md` 生成块零改动（git 无 diff）；新文件未引入术语使用位置；无新增术语需求（S6 未触发）。
- **anchors 插曲（如实记录）**：登记后首跑 316 提示（较基线 315 多 1：TODO T-040 证据列带反引号的外部报告名 round90b-recall-run.md 触发 I-PLANNED）→ 按 T-244 证据列既有写法去反引号 → 复跑 315 提示 = 基线。本条外部报告名一律不带反引号。
- **门禁 5 条（追加本条后复测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（363 个跟踪文件、0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 21 个未钉扎、快照一致、问题 0，S4 未触发）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后复测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（13 个条目、12 个 active、0 错误、1 警告=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、315 提示=基线）；`check_glossary_usage.py` 默认模式 rc=0；`validation/checker-prototype/checker.py --quiet`（17/17）与 5 扫描（`--aggregation-order` / `--missing-key-sweep` 43/43 / `--null-sweep --quick` 80/80 / `--nested-missing-sweep` 53/53 / `--enum-sweep` 5/5）全 rc=0、偏离 0。
- **验收 V1–V9**：V1 `--help` 含三键与匹配语义、`--query`/`--testset` 均 rc=0；V2 36 行、18 条目各 ≥2、两类齐备、逐行可解析（独立校验）；V3 derivation 36 片段逐字取证通过；V4 独立复算同值、分项与总一致；V5 失败清单空且完整（0 = 36−36）；V6 双跑逐字节一致；V7 门禁 + 维护期 + `check_no_raw_material.py` 全 rc=0；V8 登记 diff 限于允许范围、本条无「C1 达标」类宣称；V9 `git status --porcelain` 空、无 `--no-verify`、无 Hook-Bypass trailer。明细见 round90b-exec-report.md。
- **停点**：S1 经人类裁定豁免顺接；S2/S3/S4/S6/S7 未触发；S5 经预豁免登记后未触发。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0`。main 快进 / push 不在本单范围。本批提交号见 round90b-exec-report.md。
- **dist**：`python3 scripts/build_dist.py` 重建 rc=0（363 个文件，含 dist-manifest.json，file_count=362；`scripts/retrieve_knowledge.py` 与 `knowledge/retrieval-testset.jsonl` 两新文件均入包并登记于 dist-manifest.json）；提交后重建并 `--check` rc=0（逐字节一致）。`dist/` 为 gitignore 重建产物，不入库。
- **涉及文件**：`scripts/retrieve_knowledge.py`（新建）、`knowledge/retrieval-testset.jsonl`（新建）、`TODO.md`（仅 T-040/T-050 两行）、`AGENTS.md`（仅第 4 条目录树两行）、`spec/ACCESS_ZONES.md`（仅第 2 节一行，S5 预豁免）、`knowledge/glossary-usage.json`（`--write` 重建）、`CHANGELOG.md`（本条）。`GLOSSARY.md` 本批零改动。
- **关联**：第九十轮执行单 round90b-retrieval.md（复核级别 L2）、召回率实测记录 round90b-recall-run.md、执行报告 round90b-exec-report.md、批次 0217（90A）、T-040（done）、T-050（open，阈值 ADR 属人类责任方）。

### 批次 0219 · 第九十一轮 · C1 测量口径修订（paraphrase 档）+ 首次非同源实测

- **性质**：测量口径修订 + 测试集扩充 + 脚本分档报告 + 登记；不改匹配语义（仍纯子串、精确优先）。**本批不做 C1 达标判定，阈值归 T-050（人类责任方）。**
- **依据**：第九十一轮执行单 round91-testset-v2.md（批次 0218 基线 880765b，S1 核对通过、工作区干净）。人类裁定两项：① 撰写方安排 = 独立撰写子代理会话（全新上下文、只读两个数据源、执行会话不提供查询草稿或措辞提示，依据 AGENTS 第 9.1 节「非同源按会话是否独立判断」）；② ACCESS_ZONES 措辞停点裁定（见下「登记」）。
- **问题背景**：批次 0218 的 36 条查询全为精确全值或派生片段（自证类），子串匹配下必然满命中，1.0000 不构成 C1 证据。本批把 C1 主口径改为 paraphrase 档。
- **三档口径**（`track` 键，逐行标注）：`exact` = value 与目标字段逐字全值相等（链路可用性，18 条）；`derived` = 目标字段真子串或大小写折叠（归一化健壮性，自证类，18 条）；`paraphrase` = 语义等价但非任何字段子串（C1 主口径，18 条）。既有 36 行只新增 `track` 键，`query_id/key/value/expected/derivation` 五字段逐字未动（V1 机械证明：新行去掉尾部新增键后与改前逐字节一致，36/36 通过）。
- **撰写与反抄袭**：paraphrase 18 条（Q-101…Q-118，8 方法各 1 + 10 本体各 1）由独立撰写会话产出，执行方仅转录（字段级全等核验）。impasse = 0 条（S3 未触发）。执行方独立复跑三项机械校验：① value 非 expected 条目任一字段子串（原文与 NFKC+casefold 双形态取严）；② value 与条目全文最长公共子串 ≤4 字符（双形态取严，实测最大 4，见 Q-115）；③ value 不含任何 method_id。**18/18 全 PASS**。撰写方声明未读既有测试集、检索脚本与执行会话内容。
- **脚本改动**（`scripts/retrieve_knowledge.py`）：`--report` 改分档输出（三档各自命中数/有效数/召回率 + impasse 计数）；新增 impasse 行解析（计入报告、不计入分母）；paraphrase 全 impasse 时输出 `main_track_unavailable`（已用全 impasse 临时集验证）；总口径保留但标注「三档合计，不作 C1 结论」；失败清单带 track。匹配算法、归一化、rc 语义（0 成功/2 数据用法错）零改动。
- **实测（分档，双跑逐字节一致 + 独立复算对账一致）**：`exact` 18/18 = 1.0000；`derived` 18/18 = 1.0000；**`paraphrase` 0/18 = 0.0000（C1 主口径）**；总口径 36/54 = 0.6667（不作 C1 结论）。18 条 paraphrase 全部未命中，失败原因均为「条目文本不含该表述」——纯子串匹配无法召回语义等价转述，此即口径修订要暴露的事实。实测值 0.0000 作为输入交 T-050 阈值 ADR；是否放宽匹配语义属后续执行单，本批未放宽。
- **登记（改前 → 改后）**：① `TODO.md` 新增 T-245（M6/验证套件/C1 主口径承担者，open，依赖 T-040；改前最大号实测 T-244，T-245 = 最大 +1）；T-040 说明列追加「v1 测试集仅含 exact/derived 档，属自证类；C1 主口径由 T-245 承担（批次 0219）」，状态列不动。② `spec/ACCESS_ZONES.md` 第 2 节 `knowledge/retrieval-testset.jsonl` 行第三列：改前「生成器 `scripts/retrieve_knowledge.py`」（误称，脚本只读不生成）→ 改后「结构化登记：人工撰写基线；消费方 `scripts/retrieve_knowledge.py`」。**停点记录**：执行单原指定措辞「来源：人工撰写基线；消费方 …」触发既有门禁 RM-SCHEMA（`check_no_raw_material.py` 第三列仅接受 schema 路径/「生成器 」/「结构化登记」前缀），S4/S5 停点上报，人类裁定改用「结构化登记」前缀（检查器既有逻辑，未改检查器、未降判据）；偏离执行单字面措辞一事记此与本批执行报告。
- **门禁（追加本条后复测）**：门禁 5 条全 rc=0（`test_pm_runtime` 168 过；`check_no_raw_material` 363 跟踪文件 D 26/O 30/P 140/C 167；`check_checker_pins` 12 对象 + 21 维护期未钉扎；`check_spec_pins` 区段 3/登记 3；`check_ledger_invariant` 键集合相等）。维护期：`check_coverage_gate` 41 子句/43 正例/48 负例/69 样例、问题 0；`test_coverage_gate` 4/4 阻断；`check_ledger_landings` 13 条目/12 active/0 错/1 警（SPRINGER 既有）；`check_three_table` A.2 指纹 `c4297dd2671d` 一致；`check_anchors` 139 md/17 规则/12 来源/24 基线锚/0 错/6 警（既有）；`check_glossary_usage` 106 术语/28 零使用警告（既有），默认 rc=0。原型 `validation/checker-prototype/checker.py --quiet` 17/17；5 项扫描（aggregation-order/missing-key-sweep 43/null-sweep --quick 80/nested-missing-sweep 53/enum-sweep 5）全 rc=0。
- **发布口径**：C0、C2–C6 已交付且复跑不变；**C1 主口径自本批起 = paraphrase 档，实测 0.0000，不宣称达标**；M6 仍不称 closed；阈值裁定归 T-050（人类责任方）。
- **涉及文件**：`knowledge/retrieval-testset.jsonl`（36 行补 track + 追加 18 行，共 54 行）、`scripts/retrieve_knowledge.py`（分档报告）、`TODO.md`（仅 T-245 新增行与 T-040 说明列）、`spec/ACCESS_ZONES.md`（仅第 2 节一行，执行单授权 + 停点裁定）、`CHANGELOG.md`（本条）。`knowledge/glossary-usage.json`/`GLOSSARY.md` 本批零改动（glossary 默认 rc=0，无漂移）。
- **关联**：第九十一轮执行单 round91-testset-v2.md、执行报告 round91-exec-report.md、批次 0218（v1 基线）、T-040（done，说明追加）、T-245（open）、T-050（open，阈值 ADR 属人类责任方）。

## 批次 0220 — 2026-12-14（第九十轮 L2 复核结论转录：实质收敛 + T-246/T-247 登记，第九十二轮）

- **性质**：L2 抽查复核结论转录 + 登记（本批复核级别 L3：对象内容零改动，仅 CHANGELOG + TODO）。不落 `basis`（L2 结论记 CHANGELOG，AGENTS 9.6.2）。
- **六要素逐字转录**（产物 `/home/wgz/projects/skills/2026-12-10/review-artifacts/r90-decl-retrieval-review.md`，PM 已验六要素齐全，执行方转录前复核实测一致）：
  - 非同源复核：独立复核会话（未参与批次 0216–0218 的实现，未编写本单及其执行单），只读取证、不写仓库、不改测试集、不调期望值、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r90-decl-retrieval-review.md
  - sha256：见同名侧车 r90-decl-retrieval-review.md.sha256（正文不内嵌自身哈希，由发单方以 sha256sum 核对）；侧车值 = 0d19dfbaa811ba8fd6ab8906fb34071dbd0e183b0271cd4d11dd821804cfb8c0，sha256sum -c 实测「成功」。
  - 复核基线：880765b
  - 区段：spec/methods/skill-card.md, spec/methods/human-checklist.md, knowledge/retrieval-testset.jsonl@880765b
  - 结论：实质收敛
- **C1–C7 结论转录**（对照复核产物 §8 逐项如实摘录）：
  - C1：通过（两声明文件 11 节标题与 META 第 4 条逐字同序一致）。
  - C2：机械标识与语义对齐通过；发现 1 项跨文件枚举口径冲突（`human-checklist.md:104` 人类枚举 `{符合, 不符合, 不适用, 无法判断}` 与 `deterministic-checker.md:97,104` 退化形态 `{符合, 不符合, 不适用, 未触发}` 互相冲突）与重复字瑕疵（「定义义」skill-card 6 处、human-checklist 8 处）。
  - C3：通过（8 条规则 + 4 项不可映射归属准确，8+9=17 全覆盖）。
  - C4：数值可复现、双跑确定（36/36、term 20/20、method_name 9/9、scenario 7/7，diff 空）。
  - C5：通过（derivation 全量 36/36 核验通过、0 失败）。
  - C6：明确判定 1.0000 为自证式构造命中、无信息量，不能度量 `CHARTER.md` C1，建议出 v2（自证 36/36）；测试集 v2 主口径已由批次 0219（T-245）承接。
  - C7：形态准确；「生成器 `scripts/retrieve_knowledge.py`」描述不准确（脚本是消费方），该描述已由批次 0219 修正为「结构化登记：人工撰写基线；消费方 `scripts/retrieve_knowledge.py`」（`spec/ACCESS_ZONES.md` 第 2 节，执行单授权 + 停点裁定后的实际改动状态）。
- **复核发现登记**（本批不改内容，仅登记）：
  - 发现 1（枚举口径冲突）→ 新增 T-246，状态 `open`，待人类责任方裁定统一方向后另行修复。
  - 发现 2（「定义义」重复字 14 处：skill-card 6 + human-checklist 8）→ 新增 T-247，状态 `open`，待另行清理。
- **TODO**：新增 T-246/T-247 两行（改前最大号实测 T-245，+1 连续取号）；其余行零改动（T-040、T-050、T-245 状态不动）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（363 个跟踪文件，D 26/O 30/P 140/C 167，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 21 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4 条全部阻断）；`check_ledger_landings.py`（13 个条目、12 个 active、0 错误、1 警告=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 个 Markdown、17 条规则、12 个来源、24 个基线锚点；0 错误、6 警告、317 提示——较基线 315 多 2，为本条 C2 转录行与本 bullet 两处 `human-checklist.md:104` 冻结证据引用的 I-AS-OF 提示，按 as-of 保留，非缺失）；`check_glossary_usage.py` 默认模式 rc=0（106 条术语、1207 个使用位置、28 个零使用警告均为既有，无需 `--write`）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（`--aggregation-order` 偏离 0 / `--missing-key-sweep` 43/43 / `--null-sweep --quick` 80/80 / `--nested-missing-sweep` 53/53 / `--enum-sweep` 5/5）全 rc=0。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`TODO.md`（仅新增 T-246/T-247 两行）。
- **关联**：第九十二轮执行单 round92-r90-review-transcript.md（复核级别 L3）、第九十轮 L2 复核单 round90-review-assignment.md、复核产物 r90-decl-retrieval-review.md（实质收敛）、批次 0217/0218（被复核对象）、批次 0219（C6/C7 承接与修正）、T-246/T-247（open）、T-245（open，不动）。

## 批次 0221 — 2026-12-14（M6 出口 5：T-071/T-072 一致性检查项 + T-247 错字清理 + 注册表登记同步，第九十三轮）

- **性质**：登记口径同步 + 文本修整 + 新增维护期检查脚本（复核级别 L2：不改机器判定语义，`spec/methods/deterministic-checker.md` 零改动，A.2 签收基线 `c7b1de1` 不动）。基线 `8b14a80`（批次 0220），开工实测 HEAD 一致、`git status --porcelain` 空。
- **登记同步（A.1–A.5，`spec/COMPILATION_METHODS.md`）**：① CM-DET-CHECKER `spec` 删过时括注「（下一轮交付；当前暂以…为来源）」，保留路径；② CM-SKILL-CARD `scope` 由「待定（预期…）」改为实际摘要（规则组 A、C、D、E 的“活动规程”形态），`unmappable` 改为 4 项实际摘要（全部 `check_id` 机器判定、G-C2 互斥判定子句、`G-F2#2` 人类判定子句、规则组 B/F/G 归 CM-DET-CHECKER），`spec` 括注改「（已落盘，批次 0217 重写）」；③ CM-HUMAN-CHECK 同法（`scope`=规则组 F、G 中“需人判断而非计算”的评审点，7 个评审点，人类判断子层；`unmappable`=3 项实际摘要）；④ CM-PACT、CM-NEURO-SYMB `spec` 行「`adr/0038`，proposed」→「`adr/0038`，accepted」（该 ADR 批次 0212 已 accepted），「暂缓…声明文件尚未创建」保留；⑤ 两声明文件 §1 该句改为「与 … 行 `scope` 一致（批次 0221 同步）」。CM-NEURO-SYMB 的 `scope`/`runtime_target`/`unmappable`「待定」为占位合法保留。
- **停点裁定记录（A.5 与 §4 冲突）**：执行单 A.5「改后两文件全文不得再含『待定』」与两文件 §4 禁止中间态枚举（「待定」「基本通过」「大致符合」「部分满足」为判定语义文本）冲突，执行方停点上报，人类裁定按 V3「相关处」口径执行：只改两声明文件 §1 该句，§4 的合法「待定」（skill-card.md:156、human-checklist.md:111）一字不动。本批按裁定执行，未触发 S1–S5 其余停点。
- **T-247（B）**：「定义义」→「定义」共 14 处（skill-card.md 6、human-checklist.md 8），仅两字替换；改后两文件 `grep -c "定义义"` 均为 0，行数 243/218 不变，其余正文一字不动。
- **T-071/T-072（C/D，新增 4 脚本，仅标准库、非门禁、不进 pins）**：`scripts/check_method_registry.py`（5 项判定：spec 路径/名称标识/状态/scope 规则组字母集合/启用字段；字母解析规则写入 docstring：独立大写字母 A–G + 区间展开，CM-DET-CHECKER 得 A–G；实测 rc=0，5 方法 17/17 判定 PASS）；`scripts/check_method_p6.py`（META 第 4 条 11 标题逐字同序 + P1a/b/c、P2/P3、P4、P5、P6 覆盖；论证阈值自定口径：标识论证块剔除 P token 后 ≥40 非空白字符，块定义=### 子标题节/## 节标题整节/正文段落，写入脚本 docstring 与执行报告；实测 rc=0，3 份声明文件 27/27 判定 PASS）；负例 `scripts/test_method_consistency.py`（5 变异全 rc=1 阻断）、`scripts/test_method_p6.py`（4 变异全 rc=1 阻断），均临时副本、两测试 rc=0。**执行口径记录**：① `spec/methods/` 实有 3 份声明文件（含 deterministic-checker.md，执行单写「当前两份」），p6 检查覆盖全部 3 份且全 PASS；② deterministic-checker.md 为旧格式（§1 无状态句与覆盖声明段、11 标题后另有 2 附加节），registry 检查第 3 项对其判「跳过：旧格式无状态句，状态以注册表为权威（该文件第 11 节）」、第 4 项改取 §1.1 覆盖的规则组表行首字母，集合相等判据不放宽，新格式文件缺状态句仍 FAIL；p6 标题判定用同序子序列匹配，允许附加节。
- **登记（E）**：`scripts/README.md` 维护期表 +2 行、负例测试表 +2 行（维护期表为既有 4 列格式，无独立状态列，「已实现」语义以批次 0221 标注承载）；`AGENTS.md` 第 4 条 scripts 树 +4 行（2 检查器 +2 测试，与 `retrieve_knowledge.py` 同法）；`TODO.md` T-071/T-072/T-247 → `done` 各补一句实测，改前原文三行逐字存于执行报告，其余行零改动（T-040、T-050、T-245、T-246 状态不动，本轮不新增任务号）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（367 个跟踪文件，D 26/O 30/P 140/C 171，0 错误；较基线 +4 为本批新脚本，归类 C 正常）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0；未钉扎 21→25 为本批 4 个新脚本所致，执行单预期 23 按 2 脚本估、实际 4 脚本，信息行不计错误）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 md、17 规则、12 来源、24 基线锚；0 错、6 警、316 提示——新脚本登记行先报 E-FILE-MISSING，`git add` 后归零；提示数较基线 317 少 1，为本条文本变化所致，如实记录）；`check_glossary_usage.py`（新脚本、行移与本条文本两次触发漂移 rc=1，`--write` 同批回写后 rc=0，106 术语、1209 使用位置、28 零使用警告均为既有）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；新增 `check_method_registry.py`/`check_method_p6.py` 与两负例测试 rc 见上。
- **发布口径**：不宣称 M6 closed；M6 出口 2 阈值裁定仍归 T-050（人类责任方）；T-246 枚举口径冲突仍待人类裁定；C1 主口径（paraphrase 档）不宣称达标。本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer、未 push；发布点仍为 `v0.9.0` = `9a6d0fa`；`dist/` 为 gitignore 重建产物，不入库（提交后 `build_dist.py` 重建 + `--check` rc=0）。
- **涉及文件**：`spec/COMPILATION_METHODS.md`（A.1–A.4 共 9 行）、`spec/methods/skill-card.md`（§1 该句 + 6 处错字，7 行）、`spec/methods/human-checklist.md`（§1 该句 + 8 处错字，9 行）、新增 `scripts/check_method_registry.py`、`scripts/check_method_p6.py`、`scripts/test_method_consistency.py`、`scripts/test_method_p6.py`、`scripts/README.md`（+4 行）、`AGENTS.md`（仅第 4 条树 +4 行）、`TODO.md`（仅 T-071/T-072/T-247 三行）、`knowledge/glossary-usage.json` 与 `GLOSSARY.md` 第 4 节（`--write` 同批回写）、`CHANGELOG.md`（本条）。禁改面（deterministic-checker.md、retrieval-testset.jsonl、retrieve_knowledge.py、checker.py、GRAMMAR.md、CONSTITUTION.md、SOURCE_LEDGER.md）零改动。
- **关联**：第九十三轮执行单 round93-method-consistency.md、执行报告 round93-exec-report.md、批次 0217（声明文件重写）、批次 0220（T-247 登记）、T-071/T-072/T-247（done）、T-050（open，阈值裁定属人类责任方）、T-246（open，待裁定）、`adr/0038`（accepted）。

## 批次 0222 — 2026-12-14（第九十一轮 L2 复核结论转录：测试集 v2 口径修订与首次 paraphrase 实测，第九十四轮）

- **性质**：L2 抽查复核结论转录 + 登记（本批复核级别 L3：对象内容零改动，仅 CHANGELOG；不改 TODO、不改任何 spec/scripts）。不落 `basis`（AGENTS 9.6）。
- **依据**：第九十四轮执行单 round94-r91-review-transcript.md；复核产物 r91-testset-v2-review.md 已到达，PM 已核验六要素齐全，执行方转录前复核实测一致。基线 `d99b079`（批次 0221），开工实测 HEAD 一致、`git status --porcelain` 空，S1 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话（未参与批次 0219 的实现与本单编写），只读取证、不写仓库、不改测试集、不调期望值、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r91-testset-v2-review.md
  - sha256：侧车 r91-testset-v2-review.md.sha256 = 14afdd08f10f26254583731b362eba142eb0601a9cf6e0f041d515f43719a9fe，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：23675d5
  - 区段：knowledge/retrieval-testset.jsonl, scripts/retrieve_knowledge.py@23675d5
  - 结论：通过
- **C1–C7 结论转录**（对照复核产物 §8）：
  - C1 通过（既有 36 行五字段与 `880765b` 逐字不变 36/36，仅新增 `track` 键，exact/derived 各 18）；
  - C2 通过（脚本双跑逐字节一致；不 import 脚本的独立复算 exact 18/18、derived 18/18、paraphrase 0/18 = 0.0000、总 36/54、impasse=0，与执行方声明一致）；
  - C3 通过（全量 18 条 Q-101…Q-118 语义等价、无歧义；三项反抄袭校验 18/18 PASS，最大 LCS 4；未命中确因纯子串匹配）；
  - C4 通过（匹配/归一化/数据源/rc 语义零改动，差异仅在报告层与 track/impasse 校验处理）；
  - C5 通过（全 impasse → `main_track_unavailable` 且不计分母；混合集正确；rc=2 保留）；
  - C6 通过（T-245/T-040/ACCESS_ZONES/CHANGELOG 逐项在位准确）；
  - C7 附录 A 与仓库测试集一致；复核单所指「附录 A/E」中「附录 E」不存在（复核单措辞偏差，如实记录）；撰写方非同源证据为自述 + `/tmp` 临时留档（不入库，属自述级），已评述证据强度边界，不影响 C1–C6。
- **口径声明**：C1 主口径 paraphrase 实测 `0/18 = 0.0000`，**不宣称 C1 达标**；阈值归 T-050（人类责任方）；不宣称 M6 closed。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（367 个跟踪文件，D 26/O 30/P 140/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 md、17 规则、12 来源、24 基线锚；0 错、6 警、316 提示=基线）；`check_glossary_usage.py`（106 术语、1209 使用位置、28 零使用警告均为既有，默认 rc=0）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`/`check_method_p6.py` 与两负例测试（批次 0221 新增，非门禁）全 rc=0。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）。
- **关联**：第九十四轮执行单 round94-r91-review-transcript.md（复核级别 L3）、第九十一轮 L2 复核单 round91-review-assignment.md、复核产物 r91-testset-v2-review.md（通过）、批次 0219（被复核对象）、T-245（open，不动）、T-050（open，阈值裁定属人类责任方）、执行报告 round94-exec-report.md。

## 批次 0223 — 2026-12-14（T-246 人类评审结论枚举统一方案 A + 术语示例同步 + p1-1 取消登记，第九十五轮）

- **性质**：人类裁定执行 + 登记（复核级别 **L1**：退化形态结论中文标签的映射变更，涉及 verdict 命名语义；按 AGENTS 9.6 两条腿，本批为执行腿，**复核状态为「待 L1 非同源复核」**，本批不自写 basis、不写「已复核」）。基线 `2d2fe4f`（批次 0222），开工实测 HEAD 一致、`git status --porcelain` 空，S1 未触发。
- **人类裁定（2026-12-14）**：T-246 选**方案 A**——统一用 `{符合, 不符合, 不适用, 无法判断}`，映射 `符合↔pass`、`不符合↔fail`、`不适用↔not_applicable`、`无法判断↔cannot_evaluate`。同次裁定：「取消 p1-1 留待下一次仓库 tag」——本批只登记 T-248（open），不快进/删除 `p1-1`、不动 `main`、不删工作树，该动作留待下一次仓库 tag 收尾单执行。
- **A（`spec/methods/deterministic-checker.md`，仅 §4.1/§4.2 三行）**：第 88 行退化形态结论 `未触发`→`无法判断`；第 97 行表格单元格 `{符合, 不符合, 不适用, 未触发}`→`{符合, 不符合, 不适用, 无法判断}`；第 104 行四值同构改为 `符合` ↔ `pass`、`不符合` ↔ `fail`、`不适用` ↔ `not_applicable`、`无法判断` ↔ `cannot_evaluate`，缺失输入说明义务由「不适用」改附「无法判断」。`git diff -U0` 实测仅该三行；`grep -c "未触发"` = 0；A.2 区段（含签收行与指纹）与其余正文零改动。
- **B（`spec/methods/human-checklist.md` §4）**：「与机器结论的关系」段末追加互认句：「人类评审结论与 `spec/methods/deterministic-checker.md` 第 4.2 节退化形态四值同构使用同一组中文标签与同一映射（人类裁定 T-246，方案 A）。」§4 枚举定义与四条释义保持原样（其本身已是方案 A 的映射）；`git diff` 实测仅该行。
- **C（`GLOSSARY.md` T-C-010）**：示例由三值更新为四值：「封闭枚举的具体取值由方法声明（如确定性校验器的 `{pass, fail, cannot_evaluate, not_applicable}`，人类检查单的 `{符合, 不符合, 不适用, 无法判断}`）。」仅改该句示例括号。
- **D（`TODO.md`）**：T-246 `open`→`done`，说明列末尾追加裁定与修复记录（改前原文逐字存于执行报告 round95-exec-report.md）；新增 T-248（M7 / 发布收尾 / 执行层补丁 / 前置依赖无 / `open`，紧随 T-247 行后；改前最大号实测 T-247，+1 连续取号）；其余行零改动（T-040、T-050、T-245、T-247 状态不动）。
- **Glossary 回写**：C/D 改后首跑 rc=1（T-C-010 在 TODO T-246 行新增使用位置 + GLOSSARY 第 4 节生成块陈旧，属漂移非术语规则错误，S3 未触发），`--write` 同批回写 `knowledge/glossary-usage.json` 与 GLOSSARY.md 第 4 节使用位置表后 rc=0；追加本条后 T-C-010 在本条文本再增 3 处使用位置、二次触发漂移，二次 `--write` 同批回写后 rc=0（106 术语、1213 使用位置、0 错误、27 零使用警告均为既有；T-C-010 由零使用转为有使用，警告 28→27）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（367 个跟踪文件，D 26/O 30/P 140/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0；两方法文件不在钉扎面，S2 未触发）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移，本批不动 A.2）；`check_anchors.py`（139 md、17 规则、12 来源、24 基线锚；0 错、6 警、337 提示——较基线 316 多 21：TODO T-246 行 2 条 I-EXAMPLE 命名示例提示 + 本条文本 19 条提示（16 I-EXAMPLE、3 I-AS-OF），经基线态对照实测确认，均非缺失）；`check_glossary_usage.py`（两次 `--write` 后 rc=0，106 术语、1213 使用位置、27 零使用警告均为既有）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0。
- **发布口径**：不宣称 M6 closed；不宣称 C1 达标（阈值裁定归 T-050）；本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer、未 push；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 快进/push 不在本单范围（T-248 留待下一次仓库 tag 收尾单）；`dist/` 为 gitignore 重建产物，不入库（提交后 `build_dist.py` 重建 + `--check` rc=0）。
- **涉及文件**：`spec/methods/deterministic-checker.md`（仅三行）、`spec/methods/human-checklist.md`（仅互认句一行）、`GLOSSARY.md`（T-C-010 示例句 + 第 4 节生成块 `--write` 回写）、`TODO.md`（仅 T-246 行与新增 T-248 行）、`knowledge/glossary-usage.json`（`--write` 产物）、`CHANGELOG.md`（本条）。
- **关联**：第九十五轮执行单 round95-t246-fix.md、执行报告 round95-exec-report.md、T-246（done，待 L1 非同源复核）、T-248（open）、T-245/T-050（open，不动）、批次 0220（T-246 登记）、批次 0222（基线）。

## 批次 0224 — 2026-12-14（第九十三轮 L2 复核结论转录：登记同步、错字清理与方法一致性检查项，第九十六轮）

- **性质**：L2 抽查复核结论转录 + 登记（本批复核级别 L3：对象内容零改动，仅 CHANGELOG；不改 TODO、不改任何 spec/scripts）。不落 `basis`（AGENTS 9.6）。
- **依据**：第九十六轮执行单 round96-r93-review-transcript.md；复核产物 r93-method-consistency-review.md（重出件），PM 已核验六要素齐全，执行方转录前复核实测一致（sha256sum -c「成功」、`区段：` 全文计数 = 1、`结论：通过` 行尾）。基线 `efcca75`（批次 0223），开工实测 HEAD 一致、`git status --porcelain` 空，S1 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话（未参与批次 0221 的实现与本单编写），只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r93-method-consistency-review.md
  - sha256：侧车 r93-method-consistency-review.md.sha256 = ed56bd8b468acee5e09802ef4b1ac4ee622a25c2a859f2ea0de00f976ebd0a95，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：d99b079
  - 区段：spec/COMPILATION_METHODS.md, spec/methods/skill-card.md, spec/methods/human-checklist.md, scripts/check_method_registry.py, scripts/check_method_p6.py@d99b079
  - 结论：通过
- **重出经过如实登记（不省略）**：该产物首版（改前 sha256 = b42a400ba5b7796c45d28f800dc6ad1a7e7fb250694d00d3265c0d5462703d94）的 `区段：` 行多列 `, scripts/test_method_consistency.py, scripts/test_method_p6.py`，与第九十三轮复核单 round93-review-assignment.md §3 第 5 项规定的 key 不等值。根因是 PM 复核单内部不一致（§1 C1 与覆盖对象含两测试脚本，§3 第 5 项 key 漏列，PM 单据缺陷）。经补正单 round93-review-reissue-01.md，复核方重出：**仅改 `区段：` 一行**为规定 key，C1–C9 证据与结论未动，侧车重算为 ed56…0a95。
- **复核过程另两处如实登记**：
  - 复核单另一处文字笔误：C2 单内行号写 93/95/96，实测为 93/94/95（不涉文件内容，见产物 §2/§10）。
  - 复核产物 C7 记录：执行单按 2 脚本估维护期未钉扎 23 不成立，实测 25（+4 = 4 新脚本，信息行）。
- **C1–C9 结论转录**（对照复核产物 §10）：
  - C1 通过（两新检查器 registry 17/17、p6 27/27 全 PASS；负例阻断 5/5、4/4；4 脚本均 rc=0；5 个绕过探针 4 个阻断，P3「凑字数」属已声明阈值边界，如实记录不隐瞒）；
  - C2 通过（`COMPILATION_METHODS.md` 9 行变更与两声明文件 §1 实际内容一致；`待定` 仅剩 CM-NEURO-SYMB 行 93/94/95）；
  - C3 通过（禁写词 0；`待定` 仅 skill-card.md:156、human-checklist.md:111 两处 §4 合法枚举）；
  - C4 通过（14 处「定义义」→「定义」两字替换 + §1 两处同步句；行数 243/218 不变）；
  - C5 通过（TODO 仅 T-071/T-072/T-247 三行状态回写 done 各附说明；未新增行，最大号仍 T-247）；
  - C6 通过（13 文件，禁改面零改动；GLOSSARY 唯一变更 T-C-005 链接表；glossary-usage 同步、生成块未被手改）；
  - C7 通过（5 门禁 + 维护期套件全 rc=0，数值与执行报告附录 C 一致；`check_three_table` A.2 指纹 `c4297dd2671d` 无漂移；`checker.py --quiet` 69/69、17/17）；
  - C8 通过（CHANGELOG 0221 与执行报告一致，两处执行口径差异如实登记；发布口径在位，无自证表述）；
  - C9 通过（13 文件 +665/−50，4 脚本行数 210/179/93/101；无 tag、未 push、`main` = d82247c 未动、工作区干净；`--no-verify` 不可从 git 对象直证已注明）。
- **口径声明**：P3 凑字数边界与 `--no-verify` 不可直证为已知口径/证据边界，不隐瞒；不宣称 M6 closed、不宣称 C1 达标（阈值归 T-050）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（367 个跟踪文件，D 26/O 30/P 140/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 md、17 规则、12 来源、24 基线锚；0 错、6 警、337 提示=基线）；`check_glossary_usage.py`（106 术语、1216 使用位置、27 零使用警告均为既有，默认 rc=0；本条新文本及其数字回填共引入 T-C-005 三处新位置（CHANGELOG.md:1296/1302/1304），两次检出 rc=1 均按允许面 `--write` 同批回写 knowledge/glossary-usage.json，末次复检 rc=0，GLOSSARY.md 第 4 节生成块无变化）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（`--write` 产物，仅新增 T-C-005 位置条目）。
- **关联**：第九十六轮执行单 round96-r93-review-transcript.md（复核级别 L3）、第九十三轮复核单 round93-review-assignment.md、补正单 round93-review-reissue-01.md、复核产物 r93-method-consistency-review.md（通过，重出件）、批次 0221（被复核对象）、T-071/T-072/T-247（done）、T-050（open，阈值裁定属人类责任方）、执行报告 round96-exec-report.md。

## 批次 0225 — 2026-12-14（第九十七轮 L1 复核结论转录：T-246 方案 A 实质收敛 + T-246 指针更正，第九十八轮）

- **性质**：第九十七轮 L1 复核结论六要素转录 + 登记（本批复核级别 L3：判定语义零改动，仅 CHANGELOG 与 TODO 一行指针更正）。不落 `basis`（L1-D 实测两 pins 不覆盖本批对象，无 basis 落点）。
- **依据**：第九十八轮执行单 round98-r97-review-transcript.md；复核产物 r97-t246-l1-review.md，PM 已核验六要素齐全，执行方转录前复核实测一致（sha256sum -c「成功」、`区段：` 全文计数 = 1、`结论：实质收敛` 行尾、`非同源复核：` 行首）。复核基线 `efcca75`（批次 0223）；开工实测 HEAD `4e63b0c`（批次 0224）、`git status --porcelain` 空，S1/S2 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话（未参与批次 0223 的实现与本单编写），只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r97-t246-l1-review.md
  - sha256：侧车 r97-t246-l1-review.md.sha256 = 2699f5b7923476ef5d873c4ece2543e2a391bc8d701b410a4d96364e728f6fc3，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：efcca75
  - 区段：spec/methods/deterministic-checker.md, spec/methods/human-checklist.md, GLOSSARY.md@efcca75
  - 结论：实质收敛
- **复核摘要（L1-A–L1-G 全过）**：
  - L1-A 判定面独立复跑：`checker.py --quiet` 69/69、17/17；五扫描无回归（aggregation-order 偏离 0、missing-key 43/43、null-sweep 80/80、nested-missing 53/53、enum 5/5）；`check_method_registry.py` 17/17 PASS、`check_method_p6.py` 27/27 PASS、`test_method_consistency.py` 5/5 阻断、`test_method_p6.py` 4/4 阻断；`checker.py`/期望值/测试集零改动。
  - L1-B diff 审计：6 文件 +45/−8（deterministic-checker 3/3 仅第 88/97/104 行；human-checklist 1/1 仅 L113；GLOSSARY 2/2；TODO 2/1；CHANGELOG 15/0；glossary-usage 22/1 仅 T-C-010 使用位置 4 条）；A.2 区段零改动、`check_three_table.py` rc=0、指纹 `c4297dd2671d` 无漂移；与执行报告 §2 逐项一致。
  - L1-C 语义一致性：方案 A 四值与映射（符合↔pass、不符合↔fail、不适用↔not_applicable、无法判断↔cannot_evaluate）在 deterministic-checker §4.1/§4.2、human-checklist §4、GLOSSARY T-C-010 三处一致；`spec/methods/` 内 `未触发` 0 命中；全仓其余 40 处命中/6 文件均为历史记录或普通词义（CHANGELOG 28、CHANGELOG-archive 2、TODO 1、pilot 7、d6 2），非活跃规范面残留。
  - L1-D 钉扎面：两 pins 文件零命中；`check_checker_pins.py`（12 对象 + 维护期 25 未钉扎，问题 0）、`check_spec_pins.py`（区段 3、已登记 3、问题 0）、`check_ledger_invariant.py` rc=0；判定不触钉扎面、不落 basis。
  - L1-E 台账与口径：T-246 `open`→`done`（描述原文逐字保留、说明列末尾追加）；新增 T-248 连续取号正确；T-040/T-050/T-245/T-247 未动；批次 0223 标「待 L1 非同源复核」、未自写 basis、未宣称 M6 closed、未宣称 C1 达标。
  - L1-F 门禁与维护期：全 rc=0（`test_pm_runtime.py` 168 项、`check_no_raw_material.py` 367 文件 0 错、`check_state.py` 开发态领先 17 提交预期警告、`check_anchors.py` 139 md/17 规则/12 来源/24 基线锚 0 错 6 警 337 提示、`check_glossary_usage.py` 106 术语/1213 位置/27 零使用警告、`check_three_table.py`、`check_coverage_gate.py` 41/43/48/69、`test_coverage_gate.py` 4/4、`check_ledger_landings.py` 13/12/0 错 1 警、checker 与 5 扫描、4 方法脚本、`build_dist.py` + `--check` 367 文件 `file_count=366` `source_commit=efcca75…`）；锚点提示 316→337（+21：3 I-AS-OF + 16 I-EXAMPLE + 2 I-EXAMPLE）溯源一致。以上为复核方在基线 `efcca75` 的实测值（glossary 位置数在批次 0224 后为 1216，见下方维护期实测条）。
  - L1-G 提交卫生：`git show --numstat efcca75` 6 文件 +45/−8；无 Hook-Bypass trailer；无 tag；`main`/`origin/main`/`origin/p1-1` 仍 `d82247c`；工作区干净；`--no-verify` 与 `--write` 次数属命令行行为不可从 git 对象直证，证据边界如实注明。
- **D1 偏差如实登记（实质收敛依据）**：复核产物 §8 记录 round95-exec-report.md 两处加总笔误——§3 第 95 行与 §5 第 144 行 knowledge/glossary-usage.json 记 +23/−1，实际 +22/−1；§5 第 144 行 TODO.md 记 +3/−1，实际 +2/−1。总量 +45/−8 与六文件内容、语义均无误；历史执行报告不改写，在 0225 中如实登记。
- **PM 单据笔误更正登记**：TODO.md T-246 说明列末句「见 r95 复核产物」为第九十五轮执行单文本笔误（该轮无复核产物；本次 L1 复核产物为 r97-t246-l1-review.md）。本批仅将「见 r95 复核产物」替换为「见 r97 复核产物（L1 复核实质收敛：r97-t246-l1-review.md）」，T-246 行状态/列结构/其余文字不动；T-246 保持 `done`，不新开/关闭其他 TODO。
- **口径声明**：本批不落 basis（未触钉扎面）；不宣称 M6 closed、不宣称 C1 达标（阈值归 T-050）；T-246 已 `done` 保持；不修改批次 0223 历史条目。
- **门禁 5 条（追加本条与 TODO 更正后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（367 个跟踪文件，D 26/O 30/P 140/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。
- **维护期检查器（追加本条与 TODO 更正后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（139 md、17 规则、12 来源、24 基线锚；0 错、6 警、341 提示：基线 337 + 本条新增 4 条 I-AS-OF，D1 条引述历史报告行号 3 处、L1-A 条 checker.py 冻结文件引用 1 处）；`check_glossary_usage.py`（106 术语、1220 使用位置、27 零使用警告均为既有，默认 rc=0；批次 0224 后基线 1216 位置，本条新文本引入 T-C-010 四处新位置（CHANGELOG.md:1320/1321/1330/1332），检出 rc=1 按允许面 `--write` 同批回写 knowledge/glossary-usage.json，末次复检 rc=0，GLOSSARY.md 第 4 节生成块无变化）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（r93 与 r97 两产物及各自侧车转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`TODO.md`（T-246 说明列指针替换一行）、`knowledge/glossary-usage.json`（`--write` 产物，仅新增 T-C-010 位置条目）。
- **关联**：第九十八轮执行单 round98-r97-review-transcript.md（复核级别 L3）、复核产物 r97-t246-l1-review.md（实质收敛）、批次 0223（被复核对象）、T-246（done）、T-050（open，阈值裁定属人类责任方）、执行报告 round98-exec-report.md。

## 批次 0226 — 2026-12-14（第九十九轮：M6 出口 3 同步落地——A 类 6 术语 JSONL 独立条目 + GLOSSARY provenance_note + 来源映射补齐 + ADR-0039）

- **性质**：L1 落地改动（复核级别 **L1**：改动立法层支撑文件 GLOSSARY.md、SOURCE_LEDGER.md、knowledge/anchored-entries.jsonl，并新增治理决策 ADR-0039；按 AGENTS 9.6 两条腿，本批为执行腿，**复核状态为「待 L1 非同源复核」**，提交后另派非同源 L1 复核；本批不自写 basis、不写「已复核」）。
- **依据与裁定**：人类裁定 2026-12-14 批准 ADR-0039 随本批落地（状态 `accepted`，裁定行逐字「2026-12-14 人类责任方：批准0039」）；ROADMAP M6 出口 3（A 类与 JSONL 同步检查 0 错误，T-028/T-029/T-092 合并为一次执行）；TODO T-028/T-029/T-090/T-092；第九十九轮执行单 round99-m6-exit3-anchored-entries.md（含末尾裁定附录）；停点 S4 人类裁定 2026-12-15（选项 A，扩允许面修 schema，见「停点 S4 与人类裁定」条）。基线 `d205037`（批次 0225），开工实测 HEAD 一致、`git status --porcelain` 空，停点 S1 未触发；执行中触发停点 S4，裁定后继续。
- **ADR-0039（新建）**：`adr/0039-anchored-core-terms-sync.md`，Nygard 形态（背景/决定/考虑过的替代方案/结果），`accepted`，日期 2026-12-14，决策者人类责任方，服务 C1/C6，grounding_refs 无，affected_files 逐一列出本批 9 路径（第 9 条 schema 依 2026-12-15 裁定补入）；另设「裁定补记（2026-12-15，停点 S4 处置）」节登记裁定与钉扎核实；12 项合格性评审清单逐项自查见执行报告 V1。理由只登记于 ADR，本条不复述。
- **JSONL**：`knowledge/anchored-entries.jsonl` 10→16 行，末尾按固定顺序追加 HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord 6 条独立条目；原 10 行逐字节不变（`git diff` 仅 +6 行）；键序 term/definition/relations/provenance_note/evidence、紧凑序列化、不 ASCII 转义中文、`page` 全 null、`evidence[].source_id` 全为 active 来源（ProjectCO-2024、ISO21502-2020、PRINCE2-2023）；文件结尾单个换行、无空行、无 BOM。
- **GLOSSARY**：6 处 `anchored_entry` 指针清理（第 118/125/132/139/146/153 行，去掉「待补充」括注，指针值不变）；A 类 16 条（T-A-001–T-A-016）各在 grounding_ref 行后新增一行 `provenance_note`，与 JSONL 同术语值逐字一致（S5 验证 16/16）；术语名、定义、grounding_ref、first_used_in、status 零改动；第 4 节生成块仅经 `--write` 回写（本批最终状态：共三次 `--write`，生成块净变 9 行 +9/−9，无手改）。
- **SOURCE_LEDGER**：仅第 49/50/83/84 行 4 个字段行——ISO21502-2020 块 `claim_mapping` 补 Contract、`compilation_landing` 追加 `knowledge:Contract`；PRINCE2-2023 块 `claim_mapping` 补 ProjectCharter、TailoringRecord，`compilation_landing` 追加 `knowledge:ProjectCharter`；`knowledge:TailoringRecord`。GB-T-37507-2025、ProjectCO-2024 及其余来源块、allowed_uses、核验状态零改动。
- **TODO**：仅 T-028（第 155 行）、T-029（第 156 行）、T-090（第 165 行）、T-092（第 167 行）四行状态回写 `done`（2026-12-14，批次 0226，附证据说明）；描述列、编号、里程碑、性质、治理路径、前置依赖与行序逐字未动；未新增行（最大号仍 T-248）；改前原文逐字存于执行报告。
- **retrieve_knowledge.py**：仅第 7 行 docstring「本体条目（10 行）」→「本体条目（16 行）」；实测 `python3 scripts/retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0；该脚本不在两 pins 钉扎面内。
- **同步检查 S1–S5（T-090 执行记录）**：按 scripts/check_glossary_sync.md 执行（一次性脚本不提交、不入库），`check_id=GLOSSARY_SYNC`、`executed_at=2026-12-15T18:38:45+08:00`、`overall=pass`、0 错误。S1 16/16 指向存在、反向 0 额外未登记；S2 16/16 逐字相等；S3 pass——实测逐字一致 8 条（新增 6 条 + Accountable、Responsible）+ 文本差异语义一致 8 条（Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Subject），无真实语义不一致，未为此改任何既有定义；S4 16/16 grounding_ref 来源均见于 JSONL evidence；S5 16/16 两侧 provenance_note 非空且逐字一致。**偏差登记**：执行单 §7/§8.4 预期「6 逐字一致 + 10 语义差异」，实测为 8+8（Accountable、Responsible 两条既有定义去反引号后本就逐字一致），按实测记录。完整 JSON 见执行报告 round99-exec-report.md 附录。
- **TODO 回写口径**：T-028/T-029/T-090/T-092 `done`；T-091/T-093 仍 `open`（B 类术语不在本批范围）；T-050 `open`（阈值裁定属人类责任方）。
- **停点 S4 与人类裁定（2026-12-15）**：原 8 路径改动完成后门禁 `check_no_raw_material.py` rc=1，报 10 个 RM-SCHEMA 错误——新 6 条 JSONL 条目的 `relations` 键 `subclass_of`、`delegated_to`、`anchors`、`requires`、`records`、`forbids` 不在准入 schema `contracts/schema/knowledge-entry.schema.json` 的 `relations` 白名单（`additionalProperties: false`）内；schema 不在执行单 §0 原 8 路径允许面内，按 §9/§11 停点 S4 上报（门禁错误原文与冲突定位存执行报告）。人类裁定（2026-12-15，选项 A）：将 schema 纳入本批允许面、白名单扩入上述六键，治理依据并入 ADR-0039「裁定补记」节，不另立 ADR，复核级别仍 L1，提交由 8 路径扩为 9 路径；执行单以末尾追加裁定附录修订，原文不改。2026-12-14 裁定行「2026-12-14 人类责任方：批准0039」逐字保持不变。
- **schema（依裁定新增允许面）**：`contracts/schema/knowledge-entry.schema.json` 仅在 `relations` 白名单按字母序追加 `anchors`、`delegated_to`、`forbids`、`records`、`requires`、`subclass_of` 六键（各 3 行，均 `"$ref": "#/$defs/relation_value"`），diff +18/−0，其余零改动；该 schema 不在 `scripts/spec-pins.json` 3 区段与 `scripts/checker-pins.json` 12 对象内，不触 pins；修后 `check_no_raw_material.py` 复跑 rc=0。
- **门禁 5 条（追加本条与全部改动后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条与全部改动后实测，全 rc=0）**：`check_state.py`（发布点一致，开发态 HEAD 领先警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、353 提示——8 警 = 基线 6 警 + ISO21502-2020 / PRINCE2-2023 两来源块指纹漂移 2 警（执行单预期内）；基线 341 提示，+12 提示均为 I-AS-OF：本条 TODO 回写项引述 TODO 四行行号 4 处、retrieve_knowledge.py docstring 行号 2 处、check_glossary_sync.md 笔误观察行号 1 处，adr/0039 引述 retrieve_knowledge.py docstring 行号 3 处、SOURCE_LEDGER.md 字段行号 2 处）；`check_glossary_usage.py`（106 术语、1254 使用位置、27 零使用警告；基线 1220 位置/27 警告，ADR-0039 与本条新文本引入新位置，检出 rc=1 按允许面 `--write` 同批回写 knowledge/glossary-usage.json，末次复检 rc=0）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367）。
- **口径声明**：不宣称 M6 closed（出口 1/2/5 等未达成）、不宣称 C1 达标（阈值归 T-050）；本批复核状态「待 L1 非同源复核」，未复核前不据本批宣称出口 3 生效；scripts/check_glossary_sync.md 第 48 行既有「T-102」笔误本轮未改，仅在执行报告登记为观察项；不修改历史 CHANGELOG 条目与历史执行报告。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer、未 push；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`；`dist/` 为 gitignore 重建产物，不入库（提交后重建 + `--check` 复核 rc=0，source_commit=本提交）。
- **numstat**：`git show --numstat` 实测 9 文件 +322/−24：adr/0039-anchored-core-terms-sync.md +66/−0（新建）、knowledge/anchored-entries.jsonl +6/−0、GLOSSARY.md +31/−15、SOURCE_LEDGER.md +4/−4、TODO.md +4/−4、scripts/retrieve_knowledge.py +1/−1、contracts/schema/knowledge-entry.schema.json +18/−0、CHANGELOG.md +22/−0、knowledge/glossary-usage.json +170/−0；与 ADR-0039 affected_files 9 路径恰好相等。
- **涉及文件**：`adr/0039-anchored-core-terms-sync.md`（新建）、`knowledge/anchored-entries.jsonl`（追加 6 行）、`GLOSSARY.md`（6 指针清理 + 16 条 provenance_note + 第 4 节生成块 `--write`）、`SOURCE_LEDGER.md`（4 字段行）、`TODO.md`（4 行状态回写）、`scripts/retrieve_knowledge.py`（第 7 行）、`contracts/schema/knowledge-entry.schema.json`（`relations` 白名单 +6 键，依 2026-12-15 裁定）、`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（`--write` 产物）。
- **关联**：第九十九轮执行单 round99-m6-exit3-anchored-entries.md（复核级别 L1，末尾裁定附录）、2026-12-15 停点 S4 人类裁定（选项 A）、ADR-0039（accepted，含裁定补记）、T-028/T-029/T-090/T-092（done，待 L1 非同源复核）、T-091/T-093/T-050（open，不动）、ROADMAP M6 出口 3、批次 0225（基线）、执行报告 round99-exec-report.md。

## 批次 0227 — 2026-12-15（第九十九轮 L1 复核结论转录：批次 0226 实质收敛 + F1 登记，第一百轮）

- **性质**：第九十九轮 L1 复核结论六要素转录 + 偏差登记（本批复核级别 L3：判定语义零改动，仅 CHANGELOG 与 `--write` 产物，不落 `basis`——批次 0226 L1-E 实测不触钉扎面）。批次 0226 复核状态由「待 L1 非同源复核」更新为「已复核：实质收敛（F1 偏差已登记，未阻塞）」。
- **依据**：第一百轮执行单 round100-r99-review-transcript.md；复核产物 r99-batch0226-l1-review.md，PM 已核验六要素齐全、侧车哈希一致、`区段：` 全文计数 = 1、`结论：实质收敛` 行；执行方转录前实测 `sha256sum` 侧车值一致、`sha256sum -c`「成功」、复核产物第 3/5/11/13 行与六要素逐字比对一致（6/6）。复核基线 `6f531a4`（批次 0226）；开工实测 HEAD `6f531a4`、`git status --porcelain` 空，S1/S2 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话（未参与批次 0226 实现、人类裁定处置与本单编写），只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r99-batch0226-l1-review.md
  - sha256：侧车 r99-batch0226-l1-review.md.sha256 = dcf5a750803319b4dc1c9acead73204a9799a56dd33d9b0c7d489b91c7267b51，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：6f531a4
  - 区段：adr/0039-anchored-core-terms-sync.md, knowledge/anchored-entries.jsonl, GLOSSARY.md, SOURCE_LEDGER.md, contracts/schema/knowledge-entry.schema.json@6f531a4
  - 结论：实质收敛
- **复核摘要（L1-A–L1-G 全过 + F1）**：
  - L1-A 同步检查独立复跑：复核方自写一次性脚本（不引用执行报告 JSON）对 GLOSSARY A 类 T-A-001–016 与 JSONL 16 行执行 S1–S5：S1 16/16 指向存在且反向 0 额外；S2 16/16；S3 pass——逐字一致 8 条（新增 6 + Accountable、Responsible）+ 文本差异语义一致 8 条（Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Subject），无真冲突；S4 16/16；S5 16/16；`overall=pass`、0 错误，与执行报告一致；「预期 6 逐字 + 10 差异 vs 实测 8+8」偏差登记合理。
  - L1-B JSONL/GLOSSARY 审计：JSONL 16 行合法；原 10 行 6748 字节逐字节为新文件前缀（diff +6/−0）；键序/紧凑格式/无 BOM/无 CRLF/无 `\uXXXX`/单个换行均合规；16 条 `evidence[].page` 全 null、所引来源（ISO21502-2020、PRINCE2-2023、ProjectCO-2024、ThingFO-2021）均 active；6 新增条定义去反引号后与 GLOSSARY 逐字相等（6/6）；GLOSSARY 16 条定义与基线逐字相同；16 条 `provenance_note` 两侧逐字一致（16/16）；6 处指针清理精确；GLOSSARY diff 构成 +31/−15 = +16 provenance_note +6 指针 +9 生成块／−6 指针 −9 生成块；在 `/tmp` 副本重跑 `check_glossary_usage.py --write` 与提交版 GLOSSARY.md、glossary-usage.json 逐字节零差异（无手改）；`glossary-usage.json` diff +170/−0。
  - L1-C 来源/台账/契约审计：SOURCE_LEDGER diff 仅第 49/50/83/84 行 4 字段行，其余来源块/allowed_uses/核验状态零改动；TODO 仅第 155/156/165/167 行（T-028/T-029/T-090/T-092）状态列改 `done`、描述逐字未动、无新增行、最大号仍 T-248、T-091/T-093/T-050 未动；schema +18/−0 仅 `relations` 白名单按字母序插 `anchors`、`delegated_to`、`forbids`、`records`、`requires`、`subclass_of` 六键（均 `"$ref": "#/$defs/relation_value"`）；`retrieve_knowledge.py` 仅第 7 行 docstring +1/−1；`check_ledger_landings.py` rc=0（13 条目、12 active、0 错、1 警 SPRINGER 既有）、`check_ledger_invariant.py` rc=0、`check_no_raw_material.py` rc=0（368 文件，D 26/O 30/P 141/C 171，0 错）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0（36/54=0.6667，不宣称 C1 达标）。
  - L1-D ADR-0039 合格性：强制字段齐全、`accepted`、裁定行逐字「2026-12-14 人类责任方：批准0039」经 2026-12-15 补记后未改；含裁定补记节；`affected_files` 9 路径与 `git show --numstat 6f531a4` 的 9 路径集合恰相等；12 项清单逐项合格；CHANGELOG 0226 明标待复核、未写正向已复核、未宣称 M6 closed/出口 3 生效。次要注意：`affected_files` 第 9 条行文列六键顺序非字母序，schema 实际插入字母序，无实质影响。
  - L1-E 钉扎面：`checker-pins.json` 与 `spec-pins.json` 均不含本批 9 路径任何对象（两文件 diff 为空）；`check_checker_pins.py` rc=0（12 登记 + 25 未钉扎，问题 0）、`check_spec_pins.py` rc=0（区段 3、已登记 3、问题 0）；不触钉扎面、不落 `basis`。`scripts/check_glossary_sync.md` 未被本批修改，其第 48 行「T-102」笔误仍在，仅登记于执行报告 §7。
  - L1-F 门禁与维护期（复核方在 `/tmp/r99-git` 副本全量实跑，全 rc=0）：`test_pm_runtime.py` 通过 168/失败 0；`check_no_raw_material.py` 368 文件 0 错；`check_checker_pins.py` 12+25 问题 0；`check_spec_pins.py` 3/3 问题 0；`check_ledger_invariant.py` 键集合相等；`check_state.py` 发布点一致（HEAD 领先 `v0.9.0` 20 提交属预期警告）；`check_anchors.py` 140 md/17 规则/12 来源/24 基线锚、0 错 8 警 353 提示；`check_glossary_usage.py` 106 术语/1254 位置/0 错/27 警告；`check_three_table.py` A.2 指纹无漂移；`check_coverage_gate.py` 41/43/48/69 问题 0；`test_coverage_gate.py` 4/4 阻断；`check_ledger_landings.py` 13/12/0 错/1 警；`check_method_registry.py` 17/17 PASS、`check_method_p6.py` 27/27 PASS、`test_method_consistency.py` 5/5、`test_method_p6.py` 4/4；`checker.py --quiet` 69/69、17/17 与 5 扫描（aggregation 偏离 0、missing-key 43/43、null 80/80、nested 53/53、enum 5/5）；`build_dist.py` + `--check` 368 文件（`file_count=367`、`source_commit=6f531a4…`）逐字节一致、`dist/` 不入库。锚点增量溯源：基线 `d205037` 341 提示/6 警 → `6f531a4` 353 提示/8 警（+12 提示、+2 警），+12 提示全为 I-AS-OF（CHANGELOG 0226 引 TODO 行号/retrieve 第 7 行/check_glossary_sync 第 48 行观察项；adr/0039 引 retrieve 第 7 行与 SOURCE_LEDGER 第 49/83 行），+2 警均为 `[W-FINGERPRINT-DRIFT]`（source:ISO21502-2020、source:PRINCE2-2023，执行单预期内），无未解释增量。
  - L1-G 提交卫生：`git show --numstat 6f531a4` 9 文件 +322/−24（CHANGELOG 22/0、GLOSSARY 31/15、SOURCE_LEDGER 4/4、TODO 4/4、adr/0039 66/0、schema 18/0、JSONL 6/0、glossary-usage 170/0、retrieve_knowledge.py 1/1）；提交信息以「批次 0226：」开头；无 Hook-Bypass trailer；无 tag；`main`=`d82247c`；工作区干净；父提交 `d205037` 未重写。证据边界：`--no-verify`、`--write` 历史调用次数、同步检查 `executed_at` 无法从 git 对象直证（终态经副本重跑一致），如实注明。
- **F1 偏差登记（实质收敛依据）**：复核产物 §4/§8 记录 ADR-0039「裁定补记」未记录停点 S4 未采纳的选项 B（改 JSONL `relations` 键）与选项 C（回滚本批）及其拒绝理由，未满足复核单 L1-D 判据；该内容完整存于执行报告 §8，裁定本身（选项 A）与落盘改动均正确，属孤立治理文档记录遗漏、未造成语义/数据契约冲突或越界改动，故判 `实质收敛`；复核建议后续在 ADR-0039 裁定补记补录。**处置（2026-12-15 人类责任方裁定，选项 1）**：本批仅如实登记 F1，不修改 ADR-0039，不重开复核，ADR 补记补录留待后续；不修改批次 0226 历史条目。
- **口径声明**：本批不落 `basis`（批次 0226 未触钉扎面）；批次 0226 完成 L1 非同源复核闭环（`实质收敛`，F1 已登记未阻塞）；M6 出口 3 的同步检查 0 错误（S1–S5 pass、overall=pass）与 T-028/T-029/T-090/T-092 合并执行/回写已具备执行与复核证据，但**不宣称 M6 整体 closed**（其余出口未达成）、**不宣称 C1 达标**（阈值归 T-050）；不修改任何复核产物与侧车。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条与必要 `--write` 回写后实测，全 rc=0）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 v0.9.0 20 提交（提交前实测，本批提交后为 21）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、358 提示——8 警与基线 `6f531a4` 相同（含 ISO21502-2020/PRINCE2-2023 两来源块指纹漂移既有 2 警）；基线 353 提示，+5 提示均为 I-AS-OF：本条 L1-C 项引 retrieve_knowledge.py docstring 行号 1 处、L1-E 项引 check_glossary_sync.md 笔误观察行号 1 处、L1-F 项引 retrieve docstring 行号 2 处与 check_glossary_sync 观察行号 1 处，无未解释增量）；`check_glossary_usage.py`（106 术语、1256 使用位置、27 零使用警告；基线 1254 位置/27 警告，本条引入 T-A-001 新位置 2 处（CHANGELOG.md:1369 L1-A 项与本维护期条自指，term_id），检出 rc=1 按允许面 `--write` 同批回写 knowledge/glossary-usage.json（+10/−0），末次复检 rc=0，GLOSSARY.md 第 4 节生成块无变化）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 14 个文件转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（`--write` 产物，如有变化）、`GLOSSARY.md`（仅第 4 节生成块，如 `--write` 导致变化）。
- **关联**：第一百轮执行单 round100-r99-review-transcript.md（复核级别 L3）、复核产物 r99-batch0226-l1-review.md（实质收敛）、批次 0226（被复核对象）、ADR-0039（F1 仅登记不改）、T-028/T-029/T-090/T-092（done）、M6 出口 3、2026-12-15 人类责任方 F1 处置裁定（选项 1）、执行报告 round100-exec-report.md。

## 批次 0228 — 2026-12-15（F1 补录：ADR-0039 裁定补记补录未采纳选项 B/C 及理由，第一百零二轮）

- **性质**：F1 补录（L1：非同源复核待发）——批次 0226 L1 复核 F1 偏差处置落实：在 ADR-0039「裁定补记（2026-12-15，停点 S4 处置）」节末尾补录 2026-12-15 选项 A 裁定未采纳的替代选项 B/C 及拒绝理由。属事实记录补充，不改变 2026-12-14「批准0039」与 2026-12-15 选项 A 两项裁定，不改批次 0226 的决策内容与 9 路径改动面；本批改动记录在本条，ADR `affected_files`（记录批次 0226 改动面）零改动。
- **依据**：2026-12-15 人类责任方选定第 102 轮 A「F1 补录 ADR 并复核」授权补录（此前 2026-12-15 裁定 F1 先仅登记，见批次 0227）；复核产物 r99-batch0226-l1-review.md F1 建议（§4/§8：ADR 裁定补记缺未采纳选项 B/C 及理由，建议后续补录）；事实底稿 round99-exec-report.md §8「未采纳的替代选项」（补录文本事实逐项取自该底稿，不新造理由）；第一百零二轮执行单 round102-f1-adr0039-supplement.md。开工实测 HEAD `9b55bd8`（批次 0227）、`git status --porcelain` 空，S1 未触发；§8 底稿与复核产物/ADR 记述无冲突，S2 未触发。
- **变更明细**：`adr/0039-anchored-core-terms-sync.md` +1/−0——仅「裁定补记」节末尾（「钉扎核实与实测」条之后、「钉扎面与复核要求」节之前）追加「未采纳的替代选项」1 条：底稿出处 round99-exec-report.md §8；选项 B（改 JSONL `relations` 键）——`subclass_of` 等无白名单等价键（`specialized_by` 方向相反、`instance_of` 语义不符），必然偏离执行单 §2 固定语义，构成重大偏离；选项 C（回滚本批）——放弃已完成的落地，待执行单修订后重开；均未被裁定采纳。ADR 既有文字（文首裁定行、2026-12-15 选项 A 裁定条、`affected_files` 9 路径、决定/考虑过的替代方案/需要跟进的事项/钉扎面与复核要求）逐字零改动，状态仍 `accepted`。CHANGELOG 本条 +12/−0（含本行，实测以 numstat 为准）；`knowledge/glossary-usage.json` 变化据实记录于下方维护期条。
- **口径声明**：本批修改 accepted 治理立法层 ADR，复核级别 **L1，非同源复核待发**（复核单与执行单同号 102 另出）；F1 补录完成但**未经复核不得宣称 F1 已关闭/复核已通过**；不宣称 M6 整体 closed（其余出口未达成）、不宣称 C1 达标（阈值归 T-050）；不修改批次 0226/0227 历史条目与复核产物/侧车（review-artifacts 全部 14 个文件转录前后 sha256 核对一致）；不落 `basis`（批次 0226 L1-E 实测本 ADR 不触钉扎面，本批仅文档补录）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条后实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 21 个提交（提交前实测，本批提交后为 22）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、358 提示——与基线 `9b55bd8` 实测完全一致、零增量，本批新增文本未引入新「文件:行号」引用，8 警含 ISO21502-2020/PRINCE2-2023 两来源块指纹漂移既有 2 警）；`check_glossary_usage.py`（106 术语、1256 使用位置、27 零使用警告；与基线完全一致、rc=0，本条未引入新术语使用位置，无需 `--write` 回写，`knowledge/glossary-usage.json` 与 GLOSSARY.md 零改动）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。
- **涉及文件**：`adr/0039-anchored-core-terms-sync.md`（裁定补记节 +1 条）、`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（`--write` 产物，如有变化）、`GLOSSARY.md`（仅第 4 节生成块，如 `--write` 导致变化）。
- **关联**：第一百零二轮执行单 round102-f1-adr0039-supplement.md；复核产物 r99-batch0226-l1-review.md（F1，实质收敛）；round99-exec-report.md §8（事实底稿）；批次 0226（被补录裁定的批次）、批次 0227（F1 登记与人类裁定选项 1）；ADR-0039；2026-12-15 人类责任方第 102 轮 A 授权；执行报告 round102-exec-report.md。

## 批次 0229 — 2026-12-15（第一百零二轮 L1 复核结论转录：批次 0228 通过，F1 闭环，第一百零三轮）

- **性质**：第一百零二轮 L1 复核结论六要素转录 + F1 闭环登记（本批复核级别 L3：判定语义零改动，不落 `basis`）。批次 0228 复核状态由「待 L1 非同源复核」更新为「已复核：通过（0 阻塞、0 非阻塞偏差）」；r99 复核遗留的唯一 F1（ADR-0039 补记缺未采纳 B/C 及理由）经批次 0228 补录并复核通过，**F1 关闭**。
- **依据**：第一百零三轮执行单 round103-r102-review-transcript.md；复核产物 r102-batch0228-l1-review.md，PM 已核验六要素齐全、侧车哈希一致、`区段：` 全文计数 = 1、`结论：通过` 行；执行方转录前实测 `sha256sum` 侧车值一致、`sha256sum -c`「成功」、复核产物第 3/5/9/11/13 行与六要素逐字比对一致（6/6，sha256 行按 0227 先例以侧车实测值写入）。复核基线 `c4d7e48`（批次 0228）；开工实测 HEAD `c4d7e48`、`git status --porcelain` 空，S1/S2 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话，未参与批次 0226/0227/0228 的实现、F1 事实对账与执行单编写，只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r102-batch0228-l1-review.md
  - sha256：侧车 r102-batch0228-l1-review.md.sha256 = e1f88696bdd86f6cabf7e5f0c618794c60c775226a5550bf0b1fde29f14b975f，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：c4d7e48
  - 区段：adr/0039-anchored-core-terms-sync.md, CHANGELOG.md@c4d7e48
  - 结论：通过
- **复核摘要（L1-A–L1-E 全过，0 偏差）**：
  - L1-A ADR 补录对账：`git diff 9b55bd8 c4d7e48 --numstat -- adr/0039-anchored-core-terms-sync.md` = `1 0`（仅 +1/−0）；`diff <(sed '61d' 新ADR) 基线ADR` 为空证明既有 66 行逐字零改动（含状态 `accepted`、第 5 行裁定行「2026-12-14 人类责任方：批准0039」、第 55–60 行既有 4 条补记与选项 A 裁定条、`affected_files` 9 条、决定/替代方案/跟进/钉扎各节）；新增第 61 行补录全文与 round99-exec-report.md §8 第 129 行逐项一致（选项 B/C 名称、拒绝理由、均未被裁定采纳，仅补反引号，无新造）；`affected_files` 仍 9 路径且与 `git show --numstat 6f531a4` 9 路径集合恰相等；ADR 12 项清单全合格。
  - L1-B CHANGELOG 与改动面：全批 2 文件 +13/−0（CHANGELOG 12/0、ADR 1/0）；`CHANGELOG.md` diff 仅文末追加 12 行 0 删除，历史条目零改动；批次 0228 结构完整、边界口径正确（未正向宣称已复核/F1 已关闭/M6 closed/C1 达标）；禁改面 diff 为空；review-artifacts 原 14 文件全部 `sha256sum -c` 成功，r99 产物 `dcf5a750…c7267b51` 未变。
  - L1-C 钉扎面/门禁/维护期：pins 两文件 diff 0 行、不覆盖本批对象、不落 basis；复核方在 `/tmp/r102-git` 检出 `c4d7e48` 实跑门禁 5 条与维护期全套、checker 5 扫描、build_dist 全 rc=0，数值与执行报告/CHANGELOG 0228 一致（anchors 0 错 8 警 358 提示，唯一文本差异为既有 I-AS-OF（adr/0039-anchored-core-terms-sync.md）随第 61 行插入行号由 64 顺移为 65，属行号平移非新增提示；glossary-usage 106/1256/27 与基线一致；build_dist file_count=367、source_commit=`c4d7e48…`、dist 不入库）。
  - L1-D 提交卫生：单提交、父 `9b55bd8` 未重写、无 tag、`main`=`origin/main`=`origin/p1-1`=`d82247c` 未 push、工作区干净、无 Hook-Bypass trailer；`--no-verify` 不可从 git 对象直证，如实注明。
  - L1-E 边界口径：仅事实补录，未改既有裁定/`affected_files`/批次 0226 9 路径面；未改 TODO、未改批次 0226/0227 历史条目、未改 scripts/check_glossary_sync.md 第 48 行笔误；`knowledge/glossary-usage.json` 与 GLOSSARY.md 本批零改动。
  - 判定：无阻塞或非阻塞偏差，结论 **通过**；F1 补录已获非同源复核确认。
- **口径声明**：本批不落 `basis`（批次 0228 未触钉扎面）；批次 0228 完成 L1 非同源复核闭环（`通过`，0 偏差）；**F1 关闭**（批次 0226 实质收敛 + 批次 0228 通过，关闭依据为 r102 复核结论「通过」）；仍**不宣称 M6 整体 closed**、**不宣称 C1 达标**（阈值归 T-050）；不修改任何复核产物与侧车；不修改 ADR-0039（F1 已闭环，无待补事项）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条后实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 22 个提交（提交前实测，本批提交后为 23）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、363 提示——8 警与基线 `c4d7e48` 相同（含 ISO21502-2020/PRINCE2-2023 两来源块指纹漂移既有 2 警）；基线 358 提示，+5 提示均为 I-AS-OF，全部来自执行单 §1.3 要求转录的复核摘要中的冻结证据行号描述：L1-A 项引 ADR 裁定行/补录行与事实底稿行号共 3 处、L1-C 项引 ADR 补录行号 1 处、L1-E 项引 check_glossary_sync.md 笔误观察行号 1 处，无未解释增量）；`check_glossary_usage.py`（106 术语、1256 使用位置、27 零使用警告；与基线完全一致、rc=0，本条未引入新术语使用位置，无需 `--write` 回写，`knowledge/glossary-usage.json` 与 GLOSSARY.md 零改动）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 16 个文件转录前后 sha256 核对一致）。
- **涉及文件**：`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（`--write` 产物，如有变化）、`GLOSSARY.md`（仅第 4 节生成块，如 `--write` 导致变化）。
- **关联**：第一百零三轮执行单 round103-r102-review-transcript.md（复核级别 L3）、复核产物 r102-batch0228-l1-review.md（通过）、批次 0228（被复核对象）、r99 复核产物（F1 来源，实质收敛）、ADR-0039、T-028/T-029/T-090/T-092（done）、M6 出口 3、2026-12-15 人类责任方第 102 轮 A 授权、执行报告 round103-exec-report.md。

## 批次 0230 — 2026-12-15（TODO 表格卫生修复 + 文档债务只读盘点，第一百零四轮；L3 免复核）

- **性质**：TODO 表格格式修复（L3 免复核：不改任何工作项文本语义、不改任何状态取值、不改编号与行序）+ 文档债务只读盘点（盘点结论仅入执行报告，不在仓库改任何文档债务条目状态）。不触钉扎面、不改立法层与检查器，不落 `basis`。
- **依据**：2026-12-15 人类责任方选定第 104 轮「TODO 卫生与欠账盘点」；第一百零四轮执行单 round104-todo-hygiene-inventory.md；`TODO.md` 状态取值规定与表头；round101-roadmap-gaps.md §1 观察项（口径经本轮开工实测修正）。开工实测 HEAD=`4240df6`（批次 0229）、`git status --porcelain` 空，S1 未触发。
- **变更明细**：`TODO.md` 6 行最小字符修复（+6/−6，总行数 242 与数据行 193 不变）：4 处单元格内未转义管道改 `\|`（T-196/T-197/T-200 的 `git show … | cmp` 命令证据各 1 处、T-157 的键约束正则 `^CFG-(0[1-9]|1[0-5])$` 1 处），修复前该 4 行 GFM 感知列数为 8（真实列错位），修复后全部 193 数据行均为 7 列；2 处状态词补反引号（T-244 `done`、T-245 `open`），修复后状态列全部以反引号状态词开头（T-179 特殊项照旧）。字符级 diff 仅 4 个反斜杠插入与两行各 2 个反引号插入，其余字节不动；T-编号集合、顺序、每项状态取值相对基线 `4240df6` 完全不变。**口径更正**：第一百零一轮报告曾把 T-236/T-237 列为格式异常，开工实测其单元格内管道已写成 `\|`、GFM 列数=7、渲染合法，仅朴素 `split('|')` 误计列数；本批对这两行零改动（改了会动命令原文证据），如确需加强机械统计，今后在 PM/检查器中改用 GFM 感知解析。状态取值不变：T-196/T-197/T-200/T-157 仍 `done`，T-244 `done`，T-245 `open`，T-236/T-237 `open`。CHANGELOG 本条 +12/−0；`knowledge/glossary-usage.json` +10/−0、`GLOSSARY.md` 第 4 节生成块 1/1（均仅 `--write` 产物，见维护期实测）。
- **文档债务只读盘点（逐条取证命令与输出摘要见执行报告 §盘点；未改任何条目状态或描述）**：T-191 已自然消解——entries 实现已落（`9e9b248`，批次 0134），GLOSSARY 按条钉扎区段随 ADR-0029（批次 0169 接受、0170 落地，spec 区段 21→3）移出钉扎面，entries 机制保留备用，所待复核对象已不存在，建议后续批经人类确认后关闭；T-192 仍是待办——缺 CFG-16 的配置 `pm_config --check` 实测 rc=0，而 schema 声明缺失应 cannot_evaluate（3），口径不一致仍在，须另批＋非同源复核；T-193 已不可复现——未知模板 rogue.md 最小复现实测 rc=2「模板未注册」，两档来源分界已随批次 0135（`0ba2014`）落地，建议后续批经人类确认后关闭；T-194 仍是待办——T-F-016..021 六条语义复核欠账未消解（ADR-0029 明写语义一致性无机械检查），钉扎面缩减后的复核范围待人类裁定，属文档类复核批次；T-195 待人类裁定——词条名集合与 `config_codes.CORE_RISK_CATEGORIES` 本轮手工实测双向相等（零差异），但机械比对仍缺，是否加仍待裁定，若加须另批＋负例＋摘除自证＋非同源复核；T-198 仍是待办——CHECKER_INPUT_SCHEMA 对 RULINGS 迁移影响段的行号引用仍错位（现状段与迁移影响段混淆），该文件已不在 spec-pins 三区段内、改字节不再作废在册 basis，是否仍需重新复核待人类裁定；T-235 仍是待办——checker-pins 仅登记 `.githooks/pre-commit`，commit-msg/pre-push 仍在钉扎面外，纳入须另开执行批＋非同源复核。顺带只读核对：T-199 已关闭（批次 0144），但 `check_clause_basis.py` 实测 rc=1、缺陷 1 项（D6-5-MILESTONES 条款正文字节漂移，需 `--write` 并留复核痕迹），属基线既有漂移、与本批改动无关，只读上报不修；该检查器不在门禁 5 条内，不阻塞本批提交。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条后实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 23 个提交（提交前实测，本批提交后为 24）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、363 提示——与基线 `4240df6` 实测输出逐行 diff 为空、零增量：本批 TODO 修复仅单元格内转义与反引号、不改锚点文本引用，本条新增文本未引入新「文件:行号」引用）；`check_glossary_usage.py`（106 术语、1258 使用位置、27 零使用警告，末次 rc=0；相对基线 1256 增 2 位置：本条盘点 bullet 与维护期 bullet 对 T-F-016 的 term_id 引用各占一行，按允许面经 `--write` 回写 `knowledge/glossary-usage.json`（+10/−0，仅新增该两位置）、GLOSSARY.md 第 4 节生成块 T-F-016 行补 CHANGELOG.md 引用（1/1，仅经 `--write`，无手改）；回写后复检 rc=0 且计数稳定）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（缺口台账结构完整、无到期未裁定条目）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 16 个文件修复前后 sha256 核对一致，r102/r99 侧车 `sha256sum -c` 成功）。仍不宣称 M6 整体 closed、不宣称 C1 达标（阈值归 T-050）；本批不声称复核。
- **涉及文件**：`TODO.md`（6 行最小字符修复）、`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（+10/−0，`--write` 产物）、`GLOSSARY.md`（仅第 4 节生成块 1/1，`--write` 产物）。
- **关联**：第一百零四轮执行单 round104-todo-hygiene-inventory.md（L3 免复核）；round101-roadmap-gaps.md §1 观察项（口径以本轮实测为准）；ADR-0029 与批次 0134/0135/0144/0169/0170（盘点证据出处）；执行报告 round104-exec-report.md。

## 批次 0231 — 2026-12-15（关闭 T-191、T-193，第一百零五轮；L3 免复核）

- **性质**：TODO 状态回写（L3 免复核：仅两条工作项状态列 `open`→`done` 并附证据指针，不改任何工作项描述、编号、行序、其他条目状态）+ CHANGELOG 留痕。不触钉扎面、不改源码与规格、不落 `basis`。
- **依据**：2026-12-15 人类责任方选定第 105 轮「关闭 T-191/T-193」，确认第 104 轮盘点结论「T-191 已自然消解、T-193 已不可复现」；第一百零五轮执行单 round105-close-t191-t193.md；第 104 轮执行报告 round104-exec-report.md §三。开工实测 HEAD=`4575ffe`（批次 0230）、`git status --porcelain` 空，S1 未触发；TODO 两行原文与单据相符（状态单元均为行尾 `open`），S2 未触发。PM 复核实测：`scripts/spec-pins.json` 仅 3 区段（runtime-config / runtime-config-lock / deviation-report 三个 schema）、`GLOSSARY` 零命中；`git log -1 --oneline 9e9b248` = 「批次 0134（实现）：GLOSSARY 钉扎按区段改按条（mode: entries）」；`scripts/pm_check.py` 含 `_known_templates`（2 处）。
- **变更明细**：`TODO.md` 2 行状态列回写（+2/−2，总行数 242 与数据行 193 不变）：T-191 `open`→`done` 附关闭证据（entries 模式实现已落批次 0134 `9e9b248`，GLOSSARY 按条钉区段随 ADR-0029 移出 `spec-pins.json`（现 3 区段、GLOSSARY 零命中，批次 0169/0170），所待复核对象已不存在）；T-193 `open`→`done` 附关闭证据（未知模板 rogue.md 最小复现经 `scripts/pm_check.py` 实测 rc=2「模板未注册」，rc=0 漏洞自批次 0135 `0ba2014` 两档来源分界后已不可复现）。两行前 6 列逐字节一致、仅状态单元变化；GFM 感知解析全部 193 数据行仍 7 列、状态列仍以反引号状态词开头，新增文本无未转义管道；状态词计数 done 97→99、open 82→80，其余 191 条状态相对基线 `4575ffe` 完全不变（逐项机械 diff 仅 T-191/T-193 两行）。CHANGELOG 本条 +12/−0；`knowledge/glossary-usage.json` 与 `GLOSSARY.md` 零改动（usage 输出与基线逐行一致，无需 `--write`）。
- **门禁 5 条（追加本条后实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 12 个对象 + 维护期 25 个未钉扎、快照一致、问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 24 个提交（提交前实测，本批提交后为 25）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、366 提示——相对基线 `4575ffe` 的 363 提示增 3 条，全部为 I-PLANNED 级、逐条溯源：TODO 的 T-191/T-193 新状态文本对仓库外文件 round104-exec-report.md（2 处）与 rogue.md（1 处）的文件名引用；本条 CHANGELOG 文本的文件名引用经实测零增量（与批次 0230 实测行为一致）；零新增警告、零新增错误，未引入新「文件:行号」引用）；`check_glossary_usage.py`（106 术语、1258 使用位置、27 零使用警告，末次 rc=0；输出与基线逐行 diff 为空、零位置增量，故无需 `--write`，`knowledge/glossary-usage.json` 与 GLOSSARY 生成块零改动）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **不改**：T-192/T-194/T-195/T-198/T-235/T-236/T-237 及其他全部 TODO 行；批次 0230 历史条目（含其维护期 bullet 标题「无需 `--write`」与正文 `--write` 记录并存的措辞观察项，本轮不顺手改，继续留待后续合适批次）；`scripts/check_glossary_sync.md` 既有笔误仍不改；全部复核产物与侧车。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 16 个文件修改前后 sha256 核对一致，r102/r99 侧车 `sha256sum -c` 成功）。仍不宣称 M6 整体 closed、不宣称 C1 达标（阈值归 T-050）；本批不声称复核。
- **涉及文件**：`TODO.md`（2 行状态列）、`CHANGELOG.md`（本条）。
- **关联**：第一百零五轮执行单 round105-close-t191-t193.md；第 104 轮执行报告 round104-exec-report.md §三；批次 0230；T-191/T-193；ADR-0029；批次 0134 `9e9b248`、0135 `0ba2014`；执行报告 round105-exec-report.md。

## 批次 0232 — 2026-12-15（T-198 文档行号修订 + T-235 钩子纳入钉扎 + T-194/T-195 裁定回写，第一百零七轮；L1 待同号复核）

- **性质**：钉扎面扩容 + 文档修订 + TODO 裁定回写（复核级别 **L1，待第 107 轮同号非同源复核**：`scripts/checker-pins.json` 12→14 对象触钉扎面；`spec/CHECKER_INPUT_SCHEMA.md` 文档修订与 T-194/T-195 范围登记由第 107 轮同号 L1 复核统一覆盖；T-235 两条 basis 复用已获非同源复核的 review-r58 产物且经实测有效，故本批门禁无需绕过钩子）+ CHANGELOG 留痕。复核签收前 T-194/T-195/T-198/T-235 状态一律保持 `open`，不宣称已复核/已关闭。
- **依据**：2026-12-15 人类责任方对第 106 轮选项单 round106-debt-governance-options.md §5 逐项裁定 **BBAA**——T-194=B（并入下一文档类 L1 复核）、T-195=B（不加机械比对，改为 T-194 复核中一次性手工取证）、T-198=A（另批修订）、T-235=A（纳入 pins，先核 review-r58 产物可复用则复用）；第一百零七轮执行单 round107-doc-debt-t198-t235.md。开工实测 HEAD=`a7fa679`（批次 0231）、`git status --porcelain` 空，S1 未触发；两钩子哈希与执行单一致、`b462730` 为 HEAD 祖先且两钩子与基线 `cmp` 逐字节一致、review-r58 两报告实算 sha256 与执行单一致且侧车 `sha256sum -c` 全「成功」、两条 basis `valid_basis` dry-run 均 `(True, '')`，S2 未触发。
- **变更明细**：
  - T-198（`spec/CHECKER_INPUT_SCHEMA.md`，+1/−1）：仅 `:286` 一行，把 ``（`PREDICATION_RULINGS.md` §2 迁移影响段，`:54`）`` 替换为 ``（`PREDICATION_RULINGS.md` §2 迁移影响段）``（删除 `，`:54``，保留段名引用，避免行号再次漂移）；该文件其余字节零改动；`spec/PREDICATION_RULINGS.md` 零改动（§10 D-4 历史留痕不静默改写）。
  - T-235（`scripts/checker-pins.json`，+9/−1）：`scripts` 对象按字典序新增 2 键——`.githooks/commit-msg`（sha256 `aaca2c9176f1fbf6e48a4ff15328ae0ac7afdc97cb7c751ca0e2cfb57ac59a99`）与 `.githooks/pre-push`（sha256 `273ac9b7fbacc37c115214cd1d196a84ee31055ec3bc2ac1a97a15acf0da0341`），均与 `sha256sum` 实算一致；两条 basis 六要素齐全（非同源复核=第五十八至六十轮合并复核 review-r58，复核方独立于批次 0186–0188 实现与执行；复核产物=REPORT_b462730_commitmsg.md / REPORT_b462730_prepush.md；sha256=16265ae74ac45e566783c0f8557f00fd3b0d72ceae3759032033b4282e4661b1 / 4549abe448fb5e9145ff5244573b8bff2960a6811713078bccfeb6101bd1e4ee；复核基线=b462730；区段=对应钩子路径；结论=认可），文本与执行单 §1.2 逐字一致，`valid_basis` 实测两条均 `(True, '')`；既有 12 键逐字节不动；顶层 `note` 仅改计数与钩子枚举为「当前 14 个运行期相关对象（含本脚本）与 .githooks/pre-commit、.githooks/commit-msg、.githooks/pre-push；维护期脚本未钉扎。」。**未运行 `check_checker_pins.py --write`**（仅默认模式验证），快照 `validation/pinned/checker.py` 零改动。
  - 文档计数 12→14 共 5 处（各 1 行，仅替换执行单 §1.3 引号内片段）：`AGENTS.md` 2 处（登记对象数与钩子枚举；批次沿革补「批次 0232 起 14 个对象」）、`scripts/README.md` 2 处（钉扎面对象数与钩子枚举；批次沿革）、`spec/VALIDATION_CHAIN.md` 1 处（批次沿革）。
  - TODO 裁定回写（+4/−4）：仅 T-194/T-195/T-198/T-235 四行第 4 列描述单元末尾追加「批次 0232 追记（人类裁定）」，四条状态列均保持 `open`；总行数 242、数据行 193、GFM 感知解析全部 7 列不变，追加文本无未转义 `|`，其余 189 条数据行逐字节不变；状态词计数 done 99 / in-progress 3 / open 80 / blocked-external 8 / dropped 2 / pending 1 与基线一致。
  - **T-198 追记措辞偏差（经人类批准，如实登记）**：执行单 §1.4 第 3 条追记原文对 `:286` 使用了汉字序数行号写法，TODO 为活跃文件，实测触发 `check_anchors.py` E-LINE-LOCATOR 错误；2026-12-15 人类责任方批准最小改写为「的 `:286` 行」（本会话裁定），其余追记文字逐字保留；改写后 anchors 输出与基线逐字一致。原文与改写对照存执行报告，偏差交第 107 轮同号 L1 复核裁决。
  - **观察项（只登记不改）**：①受钉脚本 `scripts/check_checker_pins.py` docstring `:5` 与 `--write` 内硬编码 note 模板 `:292–299` 仍写「12 个…与 .githooks/pre-commit」，本批未改（该脚本受钉，改则作废其 basis，须另批＋L1）；**改前不得运行 `--write`**（会把 `note` 覆盖回 12 文案）。②`scripts/check_glossary_sync.md` `:48` 既有 T-102 笔误、批次 0230 维护期 bullet 措辞观察均仍不改。
- **不改**：T-194/T-195/T-198/T-235 状态列（仍 `open`）与其他全部 TODO 行；`scripts/check_checker_pins.py`、`scripts/test_checker_pins.py`、`.githooks/**`（三钩子字节不变）、`spec/PREDICATION_RULINGS.md`、`scripts/spec-pins.json`、`adr/**`、`contracts/**`、`runtime/**`、历史 CHANGELOG 条目（含 0230/0231）、全部复核产物与侧车。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 25 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。`spec-pins.json` 零改动。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 25 个提交（提交前实测，本批提交后为 26）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、366 提示——输出与基线 `a7fa679` 逐行 diff 为空、零增量：本批新文本行号引用一律用裸反引号 `:NNN` 形式，未引入汉字序数行号或「文件:行号」引用；T-198 追记措辞偏差见变更明细）；`check_glossary_usage.py`（106 术语、1258 使用位置、27 零使用警告，末次 rc=0；输出与基线逐行一致、零位置增量，无需 `--write`，`knowledge/glossary-usage.json` 与 GLOSSARY 生成块零改动）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 16 个文件与 review-r58 全部 9 个文件修改前后 sha256 核对一致，r58 两侧车 `sha256sum -c` 成功）。仍不宣称 M6 整体 closed、不宣称 C1 达标（阈值归 T-050）；本批不宣称复核通过，T-194/T-195/T-198/T-235 待第 107 轮同号 L1 复核签收后关闭。
- **涉及文件**：`spec/CHECKER_INPUT_SCHEMA.md`（1 行）、`scripts/checker-pins.json`（+2 键 + note）、`AGENTS.md`（2 处）、`scripts/README.md`（2 处）、`spec/VALIDATION_CHAIN.md`（1 处）、`TODO.md`（4 行描述单元追加）、`CHANGELOG.md`（本条）。
- **关联**：第一百零七轮执行单 round107-doc-debt-t198-t235.md；第 106 轮选项单 round106-debt-governance-options.md（BBAA 裁定）；批次 0231（基线）；T-194/T-195/T-198/T-235（open，待复核）；review-r58（REPORT_b462730_commitmsg.md、REPORT_b462730_prepush.md，复核基线 b462730）；ADR-0029、ADR-0026；执行报告 round107-exec-report.md。

## 批次 0233 — 2026-12-15（第一百零七轮 L1 复核结论转录：批次 0232 通过 + 关闭 T-194/T-195/T-198/T-235，第一百零八轮）

- **性质**：第一百零七轮 L1 复核结论六要素转录 + T-194/T-195/T-198/T-235 关闭登记（本批 L3：判定语义零改动，不落 `basis`，不改 `scripts/checker-pins.json`）。批次 0232 复核状态由「L1 待同号复核」更新为「已复核：通过（0 阻塞、0 非阻塞偏差）」；T-194/T-195/T-198/T-235 四条 TODO 状态由 `open` → `done`（依据复核 `通过`）。
- **依据**：第一百零八轮执行单 round108-r107-review-transcript-close.md；复核产物 r107-batch0232-l1-review.md（通过，复核基线 `c9985fc`）；PM 已核验六要素齐全、侧车哈希一致（`66e3fea6a70faf9920df7f61ad94f91b473029791f652e1ca1e3b63d08d6f226`）、`区段：` 全文计数 = 1、`结论：通过` 行；执行方转录前实测 `sha256sum` 侧车值一致、`sha256sum -c`「成功」、复核产物 `:3/:5/:7/:9/:11/:13` 行与六要素逐字比对一致（6/6，sha256 行按 0227/0229 先例以侧车实测值写入）；2026-12-15 人类责任方裁定 BBAA（T-194=B、T-195=B、T-198=A、T-235=A）；开工实测 HEAD `c9985fc`、`git status --porcelain` 空，TODO 四行均 `open` 且行号/ID 相符，S1/S2 未触发。
- **六要素逐字转录**：
  - 非同源复核：独立复核会话，未参与批次 0232 的实现、执行与执行单编写，只读取证、不写仓库、不落 basis。
  - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r107-batch0232-l1-review.md
  - sha256：侧车 r107-batch0232-l1-review.md.sha256 = 66e3fea6a70faf9920df7f61ad94f91b473029791f652e1ca1e3b63d08d6f226，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
  - 复核基线：c9985fc
  - 区段：spec/CHECKER_INPUT_SCHEMA.md, scripts/checker-pins.json, AGENTS.md, scripts/README.md, spec/VALIDATION_CHAIN.md, TODO.md, CHANGELOG.md, GLOSSARY.md, scripts/config_codes.py@c9985fc
  - 结论：通过
- **复核摘要（L1-A–L1-G 全过，0 偏差）**：
  - L1-A T-194 六词条语义复核：`GLOSSARY.md` 六词条 `T-F-016..021`（`technical`/`resource`/`external`/`organizational`/`scope`/`governance`）逐条定义语义成立，与 `scripts/config_codes.py` `CORE_RISK_CATEGORIES`、schema `x-core-categories`、CFG-18 映射及引用面一致，定义间无重叠矛盾，与 `spec/PREDICATION_RULINGS.md` 核心六类口径一致；制度句（单一登记处、CFG-18 枚举比较、`x-core-categories` 比较、描述口径）逐项核实为真；如实确认六词条名称/定义文本**无机械校验覆盖**（`check_glossary_usage.py` 只查使用位置，其他检查器不回读 GLOSSARY），T-194 语义正确性已由本次非同源人工/语义复核确认。判定 **认可**。
  - L1-B T-195 双向手工比对取证：独立脚本从 GLOSSARY 六词条标题与 `config_codes.py` AST 提取 `CORE_RISK_CATEGORIES`；GLOSSARY 6 项、核心类别 6 项，`glossary_minus_core []`、`core_minus_glossary []`、`bidirectional_equal True`；本批未新增机械比对（批次 0232 改动面 7 文件无检查器脚本、相关检查器零改动），符合人类裁定 B。判定 **认可**；该比对为一次性手工取证，不扩检查器面。
  - L1-C T-198 修订与追记偏差裁决：`spec/CHECKER_INPUT_SCHEMA.md` 恰 1 行替换（`:286` 删行号引用 `:54` 连同其前逗号、保留「§2 迁移影响段」）；`spec/PREDICATION_RULINGS.md` 零改动；TODO 追记措辞偏差经 2026-12-15 人类责任方批准，不改变行号指向且 anchors 零增量，**可接受**。
  - L1-D T-235 钉扎扩容与 r58 复用：`scripts/checker-pins.json` 12→14 键（新增 `.githooks/commit-msg`、`.githooks/pre-push`，既有 12 键零改动）；两钩子当前 sha256 与登记值一致；两 basis 六要素齐全，`valid_basis` 均 `(True, '')`；review-r58 两报告实算 sha256 与登记一致、`sha256sum -c` 4/4 成功；`b462730` 为祖先且 `git show b462730:<hook>` 与工作区 `cmp` 字节一致；note 与 5 行文档计数 12→14 到位；未运行 `--write`（受钉脚本、`test_checker_pins.py`、快照零改动）；受钉脚本 docstring 与 `--write` note 模板仍写 12 的观察项属实（改须另批＋L1，改前不得运行 `--write`）。判定 **认可**。
  - L1-E 改动面与 CHANGELOG 审计：批次 0232 恰 7 文件 +37/−11，历史条目与禁改面零改动；CHANGELOG 0232 结构完整、无越前宣称；TODO 总行数 242、数据行 193、7 列、四行仍 `open`、其余零改动；既有 `review-artifacts` 16 文件与 `review-r58` 9 文件及侧车哈希前后一致。判定 **认可**。
  - L1-F 门禁与维护期独立实跑（`/tmp` 副本）：门禁 5 条与维护期/原型/构建共 25 项全 rc=0；`test_pm_runtime.py` 168/0；`check_no_raw_material.py` 368 文件 0 错；`check_checker_pins.py` 14 对象 + 25 未钉扎、问题 0；`check_spec_pins.py` 区段 3/已登记 3/问题 0；`check_ledger_invariant.py` 键集合相等；`check_anchors.py` 父子均 140/17/12/24、0 错 8 警 366 提示、输出 diff 0 行；`check_glossary_usage.py` 父子均 106/1258/27、输出 diff 0 行；`check_coverage_gate.py` 41/43/48/69 问题 0；`check_ledger_landings.py` 13/12/0 错/1 警；`check_method_registry.py` 17/17 PASS、`check_method_p6.py` 27/27 PASS、两负例测试 5/5 与 4/4；`checker.py --quiet` 17/17 与 5 扫描全过；`build_dist.py` 368 文件（`file_count=367`、`source_commit=c9985fc…`）`--check` 一致、`dist/` 不入库。判定 **认可**。
  - L1-G 提交卫生：单提交 `c9985fc`、父 `a7fa679` 未重写、信息以「批次 0232：」开头、无 Hook-Bypass trailer、无 tag、`main`=`origin/main`=`origin/p1-1`=`d82247c` 未 push、发布点 `v0.9.0`=`9a6d0fa` 未重定、工作区干净；`--no-verify` 不可从 git 对象直证已注明。判定 **认可**。
  - **判定**：L1-A–L1-G 全部认可，**通过**（0 阻塞、0 非阻塞偏差，无 F 项）。
- **四项 TODO 关闭口径**：
  - T-194：六词条 `T-F-016..021` 语义经第 107 轮同号 L1 非同源复核逐条认可（0 偏差）→ `done`（关闭依据：批次 0232 落地形态复核通过、无改动需再办；仍不宣称新增任何机械语义校验，也不宣称 M6/C1）。
  - T-195：按人类裁定 B 不加机械比对；一次性双向手工取证由第 107 轮复核产物完成（6=6、双向差集空、未扩检查器面）→ `done`。**注意**：不得因此宣称仓库具备名称集合机械校验（现状明确无）。
  - T-198：批次 0232 修订 `spec/CHECKER_INPUT_SCHEMA.md` 的 `:286` 并于第 107 轮 L1 复核判可接受（追记措辞偏差经人类批准）→ `done`；不重开 `spec/PREDICATION_RULINGS.md`。
  - T-235：批次 0232 将 `commit-msg`/`pre-push` 纳入 pins（12→14）并经第 107 轮复核独立认可（r58 复用有效）→ `done`；**不修改 `scripts/checker-pins.json` 任何 basis**（两条 basis 仍指向 review-r58 产物，本轮复核结论不替换 basis）、不修改受钉脚本（其 12 文案滞后观察项继续保留）。
- **仍不宣称**：M6 整体 closed、C1 达标（阈值归 T-050）；T-192 仍 `open`；CHANGELOG 0230 措辞观察、`scripts/check_glossary_sync.md` `:48` T-102 笔误、`check_clause_basis.py` D6-5-MILESTONES 既有基线漂移均不改，保留观察。
- **口径声明**：本批不落 `basis`（不新增/修改钉扎对象）；复核产物与侧车一字不动；不宣称「T-194 已获机械校验」；不宣称语义复核扩面到其他词条。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 168 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 25 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（键集合恰好相等）。两 pins 文件零改动。
- **维护期检查器（追加本条与必要 `--write` 回写后末次实测，全 rc=0）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 26 个提交（提交前实测，本批提交后为 27）警告属预期）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、366 提示——输出与基线 `c9985fc` 逐行 diff 为空、零增量：本条 CHANGELOG 新文本行号一律用裸 `:NNN`、未引入「文件:行号」锚点或汉字序数行号，TODO 四条新状态文本亦未触发新提示；8 警含 ISO21502-2020/PRINCE2-2023 两来源块指纹漂移既有 2 警）；`check_glossary_usage.py`（106 术语、1261 使用位置、27 零使用警告，末次 rc=0；相对基线 1258 增 3 位置：本条 L1-A 摘要、T-194 关闭口径与本维护期条对 T-F-016 的 term_id 引用各占一行，检出 rc=1 按允许面经 `--write` 回写 `knowledge/glossary-usage.json`（+15/−0，仅新增该三位置）、GLOSSARY.md 第 4 节生成块无变化，复检 rc=0，增量来源仅本条三行）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_method_registry.py`（5 方法 17/17 PASS）/ `check_method_p6.py`（3 份声明文件 27/27 PASS）与两负例测试（5/5、4/4 阻断）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不打 tag、不使用 `--no-verify`、无 Hook-Bypass trailer；发布点仍为 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`、未 push；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（review-artifacts 全部 18 个文件（含 r107 产物与侧车）与 review-r58 全部 9 个文件转录前后 sha256 核对一致，r107 侧车 `sha256sum -c` 成功）。
- **涉及文件**：`CHANGELOG.md`（本条）、`TODO.md`（仅 `:59`/`:60`/`:63`/`:233` 状态列）、`knowledge/glossary-usage.json`（+15/−0，仅 `--write` 产物）；`GLOSSARY.md` 零改动（`--write` 未致生成块变化）。
- **关联**：第一百零八轮执行单 round108-r107-review-transcript-close.md（L3）；复核产物 r107-batch0232-l1-review.md（通过）；批次 0232（被复核对象）；第一百零七轮执行单 round107-doc-debt-t198-t235.md；第 106 轮选项单 round106-debt-governance-options.md（BBAA）；review-r58；T-194/T-195/T-198/T-235（open→done）；执行报告 round108-exec-report.md。

## 批次 0234 — 2026-12-15（T-192 判定性必填口径修复 + 受钉对象无复核声明登记，第一百零九轮；L1 待同号复核；--no-verify 例外）

- **性质**：改动 3 个受钉对象（checker-pins 的 `scripts/config_codes.py`、`scripts/test_pm_runtime.py`；spec-pin 区段 `contracts/schema/runtime-config.schema.json`）并同步 1 处方法文档必填集（`spec/methods/skill-card.md`）；按 AGENTS §3.5.3「钉扎面未复核例外」以 `无复核声明（不构成认可，不放行）` 先行提交，使用 `--no-verify` 及 `Hook-Bypass: pin-review-debt`/`Hook-Bypass-Reason`/`Hook-Bypass-Items: T-249,T-250,T-251`；L1 待第 109 轮同号复核（须按受钉对象分别产出 3 份复核产物），未复核前不关闭、不宣称已复核。
- **依据**：2026-12-15 人类责任方在第 108 轮核验闭环后选定「处理 T-192（推荐）」；`TODO.md` T-192（批次 0136 登记，第十三轮执行单 §5-1 修法原文）；第一百零九轮执行单 round109-t192-judgmental-required.md；开工实测 HEAD `318dafe`、`git status --porcelain` 空、`test_pm_runtime.py` 168/0、两 pins 默认模式 rc=0、三受钉对象哈希与执行单一致、缺 CFG-16/CFG-17 基线复现 CLI 与运行时均 0（S1/S2 未触发）；全仓排查必填集逐项列举仅 `spec/methods/skill-card.md` 一处（S3 未触发）。
- **变更明细**：
  - `scripts/config_codes.py`（恰 2 行，`:95`/`:98`）：`JUDGMENTAL_REQUIRED` 由 `("CFG-01", "CFG-02", "CFG-03", "CFG-04", "CFG-09")` 改为 `("CFG-01", "CFG-02", "CFG-03", "CFG-04", "CFG-09", "CFG-16", "CFG-17")`；`JUDGMENTAL_CONDITIONAL` 移除 `"CFG-16", "CFG-17"`（余 9 项）；`:96–:97` 注释与 `policy_errors`/`config_findings` 等其余字节零改动。sha256 `ce7e88d6254d…` → `d25aa61e23c7ec0f6a515e2a4b3aa7955e746e2b8d03c76cb0e95c90abf339b9`。
  - `contracts/schema/runtime-config.schema.json`：`properties.config.required` 在 `"CFG-09"` 后追加 `"CFG-16"`、`"CFG-17"` 两项（8 空格缩进、每项一行），恰 7 项；diff 为新增 2 行＋`"CFG-09"` 行补逗号（3+/1−）；CFG-16/17 属性块、`$comment`、`description` 等其余字节零改动；JSON 解析合法。
  - `scripts/test_pm_runtime.py`：锁漂移用例（`:882–:894`）3 处 `CFG-17` 改 `CFG-13`（pop 键、标签「配置删 CFG-13（锁不动）→ 1」、finding 点名断言），期望仍 1、断言结构不放松；在「CFG-09 不在 CFG-16 集合内 → 2」断言后、必修二注释前新增 6 条断言（缺 CFG-16/CFG-17 各 3 条：`pm_config --check` → 3、`evaluate(..., None)` 同码 3、finding `code=cannot_evaluate` 且 detail 点名键名），逐字按执行单 §1.3；其余断言零删改。实测 168→174 通过/0 失败。sha256 `31d16dba82aa…` → `38da2be166f0ff01d2c66a8dbb72c171db97787e0f0e2f894d8e6866ab4a059c`。
  - `spec/methods/skill-card.md`（仅 `:101`）：必填集文案由 5 项改为 7 项（追加 `` `CFG-16`、`CFG-17` ``）；其余 `spec/**` 零改动。
  - `scripts/checker-pins.json`（手工编辑 2 条，**未运行 `check_checker_pins.py --write`**）：`scripts/config_codes.py` 与 `scripts/test_pm_runtime.py` 两条 `sha256` 更新为改后实算值、`basis` 整串替换为固定字面量 `无复核声明（不构成认可，不放行）`；其余 12 条与顶层 `version`/`note`（14 对象文案）逐字节不动。默认模式 rc=1，仅该 2 条无复核声明报错（哈希/快照/字段无错，快照一致）。
  - `scripts/spec-pins.json`（受钉检查器 `--write --basis 无复核声明（不构成认可，不放行） --change-reason …` 登记，未手改）：仅 `contracts/schema/runtime-config.schema.json` 区段变更——区段 sha256 `1ffc3297f7d585914832159b618dfcf344a1c9c0a7433cbbe31c1394f44f3a84` → `28c6206136d509c9cab1c29a47740d0083919161a7b7c5d7eada1d838fbb0646`，`anchor` `f9f675fdf97b…` 保留，`basis` 为固定字面量，`history` 追加 1 条（含旧 `from` sha、新 `to`、reason「批次 0234（T-192）：runtime-config.schema.json 的 config.required 追加 CFG-16/CFG-17」、at 2026-12-15T14:14:03+00:00、commit `318dafe`）；其余 2 区段与顶层字段逐字节不动。默认模式 rc=1，仅该区段 3 条声明态报错（basis 不合格/内容变更未经复核/同提交缺合格复核记录），历史链校验无错。
  - `scripts/no-review-declarations.json`：`checker` 组 2 条（`scripts/config_codes.py`→T-249、`scripts/test_pm_runtime.py`→T-250）、`spec` 组 1 条（`contracts/schema/runtime-config.schema.json`→T-251），五字段齐（reason/missing_review/due=M7 出口前/owner=第 109 轮同号 L1 复核方（待指派）/todo）；`version`/`note`/`date_unverified` 原样。`check_ledger_invariant.py` rc=0（键集合双向一致）。
  - `TODO.md`：T-192（`:57`）仅描述单元追加批次 0234 追记（状态仍 `open`）；末尾新增 T-249/T-250/T-251 三条 M7 钉扎欠账到期项（均 `open`，提交须带对应 `Hook-Bypass-Items:`）；总行 242→245、数据行 193→196，其余数据行逐字节不变。
- **修复前后实测**：基线（`318dafe`）对 `runtime/demo/config.json` 临时副本分别 pop CFG-16/CFG-17，`pm_config --check`（无锁）与 `evaluate(..., None)` 均 0、无 finding；修复后同操作 CLI 与运行时均 3，finding `code=cannot_evaluate`、detail「判定性配置项缺失：['CFG-16']」/「['CFG-17']」；demo 原样 `--check` 仍 rc=0；`config_codes.py --self-check` 与 `pm_config.py --self-check` 均 rc=0；`scripts/pm_config.py` 零改动（无需改）；`test_pm_runtime.py` 174 通过/0 失败。
- **门禁 5 条（追加本条后末次实测）**：`test_pm_runtime.py` rc=0（通过 174 项、失败 0 项）；`check_no_raw_material.py` rc=0（368 个跟踪文件，0 错误）；`check_checker_pins.py` **rc=1（§3.5.3 债务态预期）**——仅 `scripts/config_codes.py`、`scripts/test_pm_runtime.py` 2 条无复核声明报错，登记 14 对象、25 未钉扎、快照一致、无哈希/字段错误，未运行 `--write`；`check_spec_pins.py` **rc=1（债务态预期）**——仅 runtime-config 区段 3 条声明态报错，历史链无错；`check_ledger_invariant.py` rc=0（键集合恰好相等）。两 pins 的 rc=1 属无复核声明持续报错态，**不构成发布放行**，清偿须第 109 轮同号 L1 复核签收。
- **维护期检查器（追加本条与必要 `--write` 回写后末次实测）**：`check_state.py` 提交后 rc=0（HEAD `Hook-Bypass-Items: T-249,T-250,T-251` 在本提交 TODO 快照中均 `open`；开发态 HEAD 领先 `v0.9.0` 28 个提交警告属预期）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、366 提示，输出与基线 `318dafe` 逐行 diff 为空、零增量——新文本行号一律裸 `:NNN`，未引入「文件:行号」锚点或汉字序数行号）；`check_glossary_usage.py`（106 术语、1261 使用位置、27 零使用警告，rc=0，相对基线零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5）；`test_method_p6.py`（4/4）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）；`check_gap_ledger.py` rc=0（29 条，open 8/closed 21）。
- **发布口径**：本批 `--no-verify` 仅限 AGENTS §3.5.3 钉扎面未复核例外（trailer 见提交信息）；不打 tag、不 push；发布点仍 `v0.9.0` = `9a6d0fa`；`main` 仍 `d82247c`；`dist/` 为 gitignore 重建产物，不入库。不宣称已复核/已关闭，不宣称 M6 整体 closed 或 C1 达标；T-192 仍 `open`，待第 109 轮同号 L1 复核（3 份按受钉对象分立的复核产物）签收后另批关闭。
- **涉及文件**：`scripts/config_codes.py`、`contracts/schema/runtime-config.schema.json`、`scripts/test_pm_runtime.py`、`spec/methods/skill-card.md`、`scripts/checker-pins.json`、`scripts/spec-pins.json`、`scripts/no-review-declarations.json`、`TODO.md`、`CHANGELOG.md`（本条）。
- **关联**：第一百零九轮执行单 round109-t192-judgmental-required.md；批次 0233（基线）；第一百零八轮执行报告 round108-exec-report.md；T-192（追记，仍 open）、T-249/T-250/T-251（新增到期项）；AGENTS §3.5.3、ADR-0026；执行报告 round109-exec-report.md。

## 批次 0235 — 2026-12-15（第一百一十轮 L3：第一百零九轮 L1 复核结论清偿——三对象落 basis、清空无复核登记、关闭 T-192/T-249/T-250/T-251）

- **性质**：L3 转录 + 清偿。将第 109 轮同号 L1 非同源复核三份合格复核记录落为 3 个对象的 `basis`（checker-pins 2 条 + spec-pin 1 区段）、清空 `scripts/no-review-declarations.json` 两组登记、关闭 T-192/T-249/T-250/T-251；不改任何受钉对象内容（`scripts/config_codes.py`、`scripts/test_pm_runtime.py`、`contracts/schema/runtime-config.schema.json` 工作区内容与基线 `e5ae444` 逐字节一致），不新增到期项，不另派复核；本批为正常提交（**不使用 `--no-verify`**、无 Hook-Bypass trailer）。
- **依据**：第一百一十轮执行单 round110-settle-t192-batch0235.md；三份复核产物结论均为「实质收敛。」、复核基线均为 `e5ae444cd386a30f7e910780da65ac4b45568fc3`；PM 已核六要素标签各恰 1 次、`区段：` 精确等于对应受钉键、侧车值等于产物实算哈希；开工实测 HEAD `e5ae444`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`，三条 `basis` 均为固定字面量「无复核声明（不构成认可，不放行）」、登记恰 3 条（checker 2 + spec 1）、TODO 四行均 `open`、三对象哈希与基线一致（`d25aa61e…` / `38da2be1…` / 区段指纹 `28c62061…`），S1/S2 未触发。
- **复核结论转录（三份六要素，sha256 行以侧车实测值写入，不内嵌产物自身哈希；三份 `sha256sum -c` 均「成功」）**：
  - 第一份（对应 `scripts/config_codes.py`）：
    - 非同源复核：独立复核会话，未参与批次 0234 的实现、执行、执行单编写与执行报告撰写；仅只读取证，不修改仓库、不落 basis。
    - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r109-batch0234-l1-config-codes.md
    - sha256：8404360cdac1a4244733818c939a27c0196b5c3e64d12e9f8947b2e8672fd7c6（侧车实测值）
    - 复核基线：e5ae444cd386a30f7e910780da65ac4b45568fc3
    - 区段：scripts/config_codes.py
    - 结论：实质收敛。
  - 第二份（对应 `scripts/test_pm_runtime.py`）：
    - 非同源复核：独立复核会话，未参与批次 0234 的实现、执行、执行单编写与执行报告撰写；仅只读取证，不修改仓库、不落 basis。
    - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r109-batch0234-l1-test-pm-runtime.md
    - sha256：db5449e77922a951496e9d4825430af35c4ef5f238dd6ea237dc26cf287a74cd（侧车实测值）
    - 复核基线：e5ae444cd386a30f7e910780da65ac4b45568fc3
    - 区段：scripts/test_pm_runtime.py
    - 结论：实质收敛。
  - 第三份（对应 `contracts/schema/runtime-config.schema.json`）：
    - 非同源复核：独立复核会话，未参与批次 0234 的实现、执行、执行单编写与执行报告撰写；仅只读取证，不修改仓库、不落 basis。
    - 复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r109-batch0234-l1-runtime-config-schema.md
    - sha256：62e5159fd18d837ab8265dde4a5334b363534252f1993e847473600f011e3744（侧车实测值）
    - 复核基线：e5ae444cd386a30f7e910780da65ac4b45568fc3
    - 区段：contracts/schema/runtime-config.schema.json
    - 结论：实质收敛。
- **清偿变更明细**：
  - `scripts/checker-pins.json`（手工编辑 2 条，**未运行 `check_checker_pins.py --write`**）：`scripts/config_codes.py`、`scripts/test_pm_runtime.py` 两条 `basis` 由固定字面量「无复核声明（不构成认可，不放行）」改为合格六要素复核记录（含产物路径/侧车哈希/复核基线 `e5ae444`/区段/结论「实质收敛」，逐字按执行单 §1.1）；两条 `sha256`、其余 12 条与顶层 `version`/`note`（14 对象文案）逐字节不变；`git diff` 仅 2 处 basis 行（±2）；改后默认模式 rc=0。
  - `scripts/spec-pins.json`（`check_spec_pins.py --write --basis` 产物，未手改）：仅 `contracts/schema/runtime-config.schema.json` 区段 `basis` 由固定字面量改为合格六要素复核记录（逐字按执行单 §1.2）；输出「[完成] 已登记 3 个规格区段指纹（本次新增或变更 0 个，basis 升级 1 个）。」；区段 `sha256` 仍 `28c6206136d509c9cab1c29a47740d0083919161a7b7c5d7eada1d838fbb0646`、`anchor` 仍 `f9f675fdf97b42d2dc119fb58a63f32d580a676111c3429c100421c52778cf9c`、`history` 仍 4 条（未追加）、其余 2 区段逐字节不变；diff ±1。
  - `scripts/no-review-declarations.json`：删除 `checker` 组 2 条（`scripts/config_codes.py`、`scripts/test_pm_runtime.py`）与 `spec` 组 1 条（`contracts/schema/runtime-config.schema.json`），两组均落 `{}`；`version`（1）/`note`/`date_unverified`（`{}`）逐字节不变；`check_ledger_invariant.py` rc=0。
  - `TODO.md`：T-192（`:57`）/T-249（`:243`）/T-250（`:244`）/T-251（`:245`）仅第 7 列 `open`→`done`（附证据，逐字按执行单 §1.4）；第 4 列描述单元与其余 192 条数据行逐字节不变；总行 245、数据行 196、GFM 7 列不变、无未转义 `|`；状态词计数 done 103→107（+4）、open 79→75（−4），in-progress 3 / blocked-external 8 / dropped 2 / pending 1 不变。
- **关闭口径**：T-192 因批次 0234 修复经第 109 轮同号 L1 三份产物均判「实质收敛」、三对象 basis 落盘、无复核债务清零而关闭；T-249/T-250/T-251 因对应受钉对象 basis 已落合格记录、台账登记删除而关闭；**仍不宣称 M6 整体 closed、C1 达标（阈值归 T-050）**；不宣称机械校验扩面。
- **非阻塞偏差更正与观察项（照实记录，不修改历史条目/不改代码）**：
  - **0234 措辞更正**：批次 0234 写 `check_spec_pins.py` 默认模式「仅该区段 3 条声明态报错」；实际提交入库后默认模式为 2 条错误行/「问题 2」（「同提交缺合格复核记录」随登记入库消解；round109 执行报告已区分提交前 3 条/提交后 2 条）。本批以实测「问题 2」为准在本说明栏更正，不篡改 0234 正文，不影响 basis、声明与门禁。
  - **既有边界观察（非本批引入，不改）**：`CFG-13` 在 schema `$comment` 标注 absent=cannot_evaluate，但配置层 `JUDGMENTAL_CONDITIONAL` 仅条件要求；本批以 /tmp 临时副本（`runtime/demo/config.json` pop CFG-13）复测：无锁 `--check` 返回 0、带锁（`runtime/demo/config.lock.json`）返回 1，demo 原样未动；如统一口径须另立批次登记。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 25 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。两 pins 中字面量「无复核声明（不构成认可，不放行）」grep 计数均为 0。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致，开发态 HEAD 领先 `v0.9.0` 28 个提交（提交前实测，本批提交后为 29）警告属预期）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——相对基线 `e5ae444`（0 错/8 警/366 提示）错误仍 0、警告不增，新增 6 条提示均为 [I-PLANNED] 且逐条溯源：TODO.md `:57` 新状态文本引用 r109-batch0234-l1-config-codes.md / r109-batch0234-l1-test-pm-runtime.md / r109-batch0234-l1-runtime-config-schema.md 各 1 条（共 3 条），`:243`/`:244`/`:245` 各引用对应产物 1 条（共 3 条）；产物位于仓库外 review-artifacts 目录，检查器对 TODO.md 中解析不到仓库内文件的引用按 [I-PLANNED] 提示；状态文本为执行单 §1.4 逐字文本，不得改写；本条 CHANGELOG 新文本行号一律裸 `:NNN`，未引入「文件:行号」锚点或汉字序数行号；本行溯源措辞避开检查器计划项标记词，使本行维护期脚本名按仓库内既有文件正常解析，无新增错误/警告）；`check_glossary_usage.py`（106 术语、1261 使用位置、27 零使用警告，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `e5ae444`、提交信息以「批次 0235：」开头；不打 tag、不 push；`main` 仍 `d82247c`；发布点仍 `v0.9.0` = `9a6d0fa`；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（三份 r109 产物与侧车清偿前后 `sha256sum -c` 均「成功」，值见转录）。
- **涉及文件**：`CHANGELOG.md`（本条）、`TODO.md`（4 行状态列）、`scripts/checker-pins.json`（2 条 basis）、`scripts/spec-pins.json`（1 条 basis）、`scripts/no-review-declarations.json`（清空 3 条登记）——恰 5 个。
- **关联**：第一百一十轮执行单 round110-settle-t192-batch0235.md；三份 r109 复核产物（r109-batch0234-l1-config-codes.md / r109-batch0234-l1-test-pm-runtime.md / r109-batch0234-l1-runtime-config-schema.md）；批次 0234（被清偿批）；round109 执行单与复核单；T-192/T-249/T-250/T-251（open→done）；执行报告 round110-exec-report.md。

## 批次 0236 — 2026-12-16（T-050 人类裁定路径 D：记录裁定 + 立 T-252 + 检索确定性词面重叠降级匹配与复测；第一百一十一轮）

- **性质**：执行层补丁 + 结果登记（含人类裁定记录）。改 `scripts/retrieve_knowledge.py`（非钉扎、不入门禁、不产生 pin-review-debt）、`TODO.md`、`CHANGELOG.md`；不改 `CHARTER.md`、`ROADMAP.md`、`CONSTITUTION.md` 与 adr/knowledge/spec/contracts/runtime/validation 各目录任何文件、两 pins 与 `scripts/no-review-declarations.json`；不新增 ADR、不新增 `unusable_at_small_scale` 标记；正常提交（**不使用 `--no-verify`**、无 Hook-Bypass trailer）。复核级别待 PM 验收后判定，本批只执行、不宣称已复核。
- **依据**：人类责任方 2026-12-16 就 `TODO.md` T-050 的 C1 召回率阈值裁定问题，在选项单 round111-t050-c1-threshold-options.md（A=0.8／B=0.9／C=0.7／D=暂缓定值、先改检索）中选定**路径 D：暂缓定值，先改检索**——T-050 保持 `open`、`CHARTER.md` 不改，先立检索改进项 T-252 改进 paraphrase 召回，复测后再定阈值；M6 出口 2 与 T-245 继续未结；本路径不改承诺 C1，不新增 ADR。第一百一十一轮执行单 round111-t050-d-retrieval-improve.md。开工实测 HEAD `eb942214c5954529abd232988b049cf3e347bb24`（缩写 `eb94221`）、`git status --porcelain` 空、`core.hooksPath`=`.githooks`；脚本基线 sha256 `30527575…`、测试集 `9546fcbe…` 与基线一致；基线报告 exact 18/18 + derived 18/18 + paraphrase 0/18 + 总 36/54；`TODO.md` 245 行/196 数据行/最大编号 T-251/T-050 与 T-245 均 `open`/done 107、open 75；`CHARTER.md` C1 当前状态原文相符；基线 `check_anchors.py` 0 错/8 警/372 提示、两 pins 与台账基线一致——S1/S2 未触发。**基线全哈希笔误说明（照实记录）**：执行单所写基线全哈希 `eb94221459e4474afe9e3e4dc60a91f7165d5bb1` 在仓库中不存在（非有效对象）；实际 HEAD 全哈希为 `eb942214c5954529abd232988b049cf3e347bb24`，其缩写 `eb94221` 与执行单一致，且与批次 0235 提交及全部基线哈希/计数/报告吻合，判定为执行单全哈希笔误而非基线漂移，未触发停点。
- **人类裁定记录**：T-050（`:158`）描述列追记裁定 D（选项单 round111-t050-c1-threshold-options.md、CHARTER 暂不改、待检索改进复测后再定阈值、T-252、批次 0236），状态仍 `open`；T-245（`:239`）描述列追记「阈值归 T-050，人类 2026-12-16 裁定路径 D 暂缓定值、先改检索（T-252，批次 0236）；本条保持 open」，状态仍 `open`；`CHARTER.md` 零改动（C1 当前状态仍为「方法注册表为骨架，阈值待首批条目入库后确定」，`:26`）；不新增 ADR。
- **T-252 登记**：`TODO.md` 末尾新增 M6 行 T-252（`:246`，编号续 T-251+1）：描述为 C1 paraphrase 召回改进（确定性词面重叠降级匹配，精确/子串均无命中时字符二元组覆盖率降序取前 3 候选；保留 exact/derived 档与精确/子串优先语义；复测三档召回并登记结果），治理路径「执行层补丁」、依赖 T-040、同批 `done`（证据指向本条 CHANGELOG 与脚本实测）；描述/证据逐字按执行单 §1.3。执行后实测：总行 246、数据行 197、最大编号 T-252、done 107→108（+1）、open 75 不变、in-progress 3 / blocked-external 8 / dropped 2 / pending 1 不变、GFM 7 列、无未转义 `|`。
- **脚本变更明细**（`scripts/retrieve_knowledge.py`，401→443 行，diff +45/−3）：
  - 新增常量 `FALLBACK_TOP_K = 3` 与 `RANK_RULE_FALLBACK` =「无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）」（逐字按执行单 §2.1）；既有常量 KEYS/KEY_FIELD/TRACKS/MAIN_TRACK/RANK_RULE_SUBSTR/RANK_RULE_EXACT_FIRST/REPORT_NOTE 逐字节不变。
  - 新增纯函数（标准库、确定性）：`_bigrams`（normalize 后按 `[\W_]+` 清洗去空白/标点/符号/下划线；空→空集、单字→{s}、长度≥2→相邻字符二元组集合）；`_fallback_text_bigrams`（term→term/definition；method_name/scenario→method_name/when_to_use/steps；逐字段取二元组后求并集，避免跨字段拼接产生伪二元组，缺失字段按空串）；`_fallback_search`（查询二元组集空→空候选；overlap=|Q∩T|，覆盖率 |Q∩T|/|Q| 在同一查询下等价于交集数降序；仅保留 overlap>0；按 (-overlap, entry_id) 升序排序取前 3）。
  - `search()` 仅在命中分支前新增降级守卫：exact 与 substr 均为空时返回 `_fallback_search`；normalize/空值 DataError/entries 选择/精确与子串收集循环及命中分支（scenario 返回 sorted(exact+substr) 与 RANK_RULE_SUBSTR；term/method_name 返回 sorted(exact)+sorted(substr) 与 RANK_RULE_EXACT_FIRST）逐字不变；签名保持 (key, value, methods, ontology)。
  - 文案同步：docstring 批次说明追记「降级匹配 T-252，批次 0236」，能力描述行改为「纯标准库、确定性、无外部索引、不调用模型；精确/子串均无命中时使用确定性词面重叠（字符二元组覆盖率）降级匹配取前 3 候选（非语义模型匹配）。」；epilog 匹配语义段补降级匹配说明（字段集、覆盖率降序取前 3、同分 entry_id 升序、rank_rule 记 RANK_RULE_FALLBACK 原文），末行改为「不引外部索引、不调用模型；降级匹配为确定性字符二元组词面重叠（非语义模型匹配）。」；改后 grep「模糊/语义匹配」无输出（rc=1），否定式宣称零残留。
  - 未改 load_methods/load_ontology/load_testset/classify_failure/build_report/format_recall/print_report_human、CLI 参数与输出结构（每查询 {query_id, key, value, matched, rank_rule}；--report --json 仍单个 {results, report} 对象）；无第三方依赖、不调用模型；search 与降级函数不读取 expected/derivation/track（静态 grep 实测无命中）；未新增测试文件；`scripts/README.md`、`AGENTS.md` 未改；测试集/条目/历史 CHANGELOG 未改。
- **复测前后实测（同命令 --testset knowledge/retrieval-testset.jsonl --report，照实填报）**：
  - 改前（基线留档 /tmp/r111-baseline-report.txt）：exact 18/18 = 1.0000；derived 18/18 = 1.0000；paraphrase 0/18 = 0.0000（C1 主口径）；总口径 36/54 = 0.6667；三分键 term 20/30 = 0.6667、method_name 9/9 = 1.0000、scenario 7/15 = 0.4667。
  - 改后（留档 /tmp/r111-after-report.txt）：exact 18/18 = 1.0000；derived 18/18 = 1.0000；paraphrase 15/18 = 0.8333（C1 主口径）；总口径 51/54 = 0.9444；三分键 term 29/30 = 0.9667、method_name 9/9 = 1.0000、scenario 13/15 = 0.8667；main_track_status = 0.8333333333333334（JSON 实测）。
  - 失败清单（3 条，均 paraphrase 档，reason 均「条目文本不含该表述」）：
    - Q-101 [paraphrase] value='工期拿不准时，让专家分别给出最快、最慢和通常情况下的天数，再加权求出平均历时与波动幅度的做法叫什么' expected=M-EST-01 matched=['M-RISK-01']
    - Q-107 [paraphrase] value='东西做完后按事先定好的标准逐条检查，合格就让有签字权的人确认接收；查出的毛病怎么分类处理，修好后还要再查一遍' expected=M-QUAL-01 matched=['M-DEC-01', 'M-EST-01', 'M-PROC-01']
    - Q-112 [paraphrase] value='项目做出来的、能明确指认的具体成果物，每一件都得附带可核查的陈述交代它的进展阶段和接收门槛，这在模型里叫什么' expected=Deliverable matched=['ProjectCharter', 'Actor', 'Assertion']
  - JSON 与人读一致性：--report 人读与 --report --json 各跑一次，54 查询的 matched/rank_rule 与报告全部数值逐项一致；18 条 paraphrase 查询（Q-101–Q-118）全部走降级，rank_rule 均等于 RANK_RULE_FALLBACK 原文「无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）」；Q-001（exact 档）rank_rule 仍为「精确优先，其次子串；组内按 entry_id 升序」（原命中路径排序未变）。
  - 边界实测（留档 /tmp/r111-boundary.txt）：term=Project → matched [Project, ProjectCharter]、精确优先规则原样；scenario=存在不确定性 → [M-EST-01]、子串规则原样；scenario=zzzzqqqqxxxx（零重叠）→ matched [] 且 rank_rule 为 RANK_RULE_FALLBACK、rc=0；term= 空查询 rc=2、stderr「错误: 查询值为空（归一化后）: key=term」；同输入两次运行输出 cmp 一致（确定性）。
  - 哈希对照：改后脚本 sha256 = bbd21bf175a668ddc1983fc7c1230928f305b31657eb8bdbea327286cdac7055（基线 305275758145a9d7b1d72cd5018b78001377a74d0885cfda829624689c1b16a9）；测试集 sha256 仍 9546fcbe2f782abf82990ee1c7ce9abee0f6398af801dd494674d6ce2dc6e4d3；`knowledge/methods/registry-skeleton.md`（f7993b4f…）与 `knowledge/anchored-entries.jsonl`（8d19f4a0…）零改动。
  - **非宣称**：降级召回为候选命中（每查询最多 top-3 候选）；**不宣称 C1 达标、不设阈值、不改 CHARTER、不宣称 M6 出口 2 或 M6 整体 closed**；不把该实测数值当作 T-050 裁定依据之外的门禁；不宣称语义检索能力；规则参数（字段集、二元组、top 3、排序）一旦落码即固定，未按测试集逐条调参、未按查询/条目 ID 或 expected 特判。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 25 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 29 个提交（提交前实测，本批提交后为 30）警告属预期）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——相对基线 `eb94221`（0 错/8 警/372 提示）错误仍 0、警告仍 8、提示零增量；本条新文本行号一律裸 `:NNN`，外部选项单/执行单/报告用裸文件名不带反引号，反引号引用均为仓库内既有文件，未引入行号锚点，措辞避开检查器计划项标记词）；`check_glossary_usage.py`（106 术语、1261 使用位置、27 零使用警告，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `eb94221`、提交信息以「批次 0236：」开头；不打 tag、不 push；`main` 仍 `d82247c`；发布点仍 `v0.9.0` = `9a6d0fa`（`v0.9.0^{commit}`）；`dist/` 为 gitignore 重建产物，不入库（改脚本后按既有流程重建并跑 `--check`）。
- **涉及文件**：`scripts/retrieve_knowledge.py`、`TODO.md`（T-050/T-245 描述列追记 + 末尾新增 T-252）、`CHANGELOG.md`（本条）——恰 3 个。
- **关联**：round111-t050-c1-threshold-options.md；round111-t050-d-retrieval-improve.md；T-050（追记，仍 open）；T-245（追记，仍 open）；T-252（新立并 done）；批次 0235（基线）；执行报告 round111-exec-report.md。

## 批次 0237 — 2026-12-16（第一百一十一轮 L2 复核结论转录：批次 0236 通过 + 观察项 O1–O3 登记，第一百一十二轮）

- **性质**：第一百一十一轮 L2（抽查对账）复核结论转录 + 观察项登记（本批 L3：对象内容零改动，仅 `CHANGELOG.md`；不改 `TODO.md`、不改 `CHARTER.md`/测试集/条目/pins/台账/复核产物）。不落 `basis`（L2 结论不构成 basis）。
- **依据**：第一百一十二轮执行单 round112-r111-l2-review-transcript.md；复核产物 r111-batch0236-l2-retrieval-review.md（通过，复核基线 `b7711c88349a9cbd0d11b1b879d5b73c5c2411cf`）；第一百一十一轮执行单 round111-t050-d-retrieval-improve.md 与执行报告 round111-exec-report.md；PM 已核验侧车哈希一致（`3d27a1ad…1f7a8`）、六要素齐全、`区段：` 全文计数 = 1、结论 `通过`；人类 2026-12-16 裁定 D（T-050 保持 open、CHARTER 不改）。执行方转录前实测：`sha256sum -c` 侧车「成功」（值 3d27a1adbd177d7591dd380c34a9899f4aeb1853baa9439b09d835b0c2e1f7a8），产物 :3/:5/:9/:11/:13 行与六要素逐字比对一致（5/5；:7 sha256 行按 0222/0233 先例以侧车实测值写入），产物「区段：」全文计数 = 1、:13 为「结论：通过。」；开工实测 HEAD `b7711c8`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`——S1/S2 未触发。
- **六要素逐字转录**（sha256 行以侧车实测值写入，其余五行逐字取产物原文）：

```
非同源复核：独立复核会话，未参与批次 0236 的实现、执行、执行单/执行报告撰写，亦未参与 PM 的规则原型设计；仓库全程只读，验证仅在 `/tmp` 副本进行，未修改任何追踪文件、pins 或 basis。
复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r111-batch0236-l2-retrieval-review.md
sha256：侧车 r111-batch0236-l2-retrieval-review.md.sha256 = 3d27a1adbd177d7591dd380c34a9899f4aeb1853baa9439b09d835b0c2e1f7a8，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
复核基线：b7711c88349a9cbd0d11b1b879d5b73c5c2411cf
区段：scripts/retrieve_knowledge.py@b7711c88349a9cbd0d11b1b879d5b73c5c2411cf
结论：通过。
```

- **复核摘要（R1–R8 结论照实转录，关键数值与产物一致）**：
  - R1 基线与提交卫生：HEAD `b7711c88349a9cbd0d11b1b879d5b73c5c2411cf`、父 `eb942214c5954529abd232988b049cf3e347bb24`、工作区干净、提交信息以「批次 0236：」开头、无 Hook-Bypass trailer；`git diff --name-status` 恰 3 个 M（`CHANGELOG.md`、`TODO.md`、`scripts/retrieve_knowledge.py`）；无 tag、`main`=`d82247c…`、`v0.9.0^{commit}`=`9a6d0fa…`；禁改面 0 改动；改后脚本 sha256 `bbd21bf1…dc7055`、测试集 `9546fcbe…6e4d3` 与基线逐字节一致。判读：全部吻合，未触发停点。
  - R2 脚本逐行 diff 审计：净 +45/−3；新增 `FALLBACK_TOP_K = 3`、逐字 `RANK_RULE_FALLBACK` 与 `_bigrams`/`_fallback_text_bigrams`/`_fallback_search`；`search()` 仅当 exact 与 substr 均空时调用降级，原精确/子串收集与命中分支零 −/+ 行、逐字节不变；load_* /classify_failure/build_report/CLI/输出结构未变；旧否定式「无模糊/语义匹配」「不做模糊/语义匹配」已移除；search() 不读 expected/derivation/track，无测试集字面量、无外部依赖/模型。判读：符合执行单精确规格。
  - R3 核心独立复算（不 import 检索脚本的 /tmp 自写脚本 vs CLI 人读/JSON 双跑）：exact 18/18 = 1.0000、derived 18/18 = 1.0000、paraphrase 15/18 = 0.8333、总 51/54 = 0.9444；分歧项 term 29/30、method_name 9/9、scenario 13/15；失败恰为 Q-101（matched=['M-RISK-01']）、Q-107（matched=['M-DEC-01','M-EST-01','M-PROC-01']）、Q-112（matched=['ProjectCharter','Actor','Assertion']）；两次 --json 逐字节一致（sha256 `8140a1d2507ff1a02c07dd24337b9761ff0a49d633570d3d7944e39208a986a3`）；18 条 paraphrase 的 rank_rule 全为 `RANK_RULE_FALLBACK`；抽核 7 条 paraphrase 命中（Q-102/Q-104/Q-106/Q-109/Q-113/Q-116/Q-117）确认排序由交集数降序/同分 entry_id 升序产生；另测 paraphrase 仅看首位 top-1 为 11/18。判读：数值、失败清单、排序机理、确定性全部吻合。
  - R4 口径与纪律：15/18 = 0.8333 为每查询最多 3 候选的候选列表（≤3）条目级召回，**不是 recall@1、不是语义检索能力**；执行报告与 CHANGELOG 0236 已如实限定、未越界；规则参数落码即固定、无按 query_id/expected/track 特判或逐条调参；边界实测（term=Project 保留 `RANK_RULE_EXACT_FIRST`、scenario=存在不确定性 保留 `RANK_RULE_SUBSTR`、零重叠查询空命中且 rank_rule=降级原文、空查询 rc=2、单字查询走降级 rc=0）均符合。判读：口径如实、纪律合格。
  - R5 裁定记录与治理留痕：`TODO.md` 246 行/197 数据行/最大 T-252、按第 7 列 done 108/open 75（基线 done 107/open 75）；T-050/T-245 仍 `open` 且描述列按执行单追记；T-252 为 7 列 M6 `done` 行；`CHARTER.md` 零改动（C1 当前状态原文不变）、无新增 ADR、无 `unusable_at_small_scale` 新增；`CHANGELOG.md` 仅追加批次 0236、无越前宣称。判读：治理留痕准确。
  - R6 门禁与维护期独立自测：门禁 5 条与维护期全套全 rc=0（`test_pm_runtime.py` 174/0；`check_no_raw_material.py` 368 文件/0 错；`check_checker_pins.py` 14 对象/25 未钉扎/快照一致/问题 0；`check_spec_pins.py` 区段 3/已登记 3/复核记录 0/问题 0；`check_ledger_invariant.py` 一致；`check_anchors.py` 0 错/8 警/372 提示、与基线 diff 0 行；`check_glossary_usage.py` 106 术语/1261 位置/0 错/27 警、与基线 diff 0 行；`check_coverage_gate.py` 覆盖矩阵 41/41 样例 69；`checker.py --quiet` 69/69 与 5 扫描全过；`build_dist.py --check` 368 文件逐字节一致、`dist/` 不入库）。判读：独立复测全通过、零增量。
  - R7 执行报告与留档抽核：报告数值/清单/边界/提交元数据与独立复测一致；改前基线 36/54 等一致；/tmp 留档可复现（重跑 JSON sha256 同 `8140a1d2…`）；报告如实披露 PM 执行单基线全哈希笔误（`eb94221459e4…` 为笔误，实际 `eb942214c595…`，短哈希一致）且未掩盖；报告明示「复核级别待 PM 判定、不宣称已复核」。判读：披露完整。
  - R8 综合判读：实现符合精确规格、确定可复现、无按测试集调参/泄漏、治理记录准确、无阻塞缺陷；观察项 O1–O3 非阻塞；结论词 **`通过`**。
- **观察项登记（O1–O3，非阻塞，供后续 T-050 ADR 参考；不改变本轮结论）**：
  - O1（top-3 口径边界，后续 T-050 ADR 必须明确）：本批 15/18 是每查询最多 3 候选的候选列表条目级召回（独立复算 top-1 为 11/18），不是 recall@1 或语义能力。未来 T-050 ADR 须界定候选截断长度、是否按 top-k 判定、以及阈值对应的 k 与统计口径；本批报告/CHANGELOG 已如实限定，未越界。
  - O2（样本内评估性质）：降级规则字段集与 `FALLBACK_TOP_K = 3` 在既有 18 条 paraphrase 测试集上一次设定，本次 15/18 属同一测试集内的候选召回观测值；虽无逐条调参/泄漏，但泛化性未有留出集验证。建议未来定阈值时使用独立留出或预注册查询，避免把样本内候选提升直接外推为泛化能力。
  - O3（词面降级局限，已披露）：3 条失败及部分候选排序显示字符二元组仅反映词面重叠、可能被高频字面误导（如 Q-112 expected Deliverable 而命中 ProjectCharter/Actor/Assertion）。执行报告已明确非语义匹配、不宣称语义检索，属预期边界而非缺陷。
- **口径声明**：本批仅转录 L2 结论与观察项；**不宣称 C1 达标、不设阈值、不改 `CHARTER.md`、不宣称 M6 出口 2 或 M6 整体 closed、不宣称语义检索能力**。15/18 = 0.8333 仅为 top-3 候选条目级召回候选值，C1 主口径 paraphrase 阈值仍归 T-050（人类责任方，2026-12-16 裁定 D 暂缓定值、先改检索）；T-050 与 T-245 保持 `open`，T-252 保持已登记 `done`。本批不落 `basis`、不动 `scripts/checker-pins.json`/`scripts/spec-pins.json`/`scripts/no-review-declarations.json`、不改 `TODO.md`、不动复核产物与侧车（转录前后哈希一致）。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（368 个跟踪文件，D 26/O 30/P 141/C 171，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 25 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 30 个提交（提交前实测，本批提交后为 31）警告属预期）；`check_anchors.py`（140 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——相对基线 `b7711c8`（0 错/8 警/372 提示）错误仍 0、警告不增、提示零增量，输出与基线逐行 diff 为空；本条新文本行号一律裸 :NNN，外部执行单/复核产物/报告文件名用裸文本不带反引号，反引号引用均为仓库内既有路径/标识符，措辞避开检查器计划项标记词）；`check_glossary_usage.py`（106 术语、1261 使用位置、27 零使用警告均为既有，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（368 个文件，file_count=367，提交后复核 source_commit=本提交）。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `b7711c8`、提交信息以「批次 0237：」开头；不打 tag、不 push；`main` 仍 `d82247c`；发布点仍 `v0.9.0` = `9a6d0fa`（`v0.9.0^{commit}`）；`dist/` 为 gitignore 重建产物，不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致：产物 3d27a1ad…1f7a8、侧车 a4c6f668…9757da）。
- **涉及文件**：`CHANGELOG.md`（仅末尾追加本条）——恰 1 个。
- **关联**：第一百一十二轮执行单 round112-r111-l2-review-transcript.md（L3）；复核产物 r111-batch0236-l2-retrieval-review.md（通过）；第一百一十一轮 L2 复核单 round111-l2-retrieval-review-assignment.md；第一百一十一轮执行单 round111-t050-d-retrieval-improve.md 与执行报告 round111-exec-report.md；批次 0236（被复核对象）；人类裁定 D 选项单 round111-t050-c1-threshold-options.md；T-050（open，不动）、T-245（open，不动）、T-252（done，不动）；观察项 O1–O3；执行报告 round112-exec-report.md。

## 批次 0238 — 2026-12-16（T-050 人类裁定路径 A：ADR-0040 accepted + CHARTER C1 阈值/口径落定 + 3 条 unusable_at_small_scale 标记 + 机械检查；第一百一十四轮）

- **性质**：治理落定（立法文件当前状态修改 + accepted ADR + 知识条目状态标记）+ 新增维护期检查脚本 + 机器基线重生成（补单授权）。改动 **10 路径**（逐条见「涉及文件」）；新增 ADR-0040；不改 `ROADMAP.md`/`CONSTITUTION.md`/`GLOSSARY.md`/`SOURCE_LEDGER.md`/`knowledge/retrieval-testset.jsonl`/schema/两 pins/`.githooks` 下钩子/`scripts/no-review-declarations.json`；`GLOSSARY.md` 零 diff；不落 basis；正常单提交（不使用 `--no-verify`、无 Hook-Bypass trailer）；**待第一百一十四轮同号 L1 非同源复核**。
- **依据**：人类责任方 2026-12-16 第 113 轮选项单裁定路径 A（原文「A：口径甲+0.9（推荐）」）与配套程序包同意；选项单 round113-t050-c1-threshold-options-v2.md；第 113 轮执行报告；本轮执行单 round114-t050-path-a-adr-charter.md 与执行补单 round114-supplement-glossary-regen.md；第 111 轮 L2 复核产物 r111-batch0236-l2-retrieval-review.md（结论 `通过`，观察项 O1–O3）；开工基线实测（HEAD `8f2f078`、工作区空、钩子 `.githooks`、各文件哈希、基线检索报告与状态计数均一致，S1/S2 未触发）。执行中曾触发停点 S4+S3 并保全现场（见执行报告 round114-exec-report.md 停点记录），PM 核验后以补单授权续作。
- **补单授权与唯一一次 --write**：依 round114-supplement-glossary-regen.md 授权（允许面 9→10 路径，新增 `knowledge/glossary-usage.json`），恰好一次运行 `python3 scripts/check_glossary_usage.py --write`（rc=0）。基线 diff 证明：术语键集合仍 106、位置总数仍 1261、逐术语 (file, form) 多重集完全相同，仅行号位移——AGENTS.md 19 条、knowledge/methods/registry-skeleton.md 11 条、scripts/README.md 2 条，合计 32（位移 +1 共 30 条、+2 共 2 条）；numstat 32 增 32 删；`GLOSSARY.md` diff 为空。对账：执行报告 §5.2 的 registry 8 为检查器「陈旧位置」错误行数（3 处旧位置位移后原行号处仍含其他登记术语使用，不报错误），实际位移 11 条；无术语/文件/形态/位置数变化，非 S4。重生成后重跑 `check_glossary_usage.py` rc=0（106 术语/1261 位置/0 错误/27 警告）。未运行第二次 --write，未运行其他任何脚本的 --write。
- **人类裁定记录**：ADR-0040 决策者=人类责任方、裁定行逐字「2026-12-16 人类责任方：A：口径甲+0.9（推荐）」；阈值 0.9、口径甲（paraphrase 档 top-3 候选条目级召回）；15/18 = 0.8333 < 0.9 严格判定未达标；标记 3 条；不宣称 C1 达标、不宣称 M6 closed；配套程序包逐项落地（标记落点/机械检查在 ADR 与执行单定形、决策者/裁定行按人类责任方记录、T-253/T-254 登记并入 ADR 跟进清单、不宣称 M6 closed）。
- **ADR-0040**：新建 accepted；六强制字段与裁定行齐全；12 条合格性清单自查逐条通过（见执行报告）；affected_files 10 路径与 `git show --numstat` 逐路径一致；替代方案 B/C/D 各带拒绝理由；背景/决定/结果/跟进/钉扎面与 L1 复核要求齐全；理由只记 ADR，本条不重复叙述「为什么」。
- **CHARTER C1 变更**：仅 C1「当前状态」一行改写（阈值 0.9、口径甲 paraphrase 档 top-3 候选条目级召回、实测 15/18 = 0.8333 未达标、`M-EST-01`/`M-QUAL-01`/Deliverable 3 条标记 `unusable_at_small_scale`、ADR 引用、T-253/T-254 跟进说明）；承诺句与检查句逐字未改；`git diff 8f2f078..HEAD -- CHARTER.md` 恰 1 增 1 删。
- **标记落点**：`knowledge/anchored-entries.jsonl` 仅 Deliverable 行追加 `"status":"unusable_at_small_scale"`（16 行仍合法 JSON，其余 15 行逐字节不变，grep 计数 1，带 status 键集合 = {Deliverable}）；`knowledge/methods/registry-skeleton.md` 仅 `M-EST-01`、`M-QUAL-01` 两表各追加一行 `status` 标记（2 增 0 删，grep 计数 2，方法条目仍 8 条）；不改 schema（已有 `status` 字段）、不改检索匹配语义；6 个未入 paraphrase 测试集的本体条目不在本次判定/标记范围，保持无标记；改后检索复测三档与失败清单与基线完全一致。
- **机械检查**：新增 `scripts/check_unusable_at_small_scale.py`（维护期、非门禁、不进 pins、不接钩子）；纯标准库、只读、确定性；`THRESHOLD=0.9`/`MAIN_TRACK="paraphrase"`/`MARKER="unusable_at_small_scale"`；子进程复用 `retrieve_knowledge.py` 同一确定性检索与同一命中判定，按 expected 聚合条目级召回实算 flagged（无硬编码）；退出码 0 通过/1 不一致/2 解析或调用失败；实跑 rc=0（paraphrase 15/18 = 0.8333，flagged = marked = ['Deliverable','M-EST-01','M-QUAL-01']，missing/extra 空，CHARTER 一致）；探针临时删除 M-EST-01 的 status 行 → rc=1 且 missing=['M-EST-01']，测后字节级还原（sha256 校验通过、零残留）；`scripts/README.md` 维护期表恰加 1 行、`AGENTS.md` 目录树恰加 1 行，其余行不变。
- **TODO 变更**：T-050、T-245 结案为 `done`（描述列追加人类裁定记录、第 7 列改批次 0238 证据）；新增 T-253（C1 留出集验证，回应 O2）、T-254（C1 检索降级改进，回应 O2/O3），均 `open`；行数 246→248、数据行 197→199、done 108→110、open 75 不变、最大编号 T-254；7 列格式全部合法。
- **实测（改后最终值）**：检索复测 rc=0 且与基线报告逐行 diff 为空——exact 18/18 = 1.0000、derived 18/18 = 1.0000、paraphrase 15/18 = 0.8333、总 51/54 = 0.9444；失败仍 Q-101（expected M-EST-01，matched M-RISK-01）、Q-107（expected M-QUAL-01，matched M-DEC-01/M-EST-01/M-PROC-01）、Q-112（expected Deliverable，matched ProjectCharter/Actor/Assertion）；`knowledge/retrieval-testset.jsonl` sha256 仍 9546fcbe2f782abf82990ee1c7ce9abee0f6398af801dd494674d6ce2dc6e4d3。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（370 个跟踪文件，D 26/O 30/P 142/C 172，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 31 个提交（提交前实测，本批提交后为 32）警告属预期）；`check_anchors.py`（141 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——相对基线错误/警告/提示总数零增量，提示行号位移已逐条溯源至三处中插行与新增 ADR；本条新文本不用行号锚点，外部单据/报告文件名裸写，反引号引用均为仓库内既有路径）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告，rc=0；补单授权唯一一次 --write 重生成后复核与基线一致，`GLOSSARY.md` 零 diff）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（370 个文件、file_count=369；提交后按补单复核重建并 --check，读数见执行报告）；`dist/` 为 gitignore 重建产物，不入库；新脚本 rc=0。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **非宣称口径**：不宣称 C1 达标、不设 M6 closed、不宣称语义检索能力、不宣称 L1 已复核；15/18 = 0.8333 为当前测试集样本内 top-3 候选条目级召回观测值（观察项 O2）；检索为确定性词面重叠降级（观察项 O3）；`unusable_at_small_scale` 标记与 CHARTER 变更**待第一百一十四轮同号 L1 非同源复核**，未复核前不宣称标记生效。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `8f2f078`、提交信息以「批次 0238：」开头；不打 tag、不 push；`main` 仍 `d82247c`；发布点仍 `v0.9.0` = `9a6d0fa`（`v0.9.0^{commit}`）。
- **涉及文件**：`adr/0040-c1-threshold-and-unusable-marking.md`（新建）、`CHARTER.md`、`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`、`scripts/check_unusable_at_small_scale.py`（新建）、`scripts/README.md`、`AGENTS.md`、`TODO.md`、`CHANGELOG.md`（本条）、`knowledge/glossary-usage.json`（补单授权重生成）——恰 10 个。
- **关联**：第 113 轮选项单 round113-t050-c1-threshold-options-v2.md（人类裁定 A）；本轮执行单 round114-t050-path-a-adr-charter.md 与执行补单 round114-supplement-glossary-regen.md；执行报告 round114-exec-report.md（含停点 S4+S3 记录与补单完成记录）；r111-batch0236-l2-retrieval-review.md（观察项 O1–O3）；T-050（`done`）、T-245（`done`）、T-253（新立 `open`）、T-254（新立 `open`）；批次 0237（基线）；ADR-0040。

## 批次 0239 — 2026-12-16（第一百一十四轮 L1 复核结论转录：批次 0238 通过 + 观察项 O1–O3 登记，第一百一十五轮）

- **性质**：第一百一十四轮 L1（非同源）复核结论转录 + 观察项登记（本批 L3：对象内容零改动，仅 `CHANGELOG.md`；不改 `TODO.md`、不改 `CHARTER.md`/`adr/0040-c1-threshold-and-unusable-marking.md`/知识条目/`knowledge/glossary-usage.json`/测试集/pins/台账/复核产物）。不落 `basis`（本批不涉钉扎面）。
- **依据**：第一百一十五轮执行单 round115-r114-l1-review-transcript.md；复核产物 r114-batch0238-l1-review.md（通过，复核基线 `4396dcea1ea2459146de807281454d86e7a4a91d`）；第一百一十四轮执行单 round114-t050-path-a-adr-charter.md、执行补单 round114-supplement-glossary-regen.md 与执行报告 round114-exec-report.md；批次 0238（被复核对象）；人类 2026-12-16 第 113 轮选项单裁定路径 A（原文「A：口径甲+0.9（推荐）」）。执行方转录前实测：`sha256sum -c` 侧车「成功」（值 448dd75b778cc88fe8ef8a0428b894d46ca4fe10aab96438bbf9d0241cabd384 = 产物实算 sha256 = 侧车登记值），产物六要素行齐全且与执行单规定文本逐字一致（sha256 行按 0222/0233/0237 先例以侧车实测值写入，侧车文件名裸写），产物区段行全文计数 = 1、结论行为「结论：通过。」；开工实测 HEAD `4396dcea`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`——S1/S2 未触发。
- **六要素逐字转录**（sha256 行以侧车实测值写入，其余五行逐字取产物原文）：

```
非同源复核：独立复核会话，未参与批次 0238 的执行、执行单/补单/执行报告撰写，亦未参与第 113 轮选项单编制；仓库全程只读，验证与探针仅在 `/tmp` 副本进行，未修改任何追踪文件、pins、basis、TODO 或 CHANGELOG，未运行任何 `--write`，未 commit/tag/push。
复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r114-batch0238-l1-review.md
sha256：侧车 r114-batch0238-l1-review.md.sha256 = 448dd75b778cc88fe8ef8a0428b894d46ca4fe10aab96438bbf9d0241cabd384，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
复核基线：4396dcea1ea2459146de807281454d86e7a4a91d
区段：批次 0238（adr/0040-c1-threshold-and-unusable-marking.md@4396dcea1ea2459146de807281454d86e7a4a91d）
结论：通过。
```

- **复核摘要（R1–R6 结论照实转录，关键数值与产物一致）**：
  - R1 基线与提交卫生：HEAD `4396dcea1ea2459146de807281454d86e7a4a91d`、父 `8f2f078893c749c823c808b8ef610e6fad94f2ff`、工作区干净；提交信息以「批次 0238：」开头、无 Hook-Bypass trailer、无 tag、`main`=`d82247c8…`、`v0.9.0^{commit}`=`9a6d0fac…`；`git diff --name-status` 为 8 M + 2 A（10 路径：`AGENTS.md`、`CHANGELOG.md`、`CHARTER.md`、`TODO.md`、`adr/0040-c1-threshold-and-unusable-marking.md`、`knowledge/anchored-entries.jsonl`、`knowledge/glossary-usage.json`、`knowledge/methods/registry-skeleton.md`、`scripts/README.md`、`scripts/check_unusable_at_small_scale.py`），numstat 逐项与第一百一十四轮执行单一致；`git ls-files`=370、`dist/` 不追踪；禁改面 diff 0 行、`GLOSSARY.md` 单独 diff 0 行；测试集哈希前后均 9546fcbe2f782abf82990ee1c7ce9abee0f6398af801dd494674d6ce2dc6e4d3。判读：全部吻合，未触发停点。
  - R2 ADR-0040 合格性（12 条逐条通过）：强制字段齐全、裁定行逐字「2026-12-16 人类责任方：A：口径甲+0.9（推荐）」与选项单一致；affected_files 恰 10 条与 numstat 一致、全文无「9 路径」类旧计数；替代方案 B/C/D 各带拒绝理由；T-253/T-254 `open`、T-050/T-245 `done`、T-248 不在范围；结果正负面与边界如实（15/18 未达 0.9、O2 样本内观测、O3 确定性词面降级而非语义检索、6 个未入 paraphrase 本体条目不在判定与标记范围、未复核前不宣称达标/生效/M6 closed）；理由只记 ADR、不引新来源/术语；10 路径均不在两 pins、不改 `.githooks`、新脚本非门禁不进 pins 不接钩子；无越前宣称。判读：12 条全部通过。
  - R3 公共面独立核验：CHARTER 仅 C1「当前状态」1 增 1 删、承诺句与检查句逐字未改，新行与执行单期望文本逐字相等（含 0.9、`paraphrase` 档 18 条目各 1 条查询/前 3 候选、15/18=0.8333、未达阈值、3 条标记、ADR 路径、T-253/T-254）。标记落点：`knowledge/anchored-entries.jsonl` 16 行合法、仅 Deliverable 追加 `status`、其余 15 行逐字节不变、带 status 集合={Deliverable}；`knowledge/methods/registry-skeleton.md` 8 方法不变、仅 `M-EST-01` 与 `M-QUAL-01` 各 +1 行 status、移除该两行后与基线逐字节相同；6 个未入 paraphrase 本体条目（HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord）无标记属预期。检索不变性：`scripts/retrieve_knowledge.py`（--testset knowledge/retrieval-testset.jsonl --report）rc=0，exact 18/18、derived 18/18、paraphrase 15/18=0.8333、总 51/54=0.9444；失败清单 Q-101（expected M-EST-01，matched ['M-RISK-01']）、Q-107（expected M-QUAL-01，matched ['M-DEC-01','M-EST-01','M-PROC-01']）、Q-112（expected Deliverable，matched ['ProjectCharter','Actor','Assertion']）。机械检查脚本：逐行审读无硬编码 flagged、无条目名特判、无测试集字面量；按 track=paraphrase 与 expected 聚合实算条目级召回、严格 < 0.9 判未达；HEAD 实跑 rc=0（flagged=marked=['Deliverable','M-EST-01','M-QUAL-01']、missing/extra 空、CHARTER 一致）；7 个 `/tmp` 副本探针（p1 删除 M-EST-01 status→rc=1 missing ['M-EST-01']；p2 拼写错误→rc=1；p3 重复 status 行→rc=1；p4 阈值 0.5→rc=0 flagged 不变；p5 阈值 0.0→rc=1 flagged [] extra 三元素；p6 删除检索脚本→rc=2；p7 CHARTER 0.9 改 0.8→rc=1）。glossary 基线：独立重算确认 106 术语、1261/1261 位置、逐术语 (file, form) 多重集完全相同；行号变化 32 条（AGENTS.md 19、registry-skeleton.md 11、scripts/README.md 2；+1 共 30、+2 共 2）；在 `/tmp` 按生成器逻辑重算 payload 与提交文件逐字节相等；`GLOSSARY.md` diff 为空；`check_glossary_usage.py` rc=0（106/1261/0 错/27 警）。TODO/CHANGELOG：`TODO.md` 248 行/199 数据行/最大 T-254、done 110/open 75，仅 T-050/T-245/T-253/T-254 四行变化且无「已复核/已生效」正面宣称；`CHANGELOG.md` 仅末尾 +19 行、历史前缀逐字节不变、不越前宣称；AGENTS/scripts/README 各 +1 行。判读：公共面全项吻合。
  - R4 门禁与维护期独立自测：门禁 5 条全 rc=0（`test_pm_runtime.py` 174/0；`check_no_raw_material.py` 370 文件 D26/O30/P142/C172、0 错；`check_checker_pins.py` 14 对象/26 未钉扎/快照一致/问题 0；`check_spec_pins.py` 3/3/0/0；`check_ledger_invariant.py` 一致）；维护期全 rc=0（`check_state.py` 领先 v0.9.0 32 提交属预期；`check_anchors.py` 141 md/0 错/8 警/372 提示、相对基线仅新增 ADR 致 md 140→141 与行号 +1、无新增错/警/提示；`check_glossary_usage.py` 106/1261/0/27；`check_three_table.py` A.2 指纹 `c4297dd2671d`；`check_coverage_gate.py` 41/41/问题 0；`test_coverage_gate.py` 4 负例全阻断；`check_ledger_landings.py` 13 条目/12 active/0 错/1 既有警；`check_method_registry.py` 17 PASS；`check_method_p6.py` 27 PASS；`test_method_consistency.py` 5/5；`test_method_p6.py` 4/4；`check_gap_ledger.py` 29 条 open 8/closed 21；`checker.py --quiet` 69/69 与 5 扫描全过；`build_dist.py --check` 370 文件一致；新脚本 rc=0）。判读：独立复测全通过。
  - R5 执行报告与补单披露一致性：round114-exec-report.md 保留原停点快照并在末节追加补单完成状态，信息完整无矛盾；补单授权与唯一一次 `--write` 及 diff 形态独立复算吻合；报告自报关键数值与复核方实测一致；报告与 CHANGELOG 均明示待同号 L1 复核、未越前宣称。
  - R6 观察项与最终判定：阻塞缺陷无；观察项 O1–O3 非阻塞（见下）；源工作树未被复核改动、探针副本已清理、未运行任何 `--write`、未 commit/tag/push；结论词 **`通过`**。复核明示其结论仅为对批次 0238 落盘物与机械检查的复核，不构成 C1 达标、M6 closed 或语义检索能力的判断。
- **观察项登记（O1–O3，非阻塞；不改变本轮结论）**：
  - O1（ADR 负面结果句措辞含混，后续文字勘误建议）：ADR-0040 负面结果句「6 个本体条目中 Actor 以外未入测试集者不在本次判定与标记范围」措辞含混且与实际不符——6 个未入 paraphrase 本体条目为 HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord，不含 Actor（Actor 已覆盖 1/1）。该句与执行单原文一致，标记集合实算正确；建议后续文档维护勘误，不需回退本批。
  - O2（执行报告结构易误读，后续文字勘误建议）：执行报告采用「停点快照 + 补单追加」结构，标题与前部小节仍保留「未提交/9 路径」历史状态，以末节最终 10 路径/已提交为准；建议后续报告注明最终态以免误读，非阻塞、不需回退本批。
  - O3（机械检查 CHARTER 校验为最小覆盖，后续文字勘误建议）：新脚本 check_charter() 按执行单最小条件做实际行定位 + 0.9/MARKER/flagged 条目 ID 子串校验，未校验 15/18 数值与 T-253/T-254 文本；符合执行单规格，属最小覆盖而非全文本核对，非阻塞、不需回退本批。
- **口径声明**：本批仅转录 L1 复核结论与观察项；**不宣称 C1 达标、不宣称 M6 closed、不宣称语义检索能力、不改 `CHARTER.md` 与 ADR-0040、不改知识条目与 glossary 基线**。批次 0238 的 L1 非同源复核已完成且结论为通过；15/18 = 0.8333 仍为当前测试集样本内 top-3 候选条目级召回观测值（观察项 O2）、检索为确定性词面降级（观察项 O3）；T-253、T-254 保持 `open`，T-050、T-245 保持已登记 `done`。本批不落 `basis`、不动 `scripts/checker-pins.json`/`scripts/spec-pins.json`/`scripts/no-review-declarations.json`、不改 `TODO.md`、不动复核产物与侧车（转录前后哈希一致）。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（370 个跟踪文件，D 26/O 30/P 142/C 172，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 32 个提交（提交前实测，本批提交后为 33）警告属预期）；`check_anchors.py`（141 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——相对基线 `4396dcea`（0 错/8 警/372 提示）错误仍 0、警告不增、提示零增量，输出与基线逐行 diff 为空；本条新文本不用行号锚点，外部执行单/复核产物/报告文件名用裸文本不带反引号，反引号引用均为仓库内既有路径/标识符）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`build_dist.py` 重建 + `--check` rc=0（370 个文件、file_count=369；提交后复核重建并 --check，source_commit=本提交）；`dist/` 为 gitignore 重建产物，不入库；新脚本 `scripts/check_unusable_at_small_scale.py` rc=0。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `4396dcea`、提交信息以「批次 0239：」开头；不打 tag、不 push；`main` 仍 `d82247c`；发布点仍 `v0.9.0` = `9a6d0fa`（`v0.9.0^{commit}`）；`dist/` 不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致：产物 448dd75b…abd384、侧车 d05c3e2d…10a06e）。
- **涉及文件**：`CHANGELOG.md`（仅末尾追加本条）——恰 1 个。
- **关联**：第一百一十五轮执行单 round115-r114-l1-review-transcript.md（L3）；复核产物 r114-batch0238-l1-review.md（通过）；第一百一十四轮 L1 复核单 round114-batch0238-l1-review-assignment.md；第一百一十四轮执行单 round114-t050-path-a-adr-charter.md、执行补单 round114-supplement-glossary-regen.md 与执行报告 round114-exec-report.md；批次 0238（被复核对象）；人类裁定 A 选项单 round113-t050-c1-threshold-options-v2.md；T-050（done，不动）、T-245（done，不动）、T-253（open，不动）、T-254（open，不动）；观察项 O1–O3；执行报告 round115-exec-report.md。

## 批次 0240 — 2026-12-16（O1 文字勘误与收口维护：ADR-0040 勘误补记 + T-255 登记关闭，第一百一十六轮；L3 免复核）

- **性质**：L3 免复核（勘误注记 + TODO/CHANGELOG 登记；不改决定、阈值、口径、标记集合、affected_files、判定语义与治理条款；不落 `basis`）。改动恰 3 路径（见「涉及文件」）。
- **依据**：当前轮执行单 round116-o1-errata-closeout.md；第一百一十四轮 L1 非同源复核产物 r114-batch0238-l1-review.md（通过）观察项 O1（非阻塞，建议后续文档维护勘误）；批次 0239（复核结论转录）；人类指示「先做 O1 文字勘误 + 小收口维护」。开工实测：HEAD `cba5e994a6c2996b2b0c23fc091daf3453dd912e`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`；三文件与测试集哈希/行数/最大编号均与执行单开工基线一致（ADR sha256 4eb58cb9…、60 内容行且末行无换行符；TODO sha256 20514cea…、248 行/199 数据行/最大 T-254、done 110/open 75；CHANGELOG sha256 dc615111…、1671 行、末条批次 0239；测试集 sha256 9546fcbe…）——S1/S2 未触发。
- **执行单偏差与人类裁定（留痕）**：执行单 §1 与 V1 预期追加后「60→67 行、+7/−0」，但同节逐字模板实为 3 行小节（标题 + 空行 + 1 条列表），按模板追加后实际 64 行、`git diff --numstat` 为 5 增 1 删（原文末行本无换行符，追加后该行补上换行符、内容逐字不变），两处自相矛盾。执行方停点上报后，人类责任方 2026-12-16 裁定选项 A「按模板执行并留痕」：以逐字模板为准；原 60 行内容逐字不变、仅末行补换行符；CHANGELOG 与执行报告如实记录该偏差与裁定；V1 按「模板逐字一致 + 原文内容不变」判读。本批照此执行。
- **变更明细**：`adr/0040-c1-threshold-and-unusable-marking.md` 仅文末追加「勘误补记」1 节（原 60 行内容逐字不变，前 60 行与父版本逐行比对内容为空 diff；补记要点：实际 6 个未入 paraphrase 测试集的本体条目为 HumanActor、LegalEntity、AIActor、Contract、ProjectCharter、TailoringRecord，不含 Actor——Actor 属测试集 18 个条目之一、已有覆盖；状态、裁定行、决定、阈值 0.9、口径甲、标记集合 3 条与 affected_files 逐字不变；第一百一十四轮 L1 复核「通过」结论与批次 0239 转录不受影响；补记中条目名与 paraphrase 裸文本无反引号，无新术语/新来源/行号锚点）。`TODO.md` 仅末尾追加 T-255 一行（`done`，回应观察项 O1；行数 248→249、数据行 199→200、最大编号 T-254→T-255、done 110→111、open 75 不变；全部 200 数据行 7 列且状态列以反引号状态词开头；仅 T-255 新增，其他行零改动，前 248 行与父版本 diff 为空）。`CHANGELOG.md` 本条（仅末尾追加，历史条目逐字节不动）。
- **未改与保留观察**：观察项 O2（历史执行报告结构）、O3（`scripts/check_unusable_at_small_scale.py` 的 CHARTER 校验最小覆盖）本轮不改，保留观察，后续按 T-253/T-254 等轮次处理；T-253/T-254 仍 `open`；T-050/T-245 仍 `done`；`CHARTER.md`、知识条目、`scripts/**`、`GLOSSARY.md`、`knowledge/glossary-usage.json`、测试集、pins、复核产物与侧车零改动；本轮不改脚本、不改历史报告、不改复核产物；未运行任何 `--write`。
- **非宣称口径**：不宣称 C1 达标、不宣称 M6 closed、不宣称语义检索能力、不宣称标记效力扩张；15/18 = 0.8333 仍为当前测试集样本内 top-3 候选条目级召回观测值（观察项 O2）、检索为确定性词面重叠降级（观察项 O3）；本轮仅更正文字描述，不改变任何治理判定。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（370 个跟踪文件，D 26/O 30/P 142/C 172，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 33 个提交（提交前实测，本批提交后为 34）警告属预期）；`check_anchors.py`（141 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——输出与基线逐行 diff 为空，零增量；本条与补记新文本不用行号锚点，外部执行单/复核产物/报告文件名裸写，反引号引用均为仓库内既有路径）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_unusable_at_small_scale.py` rc=0（flagged=marked=['Deliverable','M-EST-01','M-QUAL-01']、missing/extra 空、CHARTER 一致）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0 且与基线报告逐行 diff 为空（exact 18/18 = 1.0000、derived 18/18 = 1.0000、paraphrase 15/18 = 0.8333、总 51/54 = 0.9444；失败仍 Q-101/Q-107/Q-112）；测试集 sha256 前后一致（9546fcbe…）；`build_dist.py` 重建 + `--check` rc=0（370 个文件、file_count=369；提交后复核重建并 --check，source_commit=本提交）；`dist/` 为 gitignore 重建产物，不入库。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `cba5e994`、提交信息以「批次 0240：」开头；不打 tag、不 push；`main` 仍 `d82247c8…`；发布点仍 `v0.9.0` = `9a6d0fac…`（`v0.9.0^{commit}`）；`dist/` 不入库。
- **涉及文件**：`adr/0040-c1-threshold-and-unusable-marking.md`（仅文末追加勘误补记，numstat 5 增 1 删，删行为原末行补换行符）、`TODO.md`（仅末尾追加 T-255，1 增 0 删）、`CHANGELOG.md`（仅末尾追加本条）——恰 3 个。
- **关联**：第一百一十六轮执行单 round116-o1-errata-closeout.md（L3）；复核产物 r114-batch0238-l1-review.md（通过，观察项 O1）；批次 0238（勘误对象 ADR 与标记落点所在批）/0239（复核转录）/0240（本批）；T-255（新增并关闭 `done`）；T-253/T-254（`open`，不动）、T-050/T-245（`done`，不动）；观察项 O1–O3；执行报告 round116-exec-report.md（含执行单偏差与人类裁定 A 留痕）。

## 批次 0241 — 2026-12-16（T-253 留出集验证阶段一：留出集预注册落盘 + 只读复测，第一百一十七轮；L3 免复核）

- **性质**：L3 免复核（验证证据落盘与登记：留出集预注册冻结 + 机器基线行号重生成 + 数据区准入登记 1 行；不改判定逻辑/原因码/verdict/判定列/样例期望，不触两 pins，不改治理条款/标记集合/CHARTER/ADR/TODO/检查器脚本；不落 `basis`）。改动恰 5 路径（见「涉及文件」）。本条只写预注册与校验事实，不含留出集复测结果。
- **预注册声明**：留出集名称与路径 `knowledge/holdout-testset.jsonl`（新建，18 行）。覆盖 18 个条目各 1 条查询，口径甲同一覆盖面（8 方法 + 10 本体）：方法 M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01；本体 Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject（query_id H-001…H-018 与 expected 固定，不得重排/增删）。口径甲 = paraphrase 档条目级召回（18 个条目各 1 条查询、每查询取前 3 候选）；阈值 0.9；达标判据 hit/18 ≥ 0.9，严格 < 0.9 判未达。唯一指定复测命令 `scripts/retrieve_knowledge.py --testset knowledge/holdout-testset.jsonl --report --json`。冻结承诺：本文件落盘后只增不改；后续任何修正须人类裁定另立批次并保留旧版哈希。复测结果不入本批；复评标记集合与改写 CHARTER.md C1 当前状态另立轮次且走 L1。
- **撰写来源与独立性**：留出集查询由非同源独立撰写子代理会话产出（无前序上下文的全新会话，非本轮执行/复核/测试集撰写参与方，未参与第 111–114 轮检索改进与阈值裁定）；撰写时间 2026-12-16（Asia/Shanghai）。只读清单仅 GLOSSARY.md、knowledge/anchored-entries.jsonl、knowledge/methods/registry-skeleton.md 三文件；明确未读既有 paraphrase 测试集、scripts/ 检索脚本实现与降级规则、历史报告/执行单/复核产物/失败清单、CHANGELOG/TODO/adr 及 2026-12-10 既有产物；依据范围仅 18 条目公开定义字段（方法 when_to_use/steps/inputs/outputs，本体 definition/relations）。交接文件 `/home/wgz/projects/skills/2026-12-10/holdout-r117/queries.jsonl`（18 行/7624 字节，sha256 273506e699ec5f07959f50c6d80854c4d7e29e324efc3c20c97fcb94a5947310）与 source-note.md（13 行，sha256 499a23c38f2203e3180dbf1ae8f2d81658aafb5f0d57f724f3d9018c56e0d1a2，含 2026-12-16 对 H-006/H-008 因首次旧集 LCS 9/7 超限而重写的修订记录）。执行方仅做字段级全等转录与机械校验，未撰写或改写任何查询值与预期；impasse=0。
- **机械校验实测（§2 五项，18/18 PASS，impasse=0）**：仅用 /tmp 临时脚本，NFKC 与 NFKC+casefold 双形态取严，未新增 scripts 文件。1 条目子串校验 PASS（18 条 value 均非 expected 条目任一字段文本子串）；2 条目 LCS≤4 PASS（含标点口径最大 4，H-001 vs M-EST-01「、最可能」；去标点口径最大 3，H-001 vs M-EST-01「最可能」）；3 编号/条目名泄漏 PASS（18 条均无 M-[A-Z]+-\d{2} 形态、均不含 expected 条目名）；4 旧集 paraphrase 18 条 LCS≤6 且不全等 PASS（新加项；含标点口径最大 6，两对 H-007↔Q-107「检查,合格就」、H-015↔Q-115「的最小颗粒,」；去标点口径最大 5，H-003 vs Q-103；无任何全等）；5 结构校验 PASS（18 行均可解析、恰 6 字段、键序 query_id/key/value/expected/derivation/track、H-001…H-018 行序一致、expected/key 与规格表逐行相等、track 全为 paraphrase、无重复 query_id）。第 1–3 项沿用批次 0218 先例标准。双口径通过/失败结论完全一致（全过、impasse=0），与 PM 预检差异仅由标点是否计入 LCS 造成，已留痕，无 S3。
- **文件信息**：`knowledge/holdout-testset.jsonl` 18 行、7624 字节、末尾单个换行，sha256 273506e699ec5f07959f50c6d80854c4d7e29e324efc3c20c97fcb94a5947310（与外部 queries.jsonl 逐字节相同，字段值 0 差异）；`AGENTS.md` 仅目录树 knowledge/ 区段 retrieval-testset.jsonl 行后插 1 行（+1/−0，其余逐字节不动），545→546 行，插后 sha256 d2beab467e4bae1f8af639c37bbeb9d362a6d1cdf4e1308d63d07d10c48e4950；`CHANGELOG.md` 本条（仅末尾追加，历史逐字节不动）。
- **改动面与两次经授权 --write（补单一 + 补单二）**：改动面 5 路径（knowledge/holdout-testset.jsonl、AGENTS.md、CHANGELOG.md、knowledge/glossary-usage.json、spec/ACCESS_ZONES.md）。依第一百一十七轮执行补单一授权运行第一次 `check_glossary_usage.py --write`（AGENTS.md 插行致基线 19 个位置行号 +1）；依补单二授权运行第二次（累计恰好两次）`check_glossary_usage.py --write`（ACCESS_ZONES.md 登记插行致基线 5 个位置行号 +1）。两次累计相对父版本 ad8881c5 的基线 diff 恰为 24 处纯行号位移（AGENTS.md 19 处 +1、spec/ACCESS_ZONES.md 5 处 +1，行 121/122/123/124/135 各 +1），术语键 106、位置总数 1261、逐术语 (file,form) 集合完全不变，GLOSSARY.md 零 diff；无第三次 --write、无其他 --write、未手改基线。授权来源与法规依据只记事实：AGENTS.md 维护期条款「新增/删除/移动文件或改行后必须 --write 并与改动同批提交」；spec/ACCESS_ZONES.md §4.3「数据区新文件还必须同时登记进第 2 节」、§4.2「不得先提交后登记」、§2「未登记即 RM-SCHEMA，不降级为按文本扫描（D-1）」；先例批次 0218（retrieval-testset 同批登记 + 重生成基线）。
- **准入登记与归区变化（§5.4）**：spec/ACCESS_ZONES.md §2 表 retrieval-testset 登记行之后插 1 登记行（numstat 1/0，逐字：路径 knowledge/holdout-testset.jsonl｜jsonl｜结构化登记：C1 留出集（独立撰写、批次 0241 预注册冻结，只增不改）；消费方 scripts/retrieve_knowledge.py），其余行逐字节不动。归区变化：数据区新增 knowledge/holdout-testset.jsonl，D 26→27，影响文件总数 370→371。check_no_raw_material.py --self-test rc=0（83/83 通过，371 文件全归区、27 数据区文件全登记）；全仓 rc=0（371 文件 D27/O30/P142/C172、0 错）。check_checker_pins.py rc=0（14/26/0，不重冻；本批无检查器改动，§5.1/§5.3 不触发）。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（371 个跟踪文件，D 27/O 30/P 142/C 172，0 错误）/ `check_checker_pins.py`（登记 14 个对象（含本脚本），维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0）**：`check_state.py`（发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 34 个提交（提交前实测，本批提交后为 35）警告属预期）；`check_anchors.py`（141 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——输出与基线逐行 diff 为空、零增量；本条新文本不用行号锚点，外部执行单/报告文件名裸写，反引号引用均为仓库内既有路径/标识符）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有，rc=0；经授权恰好两次 --write 后基线 diff 仅 24 处纯行号位移、GLOSSARY.md 零 diff、无第三次 --write）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_unusable_at_small_scale.py` rc=0（flagged=marked=['Deliverable','M-EST-01','M-QUAL-01']、missing/extra 空、CHARTER 一致）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0（exact 18/18=1.0000、derived 18/18=1.0000、paraphrase 15/18=0.8333、总 51/54=0.9444；失败仍 Q-101/Q-107/Q-112，旧集不受影响）；测试集 sha256 前后一致（9546fcbe…）；`build_dist.py` 重建 + `--check` rc=0（371 个文件、file_count=370）；`dist/` 为 gitignore 重建产物，不入库。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `ad8881c5…`、提交信息以「批次 0241：」开头；不打 tag、不 push；`main` 仍 `d82247c8…`；发布点仍 `v0.9.0` = `9a6d0fac…`（`v0.9.0^{commit}`）；`dist/` 不入库。提交前严禁对留出集运行复测（预注册在先、复测在后）；复测结果仅入执行报告，不入库。
- **涉及文件**：`knowledge/holdout-testset.jsonl`（新建 18 行，18/0）、`AGENTS.md`（仅目录树 +1 行，1/0）、`CHANGELOG.md`（仅末尾追加本条）、`knowledge/glossary-usage.json`（两次经授权 --write 重生成，24/24）、`spec/ACCESS_ZONES.md`（仅 §2 表 +1 登记行，1/0）——恰 5 个。
- **非宣称口径**：不宣称 C1 达标、不宣称 M6 closed、不宣称语义检索能力、不宣称标记集合变化；15/18=0.8333 仍为旧测试集样本内 top-3 候选条目级召回观测值、检索为确定性词面重叠降级；留出集复测为样本外观测，是否据以调整 unusable_at_small_scale 标记集合与 CHARTER.md C1 当前状态待复测后由人类另行裁定；T-253 保持 `open`（本批仅阶段一）。
- **关联**：第一百一十七轮执行单 round117-t253-holdout-stage1.md（L3）、执行补单一 round117-supplement-glossary-regen.md（第一次 --write 授权）、执行补单二 round117-supplement2-access-zones.md（准入登记 1 行 + 第二次 --write 授权、允许面 4→5 路径）；T-253（`open`，不动）；批次 0238（glossary 基线上次重生成与标记落点）/0240（当前父 HEAD）/0241（本批）；adr/0040-c1-threshold-and-unusable-marking.md 跟进项 1；外部撰写产出 holdout-r117/queries.jsonl 与 source-note.md；执行报告 round117-exec-report.md（含两次 S4 停点记录 §5/§10 与补单二完成记录 §11）。

## 批次 0242 — 2026-12-16（T-253 留出集复评收口：并集标记 + CHARTER C1 当前状态改写 + 检查器并集口径，第一百一十八轮；L1 待复核）

- **性质**：L1 非免复核（立法层支撑变更：修改 `CHARTER.md` C1 当前状态、新增 accepted ADR-0041、给 `M-STATUS-01` 追加 `unusable_at_small_scale` 强语义状态标记、修改维护期检查器判定口径；按 AGENTS.md 9.6 于提交后另派第 118 轮同号 L1 非同源复核）。改动恰 7 路径（见「涉及文件」）。本条只记批次、文件与实测事实，理由只记 `adr/0041-c1-holdout-union-marking.md`。
- **依据与人类裁定**：人类责任方 2026-12-16 裁定原文「A：保守并集复评」（第一百一十八轮选项询问推荐项；选项含义：任一按 C1 口径甲判定的测试集中条目级召回低于阈值 0.9 的条目均标记 `unusable_at_small_scale`，不撤销既有标记、不宣称 C1 达标）。`adr/0040-c1-threshold-and-unusable-marking.md`（阈值 0.9、口径甲、跟进项 1 T-253）；TODO.md T-253；批次 0241 预注册声明（留出集只读复测结果仅入执行报告、复评标记与 CHARTER 改写另立轮次并走 L1）；第一百一十七轮执行报告 round117-exec-report.md §11.10 留出集复测实测。本批为第 118 轮重派执行：首次执行触发 S2 停点未提交，PM 判定为执行环境/会话观测异常后自干净基线 `110ac94c` 重派（执行单 §0 重派记录；执行报告 round118-exec-report.md）。
- **开工基线与三次复核点**：开工重新实测 HEAD=`110ac94cd540d154992ec79307de6bd70d8bd838`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`、`git ls-files`=371，执行单基线节十项钉扎哈希/行数逐一相符，四项只读检查器 rc=0（S1/S2 未触发）；改动落盘后、暂存后、提交前各复核一次 7 路径 sha256/行数与禁改面哈希（复核点 A/B/C），仅出现执行单 §1 所列改动，禁改面零 diff。
- **留出集复测事实**：`knowledge/holdout-testset.jsonl`（批次 0241 预注册冻结，18 个条目各 1 条查询）按阈值 0.9 与口径甲只读复测 16/18 = 0.8889 < 0.9，判定未达；失败 2 条：H-007（期望 `M-QUAL-01`，实际匹配 `M-DEC-01`、`M-EST-01`、`M-PROC-01`）、H-008（期望 `M-STATUS-01`，实际匹配 `M-QUAL-01`）。主测试集失败 3 条中 `M-EST-01`、Deliverable 在留出集均 1/1 命中，`M-QUAL-01` 两测试集均失败。
- **并集规则与标记集合**：并集 flagged = 主测试集低于阈值条目集合 ∪ 留出集低于阈值条目集合（去重排序）；标记集合由 3 条扩为 4 条：`M-EST-01`、`M-QUAL-01`、Deliverable、`M-STATUS-01`（新增 `M-STATUS-01`）。不改 C1 承诺句与检查句、不改检索匹配语义、不改两个测试集、不撤销既有标记。
- **变更明细与实测**：`adr/0041-c1-holdout-union-marking.md` 新建（numstat 54/0；末行无换行符，wc -l 53；状态 accepted、裁定行逐字「2026-12-16 人类责任方：A：保守并集复评」、affected_files 恰 7 路径、替代方案 B/C/D 各带拒绝理由）。`CHARTER.md` 仅 C1「当前状态」整行替换（1/1，行数 83 不变；新行逐字按执行单 §4.1，载明阈值 0.9、口径甲、主测试集 15/18 = 0.8333 与留出集 16/18 = 0.8889 均未达、并集规则与 4 条标记、ADR-0041/0040 引用、确定性词面降级与 T-254；承诺句/检查句/C1 块外逐字节不动）。`knowledge/methods/registry-skeleton.md` 仅 M-STATUS-01 块表内 provenance_note 行后追加 1 行 status 标记（1/0，161→162 行，与 M-EST-01、M-QUAL-01 既有 status 行逐字同形；8 方法不变，带标记方法块恰 3 个）。`scripts/check_unusable_at_small_scale.py` 判定口径由单测试集改为双测试集并集（51/34；两测试集路径常量、各自以 --testset --json 子进程调用既有检索通道、各自按 paraphrase 过滤与严格 < 0.9 判定、并集去重排序、check_charter 增加 15/18 与 16/18 字面量及并集条目 ID 校验；docstring 与 argparse 描述写明并集口径依据 ADR-0041；仍纯标准库、确定性、只读、非门禁、不进 pins、不接入钩子，退出码 0/1/2 语义不变，无硬编码判定集合或条目特判）。`scripts/README.md` 仅检查器表对应行就地改写（1/1，191 行不变，说明改为双测试集并集判定一致性，触发时机与运行命令不变）。`TODO.md` 仅 T-253 行第 7 列状态单元格由 `open` 改写为 `done`（2026-12-16，批次 0242 收口说明；1/1，249 行不变，前 6 列逐字不变；T-254 仍 `open` 逐字不动）。`CHANGELOG.md` 本条（仅末尾追加，历史条目逐字节不动）。
- **glossary 基线零 diff 实测**：未运行任何 `--write`；`check_glossary_usage.py` rc=0（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有）；`knowledge/glossary-usage.json` sha256 与基线逐字节相同（b975d44c…）；`GLOSSARY.md` 零 diff（registry-skeleton 插行位于其 13 个术语位置之后，新增/改写文本不含术语 ID 或反引号条目名）。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（372 个跟踪文件，D 27/O 30/P 143/C 172，0 错误；相对基线 371/P 142 的增量仅新 ADR 归 P 区，逐行 diff 归因无其他变化）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（372 个跟踪文件全部合法状态；发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 35 个提交（提交前实测，本批提交后为 36）警告属预期）；`check_anchors.py`（142 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——md 141→142 增量仅新 ADR，错/警/提示零增量，其余输出与基线逐行 diff 为空；本条新文本不用行号锚点，外部执行单/复核单/报告文件名裸写，反引号引用均为仓库内既有路径/标识符）；`check_glossary_usage.py`（见上零 diff 实测）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_unusable_at_small_scale.py` rc=0（主测试集 15/18 = 0.8333、低于阈值 ['Deliverable','M-EST-01','M-QUAL-01']；留出集 16/18 = 0.8889、低于阈值 ['M-QUAL-01','M-STATUS-01']；并集 flagged=marked=['Deliverable','M-EST-01','M-QUAL-01','M-STATUS-01']，marked 本体 ['Deliverable']、方法 ['M-EST-01','M-QUAL-01','M-STATUS-01']，missing/extra 空，CHARTER 一致）；/tmp 副本 4 探针全按预期 rc=1 且仓库未动（P1 删 M-STATUS-01 status 行 → missing=['M-STATUS-01']；P2 留出集 H-002 expected 改 `M-PROC-01` → missing=['M-PROC-01']；P3 CHARTER 16/18 改坏 → 缺要素 ['16/18']；P4 CHARTER 删并集条目 ID → 缺要素 ['M-STATUS-01']）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0（exact 18/18=1.0000、derived 18/18=1.0000、paraphrase 15/18=0.8333、总 51/54=0.9444；失败仍 Q-101/Q-107/Q-112，与基线报告一致）；`--testset knowledge/holdout-testset.jsonl --report` rc=0（paraphrase 16/18=0.8889；失败 H-007/H-008 明细见上）；两测试集 sha256 前后不变（9546fcbe…/273506e6…）；`build_dist.py` 重建 + `--check` rc=0（372 个文件、file_count=371；提交后复核重建并 --check，source_commit=本提交）；`dist/` 为 gitignore 重建产物，不入库。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `110ac94c…`、提交信息以「批次 0242：」开头；不打 tag、不 push；`main` 仍 `d82247c8…`；发布点仍 `v0.9.0` = `9a6d0fac…`（`v0.9.0^{commit}`）；`dist/` 不入库。
- **涉及文件**：`adr/0041-c1-holdout-union-marking.md`（新建，54/0）、`CHARTER.md`（仅 C1 当前状态行替换，1/1）、`knowledge/methods/registry-skeleton.md`（仅 M-STATUS-01 块 +1 status 行，1/0）、`scripts/check_unusable_at_small_scale.py`（双测试集并集口径，51/34）、`scripts/README.md`（仅检查器表行就地改写，1/1）、`TODO.md`（仅 T-253 状态单元格改写，1/1）、`CHANGELOG.md`（仅末尾追加本条）——恰 7 个。
- **非宣称口径**：不宣称 C1 达标、不宣称 M6 closed、不宣称语义检索能力；留出集复测为 18 条各 1 问的一次性观测，检索仍为确定性词面重叠降级（观察项 O3）；L1 非同源复核完成前，标记生效与 ADR-0041 效力待复核，不得据本批宣称已生效。T-253 由本批闭合为 `done`；T-254 保持 `open`（改进后须按 ADR-0040 阈值与口径及 ADR-0041 并集规则复测并复评标记集合，新增或撤销标记须另立轮次与 ADR）；T-050、T-245 已 `done` 不动。
- **关联**：第一百一十八轮执行单 round118-batch0242-union-marking.md（含 §0 重派记录）、同号 L1 复核单 round118-batch0242-l1-review-assignment.md；批次 0241（留出集预注册冻结与只读复测）；adr/0040-c1-threshold-and-unusable-marking.md（阈值与初始 3 条标记，本批不改其正文）/adr/0041-c1-holdout-union-marking.md（本批并集规则）；T-253（done）、T-254（open）；执行报告 round118-exec-report.md。

## 批次 0243 — 2026-12-17（第一百一十八轮 L1 复核结论转录：批次 0242 通过（v2 重派）+ 观察项 O1–O6 登记，第一百一十九轮）

- **性质**：第一百一十八轮 L1（非同源，重派 v2）复核结论转录 + 观察项登记（本批 L3：被复核对象零改动，仅追加 `CHANGELOG.md`；不改 `TODO.md`/`CHARTER.md`/`adr/**`/知识条目/`knowledge/glossary-usage.json`/两测试集/`scripts/**`/pins/台账/复核产物与侧车）。不落 `basis`（本批不涉钉扎面）。
- **重派关系**：同号首次复核产物 r118-batch0242-l1-review.md 系执行方派子代理产出、与执行方同源，PM 已裁定作废并撤回其通过结论（产物与侧车原样留档，sha256 c76964ef…，不得作为生效依据）；本 v2 由人类责任方在独立会话中派发，与执行方、PM 及二者子代理均无同源关系，未读取、未复用、未引用作废产物及 /tmp/r118-l1-review/ 的任何内容或结论，R1–R8 全部独立重跑取证；未发现批次 0242 本身存在阻塞缺陷。
- **依据**：第一百一十九轮执行单 round119-r118-l1-review-transcript.md；复核产物 r118-batch0242-l1-review-v2.md（通过，侧车 sha256 d2a7edb9…，复核基线 `110ac94c…`，待复核提交 `3f2d34f…`）；复核单 round118-batch0242-l1-review-assignment.md（含 §0 重派记录）；第一百一十八轮执行单 round118-batch0242-union-marking.md（含 §0 重派记录）与执行报告 round118-exec-report.md；批次 0242（被复核对象）；人类 2026-12-16 裁定原文「A：保守并集复评」。执行方转录前实测：`sha256sum -c` 侧车「成功」（值 d2a7edb9818473687e3661c4cdaa3f79d3057d557d3841ee6685340a9e6c2d01 = 产物实算 sha256 = 侧车登记值），产物六要素行齐全且与执行单规定文本逐字一致（sha256 行按 0239/0237/0233 先例以侧车实测值写入，侧车文件名裸写），产物区段行全文计数 = 1、结论行为「结论：通过。」；作废 v1 产物与侧车 `sha256sum -c` 亦「成功」（值 c76964efebe6eca24429b78d3639a958ff728ada5a38f7f21ed41bf78f274ed8，仅留档不引用）；开工实测 HEAD `3f2d34f3421770333a5635c7a16440939f596995`、`git status --porcelain` 空、`core.hooksPath`=`.githooks`、`git ls-files`=372、CHANGELOG 1717 行——S1/S2 未触发。
- **六要素逐字转录**（sha256 行以侧车实测值写入，其余六行逐字取产物原文）：

```
非同源复核：本次复核由人类责任方在独立会话中直接启动并派发（第一百一十八轮同号 L1 复核重派，产物文件名带 `-v2` 后缀），本会话与批次 0242 执行方、PM 及二者子代理均无同源关系，未参与本批执行、执行单/执行报告撰写、ADR-0041 与 CHARTER 文本拟定或第一百一十八轮 PM 工作；源工作树全程只读，探针与副本仅在自建 `/tmp/r118-v2-review` 目录进行并已清理，未修改任何跟踪文件、pins、basis、TODO 或 CHANGELOG，未运行任何 `--write`，未 commit/tag/push；仅按 R8 要求在源工作树运行 `build_dist.py` 重建与 `--check`（只写 gitignore 的 `dist/`，复核前后 `git status --porcelain` 均为 0 行）。
复核产物：/home/wgz/projects/skills/2026-12-10/review-artifacts/r118-batch0242-l1-review-v2.md
sha256：侧车 r118-batch0242-l1-review-v2.md.sha256 = d2a7edb9818473687e3661c4cdaa3f79d3057d557d3841ee6685340a9e6c2d01，sha256sum -c 实测「成功」（正文不内嵌自身哈希）。
复核基线：110ac94cd540d154992ec79307de6bd70d8bd838（批次 0241 父提交）
待复核提交：3f2d34f3421770333a5635c7a16440939f596995
区段：批次 0242（adr/0041-c1-holdout-union-marking.md、CHARTER.md、knowledge/methods/registry-skeleton.md、scripts/check_unusable_at_small_scale.py、scripts/README.md、TODO.md、CHANGELOG.md @ 3f2d34f3421770333a5635c7a16440939f596995）
结论：通过。
```

- **复核摘要（R1–R8 结论照实转录，关键数值与产物一致）**：
  - R1 基线与提交卫生：HEAD `3f2d34f3421770333a5635c7a16440939f596995`、父 `110ac94cd540d154992ec79307de6bd70d8bd838`（单提交）、工作区干净；提交信息以「批次 0242：」开头、无 Hook-Bypass trailer、无 tag、`main`=`d82247c8…`、`v0.9.0^{commit}`=`9a6d0fac…`；numstat 恰 7 路径（合计 125+/37-：CHANGELOG 16/0、CHARTER 1/1、TODO 1/1、adr/0041 新建 54/0、registry-skeleton 1/0、scripts/README 1/1、check_unusable 51/34）；禁改面 diff 0 行；两测试集/anchored-entries/glossary-usage/retrieve_knowledge.py sha256 前后不变；`ls-files`=372、`dist/` 0 追踪。判读：通过。
  - R2 ADR-0041 合格性（12 条逐条通过）：强制字段齐全、裁定行逐字「2026-12-16 人类责任方：A：保守并集复评」、affected_files 恰 7 路径与 numstat 一致、替代方案 B/C/D 各带拒绝理由、背景「因为 X…无法被正确检查和登记」句式、决定可判真假、跟进项均为现有 TODO（T-253/T-254/T-050/T-245）、理由不重复写入 CHANGELOG、无未登记来源或术语、写明钉扎面与 L1 复核要求、事实句与实测一致（留出集 16/18=0.8889；H-007 期望 `M-QUAL-01` 实配 `['M-DEC-01','M-EST-01','M-PROC-01']`；H-008 期望 `M-STATUS-01` 实配 `['M-QUAL-01']`；M-EST-01 与 Deliverable 留出集各 1/1；M-QUAL-01 双集均失败）、不宣称越界且 ADR-0040 正文零 diff（状态仍 `accepted`）。判读：通过。
  - R3 CHARTER/TODO/CHANGELOG 逐字：CHARTER 83 行、唯一差异为 C1 当前状态整行替换，承诺句与检查句逐字不动；TODO 249 行、唯一差异为 T-253 第 7 列 `open`→`done`，T-254 逐字不动仍 `open`；CHANGELOG 1701→1717 行、父版本为精确前缀、仅末尾追加 16 行批次 0242；父版本钉扎全符。判读：通过。
  - R4 标记落点：`knowledge/methods/registry-skeleton.md` 161→162 行、唯一插入为 M-STATUS-01 块内 1 行 status 标记（与 `M-EST-01`、`M-QUAL-01` 既有 status 行逐字同形），移除后与父版本逐字节相同，带该标记方法块恰 3 个（`M-EST-01`/`M-QUAL-01`/`M-STATUS-01`）；`knowledge/anchored-entries.jsonl` 逐字节不变（Deliverable 标记仍在）。判读：通过。
  - R5 检查器独立审读与探针：`wc -l`=224 行、numstat 51/34、纯标准库（`argparse/json/re/subprocess/sys/pathlib`）、无硬编码（源码中 Deliverable/M-STATUS-01/M-EST-01/M-QUAL-01 命中均为 False）、无条目特判、确定性只读、双测试集各自子进程调用既有检索通道、并集去重排序、`missing`/`extra` 按并集判、`check_charter` 校验 tokens（`0.9`、MARKER、并集 flagged 各条目 ID、`15/18` 与 `16/18`）、退出码 0/1/2 语义不变、非门禁不进 pins 不接钩子；HEAD 实测 rc=0（主 15/18=0.8333 低于阈值 `['Deliverable','M-EST-01','M-QUAL-01']`；留出 16/18=0.8889 低于阈值 `['M-QUAL-01','M-STATUS-01']`；并集 flagged=marked=4 条；missing/extra 空；CHARTER 一致）；6/6 副本探针按预期阻断（P1 删 M-STATUS-01 status→rc=1 missing `['M-STATUS-01']`；P2 CHARTER `16/18` 改 `17/18`→rc=1 缺 `['16/18']`；P3 留出集 H-002 expected 改 M-PROC-01→rc=1 并集 5 条 missing `['M-PROC-01']`；P4 重复 status 行→rc=1；P5 status 拼写错→rc=1 missing `['M-STATUS-01']`；P6 CHARTER 删 `M-STATUS-01`→rc=1 缺 `['M-STATUS-01']`），源工作树零改动。判读：通过。
  - R6 检索与测试集不变性：主测试集 `--report` rc=0（exact 18/18、derived 18/18、paraphrase 15/18=0.8333、总 51/54=0.9444；失败 Q-101/Q-107/Q-112）；留出集 `--report` rc=0（paraphrase 16/18=0.8889；失败 H-007/H-008）；两测试集与检索脚本 sha256 前后不变。判读：通过。
  - R7 glossary 基线与脚本说明：`check_glossary_usage.py` rc=0（106 术语/1261 位置/0 错/27 既有警），全程未运行任何 `--write`；`knowledge/glossary-usage.json` 相对父版本 diff 0 行、sha256 b975d44c… 不变；`GLOSSARY.md` 零 diff；`scripts/README.md` 191 行、唯一差异为检查器表行就地改写。判读：通过。
  - R8 门禁与维护期回归（全 rc=0）：`test_pm_runtime.py` 174/0；`check_no_raw_material.py` 372 文件（D27/O30/P143/C172/未归类 0）、0 错；`check_checker_pins.py` 14/26/0；`check_spec_pins.py` 3/3/0/0；`check_ledger_invariant.py` 一致；`check_state.py` 372 文件（领先 v0.9.0 36 提交属预期）；`check_anchors.py` 142 md/17 规则/12 来源/24 基线锚/0 错/8 警/372 提示（相对基线 141 md 增量恰为新增 adr/0041）；`check_three_table.py` A.2 指纹 `c4297dd2671d`；`check_coverage_gate.py` 子句 41/矩阵 41/正例 43/负例 48/样例 69/问题 0；`test_coverage_gate.py` 4/4；`check_ledger_landings.py` 13/12/0/1（既有警 SPRINGER）；`check_method_registry.py` 5 方法 17/17；`check_method_p6.py` 3 份文件 27/27；`test_method_consistency.py` 5/5；`test_method_p6.py` 4/4；checker-prototype `--quiet` 69/69 与 17/17；5 扫描 0/43/43/80/80/53/53/5/5；`check_unusable_at_small_scale.py` rc=0；`check_gap_ledger.py` 29 条（open 8/closed 21，到期 0）；两检索 `--report` rc=0；`build_dist.py` 重建 372 文件（file_count=371、source_commit=`3f2d34f3421770333a5635c7a16440939f596995`）+ `--check` rc=0；执行报告 round118-exec-report.md 数值与实测一致。判读：通过。
- **观察项登记（O1–O6，非阻塞；不改变本轮结论）**：
  - O1（首次无效派发留档）：同号首次复核产物 r118-batch0242-l1-review.md（sha256 c76964ef…）为执行方同源子代理产出，已由 PM 裁定作废并原样留档；v2 未读取/未引用，仅记录重派关系；该作废产物不得被后续转录当作生效依据。
  - O2（ADR-0041 末行无换行符）：`wc -l`=53、文本行数 54、numstat 54/0，与执行报告/CHANGELOG 口径一致，不影响解析、检查器与任何门禁；后续可选补尾换行。
  - O3（字段名反引号风格）：新文本中 `status`、`accepted`、`done`、`open` 等字段名/取值使用反引号，条目名 Deliverable 裸写、无新术语 ID、无行号锚点，与既有 ADR-0040/CHARTER 文档风格一致，不构成违规。
  - O4（检查器校验粒度）：`check_charter()` 按执行单规格做要素子串校验（`0.9`、MARKER、并集 flagged 各 ID、`15/18` 与 `16/18` 字面量），未校对「4 条」计数文字、ADR 路径或 T-254 文本；属规格内最小覆盖，不影响本批判定。
  - O5（检索仍为确定性词面降级）：留出集为 18 条各 1 问的一次性观测，主 15/18=0.8333、留出 16/18=0.8889 均未达阈值 0.9，检索仍为确定性词面重叠降级而非语义检索；T-254 保持 `open`，改进后须按 ADR-0040 阈值与口径及 ADR-0041 并集规则复测并复评标记集合。
  - O6（入库计数增量归因）：ls-files 371→372、`check_no_raw_material.py` 372 文件且 P 142→143、`check_anchors.py` md 141→142、`check_state.py` 372 文件，全部归因新建 ADR-0041 单个文件，无其他漂移。
- **口径声明**：本批仅转录 v2 L1 复核结论与观察项；**不宣称 C1 达标、不宣称 M6 closed、不宣称语义检索能力、不宣称标记生效或 ADR-0041 效力扩张、不改 `CHARTER.md` 与 ADR-0041/ADR-0040、不改知识条目与 glossary 基线**。批次 0242 的同号 L1 非同源复核（重派 v2）已完成且结论为通过；该复核仅为对批次 0242 落盘物与维护期检查的复核，不构成 C1 达标、M6 closed、语义检索能力或标记生效的独立宣称；15/18 = 0.8333、16/18 = 0.8889 为两测试集实测观测值，检索为确定性词面降级（观察项 O5）；T-253 保持已登记 `done`，T-254 保持 `open`（受 O5 约束），T-050、T-245 保持 `done`。首次作废产物 r118-batch0242-l1-review.md 及侧车仅留档，不得被引用为复核通过依据；后续引用一律指向 r118-batch0242-l1-review-v2.md。本批不落 `basis`、不动两 pins 与 `scripts/no-review-declarations.json`、不改 `TODO.md`、不动两份复核产物与侧车（转录前后哈希一致：v2 产物 sha256 仍 d2a7edb9…、作废产物仍 c76964ef…）。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（372 个跟踪文件，D 27/O 30/P 143/C 172，0 错误）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0，无需 `--write`）**：`check_state.py`（372 个跟踪文件全部合法状态；发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 36 个提交（提交前实测，本批提交后为 37）警告属预期）；`check_anchors.py`（142 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——输出与基线 `3f2d34f` 逐行 diff 为空、零增量；本条新文本不用行号锚点，外部执行单/复核单/复核产物/报告文件名裸写，反引号引用均为仓库内既有路径/标识符）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有，rc=0；输出与基线逐行 diff 为空、零增量，未触发 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_unusable_at_small_scale.py` rc=0（主测试集 15/18 = 0.8333、低于阈值 ['Deliverable','M-EST-01','M-QUAL-01']；留出集 16/18 = 0.8889、低于阈值 ['M-QUAL-01','M-STATUS-01']；并集 flagged=marked=4 条，missing/extra 空，CHARTER 一致）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0（exact 18/18=1.0000、derived 18/18=1.0000、paraphrase 15/18=0.8333、总 51/54=0.9444；失败仍 Q-101/Q-107/Q-112）；`--testset knowledge/holdout-testset.jsonl --report` rc=0（paraphrase 16/18=0.8889；失败 H-007/H-008）；两测试集 sha256 前后不变（9546fcbe…/273506e6…）；`build_dist.py` 重建 + `--check` rc=0（372 个文件、file_count=371；提交后复核重建并 --check，source_commit=本提交）；`dist/` 为 gitignore 重建产物，不入库。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `3f2d34f…`、提交信息以「批次 0243：」开头；不打 tag、不 push；`main` 仍 `d82247c8…`；发布点仍 `v0.9.0` = `9a6d0fac…`（`v0.9.0^{commit}`）；`dist/` 不入库。复核产物与侧车一字未动（转录前后 sha256 核对一致：v2 产物 d2a7edb9…、作废 v1 留档 c76964ef…）。
- **涉及文件**：`CHANGELOG.md`（仅末尾追加本条）——恰 1 个。
- **关联**：第一百一十九轮执行单 round119-r118-l1-review-transcript.md（L3）；复核产物 r118-batch0242-l1-review-v2.md（通过，重派 v2）；作废产物 r118-batch0242-l1-review.md（非非同源，留档）；复核单 round118-batch0242-l1-review-assignment.md（含 §0 重派记录）；第一百一十八轮执行单 round118-batch0242-union-marking.md（含 §0 重派记录）与执行报告 round118-exec-report.md；批次 0242（被复核对象）；T-253（done，不动）、T-254（open，不动）、T-050/T-245（done，不动）；观察项 O1–O6；执行报告 round119-exec-report.md。

## 批次 0244 — 2026-12-17（T-254 P4 泛化验证阶段一：独立新验证集预注册落盘 + 只读验证，第一百二十二轮；L3 免复核）

- **预注册声明**：新建 `knowledge/validation-testset.jsonl`（C1 验证集，18 条 paraphrase 查询）。覆盖口径甲：18 个条目各 1 条查询（8 方法 M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01 + 10 本体 Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject），每查询取前 3 候选，条目级召回；阈值 0.9，达标判据 hit/18 ≥ 0.9（严格 <0.9 判未达）；唯一指定复测命令 `python3 scripts/retrieve_knowledge.py --testset knowledge/validation-testset.jsonl --report --json`。冻结承诺：本文件落盘后只增不改；后续任何修正须人类裁定另立批次并保留旧版哈希。本验证集用途：检验第 120 轮探针报告 round120-probe-report.md 所述后验变体 P4 在未参与其设计的独立查询上的泛化性；验证结果不入本批、只入执行报告；P4 是否落地、标记集合是否复评、`CHARTER.md` 与检查器是否改写另立 L1 非同源复核轮次，本批不触及。
- **撰写来源与独立性**：由第一百二十一轮非同源独立撰写子会话产出（干净上下文、无前序上下文，仅接收 PM 嵌入的任务单 round121-t254-independent-writing.md 全文）；撰写时间 2026-12-17（Asia/Shanghai）。source-note 声明要点：撰写方未参与执行/复核/探针/PM 及两旧集撰写；只读清单恰为 3 文件（`GLOSSARY.md`、`knowledge/anchored-entries.jsonl`、`knowledge/methods/registry-skeleton.md`）；明确未读清单覆盖两旧测试集、scripts/**、/tmp/r120-probe/**、当日目录既有产物、CHANGELOG/TODO/CHARTER/adr 等；依据仅为 18 个目标条目的公开定义，不迎合任何检索规则；impasse=0；含修订记录（V-006/V-017 因旧集查重超限于 2026-12-17 重写，其余 16 行逐字节不动）。交接文件：/home/wgz/projects/skills/2026-12-10/holdout-r121/queries.jsonl（18 行、7663 字节、sha256=18dd3deb047eefdb60e480e0d0b85f2b707d78d75690224e0ce0bcba6c27cf59）与同目录 source-note.md（69 行、6490 字节、sha256=a464b4a788fc2191c26b3e4f3778f4b6dc79c0880364e51469ed9c5ffaeb1565）。执行方仅逐字节复制转录（cmp identical）与机械校验，未改任何查询一字。
- **机械校验实测（NFKC+casefold 双形态取严，/tmp 临时脚本，未新增 scripts 文件）**：五项全 PASS，18/18 PASS，impasse=0。① 条目子串：value 均非 expected 条目任一字段文本的子串；② 条目 LCS ≤4：实测最大=3（V-016 与 Accountable 条目文本「必须是」；次大 V-018=3「的同一」，其余 ≤2）；③ 编号/条目名泄漏：value 不含方法编号形态与条目名本身，18/18 通过；④ 旧集会复制（双集）LCS ≤6 且无全等：与主集 paraphrase 18 条实测最大=5（V-002 对 Q-102「层拆成小块」），与留出集 18 条实测最大=6（V-001 对 H-001「成一个靠谱的」），无任何完全相同 value；⑤ 结构：18 行均可 JSON 解析、恰 6 字段、键序 query_id,key,value,expected,derivation,track，V-001…V-018 行序与执行单表一致、expected/key 逐行相等、track 全为 paraphrase、无重复 query_id。
- **文件信息**：`knowledge/validation-testset.jsonl` 18 行、7663 字节、sha256=18dd3deb047eefdb60e480e0d0b85f2b707d78d75690224e0ce0bcba6c27cf59（与外部 queries.jsonl 逐字节一致）；`AGENTS.md` 仅 +1 行（546→547，目录树 knowledge/ 区段 holdout-testset.jsonl 行之后插入，numstat 1/0）；`spec/ACCESS_ZONES.md` 仅 +1 行（176→177，数据区准入登记，numstat 1/0，D 区登记 27→28）；`knowledge/glossary-usage.json` 经 `check_glossary_usage.py --write` 恰好 1 次重生成（两处插行均完成后执行），实测 diff 24/24 纯行号位移：106 键/1261 位置/(term,file,form) 集合不变、剥行号深度相等、`GLOSSARY.md` 零 diff、未手改；`CHANGELOG.md` 仅末尾追加本条。
- **门禁 5 条（追加本条后末次实测，全 rc=0）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（373 个跟踪文件，D 28/O 30/P 143/C 172/未归类 0，0 错误）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 26 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。
- **维护期检查器（追加本条后末次实测，全 rc=0）**：`check_state.py`（373 个跟踪文件全部合法状态；发布点 0.9.0↔v0.9.0 一致；开发态 HEAD 领先 `v0.9.0` 37 个提交（提交前实测，本批提交后为 38）警告属预期）；`check_anchors.py`（142 md、17 规则、12 来源、24 基线锚；0 错、8 警、372 提示——提示数相对基线零增量，仅 5 条提示的行号因 `AGENTS.md` 插行整体 +1 位移，可溯源到本轮 AGENTS.md 单行插入；本条新文本不用行号锚点，外部执行单/报告文件名裸写，反引号引用均为仓库内既有或本批新登记路径/标识符）；`check_glossary_usage.py`（106 术语、1261 使用位置、0 错误、27 零使用警告均为既有，rc=0；授权 `--write` 恰好 1 次后只读复查输出与基线逐行 diff 为空、无陈旧位置，未再 `--write`）；`check_three_table.py`（三表一致、A.2 指纹 `c4297dd2671d` 无漂移）；`check_coverage_gate.py`（子句 41、正例 43、负例 48、样例 69、问题 0）；`test_coverage_gate.py`（负例 4/4 阻断）；`check_ledger_landings.py`（13 条目、12 active、0 错、1 警=SPRINGER 既有）；`check_method_registry.py`（5 方法 17/17 PASS）；`check_method_p6.py`（3 份声明文件 27/27 PASS）；`test_method_consistency.py`（5/5 阻断）；`test_method_p6.py`（4/4 阻断）；`validation/checker-prototype/checker.py --quiet`（69/69 样例、17/17 check_id）与 5 扫描（aggregation-order 偏离 0 / missing-key-sweep 43/43 / null-sweep --quick 80/80 / nested-missing-sweep 53/53 / enum-sweep 5/5）全 rc=0；`check_unusable_at_small_scale.py` rc=0（主测试集 15/18 = 0.8333、低于阈值 ['Deliverable','M-EST-01','M-QUAL-01']；留出集 16/18 = 0.8889、低于阈值 ['M-QUAL-01','M-STATUS-01']；并集 flagged=marked=4 条不变，missing/extra 空，CHARTER 一致）；`retrieve_knowledge.py --testset knowledge/retrieval-testset.jsonl --report` rc=0（exact 18/18=1.0000、derived 18/18=1.0000、paraphrase 15/18=0.8333、总 51/54=0.9444；失败仍 Q-101/Q-107/Q-112）；`--testset knowledge/holdout-testset.jsonl --report` rc=0（paraphrase 16/18=0.8889；失败 H-007/H-008）；两旧测试集 sha256 前后不变（9546fcbe…/273506e6…）；`build_dist.py` 重建 + `--check` rc=0（373 个文件、file_count=372；提交后复核重建并 --check，source_commit=本提交）；`dist/` 为 gitignore 重建产物，不入库。诊断附加：`check_gap_ledger.py` rc=0（29 条，open 8/closed 21，无到期未裁定条目）。
- **发布口径**：本批不使用 `--no-verify`、无 Hook-Bypass trailer；单提交、父 `669ca99b…`、提交信息以「批次 0244：」开头；不打 tag、不 push；`main` 仍 `d82247c8…`；发布点仍 `v0.9.0` = `9a6d0fac…`（`v0.9.0^{commit}`）；`dist/` 不入库。提交前未对验证集运行任何检索或评估（预注册在先、验证在后）；提交后只读验证结果仅入执行报告 round122-exec-report.md，不入库。
- **非宣称口径**：不宣称 C1 达标、M6 closed、语义检索能力或标记集合变化；本验证集为样本外独立观测，P4 是否落地、标记集合是否复评待验证结果由人类另行裁定且须走 L1 非同源复核；T-254 保持 `open`；`TODO.md`、`CHARTER.md`、adr/**、scripts/**、两旧测试集、anchored、registry、`GLOSSARY.md` 均未改动。
- **涉及文件（恰 5 个）**：`knowledge/validation-testset.jsonl`（新建 18 行）、`AGENTS.md`（+1 行）、`spec/ACCESS_ZONES.md`（+1 行）、`knowledge/glossary-usage.json`（--write 恰好 1 次纯行号位移 24/24）、`CHANGELOG.md`（仅末尾追加本条）。
- **关联**：第一百二十二轮执行单 round122-t254-p4-validation-set.md（含「修订记录（PM 2026-12-17，首轮 S4 停点后扩面重排）」）；T-254（保持 open）；批次 0241/0242/0243；round120-probe-report.md 与 round120-t254-c1-retrieval-options.md；第一百二十一轮独立撰写任务单 round121-t254-independent-writing.md；外部撰写产出 holdout-r121/queries.jsonl 与 source-note.md；首轮 S4 停点报告与基线恢复（PM 已归档为 round122-exec-report-round1-S4.md，留档不得改写）；执行报告 round122-exec-report.md（重派后新写）。

## 批次 0245 — 2026-12-17（T-254 选项 C 预注册提交：中文别名注册 + 冻结概念桥接表 + opt-in 检索模式，第一百二十六轮；L1 待复核）

- **预注册声明**：人类 2026-12-17 裁定选项 C「人工注册中文别名后立项」（停机策略：阈值控制停机，不设次数上限；本轮不用外部词表）。本批冻结中文概念桥接表与检索机制，先冻结再撰写第四集（确认集 `knowledge/confirmation-testset.jsonl`，本批不创建）；第四集由非同源独立会话只读三个定义文件撰写，达标阈值 hit/18 ≥ 0.9（≥17/18 = 0.9444，口径甲），旧三集回归底线主 ≥15/18、留出 ≥16/18、验证 ≥9/18，标记不新增；本批不宣称 C1 达标、不改 `CHARTER.md`、不改三套测试集与标记。冻结与协议全文见 `adr/0042-c1-concept-bridges-prereg.md`。
- **中文别名注册（9 条）**：`knowledge/anchored-entries.jsonl` 仅 9 行在 `term` 后插入 `label_zh`（Project=项目、Actor=参与者、Commitment=承诺、Deliverable=交付物、Outcome=成果、Contract=合同、ProjectCharter=项目章程、TailoringRecord=裁剪记录、Accountable=问责人；其余逐字不动，16 行不变）；Responsible 不补。`GLOSSARY.md` §1 字段表 +1 行说明、A 类 +9 行镜像行、§4 生成块由 `--write` 重建。
- **冻结桥接表**：`knowledge/concept-bridges.jsonl` 新建 60 行（derived:variant 22 / derived:term-split 10 / derived:def-phrase 13 / derived:label-zh 9 / manual:curated-alias 6），24 条目全覆盖；恰 7 字段、lang=zh、surface 2–20 归一化形态、(surface,entry_id) 唯一、(entry_id,surface,concept) 升序；排除 R7/R8 来源与 8 个超长英文表面；冲突剔除清单：raci→[Accountable, Responsible]（2 行）；证据逐字回指三个定义文件。表 sha256=1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432；语义源锁=4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098（算法见 ADR-0042 第 4 节）；两常量写入检查器。
- **检索机制（默认关闭）**：`scripts/retrieve_knowledge.py` 新增 `--concept-bridges` opt-in 模式：归一化查询最长表面匹配（被更长命中区间严格包含的短区间丢弃，同长并列保留）；计分精确 100/子串 60/桥接 40（每条目一次）加和降序、同分按 entry_id 升序取前 3，无命中沿用词面重叠降级；每结果附 bridges 追溯行。默认模式不读桥接表，合成样例输出与基线逐字节等价（cmp identical）。冻结前未用桥接模式在任何测试集跑评测；自测仅合成样例（/tmp/r126-selftest/）。
- **新检查器（非门禁）**：`scripts/check_concept_bridges.py` 只读、纯标准库、确定性；schema/排序/唯一性/来源白名单/证据回指/双哈希锁/label_zh 一一对应/manual≤30；不接钩子、不进 pins；/tmp 复制品负例 ≥4 类 rc=1（证据 /tmp/r126-evidence/）。
- **门禁 5 条（本条追加前实测，全 rc=0；提交时钩子复跑）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（376 个跟踪文件，D 29/O 30/P 144/C 173/未归类 0，0 错误）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 27 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（问题 0）/ `check_ledger_invariant.py`（一致）。维护检查 `check_anchors.py`、`check_state.py`、`check_unusable_at_small_scale.py`、`check_concept_bridges.py` 均 rc=0；`check_glossary_usage.py --write` 恰好 1 次（全部 12 路径定稿并 git add 后执行），随后校验 rc=0。
- **涉及文件（恰 12 个）**：`adr/0042-c1-concept-bridges-prereg.md`（新建）、`AGENTS.md`（+2 行目录树）、`CHANGELOG.md`（仅末尾追加本条）、`GLOSSARY.md`（§1 +1 行、A 类 +9 行、§4 重建）、`knowledge/anchored-entries.jsonl`（9 行插字段）、`knowledge/concept-bridges.jsonl`（新建 60 行）、`knowledge/glossary-usage.json`（--write 重建）、`scripts/check_concept_bridges.py`（新建）、`scripts/README.md`（+1 行）、`scripts/retrieve_knowledge.py`（opt-in 模式）、`spec/ACCESS_ZONES.md`（+1 行登记）、`TODO.md`（仅 T-254 行注记，保持 open）。
- **关联**：第一百二十六轮执行单 round126-t254-bridge-prereg.md 与伴生 L1 复核单 round126-batch0245-l1-review-assignment.md（须非同源独立会话执行）；第 125 轮探针报告 round125-probe-report.md 与 /tmp/r125-probe/（candidates 116 行、audit 100 条）；ADR-0040（阈值 0.9/口径甲）、ADR-0041（并集标记）；T-254（保持 open）；批次 0236/0238/0241/0242/0244。

## 批次 0246 — 2026-12-17（T-254 概念桥接预注册 L1 阻塞项修订：ADR-0043 取代 ADR-0042 治理条款，第一百二十七轮；L1 待复核）

- **治理文书修订（恰 3 路径）**：`adr/0043-c1-concept-bridges-prereg-amendment.md`（新建，F1–F6/F8 修订条款与 F7 口径披露全文见该 ADR）；`adr/0042-c1-concept-bridges-prereg.md`（仅状态行 accepted→superseded，正文逐字保留）；`CHANGELOG.md`（清理批次 0245 理由短句、事实与哈希不动，末尾追加本条）。
- **技术资产零漂移（实测）**：`knowledge/concept-bridges.jsonl` 60 行不变，表 sha256=1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432；语义源锁=4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098；`knowledge/anchored-entries.jsonl`、`GLOSSARY.md`、`scripts/**`、三套冻结测试集、`CHARTER.md`、标记、`TODO.md`、`AGENTS.md`、`spec/ACCESS_ZONES.md`、pins 与 `.githooks` 均 0 diff；`check_concept_bridges.py` rc=0 PASS（双哈希一致）。
- **门禁 5 条（本条追加前实测，全 rc=0；提交时钩子复跑）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（377 个跟踪文件，D 29/O 30/P 145/C 173/未归类 0，0 错误）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 27 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（问题 0）/ `check_ledger_invariant.py`（一致）。维护检查 `check_anchors.py`、`check_state.py`、`check_glossary_usage.py`（只读，本轮未运行 `--write`）、`check_unusable_at_small_scale.py`、`check_concept_bridges.py` 均 rc=0。
- **关联**：第一百二十七轮执行单 round127-t254-bridge-prereg-fix.md 与同号 L1 复核单 round127-batch0246-l1-review-assignment.md（须非同源独立会话执行）；r126-batch0245-l1-review.md（F1–F8）；ADR-0042（superseded）、ADR-0043；T-254（保持 open）；第四集未创建，本批不宣称预注册生效。

## 批次 0247 — 2026-12-17（T-254 确认集（第四集）预注册落盘 + 只读验证，第一百二十九轮；L3 免复核）

- **预注册声明**：新建 `knowledge/confirmation-testset.jsonl`（C1 确认集，18 条 paraphrase 查询），预注册 ID 前缀 `C-`（C-001…C-018）；query schema 六字段、键序 `query_id,key,value,expected,derivation,track`，`derivation` 18 行统一固定文案「确认集 paraphrase，独立撰写会话产出，未读既有测试集、桥接表、检索脚本、探针与历史报告」。覆盖口径甲：18 个条目各 1 条 paraphrase（8 方法 M-EST-01、M-DEC-01、M-RISK-01、M-EV-01、M-PROC-01、M-CHAR-01、M-QUAL-01、M-STATUS-01 + 10 术语 Project、Actor、Commitment、Deliverable、Constraint、Outcome、Assertion、Accountable、Responsible、Subject），每查询取前 3 候选，条目级召回；impasse 计入报告不计入分母（本批 impasse=0）。达标阈值 `hit/18 ≥ 0.9`（≥17/18=0.9444，严格 `<0.9` 判未达）。阈值控制停机规则见 ADR-0043 F1：达标即停并转落地须另立轮次+L1 非同源复核；未达标不得宣称/落地并交人类裁定；不得同集迭代调参；换全新未见集重新预注册继续且不设次数上限；已曝光集永久降级。冻结承诺：本文件落盘后只增不改；后续任何修正须人类裁定另立批次并保留旧版哈希。旧三集回归底线：主 ≥15/18、留出 ≥16/18、验证 ≥9/18，标记不新增。预注册协议与冻结口径全文见 `adr/0043-c1-concept-bridges-prereg-amendment.md`。本批不宣称 C1 达标、M6 closed、语义检索或改进有效；不改 `CHARTER.md`、不改标记、不改 `TODO.md`。
- **外部来源与校验事实**：第 128 轮非同源独立撰写会话产出 `/home/wgz/projects/skills/2026-12-10/confirmation-r128/queries.jsonl`（18 行、6900 字节、sha256=724033b8072d042030e74d8f20a6c6a346c6394fbe8de2e3915904c9e932d12c；impasse=0；修订一于 2026-12-17 重写 4 条 value=C-002/C-004/C-005/C-007，原因=旧三集 paraphrase 查重超限，只重写 value，其余 14 行及全部字段、键序、行序逐字节不变）；同目录 `source-note.md`（61 行、6771 字节、sha256=b55552f17e6e5d8b384e82ad4d6d9bc0949b9a95646a61913eac636187df9f6b，§8 含修订一记录）；交付目录恰含此两文件；round128-exec-report.md 验收 7 项全 PASS。落盘文件与外部产出逐字节一致（`cmp` identical，落盘 sha256 实测同上）。本批执行方独立复跑机械校验 6 项全部 PASS 并与第 128 轮验收实测逐项一致：① 结构（18 行可解析、恰 6 字段键序一致、紧凑 JSON、末尾单换行、impasse=0）；② 映射（C-001…C-018 行序/expected/key 与执行单 §3 表逐行一致、track 全 paraphrase、derivation 统一、无重复 ID）；③ 禁词零出现（方法编号形态 + 16 术语英文名 + 全部 label_zh + 8 方法主名全称含中英成分，大小写不敏感）；④ 长度 51–57（最短 C-017=51、最长 C-003=57，均在 30–120 建议区间）；⑤ value 非 expected 条目字段子串，条目 LCS 实测最大=2（≤4）；⑥ 三定义文件全文连续重合实测最大=4（C-018，<6）；旧三集 paraphrase 查重（NFKC+casefold 双形态取严）LCS 实测最大：主=5、留出=5、验证=6（0 超限、0 全等）；桥接表 surface 最大=2、整行最大=2（只读披露，未据此调词）。
- **文件信息**：`knowledge/confirmation-testset.jsonl` 新建 18 行、6900 字节、sha256=724033b8072d042030e74d8f20a6c6a346c6394fbe8de2e3915904c9e932d12c；`AGENTS.md` 仅 +1 行（549→550，knowledge/ 目录树 concept-bridges.jsonl 行之后、methods/ 行之前插入，numstat 1/0）；`spec/ACCESS_ZONES.md` 仅 +1 行（178→179，§2 数据区准入登记 concept-bridges 行之后插入，numstat 1/0，D 区登记 29→30）；`knowledge/glossary-usage.json` 经 `check_glossary_usage.py --write` 恰好 1 次重生成（两处插行全部完成后执行，随后只读复查 rc=0，未再 `--write`），实测 diff 24/24 纯行号位移：键数/位置总数 1277/(file,form) 集合与开工基线一致，剥离行号后 JSON 深度全等（24 处行号 +1、1253 处不变），`GLOSSARY.md` 零 diff，未手改；`CHANGELOG.md` 仅末尾追加本条，历史条目逐字节不动。
- **门禁 5 条（追加本条后末次实测，全 rc=0；提交时钩子复跑）**：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（378 个跟踪文件，D 30/O 30/P 145/C 173/未归类 0，0 错误，新 D 区文件已登记）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 27 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。维护检查 `check_anchors.py`（144 md、17 规则、12 来源、24 基线锚，0 错、8 警、375 提示）、`check_state.py`（HEAD 领先 `v0.9.0` 40 个提交为提交前实测，本批提交后 41，+1 属预期）、`check_glossary_usage.py`（只读 rc=0）、`check_unusable_at_small_scale.py`（主 15/18、留出 16/18，并集 flagged=marked=4 条 Deliverable/M-EST-01/M-QUAL-01/M-STATUS-01 不变，missing/extra 空，CHARTER 一致）、`check_concept_bridges.py`（PASS，60 行，表 sha256=1c5b184d3855537114f69afb5da50588ce453c47ac6339566556f92110573432 与语义源锁=4cd6584cd5762e1e40fae7fe602845acbe0ef86d39b2a69475da8e1394a44098 双哈希不变）均 rc=0。
- **提交与发布口径**：单提交、父 `5731f8a356b3461b4be136dcbdeb9b499d0465c2`、提交信息以「批次 0247：」开头；正常提交（钩子全开，不使用 `--no-verify`、无 Hook-Bypass trailer）；不打 tag、不 push；`main` 仍 `d82247c8…`、`v0.9.0^{commit}` 仍 `9a6d0fac…`；`dist/` 不入库。涉及文件恰 5 个。**提交前未对确认集运行任何检索或评估**（预注册在先）；只读验证（新集桥接模式主判定 + 默认模式对照 + 旧三集默认模式回归底线）在提交后进行，结果仅入执行报告 round129-exec-report.md，不入库、不改任何判定文件或标记。
- **关联**：第一百二十八轮独立撰写任务单 round128-t254-confirmation-independent-writing.md 与外部交付 confirmation-r128/（queries.jsonl + source-note.md）；round128-exec-report.md（验收 7 项全 PASS）；ADR-0043（预注册协议、F1 阈值控制停机、F7 口径）；ADR-0042（superseded，技术资产不变）；批次 0244 先例（纯登记/只读取证单 L3 口径）；T-254（保持 open）；执行报告 round129-exec-report.md。

## 批次 0248 — 2026-12-17（T-254 按人类裁定挂起，第一百三十轮；L3 免复核）

- **人类裁定与依据**：2026-12-17 人类责任方就第 129 轮反馈裁定「那就挂起」T-254。依据 `round129-exec-report.md`：批次 0247 提交后确认集只读验证桥接模式主判定 5/18 = 0.2778 < 0.9（impasse=0、桥接命中 0；默认模式对照同为 5/18），旧三集默认模式回归复现基线（主 51/54：exact 18/18、derived 18/18、paraphrase 15/18；留出 16/18；验证 9/18）；按 `adr/0043-c1-concept-bridges-prereg-amendment.md` F1 停止，不调参、不落地、不宣称。
- **变更范围（恰 2 路径）**：`TODO.md` 仅 T-254 行（第 248 行）状态单元替换为挂起注记，其余逐字节不动，行数仍 249（`git diff --numstat` 为 `1 1`）；`CHANGELOG.md` 仅末尾追加本条（`git diff --numstat` 为 `8 0`）；其余路径零改动。
- **挂起口径**：T-254 仍为 `open`（非 `done`/`dropped`）；本批不宣称 C1 达标、M6 closed、语义检索或改进有效；不改 `CHARTER.md`、不改 `unusable_at_small_scale` 标记、不改默认检索行为、不改 `adr/**`、不改脚本/测试集/桥接表；已曝光确认集永久降级为回归/开发用途；解挂须人类另行裁定，并按 ADR-0043 换全新未见集先预注册、再非同源独立撰写、再只读验证。
- **门禁与检查**：门禁 5 条与维护检查全部 rc=0（详见当批执行报告）；`check_glossary_usage.py` 只读通过，本轮未运行 `--write`；`check_state.py` 的 HEAD 领先 `v0.9.0` 提交数提交后 +1 属预期。
- **关联**：`round129-exec-report.md`；`round129-t254-confirmation-prereg.md`；ADR-0043；T-254（保持 `open`、挂起注记）。

## 批次 0249 — 2026-12-18（T-156 关闭并立 T-256；批次 0248 日期勘误注记；第一百三十二轮；L3 免复核）

- **人类裁定与依据**：2026-12-18 人类责任方裁定：T-156 按方案甲处置（关闭素材库交付、残留缺口拆出新项）；观察①用 CHANGELOG 注记；观察②只改包外 README；D6 按护栏单次预注册重开（本批不执行重开本身）。依据 `round132-d6-reopen-risk-and-t156-options.md` 与执行单 round132-registration-and-blindreadme.md（L3 免复核，依据 `AGENTS.md` 9.6.2）。
- **变更范围（恰 2 路径）**：`TODO.md` 仅 T-156 行（第 190 行）状态单元格 `open`→`done` 修改 + 末尾紧邻追加 T-256 行（第 250 行），其余逐字节不动，行数 249→250（`git diff --numstat` 为 `2 1`）；`CHANGELOG.md` 仅末尾追加本条（`git diff --numstat` 为 `11 0`），原 1805 行逐字节不动；其余仓库路径零改动。
- **T-156 关闭口径**：素材库交付已完成——ADR-0020 素材库、`validation/cases/MANIFEST.md`、24/24 公开案例输入就绪（批次 0202 §5 已核）；关闭不表示 D6 达标或 7/24 已复现；7/24 在当前 HEAD 不可复现及配置/期望/工件一致性缺口与 D6 新版本单次预注册重开治理拆出，由新立 T-256（`open`，含 ①–⑤ 工作项，执行前须取得人类对聚合口径、成功判据、独立评审人的裁定并通过外部模型可用性前置门）承接。
- **观察①勘误注记**：「批次 0248 标题日期为 2026-12-17，实际执行与提交时间为 2026-12-18T19:21:19+08:00（HEAD `1325d208aedd08b239aab105b485a7ed96f5d011`）；原条目内容与范围不变，仅补记时间差。」
- **观察②说明（包外既成事实，不入本提交）**：包外 `blind-review-package/README.md` §2 已修订（修订前 sha256=d120c06e0e4f40cb0afc01564caf203de61afa194ac2099ac3177257af9b7d29 → 修订后 sha256=d650bcbaa921bb8ee3ce7e0cc7783abe727744cd13d1f5ac99757df5e028c474），匿名臂轮次/题次数明细移入包外私有说明 `round132-artifacts/exclusion-notes.private.md`（评审人不可见）；严口径去标识 grep 与 README 明细 grep 均 rc=1 零命中（日志 `round132-artifacts/deident-recheck.log`）；`items/`（170 个文件）、`scoring-sheet.csv`（171 行）、`SCORING-RUBRIC.md`、映射文件均未改；详见第 132 轮执行报告。
- **不宣称口径**：本批不宣称 D6 达标、7/24 已复现、C1 达标、M6 closed 或 `v1.0.0` 可发布；T-254 保持 `open` 挂起（第 248 行原文不动）；T-248 不动；不为 D6 重开修改任何验收配置/任务集/工件，不调用外部模型 API。
- **门禁与检查**：门禁 5 条（追加本条后末次实测，全 rc=0；提交时钩子复跑）：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（378 个跟踪文件，D 30/O 30/P 145/C 173/未归类 0，0 错误）/ `check_checker_pins.py`（登记 14 个对象，维护期脚本 27 个未钉扎，快照一致，问题 0）/ `check_spec_pins.py`（区段 3、已登记 3、复核记录 0、问题 0）/ `check_ledger_invariant.py`（一致）。维护检查 `check_anchors.py`（144 md、17 规则、12 来源、24 基线锚，0 错、8 警、380 提示）、`check_state.py`（HEAD 领先 `v0.9.0` 42 个提交为提交前实测，本批提交后 43，+1 属预期）、`check_glossary_usage.py`（只读 rc=0，本轮未运行 `--write`）、`check_unusable_at_small_scale.py`（flagged=marked=4 条不变，missing/extra 空，CHARTER 一致）、`check_concept_bridges.py`（PASS，60 行，表 sha256 与语义源锁双哈希一致）均 rc=0。单提交、提交信息以「批次 0249：」开头、正常提交（钩子全开，不使用 `--no-verify`、无 Hook-Bypass trailer）、不打 tag、不 push；`build_dist.py` 重建 rc=0、`--check` rc=0（378 个文件逐字节一致），`dist/` 不入库。
- **关联**：`round132-d6-reopen-risk-and-t156-options.md`（评估单）；`round132-exec-report.md`（执行报告）；执行单 round132-registration-and-blindreadme.md；ADR-0020（素材库）；T-156（`done`）、T-256（新立 `open`）；批次 0248（勘误注记对象）、批次 0202 §5（24/24 输入核验）。

## 批次 0250 — 2026-12-18（D6-v2 单次预注册：固定变更集冻结；第一百三十三轮；L1 非同源复核待出）

- **人类裁定与依据**：2026-12-18 人类责任方四项前置裁定——①聚合口径=三轮多数票（每臂每题 3 轮独立运行，按退出码与 expected.exit_code 一致计题次通过，取三码多数；三码互异取主跑轮码，与 v1 weak-n3-analysis 同口径；不得跨配置或跨版本拼接题次）；②成功判据同意（机械 ≥90% 且 ≥31/34、人评 H5 总体可用性 ≥70% 全量盲评、控制臂差值 ≥20pp）；③评审人=非同源独立评审 agent（不得由执行会话、PM 会话或同源子代理担任，不得接触匿名映射）；④外部模型 API 可用性探针同意（后续轮次先探针，失败即终止；本轮冻结不调用外部 API）。控制臂差值口径更正：按 BASELINE.md §2 = 弱档挂技能臂通过率 − 弱档无技能臂通过率 ≥20 个百分点；S0 观测（弱档 vs 对照档 glm-5.2，v1 为 14.71pp）仅观测不是阈值，第 132 轮评估单把 20pp 写成弱档−对照档属引用错误，本批以 BASELINE.md §2 定义更正并冻结。依据执行单 round133-d6v2-preregistration.md。
- **变更范围（恰 43 个仓库文件，未新增/删除仓库文件，`git ls-files` 378 不变）**：主配置与 V-CFG09-GBP 注册 CFG-16={currencies:[CNY,USD,EUR,JPY,GBP]}、CFG-17=36500（其余键不变），主新摘要 sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9、变体新摘要 sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84，旧摘要 228bcbd6…abe8c / 9c08d7c3…cf548 保留于 lock history（两锁各追加 1 条，原条目未改）；34 个输入工件 config_ref 重戳新摘要（主 25 / 变体 9，item_digests 含 CFG-16/17 完整 16 项，输入 numstat 合计 +152/-76）；8 题 cost-budget 补 data.currency（CNY=D6-PUB-04/11、D6-SYN-08/09；GBP=D6-PUB-05/06/17/19；其余 26 题工件类型本无 currency 字段，未动）；task-set.json 六项改动（set_version=0.2.0-d6v2-preregistered、顶层 config_digest 新值、末尾 preregistration_note、D6-PUB-08/D6-SYN-03 expected 整体替换为 invalid/2（must_flag artifact.strict_required）含 expectation_note、D6-PUB-07/08/09 input_status planned→ready）；acceptance.json 三处（config.config_digest 新值 + previous_config_digest、majority_vote_adoption 裁定落地、顶层 preregistration_d6v2 预注册块；acceptance_version 与顶层 status 不变，runtime_evidence 其余原样）；README.md 仅第 11 行、BASELINE.md 仅第 162 行句末追加（§2 阈值与定义条款不变）；CHANGELOG.md 仅末尾追加本条，既往条目逐字节不动。v1 冻结快照归档于包外 /home/wgz/projects/skills/2026-12-10/round133-artifacts/v1-frozen-snapshot/（8 文件副本哈希与基线一致、inputs.sha256 34 行、manifest.sha256、说明 README）。TODO.md 未动（T-256 保持 open、T-254 保持 open 挂起注记、T-248 不动）。
- **34 题机械复跑实测（夹具自洽，非模型臂）**：退出码一致 34/34；宽松检查项 34/34；严格检查项 32/34——D6-PUB-08/D6-SYN-03 为 invalid（artifact.strict_required，依赖图缺 wbs_node_ids，退出码 2 与新期望一致，属预期注记非 violation）；关键题 D6-PUB-08/SYN-03/PUB-05/SYN-09 状态与执行单 T4.4 逐项一致；D6-PUB-15/SYN-05 双 violation 与 D6-SYN-02 critical_path=cannot 均与 v1 run.json 完全一致（既有状态，非本批变化）。原始输出与汇总见包外 round133-artifacts/rerun-outputs/ 与 rerun-summary.json。
- **门禁与检查**：门禁 5 条（追加本条后末次实测，全 rc=0；提交时钩子复跑）：`test_pm_runtime.py`（通过 174 项、失败 0 项）/ `check_no_raw_material.py`（378 个跟踪文件，0 错误）/ `check_checker_pins.py`（问题 0）/ `check_spec_pins.py`（问题 0）/ `check_ledger_invariant.py`（一致）。维护检查 `check_anchors.py`（0 错）、`check_state.py`（HEAD 领先 `v0.9.0` 提交数提交后 +1 属预期）、`check_glossary_usage.py`（只读 rc=0，本轮未运行 `--write`）、`check_unusable_at_small_scale.py`（flagged=marked=4 条不变）、`check_concept_bridges.py`（PASS，双哈希一致）均 rc=0。单提交、提交信息含「批次0250」与「第一百三十三轮」、正常提交（钩子全开，不使用 `--no-verify`）、不打 tag、不 push；提交 hash 实测见第 133 轮执行报告 round133-exec-report.md。
- **非宣称口径（原样）**：本预注册仅冻结 D6-v2 变更集与判定口径；**D6 未验收**，**C1 未达标声明**，**M6 未 closed**，**`v1.0.0` 不可发布**（T-154）。本批未调用任何外部模型 API，未运行模型臂，未产生任何新的模型通过率数字。v1 与 v2 跨配置不可比，不得拼接分数（T-150）。冻结后阈值、聚合口径、任务集与配置不得修改；本轮若失败或未达标即终止并如实记录。
- **关联**：执行单 round133-d6v2-preregistration.md；执行报告 round133-exec-report.md；v1 归档 round133-artifacts/v1-frozen-snapshot/；T-256（保持 open）；T-150/T-154；BASELINE.md §2；L1 非同源复核待 PM 另出同号复核单，复核通过前不得进入第 134 轮（API 探针 + 单次整轮重跑）。

## 批次 0251 — 2026-12-19（D6-v3 单次预注册：模型档位冻结；第一百三十七轮；L1 非同源复核待出）

- **授权与依据**：2026-12-18 人类责任方授权（第 135 轮反馈，原话）：「flash-lite 应该比较符合我们弱知识小模型的预期，GLM-5.3 和 K3 若可用，可以充当高智模型，若不可用，则从另外几个可用的模型中选择替代。模型更换我现在就可以授权，你或者执行者自行决定选择，不必征求我的同意」。依据第 136 轮执行报告 round136-exec-report.md（PM 验收 V1–V6 通过；sha256=835d83058107a786c545458a6d478ae1a66af3b7a5e57ef5b42af1c64fabfc9f）与探针结果 round136-artifacts/probes/probe-listed-models.jsonl（15 行）：/models 返回 7 模型；`sensenova-6.8-flash-lite` 2/2 可用、`glm-5.3` 1/2 不可用（run2 HTTP 429）、`kimi-k3` 0/2（2×HTTP 400 temperature 参数冲突，锁定 `temperature=0` 未改参）、`sensenova-6.9-flash` 2/2 可用、`deepseek-flash` 0/2（429）、`sensenova-6.8-flash` 2/2 可用、`sensenova-u1.6-lite` 0/2（503，仅事实登记不作选型依据）。按第 136 轮 §1.3 事前规则机械套用：弱档/无技能臂 `sensenova-6.8-flash-lite`；对照档按事前优先序 `glm-5.3`→`kimi-k3`→`sensenova-6.9-flash`→`deepseek-flash`→`sensenova-6.8-flash` 取首个可用 = `sensenova-6.9-flash`。依据执行单 round137-d6v3-preregistration.md。
- **变更范围（恰 5 个仓库文件，未新增/删除，`git ls-files` 378 不变）**：`validation/d6/BASELINE.md`（新增 §1.7「D6-v3 模型档位（2026-12-18 预注册）」，既有行零改动）；`validation/d6/acceptance.json`（顶层 `status` 更新为 `d6v3_models_preregistered_awaiting_full_rerun`；`baseline_models` 末尾新增 `preregistered_d6v3_arms`；新增顶层 `preregistration_d6v3` 预注册块；`thresholds`/`config`/`sensitivity`/`task_set`/`case_manifest`/`runtime_evidence`/`preregistration_d6v2` 与 `baseline_models` 既有字段含 v1 记录逐字保留）；`validation/d6/README.md`（仅表格第 13 行：模型双臂行改为 D6-v3 预注册（批次 0251，未执行））；`TODO.md`（仅 T-256 行状态单元格追加注记，保持 `open`，行数仍 250）；`CHANGELOG.md`（仅末尾追加本条，既往条目逐字节不动）。变更前 5 文件副本与 manifest.sha256 归档于包外 round137-artifacts/v3-prereg-snapshot/（哈希与开工基线一致）。
- **冻结继承项（D6-v2 → D6-v3 不变）**：配置摘要 sha256:904a0dcf…cab8d9、变体 V-CFG09-GBP 摘要 sha256:2450eb09…60ff84、任务集 `0.2.0-d6v2-preregistered`（34 题）、阈值（机械 ≥90% 且 ≥31/34；人评 H5 总体可用性 ≥70% 全量盲评，分母=有合法输出题次；控制臂差值 ≥20pp=弱档挂技能−弱档无技能）、聚合口径（三轮多数票，三码互异取主跑轮码）、人评盲评协议（非同源独立评审 agent，不得接触匿名映射）、敏感性 S0/S1/S2 定义全部不变；三档锁定参数不变（`temperature=0`、`top_p=1`、`max_tokens=32768`、`stop=[]`、`stream=false`、`response_format={"type":"json_object"}`；`seed` 不发送，其余采样参数不设置）。三档均 SenseNova 端点 `https://token.sensenova.cn/v1`，密钥变量名（仅名）`HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY`。D6-v3 为新版本，须单次整轮重跑（3 臂 × 3 轮 × 34 题）方可产生结果。
- **门禁与检查**：5 条门禁（`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`）与维护检查（`check_state.py`、`check_anchors.py`、`check_glossary_usage.py` 只读（本轮未运行 `--write`）、`check_unusable_at_small_scale.py`、`check_concept_bridges.py`、`build_dist.py` 重建后 `--check`）全 rc=0（追加本条后末次实测，输出存包外 round137-artifacts/gates.txt；提交时钩子复跑；`check_state.py` 的 HEAD 领先 `v0.9.0` 提交数提交后 +1 属预期）。单提交、提交信息以「批次 0251：」开头并含「第一百三十七轮」、正常提交（钩子全开，不使用 `--no-verify`、无 Hook-Bypass trailer）、不打 tag、不 push；`main` 仍 `d82247c8…`；`dist/` 不入库；提交 hash 实测见第 137 轮执行报告 round137-exec-report.md。
- **非宣称口径（原样）**：本预注册仅冻结 D6-v3 模型档位映射与继承口径；**D6 未验收**，**C1 未达标声明**，**M6 未 closed**，**`v1.0.0` 不可发布**（T-154）。本批未调用任何外部模型 API，未运行模型臂，未产生任何新的模型通过率数字。v1/v2/v3 数据不得拼接、不得合并计分（T-150）。冻结后不得修改模型映射、阈值、聚合口径、任务集或配置。
- **关联**：执行单 round137-d6v3-preregistration.md；执行报告 round137-exec-report.md；第 136 轮执行单 round136-listed-models-fixed-param-probe.md 与报告 round136-exec-report.md；第 133 轮批次 0250（D6-v2 预注册冻结）；T-256（保持 `open`）；T-150/T-154；T-254（保持 `open` 挂起，不动）；T-248（不动）；L1 非同源复核待 PM 另出同号复核单，复核通过前不得进入 D6-v3 整轮重跑。

## 批次 0252 — 2026-12-19（D6-v3 预注册修订：模型身份改为运行时绑定并记录；第一百三十八轮；L1 非同源复核待出）

- **触发与采纳理由**：人类责任方 2026-12-19 反馈（原话摘要）：「模型档位冻结也许不是个好主意。LLM发展太快，今天的小参数量模型很可能能力会超过过去参数量更大的模型……冻结模型档位既无必要，现实中也不太可能，因为模型provider可能用更新的模型替换了过去冻结的档位」。采纳：同名模型可能被服务商随时替换，字符串冻结不保证权重不变、无法保证可复现；预注册冻结的是**方法与规则**（臂结构、选型规则、锁定参数、配置摘要、任务集、阈值、聚合口径、盲评协议、非宣称），**不永久冻结模型型号字符串**；模型身份改为每次整轮运行开始时按选型规则绑定并把实际服务模型记录进运行清单。人类提及的「小模型智力密度每三个月翻番」为产业方说法，未经独立验证，本修订不以其为前提；修订依据是同名模型被替换的运行事实与可复现性要求。依据执行单 round138-d6v3-binding-policy-amendment.md。
- **修订对象与历史保留**：批次 0251 的「D6-v3 三档映射（批次 0251 冻结，不得更改）」「冻结后不得修改模型映射」等表述过度且不可验证，由本批修订为「初始绑定（注册时预期）+ 运行时按规则复核并记录」；批次 0251 的 CHANGELOG 历史条目与 round137-artifacts/v3-prereg-snapshot/ 快照保留不改写，修订事实由本条与本批改后的当前文件承载。
- **变更范围（恰 5 个仓库文件，未新增/删除，`git ls-files` 378 不变）**：`validation/d6/BASELINE.md`（§1.7 标题/小标题修订 + 追加 §1.7.1 运行时绑定政策，其余既有行逐字不动）；`validation/d6/acceptance.json`（`preregistration_d6v3` 的 `status` 改为 method_frozen_binding_runtime_verified_awaiting_full_rerun、三档 `arms` 各增 binding_role 标注、新增 `model_binding_policy`（frozen/runtime_bound/rules/initial_expected_binding/产业说法注记/取代注记）、`reopen_guards` 前两条修订、`frozen_change_set` 的 scope 与 comparability 各追加运行时绑定句；`baseline_models.preregistered_d6v3_arms` 的 status 改为 preregistered_initial_binding_not_executed 并新增 binding_policy_ref；顶层 status 与 thresholds/config/sensitivity/task_set/case_manifest/runtime_evidence/preregistration_d6v2 及 baseline_models 其余字段含 v1/v2 记录逐字未动）；`validation/d6/README.md`（仅第 13 行）；`TODO.md`（仅 T-256 行状态单元格追加注记，保持 `open`，行数仍 250）；`CHANGELOG.md`（仅末尾追加本条，既往条目逐字节不动）。变更前 5 文件副本与 manifest.sha256 归档于包外 round138-artifacts/v3-prereg-amend-snapshot/（哈希与开工基线一致）。
- **运行时绑定规则（写入 BASELINE.md §1.7.1 与 acceptance.json#/preregistration_d6v3/model_binding_policy）**：每次整轮重跑开工前按选型规则重新核实可用性并生成 binding-manifest（三臂 provider/端点/请求 model/密钥变量名/挂载状态、/models 快照哈希、时间戳、跑题前固定参数探针确认的响应 model 字段、binding_id、状态），跑题前写入即固定；一次 campaign 只允许一个绑定；不得试跑多个模型后挑结果最好的；禁止按任务结果反选或替换模型；运行中响应 model 与绑定不符或 provider 中途替换/下架 → 停跑、作废本轮 campaign、如实记录、按新绑定整轮重跑；已产生任何结果后再换绑定/模型 → 记为新版本（D6-v4…）并整轮重跑，不得拼接（T-150）；尚未跑题前按规则重绑并记录清单，仍属 D6-v3。当前初始绑定仍为 `sensenova-6.8-flash-lite`（弱档/无技能臂）、`sensenova-6.9-flash`（对照档），开工前按规则复核，不可用即按优先序重选并记录，不改阈值与参数。
- **门禁与检查**：5 条门禁（`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`）与维护检查（`check_state.py`、`check_anchors.py`、`check_glossary_usage.py` 只读（本轮未运行 `--write`）、`check_unusable_at_small_scale.py`、`check_concept_bridges.py`、`build_dist.py` 重建后 `--check`）全 rc=0（追加本条后末次实测，输出存包外 round138-artifacts/gates.txt；提交时钩子复跑；`check_state.py` 的 HEAD 领先 `v0.9.0` 提交数提交后 +1 属预期）。单提交、提交信息以「批次 0252：」开头并含「第一百三十八轮」、正常提交（钩子全开，不使用 `--no-verify`）、不打 tag、不 push；`main` 仍 `d82247c8…`；`dist/` 不入库；提交 hash 实测见第 138 轮执行报告 round138-exec-report.md。
- **非宣称口径（原样）**：本预注册仅冻结 D6-v3 方法与规则及继承口径；**D6 未验收**，**C1 未达标声明**，**M6 未 closed**，**`v1.0.0` 不可发布**（T-154）。本批未调用任何外部模型 API，未运行模型臂，未产生任何新的模型通过率数字，未宣称模型能力。v1/v2/v3 数据不得拼接、不得合并计分（T-150）；跨绑定结果不得拼接。
- **关联**：执行单 round138-d6v3-binding-policy-amendment.md；执行报告 round138-exec-report.md；第 137 轮执行单 round137-d6v3-preregistration.md 与报告 round137-exec-report.md；T-256（保持 `open`）；T-150/T-154；T-254（保持 `open` 挂起，不动）；T-248（不动）。
- **后续接口**：L1 非同源复核对象为批次 0251+0252 合并后的当前状态（PM 另出同号复核单）；通过后出 D6-v3 单次整轮重跑执行单（含 binding-manifest 生成与响应 model 一致性校验）；盲评由非同源独立评审 agent 做 H5 全量盲评；结果交人类裁定。复核通过前不得进入 D6-v3 整轮重跑。

## 批次 0253 — 2026-12-19（D6-v3 机械面失败终止与治理登记；第一百四十一轮；同号复核待出）

- **授权与依据**：人类责任方 2026-12-19 反馈（原话）：「要登记。另外，我们要看看现在离目标有多远」。依据第 140 轮 PM 验收与裁定记录 round140-artifacts/pm-acceptance-and-ruling-r140.md（sha256=e51c623c81d77f27b6cc3c262bbcdf2f21843435413e9cc58c10e053d4665a9f，55 行）、第 140 轮执行报告 round140-exec-report.md（实测 sha256=258f5875036e71ffdd2c63cee05f6e13860efaf2ec57aeb5bb4cab80e28b5afe）、第 140 轮执行单 round140-d6v3-single-rerun.md 与本轮执行单 task-briefs/round141-register-d6v3-termination.md（sha256=bff1bf8c5373bf2f331d1b242a361b74960bc5f6068cdeb40ef7e1dbf8887db0，172 行）。**缮写错误更正**：原执行单 §1.2 `output_invalid` 臂分布「weak 40 / control 6 / noskill 0」为 PM 出单缮写错误，按 PM 更正函 round141-artifacts/pm-erratum-r141.md（实测 sha256=82ba598bc9e87019331275bd79a64cd5a81d9a3151a866fb79e6e0ac346c3f59，33 行）更正为 **weak 40 / control 2 / noskill 4**（总数 46、全部 `finish_reason=length` 不变），以第 140 轮封存产物为准（9 份 run JSONL 逐条重数、legal-instances.json excluded 按臂计数、mechanical-summary.json 臂计数、第 140 轮执行报告 §8 四路证据一致）；执行方曾因该矛盾按执行单 §5 停点（S4 类，T1 前零改动；初版停点报告已逐字节归档 round141-artifacts/stop-report-initial.md，sha256=f8508b16b6370436dd743d7bb8639565eb3fa10023f751815c268db2c32d6c1b，105 行），PM 独立复核属实后以更正函解除并续做 T1–T6；原执行单与更正函均不改动仓库文件。
- **登记事实（第 140 轮 2026-12-19 执行，逐字依据封存产物）**：D6-v3 单次整轮重跑由非同源第三方执行方完成，3 臂 × 3 轮 × 34 题 = 306 题次，9 份 run JSONL 齐备，`call_failed=0`；运行绑定 `binding_id=d6v3-b1`、状态 `bound_ready`、运行中无 rebound；三臂 provider 均 `sensenova`，端点 `https://token.sensenova.cn/v1/chat/completions`，密钥环境变量名（只登记名）`HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY`；弱档/无技能臂 `sensenova-6.8-flash-lite`、对照档 `sensenova-6.9-flash`；`model_id` 与 `response_model` 均与绑定 306/306 一致；锁定参数未变（`temperature=0`、`top_p=1`、`max_tokens=32768`、`stop=[]`、`stream=false`、`response_format={"type":"json_object"}`，`seed` 不传）。三轮多数票机械通过率：弱档挂技能 13/34=38.24%、对照档 9/34=26.47%、弱档无技能 2/34=5.88%；机械阈值 ≥90% 且 ≥31/34 三臂均未达（无技能臂仅观测对照）；S1=弱档挂技能−弱档无技能=32.35 个百分点（≥20pp 项满足，但成功判据为合取，不构成成功）、S0=弱档挂技能−对照档=11.76 个百分点（仅观测）。`cannot_evaluate` 题次 weak 17 / control 70 / noskill 0；`output_invalid` 46 条（weak 40 / control 2 / noskill 4，全部 `finish_reason=length`）；合法题次 260、排除 46；三轮一致题数 13/29/31；tie-break：weak `D6-PUB-05`、`D6-PUB-16`，control `D6-PUB-02`、`D6-PUB-12`。**结论：机械面失败，按预注册「单次预注册、固定变更集、失败即终止」终止 D6-v3，不派发 H5 盲评**。盲评包 v3 已生成并封存（263 文件，`ITEM-0001`…`ITEM-0260`，回填表 260 行全空，种子 20261219，私有映射未进入包内），因终止未派发、未评审、未回填。S4 去标识扫描 8 条命中（manifest 2、工件 JSON 6）均为业务字段（`expected_relation`、`weaknesses`、检查项 `expected` 等），人类责任方 2026-12-19 裁定属业务合法命中、非身份/机械判定泄漏，S4 例外放行。人类责任方同日裁定：不构成 D6 达标、不宣称 C1 达标、不宣称 M6 closed、`v1.0.0` 不可发布；后续是否重开新版本（如 D6-v4）或调整路线由人类另行裁定，本批不作决定、不预判。
- **变更范围（恰 5 个仓库文件，未新增/删除，`git ls-files` 378 不变）**：`CHANGELOG.md` 仅末尾追加本条（既往 1845 行逐字节不动）；`validation/d6/acceptance.json` 仅两处（顶层 `status` 改为 `d6v3_mechanical_failed_terminated`；`preregistration_d6v3` 之后新增顶层 `evaluation_d6v3` 登记块，含更正后臂分布 40/2/4；`preregistration_d6v3`（含其内部 status，保留为预注册时点快照）/`preregistration_d6v2`/`thresholds`/`config`/`sensitivity`/`task_set`/`case_manifest`/`runtime_evidence`/`baseline_models` 逐字保留）；`validation/d6/BASELINE.md` 仅末尾追加 §7「D6-v3 执行与终止登记」（前 309 行逐字不动，§1.7/§1.7.1 为预注册时点快照保留不改，§6 与阈值口径定义不变）；`validation/d6/README.md` 仅第 13 行（其余 68 行逐字不动）；`TODO.md` 仅 T-256 行状态单元格追加注记（保持 `open`，行数仍 250；T-154/T-254/T-248 不动）。变更前 5 文件基线副本与 manifest.sha256 归档于包外 round141-artifacts/baseline-snapshot/（哈希与执行单 §2.1 一致）。
- **门禁与检查**：5 条门禁（`test_pm_runtime.py` / `check_no_raw_material.py` / `check_checker_pins.py` / `check_spec_pins.py` / `check_ledger_invariant.py`）与维护检查（`check_state.py`、`check_anchors.py`、`check_glossary_usage.py` 只读（本轮未运行 `--write`）、`check_unusable_at_small_scale.py`、`check_concept_bridges.py`、`build_dist.py` 重建后 `--check`）全 rc=0（追加本条后末次实测，输出存包外 round141-artifacts/gates.txt；提交时钩子复跑；`check_state.py` 的 HEAD 领先 `v0.9.0` 提交数 46→提交后 47 属预期，只记录不改 manifest）。单提交、提交信息以「批次 0253：」开头并含「第一百四十一轮」、正常提交（钩子全开，不使用 `--no-verify`、无 Hook-Bypass trailer）、不打 tag、不 push；`main` 仍 `d82247c8…`；`dist/` 不入库；提交 hash 实测见第 141 轮执行报告 round141-exec-report.md。
- **非宣称口径（原样）**：**D6 未验收**，**C1 未达标声明**，**M6 未 closed**，**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`，T-154 不关闭。本批为治理登记，不产生新结论、不改阈值/配置/任务集/脚本/冻结证据，未调用任何外部模型 API、未产生任何新的模型通过率数字。v1/v2/v3 数据不得拼接、不得合并计分（T-150）。
- **关联**：执行单 task-briefs/round141-register-d6v3-termination.md；PM 更正函 round141-artifacts/pm-erratum-r141.md；执行报告 round141-exec-report.md（含停点经过；初版停点报告 round141-artifacts/stop-report-initial.md）；第 140 轮执行单 round140-d6v3-single-rerun.md、执行报告 round140-exec-report.md 与 round140-artifacts/**；批次 0251/0252（D6-v3 预注册与运行时绑定修订）；T-256（保持 `open`）；T-150/T-154；T-254（保持 `open` 挂起，不动）；T-248（不动）；同号第 141 轮复核验收记录待 PM 另出。

## 批次 0254 — 2026-12-19（v0.10.0 发布批：非 D6 收尾 + T-248 取消 p1-1 工作流 + 周期维护清单，第一百四十二轮）

- **授权与版本判定**：用户 2026-12-19 指令原话：「B，先做非D6的其它边边角角收尾，包括p1-1分支合并到main并取消该分支。然后做c，调整验收要件。先做B，看看能不能一轮收拾干净，打tag并推送，然后再讨论调整验收要件」。三裁定：tag 取 v0.10.0；范围仅发布收尾（其余 73 open 原样保留）；check_clause_basis 既有 rc=1 记录不修。按 ADR-0003：v0.9.0..HEAD 47 提交新增 21 文件（6 ADR+2 方法声明+5 知识测试集+8 脚本），无不相容变更→minor→0.10.0，非纯勘误不取 patch。发布按 ROADMAP §7（5 门禁 rc=0、对应批次、manifest↔tag 一致）；不改发布点表与 v1.0.0 门槛。
- **范围（恰 4 文件，无新增/删除，ls-files 仍 378）**：manifest.json 仅 3 字段（package_version 0.9.0→0.10.0、release_tag v0.9.0→v0.10.0、release_state development→released；pm_contract_version 仍 "0.1"，10 行）；CHANGELOG.md 仅追加本条（前 1854 行逐字节不变）；TODO.md 仅 T-248 行 open→done（250 行不变，done 114/open 73）；ROADMAP.md 仅第 13 行（313 行不变）。
- **T-248（done）**：按人类裁定 2026-12-14「取消 p1-1 留待下一次仓库 tag」，本轮 tag 触发。main ff-only 快进 d82247c→5dc1359（无合并提交，发布提交之父即 5dc1359）；删 .pm-worktrees/p1-1 工作树、本地分支 p1-1、origin/p1-1（pre-push 正常通道）；此后主检出 main 直接提交。backup-* 分支保留。
- **ROADMAP 第 13 行**：v0.5.1（2026-11-14）→v0.10.0（2026-12-19，已推送 origin）；仅该行；§8「发布点以 annotated tag 为准」不变。
- **周期维护清单全表**（scripts/README.md 维护期表全部行；只读，未用 --write；rc 为打 tag 后终态；check_state 预跑 rc=1 属预期）：

| 命令 | rc | 摘要 |
|---|---|---|
| `python3 scripts/check_state.py` | 0 | STATE 对账 378 文件；manifest 0.10.0↔v0.10.0（released）；[通过] |
| `python3 scripts/check_anchors.py` | 0 | 144 md/17 规则；0 错/8 警/396 提示（既有） |
| `python3 scripts/check_ledger_landings.py` | 0 | 13 条目/12 active；0 错/1 警（SPRINGER 既有） |
| `python3 scripts/check_three_table.py` | 0 | 三表一致；A.2 指纹 c4297dd2671d |
| `python3 scripts/check_coverage_gate.py` | 0 | 子句 41/正例 43/负例 48/样例 69/问题 0 |
| `python3 scripts/test_coverage_gate.py` | 0 | 负例 4 条全阻断 |
| `python3 scripts/check_glossary_usage.py` | 0 | 106 术语/1277 位置；0 错/25 警（既有） |
| `python3 scripts/check_method_registry.py` | 0 | 5 方法/17 判定 PASS 17/FAIL 0 |
| `python3 scripts/check_method_p6.py` | 0 | 3 声明/27 判定 PASS 27/FAIL 0 |
| `python3 scripts/check_gap_ledger.py` | 0 | 29 条（open 8/closed 21）；到期 0 |
| `python3 scripts/check_dependency_pins.py` | 0 | 3 包/279 文件；RECORD 262 项一致 |
| `python3 scripts/check_clause_basis.py` | 1 | 既有缺陷记录不修：D6-5-MILESTONES 漂移（spec/D6_REBASELINE_PROPOSAL.md#5.），v0.9.0 归档同 rc=1；人类裁定 2026-12-19 记录不修、不阻断发布，未 --write |
| `python3 scripts/check_runtime_objects.py --check` | 0 | 再生成字节一致（4 警既有） |
| `python3 scripts/validate_ontology.py --matrix` | 0 | 24 shapes/0 unexpected |
| `python3 scripts/config_codes.py --self-check` | 0 | 19 项四类归属可区分 |
| `python3 validation/checker-prototype/checker.py --quiet` | 0 | 样例 69/69 通过 |
| `python3 validation/checker-prototype/checker.py --aggregation-order` | 0 | 顺序无关偏离 0 |
| `python3 validation/checker-prototype/checker.py --missing-key-sweep --quiet` | 0 | 空对象 17/17 抛 KeyError |
| `python3 validation/checker-prototype/checker.py --null-sweep --quick` | 0 | null 80/80 cannot_evaluate |
| `python3 validation/checker-prototype/checker.py --nested-missing-sweep --quiet` | 0 | 嵌套缺键 53/53 偏离 0 |
| `python3 validation/checker-prototype/checker.py --enum-sweep --quiet` | 0 | 枚举 5/5 偏离 0 |
| `python3 scripts/check_unusable_at_small_scale.py` | 0 | 通过；与 C1 现状一致 |
| `python3 scripts/check_concept_bridges.py` | 0 | PASS 60 行；冲突 0 |
| `python3 scripts/build_dist.py` 重建后 `--check` | 0 | 重建字节一致；dist/ 未入库 |
| `check_glossary_sync` | 不适用 | 未实现（T-090） |
| `python3 scripts/check_changelog_archive.py` | 不适用 | 本批无归档动作；不猜参数、不改脚本 |

完整原始输出见 round142-artifacts/maintenance-pretag.txt / maintenance-posttag.txt 与第 142 轮执行报告。

- **发布路径**：H1→annotated tag→check_state 取证→确认远程无 tag→删本地 tag→回填→amend（同一信息，独立顶格行 Release-Target: v0.10.0）→重打 tag→复跑逐字核对（沿 0206/0207 先例）。钩子全开，无 --no-verify/Hook-Bypass trailer，不 force push，旧 4 tag 不动；提交 hash 不自引用（见执行报告）。
- **发布证据**（python3 scripts/check_state.py 打 tag 后 rc=0 输出原文；adr/0029 D5 第 2 项，位置固定）：

```
STATE 对账：378 个跟踪文件，16 条目录默认值，5 条例外，状态取值 6 个
发布一致性：manifest 0.10.0 ↔ v0.10.0（released）
[通过] 全部跟踪文件均有合法状态，例外表无悬空条目；发布点一致。
```

- **非宣称口径（逐条）**：D6 未验收（D6-v3 机械面失败按预注册终止，不构成达标）；C1 未达标声明不撤销；M6 未 closed；v1.0.0 不可发布，T-154 保持 open；T-256 保持 open；T-254 保持 open 挂起不动；T-209 保持 open（pm_contract_version 仍 "0.1"）；T-147/T-148/T-149/T-150/T-155/T-158～T-165/T-168～T-183 等全部保持 open；v1/v2/v3 数据不得拼接（T-150）；第 133–141 轮封存证据与 v1 目录不改动；dist/ 不入库。
- **S3 停点与更正**：初稿追加 9332B 触 RM-SIZE（HEAD 517441B+追加须≤524288B）停 S3/S7；更正函 pm-erratum-r142.md（sha256=dd596cb1ec9503e0d9d1a288271e53f82c9b3c31147528c55146e35f1f922970）裁定仅压文辞、要素保留，完整输出移至证据与报告。
- **关联**：执行单 task-briefs/round142-release-cleanup-v0100.md；执行报告 round142-exec-report.md 与 round142-artifacts/（含 release-evidence.txt）；先例批次 0206/0207。
