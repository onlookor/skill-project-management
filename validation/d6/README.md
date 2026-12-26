# D6 验收件（任务集 / 基准档位 / 阈值 / 运行记录）

本目录是 `ROADMAP.md` D6 验收要件的落地位置。验收口径见 [BASELINE.md](BASELINE.md)，机器可读的阈值与档位见 [acceptance.json](acceptance.json)。

## 当前状态（阶段 1）

| 件 | 状态 | 说明 |
|---|---|---|
| 任务集骨架 `tasks/task-set.json` | 已建（34 题：公开案例改造 24 + 合成 10） | 逐题含出处、期望结果、绑定检查项；真实案例素材核验状态逐题标注 |
| 基准档位 `BASELINE.md` / `acceptance.json` | 已定义 | 三档均写明模型族、规模、量化位宽、上下文长度；模型臂 `not_executed` |
| 配置快照 `acceptance-config.json` + `acceptance-config.lock.json` | 已冻结（D6-v2 预注册更新，2026-12-18） | `config_digest = sha256:904a0dcf…cab8d9`；v1 摘要 `sha256:228bcbd6…abe8c` 保留于 lock history 与归档；未取默认值 |
| 机械臂运行 | 批次 1 合成题已跑；真实案例题待素材改造 | 结果见 `results/` |
| 模型双臂（弱档 / 对照档 / 无技能臂） | D6-v3 已执行并按预注册终止（2026-12-19 第 140 轮执行，批次 0253 登记） | 三臂机械通过率 weak 13/34=38.24%、control 9/34=26.47%、noskill 2/34=5.88%，均未达 ≥90%（≥31/34），按预注册失败终止，不派发 H5，盲评包封存；运行绑定 d6v3-b1（弱档/无技能臂 `sensenova-6.8-flash-lite`、对照档 `sensenova-6.9-flash`）；不构成 D6 达标，`v1.0.0` 不可发布；D6-v4 口径已裁定并实施运行期语义（批次 0255）；D6-v4 骨架/槽位协议（骨架生成器/合并器、34 题 78 槽位清单、模型输入包）已落地（批次 0257）并经 L1 非同源复核认可（批次 0258 签收）；已预注册冻结（批次 0259，`acceptance.json#/preregistration_d6v4`）并经 L1 非同源复核认可（批次 0260 签收）；待第 146 轮整轮重跑；D6-v4 已执行并按预注册终止（2026-12-22/23 第 146 轮含 cont1，批次 0263 登记）：三臂机械通过率 weak 7/34=20.59%、control 14/34=41.18%、noskill 2/34=5.88%，S1=14.71pp 未达 20pp、合取=false（数值 provisional）；S4 停点 c FAIL=57（两冻结脚本口径不兼容）；T5 未执行、H5 不派发（盲评包未构建）；运行绑定 d6v4-b1（弱档/无技能臂 `sensenova-6.8-flash-lite`、对照档 `glm-5.3`）；不构成 D6 达标，`v1.0.0` 不可发布 |
| 模型单臂（D6-v5 `skill` 臂） | 已预注册冻结（批次 0264，2026-12-23 第 147 轮）并经 L1 非同源复核通过（批次 0265 签收） | 人类责任方 2026-12-23 裁定 D6 降级为单臂：仅 `skill` 臂挂技能、模型 `deepseek-flash`（provider deepseek，密钥变量名 `TEMP_KEY_DS` 只记名），取消弱/强对照与 S1/S0；通过＝机械面 ≥90%（≥31/34）且 H5 ≥70%，三轮多数票，达门槛 D6 记为验收通过；可用性探针 2/2（仓库外 round147-artifacts/probes/）；见 `acceptance.json#/preregistration_d6v5` 与 BASELINE §12；待第 148 轮单臂整轮重跑（1 臂 × 3 轮 × 34 题＝102 题次；机械面达标才委派 H5，否则终止登记）；D6-v4 终止记录保留于上行与批次 0263，历史不改写；D6-v5 已执行并按预注册终止（2026-12-23 第 148 轮，批次 0266 登记）：单臂 skill/deepseek-flash 三轮多数票 16/34=47.06% 未达 ≥90%（≥31/34），预检 a–h 全 PASS，T5 未执行、H5 不派发（盲评包未构建）；运行绑定 d6v5-b1（provider deepseek、端点含 /v1、密钥变量名 `TEMP_KEY_DS` 只记名）；终止登记经 L1 非同源复核通过（批次 0268 签收）；不构成 D6 达标，`v1.0.0` 不可发布 |
| 模型单臂（D6-v6 `skill` 臂） | 已执行、机械面 PASS、H5 未达标并按预注册终止（2026-12-25 第 153 轮盲评，批次 0271 登记；未验收）；预注册冻结（批次 0267）经 L1 非同源复核通过（批次 0269 签收） | 人类责任方 2026-12-24 裁定：契约判定范围条款（外部事实不在判定范围、不得弃答）＋D6-PUB-12 维持期望 pass 并注入参考输入文件（仅单题）＋5 题派生值职责（runner 侧：PUB-05 CFG-13 官方 EVM 复算 EV、PUB-20 哈希链、PUB-17/19/SYN-08 同日期吸附）＋分层闸门（D6a 硬条件非 pass 期望 39 题次 false_clean=0 且召回 ≥70%（≥10/13）、D6b 精确 ≥70%（≥15/21），mechanical_pass=D6a(all)∧D6b）；不换模型 `deepseek-flash` 单臂（provider deepseek，密钥变量名 `TEMP_KEY_DS` 只记名，本轮未使用），绑定约定 d6v6-b1，v1–v5 不拼接；见 `acceptance.json#/preregistration_d6v6` 与 BASELINE §14；待第 151 轮单臂整轮重跑（1 臂 × 3 轮 × 34 题＝102 题次；机械面达标才委派 H5，否则终止登记）；D6-v5 终止记录保留于上行与批次 0266，历史不改写；不构成 D6 达标，`v1.0.0` 不可发布；第 151 轮单臂整轮重跑（2026-12-24，仓库外证据轮）：102 题次（skill/deepseek-flash ×3 rep×34 题、call_failed=0）；分层闸门 D6a false_clean 0/39 硬条件成立、召回 13/13=1.0（≥0.7），D6b 精确 16/21=0.7619（≥0.7），mechanical_pass=D6a(all)∧D6b=true，题级多数票 28/34=82.35% 仅诊断；输出 invalid 1、cannot_evaluate 8、错误清单 6 题；5 题派生后处理留痕 35 项；T5 盲评包 N=34 构建封存未派发（首建去标识 FAIL 归档、修订仅改打包脚本）；PM 核收 pm-acceptance-r151.md（311/311）＋L1 非同源复核通过（round151-d6v6-l1-review.md，阻塞 0、观察 7）；观察项 O2/O3/O4/O5 登记（其中 O3：EV=0 时 pm_check CPI 除零致 D6-PUB-05 码 1，既有检查器现象，不改检查器）；不构成 D6 达标，`v1.0.0` 不可发布；T-256 保持 open；第 153 轮正式 H5 盲评（2026-12-25，独立委派方单 agent，N=34 全量不抽样，分母 34）：H5 通过 16/34=47.06%<70% 未达门槛（诊断 H1 18/16、H2 25/9、H3 33/1、H4 22/12，无法判断 0；H5 通过 ITEM-0001/0007/0008/0010/0012/0016/0018/0019/0021/0023/0025/0026/0028/0029/0030/0034）；机械面 PASS × H5 合取不成立，按预注册 failure_stop 终止登记（不改门槛、不重跑、不重评、不拼接）；封存映射未解封；回收核验 pm-h5-recovery-verification.md（侧车 OK、计数复算一致、包 37/37 OK）；H5 回执与侧车见 round153-h5-review/（README.md sha256 1f393af7…、scoring-sheet-filled.csv sha256 403fceb4…）；是否重开新版本待人类责任方裁定；D6 未验收，T-256 保持 open，v1.0.0 不可发布 |
| 模型单臂（D6-v7 `skill` 臂） | 已执行、机械面 PASS、H5 通过 34/34=100.00%≥70%（2026-12-26 第 157 轮双评一致、无法判断 0、仲裁未启用；批次 0282 登记）、待人类验收；预注册冻结（批次 0275）经 L1 非同源复核认可（批次 0277 签收；PASS-WITH-NOTES，阻塞 0、观察 4） | 人类责任方 2026-12-25 裁定按 A 路线重开：全 34 题输入可见＋provenance binding＋契约/评分澄清；派生职责与分层闸门逐字沿用 v6；v6 终止不改写、v1–v6 不拼接、v7 与 v6 不可比；见 `acceptance.json#/preregistration_d6v7` 与 BASELINE §17；第 157 轮单臂整轮重跑（2026-12-25，仓库外证据轮）：102 题次（skill/deepseek-flash ×3 rep×34 题、call_failed=0）；分层闸门 D6a false_clean 0/39 硬条件成立、召回 13/13=1.0（≥0.7），D6b 精确 21/21=1.0（≥0.7），mechanical_pass=D6a(all)∧D6b=true，题级多数票 34/34=1.0 仅诊断；five_value=102、output_invalid=0、cannot_evaluate=3、错误清单 0 题；5 题派生后处理 15 题次、prefilled_fields 27 项（changed 15）；T5 v7 盲评包 N=34（种子 20261225）构建封存未派发；PM 核收 pm-acceptance-r157.md＋pm-acceptance-r157-l1.md；L1 非同源复核 PASS-WITH-NOTES（阻塞 0、观察 5，round157-artifacts/d6v7-run-l1-review.md）；观察项 R-01–R-05 登记（R-01 PM 留痕 HEAD 笔误已更正；R-02 binding_id 表述更正；R-03/R-04 卫生项；R-05 引文失准已更正）；不构成 D6 达标，`v1.0.0` 不可发布；T-256 保持 open |

**不得宣称**：本目录当前不构成 D6 达标结论；阶段 1 只交付骨架、档位、阈值与首批合成题运行记录。

## 目录

```
validation/d6/
  README.md                    本文件
  BASELINE.md                  档位、阈值、配置随题、敏感性口径
  acceptance.json              机器可读的验收配置（档位/阈值/敏感性）
  acceptance-config.json       运行时配置快照（CFG-01～CFG-15）
  acceptance-config.lock.json  配置摘要与逐项摘要
  tasks/task-set.json          34 题任务集（含期望结果与绑定检查）
  cases/                       真实案例改造输入（按 ADR-0020 的案例目录约定）
  results/                     逐轮运行记录（JSON + 摘要 Markdown）
  v4/                          D6-v4 骨架/槽位工具与派生清单（批次 0257）
```

## 复跑方式

单题（工件模式）：

```bash
python3 scripts/pm_check.py \
  --config validation/d6/acceptance-config.json \
  --lock validation/d6/acceptance-config.lock.json \
  --artifact validation/d6/cases/<case>/inputs/<artifact>.json
```

单题（工序模式）：

```bash
python3 scripts/pm_check.py \
  --config validation/d6/acceptance-config.json \
  --lock validation/d6/acceptance-config.lock.json \
  --procedure runtime/procedures/<procedure>.json \
  --inputs validation/d6/cases/<case>/inputs \
  --out-dir validation/d6/results/<run-id>/out
```

批量运行按 `tasks/task-set.json` 逐题执行；结果写入 `results/<run-id>/`，并逐题记录 `config_digest`。

## 题目标记

- `origin`：`public_case`（公开案例改造）或 `synthetic`（合成）。
- `expected.outcome`：`pass` / `violation` / `cannot_evaluate` / `invalid` / `gap`。
- `expected.exit_code`：与运行时五值一致（0 通过，1 违规，2 输入不合法，3 不能判定，4 运行时/规则不可用）。
- `checks`：绑定的 `pm_caps` 检查 id；`gap` 题允许为空，但必须写 `gap_reason`。
- `source`：案例出处（机构、报告号、URL、章节/页、许可、访问日期）；未核验写 `pending_verification`，不得当作已核实素材。
- `input_status`：`ready` / `planned` / `blocked_external`。

## 治理边界

1. 外部案例只入**改造后的场景事实**（自写 JSON），不复制原文、图表或大段表格；案例台账见 `validation/cases/MANIFEST.md`。
2. 不自行填写“认可/通过”类外部依据；受钉扎对象未动时不需要 `--no-verify`，动到时按既有欠账登记办法处理。
3. `cannot_evaluate` 与 `gap` 如实计数，不计入通过率分子。
4. 任何达标宣称必须同时给出任务集版本、`config_digest`、逐题错题清单与模型档位；缺一不可。
