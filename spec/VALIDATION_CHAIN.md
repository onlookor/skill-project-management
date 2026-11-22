# 验证链与复核签收

> **来源**：承接 `AGENTS.md` §3.6.7–§3.6.8（2026-11-22 迁出），编号保持原样。
> **性质**：执行层规则正文，不改变任何规则语义；完整论证见 `adr/0014-validation-chain-self-attestation.md`。
> **关联**：缺口关闭证据的同源性要求见 `spec/GAP_LEDGER_MECHANISM.md` §3.6.6；钉扎面未复核例外见 `AGENTS.md` §3.5.3。

### 3.6.7 A.2 改动的非同源签收（硬要求）

**A 表由 A.2 派生后，A.2 的任何改动必须由非同源复核签收。** 原因：改 A.2 再跑 `scripts/check_three_table.py --write` 可以重建出与 A.2 自洽的 A 表，派生一致性检查无法区分“合法规格修订”与“绕过检查”；这一步只能靠评审。它与 3.6.6 是同一把锁：3.6.6 锁缺口关闭证据，本条锁判定条件本身的改动。

- **签收落点**：方法文件 A.2 **区段尾部**（最后一条非空行）的“复核签收”行，格式固定为
  `> 复核签收：外部复核基线 `<7–40 位十六进制>`；<YYYY-MM-DD>；A.2 指纹 `<12 位十六进制>``。
  行内不得含任何自由文本；说明性文字落到 `validation/reviews/` 记录里。不符合该模板的行
  **不参与排除**，按普通正文比较。
- **签收人资格**：复用 3.6.6 的 `非同源复核：<复核者/会话>，<日期>` 语义——签收人未参与本次 A.2 改动的实现。
- **A.2 指纹**：全部子句指纹（见方法文件）按 clause id 排序后的 sha256 前 12 位；由 `scripts/check_three_table.py` 计算。
- **机械阻断**：`scripts/check_three_table.py` 规则 8 比对签收行指纹与当前 A.2 指纹。只改 A.2、不更新签收行 → 退出 1（即使已跑 `--write`）；改 A.2 并更新签收行与指纹 → 通过。`scripts/test_check_table_mutations.py` 的 S01/S02 是固定正负例。
- **边界**：检查器只能验证“签收记录与 A.2 同步”，不能验证签收人是否真的非同源；后者由提交评审与 3.6.6 的关闭证据共同约束。
- **基线例外**：本纪律引入时允许签收行标注“纪律基线（同源修订；非同源复核待提交后执行）”，仅此一次且已用尽；模板签收行不再承载任何标注文字。

### 3.6.8 验证权绑定（检查器、规格区段、验收快照）

验证链不能自证：检查器、规格与样例都在同一工作区，同一方可以同时改“判定”和“被判定”。本条把可机械化的部分做成显式留痕，把不能机械化的部分写清边界（完整论证见 ADR-0014）。

- **检查器绑定**：`scripts/checker-pins.json` 登记**全仓 `.py`（`git ls-files` 含未跟踪未忽略者，减去 `PY_EXCLUDE`）**的 sha256 与 `basis`，**包含 `check_checker_pins.py` 自身**，并包含 `.githooks/pre-commit` 与 `validation/checker-prototype/checker.py`。例外登记表 `scripts/no-review-declarations.json` 不在内容钉扎面内（ADR-0026），由 `scripts/check_ledger_invariant.py` 校验键集合不变量。不匹配既有 glob 的新 helper 脚本默认受保护（当前 `PY_EXCLUDE` 仅含暂不登记的 `check_ledger_invariant.py`，T-205）。工作区哈希与登记不一致 → `scripts/check_checker_pins.py` 退出 1。改动检查器必须 `--write --basis "<非同源复核记录>"`；`basis` 只接受五要素齐全的复核记录（`非同源复核：`、`复核产物：<仓库外存在的路径>`、`sha256：<64 位小写十六进制>`、`复核基线：<HEAD 的祖先提交>`、唯一精确等值的 `区段：<key>`、行尾结论词），或固定字面量 `无复核声明（不构成认可，不放行）`。后者可写入但**不放行**；其他自由文本一律拒绝（退出 2）。**内容一致性**：除基线须为 HEAD 祖先外，`git show <复核基线>:<对象>` 必须与当前工作区字节一致——基线之后对象被改过，basis 即失效，须重新取证。
- **规格区段绑定**：规格区段以 `scripts/spec-pins.json` 登记为准（区段数量以该文件为准，构成见 3.5.3），本文不另行维护数量：`GRAMMAR.md` 全文、方法文件 A.2、方法文件 A.1 样例区段、`spec/CHECKER_INPUT_SCHEMA.md` **整文件**、**`AGENTS.md` §3.5（发布态声明、3.5.1–3.5.3 绕过规则、撤除条件）**、`contracts/schema/runtime-config.schema.json` 与 `contracts/schema/runtime-config-lock.schema.json` 全文、`validation/checker-prototype/coverage.json` 全文等。schema 不再只钉 §1.11/§2bis/§3/§4，文件末尾追加一行同样命中；`AGENTS.md` §3.5 纳入后，改宽 `--no-verify` 通道与改检查器同等受约束。区段相对 HEAD 有改动时，同一提交必须附合格复核记录（要素同上一款，结论词后只能是行尾或 `；`/`。`，不得跟 `（…）` 补充），否则 `scripts/check_spec_pins.py` 退出 1。**区段级内容一致性**同样适用：按该区段的定位规则从基线版本取出同一区段文本，与当前区段文本比较，不一致即 basis 失效，须重新取证。**改动留痕**：每个登记项持有内容锚 `anchor`，内容变动时 `--write` 只追加 `history`（`section`/`path`/`from`/`to`/`reason`/`at`/`commit`/`summary`，旧指纹永不丢弃；`summary` 写明何时、为何、从什么变成什么）；basis 为无复核字面量时还必须显式给出 `--change-reason`，否则退出 2。检查器核对 `anchor → history[].to → 登记指纹` 首尾相接，无复核声明下的变更以“已变更 N 次”持续报错，使“改动后重冻”与“未改动”可区分。
- **无复核例外的登记**：钉扎面改动缺复核时，`basis` 写无复核字面量，并在 `scripts/no-review-declarations.json` 逐对象登记 `reason` / `missing_review` / `due` / `owner` / `todo`。检查器交叉校验：登记项必须是受保护对象、字段齐全、已存在合格复核却仍登记即报错。该文件本身**不纳入内容钉扎**（ADR-0026：派生物钉状态，不钉内容）——其键集合必须恰等于两个 pins 中仍无复核声明的对象集合，由 `scripts/check_ledger_invariant.py` 校验；改表仍须与对应 pins 改动同批提交。通道规则见 3.5.3。
- **验收快照**：`validation/pinned/checker.py` 是工作区 `validation/checker-prototype/checker.py` 的只读快照；`check_checker_pins.py` 检测两者是否漂移。**这是漂移检测，不是权限分离**：两份文件仍在同一工作区，同一方可以同改；真正的分离需要 CI/受保护分支，本机无 CI 时做不到，ADR-0014 已记录该限制与残余风险。
- **不可机械化部分**：签收人身份、签收人与改动人是否同源、复核记录是否真实执行，机器都无法验证；只能靠 3.6.6/3.6.7 的评审流程与提交评审约束。**残余风险明确外置**：伪造复核记录、同一方持有写权限，均由外部控制（真 CI + 受保护分支 + 复核方独立持有工具链）承接，不以“打不穿”作为关闭条件。
- **正负例**：`scripts/test_checker_pins.py`（CP01–CP21：含无复核字面量、结论词括号补充、无关基线、基线内容已变、新增 helper 未登记、登记表改动不再阻断——台账已移出钉扎面，ADR-0026）与 `scripts/test_spec_pins.py`（每个规格区段至少一条，条数与清单以该文件为准：含自我声明、结论词括号补充、无关基线、基线区段内容已变、schema 末尾追加、登记表冲突、伪签收行、多行签收、签收行内注入叙述、签收行不在区段尾部）固定验证阻断与放行；SP37–SP40 覆盖内容锚与变更历史（未变可刷新、已变无理由拒绝、已变给理由追加、二次变更链完整）。
- **pre-commit 额外执行**：A.1 全部 69 条样例、聚合顺序无关性、缺键快检（43 键）、`null` 快检子集、嵌套缺键快检（53 项）、封闭枚举快检（5 项）。改 `aggregate()` 或入口归一化后，仅靠原有提交前检查器无法全绿。
