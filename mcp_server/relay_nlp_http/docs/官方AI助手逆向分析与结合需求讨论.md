# 官方 Kanzi AI Assistant 1.5.0 逆向分析 + 结合需求讨论

日期：2026-12-23
状态：讨论稿（未改任何代码/文件）
范围：官方 AI Assistant MCP 逆向分析 + 与咱们系统结合的方案讨论

---

# 第一部分：逆向分析

来源：反编译 KanziAIAssistant.dll（.NET 程序集，monodis 元数据 + IL 分析）+ 官方文档（docs.kanzi.com/ai-assistant/4.0/1.5.0/）+ MSI 解包（知识库/模型/工具定义全量提取）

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
│   └─ 30+ 个 ToolExecutor 类（每个/每组工具一个类）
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

## 三、工具全集（~130 个，按类分组）

### 节点
create_node / delete_node / list_nodes / select_node / move_node（reparent+排序）/ duplicate_node / create_node_component / list_node_components / delete_node_component / manage_node_component / get|set|list_node_component_properties / batch_create_nodes（1.4+）

### 属性（1.4.0 统一为 6 个，旧工具 deprecated 仍可用）
get_property / set_property / add_property / remove_property / list_properties / create_property（参数 target_kind: node/resource/prefab/node_component/trigger_action）
+ 旧版: get|set|add|remove|list_node_property(_ies) / get|set|add|remove|list_prefab_property(_ies) / get|set|add|remove|list_resource_property(_ies) / get|set|list_trigger_action_property(_ies)
+ batch_set_properties / batch_remove_properties（1.4+）
+ get_property_type_info / set_property_type_attribute / list_property_types / list_frequently_added_*_properties

### 属性类型创建
create_bool_property / create_enum_property / create_float_property / create_int_property / create_string_property / create_vector2d_property / create_vector3d_property / create_vector4d_property

### 绑定
create_binding / modify_binding / delete_binding / list_bindings

### 资源 / Prefab
create_resource（含 State Object，1.5+）/ delete_resource / list_resources / select_resource / move_resource / duplicate_resource / create_resource_entry / create_entry / create_text_entry / delete_entry / find_resource_usages / create_prefab / delete_prefab / select_prefab

### 材质 / 着色器
create_material / create_material_type_with_shaders / configure_material_type / list_material_types / set_material_appearance（PBR 预设）/ upgrade_materials_to_pbr / sync_material_uniforms（1.5+）/ create_shader_graph / update_shader_graph / modify_shader / get_shader_graph_model / set_shader_graph_model / list_shader_graphs / get_shader_source / set_preprocessor_definition / list_preprocessor_definitions / validate_glsl_code

### 状态机 / 触发器
create_state_transition / delete_state_transition / manage_state_transition / list_state_transitions / create_trigger / delete_trigger / manage_trigger / list_trigger_types / list_trigger_details / list_trigger_action_types / list_trigger_action_properties / set_trigger_settings / create_trigger_action / delete_trigger_action / add_action / delete_action / create_trigger_condition / delete_trigger_condition / add_condition / delete_condition

### 导入 / 导出 / 工程
import_3d_asset（.glb/.gltf/.fbx）/ import_blender_export / blender_export_scene（1.5+）/ import_image（1.5+）/ import_kzexport / list_imported_assets / delete_imported_assets / manage_imported_assets / apply_blender_camera / apply_blender_lights / apply_blender_materials / apply_blender_geometry / apply_blender_environment / apply_blender_background / set_blender_shader_defines / export_project / export_binary / export_all_project_binaries / export_xml / delete_exported_binaries / close_solution / save_project / save_all_projects / load_project

### 渲染 / 校验 / 视觉（1.5+）
capture_viewport（截图！离屏渲染）/ verify_render / inspect_render_pass_pipeline / validate_render_pipeline / compare_nodes / compare_render_pass_prefabs / analyze_performance / get_item_validation / list_invalid_items

### 场景 / 标签 / 知识 / 其他
set_as_active_scene / get_selected_item / get_selected / get_node_full_context / get_relative_path / get_studio_log / create_tag_filter / manage_tags / query_knowledge / read_stored_result / search_stored_result / submit_plan / exit_plan_mode / web_search / undo / redo / ping

## 四、统一属性工具（1.4.0 重构，重点逆向）

UnifiedPropertyToolExecutor：
- 支持工具：get_property / set_property / add_property / remove_property / list_properties / create_property
- 参数 target_kind: node | resource | prefab | node_component | trigger_action
- **实现 = 转发**：MapToLegacyToolName(unifiedName, targetKind) → ForwardToLegacy(toolCall, legacyToolName) → DispatchToLegacyExecutor（分发到旧版 executor）
- 即：统一入口 + 旧实现复用（旧工具仍可用但标记 deprecated）

## 五、与咱们插件的同源性（重要结论）

| 机制 | 官方 | 咱们插件 |
|---|---|---|
| Studio 命令 | Commands.SaveProject 等 | GeneratedCommandInvoker 调 Commands |
| 创建项目项 | CreateProjectItem<T> | kz_invoke CreateProjectItem |
| 批量事务 | BeginBatchModification/CommitBatchModification | 相同 |
| 撤销 | Undo/Redo（整轮） | undo 命令 |
| 导入 | ImportImages / ImportAsset3DSourceFile / ImportProjectItems | kz_invoke 同类命令 |
| 移动 | ReparentProjectItem / ReorderChildNodes | 相同命令 |

→ **官方工具 = 咱们 kz_invoke 反射调用的同一批 Kanzi Studio API，只是包了一层 C# 封装 + 参数预检 + JSON 信封**。

## 六、LLM 层机制（逆向实锤：BYOK 云端模型）

- **本地不带对话大模型**。34MB ONNX = 知识库语义检索嵌入模型（BGE-small-en-v1.5 量化），非对话模型。
- **4 个云端端点写死在 DLL**：
  - https://api.openai.com/v1/chat/completions（gpt-5.4/gpt-5/gpt-4o...）
  - https://api.anthropic.com/v1/messages（claude-sonnet-4-6）
  - https://generativelanguage.googleapis.com/v1beta/models/（gemini-2.5-flash）
  - https://api.deepseek.com/v1/chat/completions（deepseek-chat）
  - + 自定义 OpenAI 兼容 URL（需完整 chat/completions 路径）
- **用户自带 API Key**（DPAPI 加密存本地）
- **LLM 调用栈**：ILLMProviderFactory → LlmServiceFactory → ProviderAdapter（OpenAI/Claude/Gemini）+ ProtocolConverter（工具调用转各家格式）+ IStreamingLLMProvider（SSE）+ RetryExecutor（指数退避）+ DoomLoopDetector（死循环检测）+ ToolCallReconciler（结果回填）
- **Agent loop 闭环**：模型返回 tool_use（JSON：工具名+参数）→ 本地 ToolExecutorRegistry 查注册表 → 执行本地函数 → 结果回填给模型 → 循环到完成。**模型只决策，本地只执行**。

## 七、知识库 + 小模型（MSI 解包全量提取）

### 已拿到（从 MSI 解包，官方版权，内部可用）
```
models/model_quantized.onnx    34MB（BGE-small-en-v1.5 量化嵌入模型）
models/vocab.txt               231KB（tokenizer 词表）
onnxruntime.dll                10.9MB（推理引擎）

知识库 108 篇 .md（6 大类）：
  _02_task_recipes    (41篇)  任务配方：动画/材质/shader graph/导入/渲染/状态机…
  _03_domain_concepts (29篇)  领域概念：节点类型/绑定/状态机/触发器/渲染pass/属性参考…
  _04_project_patterns(5篇)   工程模式：仪表/HMI/整车架构/Blender 管线/导入命名启发
  _05_error_corrections(17篇) 错误纠正：常见坑/错误模式/绝对路径/命名…
  _06_best_practices  (7篇)   最佳实践：批处理/绑定手册/Prefab/验收门/校验手册
  _07_render_effects  (9篇)   渲染特效：SSR/SSAO/DOF/SSS/IBL/折射/体积光/焦散…

+ corpus_embeddings.bin 654KB（预计算好的文档向量，不用现场嵌入）
+ corpus_embeddings_index.json 117KB（向量索引）
+ Knowledge.README.md

附带（价值更高）：
  ToolDefinitions.json 145KB（全部工具精确定义含参数 schema）
  SystemPrompt.txt 10KB（官方系统提示词）
  Models.json 1.5KB（模型清单）
  Persona.*.txt ×4（各厂商人设）
  FewShotExamples.json（少样本示例）
  McpInstructions.md / ErrorRelatedTools.json / CompactionPrompt.txt
```

---

# 第二部分：结合需求讨论（2026-12-23 老隋方向）

> 纯讨论，未改任何东西。目标：官方工具 + 咱们工具结合，提升执行速度和准确率。

## 一、官方工具"快/准"的根源（逆向实锤）

| 能力 | 机制 | 对执行的影响 |
|---|---|---|
| 调用前预检 | ToolCallValidator（NodePathExists / PropertyOnTarget / ResourceExists）| 路径/属性/资源不存在 → 调用前失败返回建议，不浪费模型往返（咱们 kz_invoke 是执行中才报错）|
| 错误自纠正 | 路径错误给 nearest-match；属性名预检；shader 图错误给 per-node 修复建议 | 模型失败后知道怎么改，少试错轮次 |
| 批处理 | batch_create_nodes / batch_set_properties / batch_remove_properties | 一次调用 N 个操作 → 大幅减少往返 |
| 统一属性工具 | get_property/set_property（target_kind 区分）| 模型不用从 32 个近义词选 → 选错率降低 |
| 副作用标记 | readOnlyHint/destructiveHint/idempotentHint | 客户端自动审批门控 |
| 大结果外置 | ToolResultStore + read_stored_result | 大结果不撑爆上下文 |

## 二、咱们工具官方没有的（不可替代）

| 能力 | 工具 | 官方情况 |
|---|---|---|
| 本地化表 CRUD | kz_loc_entry_*（v13 全套）| ❌ 无 |
| 动画关键帧操作 | kz_modify_animation | ❌ 无（官方只有状态转换）|
| 截图 | kz_screenshot | ✅ 有 capture_viewport（1.5.0）|
| 代码扫描 | cppCheck 整套 | ❌ 无 |
| 实机测试 | kanzi-monitor（串口/设备）| ❌ 无 |
| 任务拆解分发 | 主会话 + task_dispatch 子会话 | ❌ 无（官方单 agent loop）|
| 操作规范约束 | skill 体系（命名铁律/批量成对/单连接/查重）| ❌ 无（只有知识库参考）|
| @obj 引用缓存 | kz_invoke 返回 @objN 继续操作 | ❌ 无（官方每次路径解析）|

## 三、老隋提出的三个方向（2026-12-23）

### 方向 1：把官方机制（预检/批处理/自纠错/统一属性）移植到现有插件（3.9.9）

**最可行，增量改动，零架构风险。** 逆向实锤了官方实现方式：

| 机制 | 官方实现 | 咱们插件怎么加 |
|---|---|---|
| 预检 | ToolCallValidator | KzMCPServerClient.ExecuteToolAsync 执行前校验参数（路径/属性/资源），失败直接返回建议 |
| 批处理 | batch_create_nodes / batch_set_properties / batch_remove_properties | 插件加 kz_batch_create_nodes（一次 N 个节点定义）、kz_batch_set_properties（一次 N 个属性），内部串行执行 + 一次 batch 事务 |
| 自纠错 | 路径/属性名最近匹配建议 | 错误返回里枚举父节点 children / 属性表找相似名，错误信息带建议 |
| 统一属性 | get_property/set_property（target_kind）| 可选：加 kz_get_property / kz_set_property 统一入口（内部按 target_kind 分发）|

**收益**：模型少试错轮次（预检+建议）、少往返（批处理）、选错率降低（统一入口）。**风险低，不动架构。**

### 方向 2：知识库 + ONNX 拿到插件内

**可行。** 官方插件目录就有 Microsoft.ML.OnnxRuntime.dll + Microsoft.ML.Tokenizers.dll——官方本身就是 .NET 实现的知识库检索，咱们插件也是 C#，直接移植：
- 34MB model_quantized.onnx（BGE-small-en-v1.5 量化）
- 654KB corpus_embeddings.bin（预计算向量，不用现场嵌入）
- 108 篇知识文档（.md 纯文本）
- 检索逻辑：问题 → 嵌入 → 与预计算向量算相似度 → top-k → 返回文档片段
- 移植后插件多一个 kz_query_knowledge 工具，3.9.9 模式也能用官方知识库
- **注意**：官方版权内容，内部用 OK。工作量中等（ONNX 推理代码 + 检索逻辑，官方实现可反编译参考）。

### 方向 3：换掉 GitHub Copilot SDK（集成到插件内，整体少一个工具维护）

**方向对（官方插件就是"插件内 BYOK LLM"的成品范例），但要看清代价。**

**Copilot SDK 不只提供 LLM，还提供 6 件事**：
1. 会话管理（session store、上下文持久化）
2. agent loop（工具调用循环 + 结果回填）
3. MCP 工具挂载（咱们 4 个 MCP server 都靠它）
4. 权限控制（permissions 配置）
5. artifacts（下载/图片物化/大文件处理）
6. 进度事件（ToolExecutionStart/Complete → 飞书进度反馈）

**两条替代路线**：

**路线 A：nlp_worker 换 BYOK（Python 重写 LLM 适配层）**
- 去掉 github-copilot-sdk 依赖（省订阅限制 + 体积）
- 保留现有架构（飞书桥/网关/relay/插件/skill/任务拆解全不动）
- Python 写 OpenAI 兼容客户端（DeepSeek 便宜）+ 自建 agent loop + MCP 工具调用
- 工作量：中等（几百行）；相当于把官方 LLM 层用 Python 重写一遍
- **子会话机制要保留** → 自己要写会话上下文管理（多组 message list + 工具集隔离）——官方插件没有（单会话）

**路线 B：插件内集成（C# 移植官方 LLM 层）**
- 最彻底：插件 = 工具 + 知识库 + LLM 一体
- 链路简化：飞书 → relay → 插件（插件内 agent loop 直接执行）
- **但代价大**：agent loop、会话管理、飞书交互、权限、进度反馈全要 C# 重写；任务拆解/子会话隔离（咱们核心差异化）要在插件内实现
- 工作量：大（等于做一个 mini Copilot）

**关键取舍：咱们核心价值 = 任务拆解 + 子会话隔离**
- 保留子会话 → 自写会话上下文管理
- 放弃子会话 → 退化成官方单 agent loop，任务拆解价值没了

**维护量权衡**：换 BYOK 省掉 Copilot SDK 维护，换来自己维护 LLM 适配 + agent loop + 会话管理。若 DeepSeek 够用，自建 LLM 适配的维护成本确实低于 Copilot 订阅依赖——这个判断成立。

## 四、结合路径评估（老隋 2026-12-21 已否决的 + 新方向）

### 已否决：官方 MCP 接入方案（v1-v8 已完成并提交 v44）
- 桥接工具 kanzi_ai_bridge.py + 网关 + skill 版本分流（4.1+ 直发模式）——**已落地，作为 4.1.1 的备用/过渡通道**
- 咱们插件在 4.1.1 上使用需加载 4.1.1 动态库 + 评估 API 变化 → **工作量大，后期再考虑**（老隋 2026-12-23 定）

### 新方向（老隋 2026-12-23）：
1. **近期**：把官方预检/批处理/自纠错/统一属性机制移植到 3.9.9 插件（方向 1）
2. **同期**：知识库 + ONNX 检索进插件（方向 2）
3. **中期评估**：换掉 Copilot SDK（方向 3）——等 4.1.1 路线验证后定；官方插件已提供 BYOK + agent loop 完整实现，复用它的执行端比在 3.9.9 里重写更省

## 五、待决策/待确认点

1. 方向 1 优先级排序：预检 / 批处理 / 自纠错 / 统一属性，先做哪个？（预检最快见效）
2. 方向 2 知识库来源确认：直接用官方 108 篇（内部 OK），还是先选子集（如 error_corrections + best_practices）？
3. 方向 3 的 DeepSeek 是否够用？（够用则自建 LLM 适配维护成本低）
4. 子会话机制在换 LLM 后必须保留（任务拆解是核心差异化）——确认
5. 批处理工具的 API 设计：批量创建节点（一次传 N 个定义）/ 批量设属性（一次 N 个）——是否参照官方 batch_* 的 schema

---

# 附：与咱们系统的当前状态对照

| 项 | 状态 |
|---|---|
| 官方 MCP 桥接（v8）| ✅ 已提交 v44，部署机可用（4.1.1 通道）|
| skill 版本分流 | ✅ 已提交（main-protocol / skills-index / studio-mcp）|
| 官方工具清单 | ✅ 已提取（~130 个，见上文第三部分）|
| 逆向分析 | ✅ 已完成（本报告第一部分）|
| 知识库 + ONNX | ✅ 已解包提取（108 篇 + 34MB 模型 + 预计算向量）|
| 机制移植（预检/批处理/自纠错）| 🔲 讨论中（方向 1）|
| 知识库进插件 | 🔲 讨论中（方向 2）|
| 换 LLM（去 Copilot SDK）| 🔲 讨论中（方向 3，中期）|
