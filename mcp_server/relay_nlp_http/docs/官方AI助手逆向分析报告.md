# 官方 Kanzi AI Assistant 1.5.0 MCP 逆向分析报告

日期：2026-12-23
来源：反编译 KanziAIAssistant.dll（.NET 程序集，monodis 元数据 + IL 分析）+ 官方文档

## 一、总体架构（3 层）

```
┌─ MCP 传输层（Services.Mcp）
│   McpServer (HttpListener 实现 streamable HTTP, localhost:18080/mcp/)
│   ├─ AcceptLoop → HandleRequest → HandlePost → HandleSingleRequest/HandleBatchRequest
│   ├─ ValidateOrigin / ValidateAcceptHeader（Host 校验 → 127.0.0.1 被拒的原因）
│   ├─ McpSession（IsInitialized / LastActivityUtc / 过期清理 CleanupStaleSessions）
│   └─ McpRequestHandler：HandleInitialize / HandleNotificationsInitialized /
│       HandleToolsList / HandleToolsCall / HandleResourcesList / HandleResourcesRead
│
├─ 工具执行层（Services.Tools）
│   ToolExecutionEngine（ExecuteAsync / ExecuteBatchAsync + Middleware 链）
│   ├─ Middleware: ApiVersionGate / Audit / Cache / Trace / Retry / Truncation
│   ├─ ToolExecutorRegistry（工具名 → executor 映射, PopulateToolMap）
│   ├─ Validation: ToolCallValidator + NodePathExistsValidator /
│   │   PropertyOnTargetValidator / ResourceExistsValidator（调用前预检）
│   ├─ ToolResultStore（大结果外置, read_stored_result / search_stored_result）
│   └─ 20+ 个 ToolExecutor（每个/每组工具一个类）：
│       NodeToolExecutor / ResourceToolExecutor / UnifiedPropertyToolExecutor /
│       BindingToolExecutor / StateTransitionToolExecutor / EntryToolExecutor /
│       PrefabToolExecutor / PropertyTypeToolExecutor / NodeComponentToolExecutor /
│       AssetImportToolExecutor / BlenderToolExecutor / ShaderToolExecutor /
│       ShaderGraphToolExecutor / MaterialEnhancementToolExecutor /
│       ProjectToolExecutor / DiscoveryToolExecutor / EntityToolExecutor /
│       RenderPassToolExecutor / RenderPassInspectionToolExecutor /
│       RenderVerifyToolExecutor / ValidationToolExecutor /
│       AnalyzePerformanceToolExecutor / PerformanceDumpToolExecutor /
│       QueryKnowledgeToolExecutor / WebSearchToolExecutor /
│       PlanToolExecutor / ExitPlanModeToolExecutor / UndoRedoToolExecutor /
│       BatchPropertyToolExecutor / ReadStoredResultToolExecutor / SearchStoredResultToolExecutor
│
└─ Studio 操作层（Services.KanziStudioService + PluginInterface）
    KanziStudioService：~130 个方法，每个 = 一个工具的底层实现
    ├─ 创建类: CreateNode / CreateResource / CreatePrefab / CreateBinding /
    │   CreateStateTransition / CreateTrigger / CreateProperty* / CreateMaterial...
    │   → 内部用 Kanzi API: CreateProjectItem<T>（CreateProjectItem<Material> 等）
    ├─ 命令类: Commands.SaveProject / LoadProject / ExportBinary /
    │   ExportAllProjectBinaries / CloseSolution / ImportImages / ImportProjectItems /
    │   ReparentProjectItem / ReorderChildNodes / CopyProjectItems+PasteChildItems /
    │   TagItems / DeleteExportedBinaries / DeleteImportedAssets...
    │   → 与咱们插件 GeneratedCommandInvoker 同一机制
    ├─ 批量: BeginBatchModification / CommitBatchModification（与咱们插件相同）
    ├─ 撤销: Undo / Redo（整轮 undo, Round-based rollback）
    └─ 依赖 PluginInterface.dll（Kanzi Studio 主程序的插件接口）
```

## 二、MCP 协议行为（对接要点）

1. **传输**：HttpListener + JSON-RPC 2.0，streamable HTTP。Host 校验（localhost only）。
2. **握手**：initialize → **必须** notifications/initialized（否则报 "Session not initialized"）→ 才能 tools/list / tools/call。session 带过期（LastActivityUtc）和数量限制（Session limit reached）。
3. **响应格式**（1.4.0 起）：tools/call 返回 `content[0].text` = JSON 信封 `{ok, data, error, meta}`。
   - ok=true: data 是结果
   - ok=false: error 有 code/message
4. **工具定义**：McpToolDefinitionConverter 从内置 OpenAI 格式 tools JSON 转换（LoadAndConvert / Convert(openAiToolsJson)），带 readOnlyHint/destructiveHint/idempotentHint + _meta 成本提示。

## 三、统一属性工具（1.4.0 重构，重点逆向）

UnifiedPropertyToolExecutor：
- 支持工具：get_property / set_property / add_property / remove_property / list_properties / create_property
- 参数 target_kind: node | resource | prefab | node_component | trigger_action
- **实现 = 转发**：MapToLegacyToolName(unifiedName, targetKind) → ForwardToLegacy(toolCall, legacyToolName) → DispatchToLegacyExecutor（分发到旧版 get_node_property / set_node_property 等 executor）
- 即：统一入口 + 旧实现复用（旧工具仍可用但标记 deprecated）

## 四、与咱们插件的同源性（重要结论）

| 机制 | 官方 | 咱们插件 |
|---|---|---|
| Studio 命令 | Commands.SaveProject 等 | GeneratedCommandInvoker 调 Commands |
| 创建项目项 | CreateProjectItem<T> | kz_invoke CreateProjectItem |
| 批量事务 | BeginBatchModification/CommitBatchModification | 相同 |
| 撤销 | Undo/Redo（整轮） | undo 命令 |
| 导入 | ImportImages / ImportAsset3DSourceFile / ImportProjectItems | kz_invoke 同类命令 |
| 移动 | ReparentProjectItem / ReorderChildNodes | 相同命令 |

→ **官方工具 = 咱们 kz_invoke 反射调用的同一批 Kanzi Studio API，只是包了一层 C# 封装 + 参数预检 + JSON 信封**。

## 五、逆向出来的关键实现细节

1. **节点路径**：node_path 字符串解析（含 prefab 内路径，prefab 根节点不可删——有专门校验）
2. **错误预检**：调用前 ToolCallValidator 检查 node_path 存在 / property 在目标上 / resource 存在 → 预检失败直接返回建议（不自旋浪费轮次）
3. **幂等/副作用标记**：ToolInfo 带 sideEffects/idempotent/batchable/cost → MCP 客户端可自动审批门控
4. **性能分析**：TcpOverwatchTransport（连 Kanzi Monitor 56000 端口）+ PerformanceInfoCollector + SnapshotDigester
5. **截图**：CaptureViewportScreenshot(useBackground) —— 离屏渲染（Preview StartPreview for viewport capture）
6. **知识库**：ONNX 语义检索（BGE-small-en-v1.5）+ BM25 兜底；query_knowledge 带引用
7. **LLM 层**：ProviderAdapter 模式（OpenAI/Claude/Gemini/DeepSeek）+ ProtocolConverter + RetryExecutor（指数退避）+ DoomLoopDetector（死循环检测）
8. **记忆**：JsonMemoryStore + MemoryRecall（会话记忆）
9. **计划模式**：PlanToolExecutor + FilePlanStore（submit_plan / exit_plan_mode 审批门）

## 六、对接建议（对咱们接入）

1. 桥/网关已按此协议实现（完整握手 + JSON 信封解析 + 复用 session）✅
2. 官方工具参数以 tools/list 实时返回为准（工具定义来自内置 JSON）
3. 官方响应统一解析 `content[0].text` 的 JSON 信封（ok/data/error）
4. 官方工具与咱们 kz_* 同源 → 4.1+ 直发模式的操作语义与 3.9.9 一致，只是工具名/参数不同
