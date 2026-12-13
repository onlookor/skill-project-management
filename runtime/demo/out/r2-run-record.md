# R2 七类工件正负例实跑记录（批次 0202，2026-12-13）

判据（`spec/D6_REBASELINE_PROPOSAL.md` §5 R2 行，经人类责任方 2026-12-13 裁定按实枚举 7 类执行）：每类 ≥1 正例与 ≥1 负例，正例退出 0/3、负例退出 1/2。

- 入口：`python3 scripts/pm_check.py --artifact <file> --config runtime/demo/config.json --lock runtime/demo/config.lock.json`
- 配置摘要：`sha256:9d17098fcacc9725807f9c2b6a3f89993971efd61e9db952b65cb4382b1755e7`（CFG-01–CFG-19，与全部输入的 `config_ref` 同代；跨配置混跑会因指纹不符退 1，不构成工件缺陷）
- 负例构造：对同代正例做单点变异（忠实复现 `scripts/test_pm_runtime.py` 既有反例变异手法），每份负例只破坏一处。

| 工件类 | 正例路径 | 正例 rc | 负例路径 | 负例变异 | 负例 rc |
|---|---|---|---|---|---|
| dependency-graph | `runtime/demo/inputs/schedule.json` | 0 | `runtime/demo/r2/dep-neg.json` | 删 `provenance["schedule.dependencies"]`（溯源缺失） | 2 |
| cost-budget | `runtime/demo/inputs/budget.json` | 0 | `runtime/demo/r2/budget-neg.json` | `work_packages[0].periods[0].amount` 改 4000（总额不守恒） | 1 |
| risk-register | `runtime/demo/inputs/risk.json` | 0 | `runtime/demo/r2/risk-neg.json` | `risks[0].residual_score` 改 9（残余高于初始） | 1 |
| status-snapshot | `runtime/demo/inputs/status.json` | 0 | `runtime/demo/r2/status-neg.json` | `samples[1].measurements[0]` 删 `value`（隐式零值） | 1 |
| evm-record | `runtime/demo/inputs/evm.json` | 0 | `runtime/demo/r2/evm-neg.json` | `measurements[0].ev` 改 4000（EV>PV 公式违例） | 1 |
| audit-trail | `runtime/demo/inputs/audit.json` | 0 | `runtime/demo/r2/audit-neg.json` | `records[1].prev_digest` 改伪值（链摘要断裂） | 1 |
| deviation-report | `runtime/demo/r2/deviation-pos.json` | 0 | `runtime/demo/r2/deviation-neg.json` | `points[0].band` 由 amber 改 green（分档不一致） | 1 |

结论：7/7 类各有 ≥1 正例（全部 rc=0，落在 0/3 允许集）与 ≥1 负例（rc=2 或 1，落在 1/2 允许集），R2 判据 ① 达标。

说明：deviation-report 在 `runtime/demo/inputs/` 无既有正例（T06 的 deviation 输出由工序产生），故新建与 demo 配置同代的夹具 `deviation-pos.json`（project_id SYN-DEV-POS，SPI=2508/2850=0.88，按 CFG-03 分档为 amber）。本记录不改动钉扎的 `scripts/test_pm_runtime.py`（168 项保持不变）；夹具与记录位于非钉扎的 `runtime/demo/`。