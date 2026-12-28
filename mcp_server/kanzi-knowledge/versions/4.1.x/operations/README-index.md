---
name: 4.1.x 官方模式操作索引
version: 4.1.x
category: operations
mode: official
description: Kanzi 4.1.x AI Assistant 模式的操作知识索引。官方文档（versions/4.1.x/_02_task_recipes 等目录）使用官方工具名（create_node/set_property/list_nodes/create_binding 等），本文说明如何定位和使用。
---

# 4.1.x 官方模式操作知识索引

> 本文档是 4.1.x 官方模式的知识导航。**实际操作文档位于 `versions/4.1.x/` 下的官方目录中**（`_02_task_recipes` 等），它们用官方 4.1.x 工具名编写。

## 版本判定

- **4.1.x 官方模式**：工具集含 `create_node` / `list_nodes` / `get_property` / `create_binding`（tools/list 实时为准）
- 用官方工具直接执行，**不加载 kanzi-* 操作 skill**（那是 3.9.x 插件模式），禁止混用两套工具名

## 官方文档分布（2026-12-28 重组：操作留 4.1.x，说明抽公共）

**4.1.x 只放具体操作**（50 篇）：

| 目录 | 内容 | 篇数 |
|---|---|---|
| `versions/4.1.x/_02_task_recipes` | 任务配方（render-pass、animation、shader-graph 等完整流程） | 37 |
| `versions/4.1.x/_07_render_effects` | 具体渲染效果配方（ShadowMap/Reflections/SSAO/Bloom 等） | 12 |
| `versions/4.1.x/operations/README-index.md` | 本导航 | 1 |

**抽到公共的知识**（`versions/common/`，不按版本区分）：

| 目录 | 内容 | 篇数 |
|---|---|---|
| `common/concepts` | 领域概念（原 _03_domain_concepts：StateManager/Trigger/节点类型/属性参考） | 29 |
| `common/patterns` | 工程模式（原 _04_project_patterns：HMI/车辆/管线架构） | 5 |
| `common/errors` | 错误修正（原 _05_error_corrections：常见坑与解法） | 16 |
| `common/best-practices` | 最佳实践（原 _06_best_practices：binding-cookbook、validation-playbook 等） | 6 |
| `common/render-effects` | 渲染效果通用框架/约束（cookbook base、修改约束） | 2 |
| `common/properties` | 属性速查表（全量 + 高频） | 2 |
| `common/guides` | 通用指南（tool-mapping、命名铁律、执行铁律） | 3 |

## 使用流程（4.1.x 官方模式）

1. `query_knowledge(query, version="4.1.x")` 检索官方操作知识
2. 命中 → `get_knowledge_doc(name)` 取全文 → 按官方工具名执行
3. 关键文档：`versions/4.1.x/_02_task_recipes/render-pass-quickstart.md`（渲染管线起步）、`versions/common/best-practices/binding-cookbook.md`（绑定配方）、`versions/common/guides/tool-mapping-3.9-vs-4.1.md`（跨版本翻译）

## 与 3.9.x 插件模式的差异（速查）

| 官方 4.1.x | 插件 3.9.x |
|---|---|
| `create_node(node_type, node_name, parent_path)` | `kz_create_node(parent, type, name)` |
| `set_property(node_path, property, value)` | `kz_set_property(node_path, property, value)` |
| `create_binding(...)` | `kz_invoke` CreateBinding |
| 类型名带显示名（`Button 2D`） | 类型名紧凑（`Button2D`） |

> 详细映射见 `versions/common/guides/tool-mapping-3.9-vs-4.1.md`（version=common，两版本都可用）。
