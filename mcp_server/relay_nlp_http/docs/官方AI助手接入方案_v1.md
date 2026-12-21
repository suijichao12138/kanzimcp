# Kanzi 官方 AI Assistant 4.1.1 接入方案 v1

日期：2026-12-21
状态：设计确认稿（老隋定稿）

## 一、背景与目标

- 官方 Kanzi AI Assistant 1.5.0（Kanzi 4.1.1 插件）内置 MCP Server（http://localhost:<port>/mcp/），
  提供完整 Kanzi 操作工具（节点/属性/绑定/状态机/触发器/资源/工程/着色器/性能分析）。
- 目标：以后用官方工具做 Kanzi 操作，不每个版本适配；复用咱们的 AI 编排（任务拆解分发、插件连接、MCP 网关）。
- 网络约束：**部署机只能出站，其他机器不能访问部署机** → 官方 MCP（监听部署机 localhost）必须由
  部署机主动转发到 relay 网关。

## 二、总体架构（老隋定稿）

```
部署机（Kanzi 4.1.1 + 官方 AI Assistant）
  ├─ 官方 AI MCP server   http://localhost:<AI端口>/mcp/     ← 本机监听，入站隔离
  └─ ★ kanzi_ai_bridge.py（桥接工具，出站）   ← 本次新增
        │  ① MCP HTTP client 连 localhost 官方端点
        │  ② relay ws client 主动连 ws://网关IP:58080/<用户名>（角色 server）
        ▼
relay 中继（58080）              ← 部署机主动出站连入，无需入站
        ▼
kz_mcp_http 网关（9001）         ← 完全不改（老隋：http 聚合部分不需要修改）
        ▼
飞书 → nlp_worker 主会话（skill 修改：版本探测 → 4.1+ 不派子会话，直发拆解任务）
```

### 关键设计点（老隋确认）

1. **一个用户同一时间只能连接一个 Kanzi Studio**（沿用现有设计）。
   - 官方 AI 桥 = 新的"执行端"，连**同用户名** server 槽（顶替 3.9.9 插件，互踢自然生效）。
   - 不需要新通道名，不需要改 relay。
2. **连接工具启动时配置**：MCP 端口 + relay 地址 + 用户名（命令行参数）。
3. **连接方式与咱们插件完全相同**：ws://<relay>:58080/<用户名>，首条消息 `{"role":"server","name":"<用户名>"}`。
4. **http 聚合部分不改**：tools/call 原样透传（官方工具名直接转发），tools/list 动态返回
   server 槽实际工具（插件在线=3.9.9 工具，AI 桥在线=4.1.1 官方工具）。
5. **skill 修改**（唯一代码改动点）：
   - 探测 Kanzi 版本：> 4.0 → 不加载 kanzi-* skill 子会话，主会话拆解任务后**直接发送**；
     3.9.9 → 维持现有子会话逻辑。

## 三、桥接工具 kanzi_ai_bridge.py

部署机运行（Python + websockets）。职责：

- 启动参数：`--mcp-port <官方AI MCP端口>`、`--relay ws://<IP>:58080`、`--user <用户名>`（可选 `--mcp-path /mcp/`）
- 连接 relay：首条消息 `{"role":"server","name":"<用户名>"}`（与插件同协议）
- 收到 relay 的 JSON-RPC 请求：
  - `initialize` → 返回官方 MCP 的 initialize 结果
  - `tools/list` → 转发官方 MCP tools/list（AI 看到官方工具）
  - `tools/call` → 按工具名转发官方 MCP tools/call
  - `ping` → pong
- 官方 MCP 会话管理：sid 失效自动重连（复用 official_mcp.py 的 OfficialMcpHttpClient 思路）
- 断线重连：relay 断开自动重连；官方 MCP 不可用（Studio 关）→ 返回离线错误
- 心跳：无（relay 侧有超时清理，桥连上后保持）

## 四、skill 修改（唯一代码改动）

### 版本探测（主会话 kanzi-main-protocol 增一步）

在任务拆解前先探测版本。探测方式：调用 `tools/list`（网关透传 server 槽真实工具）：

- 返回工具含 `create_node` / `list_nodes` / `create_binding`（官方 AI Assistant 工具集）→ **4.1.1 模式**
- 返回工具含 `kz_invoke` / `kz_loc_*`（咱们插件工具集）→ **3.9.9 模式**

（无需额外探测接口，直接利用网关动态 tools/list 的既有行为。）

### 4.1.1 模式（新增分支）

- 主会话照常读需求、拆解任务（拆解逻辑复用 kanzi-main-protocol）
- **不再派 kanzi-* skill 子会话**（不加载 kanzi-node-create 等）
- 拆解后的任务 → 直接 `tools/call` 调官方工具（create_node / list_nodes / ...）
- 官方工具参数 schema 从 tools/list 实时获取（与 3.9.9 插件一致）

### 3.9.9 模式（完全不变）

现有 task_dispatch.session_types 子会话逻辑原样保留。

## 五、实施步骤

| 步骤 | 动作 | 产出 |
|---|---|---|
| 1 | 部署机装官方 AI Assistant（Kanzi 4.1.1），开启 Enable MCP server，记端口 | 官方 MCP 端点 |
| 2 | 写 kanzi_ai_bridge.py + 启动 .bat | 桥接工具 |
| 3 | 部署机跑桥（配置 mcp 端口 + relay + 用户名） | server 槽连上 relay |
| 4 | 改 skill：kanzi-main-protocol 加版本探测分支 + 4.1.1 直发模式 | skill 更新 |
| 5 | 飞书实测：建节点/设属性/存导出（4.1.1），再切 3.9.9 回归 | 双版本验证 |

## 六、风险与注意

1. 官方 AI Assistant 需要 Kanzi 4.1.1 运行；4.1.1 Studio 未开时桥连上 relay 但工具调用回离线错误（与插件行为一致）。
2. 官方工具缺咱们特色能力（截图、本地化表 CRUD、动画数据读取、代码扫描）——这些在 4.1.1 模式暂缺，后续若需要可让桥同时转发咱们插件（同机双 Studio 场景，但违反"一用户一 Studio"设计，按需再议）。
3. 官方工具的参数 schema 以 tools/list 实时为准，skill 里不写死参数（与 3.9.9 同策略）。
4. 版本探测依赖 server 槽在线；两版本同时连会被互踢（符合"一用户一 Studio"设计，靠用户切换）。
