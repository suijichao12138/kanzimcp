# Deployer MCP 接入方案

> 版本：v1.1（2026-12-01）｜状态：✅ 全部实施完成（阶段 1-4）
> 目标：给 deployer 增加 MCP server，让其他 AI 可以接入 —— 一条**管理连接**（升级/部署/管理）+ 一条**用户连接**（使用部署的工具）。
>
> **实施状态**
> - ✅ 阶段 1（2026-12-01）：`mcp/` 骨架（protocol/transport/registry/auth）+ admin 核心 8 工具（status/check_update/upgrade/deploy/restart/task_status/logs/env），真实 HTTP 链路测试通过；
> - ✅ 阶段 2（2026-12-01）：user 工具集 10 个（代码检查 7 + 产物下载 2 + 任务查询 1）+ 任务 owner 隔离（user 只能查自己触发的任务），端到端测试通过；
> - ✅ 阶段 3（2026-12-01）：admin 补齐到 21 个工具（配置页/设置页/技能/产物编译/工具部署/通知测试）+ token 管理网页（/api/mcp + /api/mcp/reset，一键重置自动复制）+ 使用手册「五、MCP 接入」章节 + build.bat 加 --hidden-import mcp + 版本 1.1.0；
> - ⏳ 阶段 4（预留）：SSE 推送、更多工具注册（按 4.3 扩展机制）—— 当前 Streamable HTTP 仅 POST 模式，多数客户端可用。
>
> **提交链**：`b5082d7`（阶段1）→ `35aafd3`（阶段2）→ `326aaee`（阶段3）→ `9496665`（gitignore 修复）。

---

## 1. 背景与目标

**现状**：deployer 只有网页控制台（HTTP 9100 + Basic Auth），所有操作（部署、升级、配置、代码检查）都靠人打开浏览器点按钮。AI 无法直接驱动。

**目标**：
1. deployer 内置一个 **MCP Server**（Model Context Protocol），对外提供标准 MCP 端点；
2. **双连接双角色**：
   - **管理连接（admin）**：升级部署、管理部署的东西（组件、配置、日志、产物、技能）；
   - **用户连接（user）**：使用部署好的工具 —— 目前只有代码检查工具（cppCheck），**架构上要支持后续增加其他工具**。
3. 保持 deployer 的既有约束：**零第三方依赖（Python 标准库）**、常驻 Windows、局域网访问、随 deployer 一起打包（不加新 exe）。

---

## 2. 现状梳理（deployer 现有能力）

deployer 是自研 ThreadingHTTPServer + JSON 接口（`web/server.py` 路由 → `web/api.py` / `web/scan_api.py` / `web/skills_api.py`），后台长任务走 `web/tasks.py`（task_id + 轮询）。

| 模块 | 能力 | 归属 |
|---|---|---|
| `web/api.py` | status / check_update / upgrade / deploy_now / restart / config_get / config_put / wizard / env / logs / test_notify / artifacts（build/download）/ restart_self | 管理 |
| `web/scan_api.py` | project create / upload / scan / deploy_tool / delete / detail / list_all / report | 工具（代码检查） |
| `web/skills_api.py` | skills list / upload / download / delete / edit / get | 管理（技能） |
| `web/tasks.py` | 后台任务（升级/部署/扫描/构建）task_id 轮询 | 共用 |

> 关键结论：**deployer 的所有能力已经是一层「函数式 API」**（`fn(ctx, body) -> (code, out)`）。MCP 只是把这层函数包成标准协议暴露出去，**不动现有代码**，风险很小。

---

## 3. 总体设计

### 3.1 双连接模型

| | 管理连接（admin） | 用户连接（user） |
|---|---|---|
| MCP 端点 | `POST /mcp/admin` | `POST /mcp/tools` |
| 认证 | `Authorization: Bearer <admin_token>`（**单 token**） | `Authorization: Bearer <用户token>`（**多用户，每用户独立 token**） |
| 能力 | **全部管理能力**：升级/部署/重启、配置页（4 个配置文件）、设置页（更新源/管理页面/飞书通知）、**部署所有工具**（代码检查工具、编译产物）、日志、技能管理、环境自检 | **纯使用**：代码检查（建工程/传代码/扫描/取报告）、**下载已编译产物**（nlp_worker / 插件）、查**自己触发的**任务 |
| token 泄露影响 | 高（能动部署、改配置） | 低（只能用工具和下载已编译产物，不能部署/编译/改配置） |
| 典型客户端 | 老隋的 AI 助手 / OpenClaw | 多个开发同学的 AI（每人一个 token） |

> **权限铁律（老隋 2026-12-01 明确）**：
> 1. **所有工具的部署只有管理员能做** —— 用户连接不能部署/更新任何工具（代码检查工具、产物编译都不行）；
> 2. **用户可以下载 nlp_worker 和插件** —— 但只限于下载**已编译好的**产物，编译动作本身是管理行为；
> 3. **管理员还需要能设置配置页和设置页的所有内容** —— 配置页（4 个配置文件读写）+ 设置页（更新源/管理页面/飞书通知）；
> 4. **多用户**：用户连接不只是一个 token，而是多个用户（每个独立 token），工具不只有一个人在用；
> 5. **管理 token 不在网页重置** —— 网页被攻破也不能直接接管 MCP；重置只能走部署机命令行 `kanzi-deployer.exe --mcp-reset-admin`。

**为什么分开**：权限最小化 —— 用户连接即使 token 泄露也不能升级/重启/改配置，只能调用部署好的工具；后续给不同团队发 token 也只需发 user_token。

### 3.2 传输协议：MCP Streamable HTTP

- 采用 MCP 规范 **2025-06-18 Streamable HTTP**（现役标准，Claude Desktop / Cursor / Copilot / OpenClaw 均支持）。
- **复用 deployer 现有 9100 端口**，按路径区分：`/mcp/admin`、`/mcp/tools`，不新增端口、不打洞。
- 每个端点两种方法：
  - `POST /mcp/xxx`：JSON-RPC 2.0 请求（initialize / tools/list / tools/call / ping），响应直接返回 JSON；
  - `GET /mcp/xxx`：SSE 事件流（服务端推送，供需要通知的客户端；可选实现）。
- 不用 stdio：deployer 常驻 Windows，AI 远程接入必须走 HTTP。
- 不用旧版 HTTP+SSE 双端点（`/sse` + `/messages`）：已废弃，主流客户端都迁移到单端点 Streamable HTTP。

### 3.3 认证

- 两个独立 Bearer token：`admin_token` / `user_token`。
- 首次启动自动生成（`secrets.token_urlsafe(24)`），**启动日志打印** + 网页「MCP 接入」页显示/一键重置。
- 存储：SHA-256 哈希（对齐现有 `auth.py` 的密码哈希方式），明文不进配置文件。
- `/mcp*` 路径**不走网页 Basic Auth**，独立认证逻辑（避免把网页密码暴露给 AI 客户端）。
- 配置段（`deployer_config.json` 新增，不入 git）：

```json
{
  "mcp": {
    "enabled": true,
    "admin_token_sha256": "",
    "user_token_sha256": ""
  }
}
```

---

## 4. 工具清单

### 4.1 管理连接（admin）—— 16 个工具

| 工具名 | 作用 | 对应现有函数 | 后台任务 |
|---|---|---|---|
| `deployer_status` | 整体状态（组件健康/版本/配置就绪/日志统计） | api.status | 否 |
| `deployer_check_update` | 检查远端新版本 | api.check_update | 否 |
| `deployer_upgrade` | 升级（tag 可空=最新）→ 返回 task_id | api.upgrade | ✅ |
| `deployer_deploy` | 首次/重新部署 → 返回 task_id | api.deploy_now | ✅ |
| `deployer_restart` | 重启组件（relay/http/feishu/all） | api.restart | 否 |
| `deployer_config_get / deployer_config_put` | **配置页**：读写 4 个配置文件（deployer/http/users/feishu，读时脱敏密钥） | api.config_get / config_put | 否 |
| `deployer_settings_get / deployer_settings_put` | **设置页**：更新源 / 管理页面（bind/端口/账号密码）/ 飞书通知 | api.wizard_get / wizard_put | 否 |
| `deployer_logs` | 查看日志（relay/http/feishu/deployer，行数可调） | api.logs_get | 否 |
| `deployer_env` | 环境自检（python/pyinstaller/git） | api.env_status | 否 |
| `deployer_artifact_build` | **编译产物**（nlp_worker / kzmcp_plugin / cppcheck_tool）→ task_id（仅管理员可编译） | api.artifact_build | ✅ |
| `scan_project_deploy_tool` | **部署/更新代码检查工具** → task_id（仅管理员可部署） | scan_api.start_deploy | ✅ |
| `deployer_skills_list / skills_upload / skills_delete / skills_edit` | 技能管理 | skills_api.* | 否 |
| `deployer_test_notify` | 测试飞书通知 | api.test_notify | 否 |
| `deployer_task_status` | 查任意后台任务进度 | tasks.get | 否 |

### 4.2 用户连接（user）—— 使用 + 下载（10 个）

| 工具名 | 作用 | 对应现有函数 | 后台任务 |
|---|---|---|---|
| `scan_project_list` | 工程列表（含状态/统计） | scan_api.list_all | 否 |
| `scan_project_detail` | 工程详情（元数据/报告摘要） | scan_api.detail | 否 |
| `scan_project_create` | 创建工程 | scan_api.create | 否 |
| `scan_project_upload` | 上传代码（zip base64） | scan_api.upload | 否 |
| `scan_project_scan` | 启动检查（ai_check 可开关）→ task_id | scan_api.start_scan | ✅ |
| `scan_project_report` | 取检查报告（结构化 JSON） | scan_api.report_path + 解析 | 否 |
| `scan_project_delete` | 删除工程 | scan_api.delete | 否 |
| `deployer_artifact_list` | 列出可下载产物（nlp_worker / 插件）+ 是否已编译 | api.artifacts_list | 否 |
| `deployer_artifact_download` | **下载已编译产物**（nlp_worker / KzMCPChatPlugin 插件）—— 未编译时返回明确错误「请管理员先编译」 | api.artifact_download | 否 |
| `deployer_task_status` | 查**自己触发的**任务进度（隔离，见 §5） | tasks.get | 否 |

> ⚠️ **用户连接没有**：`deployer_artifact_build`（编译）、`scan_project_deploy_tool`（部署工具）、任何配置/设置/升级/重启工具。工具没编译/没部署时，用户侧工具返回明确错误提示找管理员。

### 4.3 扩展机制（后续加工具）

设计一个**工具注册表（registry）**，这是本方案的核心扩展点：

```python
# 每个工具 = 一个注册项：角色 + 名称 + 描述 + JSON Schema 入参 + 处理函数
register(role="user", name="scan_project_scan",
         description="启动代码检查，返回 task_id",
         input_schema={...},
         handler=scan_api.start_scan)
```

- `tools/list` 自动按**当前连接角色**过滤输出（admin 连接只看到 admin 工具，user 连接只看到 user 工具）；
- 后续新增工具（比如其他代码检查器、Kanzi 工程操作、数据源处理等）只需**注册一个函数**，零改动协议层；
- 每个工具可声明 `long_task: bool`，MCP 层自动统一走「返回 task_id → 客户端轮询」模式。

---

## 5. 长任务模式

升级/部署/扫描/构建工具产物都是**秒级到分钟级**的后台任务。MCP 协议是同步请求-响应，标准做法：

1. `tools/call` 启动任务 → 立即返回 `{task_id, status: "running"}`；
2. 客户端轮询 `deployer_task_status`（admin）/ `scan_task_status`（user）拿进度（percent / step / log）；
3. 任务完成（success/failed）→ 返回最终结果。

**隔离**：`tasks.py` 的任务记录增加 `owner` 字段（admin / user），**用户连接的 task_status 只能查自己触发的任务**，看不到管理任务。

---

## 6. 实现方案（代码结构）

新目录 `mcp/`（deployer 内，随 deployer 一起打包）：

```
deployer/
├── mcp/
│   ├── __init__.py          # 组装：加载注册表 + 挂路由
│   ├── protocol.py          # JSON-RPC 2.0 解析/构造、MCP 方法分发、错误码
│   ├── transport.py         # Streamable HTTP：POST 分发 + GET SSE（挂在现有 Handler 上）
│   ├── registry.py          # 工具注册表（role/name/schema/handler/long_task）
│   ├── auth.py              # Bearer token 校验（SHA-256）
│   ├── tools_admin.py       # admin 工具注册（薄包装现有 api.py）
│   └── tools_user.py        # user 工具注册（薄包装现有 scan_api.py）
```

**接入方式（不动现有代码）**：`web/server.py` 的 `do_GET` / `do_POST` 开头加一个分支 —— `path.startswith("/mcp/")` 时转交给 `mcp.transport` 处理（绕过 Basic Auth，走 Bearer 校验），其余路径保持原样。

### 协议层实现要点（纯标准库）

- **JSON-RPC 2.0**：`parse json → {jsonrpc, id, method, params}`，处理 `initialize` / `notifications/initialized` / `tools/list` / `tools/call` / `ping`，错误响应 `-32700/-32600/-32601/-32602/-32603`；
- **initialize 握手**：返回 `protocolVersion`（回显客户端支持的版本，如 `2025-06-18`）、`capabilities: {tools: {}}`、`serverInfo: {name: "kanzi-deployer", version}`；
- **tools/list**：从 registry 按角色过滤，输出 `{name, description, inputSchema}`；
- **tools/call**：校验参数 → 调 handler（同步直调或起后台任务）→ 返回 `{content: [{type: "text", text: json}]}`，异常返回 `isError: true`；
- **SSE（可选）**：`GET /mcp/xxx` 返回 `text/event-stream`，用于服务端推送；首版可只做 POST（多数客户端够用），SSE 作为第二阶段增强。

### 依赖策略

| 方案 | 说明 | 取舍 |
|---|---|---|
| **A：纯标准库自研（推荐）** | 协议层约 300~400 行，延续 deployer 零依赖哲学，PyInstaller 打包不变 | 需自己维护协议边界，但 MCP 协议简单稳定 |
| B：官方 python-sdk（mcp 包） | 功能全（含 SDK 客户端、鉴权、通知） | 引入 fastmcp/anyio/httpx/sse-starlette 一堆依赖，打包体积大、与「零依赖」既有约束冲突 |

**推荐 A**。协议实现量可控，且 deployer 已有完整的 HTTP/JSON/任务基建，SDK 带来的收益有限。

---

## 7. 配置与安全

- `deployer_config.json` 新增 `mcp` 段（见 3.3），token 只存 SHA-256；
- 首次启动自动生成 token，打印到启动日志；网页新增「MCP 接入」页（显示端点 URL + 两个 token + 一键重置 + 复制配置示例）；
- 上传体量：沿用现有 upload 的 200MB 上限；MCP 的 tools/call body 可能很大（base64 膨胀 33%），传输层单独放开上限，与网页接口一致；
- 并发保护：复用 `tasks.any_running()` —— 升级/部署/编译期间拒绝再次触发（对齐网页行为）；
- 敏感操作（upgrade/deploy/restart/config_put/settings_put/artifact_build/scan_project_deploy_tool）**只在 admin 工具集**，user 工具集无任何管理/部署/编译能力，只有使用 + 下载已编译产物；
- 下载产物是**只读动作**（读 `data/artifacts/` 下已编译文件），用户连接可安全持有；
- 局域网内建议配合防火墙：`/mcp/*` 只允许内网访问（与 9100 同策略）。

---

## 8. 客户端接入示例

其他 AI 的 MCP 客户端配置（以 Claude Desktop / Cursor / OpenClaw 为例）：

```json
{
  "mcpServers": {
    "deployer-admin": {
      "url": "http://192.168.x.x:9100/mcp/admin",
      "headers": { "Authorization": "Bearer <admin_token>" }
    },
    "deployer-tools": {
      "url": "http://192.168.x.x:9100/mcp/tools",
      "headers": { "Authorization": "Bearer <user_token>" }
    }
  }
}
```

- 老隋自己的 AI（OpenClaw / 其他助手）配 `deployer-admin`，可让它直接升级、部署、查状态；
- 其他 AI / 团队同学配 `deployer-tools`，可直接做代码检查（建工程 → 传代码 → 扫描 → 取报告）；
- 自研 agent（如 nlp_worker 体系）可用任意 MCP 客户端 SDK 走同样配置。

---

## 9. 测试方案

1. **MCP Inspector**（官方调试工具）连 `/mcp/admin`、`/mcp/tools`，跑 initialize / tools/list / tools/call；
2. **curl 模拟 JSON-RPC**：直接 POST 验证握手、错误码、认证失败（无 token / 错 token / user 调 admin 工具被拒）；
3. **工具冒烟**：每个工具真实调用一遍（含长任务：升级检查、扫描、构建产物）；
4. **权限隔离验证**：user token 调 `deployer_upgrade` / `deployer_config_put` → 必须被拒；
5. 打包验证：build.bat 打包后 exe 内 MCP 端点可用（PyInstaller 包含新模块）。

---

## 10. 实施步骤（每阶段完成先 git 提交，等指令再 tag）

| 阶段 | 内容 | 交付 |
|---|---|---|
| **阶段 1** | `mcp/` 骨架：protocol + transport + registry + auth；admin 核心工具（status/check_update/upgrade/deploy/restart/task_status） | MCP 端点可用，admin 连接能管理 |
| **阶段 2** | user 工具集（扫描 7 个 + 产物下载 2 个）+ 任务 owner 隔离 + 工具部署/编译移入 admin | 其他 AI 能直接做代码检查、下载 nlp_worker/插件 |
| **阶段 3** | admin 补齐：配置页（config_get/put）+ 设置页（settings_get/put/wizard）+ 技能管理 + token 管理网页 + 启动日志打印 token + 文档（本方案入使用手册）+ 打包验证 | 全功能交付 |
| **阶段 4（预留）** | SSE 推送、更多工具注册（按 4.3 扩展机制） | 按需 |

---

## 11. 风险与取舍

| 风险/取舍 | 说明 | 对策 |
|---|---|---|
| 自研协议层 vs SDK | 自研省依赖但要维护协议边界 | MCP 协议稳定简单；先做最小集（initialize/tools/list/tools/call/ping），不追新特性 |
| 文件上传体量 | MCP JSON body 大文件（>100MB 代码包）传输吃力 | 保持 zip base64 + 200MB 上限；后续可加「上传 URL」方式由 deployer 侧拉取 |
| token 安全 | 局域网内 token 明文传输 | 建议后续加 HTTPS（自签证书）；或限定 bind 内网网卡 |
| 管理风险 | AI 误触发升级/重启 | 复用现有二次确认语义：升级/重启工具要求显式参数（如 `confirm: true`）才执行 |
| 并发 | AI 与网页同时操作 | 复用 tasks.any_running() 互斥，行为与网页一致 |

---

## 附：与现有架构的关系

- **不改动**：`core/*`、`web/api.py`、`web/scan_api.py`、`web/tasks.py`（tasks.py 仅加一个 `owner` 字段）；
- **只新增**：`mcp/` 目录 + `server.py` 路由分支 + 配置段 + 一个网页页面；
- **打包**：随 deployer.py 一起（build.bat 的源码收集已覆盖整个 deployer 目录，无需改打包脚本）；
- **版本**：deployer 版本号升到 1.1.0。
