# Artemis 项目地图

> 用途：下次接手/分析这个工程时，先读这一份，快速定位「东西在哪、怎么跑、怎么改」。
> 生成方式：对仓库做静态分析汇总（含文件行号依据）。**行号可能随代码演进而漂移，以文件内容为准。**
> 最后更新：2026-11-10

---

## 1. 这是什么

Artemis 是一个 **Android 移动端自主 Agent 框架**：给一句自然语言目标（goal），它通过「截屏 + 无障碍布局树」理解手机屏幕，用 LLM 决策，通过 ADB / 无障碍服务点击滑动，完成跨 App 的操作任务，最后产出结构化总结。

两个执行档位：

| 档位 | 形态 | 适用 |
|---|---|---|
| **Flash** | 单 Agent 反应式循环，无图 | 快、省 token，日常简单任务 |
| **Pro** | LangGraph 多 Agent 闭环（规划→感知→执行→校验→收敛） | 复杂/跨 App/需要质检的任务 |

技术栈：Python ≥3.12（uv 管理）+ LangGraph/LangChain 编排 + FastAPI 后端 + Angular 前端。

---

## 2. 顶层目录地图

| 路径 | 职责 |
|---|---|
| `artemis/` | **核心 Python 包**，全部业务逻辑。见 §3 |
| `apps/admin_console/` | FastAPI 后端（daemon 本体）：任务队列、会话、设备、媒体、系统接口。见 §6 |
| `apps/showcase_ui/` | Angular 前端（用户界面）。见 §7 |
| `config/artemis.jsonc` | 主配置：模型、节点、presets、agent 行为。见 §5 |
| `traces/` | 运行产物：截图、录屏、`data_engine.db`。见 §8 |
| `packages/artemis-client/` | 独立 SDK 包（pyproject 单独维护） |
| `packages/artemis-accessibility-helper/` | 桌面侧辅助：无障碍 Helper APK 构建（Gradle） |
| `mcp_server/` | MCP 协议服务，含后台任务、通知器（webhook/file/script/desktop）、设备工具 |
| `third_party/mobile_use/` | 第三方 vendored 代码，提供 `convergence` 节点与部分 SDK |
| `tests/` | `unit/` `integration/` `e2e/` `tools/` |
| `scripts/` | `install_deps.sh/ps1`、`run_ui.py`、`quality_ratchet.py` 等 |
| `playground/` | Docker 化部署实验（artemis_container / backend_manager / nginx_container） |
| `docs/` | **只有图片资源**（架构图、截图），无历史 Markdown 文档 —— 本文件为第一份工程文档 |
| `Dockerfile` / `Makefile` / `start.sh` / `launch-artemis-ui.bat` | 构建与启动入口 |
| `.artemis_server.json` / `.artemis_ipc_port` | 运行时状态文件（服务器信息、IPC 端口） |
| `.env` / `.env.example` | 环境变量（API Key、模型、并发等） |

---

## 3. `artemis/` 包内部结构

| 子包 | 职责 | 关键文件 |
|---|---|---|
| `agents/` | 各 Agent 实现（见 §4.3） | `planner/` `operator/` `checker/` `validator/` `explorer/` `flash/` `video_analyzer/` `outputter/` `diagnoser/` `log_analyzer/` `history_analyzer/` `summarizer/` `object_detector/` `image_processor/` |
| `graph/` | LangGraph 图与节点 | `graph.py`（图构建+校验+收敛）、`state.py`、`perception.py`、`checkpoints.py`、`visibility.py` |
| `config/` | 配置系统 | `settings.py`（env 加载）、`paths.py`（路径）、`llm.py`（模型路由）、`agent.py`（Agent 行为）、`constants.py`、`runtime.py` |
| `data_engine/` | 数据持久化引擎 | `engine.py`、`storage.py`（建表）、`models.py`、`trace.py`、`history_reader.py`、`context_vars.py` |
| `runtime/` | 运行时与进程管理 | `device_lock.py`、`device_pool.py`、`daemon_client.py`、`awake_service.py`、`awake_lease.py`、`supervisor.py`、`server_lifecycle.py`、`trace_store.py`、`cancel_requests.py`、`helper_manager.py`、`adb_endpoint.py` |
| `llm/` | LLM 调用层 | `router.py`、`schemas.py`、`structured.py`、`parser.py`、`reliability.py`、`fake_model.py` |
| `tools/` | Agent 可用工具（见 §4.4） | `index.py`、`tool_wrapper.py`、`base.py`、`command_tool.py`、`explorer_tool.py` … |
| `mcp/` | MCP action 层 | `action_server.py`、`action_executor.py`、`action_specs.py`、`adb_server.py`、`observation.py`、`xml_search_server.py` |
| `memory/` | 上下文与记忆压缩 | `step_memory.py`、`chunking.py`、`context_policy.py`、`transcript.py`、`step_capsule.md` |
| `controllers/` `drivers/` | 设备控制抽象（统一控制器、驱动工厂） | `unified_controller.py`、`controller_factory.py`、`drivers/factory.py` |
| `clients/` | 无障碍/截屏客户端 | `accessibility_client.py`、`screen_client_factory.py` |
| `platform/` | 跨平台（linux/darwin/windows）路径与行为 | `linux.py` 等 |
| `services/` | LLM 服务与 token 计量 | `llm.py`、`token_meter.py` |
| `telemetry/` | 追踪与回放 | `tracer.py`、`replay.py`、`models.py` |
| `core/` | 工具声明与失败定义、`diagnostics/` 探针 | `tool_declaration.py`、`tool_failure.py` |
| `utils/` | 通用工具 | `plan_grammar.py`（计划语法）、`video.py`（scrcpy 录制）、`image_diff.py`、`image_hash.py`、`ocr_api.py`、`ocr_xml_fusion.py`、`element_hit_test.py`、`notes.py`、`task_tree.py` |
| `interfaces/cli/` | 命令行入口 | `main.py` + `commands/*.py` |
| `sdk/` | SDK 构建入口 | `agent.py`、`run_outcome.py` |
| `resources/` | 打包内置资源 | `showcase_ui/`（预构建前端产物） |

---

## 4. 执行链路

### 4.1 图结构（Pro 模式）

构建位置：`artemis/graph/graph.py`（图装配约 948-1055 行）。

```
START → planner → CONVERGENCE
                    ↓
                 perception → operator → execution_check
                                            │
                    ┌───────────────────────┴──────────────────┐
                    ↓                                          ↓
            review_subgoals                            execute_decisions
                    │                                          ↓
                    └──────────────► CONVERGENCE ◄────────── validator → summarizer
                                          ↓
                                 [convergence_gate]
                    ┌─────────────────────┼──────────────────────┐
                    ↓                     ↓                      ↓
                continue            exit_settlement            end
              (→ perception)              ↓
                                 [exit_settlement_gate]
                                    ┌─────┴─────┐
                                    ↓           ↓
                                continue       end → END
```

**关键分支**（都在 `graph.py`）：
- `execution_check_edge`（约 484-491）：校验通过且有结构化决策 → `execute_decisions`；否则 → `review_subgoals`
- `convergence_gate`（约 872-945）：`assert_halt` → 退出结算；校验失败 → `continue` 重试；顶层子目标全完成 → 退出/结束
- `exit_settlement_gate`（约 479-481）

### 4.2 节点清单

| 节点 | 职责 | 文件 |
|---|---|---|
| `planner` | 目标分解、生成/更新任务计划 | `agents/planner/planner.py` |
| `perception` | 截屏 + 读无障碍 XML + 落盘去重 | `graph/perception.py` |
| `operator` | 看屏幕决定下一步动作（LLM 决策 + 工具调用） | `agents/operator/operator.py` |
| `execution_check` | 检查点收获、计划校验、步骤记录 | `graph/graph.py`（约 126-246） |
| `validator` | 动作执行 + 前置条件安全网（XML / 像素） | `agents/validator/` |
| `summarizer` | 步骤视觉摘要（M3 StepMemory） | `agents/summarizer/summarizer.py` |
| `convergence` | 并行分支汇聚 | `third_party/mobile_use/graph.py` |
| `exit_settlement` | 两阶段退出：结算 + 最终审查 | `graph/graph.py`（约 248-477） |

### 4.3 Flash vs Pro

| 维度 | Flash | Pro |
|---|---|---|
| 架构 | 单 Agent 反应式（`agents/flash/runner.py`），无图 | 完整 LangGraph 闭环 |
| 计划语法 | 轻量，无严格机器通道 | 完整语法校验（`plan_grammar.py`） |
| Validator / Checker | 无独立节点 | 完整（支持 `off/final/checkpoints/strict`） |
| Memory | 简化 | 完整（Transcript Ledger + L1/L2/L3 压缩，`memory/`） |
| 多 Agent 委员会 | 不支持 | 支持（`committee.enabled`） |
| 配置类 | `FlashProfileConfig`（`config/agent.py` 约 759-781） | `ProProfileConfig`（约 827-855） |

### 4.4 计划语法（`utils/plan_grammar.py`）

- 状态标记：`[ ]` 待办 / `[/]` 进行中 / `[x]` 完成 / `[!]` 阻塞
- 循环标记：`[Loop]`（有界迭代，带 Exit/Interval）/ `[Loop:continuous]`（无界持续监控）
- 校验行：`verify:`（失败触发修复）、`verify@end:`（退出时判定）、`assert:`（失败属合法结果）
- 缩进层级：0 缩进=顶层里程碑，2 空格=子目标，4 空格=子子目标
- 完整规范渲染：`render_plan_grammar_spec()`

**计划防篡改**（`graph/graph.py`，`check_plan_mutation_rejections` 等）：
- 嵌套子目标未完成，不允许顶层标记完成（约 522-531）
- `[Loop:continuous]` 在用户注入停止信号前**禁止标记完成或删除**（约 538-553）
- 检测"全文重写但状态没变"的无意义改动（约 558-575）
- 禁止模型写 `checker-` 前缀的 note（约 578-596）
- 被删除/改写的 `check` 行会被合并回来（约 653-692）

**外部停止通道**：`graph/perception.py`（约 75-92）读取 `injected_instruction.json`，其中 `release_loop: true` 会置位 `user_stop_requested` —— 这是唯一能合法终止 `[Loop:continuous]` 的路径。

> ⚠️ 重要认知：`[Loop:continuous]` **不是调度器**，它只约束"不许标完成"。循环速度由 agent 每轮决策决定，**每圈都会调用一次 LLM/VLM**。别用它做高频轮询。

### 4.5 Agent 清单（`artemis/agents/`）

| Agent | 作用 | Prompt 位置 |
|---|---|---|
| planner | 规划 | `planner/planner.json` |
| operator | 决策执行 | `operator/operator.json`、`operator/prompts.py` |
| validator | 执行 + 安全网校验 | `validator/*.py`（`precondition_xml.py`、`precondition_pixel.py` 等） |
| checker | 检查点审计 + 最终审查（**含 8 个 ADB 探针**，见 §4.6） | `checker/checker.json` |
| summarizer / flash summarizer | 步骤摘要 | `summarizer/`、`flash/summarizer.py` |
| explorer | UI 探索与元素定位 | `explorer/explorer.json` + `native_runner.py`/`universal_runner.py` |
| object_detector | 视觉坐标定位 | `object_detector/` |
| video_analyzer | 录屏时间线分析（**事后分析，非实时**） | `video_analyzer.py` + `video_analyzer.md` |
| image_processor | 图像裁剪分析 | `image_processor/` |
| diagnoser | 失败根因诊断 | `diagnoser/` |
| log_analyzer | 日志分析 | `log_analyzer/` |
| history_analyzer | 历史步骤分析 | `history_analyzer/` |
| outputter | 最终结构化报告合成 | `outputter/` |
| flash runner / context compressor | Flash 执行与压缩 | `flash/runner.py`、`flash/context_compressor.py` |

### 4.6 ADB 探针（低成本状态查询，无 LLM 开销）

`agents/checker/checker.py`（约 146-164）注册 8 个探针：

| 探针 | 命令 | 用途 |
|---|---|---|
| `notifications` | `dumpsys notification` | **看当前通知栏**（可做新消息检测） |
| `foreground` | `dumpsys activity activities` | 当前前台 App |
| `alarms` | `dumpsys alarm` | 系统定时器 |
| `battery` | `dumpsys battery` | 电量 |
| `setting` | `settings get <ns> <key>` | 系统设置 |
| `content` | `content query --uri <uri>` | Content Provider 查询 |
| `packages` | `pm list packages` | 已安装包 |
| `prop` | `getprop <key>` | 系统属性 |

输出上限 8000 字符。**这是做"定时/事件监控"时最省成本的原语。**

### 4.7 工具集（`artemis/tools/`）

| 类别 | 工具 |
|---|---|
| 笔记/草稿 | `save_note` `read_note` `list_notes` `update_note` `append_note`（`task_plan` 会被拦截走计划校验） |
| 历史 | `search_history` `replay_steps` `get_step_screenshot` |
| 设备 | `run_adb_command` `launch_app` `read_hierarchy` `manage_task` |
| 子 Agent | `ask_explorer` `ask_diagnoser` `ask_committee` `ask_image_processor` |
| 视觉 | `detect_objects` `video_analyzer` |
| 其他 | `wait_for_delay` `read_logs` `search_logs` |

注册方式：`tools/index.py` + `tool_wrapper.py`，经 `data_engine/trace.py` 包装后记录到 trace。

---

## 5. 配置系统

### 5.1 文件与优先级

优先级从高到低：
1. **环境变量**（运行时注入）
2. **`.env`**（`artemis/config/settings.py` 约 49-55，模块导入时即 `load_dotenv`）
3. **`config/artemis.jsonc`**（模型 / 节点 / presets）
4. **`artemis/config/*.py` 中的代码默认值**

`.env` 查找顺序：`ARTEMIS_APP_DIR/.env` > 仓库根 `.env`（`artemis/config/paths.py` 约 81-83）。

### 5.2 `config/artemis.jsonc` 结构

| 顶层键 | 作用 |
|---|---|
| `default` | 全局默认模型（provider / model / thinking_level / fallback） |
| `presets` | 预置模型档（gemini-flagship、gemini-flash、openai-gpt4o、cost-saving、local-ollama…） |
| `nodes` | 逐节点覆盖（planner / operator / checker / …） |
| `agent` | 运行时行为（flash / pro / memory / video_analyzer / outputter / checker 等开关） |

### 5.3 节点 → 模型映射（`artemis/config/llm.py`）

- `_expand_default_into_nodes()`（约 133-217）：把 `default` 展开到所有节点
  - Agent 节点：`planner` `summarizer` `operator` `operator_summarizer` `log_reader_sub_agent` `log_analyzer` `diagnoser` `checker` `planner_avatar` `history_analyzer_expert` `diagnoser_expert` `explorer`
  - Utils 节点：`outputter` `hopper` `video_analyzer` `object_detector`
  - **可选节点**（必须显式展开，否则 jsonc 覆盖会失效）：`history_analyzer` `validator_pixel_safety_net` `planner_validation` `output_analyzer`
- 未声明节点的兜底（`get_agent`）：`history_analyzer`→`operator`、`output_analyzer`→`log_analyzer`、`validator_pixel_safety_net`/`planner_validation`→`lightweight_judge_default()`
- 环境变量覆盖开关：`ARTEMIS_CHECKER_ENABLED` `ARTEMIS_COMMITTEE_ENABLED` `ARTEMIS_PLANNER_VALIDATION_ENABLED` `ARTEMIS_OUTPUTTER_ENABLED`

> 本项目当前实际配置：全链路（含 Flash、Pro、各 Judge 节点）统一为 `openai / Qwen3.8-27B`，`artemis.jsonc` 中已显式声明 `validator_pixel_safety_net` 与 `planner_validation`。

### 5.4 环境变量（部分，完整见 `.env.example`）

| 变量 | 作用 |
|---|---|
| `ARTEMIS_APP_DIR` / `ANTIGRAVITY_APP_DIR` | 应用数据目录（切换后会改变 traces/.env 位置） |
| `ARTEMIS_TRACES_DIR` | traces 目录覆盖 |
| `ARTEMIS_CONFIG_DIR` | 配置目录覆盖 |
| `ARTEMIS_CONCURRENCY_MODE` | `global`/`serial`=全局串行；`per_device`/`parallel`=每设备一条（默认） |
| `ARTEMIS_MAX_CONCURRENT_TASKS` | 全局并发上限（数字） |
| `ARTEMIS_KEEP_DEVICE_AWAKE` | 是否保持设备唤醒（默认开） |
| `ARTEMIS_EXPLORER_VERSION` | Explorer 档位覆盖 |
| `ARTEMIS_CANCEL_GRACE_SECONDS` / `ARTEMIS_CANCEL_POLL_SECONDS` | 取消任务的宽限期 / 轮询间隔 |
| `ARTEMIS_USE_FILE_API` | Explorer 走 file API |
| `ARTEMIS_ALLOW_REMOTE_ADB_CONFIGURATION` | 是否允许远程改 ADB 配置 |
| `ARTEMIS_SESSION_ID` / `ARTEMIS_TASK_INGRESS` | 会话与入口标记（子进程继承） |
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` | OpenAI 兼容端点（本项目指向自部署 vLLM） |
| `OCR_API_KEY` / `VISION_API_KEY` | OCR（默认未启用） |
| `ARTEMIS_DEBUG` / `KEEP_VIDEOS` | 调试模式（影响录屏清理） |

---

## 6. 后端：`apps/admin_console/`

### 6.1 文件分工

| 文件 | 职责 |
|---|---|
| `server.py` | FastAPI 应用装配、启动/关闭流程、SPA 静态托管 |
| `core/state.py` | 全局运行时状态（队列、活跃会话、唤醒事件、worker 引用） |
| `core/config.py` / `core/security.py` | 配置与安全 |
| `routers/*.py` | 路由（见 §6.3） |
| `services/task_queue_service.py` | **任务队列与调度核心**（约 1600+ 行） |
| `services/task_preset_catalog.py` | 任务预设目录 + 推荐引擎（与前端 `smart-tasks.data.ts` 是两份镜像数据） |
| `services/ipc_service.py` | 与 CLI/SDK 的进程间通信 |
| `services/model_service.py` | 模型配置读写 |
| `services/settings_service.py` | 控制台设置键值中心（`app_settings` 表，默认 `screen_off`） |
| `services/automation_store.py` | 自动化定义 CRUD（`automations` 表） |
| `services/automation_scheduler.py` | 自动化调度协程 + 探针轮询（见 §6.6） |
| `services/device_stream_service.py` | 设备实时画面流 |
| `services/media_service.py` / `worker_process_io.py` | 媒体与子进程 IO |
| `replay_manager.py` | 回放（录屏/步骤/轨迹切块） |
| `database/connection.py` | sqlite 连接（默认 `artemis.config.DB_PATH`，即 `traces/data_engine.db`） |
| `index.html` | Admin / Debug 控制台入口 |

### 6.2 启动流程（`server.py` 约 121-163）

```
写 server info → 启动保持唤醒服务 → 清理陈旧设备锁 → 预热 ADB 设备池
→ 归档旧回放 / 校验回放分块 → 清理孤儿会话（上次 running 标记为 failed）
→ 恢复孤儿录制 → 启动 IPC server → 创建 queue_worker 后台任务
→ 创建 automation_scheduler 后台任务（日志 `[Automation] Scheduler started.`）
```

关闭流程（约 164+）：广播 shutdown → 取消 worker → **停止 automation_scheduler** → 取消运行中任务 → 终止子进程 → 释放锁 → 清空队列 → 会话标记 cancelled → 停 IPC → 停唤醒服务。

### 6.3 API 全貌（约 60 个路由，按模块分组）

**任务（`tasks.py`）**
- `GET /api/tasks/presets`（按已装包推荐）、`GET /api/tasks/catalog`（全量 + app registry）
- `POST /api/run`（投递，支持 `goal` 或 `goals[]`、幂等 `session_id`）
- `GET /api/run/defaults`、`GET /api/devices`
- `POST /api/stop`（`all` / `session_id` / `device_id`）、`POST /api/resume`
- `GET /api/status`（含看门狗 `ensure_worker_running`）
- `GET /api/stream`、`GET /api/stream/{session_id}`

**会话（`sessions.py`）**
- `GET /api/sessions`、`/api/sessions/{id}`、`/usage`、`/tree`、`/background_tasks`、`/startup_progress`
- `POST /api/cleanup`（`clear_all_data`）、`POST /api/sessions/{id}/delete`

**步骤与轨迹（`steps.py`）**
- `GET /api/sessions/{id}/steps`、`/api/steps/{id}/traces`、`/api/traces/{id}`、`/api/traces/{id}/download`

**媒体（`media.py`）**
- `GET /images/{name}`、`/api/images/{name}`、`/videos/{path}`、`/api/sessions/{id}/video`
- `GET /api/sessions/{id}/plan|notes|checks`、`/local_file`
- `GET /admin`、`/debug`（开发者控制台）

**回放（`replay.py`）**
- `GET /api/replay/tools|config`、`/api/sessions/{id}/replay_steps`、`/steps/{n}/replay_traces`
- `POST /api/sessions/{id}/steps/{n}/replay`

**实时流（`stream.py`）**
- `GET /api/stream/device-live`、`/api/stream/device-state`

**系统（`system.py`）**
- `GET /readiness`、`/credentials`、`/model-config-env`、`/server-status`、`/settings`、`/adb/server`
- `POST /devices/select`、`/adb/restart|heal-keys|connect`、`/adb/server/connect|probe|local`
- `POST /credentials`、`/credentials/test`
- `POST /emulator/launch|stop|dismiss`、`GET /emulator/status`
- `POST /restart`、`POST /shutdown`
- `PUT /settings`（落库到 `app_settings`，扁平 JSON body：`{"screen_off": false, "ui.wifi_host": "..."}`）

**自动化（`automations.py`）** —— 定时任务 / 设备事件监控，定义持久化在 `automations` 表
- `GET /api/automations`（列表）、`POST /api/automations`（新建）
- `GET|PUT|DELETE /api/automations/{automation_id}`
- `POST /api/automations/{automation_id}/run-now`（立即投递一次，走任务队列）

### 6.4 任务队列语义（`services/task_queue_service.py`）

| 项 | 结论 |
|---|---|
| 多条任务 | `enqueue_tasks(goals: list[str], ...)`：**每条 goal 一个独立队列项**（约 1041 行） |
| 调度循环 | `queue_worker()`：每 0.3s 或被 `state.wake_event` 唤醒（约 351 行） |
| 调度策略 | **纯 FIFO，无优先级、无抢占** |
| 并发 | `_concurrency_limit()` → `DeviceExecutionLock.resolve_env_concurrency()`；默认 **0 = 每设备串行** |
| 暂停/恢复 | `PAUSE_FILE` 是否存在 = `state.is_paused`；`resume_task()` 删除该文件 |
| 停止 | `stop_tasks(clear_all / session_id / device_id)` |
| 看门狗 | `ensure_worker_running()`：worker 不存在或已结束就重建（约 330 行） |
| **持久化** | ❌ **队列在内存**（`state.queue_items`），重启即丢；DB 里只留会话历史 |
| **时间调度** | ❌ 队列项无 `scheduled_at`，`_dispatch_pending_tasks` 只看 `status == "pending"` |

### 6.5 设备锁（`artemis/runtime/device_lock.py`）

- 默认**设备级锁**：同设备同时只跑一个任务；不同设备可并行
- 可通过 `lock_scope` / `ARTEMIS_ADB_ENDPOINT_ID` 区分端点
- `ARTEMIS_CONCURRENCY_MODE=global` → 全局串行（`resolve_env_concurrency()` 约 586 行）
- 无优先级、无抢占；运行中的任务只能被 `stop_tasks()` 主动停止

### 6.6 自动化调度协程（`services/automation_scheduler.py`）

与 `queue_worker` 并列，在 `server.py` 的 `on_startup()` 里以 `asyncio.create_task` 启动（`on_shutdown()` 里 `await automation_scheduler.stop()`）。每 15s 一次 tick，只处理 `enabled` 的记录：

| 触发类型 | 语义 | 到点行为 |
|---|---|---|
| `daily` | `times: ["03:00","05:00"]`（支持多个时间点）+ 可选 `weekdays: [1..7]` | 到点投递 agent 短任务 |
| `interval` | `minutes: N`，每 N 分钟一次 | 到点投递 agent 短任务 |
| `watch` | `probe`（`notifications`/`foreground`/`alarms`/`battery`/`packages`/`setting`/`content`/`prop`）+ `pattern` 正则 + `poll_seconds` + `cooldown_seconds` | **adb 探针轮询（零 LLM 成本）**，正则命中才投递 |

- 投递前查 `DeviceExecutionLock.get_active_owners()`，**设备忙则跳过本次**（自动化让路给人工任务）
- `next_run_at` 落库，重启后不丢；`last_run_at` / `last_status` / `last_error` / `last_run_session_id` 回写
- 探针参数（`setting` 的 namespace/key、`content` 的 uri）走白名单正则校验，非法直接 `ValueError`（`build_probe_argv`）
- `daily` 的 `times` 必须是 `00:00`–`23:59`；`PUT/POST /api/automations` 会拒绝越界值
- 设计要点：**不用 `[Loop:continuous]` 长跑 agent 做监控**（每圈烧一次 LLM 且独占设备），改成 daemon 侧探针轮询 + 命中才投递

---

## 7. 前端：`apps/showcase_ui/`

### 7.1 技术形态

- **Angular 22.1.4**，`@angular/build:application` 构建器
- 全部 **standalone 组件** + **Signals** + `inject()` + `ChangeDetectionStrategy.OnPush`
- 模板用新控制流语法（`@if` / `@for` / `@switch`）
- **自研运行时 i18n**（中/英），见 §7.6。未使用 `@angular/localize` / ngx-translate

### 7.2 路由与导航

`app.routes.ts`：

| 路径 | 组件 |
|---|---|
| `` | `pages/home/home.component` |
| `workspace` | `pages/workspace/workspace.component` |
| `automations` | `pages/automations/automations.component` |
| `check` | `pages/legacy-workspace/legacy-workspace.component`（导航里未暴露） |
| `**` | 重定向到 `` |

`app.component.html` 只有一行结构：`<app-nav-switcher>` + `<router-outlet>`。

导航 `components/nav-switcher/nav-switcher.component.ts`（**内联模板**）有三个 tab：`New / Home`、`Workspace`、`Automations`。语言切换已移入首页「系统设置与前置条件」的「界面与运行偏好」卡片。

### 7.3 页面与组件

| 文件 | 行数（约） | 说明 |
|---|---|---|
| `pages/home/home.component.html` | 2103 | 主界面：任务输入、Recommended Tasks、系统诊断、模型配置 |
| `components/agent-stream/agent-stream.component.html` | 1426 | 执行流、任务队列、笔记计划 |
| `components/chat-interface/` | 379 | 聊天式交互 |
| `components/floating-video-player/` | 433 | 实时画面 / 录屏回放 / 分步回放 |
| `components/legacy-agent-stream/` | 130 | 旧的日志式执行流 |
| `pages/workspace/workspace.component.html` | 201 | 工作台：当前任务 + 历史 |
| `pages/automations/` | 约 900 | 自动化：定时任务 / 事件监控 CRUD + 立即执行 |
| `services/settings.service.ts` | 107 | 读写 `GET/PUT /api/system/settings`（400ms 防抖合并 + 保存状态） |
| `components/nav-switcher/` | 51 | 顶部导航 |

### 7.4 任务推荐数据（Recommended Tasks）

- 结构定义：`core/data/smart-tasks.data.ts` → `SmartSuggestion { id, title, description, goal, profile, category, tag, apps, requiredPackages, matchMode, priority }`
- 分类枚举 `SuggestionCategory`：`all | flash | pro | cross_app | monitor`（**已有 `monitor`**）
- 任务库 `SMART_TASK_LIBRARY`：**13 条**；`APP_REGISTRY`：**30 个包**（含 `com.tencent.mm` 微信、`com.xingin.xhs` 小红书；**不含钉钉/飞书/QQ/Telegram/Slack/X**）
- 推荐逻辑：`core/services/task-recommendation.service.ts` —— 按设备已装包打分排序 + 按分类过滤 + 轮换
- **点击行为**：`home.component.ts` 的 `applySuggestion()` 只是把 goal 回填到输入框并切换 profile，**不直接执行**

> ⚠️ 后端 `services/task_preset_catalog.py` 有**一份逐字相同的镜像数据**（13 条 + 30 包）。加新 App 需改两处。

### 7.5 构建与服务路径

- 构建输出：`apps/showcase_ui/dist/frontend/browser/`（`angular.json` 的 `outputPath` 为 `dist/frontend`）
- 后端托管优先级（`server.py` `_get_showcase_dist()` 约 245-260）：
  1. `apps/showcase_ui/dist/frontend/browser`
  2. `apps/showcase_ui/dist/browser` / `dist/frontend` / `dist`
  3. 打包内置：`artemis/resources/showcase_ui/`（**另一份旧构建产物，hash 不同**）
- SPA 兜底路由：`GET /{full_path:path}`，但 `api/`、`images/`、`videos/`、`docs`、`openapi.json`、`redoc` 除外；`admin`/`debug` 走另一套控制台 HTML

**改前端后必须 `npm run build`（或 `make build-ui`），否则服务的是旧产物。**

### 7.6 自研 i18n（中/英）

目录：`src/app/core/i18n/`

| 文件 | 作用 |
|---|---|
| `i18n.types.ts` | `AppLang = 'zh' \| 'en'`、`MessageDict = Record<string, string>` |
| `i18n.service.ts` | 运行时核心：`lang` signal、`isZh`、`t(key, params?)`、`has(key)`、`setLang`、`toggleLang` |
| `locales/zh/index.ts`、`locales/en/index.ts` | 汇总入口，逐模块 spread |
| `locales/{zh,en}/common.ts` | 通用词（确认/取消/保存/删除/刷新…） |
| `locales/{zh,en}/nav.ts` | 顶部导航 |
| `locales/{zh,en}/home.ts` | 首页 |
| `locales/{zh,en}/stream.ts` | 执行流 / 日志流 / 启动进度 / LLM 重试 / 校验卡 |
| `locales/{zh,en}/workspace.ts` | 工作台 |
| `locales/{zh,en}/chat.ts` | 聊天面板 |
| `locales/{zh,en}/video.ts` | 视频播放器 / 录像回放 |
| `locales/{zh,en}/tasks.ts` | 推荐任务库文案 + 应用名（按 id / 包名索引） |
| `locales/{zh,en}/settings.ts` | 设置页「界面与运行偏好」（语言、息屏、保存状态） |
| `locales/{zh,en}/automations.ts` | 自动化页（列表、触发方式、表单、状态、探针名） |

约定：
- 组件内 `protected readonly i18n = inject(I18nService);`，模板 `{{ i18n.t('home.xxx') }}`
- 导入路径：从 `src/app/components/<x>/` 或 `src/app/pages/<x>/` 都是 `../../core/i18n/i18n.service`
- 带参：字典写 `'stream.foo': '共 {count} 条'`，调用 `i18n.t('stream.foo', { count: n })`（`null/undefined` 渲染为空串）
- **数据驱动文案**（任务库的 title/description/tag、应用名、调参档位）：数据里保留英文原文作为回退，渲染时用组件方法 `i18n.has(key) ? i18n.t(key) : 原值`
- **中英键必须一一对应**；新增模块在 `locales/{zh,en}/` 各建一个文件后再到对应 `index.ts` spread
- 语言选择存 `localStorage['artemis.lang']`，默认 `zh`；切换入口在首页「界面与运行偏好」卡片（**已从顶部导航移除**）
- **后端产生的运行时文案仍是英文**（如 emulator `stage_message`、backend switch 提示）——前端已尽量用枚举/状态映射成本地文案，剩余属已知缺口

校验命令（在 `apps/showcase_ui` 下）：

```bash
cd src/app/core/i18n/locales && for L in zh en; do \
  grep -rhoP "^\s*'[^']+':" $L | sed "s/^[[:space:]]*'//; s/':$//" | sort > /tmp/$L.keys; done; \
comm -3 /tmp/zh.keys /tmp/en.keys; uniq -d /tmp/zh.keys
```

---

## 8. 数据存储

### 8.1 路径约定（`artemis/config/paths.py`）

| 内容 | 位置 |
|---|---|
| 仓库根 | `ROOT_DIR`（= `artemis/` 的上两级） |
| 配置目录 | `ROOT_DIR/config` |
| traces 根 | `ARTEMIS_TRACES_DIR` > `ARTEMIS_APP_DIR/traces` > `ROOT_DIR/traces` |
| 截图 | `<traces>/images/` |
| 录屏 | `<traces>/<session 目录>/recording.mp4` + `recording.json` |
| 步骤数据 | `<traces>/<session 目录>/steps.json` |
| 数据库 | `<traces>/data_engine.db` |
| 回放目录 | `<traces>/replay/` |
| 暂停标记 | `<app_dir 或 ROOT_DIR>/PAUSE_FILE` |
| 运行时文件 | `.artemis_server.json`、`.artemis_ipc_port`（仓库根） |

### 8.2 数据库表（`artemis/data_engine/storage.py` 约 101-262）

| 表 | 关键字段 |
|---|---|
| `sessions` | `session_id` `initial_goal` `start_time` `end_time` `status` `device_info` `video_filepath` `pid` |
| `images` | `image_name`(主键=SHA-256) `timestamp` `ocr_result` `ui_tree` `extra_metadata` |
| `steps` | `step_id` `session_id` `step_number` `pre_image_name` `post_image_name` `summary` `action_taken` `operator_raw_thinking` `last_execution_result` |
| `traces` | `trace_id` `session_id` `step_id` `parent_trace_id` `type` `name` `duration` `status` `payload` |
| `failed_outputs` | 模型输出解析失败留档（`model_name` `prompt` `raw_output` `error_message`） |
| `background_tasks` | `task_id` `session_id` `summary` `status` `start_time` `end_time` `trace_id` `logs`（**当前无写入方，属遗留**） |
| `history_chunks` | 历史压缩分块（`band1/2/3` `rendered_text` `subgoal_hash`） |
| `video_recordings` | `video_id` `session_id` `device_id` `local_video_path` `status` `error` |
| `video_analysis_segments` / `video_analysis_observations` | video_analyzer 的中间黑板表（`agents/video_analyzer/blackboard.py`） |
| `app_settings` | 控制台设置键值（`key` 主键、`value` JSON 文本、`updated_at`）；`services/settings_service.py` 读写，默认 `{"screen_off": true}` |
| `automations` | 自动化定义（`automation_id` 主键、`name` `enabled` `trigger_type` `trigger_config`(JSON) `goal` `profile` `device_serial` `next_run_at` `last_run_at` `last_status` `last_error` `last_run_session_id`）；`services/automation_store.py` 读写 |

> 建表语句在 `artemis/data_engine/storage.py::_init_db()`，`app_settings` / `automations` 走 `CREATE TABLE IF NOT EXISTS`，老库自动补齐。

### 8.3 截图与录屏

- **截图去重**：文件名 = 截图内容 **SHA-256**（`graph/perception.py` 约 196-217），同一画面只存一份
- **录屏**：`artemis/utils/video.py` 调 **scrcpy** 录制；是否加 `--turn-screen-off`（任务期间物理息屏但保留识屏/点击/录制）由设置项 `screen_off` 决定（`build_scrcpy_record_command(turn_screen_off=...)`，默认由 `ARTEMIS_SCREEN_OFF` 环境变量回退，默认 `true`）
- **清理**：录屏**不会自动删**；`agents/video_analyzer/video_analyzer.py` 的 `_cleanup_universal_resources()` 只清临时文件；`KEEP_VIDEOS` / `ARTEMIS_DEBUG` 时跳过清理
- 手动清理入口：`POST /api/cleanup`（全清）、`POST /api/sessions/{id}/delete`

### 8.4 感知链路

截屏 → （可选 OCR，默认未配置，仅记 debug 日志）→ XML 布局树 → `fuse_ocr_with_xml` 融合 → 异步落盘。
**默认感知 = VLM（截图喂模型）+ 无障碍 XML 布局树**，OCR 需 `OCR_API_KEY`。

---

## 9. 运行方式

### 9.1 入口

`pyproject.toml`：

```toml
[project.scripts]
artemis = "artemis.interfaces.cli.main:cli"
artemis-admin = "apps.admin_console.server:main"
```

### 9.2 常用命令

| 命令 | 说明 |
|---|---|
| `uv run artemis ui` | 启动 daemon + 前端；`--host` `--port` `--open/--no-open` `--reload` `--restart` `--standalone` |
| `uv run artemis run "<goal>"` | 投递单个任务（走 daemon）；加 `--standalone` 绕过 daemon 本地直跑 |
| `uv run artemis batch` | 批量任务序列 |
| `uv run artemis doctor` | 环境/设备/工具链诊断 |
| `uv run artemis helper` | 管理设备端 Accessibility Helper APK |
| `uv run artemis trace` | 查看执行轨迹 |
| `uv run artemis restart/stop/status` | daemon 生命周期 |
| `make ui` / `make start` / `make test` / `make lint` / `make build-ui` | Makefile 封装 |

### 9.3 Daemon 模式 vs Standalone

- **Daemon 模式**（默认）：CLI/前端把任务投给 `http://<host>:8000`，由 `task_queue_service` 排队、`asyncio.create_subprocess_exec` 派生 worker 子进程执行
- **Standalone 模式**（`--standalone` 或 `ARTEMIS_STANDALONE=1`）：跳过 daemon，本地直接跑，用于调试
- CLI 通过 `artemis/runtime/daemon_client.py` 通信，端口/IPC 信息写在 `.artemis_ipc_port`、`.artemis_server.json`

### 9.4 测试

pytest 默认只跑 `tests/unit` + `tests/tools` + `packages/artemis-client/tests`；`integration` / `e2e` / `android` / `cloud` / `manual` 标记的默认排除。

| 命令 | 覆盖 |
|---|---|
| `pytest` / `make test` | 无设备确定性测试 |
| `make test-integration` | 需模型凭证 |
| `make test-device` | 需 Android 设备 / 模拟器 |

---

## 10. 已知约束与踩过的坑

### 环境与运行

- **daemon 必须前台驻留**：用 `nohup setsid ... &` 孤儿化启动会导致派生的 worker 在挂载无障碍服务时 **SIGSEGV (-11)**。需要后台化就用 systemd 托管，别用 nohup。
- 无人值守场景（定时任务等）**必须 systemd 托管 daemon**，否则 SSH 断开即停，且崩溃不自恢复。
- 停止进程用 `pkill -f "[a]rtemis ui"`（非自匹配模式），否则会误杀执行命令的 shell。
- Android USB 真机调试**原生运行**，不要 Docker；需 `android-udev-rules` + 用户加入 `plugdev` 组。
- Windows 建的 `.venv` 在 Linux 不可用，需删除重建。
- `adb` 显示 `unauthorized` 需手机端确认授权弹窗。

### 能力边界

- **任务队列不跨重启**：daemon 重启后队列清空，需重新投递或手动 Resume。
- **无内置定时调度**：系统里没有任何 cron/scheduler 实现，定时需外部触发（或改造，见 §11）。
- **无优先级/抢占**：FIFO，运行中任务只能强停。
- **同设备串行**：一个长跑任务会独占设备，后续任务只排队。
- 系统无内置 cron，前端无 i18n，`background_tasks` 表无写入方。

### 存储

- 录屏文件大（单条约 20MB）且**不自动清理**，需定期 `POST /api/cleanup` 或手动删 `traces/`。
- 截图按 SHA-256 去重，增长相对温和；`data_engine.db` 会随会话增多而增长。

### 感知

- `dumpsys display` 的 `Display State` 在部分 ROM 上不可靠（恒报 ON），判断息屏要用 scrcpy server 日志 / `screencap` 帧亮度 / 背光 `mBrightnessState`。
- `dumpsys notification` 只能看到**当前通知栏还留着**的通知，用户划掉即丢失。

---

## 11. 已完成的改造

### 11.1 界面中文化（已完成）

- 自研 i18n（`core/i18n/`）已覆盖：首页、工作台、执行流、聊天、视频、推荐任务库、导航、自动化页、设置页
- **zh / en 键各 809 条，零差异**（校验脚本见 §7.6）
- **数据驱动文案**（`SMART_TASK_LIBRARY` / `task_preset_catalog.py` 的 `title/description/tag`、`APP_REGISTRY` 的 App 名）已按 id / 包名建字典，渲染时 `i18n.has(key) ? i18n.t(key) : 原值`
- 语言切换入口在首页「系统设置与前置条件 → 界面与运行偏好」卡片（已从顶部导航移除）
- 改完必须 `npm run build`，注意服务端优先读源码 `dist`、回退内置 `resources/showcase_ui`
- **剩余缺口**：后端下发的运行时文案（emulator `stage_message`、backend switch 提示等）仍是英文；`workspace.component.html` 里 `Flash` / `Pro` 为品牌名，保留英文

### 11.2 自动化模块（定时任务 / 持续监控，已实现）

落地形态（详见 §6.3 / §6.6）：

| 需求 | 实现 |
|---|---|
| 多条任务并存 | `enqueue_tasks(goals: list)` + FIFO 队列 |
| 到点投递 | `services/automation_scheduler.py`，`server.py` startup 挂 `asyncio.create_task` |
| 任务定义持久化 | `automations` 表（复用 `traces/data_engine.db`），`services/automation_store.py` CRUD |
| 事件检测（新消息） | `checker` 的 `notifications` / `foreground` / `alarms` / `battery` / `packages` 等探针（零 LLM 成本） |
| 停止长跑任务 | `POST /api/stop` + `injected_instruction.json` 的 `release_loop` |
| 设备忙时让路 | 投递前查 `DeviceExecutionLock.get_active_owners()` |
| 前端入口 | 路由 `/automations` + `nav-switcher` 加 tab + `locales/{zh,en}/automations.ts` |

控制台设置（用户要求「至少数据要保留」）：`app_settings` 表 + `GET/PUT /api/system/settings`，前端 `services/settings.service.ts` 防抖自动保存（含页签位置、输入框内容、语言、息屏开关），带「保存中 / 已保存」状态提示，**不设独立保存按钮**。

**核心设计**：监控不用 `[Loop:continuous]` 长跑 agent（每圈烧一次 LLM 且独占设备），改为 **daemon 侧探针轮询（adb，零成本）+ 命中后才投递 agent 短任务**。

### 11.3 待办

- 微信消息监控（依赖 `notifications` 探针 + 文本识别，暂缓）

---

## 12. 快速定位表

| 我想… | 去哪 |
|---|---|
| 改模型 / 节点配置 | `config/artemis.jsonc` → `artemis/config/llm.py` |
| 改 Agent 行为 | `artemis/agents/<agent>/`（`.json` 是 prompt/配置） |
| 改执行流程 / 加节点 | `artemis/graph/graph.py` |
| 改计划语法 / 校验规则 | `artemis/utils/plan_grammar.py`、`graph/graph.py` 的 reject 逻辑 |
| 改任务队列 / 并发 | `apps/admin_console/services/task_queue_service.py`、`artemis/runtime/device_lock.py` |
| 加后端接口 | `apps/admin_console/routers/*.py` |
| 加预设任务 | `services/task_preset_catalog.py` **+** 前端 `core/data/smart-tasks.data.ts`（两份） |
| 改界面 | `apps/showcase_ui/src/app/pages/`、`components/` |
| 加导航 tab | `components/nav-switcher/nav-switcher.component.ts` + `app.routes.ts` |
| 改定时任务 / 事件监控 | `services/automation_scheduler.py`、`automation_store.py`、前端 `pages/automations/` |
| 加一个持久化设置项 | `services/settings_service.py`（后端）+ `services/settings.service.ts` + 首页 `settingsPatch`（前端） |
| 加中英文文案 | `core/i18n/locales/{zh,en}/<模块>.ts` + 对应 `index.ts`（两边都要加） |
| 改数据库表 | `artemis/data_engine/storage.py` |
| 改截图 / 录屏 | `artemis/utils/video.py`、`artemis/graph/perception.py` |
| 改感知链路 | `artemis/graph/perception.py` |
