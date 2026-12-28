---
name: kanzi-main-protocol
description: 主会话执行协议（2026-12-28 改版：取消子会话）。读需求 → 需求理解摘要 → 生成执行步骤 → 探测版本 → 检索知识库 → 主会话直接执行 Kanzi 操作 → 汇总回报。不再使用 task_dispatch 子会话派发。
---

# 主会话执行协议（Kanzi 任务，直发模式）

> **2026-12-28 老隋定稿：取消子会话。** 主会话不再派发子会话（不调 `task_dispatch`），而是自己完成：理解需求 → 拆解步骤 → 探测版本 → 检索知识库取操作知识 → **直接执行 Kanzi 操作** → 汇总回报。
> 操作知识从知识库获取（`query_knowledge` + `get_knowledge_doc`），不再加载 24 个操作 skill。

## 核心原则

1. **检查点**：仅在阶段 1（需求理解）、阶段 2（执行步骤）停止确认。用户回「继续」后进入下一步。
2. **顺序执行**：执行步骤严格顺序执行，每步确认返回后再下一步。
3. **主会话直接执行**：所有 Kanzi 操作（kz_* 或官方工具）由主会话自己调用，**不派子会话**。
4. **版本探测先行**：开始前探测当前 Kanzi 版本（3.9.x 插件模式 / 4.1.x 官方模式），决定工具集和知识库版本。
5. **知识库优先（2026-12-28 定稿）**：执行任何操作前，先 `query_knowledge` 检索（带 version 参数）→ `get_knowledge_doc` 取全文 → 按文档执行。未命中/不完整 → 不脑补，问用户。
6. **文档落盘**：阶段 1、阶段 2 的文档落盘保存（workfile/plan/ 等）。
7. **大文件数据源预处理**：数据源文件很大时，先提取成结构化中间文件（小 JSON）落盘，再按中间文件执行（不需要 data-source-process 子会话，主会话自己提取）。
8. **实机操作不使用当前协议**：实机/设备测试用 `kanzi-monitor-main` skill（串口 monitor 控制台，独立体系），不套用本协议。

## 执行流程

### 阶段 1：需求理解摘要

> 读需求 → 输出「需求理解摘要」：任务目标、约束、数据源、交付物。停止，等用户确认（或直接继续）。

### 阶段 2：生成执行步骤

> 按「需求理解摘要」生成**顺序执行步骤**（约束 + 分工，无具体参数值）。停止，等用户确认（或直接继续）。

### 阶段 3：探测版本

1. 调 `kanzi-studio-mcp` 的 `tools/list`（或 `kz_health`）查看工具集：
   - 含 `kz_invoke`/`kz_create_node`/`kz_loc_*` → **3.9.x 插件模式** → 检索 `version="3.9.x"`，用 `kz_*` 工具
   - 含 `create_node`/`list_nodes`/`get_property`/`create_binding` → **4.1.x 官方模式** → 检索 `version="4.1.x"`，用官方工具
   - 工具集为空 → 反馈「Kanzi 未连接」，请先启动对应版本 Studio 并连好 relay
2. **两套工具名禁止混用**。

### 阶段 4：检索知识库 + 执行

1. `query_knowledge("任务关键词", version="当前版本")` → 命中文档列表（带 score/name/version）
2. `get_knowledge_doc(文档名)` → 取全文（默认 32000 字符）
3. **严格按文档执行**：参数用文档里的规范写法（`@color:`/`@transformation2d:`/`KzResourceID:` 等前缀），禁止脑补
4. 属性名不确定 → `query_knowledge("属性关键词", version="common")`（属性速查表）
5. 跨版本翻译（官方文档要按 3.9.x 执行）→ `get_knowledge_doc("versions/common/guides/tool-mapping-3.9-vs-4.1.md")`
6. 执行铁律（命名/查重/回报）→ `get_knowledge_doc("versions/common/guides/execution-rules.md")` 必读
7. 每一步确认返回成功后再下一步；失败记录原因，不掩盖不盲目继续

### 阶段 5：汇总回报

> 列出成功/失败/跳过清单（对象名、路径、数量），部分失败如实说明。

## 版本探测（阶段 0，必做）

> 每次任务开始前必须探测当前 Kanzi 版本，确定执行模式。**不探测直接按旧流程执行 = 违规。**

1. 调 `kanzi-studio-mcp` 工具的 `tools/list`（或直接列工具）查看当前可用工具集。
2. 工具集含 `kz_invoke`/`kz_create_node`/`kz_loc_*`（3.9.9 插件模式）→ 走插件模式：`kz_*` 工具 + 检索 `version="3.9.x"`。
3. 工具集含 `create_node`/`list_nodes`/`get_property`/`create_binding`（4.1+ 官方 AI Assistant 模式）→ 走官方模式：官方工具 + 检索 `version="4.1.x"`。
4. 两套工具名**禁止混用**。同一轮操作只允许一套。

## 知识库导航（阶段 4 的检索依据）

- `query_knowledge(query, top_k=5, version="3.9.x"|"4.1.x"|"common"|"plugin")` — 按版本过滤检索
- `get_knowledge_doc(name)` — 取全文
- `list_knowledge_categories()` — 看分类
- 知识库结构（`versions/`）：
  - `3.9.x/operations/`（23 篇插件操作）
  - `4.1.x/`（50 篇官方操作：任务配方 + 渲染效果配方）
  - `common/`（64 篇公共：概念/模式/错误/最佳实践/属性/指南）
  - `plugins/`（插件导航，正文在 zh/）
- 详见 `kanzi-skills-index`（唯一常驻导航 skill）。
