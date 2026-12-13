# 成本基线（机械渲染）

- 工序：cost_baseline
- 配置摘要：sha256:9d17098fcacc9725807f9c2b6a3f89993971efd61e9db952b65cb4382b1755e7

本页只转录汇总结果；金额口径来自工件，科目树来自 CFG-15。

```json
{
  "by_account": {
    "1000": 10000.0,
    "1100": 7000.0,
    "2100": 3000.0
  },
  "by_account_direct": {
    "1000": 0.0,
    "1100": 7000.0,
    "2100": 3000.0
  },
  "by_period": {
    "2026-01": 10000.0
  },
  "by_wbs": {
    "WP1": 5000.0,
    "WP2": 3000.0,
    "WP3": 2000.0
  },
  "period_total": 10000.0,
  "status": "pass",
  "total": 10000.0
}
```

## 无模型端到端完成记录（批次 0202 / R3①，2026-12-13）

- 任务：T02（成本基线编制，cost_budget）
- 模式：无模型（fixture 输入 + 手工填值，`runtime/demo/inputs/`）
- input_snapshot：
  - predicates：`sha256:b4d5e8dff1233684d35452aa5acc5eb798cb481f32924139cec052dbe01f5697`（`runtime/demo/inputs/budget.json` 的确定性 JSON sha256）
  - version_vector：`spec/methods/deterministic-checker.md@3336224f5054`
- 工件校验：`pm_check.py --artifact runtime/demo/inputs/budget.json --config runtime/demo/config.json --lock runtime/demo/config.lock.json` → rc=0
- 工序执行：`pm_check.py --procedure runtime/procedures/cost_baseline.json --inputs runtime/demo/inputs --config runtime/demo/config.json --lock runtime/demo/config.lock.json --out-dir runtime/demo/out` → rc=0
