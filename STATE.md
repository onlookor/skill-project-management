## 状态台账

**用途**：登记本目录中每个文件的当前状态。变更历史见 `CHANGELOG.md`；待办与任务状态见 `TODO.md`。本台账不记录历史批次，也不记录任务级待办。

**维护规则**：状态按目录给默认值，只有例外才逐文件标注。文件新增、删除或移动时更新默认值或例外表；一次性的内容变更写入 `CHANGELOG.md`，未完成工作写入 `TODO.md`。计划中但尚未创建的文件不登记；`ROADMAP.md` 的里程碑不改变文件状态。

**对账**：`python3 scripts/check_state.py` 以 `git ls-files` 为准核对本台账——文件漏登、登了未跟踪的文件、状态值非法均报错并以非零码退出。

**状态取值**：

- `active`：当前有效，可被引用或执行。
- `skeleton`：结构已建立，内容待填充。
- `template`：模板，不承载现行内容。
- `example`：示例，非规范。
- `accepted`：已接受的决策记录。
- `dormant`：已裁定休眠。保留不删，但不计为运行期收益、不得作为现行断言的依据；复活条件见对应 `TODO.md` 条目。

## 目录默认值

按最长前缀匹配；`./` 表示根目录下不含目录前缀的文件。

| 范围 | 默认状态 |
|---|---|
| `./` | `active` |
| `.githooks/` | `active` |
| `spec/` | `active` |
| `spec/pilot/` | `example` |
| `contracts/` | `active` |
| `contracts/examples/` | `example` |
| `knowledge/` | `active` |
| `ontology/` | `dormant` |
| `ontology/fixtures/` | `example` |
| `adr/` | `accepted` |
| `scripts/` | `active` |
| `validation/` | `active` |
| `runtime/` | `active` |
| `runtime/templates/` | `template` |
| `runtime/demo/` | `example` |
| `runtime/demo/out/` | `example` |

`ontology/` 的默认值 `dormant` 不是目录约定，而是已落档的裁定：`ROADMAP.md` 第 1 节说明 7.6（`CHANGELOG.md` 批次 0080，2026-11-15）与 `TODO.md` T-152；复活条件同见 T-152。

## 例外

| 文件 | 状态 | 说明 |
|---|---|---|
| `adr/ADR-TEMPLATE.md` | `template` | 模板，不承载已接受的决策 |
| `adr/0013-unified-adjudication-of-check-semantics.md` | `skeleton` | 文件内状态为 `proposed`（修订中），尚未重新接受 |
| `spec/RAW_MATERIAL_ADMISSION.md` | `active` | 已批准的改造方案记录，非现行规范；规范性以 `CONSTITUTION.md` 第 13 条与准入区表为准 |
| `knowledge/methods/registry-skeleton.md` | `active` | 方法注册表，22 条方法条目已落盘（M6 已关闭，批次 0335） |
| `REFERENCE_LEDGER.md` | `active` | 出口 2 引用登记表，批次 0197 建立 |
