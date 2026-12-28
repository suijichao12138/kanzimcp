---
name: 执行铁律（通用）
version: common
category: guides
description: Kanzi 操作执行的正确性铁律：禁止自由发挥、禁止脑补参数、版本探测先行、命令序列化执行。3.9.x 与 4.1.x 通用。
---

# 执行铁律（双版本通用）

> 来源：kanzi-task-execution-protocol / kanzi-main-protocol 提炼。执行任何 Kanzi 操作前必读。

## 1. 版本探测先行（最高优先）

执行任何操作前，先确认当前工具集：
- 工具集含 `kz_invoke`/`kz_create_node`/`kz_loc_*` → **3.9.x 插件模式** → 用 `kz_*` 工具，查 `versions/3.9.x/operations/` 知识
- 工具集含 `create_node`/`list_nodes`/`get_property`/`create_binding` → **4.1.x 官方模式** → 用官方工具，查 `_02_task_recipes` 等官方文档
- **两套工具名禁止混用**。同一轮操作只允许一套。
- 版本探测方式：`kz_health`（插件模式）或 `tools/list`（官方模式）

## 2. 禁止自由发挥、禁止脑补参数

- 执行步骤严格按知识库文档/官方文档，**不自行设计流程**
- 参数值来自任务描述或数据源，**不猜测**；不确定就查文档或问用户
- 属性名用面板名（见 `versions/common/properties/kanzi-properties-highfreq.md`），不自己编

## 3. 命令序列化执行

- 操作按顺序分组执行，每步确认返回后再下一步
- 涉及创建：先查重（见 naming-rules），已存在跳过
- 任何一步失败：记录失败原因，不掩盖、不继续盲目执行

## 4. 结果回报规范

- 成功：列出创建/修改的对象清单（名称、路径、数量）
- 部分失败：列出成功的 + 失败的（含原因），不报"全部成功"
- 存在跳过：注明「N 个已存在跳过」

## 5. 新建后不需要刷新，截图前必须刷新 Preview

- 创建/修改对象后**不需要**手动刷新工程树（MCP 自动）
- **截图前**必须 RestartPreview 刷新 Preview，否则截图可能是旧的

## 6. 版本冲突时的处理

- 官方文档（4.1.x 工具名）与 3.9.x 插件执行冲突时：先用 `versions/common/guides/tool-mapping-3.9-vs-4.1.md` 翻译成当前版本工具名
- 翻译后仍不确定 → 不执行，问用户
