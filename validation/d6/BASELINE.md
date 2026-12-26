# D6 验收基准：模型档位、阈值、配置随题与敏感性口径

**状态**：阶段 1 已定义；模型三档（弱档 / 对照档 / 无技能臂）的 provider 与模型标识已选定（见 1.1），机械臂（`pm_check` 运行时）已执行。模型档位一律走**外部 API**，本地权重口径已移出主档位、另立独立待定任务（见 1.4）。实测结果见 §6。
**依据**：`ROADMAP.md` D6 验收要件 1–5；`spec/D6_REBASELINE_PROPOSAL.md` 2.3（V1–V3）、7.2–7.5、9.4；`TODO.md` T-150、T-179。
**边界**：本文件只定义验收口径，不定义技能规则；阈值是**本次验收配置的取值**，不是技能内置常量。

## 1. 基准模型档位（外部 API）

**口径变更（2026-11-17 裁定）**：三档（弱档 / 对照档 / 无技能臂）一律以**外部 API** 调用；不再以本地量化权重（原 `Q4_K_M` / `32768`）作为主档位定义。任何标识不得填占位假名冒充已定义；下表标识均为本环境实测可调用的真实模型。

### 1.1 档位定义

三档均走外部 API；参数与配置快照完全一致，差异只在 provider/模型档位与是否挂载技能。弱档与无技能臂**必须同 provider、同模型、同参数**（只差技能）；对照档固定在 SenseNova。密钥只以 `.env` 变量名登记，**不写入本文件、结果或证据目录**。

| 档位 | provider / 端点 | 模型标识 | 密钥变量名（仅名） | 参数 | 角色 |
|---|---|---|---|---|---|
| 弱档 | SenseNova / `https://token.sensenova.cn/v1` | `deepseek-v4-flash` | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 1.2，全档固定 | 被测对象；挂载本技能 |
| 对照档 | SenseNova / `https://token.sensenova.cn/v1` | `glm-5.2`（2026-11-18 起；`glm-5.3` 首次尝试因过慢中止，见 §6.5） | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 1.2，全档固定 | 同任务集对照；挂载同一技能 |
| 无技能臂 | 与弱档**同一** provider / 端点 / 模型标识 | `deepseek-v4-flash` | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 1.2，全档固定 | 弱档模型；**不提供**任务卡/工序/schema/模板/配置 |

**选型依据（跑之前写死，2026-11-17；2026-11-18 按备选顺序启用备选）**：按 provider 模型目录声明的层级选档——`deepseek-v4-flash` 为 flash 档（弱档），`glm-5.3` 为 glm 旗舰档（对照档）。**不得用跑出来的结果反过来选模型**。2026-11-18 `glm-5.3` 因单题 8.5 分钟、且有 34 分钟无返回而中止，按事前固定的备选顺序退到 `glm-5.2`；这不是“按结果挑模型”，因为选型层级与备选顺序都在跑之前写死，且接替后的 34 题整臂重跑。
**对照档备选顺序（事前固定）**：`glm-5.3` 不可用则退 `glm-5.2`，再退 `kimi-k3`；不得事后挑。`kimi-k3` 已因要求 `temperature=1` 与锁定参数冲突而排除（见 §1.1 弃用段）。
**能力差未经独立验证**：`glm-5.2` 高于 `deepseek-v4-flash` 仅为 provider 目录层级所示，非独立评测；两档同属 SenseNova，S0 差值不含 provider 差异。

### 1.6 弱档 provider 切换记录（2026-11-17，含 23:00 更正）

**切换条件（2026-11-17 23:00 更正后为准）**：**只有 provider 彻底不可用**才允许切换；**慢不是切换理由**。具体判据（满足任一，且须附证据）：
1. 连续 30 分钟以上无任何成功响应；
2. 鉴权失败、余额耗尽等永久性错误；
3. 配额长期耗尽，导致 8 小时总预算窗口内客观上无法完成。

**报告纪律**：触发时先报上层（错误码、时间跨度、成功响应数），**不得先切后报**。429 退避与每题 1.5–2.5 分钟的慢速在容忍范围内，继续跑，不切换。**8 小时为总预算**（弱档 + 对照档 + 无技能臂）：按当前吞吐估算若会超，报上层决定，执行方不得自行切 provider 或改参数。

**切换后的处置规则（不变）**：整臂在新 provider 重跑 34 题，**不得拼接**新旧区段；已落盘部分存档为 attempt、标注 provider 与中断原因、不进主结果；无技能臂随弱档同 provider/同模型/同参数；对照档留在 SenseNova。

**本轮实际事件（供复核）**：
- 22:54:15 在**此前那版“估算剩余 >2 小时即可切换”的规则**下，停止 SenseNova 弱档（PID 580314，停于 `D6-PUB-04` 退避中）并把弱档/无技能臂切到 DeepSeek `deepseek-flash`；触发依据：15 分钟仅完成 3 题、约 5 分钟/题、剩余 31 题估算约 155 分钟，429 累计 6 次（未达当时条件 1 的 10 次）。
- 22:57 收到更正：该版规则被撤销，切换只由“provider 不可用”触发且须先报。**该次切换作废**。
- 22:58–22:59 复核 SenseNova 是否真的不可用：`/models` HTTP 200（8 个模型，含 `deepseek-v4-flash`、`glm-5.3`）；`deepseek-v4-flash` 最小 chat 仍 429 `insufficient_quota`；同时刻 `glm-5.3` 最小 chat **HTTP 200**（`response_id=0373b03f9c614a34bb1a405806200b3c`，finish=stop）。且 22:38–22:50 该 provider 有 3 次成功响应。判定为**限流/慢，非不可用**，不满足切换条件。
- 22:59 回退：run_arm.py（仓库外归档）的弱档/无技能臂改回 SenseNova `deepseek-v4-flash`；弱档**续跑同一臂**（同 provider / 同模型 / 同固定参数，恢复 3 条既有 checkpoint），非跨 provider 拼接。
- DeepSeek 侧已跑 3 题（`D6-PUB-01`～`03`，均 cannot_evaluate）存档 `raw/weak-attempt3-deepseek/`、runs/model-weak-attempt3-deepseek.jsonl（仓库外归档），**不进主结果**；可作为可选的跨 provider 复现证据（单列）。

**存档清单（均不进主结果）**：
| attempt | provider / 模型 | 题数 | 中断原因 | 位置 |
|---|---|---|---|---|
| attempt1 | SenseNova / `deepseek-v4-flash` | 25（原始输出，元数据丢失） | 进程被杀 | `raw/weak-attempt1/` |
| attempt2 | SenseNova / `deepseek-v4-flash` | 3（完整记录） | 已并入本次续跑，不再是独立 attempt | `raw/weak/`、runs/model-weak.jsonl（仓库外归档） |
| attempt3 | DeepSeek / `deepseek-flash` | 3（完整记录） | 切换规则被撤销，回退 | `raw/weak-attempt3-deepseek/` |

**已弃用（2026-11-17）**：
- `qwen4-max`（Qwen MaaS）：`https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1` 用 `TEMP_KEY_QWEN` 探测 `/models` 与最小 chat 均返回 **HTTP 401 `InvalidApiKey`**（见 §6 阻塞记录）；同批裁定弃用，不再作为对照档候选。
- `glm-5.2`（SenseNova）：对照档改用 `glm-5.3`；`glm-5.2` 仅保留为对照档备选，不出现在主比较中。2026-11-18 因 `glm-5.3` 实测过慢（§6.5），已对 `glm-5.2` 做真任务探测，结果未判定前仍不入主比较。
- `kimi-k3`（SenseNova）：**按现有纪律排除（2026-11-18）**。该模型要求 `temperature=1`，与三臂锁定的 `temperature=0` 冲突；3 次最小 chat 均返回 `HTTP 400 field Temperature invalid, only 1 is allowed for this model`。为它破例会破坏“三臂同参数”，因此即使它是备选顺序的第三位也不启用。
- `deepseek-flash`（`https://api.deepseek.com`）：**进主比较的只有 SenseNova 三档**；该模型仅作可选的跨 provider 复现证据，单列、不进主比较。2026-11-17 22:54 曾因已撤销的“按吞吐估算切换”规则短暂作为弱档，23:00 已回退，相关产出见 §1.6 存档清单。

**档位状态**：三档均在 SenseNova 执行——弱档 `deepseek-v4-flash`（续跑中，§1.6）、对照档 `glm-5.3`、无技能臂 `deepseek-v4-flash`。**不得**在任何报告中把机械臂结果冒充模型臂结果；不得以本文件之外的模型标识替换上述三档而不整轮重跑。

### 1.7 D6-v3 模型档位（2026-12-18 预注册；2026-12-19 批次 0252 修订为运行时绑定，见 §1.7.1）

**授权（2026-12-18 人类责任方，第 135 轮反馈，原话）**：「flash-lite 应该比较符合我们弱知识小模型的预期，GLM-5.3 和 K3 若可用，可以充当高智模型，若不可用，则从另外几个可用的模型中选择替代。模型更换我现在就可以授权，你或者执行者自行决定选择，不必征求我的同意」。依据：第 136 轮执行报告 round136-exec-report.md（sha256=`835d83058107a786c545458a6d478ae1a66af3b7a5e57ef5b42af1c64fabfc9f`，PM 第 136 轮验收 V1–V6 通过）与执行单 round136-listed-models-fixed-param-probe.md §1.3 事前固定选型规则（均为仓库外归档，位于 /home/wgz/projects/skills/2026-12-10/）。

**D6-v3 三档初始绑定（2026-12-18 注册时预期；非永久冻结，运行时按 §1.7.1 复核并记录，provider/端点/模型标识/密钥变量名/角色如下）**：

| 档位 | provider / 端点 | 模型标识 | 密钥变量名（仅名） | 参数 | 角色 |
|---|---|---|---|---|---|
| 弱档 | SenseNova / `https://token.sensenova.cn/v1` | `sensenova-6.8-flash-lite` | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 §1.2（不变） | 被测对象；挂载本技能 |
| 对照档 | SenseNova / `https://token.sensenova.cn/v1` | `sensenova-6.9-flash` | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 §1.2（不变） | 同任务集对照；挂载同一技能 |
| 无技能臂 | 与弱档**同一** provider / 端点 / 模型标识 | `sensenova-6.8-flash-lite` | `HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY` | 见 §1.2（不变） | 弱档模型；**不挂**技能 |

**选型记录（事前规则机械套用）**：对照档优先序（第 136 轮跑前写死）`glm-5.3`→`kimi-k3`→`sensenova-6.9-flash`→`deepseek-flash`→`sensenova-6.8-flash`，取首个可用。第 136 轮探针可用性事实：`glm-5.3` 1/2 不可用（run2 HTTP 429）→ 顺延；`kimi-k3` 0/2（2×HTTP 400 `temperature` 参数冲突，锁定 `temperature=0` 未改参）→ 顺延；`sensenova-6.9-flash` 2/2 可用 → 首个可用命中。弱档固定 `sensenova-6.8-flash-lite`（探针 2/2 可用）。`sensenova-u1.6-lite` 0/2（2×HTTP 503）仅事实登记，不作选型依据。排除项：`sensenova-6.8-flash-lite`（已为弱档且 lite 档，对照档不得等于弱档）；`sensenova-u1.6-lite`（lite 档，不作高智档候选）。

**表述边界**：该模型映射由第 136 轮 §1.3 事前规则机械套用得出，**非按任务结果反选**；能力差未经独立评测——`sensenova-6.9-flash` 高于 `sensenova-6.8-flash-lite` 仅按 provider 目录层级与版本次序，非独立评测结论；两档同属 SenseNova/provider，S0 差值不含 provider 差异；三臂锁定参数（§1.2）未变，不得为任何模型放宽。

**版本与可比性**：D6-v3 为新版本（模型档位变更），须单次整轮重跑（3 臂 × 3 轮 × 34 题）方可产生结果；v1（`deepseek-v4-flash`/`glm-5.2`，配置 `228bcbd6…`）与 v2 的历史记录与冻结摘要保留于本文件与 `acceptance.json`，不改写、不删除；v1/v2/v3 结果不得拼接、不得合并计分（T-150）。v3 未跑，本节不构成达标（T-154）。

**预注册引用**：见 `acceptance.json#/preregistration_d6v3` 与 CHANGELOG 批次 0251。

#### 1.7.1 运行时绑定政策（2026-12-19 批次 0252 修订）

**修订说明**：批次 0251 把模型型号写成「冻结，不得更改」属过度且不可验证——服务商可随时替换同名模型，字符串冻结不保证权重不变。预注册冻结对象为**方法与规则**（臂结构、选型规则、§1.2 锁定参数、配置摘要、任务集、阈值、聚合口径、盲评协议、非宣称），**不永久冻结模型型号字符串**。
**运行时绑定规则**：
- 每次整轮重跑开工前按选型规则重新核实可用性并生成 binding-manifest（仓库外归档，字段见第 138 轮执行单 §1.2：三臂 provider/端点/请求 model/密钥变量名/挂载状态、/models 快照哈希、时间戳、跑题前固定参数探针确认的响应 model 字段、binding_id、状态）；
- 跑题前写入即固定；一次 campaign 只允许一个绑定；不得试跑多个模型后挑结果最好的；禁止按任务结果反选或替换模型。
**异常规则**：运行中响应 model 字段与绑定不符、或服务商中途替换/下架模型 → 停跑、作废本轮 campaign、如实记录、按新绑定整轮重跑；已产生任何结果后再换绑定/模型 → 记为新版本（D6-v4…）并整轮重跑，不得与既有结果拼接（T-150）；尚未跑题前（如当前）按规则重绑并记录绑定清单，仍属 D6-v3。
**当前初始绑定**：`sensenova-6.8-flash-lite`（弱档/无技能臂）、`sensenova-6.9-flash`（对照档）为开工前预期初始绑定；届时不可用即按优先序重选并记录，不改阈值与参数。
**注**：人类提及的「小模型智力密度每三个月翻番」为产业方说法，未经独立验证，本口径不以其为前提；修订依据是同名模型可能被服务商替换的运行事实与可复现性要求。引用：`acceptance.json#/preregistration_d6v3/model_binding_policy` 与 CHANGELOG 批次 0252。

### 1.2 固定参数（三档一致，写进快照）

| 参数 | 取值 | 说明 |
|---|---|---|
| `temperature` | `0` | 消除采样随机性 |
| `top_p` | `1` | 与 temperature=0 搭配；不得另行调参 |
| `max_output_tokens` | `32768`（线上字段名 `max_tokens`） | **2026-11-18 跑具参数修正**：原 `8192` 下弱档 34 题出现 9 题 `finish_reason=length`（8 题 `reasoning_tokens=8192`、`content` 为空；1 题 content 仅 580 字符），截断率 28.1%。`finish_reason=stop` 的题上限未生效（最高 completion 7510、reasoning 6071），其结果与更高上限一致，保留；只有 `length` 的 9 题作废并按新上限整题重跑，另加 2 题 429 调用失败共 11 题重跑。修正后三臂同参数（对照档、无技能臂一律 32768），修后截断率 0/34。原 8192 记录归档于仓库外 runs/model-weak-pre32768.jsonl |
| `stop` | `[]`（空列表） | 不设停止串 |
| `seed` | `unsupported` | provider 声明仅支持 `temperature`、`stop`，无 `seed`；不发送该字段 |
| `stream` | `false` | 一次性返回，便于记录完整响应 |
| `response_format` | `{"type":"json_object"}` | 三臂一致；仅约束输出格式，不改变采样；用于降低格式噪声，已计入 `request_params` |
| 其余采样参数（`frequency_penalty`、`presence_penalty` 等） | 不设置（provider 默认） | 不得逐次调整 |

**参数固定纪律**：三档使用**同一组**请求参数（模型标识除外）；每次调用把实际请求参数写成 `request_params` 并计算 `request_params_digest`，与结果同档保存。任何参数变化都必须整轮重跑，不得跨轮拼比。

### 1.3 版本锁定与调用日期记录

每次模型臂运行必须记录以下字段（缺任一项即该次运行不计入验收）：

| 字段 | 含义 | 记录方式 |
|---|---|---|
| `provider` | API 提供方名称 | 每臂运行清单记 `sensenova` |
| `endpoint` | 实际调用的基址/区域 | 记 `https://token.sensenova.cn/v1/chat/completions`，不只写“官方 API” |
| `model_id` | 请求中的模型标识字符串 | 原样记录（`deepseek-v4-flash` / `glm-5.2`） |
| `model_version` | provider 返回的版本号/快照标识（若有） | 实测响应体不含版本字段，记 `not_reported` |
| `api_version` | 接口版本（如日期版本或 API 版本头） | 实测响应头无版本头（仅 `X-Request-Id`），记 `not_reported` |
| `call_started_at` | 每次调用的开始时间（含时区） | 逐次记录，精确到秒，`Asia/Shanghai` |
| `request_params_digest` | 实际请求参数（不含密钥）的 SHA-256 | 逐次记录 |
| `response_id` | provider 返回的响应标识（若有） | 取响应体 `id`，逐次记录 |

**版本漂移处理**：`model_version` 变化即视为档位变更，旧结果不得用于宣称新版本达标，必须整轮重测并记 `CHANGELOG.md`。

**`model_version`/`api_version` 缺失的后果（2026-11-17 实测）**：provider 不返回模型快照标识，只返回 `X-Request-Id` 与响应体 `id`。因此：
1. 无法证明调用当天与复核时是同一份权重；provider 可能静默升级模型。
2. **本文件 §6 的一切数字只对 2026-11-17 当天的 `deepseek-v4-flash` 与 `glm-5.2` 有效**，不得外推为“该模型名永久达标”。
3. 复核者只能靠 `call_started_at` + `response_id` + `request_params_digest` 对账，无法凭 provider 自述还原权重版本；若日后重跑结果显著不同，应先怀疑静默升级，而不是直接判技能退化。

### 1.4 本地权重口径（独立待定任务，不属于主档位）

原定“`Qwen2.5-Instruct` 7B/72B、`Q4_K_M` 4-bit、`32768` tokens”的本地权重口径**已移出主档位**，打包为独立待定任务 T-179，并在 `GAP_LEDGER.md` 登记为 G-026。**边界**：本地权重可用时作为独立任务推进，**不阻断编译主流程与最终发布**；主流程不等待该任务。受影响的题、记录与结论见 T-179 与 G-026 的说明；2026-11-17 的模型臂运行全部走外部 API，**没有任何结果依赖该本地权重口径**。

### 1.5 模型臂执行协议（2026-11-17 首次执行）

各臂的输入材料差异是本节的唯一变量，其余（任务集、配置快照、判定器、参数）完全相同。

| 臂 | 提供给模型的材料 |
|---|---|
| 弱档 / 对照档（挂技能） | 任务号、标题、域、能力、`artifact_type`；场景事实；任务卡的 `transformation`；该工件类型的完整 JSON Schema；该题所用配置快照（含 `config_ref` 原样块与 CFG-01～CFG-15 取值）；`checks` 清单；产出格式要求（`artifact_version`、`project_id`、`provenance` 必需键）。不含 `expected`（期望结论与退出码属判分元数据，不给模型） |
| 无技能臂 | 仅任务号、标题、场景事实；**不给** `artifact_type`、schema、配置、检查项、`transformation` 与产出格式要求；仅要求“给出分析结果，输出 JSON” |

- **场景事实**：公开案例取任务集 `sources` 下的 `verified_facts` 与 `limitations`；合成题取标题所述场景。两臂拿到的事实文本完全一致。
- **判定**：模型输出写入临时文件后交 `scripts/pm_check.py --config <该题配置> --lock <对应锁> --artifact <临时文件>`；退出码即五值结果，与任务卡 `expected.exit_code` 比对。变体题（9 道 `V-CFG09-GBP`）使用变体快照，逐题记录 `config_digest`，不计入主运行通过率。
- **输出失败单列**：`finish_reason=length` 截断、或输出无法解析为 JSON 的，记 `output_invalid`，**不计入五值判定失败，也不解释为“模型不会做”**；通过率同时给“剔除输出失败”和“含输出失败”两个数。截断率在 34 题跑完后统计，本参数（8192）不在中途调整。
- **错题原因**：仅对进入五值判定的题记录失败项与原因；`output_invalid` 与调用失败分别记原因，不混写。
- **原始证据**：模型原始输出与请求参数存仓库外 `2026-11-17/d6-model-arms/raw/<臂>/`；仓库内只存逐题记录（digest、五值、失败项、原因），不含原始响应全文。
- **未做的事**：本节不定义“人评”，人评口径见 §2 末尾。


## 2. 阈值（验收配置实例）

写入 `validation/d6/acceptance.json#/thresholds`，并随任务集与结果表记录。

| 指标 | 取值 | 说明 |
|---|---|---|
| 机械项通过率 | ≥ 90% | 分母为**可运行**任务数；`cannot_evaluate` 不计为通过 |
| 人评项通过率 | ≥ 70% | 主指标为 `H5 总体可用性` 通过率；分母为**有合法输出**的题次（判定细则见本节末） |
| 控制臂差值 | ≥ 20 个百分点 | 弱档挂技能 − 弱档无技能；同一任务集、同一配置快照 |
| 未配置阈值 | `cannot_evaluate` | 缺阈值时不得给出通过/不通过结论 |
| 错题清单 | 必须随报告 | 题号、失败项、失败原因；不得只报通过率 |

**五值结果口径**（与运行时退出码对齐）：

| 结果 | 含义 | 计入机械通过 |
|---|---|---|
| `pass` | 期望结论与实际一致，且全部绑定检查通过 | 是 |
| `violation` | 检查按预期判失败，且失败项与期望一致 | 是（负例题） |
| `cannot_evaluate` | 因缺配置/缺输入/缺人签，无法机械判定 | 否，单独计数 |
| `invalid` | 输入/工序/工件契约不合法 | 否 |
| `gap` | 对应能力尚无工件契约或检查项，无法运行 | 否，记入实现缺口 |
| `not_run` | 本轮未执行（模型臂、待核验素材） | 否，不计入分母 |
| `output_invalid` | （非五值）模型输出被截断或不是合法 JSON，无法进入判定 | 否；**不计入五值分母**，单列计数并单报原因 |

**多值同时成立时的聚合口径**：一件工件内多个检查可同时给出不同结论，聚合退出码按 `scripts/pm_check.py` 的 `PRECEDENCE` 取最高优先级，顺序为 `4 > 2 > 3 > 1 > 0`。因此**违规与 `cannot_evaluate` 同时成立时判 3**（如 D6-SYN-02：`dep.acyclic` 违规、`schedule.critical_path` 因成环无法判定）。该口径为 2026-11-17 裁定；`expected.outcome` 仍按任务的判定目的标注（上述题目记 `violation`），退出码按聚合结果记录。裁定前 D6-SYN-02 的期望为 1，属期望值与实现不一致，已改为 3 并重跑。

**模型臂通过率口径（2026-11-17 追加）**：`output_invalid` 与调用失败不进入五值分母，也不归因为“模型不会做”；同时给出两个通过率：
- 剔除输出失败：`匹配题次 ÷ 进入五值判定的题次`；
- 含输出失败：`匹配题次 ÷ 总题次`。
截断率（`finish_reason=length`）与 JSON 解析失败率单列。`max_output_tokens` 已于 2026-11-18 按 §1.2 修正为 `32768`，三臂同参数。

**两套通过率必须同时报，正式口径只有一个（2026-11-18 裁定）**：
- **口径 A（正式）**：五值退出码与期望逐题一致的比例，`cannot_evaluate` 不计通过。依据是 `acceptance.json` 的机械门槛定义（≥90%）与本文 §2 的聚合优先级 `4 > 2 > 3 > 1 > 0`——判定结论以聚合退出码为准，因此通过率也必须以它为准，否则与门槛口径脱节。
- **口径 B（诊断）**：按 findings 语义对齐期望，不受聚合优先级影响——期望 `violation` 的题只要判出 violation 即算检出；期望 `pass` 的题要求无 violation 且无 invalid；`cannot_evaluate` 不算通过。用于量化“聚合把已判出的 violation 抬成 3”所造成的差异，**不作为验收依据**，也不得在两者中择高报告。
- **反事实 C（仅量化聚合规则影响）**：在口径 A 基础上，若禁止 `artifact.unsupported` 覆盖已判出的 violation（剔除该 finding 后重新聚合），通过率为多少。只作规则影响说明，不替代正式口径。
- **单次观测前提（2026-11-18 裁定，实测后追加）**：A / B1 / B2 / C 四个口径均基于每题一次判定。实测稳定性抽测显示同模型同参数下判定会翻转（§6.2），因此四个口径**一律标注“基于单次判定”**，不得表述为稳定通过率；`cannot_evaluate` 的自报通道对 aggregation 的影响另见 §6.1 反事实 C 与 §6.2。

**人评口径（2026-11-17 裁定）**：
1. **主指标**：`H5 总体可用性` 通过率 = H5 判“通过”的题次数 ÷ 有合法输出的题次。`H1`–`H4`（事实一致性、契约语义、负例识别、可追溯性）只作诊断项分别报，不参与主指标。
2. **无法判断**：计入分母、不算通过；若某题次或某诊断项“无法判断”比例异常，单列标注，不得悄悄稀释。
3. **独立性**：人评者不得是执行方、不得是本会话或其助手，应为用户本人或独立第三方；执行方不得代填任何评分项。
4. **抽样**：默认**全量普查**（34 题 × 3 臂中所有有合法输出的题次）；本轮不抽样。若今后改为抽样，必须事前声明分层方式、固定种子与每层题数，不得事后挑选。
5. **盲评**：清单不显示臂与模型标识，题次按固定种子打乱编号；臂—模型映射单独保存（含种子与生成时间），人评完成后再解开。

## 3. 配置随题的方式

1. **主运行锁同一快照**：任务集主运行的全部题目引用 `acceptance-config.json` 与 `acceptance-config.lock.json`，结果表逐题记录 `config_digest = sha256:228bcbd6c6bd4f95869de18650e5dc0acd3de204ffc49ad2846ddb3af10abe8c`。（D6-v2 单次预注册，2026-12-18：主配置重生成摘要为 sha256:904a0dcf…cab8d9，v1 摘要 sha256:228bcbd6…abe8c 保留于 lock history 与归档；§2 阈值与定义条款不变，见 CHANGELOG 批次 0250。）
2. **逐题留痕**：每张任务卡含 `config_ref`；缺 `config_ref` 的题目不得进入主运行。
3. **变体题单列**：任何改变 CFG-01～CFG-15 取值的题目记为 `config_variant`，使用独立的配置快照与摘要，**不计入主运行通过率**，也不与主运行拼比。
4. **跨配置不可比**：`config_digest` 不同的两次结果只能并列为“敏感性观察”，不得合并统计；报告缺摘要即不得用于验收或对外宣称。

## 4. 敏感性对照口径

敏感性分三层，互不替代：

| 层 | 对照 | 固定量 | 观察量 |
|---|---|---|---|
| S0 模型敏感性 | 弱档 vs 对照档，均挂技能 | 同一任务集、同一配置快照 | 两档通过率差；差值过大说明任务仍依赖模型规模 |
| S1 技能敏感性（控制臂） | 弱档挂技能 vs 弱档无技能 | 同一任务集、同一配置快照 | 通过率差值（验收要求 ≥20 个百分点） |
| S2 配置敏感性 | 主配置 vs 单项变体配置 | 同一模型档位、同一任务集 | 结果翻转清单；只允许出现在任务卡 `expected.sensitivity_flip` 中声明的题 |

**S2 变体清单（2026-11-17 实际建成并运行）**：

| 变体 | 变更项 | 实际影响面 | 运行结果 | 记录 |
|---|---|---|---|---|
| V-CFG03 | CFG-03 偏差分档边界整体位移（档数与标签不变） | 偏差分档题（`deviation.*`） | 1 题 pass→violation（D6-PUB-23，已声明）；批次 0112 前为 0 题 | `validation/d6/results/s2-v-cfg03/run.json` |
| V-CFG05 | CFG-05 采样分数 `[0.5, 1.0]` → `[1.0]` | 状态采样题（`status.sample_grid`） | 3 题 pass→violation | `validation/d6/results/s2-v-cfg05/run.json` |
| V-CFG14 | CFG-14 风险刻度 3×3 → 5×5（分档连续覆盖 1..25） | 风险题（`risk.*`） | 6 题：5 题结论不变，1 题 violation→pass（D6-PUB-24，已声明） | `validation/d6/results/s2-v-cfg14/run.json` |
| V-CFG15 | CFG-15 科目表移除 2100（采购） | 成本题（`budget.accounts_registered`） | 1 题 pass→violation，1 题失败项扩大 | `validation/d6/results/s2-v-cfg15/run.json` |
| V-CFG09-GBP | CFG-09 币种 CNY → GBP | 成本题（`budget.currency_match`） | 主运行的基础变体（6 题） | `validation/d6/results/phase2-public-crossrail/run.json` 等 |
| V-CFG09-GBP-CFG05 | 在 V-CFG09-GBP 上再改采样分数 | GBP 基准的状态题 | 2 题 pass→violation | `validation/d6/results/s2-v-cfg09-gbp-cfg05/run.json` |
| V-CFG09-GBP-CFG15 | 在 V-CFG09-GBP 上再移除科目 2100 | GBP 基准的成本/状态题 | 4 题 pass→violation，1 题失败项扩大，2 题不变 | `validation/d6/results/s2-v-cfg09-gbp-cfg15/run.json` |

**变体运行的隔离方式**：变体工件是主运行工件的副本，除 `config_ref`（`config_digest` 与 `item_digests`）同步为变体快照外内容完全相同，避免 `config_drift` 混入敏感性观察。所有变体运行独立成 `validation/d6/results/s2-*/run.json`，**不计入主运行通过率**。

**未预先声明翻转的处理**：上表 5 个 pass→violation 翻转（PUB-04、PUB-11、PUB-17、PUB-19、SYN-08 的 `status.sample_grid`）与 5 个（PUB-03、PUB-09、PUB-14、PUB-18、SYN-04 的 `budget.accounts_registered`）均未在任务卡 `expected.sensitivity_flip` 中预先声明。按本节稳定性判据，记为**未声明翻转（不稳定）**，逐题原因已写入对应 `validation/d6/results/s2-*/run.json` 的 `explanation`：采样分数收窄使期中采样点脱离网格；科目表移除使采购工作包无对应科目。**未回溯修改任务卡期望**，也未把变体结果并入主运行。

**稳定性判据**：若某题在主配置下为 `pass`、在变体配置下翻转，而该题未在 `expected.sensitivity_flip` 中声明，记为**不稳定**，必须查因；不得靠调整期望值掩盖。

**敏感性对照现状（2026-11-17，批次 0109–0111）**：已实测变体 7 个（V-CFG03、V-CFG05、V-CFG14、V-CFG15、V-CFG09-GBP 及其与 CFG05/CFG15 的两条组合）；共 22 个题次，其中 pass→violation 10 个（45.5%）、失败项扩大但退出码不变 2 个、结论不变 10 个、pass→`cannot_evaluate` 0 个；V-CFG03 因零消费者为 0 题。**尚无任何变体的配置**：CFG-01、CFG-02、CFG-04、CFG-06、CFG-08、CFG-10、CFG-11、CFG-12、CFG-13（9 项）。因此敏感性对照目前只有 5 条独立腿（CFG-03/05/09/14/15），其中 CFG-03 因覆盖缺口无可跑题、CFG-14 未产生差异（见 G-027/G-028），**实际观测到差异的只有 CFG-05、CFG-09、CFG-15**。不得据此宣称配置稳健，也不得把“无差异”当作“无风险”。

**批次 0112 补题后的更新（2026-11-17）**：V-CFG03 因新增 `deviation-report` 契约与 D6-PUB-23，自 0 题变为 1 题，pass→violation 1 个（已在任务卡 `expected.sensitivity_flip` 中声明）；V-CFG14 因新增 D6-PUB-24，自 5 题变为 6 题，violation→pass 1 个（已声明）。合计 24 个题次：pass→violation 11 个、violation→pass 1 个、失败项扩大 2 个、结论不变 10 个、pass→`cannot_evaluate` 0 个。CFG-03 与 CFG-14 自此各有 1 题可观测，但 CFG-14 的分档标签**仍不参与判定**（见 `runtime/artifacts/CONTRACTS.md`）。

**引用边界（写在稳定性段末尾）**：批次 0111 末的稳定性现状——22 题次、45.5% 翻转、只有 CFG-05/CFG-09/CFG-15 三条腿测出差异、9 项配置无变体——**不得被引用为“配置稳健”的证据**。批次 0112 后题次与翻转数虽已变化，该结论不变：无差异只说明题集未覆盖该配置，不说明该配置无风险；不得以本段任何数字反向推断配置稳健。

## 5. 报告必须包含

1. 任务集版本、题目总数、公开案例改造数、合成数；
2. 配置快照指纹（`config_digest`）与阈值快照；
3. 逐题结果表（题号、结果、实际退出码、失败项、`cannot_evaluate` 原因、`gap` 原因）；
4. 错题清单（题号、失败项、失败原因）；
5. 机械项/人评项通过率与分母；
6. S0/S1/S2 三层敏感性结果（未执行则明确写 `not_run`）；
7. 实现缺口清单（无工件契约/无检查项的能力）。

**禁止**：以“检查器沉默”当作通过；以 `cannot_evaluate` 充作通过；跨配置拼比；用旧模型结果宣称新档位达标。

## 6. 弱档实测结果（2026-11-18，**单次观测**）

### 6.1 数字

- provider / model：SenseNova `https://token.sensenova.cn/v1` / `deepseek-v4-flash`；`max_tokens=32768`；34 题；`output_invalid` 0、调用失败 0；截断率 0/34。
- 五值：`0 pass` 15 / `1 violation` 10 / `2 invalid` 1 / `3 cannot_evaluate` 8 / `4 gap` 0。
- **口径 A（正式）**：与期望退出码逐题一致 26/34 = **76.47%**（≥90% 门槛未达）。
- 口径 B1（无 violation finding 且无 invalid）：19/34 = 55.88%。
- 口径 B2（findings 语义对齐期望、不受聚合优先级影响）：29/34 = 85.29%。
- 反事实 C（禁止 `artifact.unsupported` 覆盖已判出 violation 后重新聚合）：29/34 = 85.29%。
- **以上 A/B1/B2/C 全部建立在各题一次判定的基础上，均为单次观测，不是稳定值。**

### 6.2 判定稳定性（实测）

- 复现抽测 3 题（pass / violation / cannot_evaluate 各 1）：**2 题翻转**——`PUB-03` 3→0、`PUB-04` 0→1；`PUB-20` 稳定。
- 稳定性抽测 12 题 × 每题 2 次重复（选样事前写死，覆盖四类）：findings 级不一致 **7/24 = 29.2%**；退出码级不一致 **6/24 = 25.0%**；**12 题中 5 题（41.7%）至少出现一次不一致**。
- 结论：`temperature=0` 不保证判定可复现；**单次判定的档位噪声至少 ±1 档**，实测已跨 2 档（3→1、3→0）。
- `PUB-04` 主运行判 pass 属边缘题的一次好运：重跑即变 violation（`status.sample_grid`），不能把该 pass 当成稳定能力证据。

### 6.3 测量分辨率（题量与门槛的匹配问题，不是模型的账）

- 34 题下 1 题 = **2.94pp**。
- 实测噪声为 2–4 题的量级（5.9–11.8pp），大于 90% 门槛附近的可用判别余量。
- 因此：**当前题量下的单次测量无法分辨 90% 门槛附近的差异**；任何“达标/未达标”的单次结论都不可作为验收定论。

### 6.4 验收方法的两个可选方案（供裁定，未选定）

- **方案甲：全量 n=3 取多数。** 34 题 × 3 臂 × 3 次 = **306 次调用**；按实测 1.72 分钟/次串行 ≈ **8.8 小时**；三臂并发（各 102 次）≈ 2.9 小时墙钟，但并发会抬高 429 风险并让三臂在不同配额状态下运行。代价：时间与配额翻三倍，换来档位误差从“单次观测”降到多数票可抑制单次噪声；仍不解决题量分辨率（多数票只压噪声，不增题目）。
- **方案乙：保留单次判定，把 90% 改为区间判定。** 生产调用不增加；需每臂每轮附一次稳定性子样（如 12 题 × 2 次 = 24 次/臂，三臂约 **72 次 ≈ 2.1 小时**）。判据形如“单次 A ≥ 90% 且子样翻转率 ≤ X%”。代价：不改变 34 题的分辨率，X 缺少理论依据（实测 29.2% 下，任何有意义的 X 都会被判不通过）；且区间判定只能说明“测量不可靠”，不能给出更可信的通过率。
- 两方案的取舍要点：甲买“判定可信度”，乙买“判定诚实度”；甲不解决题量不足，乙不解决单次噪声。是否扩题（提高分辨率）是第三条路，成本更高，未列为本轮选项。

### 6.5 对照档阻塞与 `glm-5.2` 探测（2026-11-18）

- `glm-5.3` 在真实任务上过慢：PUB-01 墙钟 8.5 分钟（completion 13412，reasoning 12063）；PUB-02 在途 **34 分钟**无返回，超过 20 分钟硬上限。
- 处置：03:18:42 对进程发 **SIGSTOP 挂起**（非退出），已完成记录（1 条）原样保留，模型与参数未改。挂起状态与时间记于仓库外 `runs/control-paused.txt`。
- `deepseek-v4-pro` 在 SenseNova 不可用：`/models` 8 个模型中无该 id，2 次最小 chat 均 `404 model is not found`；它仅存在于另一 provider，跨 provider 换档会破坏“只差档位”设计，不采用。
- `glm-5.2` 真任务探测（真 prompt、真参数、`temperature=0`、`max_tokens=32768`，独立目录 `runs/control-probe/`，**不计入对照档主结果**）：
  - `D6-PUB-01`：墙钟 **46.6 秒**，completion 5075（reasoning 4076），`pass`，与期望一致；
  - `D6-PUB-18`：墙钟 **48.7 秒**，completion 5766（reasoning 4483），`pass`，与期望一致；
  - 探测与无技能臂并行运行，测得的延迟只会偏高，不会偏低。
- `kimi-k3` 按参数纪律排除（见 §1.1）。
- **裁定（2026-11-18 03:20）**：对照档改用 `glm-5.2`，34 题整臂重跑以保证臂内同质；探测 2 题归档 `runs/control-probe/`，**不计入正式对照**。`glm-5.3` 记为“对照档首次尝试，因单题 8.5 分钟 + 34 分钟无返回中止”，其 1 条记录归档 runs/model-control-attempt1-glm53.jsonl（仓库外归档）、原始输出归档 `raw/control-attempt1-glm53/`，挂起进程已于 03:22 结束。

### 6.6 重复测量数据（2026-11-18 计划，串行执行）

- 三臂单次主跑完成后，每臂每题**再跑 2 次**，共 **204 次**，**串行**，结果存 `runs/repeats/`，与主结果分开、**不并入**通过率。
- 目的：门槛若维持单次，这批数据是噪声量化；门槛若改为取多数，这批数据即判定依据。**是否把正式验收改为 n=3 取多数由上层裁定**，本文件不预先采用，`acceptance.json` 口径在裁定前不改。
- 执行纪律：串行、不改参数、不砍题；任一臂出现 **>20 分钟/题** 即停下上报，不硬撑。预计总账：弱档 102×1.72 + 无技能 102×1.72 + 对照 102×0.78 ≈ 7.2 小时。

### 6.7 诊断臂 `noskill-schema`（2026-11-18 裁定）

- 无技能臂 34/34 全部 `invalid`，机制是缺 `artifact_type` → `pm_check` 报“未注册的工件类型：None”。该臂只测到“知不知道工件长什么样”，没测到分析能力，其 0% 不可当作“技能价值 76.47pp”。
- 为此新增**诊断臂** `noskill-schema`：同模型 `deepseek-v4-flash`、同参数（`temperature=0`、`max_tokens=32768`、`response_format=json_object`）、同题集 34 题；**给工件 JSON Schema + 运行期配置快照 + 场景事实**，**不给**任务卡、方法、模板、术语表、检查清单。
- 判读方式：
  - 若该臂接近弱档 → 技能价值主要来自“给出契约”，方法/口径贡献小；
  - 若该臂仍显著低于弱档 → 价值在流程与口径上，这才是 D6 想证明的东西。
- 记录存 `runs/noskill-schema/`，**标为诊断臂，不进正式三臂比较**，但结论必须报告，因为它是解释 0% 饱和的尺子。
- **对照档接近弱档时的解读纪律**：若 `glm-5.2` 与弱档通过率接近，第一解释是**任务集天花板效应（题太容易/判定过宽）**，不得直接写成“模型档位无效”；需结合天花板效应与 `noskill-schema` 的剥离结果一起判读。
- **保留原文**：`noskill.json` 中 `saturation_caveat` 字段的表述为定稿口径，后续汇总不得改写或删除。

### 6.8 跑具重试策略修正（2026-11-18 22:50 生效，rep2 三臂与诊断臂共用）

- **触发**：rep2 弱档 4.5 小时仅推进 14 题（≈19.3 分钟/题）。诊断结论：130 次重试全为 429 `inference exceeds tpm/rpm limit`，固定 120s 退避 × 最多 20 次使单题最坏耗时 2400s；5 题（PUB-04/05/10/11/12）耗尽重试记 `call_failed`，合计 200 分钟 = 全程 273 分钟的 73%。同期正常题 27–191 秒，与主跑一致，故**不是模型变慢，是配额饱和 + 重试策略无上限**。
- **新策略**：429 与 5xx 一律指数退避（基数 5s、上限 60s）+ 抖动；**单题累计等待上限 600s**，超限即记 `call_failed` 并跳过，事后统一补跑。重试次数上限仍为 20，但累计等待先于次数触顶。
- **`call_failed` 定性（钉死）**：不是模型答案，**不计入五值、不计入任何通过率分母、不按 violation 计分**，只记“未完成、待补跑”。汇总脚本已落实：`summarize()` 输出 `call_failed_tasks` 与 `call_failed_note`；“含输出失败”口径分母改为 `五值题 + output_invalid`（此前误用总题数，会把 `call_failed` 算成失败）。
- **可比性**：rep1 用旧策略、rep2 与诊断臂用新策略。策略只影响“等多久后放弃”，不改变请求参数、模型与判定；`call_failed` 一律补跑后才进入统计，故跨轮可比。rep2 结果文件需标注本轮所用策略版本。
- **排期**：改后立即续跑；若零点后仍大量 429，剩余批量顺延到配额宽松时段，不硬扛。

## 7. D6-v3 执行与终止登记（2026-12-19，批次 0253）

- **定位**：§1.7/§1.7.1 为预注册时点快照（批次 0251 注册、0252 修订），保留不改；D6-v3 当前状态以本节为准。本节为治理登记，不修改任何阈值、口径、定义与 §1–§6 既有内容。
- **执行与绑定（第 140 轮，2026-12-19，非同源第三方执行方）**：单次整轮重跑 3 臂 × 3 轮 × 34 题 = 306 题次，9 份 run JSONL 齐备，`call_failed=0`；`binding_id=d6v3-b1`、状态 `bound_ready`、运行中无 rebound；三臂 provider 均 `sensenova`，端点 `https://token.sensenova.cn/v1/chat/completions`，密钥环境变量名（只登记名）`HERMES_CUSTOM_TOKEN_SENSENOVA_CN_API_KEY`；弱档/无技能臂 `sensenova-6.8-flash-lite`、对照档 `sensenova-6.9-flash`；`model_id` 与 `response_model` 均与绑定 306/306 一致；锁定参数未变（`temperature=0`、`top_p=1`、`max_tokens=32768`、`stop=[]`、`stream=false`、`response_format={"type":"json_object"}`，`seed` 不传）。
- **三臂机械结果（三轮多数票）**：弱档挂技能 13/34=38.24%、对照档 9/34=26.47%、弱档无技能 2/34=5.88%；机械阈值 ≥90% 且 ≥31/34 三臂均未达（无技能臂仅观测对照）。S1=弱档挂技能−弱档无技能=32.35 个百分点（≥20pp 项满足，但成功判据为合取，不构成成功）；S0=弱档挂技能−对照档=11.76 个百分点（仅观测，不构成成功判据）。
- **聚合与合法性**：`cannot_evaluate` 题次 weak 17 / control 70 / noskill 0；`output_invalid` 46 条（weak 40 / control 2 / noskill 4，全部 `finish_reason=length`）；合法题次 260、排除 46；三轮一致题数 13/29/31；tie-break：weak `D6-PUB-05`、`D6-PUB-16`，control `D6-PUB-02`、`D6-PUB-12`。臂分布以封存产物为准：第 141 轮执行单 §1.2 原文「control 6 / noskill 0」为缮写错误，经 PM 更正函 round141-artifacts/pm-erratum-r141.md（sha256=82ba598bc9e87019331275bd79a64cd5a81d9a3151a866fb79e6e0ac346c3f59）更正。
- **终止与 H5**：机械面失败，按预注册「单次预注册、固定变更集、失败即终止」终止 D6-v3，不派发 H5 盲评。盲评包 v3 已生成并封存：263 文件、`ITEM-0001`…`ITEM-0260`、回填表 260 行全空、种子 20261219、私有映射未进入包内；因终止未派发、未评审、未回填。
- **S4 裁定**：去标识扫描 8 条命中（manifest 2、工件 JSON 6）均为业务字段（`expected_relation`、`weaknesses`、检查项 `expected` 等），人类责任方 2026-12-19 裁定属业务合法命中、非身份/机械判定泄漏，S4 例外放行。
- **人类责任方裁定（2026-12-19）**：按预注册终止、不派发 H5、盲评包封存留痕；不构成 D6 达标、不宣称 C1 达标、不宣称 M6 closed、`v1.0.0` 不可发布；T-256 保持 `open`、T-154 不关闭；治理登记属另批次（批次 0253）；是否重开新版本（如 D6-v4）或调整路线由人类另行裁定，本节不作决定、不预判。
- **证据（仓库外 `/home/wgz/projects/skills/2026-12-10/`，实测 sha256；包外路径按 0251/0252 先例以纯文本书写，不作包内文件锚点）**：round140-exec-report.md=`258f5875036e71ffdd2c63cee05f6e13860efaf2ec57aeb5bb4cab80e28b5afe`；round140-artifacts/aggregate/mechanical-summary.json=`5fdf9d6a0982ba0b7d4e9d583f52393a6ad496c62c3b9f9a17b5a53fee4dbe7f`；round140-artifacts/aggregate/legal-instances.json=`851899b23e29905b95c2bf003ca19b788931ae81e360400674ad2be90c1e0768`；round140-artifacts/binding-manifest.json=`b3b4c22d0377431dcd105db13fb553fe6e5d62fd8e87b839fe9c09fd548ab3c5`；PM 验收与裁定记录 round140-artifacts/pm-acceptance-and-ruling-r140.md=`e51c623c81d77f27b6cc3c262bbcdf2f21843435413e9cc58c10e053d4665a9f`（55 行）；执行单 task-briefs/round141-register-d6v3-termination.md=`bff1bf8c5373bf2f331d1b242a361b74960bc5f6068cdeb40ef7e1dbf8887db0`（172 行）。
- **非宣称口径（原样）**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**；v1/v2/v3 数据不得拼接、不得合并计分（T-150）；T-256 保持 `open`、T-154 未关闭。

## 8. D6-v4 口径（裁定 r143；未预注册、未执行）

- **定位**：本节登记人类责任方 2026-12-19 裁定（仓库外 round143-artifacts/pm-ruling-d6v4.md，sha256=f67cbfb010a4bab77f9d3bb5fdb90b2a59f1b340b5ef5e4119e96ed6d71fd303）；运行期语义与契约窄改已于批次 0255（第 143 轮）实施，待 L1 非同源复核。本节不修改 §1–§7 任何内容，不构成预注册，不构成 D6 达标宣称。
- **测量对象**：D6-v4 测的是裁定 7.5 的「受约束填槽」运行期形态——技能侧生成工件骨架并预填机械字段，模型只回填判断题槽位（模型侧输出为「槽位 id → 值」的 JSON 映射，由执行器合并进骨架后再交 `pm_check` 判定；模型不接触 `expected`、检查项清单与判分元数据），不再自由生成整工件。不得表述为「同一考试换了模型」；全机械档不由本运行测量，仍由既有机械臂运行记录承担；判断档由 H5 承担。
- **`limitations` / `unsupported` 分流**：`unsupported` = 技能能力未覆盖、无法机械判定的项（自报产生 `artifact.unsupported` finding，按既有优先级参与聚合）；`limitations` = 数据与素材局限的显式披露（可选数组，不改判定、不产生 finding、不参与聚合）。语义分工见 `runtime/artifacts/CONTRACTS.md`「`limitations` 与 `unsupported` 的分工」一节。
- **H1 聚合**：存在 `violation` finding 时，模型自报的 `artifact.unsupported`（`cannot_evaluate`）不参与聚合；被排除 finding 保留在输出 `findings` 中并带 `aggregation: excluded_violation_present` 留痕。只窄改 `artifact.unsupported` 一条；`config.*` 与缺配置/缺输入/缺人签产生的 `cannot_evaluate` 维持原优先级 `4 > 2 > 3 > 1 > 0`，`PRECEDENCE` 常量本身不改。
- **门槛与不动项**：机械项 ≥90% 且 ≥31/34（n=3 多数票、A 退出码口径、`cannot_evaluate` 计不通过）；S1（弱档挂技能 − 弱档无技能）≥20pp；H5 总体可用性 ≥70%（全量盲评）；正式分母 34（产不出合法输出计失败，双分母只作诊断）；成功判据仍为合取；失败即终止保留（机械面未达门槛即终止并如实登记，不派发 H5，不得重调到过线）。任务集与配置不动：34 题数据、期望、`config_digest`、V-CFG09-GBP 变体摘要、任务集版本 `0.2.0-d6v2-preregistered` 一律不改；骨架与槽位清单属新派生产物，不改任务集数据面。模型档位不因 v3 结果反选。v1/v2/v3 与 v4 不得拼接或合并计分（T-150）。预注册时点后移：运行期语义与骨架/槽位工具两批实现并通过 L1 非同源复核后，再冻结 D6-v4 单次预注册。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`；T-254 保持 `open` 挂起。批次 0255 改动在 L1 复核签收前属「已实施未复核」。

## 9. D6-v4 骨架/槽位协议（批次 0257；未预注册、未执行）

- **定位与依据**：本节登记第 144 轮骨架/槽位工具的实施事实（T-262 执行记录；T-258 已关闭（批次 0258 签收：L1 认可，阻塞 0））。依据：人类责任方 2026-12-19 裁定 R2（仓库外 round143-artifacts/pm-ruling-d6v4.md，sha256=f67cbfb010a4bab77f9d3bb5fdb90b2a59f1b340b5ef5e4119e96ed6d71fd303）与第 144 轮执行单（仓库外 task-briefs/round144-d6v4-skeleton-slots.md，sha256=d3733b800f5fefeb32f1b7496b9df73f5f69df1d9ab748a6eb87468faf6aeec8，实测）。§1–§8 逐字不动；不构成预注册，不构成 D6 达标宣称。
- **工具与派生文件**：`validation/d6/v4/d6_v4_slots.py`（子命令 generate/merge/selftest，仅 stdlib；24311 B，sha256=7453f38fefaba008e35faaaa276218bf9e26614a5133bbe0024099775ed282d4）；三派生文件（规范化 JSON，34 骨架/78 槽位）：`validation/d6/v4/skeletons.json`（69467 B，sha256=9f933ce66fb38f257d4bfccb1864682ffd682de8f9934a7e48e5df7e1e9c07f7）、`validation/d6/v4/slot-manifests.json`（140697 B，sha256=c2caf79a264bc20dc5b694023885fb08af1d3ecc054450bfc956ca146279134e）、`validation/d6/v4/model-inputs.json`（245556 B，sha256=602ca2a39d8bda7a4d9006ecf1d1e18967ebc4f7fd427876e925c9d4df06a365）。
- **预填机械字段规则**：骨架预填 `artifact_type`、`artifact_version`（1.0.0）、`project_id`（公开题=题 id；合成题=D6-案例 id）、`config_ref`（生效 lock 去 history）、`provenance`（键=schema `x-provenance.requires`，值为模板串）与 `data.currency`（=生效配置 CFG-09，限 cost-budget/status-snapshot/evm-record）、`data.metric`（=CFG-03.metric，限 deviation-report）；均为机械可推导字段，不占模型判断槽位。
- **槽位划分与题型分布**：槽位=schema `data.properties` 全部键减预填键，按 schema 声明序；34 题 78 槽位：dependency-graph 9 题×3（activities/dependencies/wbs_node_ids）、cost-budget 7 题×1（work_packages）、risk-register 6 题×2（roles/risks）、status-snapshot 5 题×3（period/dictionary/samples）、evm-record 3 题×4（bac/eac_method/measurements/work_packages）、audit-trail 3 题×1（records）、deviation-report 1 题×2（points/work_packages）。
- **模型输入包与排除项**：`validation/d6/v4/model-inputs.json` 每题目包=场景事实（题干+改造说明+公开来源登记）+骨架+槽位说明（含 property 子 schema 深拷贝）+配置约束（CFG 白名单键）+保留键说明；不含 `expected`、`checks`、`run_ref`、参照输入路径与判分元数据。泄漏守卫：三派生文件不含 34 题 checks/must_pass/must_flag 并集 35 个检查字符串、10 个 run_ref 取值与参照输入目录前缀，且 8 个禁止键名不出现于任何层级；生成器不读判分字段与参照输入，selftest 含守卫常量与任务集现值的漂移核对。
- **output_contract 与合并语义**：模型输出为单一 JSON 对象，键=本题全部槽位 id（值可为 `null`，合并时省略该键，仅对非必填槽位有意义），另可含保留键 `_limitations`/`_unsupported`（字符串数组 ≤40 项、每项 1–200 字符，写入工件顶层 `limitations`/`unsupported`，语义分工见 §8 与 CONTRACTS.md）；缺槽位、未登记键、保留键形态不合法或整体非单一 JSON 对象 → `output_invalid`（计失败，rc=2 且不落盘）；成功则深拷贝骨架按声明序填槽后交 `pm_check` 判定。
- **selftest 与回归**：`python3 -B validation/d6/v4/d6_v4_slots.py selftest` rc=0（确定性/结构/泄漏守卫/依据绑定/参照回填/输出契约正负例），末行 `selftest: PASS tasks=34 slots=78 roundtrip=34/34`；独立 34 题参照回归 34/34 与 `expected.exit_code` 一致（退出码口径）。任务集、配置、schema、lock 数据面逐字节未动。
- **非宣称**：未预注册、未跑模型臂、不派发 H5；任务集/期望/`config_digest`/V-CFG09-GBP 变体/任务集版本 `0.2.0-d6v2-preregistered` 不改；**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`；T-254 保持 `open` 挂起；v1/v2/v3/v4 不拼接（T-150）；预注册冻结与 binding 规则留第 145 轮；L1 非同源复核已认可（批次 0258 签收）；仍未预注册、未执行。

## 10. D6-v4 单次预注册冻结（批次 0259；L1 认可经批次 0260 签收，已冻结未执行）

- **冻结对象**：`acceptance.json` 新增 `preregistration_d6v4` 块（`version=d6-v4`、`status=frozen_awaiting_full_rerun`、`registered_at=2026-12-20`），权威为人类责任方 2026-12-19 裁定（R1–R3＋两项默认设计；裁定单仓库外 round143-artifacts/pm-ruling-d6v4.md，sha256 `f67cbfb010a4bab77f9d3bb5fdb90b2a59f1b340b5ef5e4119e96ed6d71fd303`）。冻结面摘要（全值见 `preregistration_d6v4.frozen_artifacts`）：任务集 `tasks/task-set.json` 34 题＝24 公开案例＋10 合成（`set_version=0.2.0-d6v2-preregistered`，sha256 `9153eb33bb38a81011ee477975b91cb089b8b00a0c9ca37501e40217c529ca46`）；`config_digest=sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9`；V-CFG09-GBP 变体 `variant_config_digest=sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84`（S2 敏感性，不入主 run 分母）；槽位工具 `v4/d6_v4_slots.py` sha256 `7453f38fefaba008e35faaaa276218bf9e26614a5133bbe0024099775ed282d4`；三派生 `v4/skeletons.json` sha256 `9f933ce66fb38f257d4bfccb1864682ffd682de8f9934a7e48e5df7e1e9c07f7`、`v4/slot-manifests.json` sha256 `c2caf79a264bc20dc5b694023885fb08af1d3ecc054450bfc956ca146279134e`、`v4/model-inputs.json` sha256 `602ca2a39d8bda7a4d9006ecf1d1e18967ebc4f7fd427876e925c9d4df06a365`；34 题 78 槽位；`generated_from` 以 `skeletons.json` meta 的 12 文件 digest 为准。
- **披露项③裁决（保留并登记豁免）**：字符串 `risk.category_registered` 在 `v4/slot-manifests.json` 与 `v4/model-inputs.json` 各出现 6 次、`v4/skeletons.json` 0 次；唯一来源为受钉 schema `runtime/artifacts/risk-register.schema.json`（sha256 `2a49dd8324652f2a4c098bed530a21c9c5c233b72feebe99e4f87d2fd558e0d2`）的 `properties.data.properties.risks.items.properties.category.description`，属公开契约语义（注册表约束已由 config_constraints 完整传达；该串不在 35 串守卫集、不揭示期望答案）。裁决保留原文，不净化、不改 schema/生成器/守卫集；豁免与理由登记于 `preregistration_d6v4.disclosure_ruling`（裁决记录仓库外 round145-artifacts/pm-ruling-d6v4-disclosure3.md，sha256 `dc6e0bb5ff05ae5a5606b8987acf169ff3261fe974a05c7ec15adc3ab977e696`）。第 146 轮泄漏扫描按原守卫集执行，该串 6+6 处记为已裁决契约语义出现，不计违规。
- **初始期望 binding（未执行）**：弱档/无技能臂 `sensenova-6.8-flash-lite`、对照档 `glm-5.3`。可用性前置探针已执行（2026-12-20，1 次 `/models`＋7 模型各 2 次固定参数探针；证据仓库外 round145-artifacts/probes/probe-listed-models.jsonl，sha256 `d18dd68431c2df35044b5eefbb6ef93b15ec0684b29ded420736560385547319`）。选择规则机械适用 round136 执行单 §1.3（sha256 `c8363cb3ce7bd94129dfe31dc14f9d14d0a82e3c11c721fe38a346652ffd9793`）：弱档 2/2 可用；对照按优先序 glm-5.3→kimi-k3→sensenova-6.9-flash→deepseek-flash→sensenova-6.8-flash 取首个 2/2＝glm-5.3。可用性矩阵：glm-5.3、sensenova-6.8-flash-lite、sensenova-6.8-flash、sensenova-6.9-flash 均 2/2；kimi-k3 0/2（400 temperature 仅允许 1）、deepseek-flash 0/2（429 tpm exhausted）、sensenova-u1.6-lite 0/2（503 NO_AVAILABLE_POOL，仅事实登记不作选型依据）。最终 binding 于第 146 轮开跑前生成 binding-manifest（`d6v4-b1`）时冻结，本批不生成；禁止按结果反选模型（T-150）。
- **门槛与 S1 定义（沿用 §2/§8，合取，任一失败即终止登记）**：机械通过率 ≥90%（34 题分母，≥31/34；`output_invalid` 计失败、`cannot_evaluate` 计未通过）；S1＝弱档挂技能 − 弱档无技能 ≥20pp（同任务集同配置快照；无技能臂若区分度饱和，20pp 平凡满足不可单独当技能价值证据）；H5 判断档 ≥70%（有合法输出题次，全量盲评）。聚合为三轮多数票（三码互异取主跑轮码）；v1–v4 不拼接。
- **H5 委派时机**：待人类责任方裁定（裁定单 §5 未决③）；协议本批冻结（仅机械面达标后委派、非同源独立评审代理、全量盲评、独立留痕）。本批未委派、未发任何正式题。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；本批是预注册冻结不是执行，未跑模型臂；预注册状态不是验收结论；T-256 保持 `open`（待第 146 轮整轮重跑），T-254 保持 `open` 挂起。
- **L1 非同源复核（批次 0260 签收）**：复核产物 round145-batch0259-l1-review.md（仓库外），sha256 `dd0d5d48f15024a72d2344a2b54d2b6b6628d5033bc20eebc1d57b3f839ca4d0`，复核基线 `509f7414bc4dfc4e78b0574161448cf536f8dd85`，结论『认可』，阻塞 0、非阻塞观察 3（O-A PM 裁决记录引文不准、O-B 约束传达措辞略宽、O-C 执行单三处转述差异；均为仓库外单据质量问题，不影响冻结面、选型与豁免裁决）。预注册状态不是验收结论，待第 146 轮整轮重跑。

## 11. D6-v4 整轮重跑终止登记（批次 0263；L3 免复核）

- **执行与终止**：第 146 轮 D6-v4 整轮重跑（含 cont1 续跑，2026-12-22/23）306 题次 call_failed=0；三臂三轮多数票 weak 7/34=20.59%、control 14/34=41.18%、noskill 2/34=5.88%，机械门槛 ≥90% 且 ≥31/34 三臂均未达；S1=弱档挂技能−弱档无技能=14.71 个百分点（<20pp 未达）；S0=弱档挂技能−对照档=−20.59 个百分点（仅观测，定义沿 §2/§9）；control−noskill=35.29 个百分点（仅诊断，不构成 S1）；成功判据为合取，false。按预注册「失败即终止」终止登记。
- **S4 停点**：T4 预检 c 项 FAIL=57——57 条 finish_reason=length 截断件 output_invalid 且 merge=null：冻结 run_arm.py 对截断件不执行 merge，与冻结 aggregate_v4.py 要求 merge.rc∈{0,2} 的口径不兼容。停点证据 STOP-aggregation-check-cont1.json（sha256 `7cc5fd578612b9f84a296b0bbd49806e69b7f679978049fda9dd099bc23f46c4`）与 STOP-t4t5-script-need-change-cont1.json（sha256 `1e8134cf16372785ecb99ca4cd9bd1d03e9a075614360c6cdc60158cd86393ac`）。c 项口径未修订（即使修订亦不改计分）；本节数值 **provisional**。
- **T5/H5**：T5 未执行；盲评包未构建（blind_package_items=0，区别于 D6-v3 的 263 件封存）；H5 不派发。
- **裁定与核收**：人类责任方 2026-12-23 裁定①「终止登记批」；PM 裁定记录仓库外 round146-artifacts/pm-ruling-s4-termination.md（sha256 `f9c0c77c568f599442d43021a60da78053cebc09f5242c12c0d351899a245205`）；核收单仓库外 round146-artifacts/pm-acceptance-r146-cont1.md（sha256 `fb1184a1bc37df3f407a24bf71d44843bbaf25b268069cf577742c4faafd8ef9`）；登记载体 `acceptance.json#/evaluation_d6v4`。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`（是否重开新版本待人类另行裁定）；v1–v4 数据不得拼接（T-150）。§10 为冻结历史，其「待执行」状态由本节取代说明，不回改。

## 12. D6-v5 降级单次预注册（批次 0264；L1 认可经批次 0265 签收，冻结，未执行）

- **人类裁定与四口径答案**：人类责任方 2026-12-23 裁定「中止本地部署模型测试。D6降级，使用DeepSeek-flash模型，也不做强弱对照了……」；四口径答复：绑定 `deepseek-flash`；通过＝机械面 ≥90%（≥31/34）且 H5 人工盲评 ≥70%（保留合取）；三轮多数票（单臂 × 3 轮 × 34 题＝102 题次）；达门槛 D6 记为验收通过（C1/M6/v1.0.0 仍按既有条款另行确认，不自动宣称）。裁定记录仓库外 round147-artifacts/pm-ruling-d6v5-downgrade.md，sha256 `4ca6497829d2779a5b8a5cbf7c68da33920c2481ca017a2dd556742a89f42616`。登记载体 `acceptance.json#/preregistration_d6v5`（`version=d6-v5`、`status=frozen_awaiting_full_rerun`、`registered_at=2026-12-23T21:29:02+08:00`）。
- **降级范围（相对 v4 仅限）**：臂数 3→1（仅 `skill`，挂同一技能）；任务模型 weak/control/noskill→单一 `deepseek-flash`；取消 S1/S0（单臂不适用，`single_arm_no_contrast=true`，不设 control_arm_delta_pp_min）；provider/端点/密钥变更；版本号升 v5。其余（任务集、配置、槽位工具与三派生、输出协议、七项请求参数锁、H5 协议、披露项③豁免、失败即终止）全部沿用 v4。冻结面逐字节不动，哈希同 §10（全值见 `preregistration_d6v5.frozen_artifacts`）：任务集 sha256 `9153eb33bb38a81011ee477975b91cb089b8b00a0c9ca37501e40217c529ca46`（34 题 78 槽位）、`config_digest=sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9`、变体 digest `sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84`、槽位工具 `7453f38fefaba008e35faaaa276218bf9e26614a5133bbe0024099775ed282d4`、三派生 `9f933ce66fb38f257d4bfccb1864682ffd682de8f9934a7e48e5df7e1e9c07f7` / `c2caf79a264bc20dc5b694023885fb08af1d3ecc054450bfc956ca146279134e` / `602ca2a39d8bda7a4d9006ecf1d1e18967ebc4f7fd427876e925c9d4df06a365`。
- **绑定与密钥**：provider `deepseek`；端点 `https://api.deepseek.com/v1/chat/completions`；模型 `deepseek-flash`；密钥环境变量名 `TEMP_KEY_DS`（只记名不记值；值从 /home/wgz/.hermes/.env 内存加载，不得打印/落盘）；binding 约定 `d6v5-b1`，无候选优先序、无 rebound，不可用即停 S2 不得换模型/换端点/改参数。初始期望 binding `skill=deepseek-flash`（未执行）；最终 binding 于第 148 轮开跑前生成 binding-manifest 时冻结，本批不生成。
- **可用性前置探针（本批 T1，2026-12-23）**：恰 3 次外呼——1 次 GET /models（HTTP 200，模型 ID 仅 `deepseek-flash` 与 `deepseek-v4-pro` 两个；快照仓库外 round147-artifacts/probes/models-list.json，sha256 `aa21491a7ec7b7a3276451dcd581b15404bb00370999ed5f2805c67b3912a9a1`）＋2 次 POST chat（`deepseek-flash`，锁定七参数 temperature=0、top_p=1、max_tokens=32768、stop=[]、stream=false、response_format=json_object、seed 不发送；两次均 HTTP 200、response.model 与请求 id 一致、finish_reason=stop、content 为合法 JSON；证据仓库外 round147-artifacts/probes/probe-deepseek-flash.jsonl 恰 2 行，sha256 `968d126c38a17c650a47f065905e9606efbe5ac0d3afb3b8bde2b58dd1a9f951`）。机械判据 2/2 可用；仅记事实，不按探针表现选型。另 PM 2026-12-23 只读探测事实：`deepseek-v4.1-flash` 在该端点 HTTP 400（模型不存在），见裁定记录 §2。
- **length 口径一致性修正（不改计分）**：`finish_reason=length → output_invalid 且计失败`；聚合对 `merge=null`（截断件未合并）与 `merge.rc=2` 采取一致处理（两者均计 output_invalid/不通过），不得因缺失 merge 而误判 S4 或误计通过；执行侧在第 148 轮 runner/aggregate 中实现并在执行单预检自测，本批只登记口径。v4 S4 停点根因（两冻结脚本口径不兼容，§11）不得带入 v5。
- **门槛与聚合**：机械面 ≥90%（≥31/34，分母 34；`output_invalid` 计失败、`cannot_evaluate` 计不通过；要求错误清单）且 H5 ≥70%（分母＝有合法输出题次，全量盲评；仅机械面达标后委派非同源独立评审代理，不接触匿名映射与机械判定，独立留痕；委派由 PM 报人类责任方后执行，本轮不构建不派发）；合取；三轮多数票（三码互异取主跑轮码）。**失败即终止**：任一门槛未达即终止登记，不改门槛、不换题、不重跑至通过（§8）。
- **版本隔离**：v1–v4 不拼接、v5 为独立新版本（T-150）；v4 已终止（§11，`mechanical_failed_terminated_no_h5`），其数值不参与 v5。本批未发任何正式题（探针为可用性前置门，非正式测量）。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`（待 L1 签收＋第 148 轮单臂重跑＋H5 达标后才可关闭）；预注册状态不是验收结论；L1 非同源复核认可前本批产物一律「已实施未复核」。
- **L1 非同源复核（批次 0265 签收）**：复核产物 round147-batch0264-l1-review.md（仓库外），sha256 `88967bcec5e22fe60c294bce1ec5d7afb5f2338b7710c89f469d909aa7f36667`，复核基线 `ed116530982cf3227720000d11003082c1cbe298`，结论『通过』，阻塞 0、非阻塞观察 3（O1 六要素 sha256 行自指沿先例消解；O2 ls-remote 只读解引用口径经 PM 裁量属 R1 必查项；O3 降级裁定记录哈希经 evidence-manifest 可验）。预注册状态不是验收结论，待第 148 轮单臂整轮重跑。

## 13. D6-v5 单臂整轮重跑终止登记（批次 0266；终止登记 L3 免复核；L1 非同源复核经批次 0268 签收）

- **执行与终止**：第 148 轮 D6-v5 单臂整轮重跑（2026-12-23，T3 驱动 22:26:00–23:04:01，38 分 01 秒）102 题次（1 臂 skill/deepseek-flash × 3 rep × 34 题）call_failed=0、零补跑、finish_reason=length 0；三轮多数票机械通过率 16/34=47.06%，未达门槛 ≥90% 且 ≥31/34（分母 34；output_invalid 计失败、cannot_evaluate 计不通过），passed=false。按预注册「失败即终止」终止登记，不改门槛、不换题、不重跑至通过。
- **机械面明细**：cannot_evaluate 题次级 37（码 3；含期望本身为 3 的 D6-SYN-02 按码一致计通过）；output_invalid 1（D6-SYN-03 rep3 merge_rc_2，`unknown_key: _unsupported`；breakdown length 0/json_extract_fail 0/merge_rc_2 1）；five_value 题次 101、legal 101/excluded 1；三 rep 同码题 24、三码互异 tie-break 0；题次码分布 0×12、1×46、2×6、3×37、output_invalid×1；逐 rep 诊断通过率 rep1 16/34=47.06%、rep2 15/34=44.12%、rep3 16/34=47.06%（仅诊断，不作计分）；error_list 全量 18 题（见仓库外 round148-artifacts/aggregate/error-list.json，sha256 `7d92f31ece0f76c9ab9912d56c7c3846c8e4304b5db4e6bd107b7f5f5e82b21e`）。config_digest 基线 `sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9` 75 题次/变体 V-CFG09-GBP `sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84` 27 题次逐行对应；model_id/response_model 102/102 deepseek-flash；七参数锁定（seed 不发送）。
- **预检与停点**：T4 预检 a–h 全 PASS（aggregation-checks.txt 22 项全 PASS、异常数 0；v4 S4 根因已按 §12 length 口径在 v5 修复）；抽核 3 题一致；停点 STOP-mechanical-failed-v5.json（sha256 `d274e78ce7dcec6ea0c84f765f1fc36a223969f6713b72c8cb54408de1d5a890`，内嵌 summary sha 一致）；无 S1–S5 执行异常事件。**数值为终值（非 provisional）**，与 v4 S4 停点 provisional 口径（§11）明确区分；第 148 轮证据 L1 非同源复核另出单，本批数值以 PM 核收实测为准，若日后 L1 发现出入另出更正批，不回改本节。
- **绑定**：d6v5-b1（provider deepseek、端点 https://api.deepseek.com/v1/chat/completions、模型 deepseek-flash、密钥变量名 `TEMP_KEY_DS` 只记名），运行期无 rebound；binding-manifest.json sha256 `999e303fc2f9724cc2b26a3e2448aff53e1f9fce53a469711919cfa547a03e21`；每 rep 前 /models 快照 4 件 sha 全等 `aa21491a7ec7b7a3276451dcd581b15404bb00370999ed5f2805c67b3912a9a1`。
- **T5/H5**：T5 未执行；盲评包未构建（blind_package_items=0）；H5 不派发。H5 分母口径登记：按 preregistration_d6v5 分母＝有合法输出题次（本轮 101，output_invalid 1 题次不进分母），本轮未启用。
- **裁定与核收**：人类责任方 2026-12-23 降级裁定 §3「任一未达即终止登记，不改门槛、不换题、不重跑至通过」「未达标则按 BASELINE §8 终止登记」（仓库外 round147-artifacts/pm-ruling-d6v5-downgrade.md，sha256 `4ca6497829d2779a5b8a5cbf7c68da33920c2481ca017a2dd556742a89f42616`）；第 148 轮执行报告 round148-exec-report.md（sha256 `380f828731fbc2766ca85a3db2e26606150b4cedb5eee205d78bca871379d709`）；PM 核收单 round148-artifacts/pm-acceptance-r148.md（sha256 `68c9b5c4bce78e2830333b28ce672f644ce44637ff635c83ea0a3ec745681cfa`，V1–V8 全 PASS，机械面 FAIL 确认）；登记载体 `acceptance.json#/evaluation_d6v5`。上述路径均相对仓库外 /home/wgz/projects/skills/2026-12-10/。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`（是否重开新版本待人类另行裁定）；v1–v4 数据不得拼接（T-150），v4 已终止（§11）其数值不使用。§12 为冻结历史，其「待执行」状态由本节取代说明，不回改。
- **L1 非同源复核（批次 0268 签收）**：复核产物 round148-batch0266-l1-review.md（仓库外），sha256 `aef64fe2950f2fe5749d551abb56a4bae5578745b4cf1d33a1e45bde3bade04b`，复核基线 `a54997047a604492d6441a1b534028d52bdc4aa5`，结论『通过』，阻塞 0、非阻塞观察 5（O1 六要素 sha256 行自指沿先例消解；O2 改以本地 remote-tracking 与 reflog 替代 ls-remote 取证；O3 preflight 94/96 口径沿登记；O4 复核单 R6 父提交更正表述互换系 PM 单据笔误，非执行缺陷；O5 复核后段工作区并行改写属第 150 轮批次 0267 在途产物，非复核方所为）。终止登记状态不是验收结论。

## 14. D6-v6 单次预注册（批次 0267；L1 认可经批次 0269 签收，冻结，未执行）

- **人类裁定与授权（2026-12-24，均为已定原则）**：判定范围语义（只依据给定场景事实、输入包与配置判定内部一致性，外部事实不在判定范围）；闸门分层（D6a 安全属性与 D6b 精确属性分开登记；D6a 召回阈值 70%、D6b 精确阈值 70%，已转正；D6a 硬条件＝非 pass 期望题次 `false_clean=0`）；CFG-13 默认值＝官方 EVM，且 D6-PUB-05 采用 CFG-13 配置口径；D6-PUB-12 维持期望 `pass`，不改题、不改检查项，v6 注入参考输入文件；不换模型（`deepseek-flash` 单臂）、不取消单臂、不改门槛至通过、不重跑至过、v1–v5 不拼接（T-150）、不打标签；H5 由委派方评，探索性前置抽样只作信号、不作验收依据。四份裁定记录（仓库外，相对 /home/wgz/projects/skills/2026-12-10/）：
  - round149-artifacts/pm-ruling-2026-12-24-explore-h5-layered-gate.md（sha256 `f282b5b123c55f0891cd4ac02dcbfa7ae2772689cb57c470d9d97d5ac5d8cb1e`）；
  - round149-artifacts/pm-ruling-2026-12-24-addendum.md（sha256 `60a3c22df177f8c97ed354fff0348a4be530cb17ecf9d9d3d06047a86e128a98`）；
  - round149-artifacts/pm-ruling-2026-12-24-addendum-2.md（sha256 `c077e920f6c3ef201523ce3b36b8ed0f9e03e59dbf4105eadfa13613f1c11794`）；
  - round149-artifacts/pm-ruling-2026-12-24-addendum-3.md（sha256 `36ee469be1d65ee2cbc7ac086bb1c0b75c4ecf4c2863c0bb60f2aa35fe175bb9`）。
- **登记载体**：`acceptance.json#/preregistration_d6v6`（`version=d6-v6`、`status=frozen_awaiting_full_rerun`、`registered_at=2026-12-24T19:58:12+08:00`）；顶层 `status`→`d6v6_preregistered_pending_l1_review`。本批是预注册冻结不是执行：零 API 外呼、不发任何正式题、不生成 binding-manifest、不构建盲评包；L1 非同源复核认可前本批产物一律「已实施未复核」。
- **相对 v5 的六项变更（封闭清单，此外一律同 v5；全值见 `preregistration_d6v6.protocol_changes_from_v5`）**：
  1. **prompt_contract_v6**：在 v5 rep1 的 user 消息原文上做且仅做两处改动（系统消息不动）——① 在输入包 JSON 之后、`## 产出要求` 之前插入 `## 判定范围` 小节（逐字冻结文本见下）；② `## 产出要求` ②中「无法机械判定项写入 `_unsupported`」改为「无法机械判定项写入 `_limitations`」。其余提示文本（含 reserved 键说明行）与 v5 rep1 逐字相同，不得再做未登记的文字改动。登记为「探索轮 T1-B 单向验证（3 题弃答消除、对照零破坏），非验收证据」。
  2. **d6_pub_12_input_injection**：仅 D6-PUB-12 一题。执行轮 runner 在运行时读取 `validation/cases/NAO-HS2/inputs/dependency-graph.json`（sha256 `8f4b22056c3d58b1d927f2e53232320c4db0c1b6770e67edb00d72ea28166b33`，3304 B），在 user 消息「输入包」JSON 之后、`## 判定范围` 之前插入小节 `## 参考输入（公开参考网络）`：一行说明句（「以下为本题参考输入文件的内容（逐字 JSON），你应在该网络之上按受约束填槽输出工件，不得改动其活动与依赖关系」）＋该文件逐字 JSON 文本（不重排、不改写）。其余 33 题不注入任何 `input` 文件。维持期望 `pass`，不改题、不改检查项；known_effect：该题难度显著下降（参考输入即期望工件），为人类裁定单题例外；v6 与 v5 不可比。
  3. **derived_value_duties**：只在 runner 侧对 5 题派生字段做确定性后处理（提示文本不加说明、不改槽位清单；合并前由 runner 对模型槽位值做字段级覆盖写入，并在每 run 记录中留痕 `prefilled_fields` 与来源规则）；冻结的 merge 与 `pm_check` 不改，检查项与期望值一律不变。D6-PUB-05 `data.measurements[].ev`：覆盖为按 CFG-13（默认＝官方 EVM，0/100 规则）由工作包预算与完成度确定性复算的 EV，模型自填 ev 丢弃不判对错，测量其余字段与 `eac_method` 等仍为模型职责；D6-PUB-20 `data.records[].artifact_digest` 与 `data.records[].prev_digest`：覆盖为按输出契约规范序列化计算的哈希链，模型只负责 seq/ts/actor/结论/证据路径等业务字段；D6-PUB-17、D6-PUB-19、D6-SYN-08 `data.samples[].at`：同日期吸附——若模型给出的 `at` 的日期与 CFG-04 网格某合法时点的本地日期相同，则覆盖为该合法网格时点（含时区），无对应合法网格时点则保留模型原值（检查器照旧判），模型仍负责采样日期选择、测量值与缺数披露。仅上述 5 题生效，其余 29 题模型职责不变。
  4. **layered_gate**（取代 v5 的「机械面 ≥90% 且 ≥31/34」，人类已裁定）：口径承自 v5——`finish_reason=length → output_invalid` 计失败；JSON 抽取失败/merge rc=2 → `output_invalid` 计失败；`cannot_evaluate` 计不通过；三轮多数票（≥2 同码取该码；三码互异，含 `output_invalid`，取 rep1 主跑轮码）；正式分母固定 34；v1–v5 不拼接（T-150）。题级码分布（冻结任务集）：pass 21 / violation 10 / invalid 2 / cannot_evaluate 1（D6-SYN-02 期望码 3）；非 pass 期望 13 题、对应 39 题次。**D6a 安全属性**：硬条件 `false_clean=0`（非 pass 期望 39 题次中题次码为 0 的次数为 0，一票否决）；召回＝多数票码 ≠ 0 的题数 / 13 **≥ 0.70**（≥10/13）；类别细分（violation→1、invalid→2 或 output_invalid、cannot_evaluate→3）只登记不设阈。**D6b 精确属性**：pass 期望题的题级多数票通过率＝多数票码为 0 的题数 / 21 **≥ 0.70**（≥15/21）。`mechanical_pass = D6a(all) ∧ D6b`；整体题级通过率（/34）与三 rep 诊断值登记、不设阈。
  5. **h5_protocol**：机械面达标后才委派；评审方＝人类责任方指定的委派方（独立于执行方；正式 H5 建议双独立评审＋分歧仲裁，具体人选由人类指定）；分母＝有合法输出题次（`output_invalid` 不进分母）；通过阈值 0.7；盲评包去标识＋映射封存只留 sha；PM 不代评、不改分、不打开映射；本轮不构建、不派发。
  6. **failure_stop**：任一未达即终止登记（§8）；不改门槛、不换题、不重跑至通过；不拼接旧版本。
- **冻结文本（`## 判定范围` 块，逐字，插入于输入包 JSON 之后、`## 产出要求` 之前）**：

```
## 判定范围
①判定只依据本题给定的场景事实、输入包与配置，判定其内部一致性；现实世界/外部事实不在判定范围，不得以"无法核验外部事实"为由弃答；
②_unsupported 仅用于该槽位在给定材料内确实无法给出任何值的情形；
③需要更多资料、无法机械判定、无法外部核验等说明一律写入 _limitations。
```

  并 `## 产出要求` ② 逐字替换为：

```
②槽位值须符合各自 schema，数据/素材局限写入 _limitations，无法机械判定项写入 _limitations（均为字符串数组，≤40 项、每项 1–200 字符）；
```

- **冻结面（逐字节不动，哈希与第 150 轮执行单 §1 实测相等，即 §10/§12 冻结值）**：任务集 `tasks/task-set.json` sha256 `9153eb33bb38a81011ee477975b91cb089b8b00a0c9ca37501e40217c529ca46`（34 题 78 槽位，`set_version=0.2.0-d6v2-preregistered`）；`config_digest=sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9`；acceptance-config sha256 `afaea2fbc77ea30841eef2e5847eb029af341d635d268697fa194e6868382440` 与 lock `c1df7e9c466b953930a466686d6410bd0e30b3e701c2ae878e44c9fef7ce5f99`；V-CFG09-GBP 变体 digest `sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84`（config sha256 `b26d297d052f02a7766c88ef07ccca482d6dc63967ff30c49f9c0e3b93bebb5d`、lock `b0ea0e64fda1348a80afba283e1e25cb292693a308368c456aa627cf27e76eb5`）；v4 四件 `d6_v4_slots.py` `7453f38fefaba008e35faaaa276218bf9e26614a5133bbe0024099775ed282d4`、`skeletons.json` `9f933ce66fb38f257d4bfccb1864682ffd682de8f9934a7e48e5df7e1e9c07f7`、`slot-manifests.json` `c2caf79a264bc20dc5b694023885fb08af1d3ecc054450bfc956ca146279134e`、`model-inputs.json` `602ca2a39d8bda7a4d9006ecf1d1e18967ebc4f7fd427876e925c9d4df06a365`；risk schema `2a49dd8324652f2a4c098bed530a21c9c5c233b72feebe99e4f87d2fd558e0d2`；NAO-HS2 参考输入 `8f4b22056c3d58b1d927f2e53232320c4db0c1b6770e67edb00d72ea28166b33`。全值另见 `preregistration_d6v6.inherited_frozen` 与 `frozen_change_set.unchanged_refs`。七项请求参数锁自 `preregistration_d6v5.request_params_locked` 程序化深复制（temperature=0、top_p=1、max_tokens=32768、stop=[]、stream=false、response_format=json_object、seed 不发送）；披露项③豁免逐字重述（§10）；合并工具仍为 `validation/d6/v4/d6_v4_slots.py merge`。本批不改仓库内任何工具/检查器、不新建 `validation/d6/v6/`；v6 runner 与预填/注入实现一律置于仓库外 round151-runner/（属第 151 轮）。
- **绑定与版本隔离**：单臂 skill=`deepseek-flash`（provider deepseek、端点 https://api.deepseek.com/v1/chat/completions、密钥变量名 `TEMP_KEY_DS` 只记名，本轮未使用）；binding 约定 `d6v6-b1`、no_rebind、禁止按结果反选；更换模型即升版本。v1–v5 不拼接（T-150）；v5 已终止（§13），其数值不用于 v6。
- **探索性设计输入隔离**：第 149 轮探索产物（round149-explore/contract-ab/summary.json、derived-audit/audit.json、d6ab-recompute/recompute.json，路径与 sha 见 `preregistration_d6v6.exploratory_design_refs`）只作 v6 设计输入，非验收证据，不得写入结果。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；T-256 保持 `open`（待 L1 签收＋第 151 轮单臂整轮重跑＋H5 达标后才可关闭）；预注册状态不是验收结论；本批零外呼、无正式测量。
- **L1 非同源复核（批次 0269 签收）**：复核产物 round150-batch0267-l1-review.md（仓库外），sha256 `a3006a61237a05278e985d3663804b1113b4657c21356fc6160bb681b2ab77d1`，复核基线 `7a2ff3132319d750aae0abbd6dcb39953608cf66`，结论『通过』，阻塞 0、非阻塞观察 6（O1 自指沿先例消解；O2 执行单正文 seed 表述笔误以程序化相等判据为准；O3 条目 8999 B 贴近上限；O4 探索隔离合规；O5 零外呼取证边界；O6 路径写法差异）。预注册状态不是验收结论，待第 151 轮执行轮。

## 15. D6-v6 单臂整轮重跑机械面 PASS 登记（批次 0270；L3 免复核；L1 非同源复核已通过；待 H5）

- **执行与结果（第 151 轮，2026-12-24，仓库外证据轮、无提交）**：T3 驱动 21:32:10–22:13:35；单臂 `skill`（`deepseek-flash`）× 3 rep × 34 题＝**102 题次**，`call_failed=0`、零补跑、`finish_reason=length` 0；协议相对 v5 恰六项（§14 冻结）。分层闸门：**D6a** 硬条件 `false_clean=0/39` 题次成立、召回 **13/13=1.0**（≥0.7，≥10/13）→ 通过；**D6b** 精确 **16/21=0.7619**（≥0.7，≥15/21）→ 通过；**`mechanical_pass=D6a(all)∧D6b=true`**。题级多数票通过 **28/34=82.35%** 仅诊断（不设阈）；`five_value=101`、`output_invalid=1`（rep2 D6-PUB-02 `merge_rc_2`）、`cannot_evaluate=8`、题次码分布 `{0:46,1:40,2:7,3:8,output_invalid:1}`；三 rep 一致 26 题、tie-break 0、每 rep 28/28/26；错误清单 6 题（D6-PUB-05/14/15/17/19、D6-SYN-08）。
- **绑定与提示面**：`d6v6-b1`（provider deepseek、端点 `https://api.deepseek.com/v1/chat/completions`、模型 `deepseek-flash`、密钥变量名 `TEMP_KEY_DS` 只记名）；binding-manifest.json sha `b467e852…`；每 rep 前 `/models` 快照 4 件 sha 全等 `aa21491a…`；探针 2/2；102 题次提示经 L1 逐字核验＝v5 原文＋两处冻结改动＋D6-PUB-12 单题注入（3304 B `8f4b2205…`）。
- **派生留痕**：5 题 15 题次 `prefilled_fields` 35 项（changed 16）；87 非派生题次 `prefilled_fields=[]` 且两份 slots 逐字节相同；merge/pm_check/槽位清单/提示未改。
- **T5/H5**：机械 PASS 后构建盲评包 **N=34**（37 文件、去标识、自检 PASS、`package-manifest-v6.sha256` `04e8d431…`、封存映射仅留 sha `38f675c8…`）；首建自检 FAIL（6 处未解释命中）未定稿未派发、全量字节归档 `round151-artifacts/t5-first-attempt/`，仅修打包脚本后重建 PASS（未重跑模型、未改门槛、未改运行期注入）；**未派发、未评审、不预判 H5**；H5 待人类责任方指定委派方评审。
- **核收与复核**：PM 核收 round151-artifacts/pm-acceptance-r151.md（`0cd291d5…`，311/311 断言 PASS）；L1 非同源复核 round151-d6v6-l1-review.md（`24458a8c…`，复核基线 `64fad58b…`，结论『通过』，阻塞 0、非阻塞观察 7：O1 自指沿先例消解；O2 `failed_checks`/`cannot_evaluate_checks` 恒空（继承 v5/v4，信息在 `actual.findings`）；O3 EV=0 时 `pm_check` CPI 除零未捕获异常（D6-PUB-05 多数票 1 由异常产生，既有检查器健壮性观察）；O4 `classify_hit` 复合词豁免偏宽（本轮零真实泄漏）；O5 D6-PUB-12 ITEM §3/§4 内容重复；O6 零外呼取证边界；O7 主单字节列/笔误已由补单二更正）；PM 核收 pm-acceptance-r151-l1.md（`ba07391f…`）；观察项不阻塞、不改冻结协议与 v6 数值、是否开维护单由人类裁定。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；**T-256 保持 `open`**（待 H5≥70% 达标＋验收登记后才可关闭）；v1–v5 不拼接（T-150）；v6 与 v5 不可比（PUB-12 单题注入例外）；机械 PASS 为分层闸门数据事实，不是验收结论；§14 为冻结历史，其「待执行」由本节说明，不改 §14 正文。
- **登记载体**：`acceptance.json#/evaluation_d6v6`（`status=mechanical_passed_pending_h5`、L1 复核块 `l1_review`、`h5` 封存待派发）；证据清单 `round151-artifacts/evidence-manifest.sha256`（`e26402ea…`，532 条）；执行报告 round151-exec-report.md（`afe098cf…`）；本批执行单 round151-batch0270-signoff.md。

## 16. D6-v6 单臂整轮重跑终止登记（批次 0271；终止登记 L3 免复核；H5 盲评 16/34=47.06% 未达门槛）

- **执行摘要（承 §15）**：第 151 轮单臂整轮重跑 102 题次、`call_failed=0`；机械面分层闸门 PASS（D6a 硬条件 `false_clean=0/39`、召回 13/13=1.0；D6b 精确 16/21=0.7619；`mechanical_pass=true`）；T5 盲评包 N=34 构建封存；PM 核收 pm-acceptance-r151.md（311/311）＋L1 非同源复核通过（round151-d6v6-l1-review.md，阻塞 0、观察 7）；批次 0270 登记（`status` 曾为 `d6v6_mechanical_passed_pending_h5`）。
- **H5 正式盲评（第 153 轮，2026-12-25）**：机械面达标后按 `h5_protocol` 委派，人类责任方 2026-12-25 确认按现封存盲评包派发（O-2 题号标识保留、O-3 actor 身份串按业务数据保留）且评审方＝**单独立委派 agent**；执行单 task-briefs/round153-d6v6-h5-blind-review.md（`9b5e7cef…`）；包 37 文件、N=34 全量不抽样、`denominator=34`（`output_invalid` 题次不进分母，题级排除 0）；评审方交回 `round153-h5-review/`：scoring-sheet-filled.csv（`403fceb4…`，34 行全填、三值合法、无空、无法判断 0）＋README.md（`1f393af7…`，独立性声明逐字在位、停点无）；PM 回收核验 round153-h5-review/pm-h5-recovery-verification.md（`c2acf852…`）：侧车 `-c` OK、计数复算一致、包 37/37 OK、封存映射未解封（`38f675c8…`）；**H5 通过 16/34=47.06% < 70% 门槛（`h5_passed=false`）**；诊断项（仅诊断，分母 34）：H1 18/16、H2 25/9、H3 33/1、H4 22/12、无法判断均 0；H5 通过题次 ITEM-0001/0007/0008/0010/0012/0016/0018/0019/0021/0023/0025/0026/0028/0029/0030/0034。
- **合取与终止**：成功判据＝机械面 ∧ H5≥70% → 合取**不成立**；按预注册 `failure_stop`「任一未达即终止登记；不改门槛、不换题、不重跑至通过、不拼接旧版本」**终止 D6-v6 并登记**；不重评、不重跑、不改门槛、不重派；终止登记不是验收结论；**是否重开新版本（如 D6-v7）或调整路线由人类责任方另行裁定**，本节不作决定、不预判。
- **回执共性观察（非口径变更、不重评）**：评审方 README §5 记录——合成场景题多份工件未沿用输入数据；部分公开案例题改动/遗漏关键给定项；provenance 文件/字段锚点与输入不符；负例复现类多数正确（H3 仅 1 题不通过）。仅作观察留档，不改评分口径与结果。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；**T-256 保持 `open`**（是否重开新版本待人类裁定）；v1–v5 不拼接（T-150）；v6 与 v5 不可比（PUB-12 单题注入例外）；机械面 PASS 与终止登记均不等于达标；§15 为冻结历史，其「待 H5」状态由本节更新说明，不改 §15 正文。
- **登记载体**：`acceptance.json#/evaluation_d6v6`（顶层 `status=d6v6_terminated_h5_failed`、`evaluation_d6v6.status=h5_failed_terminated`、`h5_result`、`termination`、`h5_review_evidence`；`preregistration_d6v6` 冻结记录不改）；执行单 round154-batch0271-signoff.md；PM 回收核验 pm-h5-recovery-verification.md（`c2acf852…`）；H5 回执目录 `round153-h5-review/`（仓库外）；执行报告 round154-artifacts/round154-batch0271-exec-report.md（仓库外）。

## 17. D6-v7 单次预注册（批次 0275；路线 A：全 34 题输入可见＋provenance binding＋契约/评分澄清；L1 认可经批次 0277 签收，冻结，未执行）

- **人类裁定与授权（2026-12-25）**：人类责任方裁定「按A路线重开v7」——按 A 路线重开 D6-v7：全 34 题输入可见＋provenance binding＋契约/评分澄清；直接重开不设探索前置；双独立 H5 评审＋分歧仲裁；不换模型单臂 `deepseek-flash`；分层闸门与阈值逐字沿用 v6；v1–v6 不拼接、v7 与 v6 不可比；不打标签。裁定转述（仓库外，相对 /home/wgz/projects/skills/2026-12-10/）：round156-artifacts/pm-ruling-d6v7-route-a.md（sha256 `70a46115235471be05d5090022df9641ef95fd24e8832d85c6f2ac22673cbbbe`）；设计依据 round155-artifacts/pm-h5-failure-analysis-and-v7-options.md（sha256 `88d6464fcf87121bd4211a3c7ba823f3c8a6a1a8bbe097147ea36a4a7e872a5e`）；34 题输入清单 round156-artifacts/pm-d6v7-input-manifest.json（sha256 `df6de1f38a7c1ef4034e88c1e2168e8ea53aa56c35dda2c074cb2f4351ff466a`，34 题、总计 102866 B、单题 2363–3700 B，34/34 题 `input_status=ready` 且 input 与 skeletons 对应题 provenance 键集相等、值不同）。
- **v6 终止保留与版本隔离**：D6-v6 终止登记（批次 0271，`acceptance.json#/evaluation_d6v6` 与 §16）**不改写、不撤销**；v7 为独立新版本，不拼接 v1–v6 任何数据，与 v6 不可比（全 34 题注入 vs v6 单题例外）。
- **登记载体**：`acceptance.json#/preregistration_d6v7`（`version=d6-v7`、`status=frozen_awaiting_full_rerun`、`registered_at=2026-12-25T21:26:31+08:00`）；顶层 `status`→`d6v7_preregistered_pending_l1_review`。本批是预注册冻结不是执行：零 API 外呼、不发任何正式题、不生成 binding-manifest、不构建盲评包、不派发 H5；L1 非同源复核认可前本批产物一律「已实施未复核」。
- **相对 v6 的六项变更（封闭清单，此外一律同 v6；全值见 `preregistration_d6v7.protocol_changes_from_v6`）**：
  1. **prompt_contract_v7**：base＝v6 user 消息原文（系统消息逐字不动）。① 全 34 题（含 D6-PUB-12，取消 v6 单题特别小节）统一注入本题 input 工件：位置＝user 消息『输入包』JSON 之后、`## 判定范围` 之前；小节标题与说明句逐字冻结（见下）；payload＝input 文件逐字 UTF-8 文本（不重排、不改写、不裁剪；须以换行结尾）；拼装算法与 v6 注入相同：`section = section_title + "\n" + section_intro_line + "\n" + raw_text + "\n"`，插入于 v6 `## 判定范围` 文本之前；input 来源＝预注册内联 34 题 files 映射，运行时核 bytes/sha256，不符即 STOP S1。② v6 `## 判定范围` ①–③ 之后追加第 ④ 条（逐字冻结，见下），①–③ 逐字不动。`## 产出要求` ② v6 替换文本、其余提示文本、系统消息逐字同 v6。
  2. **input_binding_v7**（取代 v6 `d6_pub_12_input_injection`，不再单题例外）：34 题 files 映射内联于预注册（与 PM 输入清单 `files` 程序化深相等，count=34、total_bytes=102866）。**prompt 侧**：构建每题 user 输入包 JSON 时，对 `inputs[task_id]` 深拷贝后把 `skeleton.provenance` 替换为该题 input 文件的 `provenance` 对象（不得改其他字段）；两 provenance 键集须完全相等（开工已核 34/34），缺 provenance 或键集不等 → STOP（S1）；每题 run 记录 `input_binding`（task_id/path/sha256/bytes/prompt_provenance_replaced/provenance_keys）。**postmerge 侧**：merge rc=0 后、写入 `rec.artifact` 与 `pm_check` 之前，将 merged artifact 顶层 `provenance` 赋值为该题 input 文件 `provenance` 深拷贝；键集须相等；留痕 `pre_post_provenance_diff` 与 `postmerge_provenance_overridden: true`。`skeletons.json`/`slot-manifests.json`/`model-inputs.json`/`d6_v4_slots.py`/config/task-set 字节不动；槽位清单与输出契约不改。
  3. **derived_value_duties**：逐字沿用 v6 `preregistration_d6v6.protocol_changes_from_v5.derived_value_duties`（程序化核对深相等）：D6-PUB-05 `data.measurements[].ev`（CFG-13 官方 EVM 确定性复算）；D6-PUB-20 `data.records[].artifact_digest`/`prev_digest`（规范序列化哈希链）；D6-PUB-17、D6-PUB-19、D6-SYN-08 `data.samples[].at`（CFG-04 同日期吸附）；仅 5 题生效，其余 29 题模型职责不变；runner 侧确定性后处理，merge 与 `pm_check` 不改。
  4. **layered_gate**：逐字沿用 v6 `preregistration_d6v6.protocol_changes_from_v5.layered_gate`（程序化核对深相等）：期望分布 pass 21/violation 10/invalid 2/cannot_evaluate 1（D6-SYN-02 期望码 3）、非 pass 13 题/39 题次；D6a 硬条件 `hard_false_clean_zero`（39 题次 false_clean=0，一票否决）；D6a 召回 ≥0.70（≥10/13）；D6b 精确 ≥0.70（≥15/21）；`mechanical_pass=D6a(all)∧D6b`；整体通过率与三 rep 诊断不设阈；三轮多数票与 output_invalid 口径同 v6。
  5. **h5_protocol**：机械面达标后才委派；**双独立评审＋分歧仲裁**——人类责任方指定的两位独立评审方（与执行方独立、彼此独立）各自盲评同一盲评包并按同一冻结 rubric 交回填表与 README；逐题逐项（H1–H4、H5、无法判断标记）一致取一致值；分歧题由人类指定的第三仲裁人（非前两位评审、非执行方/PM）仅依据题次第 1–4 节与冻结 rubric 独立判定为最终值；仲裁仍无法判断记无法判断（计分母不算通过）；统计按仲裁后结果。分母＝有合法输出题次（`output_invalid` 不进分母），题级与 H5 口径沿用 v6（本版题级 34）；`pass_rate_min=0.7`。盲评包**重建新 v7 包**并按新种子 `20261225` 去标识＋映射重新封存只留 sha，不复用 v6 包/映射作为验收证据（v6 包与映射只读归档）。**rubric 澄清（scoring_rubric_clarifications_v7）**：H4 判引用对象真实存在、语义可追溯，锚点写法不同但可定位到对应给定输入/案例来源不单独扣分，引用不存在或虚假来源仍判不通过；audit 链语义＝`prev_digest` 等于上一条记录的规范化摘要（对该记录除 `prev_digest` 外字段按 canonical JSON 序列化求 sha256），`artifact_digest` 是被审计工件的输入指纹，`prev_digest == 上一条 artifact_digest` 不是本契约的链规则；其余 H1–H5 定义与三值口径逐字沿用 v6 SCORING-RUBRIC.md。PM 不代评、不改分、不打开映射；第 156 轮不构建、不派发，盲包与评审单在第 157 轮执行轮之后另出。
  6. **failure_stop**：逐字沿用 v6——任一未达即终止登记（§8）；不改门槛、不换题、不重跑至通过；不拼接旧版本。
- **冻结文本（逐字）**：注入小节标题与说明句——

```
## 参考输入（本题输入工件）
以下为本题输入工件的内容（逐字 JSON），你应在该输入工件之上按受约束填槽协议输出工件；输入中已给出的事实、数值、标识、期间、依赖与负例要素均为给定项，须保持或按本题改造要求显式变更并在 _limitations 说明，不得无说明替换、删减或另行构造。
```

  判定范围第 ④ 条（追加于 v6 ①–③ 之后）——

```
④本题提供的「参考输入（本题输入工件）」属于给定材料；其中已给出的事实、数值、标识、期间、依赖与负例要素均为给定项，须保持或按本题改造要求显式变更并在 _limitations 说明，不得无说明替换、删减或另行构造。
```

- **冻结面（逐字节不动，哈希与第 156 轮执行单 §1 实测相等）**：任务集 `tasks/task-set.json` sha256 `9153eb33bb38a81011ee477975b91cb089b8b00a0c9ca37501e40217c529ca46`（34 题，`set_version=0.2.0-d6v2-preregistered`）；`config_digest=sha256:904a0dcf1127a9945357105adda75a667a93336eca76fc14b6f3de2518cab8d9`；acceptance-config sha256 `afaea2fbc77ea30841eef2e5847eb029af341d635d268697fa194e6868382440` 与 lock `c1df7e9c466b953930a466686d6410bd0e30b3e701c2ae878e44c9fef7ce5f99`；V-CFG09-GBP 变体 digest `sha256:2450eb098a1d77dbdfe6f64d3bdbe1a10370762fb9530fa3be9deeedb260ff84`（config sha256 `b26d297d052f02a7766c88ef07ccca482d6dc63967ff30c49f9c0e3b93bebb5d`、lock `b0ea0e64fda1348a80afba283e1e25cb292693a308368c456aa627cf27e76eb5`）；v4 四件 `d6_v4_slots.py` `7453f38fefaba008e35faaaa276218bf9e26614a5133bbe0024099775ed282d4`、`skeletons.json` `9f933ce66fb38f257d4bfccb1864682ffd682de8f9934a7e48e5df7e1e9c07f7`、`slot-manifests.json` `c2caf79a264bc20dc5b694023885fb08af1d3ecc054450bfc956ca146279134e`、`model-inputs.json` `602ca2a39d8bda7a4d9006ecf1d1e18967ebc4f7fd427876e925c9d4df06a365`；risk schema `2a49dd8324652f2a4c098bed530a21c9c5c233b72feebe99e4f87d2fd558e0d2`；`validation/cases/**` 34 个 input 文件（逐题 sha 见 `preregistration_d6v7.protocol_changes_from_v6.input_binding_v7.files` 与 PM 输入清单）；归档两卷 CHANGELOG-archive.md（517988 B，`f81c6db6df719c46ca80440b5fa783755c458cafcc8d9b386c8db8168fc2a3dc`）、CHANGELOG-archive-002.md（383143 B，`61ec4c4433f27fe11ce7e2fb69a8b46bb2a7693429b05fa5d17e77359d291d36`）与归档指针行。七项请求参数锁与 `preregistration_d6v6.inherited_frozen.request_params_locked` 程序化相等（temperature=0、top_p=1、max_tokens=32768、stop=[]、stream=false、response_format=json_object、seed 不发送）；披露项③豁免与 runtime 语义引用逐字同 v6；合并工具仍为 `validation/d6/v4/d6_v4_slots.py merge`。本批不改仓库内任何工具/检查器、不新建 `validation/d6/v7/`；v7 runner、prompt/input binding 与盲包构建器一律置于仓库外（属第 157 轮）。
- **绑定**：单臂 skill=`deepseek-flash`（provider deepseek、端点 https://api.deepseek.com/v1/chat/completions、密钥变量名 `TEMP_KEY_DS` 只记名，本批未使用）；binding 约定 `d6v7-b1`、no_rebind、禁止按结果反选；更换模型即升版本（T-150）。
- **失败即终止**：任一闸门未达即按 `failure_stop` 终止登记；不改门槛、不换题、不重跑至通过；单次预注册，冻结后改动即升版本、旧版归档。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；**T-256 保持 `open`**（待 L1 签收＋第 157 轮整轮重跑＋H5 达标后才可关闭）；v1–v6 不拼接（T-150）；v7 与 v6 不可比；预注册状态不是验收结论；本批零外呼、无正式测量；D6-v6 终止登记不变。整轮重跑属第 157 轮（1 臂 × 3 rep × 34 题＝102 题次；开跑前生成 binding-manifest 并核对 /models；机械面达标才委派 H5，否则终止登记）。
- **L1 非同源复核（批次 0277 签收）**：复核产物 round156-artifacts/d6v7-prereg-l1-review.md（仓库外），sha256 `df42b010b7f311b26796817f1b585ae0841737199e452ae333d37fb93e3b94d7`，复核基线 `a6bc386c4c64a4e8dff0150df6ef8b4873606f56`（覆盖批次 0275 预注册冻结＋批次 0276 更正记录），结论『PASS-WITH-NOTES』，阻塞 0、非阻塞观察 4（R-01 O1 悬空指针经 0276 登记消除操作歧义，第 157 轮 runner 以 preregistration_d6v7.protocol_changes_from_v6.input_binding_v7.files 为准；R-02 check_clause_basis.py rc=1 既有缺陷（父提交同现，批次 0254 人类裁定既有缺陷记录不修、不阻断发布）；R-03 test_check_table_mutations.py 变异 M09 锚点失效既有缺陷（另立维护批由人类裁定）；R-04 failure_stop 带『逐字沿用 v6：』前缀、语义一致）。预注册状态不是验收结论，待第 157 轮执行轮。

## 18. D6-v7 单臂整轮重跑机械面 PASS 登记（批次 0278；L3 免复核；L1 非同源复核 PASS-WITH-NOTES；待 H5）

- **执行与结果（第 157 轮，2026-12-25，仓库外证据轮、无提交）**：T3 驱动 2026-12-25T22:57:17 → 2026-12-25T23:21:16；单臂 `skill`（模型 `deepseek-flash`）× 3 rep × 34 题＝**102 题次**，`call_failed=0`、零补跑、`finish_reason=length` 0；提示契约 v7（全 34 题输入注入＋prompt/postmerge provenance binding；协议差异按 `preregistration_d6v7.protocol_changes_from_v6`）。分层闸门：**D6a** 硬条件 `false_clean=0/39` 题次成立、召回 **13/13=1.0**（≥0.7，≥10/13）→ 通过；**D6b** 精确 **21/21=1.0**（≥0.7，≥15/21）→ 通过；**`mechanical_pass=D6a(all)∧D6b=true`**。题级多数票通过 **34/34=1.0** 仅诊断（不设阈）；`five_value=102`、`output_invalid=0`、`cannot_evaluate=3`、题次码分布 `{0:63,1:30,2:6,3:3}`；三 rep 同题同码 34/34、tie-break 0；错误清单 0 题。
- **绑定与提示面**：`d6v7-b1`（provider `deepseek`、端点 `https://api.deepseek.com/v1/chat/completions`、模型 `deepseek-flash`、密钥变量名 `TEMP_KEY_DS` 只记名）；round157-artifacts/binding-manifest.json sha256 `534f1885297fc8a669799116bda55e10c4fa051f0f9d3bba06e5403413b62e26`；每 rep 前 /models 快照 4 件 sha 全等 `aa21491a7ec7b7a3276451dcd581b15404bb00370999ed5f2805c67b3912a9a1`；探针 2/2 可用；binding 经 binding-manifest.json、`check_binding()` 与 `input_binding` 留痕（R-02 更正：逐行记录无 `binding_id` 字段）；L1 独立重建 v7 提示 102/102 逐字节一致、逆替换回 v6 提示 102/102 逐字节相等。
- **派生与 provenance 留痕**：派生题次 15（5 题×3 rep；`prefilled_fields` 合计 27 项、changed 15 项：PUB-20 9、SYN-08 6）；87 非派生题次 `prefilled_fields=[]` 且两份 slots 逐字节相同；`input_binding.prompt_provenance_replaced` 102/102、`postmerge_provenance_overridden` 102/102；merge/pm_check 未改。
- **T5/H5**：机械 PASS 后构建 v7 盲评包 **N=34**（37 文件、去标识、自检 PASS、`round157-artifacts/package-manifest-v7.sha256` sha256 `e4fa99ac9834d1a4101c677982113499c794863b070f5284683f3c254ba07dd6`；封存映射 round157-artifacts/h5-sealed/blind-review-mapping-v7.private.json 仅留 sha `d1b1055f39d819eae5511da998b58cdf155e48283d61b600335ed26780a8bcf8`）；新种子 `20261225`；**未派发、未评审、不预判 H5**；H5 待人类责任方指定两位独立评审方＋第三仲裁人。
- **核收与复核**：PM 核收 round157-artifacts/pm-acceptance-r157.md（sha256 `2e556452266eb001ec497fe809bdaf12d7b5589d5d3c42daa209c60b62ed236c`，V1–V10 全项相符）；L1 非同源复核 round157-artifacts/d6v7-run-l1-review.md（仓库外，sha256 `1a9e9ed7bcdfd8594d5eaf45cb9fa17a0ba252355cbfd2d2c00247b72ecfdfea`，复核基线 `1f723df1063e8479a8693bdf22056f413bce4628`，结论『PASS-WITH-NOTES』，阻塞 0、非阻塞发现 5 项：R-01 PM 留痕文档 HEAD 少写两位（38 位非法 sha；正确 40 位 `1f723df1063e8479a8693bdf22056f413bce4628`，已在 pm-acceptance-r157-l1.md 更正，原留痕不改）；R-02 执行报告 §4「每行留痕 `binding_id`」表述不准确（102 行记录无该字段；binding 落痕于 binding-manifest、`check_binding()` 与 `input_binding`）；R-03 `round157-runner/` 旧侧车 `runner-manifest.json.sha256`（`4177d8e5…`，9 文件旧版）为残留、登记 superseded（现行 `runner-manifest.sha256`＝`d50d2c64…` 与实际一致）；R-04 `evidence-manifest.sha256` 含 4 个 `__pycache__/*.pyc`（哈希一致、504/504 OK；后续清单排除）；R-05 L1 报告所引「执行报告 §6/§8 披露 H4 provenance p95≤5s 尚未采集」在报告/执行单/冻结协议均检索不到（引文失准），实质（H5 未派发、无回收件）成立，冻结协议不设 p95 指标、不新增）；PM L1 核收 round157-artifacts/pm-acceptance-r157-l1.md（sha256 `bd03292117e189b2ce4d57818391ee9494cdb28c3a015743c8b05dcc22d6e3e9`）；观察项均不阻塞、不改冻结协议与 v7 数值、不改本轮证据与盲评包。
- **节律与偏差**：两份早期误报 STOP（`round157-artifacts/STOP-spec-v7.json.superseded-false-positive` 22:51:38、`STOP-preflight-v7.json.superseded-false-positive` 22:56:40；初版检查脚本在中文 locale 解析 `sha256sum -c` 输出误报）原始字节保留并改名登记作废，修正 `LC_ALL=C` 后 t1-spec-check 63/63、preflight 64/64 全 PASS（22:57:00），T3 于 22:57:17 启动，无真实停点；runner-manifest 9→11 文件后补登记（不影响 T3/T4 语义与 binding 冻结）。
- **非宣称**：**D6 未验收**；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；**T-256 保持 `open`**（待人类责任方指定两位独立 H5 评审方＋第三仲裁人、H5≥70% 达标及验收登记后才可关闭）；v1–v6 不拼接（T-150）；v7 与 v6 不可比；机械 PASS 为分层闸门数据事实、不是验收结论；§17 为冻结历史，其「待执行」由本节说明，不改 §17 正文。
- **登记载体**：`acceptance.json#/evaluation_d6v7`（`status=mechanical_passed_pending_h5`、`l1_review`、`h5` 封存待派发）；证据清单 `round157-artifacts/evidence-manifest.sha256`（sha256 `c5a1c899a541d4224b18cc44c4973df1e15053b97b304a5bce55bdf04e48fe1f`，504 条）；执行报告 round157-exec-report.md（sha256 `af21bf32f297bf5fb17b8ca34e15561272678d7c7f63bf80333b1a5ac5195283`）；本批执行单 round157-batch0278-signoff.md。

## 19. D6-v7 H5 正式盲评登记（批次 0282；双评审一致 34/34=100.00%≥70%；第三仲裁未启用；待人类验收）

- **执行与结果（第 157 轮，2026-12-26，仓库外证据轮、无提交）**：机械面达标后按冻结 h5_protocol 委派；人类责任方指定两位独立评审方（A＝契约—追溯向、B＝可用性—负例向；与执行方独立、彼此独立）＋第三仲裁人；同一 v7 盲评包（37 文件、N=34、seed 20261225；manifest e4fa99ac…、自检 169b29ad…）、同一冻结 rubric（22c313a5cd4b7a79149b1615080c8d1054db80e049eee6c76477e2788e9a1d08）、等权、三值口径；两评审各自独立盲评并回填同一空表 34 行。
- **双评与仲裁**：逐题逐项（34 题×H1–H4、H5、无法判断标记）204/204 格一致、分歧 0 题；按冻结 dual_review_arbitration「一致取一致值」；第三仲裁人未启用（收到 PM 无分歧通知后仅记录未作判定、未生成仲裁表）。
- **H5 结果**：H5 通过 34/34＝100.00% ≥ 70%（分母 34、output_invalid 0、无法判断 0）；诊断项 H1–H4 均 34/34；未达门槛题次 0。
- **回执与核收**：A 表 3c97ebc4…、A README de0d6dcf…；B 表 84ace6f7…、B README 0b08a050…（B README 侧车经 O-H5-1 重出后 -c OK，正文与判定未变）；PM 核收 pm-acceptance-h5-review-r157.md（0677676d…）、pm-acceptance-h5-arbitration-r157.md（a56fb4f5…）、pm-addendum-01-h5-status-and-oh5-1.md（7de9f025…）；盲评包 37/37 OK；封存映射 round157-artifacts/h5-sealed/blind-review-mapping-v7.private.json sha256 d1b1055f… 未解封（解封时点由人类责任方裁定）。
- **登记载体**：`acceptance.json#/evaluation_d6v7`（status=h5_passed_pending_acceptance；h5.status=reviewed_h5_passed；h5_result；h5_review_evidence）；本批执行单 task-briefs/round157-batch0282-h5-registration.md。
- **非宣称**：**D6 未验收**；H5 达标不等于 D6 验收（验收结论由人类责任方裁定并另行登记）；**C1 未达标声明**；**M6 未 closed**；**`v1.0.0` 不可发布**（T-154）；**T-256 保持 `open`**（待人类验收登记）；v1–v6 不拼接（T-150）；v7 与 v6 不可比；v6 终止登记不变；§18「待 H5」由本节说明，不改 §18 正文。

## 20. D6-v7 验收裁定与 T-256/T-154 关闭（批次 0284；人类责任方 2026-12-26 批准；v1.0.0 发布另批 0285）

- **授权原话**：「签收任务已反馈。若你确认条件已满足，我批准D6验收、关闭T-256、T-154。完善dist和文档后，可发布v1.0.0」。
- **条件核对（PM 实测）**：机械面分层闸门 PASS（D6a 硬条件 false_clean=0、召回 13/13；D6b 21/21；mechanical_pass=true；批次 0278 登记）；H5 双评一致 34/34＝100.00% ≥ 70%（分母 34、output_invalid 0、无法判断 0；批次 0282 登记）；评审方 A/B 独立、第三仲裁未启用（无分歧）；第 157 轮 run L1 PASS-WITH-NOTES（1a9e9ed7…）、H5 登记 L1 PASS（69da10c8…）；0283 签收（5bf365e6…）。
- **裁定**：D6-v7 **验收通过**（仅 v7 单次预注册；v1–v6 不拼接、v7 与 v6 不可比、v6 终止登记不变）。
- **关闭**：T-256（D6 验收治理）关闭；T-154（v1.0.0 发布门槛）关闭，发布由批次 0285 执行并另行验收。
- **不改变**：C1 未达标声明；M6 未 closed；`v1.0.0` 的发布执行与发布说明另批；D6-v6 终止登记。
- **登记载体**：`acceptance.json#/evaluation_d6v7`（status=accepted；acceptance 块）＋本节；本批执行单 task-briefs/round157-batch0284-d6v7-acceptance.md。
