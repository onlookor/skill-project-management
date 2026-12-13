# 进度基线（机械渲染）

- 工序：schedule_baseline
- 配置摘要：sha256:9d17098fcacc9725807f9c2b6a3f89993971efd61e9db952b65cb4382b1755e7

本页由 `render` 算子按槽位内容生成，不含自由文本。所有数值均来自输入工件与纯函数计算。

## 计算结果

```json
{
  "activities": {
    "A": {
      "critical": true,
      "ef": 5.0,
      "es": 0.0,
      "lf": 5.0,
      "ls": 0.0,
      "total_float": 0.0
    },
    "B": {
      "critical": true,
      "ef": 9.0,
      "es": 5.0,
      "lf": 9.0,
      "ls": 5.0,
      "total_float": 0.0
    },
    "C": {
      "critical": false,
      "ef": 4.0,
      "es": 1.0,
      "lf": 9.0,
      "ls": 6.0,
      "total_float": 5.0
    },
    "D": {
      "critical": true,
      "ef": 9.0,
      "es": 9.0,
      "lf": 9.0,
      "ls": 9.0,
      "total_float": 0.0
    }
  },
  "critical_path": [
    "A",
    "B",
    "D"
  ],
  "project_duration": 9.0,
  "status": "pass",
  "topological_order": [
    "A",
    "B",
    "C",
    "D"
  ]
}
```

## 无模型端到端完成记录（批次 0202 / R3①，2026-12-13）

- 任务：T01（进度基线编制，dependency_graph）
- 模式：无模型（fixture 输入 + 手工填值，`runtime/demo/inputs/`）
- input_snapshot：
  - predicates：`sha256:58d02718c9643197a952c5fdaaf60352121d35dca88d3ceac80fcfa6c2d0b00a`（`runtime/demo/inputs/schedule.json` 的确定性 JSON sha256）
  - version_vector：`spec/methods/deterministic-checker.md@3336224f5054`
- 工件校验：`pm_check.py --artifact runtime/demo/inputs/schedule.json --config runtime/demo/config.json --lock runtime/demo/config.lock.json` → rc=0
- 工序执行：`pm_check.py --procedure runtime/procedures/schedule_baseline.json --inputs runtime/demo/inputs --config runtime/demo/config.json --lock runtime/demo/config.lock.json --out-dir runtime/demo/out` → rc=0
