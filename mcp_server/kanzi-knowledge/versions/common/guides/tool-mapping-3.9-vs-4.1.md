---
title: Tool & skill mapping between Kanzi 3.9.x plugin and 4.1.x AI Assistant
description: How to translate official AI Assistant tools (create_node, set_property) to the kanzimcp plugin kz_* tools and kanzi-* skills. Read this before executing any recipe when using the plugin MCP. 工具映射：官方工具与插件 kz_* 工具、kanzi-* skill 的对应关系。
tags: [tool-mapping, version-branching, kz_tools, official-tools, skills, 3.9, 4.1, compatibility, 工具映射, 版本共存]
source: [curated]
kanzi_version: "3.9.9 / 4.1.1"
version: common
---

# 工具与 Skill 映射：3.9.x 插件模式 ↔ 4.1.x 官方模式

> **本文是双版本共存的关键文档**。知识库里的操作配方（_02_task_recipes 等）用官方 4.1.x 工具名编写（如 `create_node`、`set_property`）。用插件 MCP（3.9.x）执行前，必须先按本表把官方工具名翻译成插件 `kz_*` 工具，再配合 `kanzi-*` skill 执行。**禁止直接用官方工具名调插件 MCP**（插件只认 `kz_*`，会报"未知工具"）。

## 0. 版本探测（执行任何操作前，必读）

1. 用 `kz_health`（插件模式）或 `tools/list`（官方模式）确认当前工具集。
2. **工具集含 `kz_invoke`/`kz_create_node`/`kz_loc_*`** → 3.9.x 插件模式 → 本文映射表生效，用 `kz_*` 工具。
3. **工具集含 `create_node`/`list_nodes`/`get_property`/`create_binding`** → 4.1+ 官方模式 → 直接用官方工具，**不要**用 `kz_*`，也**不要**加载 kanzi-* 操作 skill。
4. 两套工具名**禁止混用**。同一轮操作只允许一套。

## 1. 核心映射表（官方工具 → 插件 kz_* 工具 → skill）

| 官方 4.1.x 工具 | 插件 3.9.x 工具 | 对应 skill | 差异要点 |
|---|---|---|---|
| `create_node(node_type, node_name, parent_path)` | `kz_create_node(parent, type, name)` | kanzi-node-create | 官方 `node_type="Button 2D"`（带空格显示名）；插件 `type="Button2D"`（类型名）。节点类型名差异见 kanzi-node-create |
| `list_nodes(root_path, depth)` | `kz_get_node_tree(root, depth)` | kanzi-node-create | 返回结构相似（树/路径）；插件可指定 root+depth |
| `get_property(node_path, property)` | `kz_get_property(node_path, property)` | kanzi-prop-set | 参数几乎一致；属性名用插件面板名（见 kanzi-properties-highfreq） |
| `set_property(node_path, property, value)` | `kz_set_property(node_path, property, value)` | kanzi-prop-set | 同上；值格式参考 skill（如 `@transformation2d:`、`@color:` 前缀） |
| `add_property(node_path, property_type, name)` | `kz_invoke` AddProperty | kanzi-prop-set | 插件用 kz_invoke 调 `AddProperty`（target=节点, method=AddProperty） |
| `remove_property(node_path, property)` | `kz_invoke` RemoveProperty | kanzi-prop-set | 同上，method=RemoveProperty |
| `list_properties(node_path)` | `kz_ref_properties(target)` | kanzi-prop-set | 插件 target=@objN 或节点路径 |
| `create_property(property_type, ...)`（自定义属性类型） | `kz_invoke` AddDynamicPropertyType | kanzi-proptype | 走 kz_invoke；完整流程见 kanzi-proptype |
| `create_binding(target, source, mode)` | `kz_invoke` CreateBinding 或专用绑定流程 | kanzi-binding | 绑定创建完整流程、表达式语法见 kanzi-binding |
| `create_resource(resource_type, name, ...)` | `kz_invoke` CreateResourceEntry | kanzi-resource-create | resourceID 用 `@string:` 前缀；见 kanzi-resource-create |
| `create_material(name, ...)` | `kz_invoke` CreateMaterial / CreateProjectItem<Material> | kanzi-material-brush / kanzi-asset-create | 参数化渐变材质三层关联见 kanzi-material-brush；普通材质见 kanzi-asset-create |
| `create_material_type_with_shaders(...)` | `kz_invoke` CreateProjectItem<MaterialType> + 属性到 uniform 绑定 | kanzi-shader | 完整 shader 流程见 kanzi-shader（Material/MaterialType/MaterialBrush 三层） |
| `create_shader_graph(name, ...)` | `kz_invoke` CreateProjectItem<ShaderGraph> | kanzi-shader | 见 kanzi-shader；shader 节点类型/规则见 kanzi-properties-all |
| `set_shader_graph_model(graph, model_json)` | `kz_invoke` SetShaderGraphModel | kanzi-shader | 同上 |
| `get_shader_graph_model(graph)` | `kz_invoke` GetShaderGraphModel | kanzi-shader | 同上 |
| `set_preprocessor_definition(...)` | `kz_invoke` SetPreprocessorDefinition | kanzi-shader | 值必须是整数（官方坑见 _05_error_corrections） |
| `create_trigger(node_path, trigger_type, ...)` | `kz_invoke` CreateTrigger | kanzi-trigger | Trigger 创建完整流程见 kanzi-trigger |
| `create_tag_filter(...)` | `kz_invoke` CreateTagFilter | kanzi-trigger | 同上 |
| `set_trigger_action_property(...)` | `kz_invoke` SetTriggerActionProperty | kanzi-trigger | 同上 |
| `create_state_manager(...)` / StateGroup / State | `kz_invoke` CreateProjectItem<StateManager> | kanzi-state-manager | 状态机完整生命周期见 kanzi-state-manager |
| `create_resource_entry(...)` | `kz_invoke` CreateResourceEntry | kanzi-resource-create | 见 kanzi-resource-create |
| `set_resource(node, resource_property, resource)` | `kz_invoke` SetResource / 资源引用 | kanzi-resource-set | 引用写法：直接素材用 `@obj`；Resource 条目用 KzResourceID；见 kanzi-resource-set |
| `save_project()` | `kz_save_project()` | kanzi-save-export | 一致；导出 kzb 见 kanzi-save-export |
| `delete_node(node_path)` | `kz_delete_node(node_path)` | kanzi-node-create | 一致 |
| `get_selected_item()` | `kz_get_node_tree`（看选中）或 kz_invoke | kanzi-node-create | 插件无独立选中工具，用 kz_invoke 调选中 API 或先取节点树 |
| `get_kind(node_path)` | `kz_invoke` GetTypeName / 类型探测 | kanzi-type-probe（kz_type_probe） | 插件用 kz_type_probe 探测类型，或 kz_invoke 读类型 |
| `import_3d_asset(...)` | `kz_invoke` ImportAsset3DSourceFile | kanzi-node-create / kanzi-asset-create | 导入流程见 versions/4.1.x/_02_task_recipes/import-3d-asset.md（翻译后执行） |
| `import_image(...)` | `kz_invoke` ImportImages | kanzi-asset-create | 见 versions/4.1.x/_02_task_recipes/import-image-workflow.md |
| `rename_node(...)` / `reparent_node(...)` / `reorder_child_nodes(...)` | `kz_invoke` RenameProjectItem / ReparentProjectItem / ReorderChildNodes | kanzi-node-create | 与官方同源命令，kz_invoke 直接调 |
| `set_preprocessor_definition` | `kz_invoke` SetPreprocessorDefinition | kanzi-shader | — |

## 2. 官方有、插件无直接对应 → 用 skill / kz_invoke 代替

| 官方工具 | 插件替代方案 |
|---|---|
| `create_node(node_type="Scene", ...)` 等特殊类型 | 若插件 kz_create_node 不支持该类型 → `kz_invoke CreateProjectItem<T>`（见 kanzi-node-create 的"插件节点"章节） |
| `create_material_type_with_shaders` | kanzi-shader 的完整三层流程（MaterialType + shader + 属性绑定） |
| `create_shader_graph` 的复杂节点（Math 运算等） | 官方 Shader Graph 节点集是封闭的（_05_error_corrections 有坑文档）；插件用 kz_invoke SetShaderGraphModel 传 JSON |
| `batch_*`（官方批量事务） | 插件相同机制：BeginBatchModification/CommitBatchModification 经 kz_invoke（versions/4.1.x/_06_best_practices/batch-tools-usage.md） |
| `get_stored_result` / `read_stored_result` / `search_stored_result` | 插件 `kz_fetch_result`（读外置结果文件） |

## 3. 参数差异速查（最容易错的地方）

| 场景 | 官方写法 | 插件写法 |
|---|---|---|
| 节点类型 | `node_type="Button 2D"` / `"Text Block 2D"`（显示名，带空格） | `type="Button2D"` / `"TextBlock2D"`（类型名，无空格） |
| 属性值颜色 | `"#FF0000"` 或颜色名 | `@color:...` 前缀（见 kanzi-resource-set） |
| 2D 变换 | `"x=10, y=20"` 等 | `@transformation2d:` 前缀（见 kanzi-transform） |
| 资源引用 | 直接资源对象 | `@obj`（直接引用素材）或 KzResourceID（引用 Resource 条目） |
| 本地化 | `get_localized_resource_list` 等 | `kz_loc_entry_*` 专用工具（V13，见 kanzi-localization） |
| 多工程 | — | `kz_list_projects` / `kz_select_project`（@proj: 前缀） |

## 4. 3.9.x 模式执行原则（翻译后的正确姿势）

1. **查 skill**：先用 skill MCP 的 `list_skills()` / `get_skill(name)` 拿对应 skill 全文（如要创建节点 → `get_skill("kanzi-node-create")`）。
2. **查属性**：`search_property("关键词")` 或读高频属性表（kanzi-properties-highfreq）。
3. **执行**：严格按 skill 的步骤 + 用 `kz_*` 工具，不要照抄官方配方里的工具名。
4. **刷新**：创建/修改后必须刷新工程树与 Preview（见 kanzi-refresh）。
5. **保存**：完成后 `kz_save_project`（见 kanzi-save-export）。

## 5. 4.1.x 官方模式（对照说明，不执行细节）

- 官方模式**不要**加载 kanzi-* 操作 skill（node-create/prop-set/binding 等全部跳过，调用方式不适用）。
- 直接用官方工具集（`tools/list` 实时返回为准），参数 schema 以 tools/list 为准，不脑补。
- 官方工具与插件 kz_* **同源**（同一批 Kanzi Studio API，Commands/CreateProjectItem/Batch 等），只是封装层不同——所以两边产出的工程对象等价，不存在"官方做的东西插件改不了"的问题。

## 6. 常见坑（来自 _05_error_corrections，翻译执行时注意）

- **不要**把官方配方里的工具名原样传给插件（"未知工具"错误）。
- `create_node` 的类型名**必须**翻译成插件类型名（Button 2D→Button2D）。
- 属性名尽量用插件面板名 / 高频属性表，官方属性名可能不同（见 kanzi-properties-highfreq）。
- Shader 相关：preprocessor 值必须是整数；Math 节点集是封闭的（官方文档即坑，见 _05_error_corrections）。
- 视觉相似 ≠ 实现相同：配方给的"看起来一样"的效果，要按 skill 的规范实现（versions/4.1.x/_05_error_corrections/visual-similarity-requires-evidence.md）。
