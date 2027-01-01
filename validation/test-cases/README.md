## 反例检验用例库

**性质**：本目录存放 `spec/methods/deterministic-checker.md` 第 3.3 节所要求的反例检验用例。每个用例包含：规则编号、输入、预期结论、检验目的。用例执行通过是 `spec/GROUNDING_CRITERIA.md` G3 的必要条件。

### 1. 用例格式

每个用例是一个 Markdown 文件，命名规则 `TC-{规则编号}-{序号}.md`，例如 `TC-A1-01.md`。内容包含：

```markdown
# TC-{规则编号}-{序号}: {一句话说明}

- **规则**：G-XX
- **检验目的**：验证规则的哪一条子性质（正向对照 / 反向对照 / 量词边界 / 例外触发 / unknown 处置）
- **输入**：谓词/槽位快照
- **预期结论**：pass | fail | cannot_evaluate
- **预期原因**（fail/cannot_evaluate 时必填）：...

## 输入快照

（YAML 或 JSON）

## 判定过程（预期）

（逐条说明校验器应如何求值）

## 备注

（若有用例暴露的规格缺口，在此登记，并关联 ERRATA.md 编号）
```

### 2. 用例覆盖要求

- **每条 `active` 规则至少一个正向用例与一个反向用例**。
- **涉及量词的规则**（G-A1、G-A2、G-C1、G-D1、G-E1）必须含量词边界用例（空集 / 单元素 / 多元素）。
- **涉及例外的规则**（G-E1 的 `role_merge_declaration`、G-D2 的 `trades_off`/`exacerbates`）必须含例外触发用例。
- **涉及 `unknown` 的规则**（全部三值规则）必须含 `cannot_evaluate` 用例。

### 3. 当前已落盘的用例

共 60 个用例，覆盖全部 17 条规则（A:2 B:2 C:2 D:2 E:2 F:4 G:3）。每条规则均含正向对照、反向对照与 `cannot_evaluate` 用例；量词规则 G-A1、G-A2、G-C1、G-D1、G-E1 均含空集、单元素、多元素边界；例外规则 G-E1（`role_merge_declaration`）与 G-D2（`trades_off`/`exacerbates`）均含例外触发用例。原“未落盘用例”与“未覆盖规则”声明已由批次 0348 清除，下表所列编号均有正文。

| 用例 | 规则 | 检验目的 | 预期结论 | 状态 |
|---|---|---|---|---|
| `TC-A1-01.md` | G-A1 | 正向对照（单元素）——验证最小四元组齐备时通过 | `pass` | `active` |
| `TC-A1-02.md` | G-A1 | 反向对照：缺 Constraint（空集边界） | `fail` | `active` |
| `TC-A1-03.md` | G-A1 | 量词边界（多元素）——验证存在量词与端点解析在多个节点下仍成立 | `pass` | `active` |
| `TC-A1-04.md` | G-A1 | unknown 处置——验证封闭枚举非法值不会被静默当作 pass | `cannot_evaluate` | `active` |
| `TC-A2-01.md` | G-A2 | 正向对照（单元素）——验证每个管理项关联约束时通过 | `pass` | `active` |
| `TC-A2-02.md` | G-A2 | 量词边界（空集）——验证全称量词在空域下空真且不误报 | `pass` | `active` |
| `TC-A2-03.md` | G-A2 | 反向对照——验证多元素量词下单个管理项未锚定即失败 | `fail` | `active` |
| `TC-A2-04.md` | G-A2 | unknown 处置——验证 node_type 非法值进入 cannot_evaluate | `cannot_evaluate` | `active` |
| `TC-B1-01.md` | G-B1 | 正向对照——验证 process_group 与 subject_group 同时携带时通过 | `pass` | `active` |
| `TC-B1-02.md` | G-B1 | 反向对照——验证缺少任一维度即判定元框架违规 | `fail` | `active` |
| `TC-B1-03.md` | G-B1 | unknown 处置——验证 applicability.state 为 pending 时拒绝给出三值结论 | `cannot_evaluate` | `active` |
| `TC-B2-01.md` | G-B2 | 正向对照——验证合法基础枚举值通过 | `pass` | `active` |
| `TC-B2-02.md` | G-B2 | 反向对照——验证禁止以自定义值污染基础枚举 | `fail` | `active` |
| `TC-B2-03.md` | G-B2 | unknown 处置——验证 subject_group_extension.relation 非法值进入 cannot_evaluate | `cannot_evaluate` | `active` |
| `TC-C1-01.md` | G-C1 | 正向对照（单元素）——验证交付物与可断言内容建立关联后通过 | `pass` | `active` |
| `TC-C1-02.md` | G-C1 | 量词边界（空集）——验证每个 Deliverable 的全称条件在空域下不误报 | `pass` | `active` |
| `TC-C1-03.md` | G-C1 | 量词边界：多 Deliverable，部分有 Assertion（反向对照） | `fail` | `active` |
| `TC-C1-04.md` | G-C1 | unknown 处置——验证适用性未定时不评价交付物断言关联 | `cannot_evaluate` | `active` |
| `TC-C2-01.md` | G-C2 | 正向对照——验证不同属性的断言不构成互斥 | `pass` | `active` |
| `TC-C2-02.md` | G-C2 | 反向对照——验证互斥的 active 断言触发冲突标记 | `fail` | `active` |
| `TC-C2-03.md` | G-C2 | unknown 处置——验证无法确定是否参与互斥时拒绝静默通过 | `cannot_evaluate` | `active` |
| `TC-D1-01.md` | G-D1 | 正向对照（单元素）——验证变更提议声明约束与合法关系时通过 | `pass` | `active` |
| `TC-D1-02.md` | G-D1 | 量词边界（空集）——验证每个变更提议的约束锚定条件在空域下不误报 | `pass` | `active` |
| `TC-D1-03.md` | G-D1 | 量词边界（多元素）与反向对照——验证多变更中单个未锚定即失败 | `fail` | `active` |
| `TC-D1-04.md` | G-D1 | unknown 处置——验证适用性未定时不评价变更约束锚定 | `cannot_evaluate` | `active` |
| `TC-D2-01.md` | G-D2 | 例外触发——验证存在权衡或加剧关系时规则不要求降级 | `pass` | `active` |
| `TC-D2-02.md` | G-D2 | 正向对照——验证声明被降级并携带验证条件后通过 | `pass` | `active` |
| `TC-D2-03.md` | G-D2 | 反向对照——验证无权衡且未降级的全改善声明被拒绝 | `fail` | `active` |
| `TC-D2-04.md` | G-D2 | unknown 处置——验证 assumption 过期时不能作为批准依据 | `cannot_evaluate` | `active` |
| `TC-E1-01.md` | G-E1 | 正向对照（单元素）——验证人类问责与 AI 执行分离时通过 | `pass` | `active` |
| `TC-E1-02.md` | G-E1 | 量词边界（空集）——验证每个决策承诺的角色条件在空域下不误报 | `pass` | `active` |
| `TC-E1-03.md` | G-E1 | 量词边界（多元素）与反向对照——验证多承诺中单个缺执行者即失败 | `fail` | `active` |
| `TC-E1-04.md` | G-E1 | 例外触发——验证角色合并声明的处置（G-E1#3 独立 warn 子句） | `fail`（severity `warn`） | `active` |
| `TC-E1-05.md` | G-E1 | 例外触发——验证重合已声明时的通过分支 | `pass` | `active` |
| `TC-E1-06.md` | G-E1 | unknown 处置——验证无法确认问责者类型时拒绝静默通过 | `cannot_evaluate` | `active` |
| `TC-E2-01.md` | G-E2 | 正向对照——验证委托链与范围/边界/撤销条件齐备时通过 | `pass` | `active` |
| `TC-E2-02.md` | G-E2 | 反向对照——验证执行自治不能由 AIActor 承担最终问责 | `fail` | `active` |
| `TC-E2-03.md` | G-E2 | unknown 处置——验证 assumption 过期时断言的审查失效 | `cannot_evaluate` | `active` |
| `TC-F1-01.md` | G-F1 | 正向对照——验证立项章程最小关联集齐备时通过 | `pass` | assumption |
| `TC-F1-02.md` | G-F1 | 反向对照——验证立项缺失被拒绝 | `fail` | assumption |
| `TC-F1-03.md` | G-F1 | unknown 处置——验证全局枚举归一化对非字符串 Actor 类型生效 | `cannot_evaluate` | assumption |
| `TC-F2-01.md` | G-F2 | 正向对照——验证收尾验收闭环时通过 | `pass` | assumption |
| `TC-F2-02.md` | G-F2 | 反向对照——验证缺少验收断言的交付物不得随收尾关闭 | `fail` | assumption |
| `TC-F2-03.md` | G-F2 | unknown 处置——验证缺少人类确认记录时不能静默通过 | `cannot_evaluate` | assumption |
| `TC-F3-01.md` | G-F3 | 正向对照——验证采购合同锚定齐备时通过 | `pass` | assumption |
| `TC-F3-02.md` | G-F3 | 反向对照——验证无合同锚定的外部采购被拒绝 | `fail` | assumption |
| `TC-F3-03.md` | G-F3 | unknown 处置——验证适用性未定时不评价采购合同锚定 | `cannot_evaluate` | assumption |
| `TC-F4-01.md` | G-F4 | 正向对照——验证时间承诺有依据断言时通过 | `pass` | assumption |
| `TC-F4-02.md` | G-F4 | 反向对照——验证无依据的时间承诺不得进入进度基线 | `fail` | assumption |
| `TC-F4-03.md` | G-F4 | unknown 处置——验证适用性未定时不评价时间证据 | `cannot_evaluate` | assumption |
| `TC-G1-01.md` | G-G1 | 正向对照——验证裁剪记录四要素齐备时通过 | `pass` | assumption |
| `TC-G1-02.md` | G-G1 | 反向对照——验证无记录的裁剪被拒绝 | `fail` | assumption |
| `TC-G1-03.md` | G-G1 | unknown 处置——验证适用性未定时不评价裁剪记录 | `cannot_evaluate` | assumption |
| `TC-G2-01.md` | G-G2 | 正向对照——验证裁剪非最小不可裁剪集规则时通过 | `pass` | assumption |
| `TC-G2-02.md` | G-G2 | 反向对照——验证裁剪最小不可裁剪集规则被拒绝 | `fail` | assumption |
| `TC-G2-03.md` | G-G2 | unknown 处置——验证适用性未定时不评价裁剪目标集合 | `cannot_evaluate` | assumption |
| `TC-G3-01.md` | G-G3 | 正向对照——验证条件断言分支通过 | `pass` | assumption |
| `TC-G3-02.md` | G-G3 | 例外分支——验证永久裁剪的通过分支 | `pass` | assumption |
| `TC-G3-03.md` | G-G3 | 反向对照——验证缺少重新评估安排的裁剪被拒绝 | `fail` | assumption |
| `TC-G3-04.md` | G-G3 | unknown 处置——验证适用性未定时不评价重新评估条件 | `cannot_evaluate` | assumption |
