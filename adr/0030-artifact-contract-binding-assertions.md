# ADR-0030：工件契约改由绑定拓扑断言保护，不再内容钉扎

- **状态**：accepted
- **日期**：2026-12-10
- **决策者**：人类责任方（`onlookor`）
- **关联**：`adr/0029-pin-shrink-and-release-path.md`、`AGENTS.md` 3.5.3、找出的 G-024/G-029 复核提示

## 背景

`scripts/pm_check.py:121` 在运行期 glob 加载全部 `runtime/artifacts/*.schema.json`，`:134` 以各 schema 的 `x-checks` 列表驱动执行。也就是说，这 7 个工件契约的 `x-checks` **就是运行期判定入口**：删掉其中一条绑定，对应检查即静默消失。

现行 `AGENTS.md` 3.5.3 只把 `deviation-report` 一个工件契约登记进 `scripts/spec-pins.json`（另两个是配置 schema）。`git log -S'dependency-graph' -- scripts/spec-pins.json` 为空：其余 6 个**从未被钉过**，不是 0170 缩减时被裁掉的。

第五十轮复核（G-024）实测：在 `/tmp` 克隆里删掉 `dependency-graph` 的 `schedule.duration_limit` 绑定，`pre-commit` 五条门禁**全部通过**，没有任何检查器或测试报警。这是"内容钉扎覆盖不全"造成的具体风险，不是理论风险。

三条可选路径：（甲）把 6 个工件契约逐个补进 `spec-pins.json`，得到 9 个内容钉扎区段；（乙）不钉内容，改用结构断言守住绑定拓扑；（丙）只补 `dependency-graph`。人类责任方 2026-12-10 选定**乙**。

## 决定

1. **工件契约默认不做内容钉扎**。`spec-pins.json` 维持 3 个区段不变：`contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、`runtime/artifacts/deviation-report.schema.json`。不新增、不删减——已保留的 `deviation-report` 不因本决定撤销，避免无谓削减既有保护。

2. **绑定拓扑改由机械断言保护**，断言放在 `scripts/test_pm_runtime.py`（已在提交前 5 条门禁内，且自身受 `checker-pins.json` 钉扎）。断言三条：
   - **A. 绑定完整**：7 个工件契约各有一张期望绑定表，`x-checks` 必须与之**逐条相等**（多一条、少一条都失败）。当前基线共 38 条绑定：`audit-trail` 5、`cost-budget` 5、`dependency-graph` 7、`deviation-report` 4、`evm-record` 6、`risk-register` 6、`status-snapshot` 5。
   - **B. 无死检查**：`pm_caps.CHECK_REGISTRY` 的键集合必须恰好等于 38 条绑定的并集（当前两边都是 38，无孤儿、无未注册）。
   - **C. 绑定可执行**：加载每个契约时，`x-checks` 的每个名字都必须在 `CHECK_REGISTRY` 中（与 `pm_check` 加载期硬校验一致，前移到测试以便早失败）。

3. **`AGENTS.md` 3.5.3 同步改写**：删去"新增运行期契约 schema 必须人工加入 `SECTIONS` 并登记 `spec-pins.json`"一句，改为"新增运行期工件契约时，必须在其 `x-checks` 落定后同步更新 `test_pm_runtime.py` 的绑定基线；工件契约正文不做内容钉扎"。配置 schema（两份）与 `deviation-report` 的既有钉扎不受影响。

4. **不改变任何检查行为**。本决定只改"靠什么发现漂移"，不改任何 `check` 的判定、退出码或工件形状。

## 考虑过的替代方案

- 甲：把 6 个工件契约逐个补进 spec-pins.json（得到 9 个内容钉扎区段）→ 未选（人类责任方 2026-12-10 选定乙）；后果·收益段指明结构断言「不再依赖记得去补 spec-pins 登记」。
- 丙：只补 dependency-graph 一个钉扎 → 未选；按背景盘点，其余 5 个工件契约仍无保护。

## 后果

- **收益**：删一条绑定、加一个未注册检查、或让某检查失去所有绑定，都会在提交前门禁直接失败；不再依赖"记得去补 spec-pins 登记"。
- **代价**：改绑定时必须改测试基线——这是有意的摩擦，且落在可见 diff 里；契约正文的措辞错误（如描述里的批次号）不再受内容钉扎保护，只能靠复核发现。
- **不做的事**：不把 6 个工件契约补进 `spec-pins.json`；不删 `deviation-report` 的既有钉扎；不新增检查器（断言放在已受钉、已在门禁内的 `test_pm_runtime.py`）。
- **后续**：`adr/0029` 的表二结论（"3 个区段保留"）不变；本 ADR 补充其未覆盖的 6 个工件契约的归属——它们**不钉内容、由断言保护**。
