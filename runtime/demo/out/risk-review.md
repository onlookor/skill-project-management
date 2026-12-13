# 风险登记册评审（机械渲染）

- 工序：risk_review
- 配置摘要：sha256:9d17098fcacc9725807f9c2b6a3f89993971efd61e9db952b65cb4382b1755e7

排序规则：初始评分降序、`id` 升序。分档标签来自 CFG-14。

```json
{
  "ranking": [
    {
      "band": "red",
      "band_status": "pass",
      "id": "R-003",
      "residual_score": 6,
      "score": 9
    },
    {
      "band": "red",
      "band_status": "pass",
      "id": "R-001",
      "residual_score": 4,
      "score": 6
    },
    {
      "band": "green",
      "band_status": "pass",
      "id": "R-002",
      "residual_score": 1,
      "score": 2
    }
  ],
  "status": "pass"
}
```

## 无模型端到端完成记录（批次 0202 / R3①，2026-12-13）

- 任务：T03（风险登记册评审，risk_register）
- 模式：无模型（fixture 输入 + 手工填值，`runtime/demo/inputs/`）
- input_snapshot：
  - predicates：`sha256:9cd1bcdbbdf915ef2550c282b289d29b2758b05568e118b16f31ee8f84789d67`（`runtime/demo/inputs/risk.json` 的确定性 JSON sha256）
  - version_vector：`spec/methods/deterministic-checker.md@3336224f5054`
- 工件校验：`pm_check.py --artifact runtime/demo/inputs/risk.json --config runtime/demo/config.json --lock runtime/demo/config.lock.json` → rc=0
- 工序执行：`pm_check.py --procedure runtime/procedures/risk_review.json --inputs runtime/demo/inputs --config runtime/demo/config.json --lock runtime/demo/config.lock.json --out-dir runtime/demo/out` → rc=0
