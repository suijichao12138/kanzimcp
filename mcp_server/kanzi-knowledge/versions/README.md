---
name: 版本化知识库结构说明
version: common
category: guides
description: 知识库 versions/ 目录结构总览：3.9.x 插件模式操作、4.1.x 官方模式操作、公共知识（属性/指南）、插件知识。AI 按版本检索的入口说明。
---

# versions/ — 版本化知识库

> 2026-12-28 老隋定稿：知识库按版本组织，AI 探测版本后检索对应版本知识，只保留流程类 skill，不需要子会话。

## 目录结构

```
versions/
├── 3.9.x/operations/        ← 3.9.x 插件模式操作知识（23 个，由 kanzi-* 操作 skill 转换）
│   ├── kanzi-node-create.md（kz_create_node 步骤+坑）
│   ├── kanzi-prop-set.md（set_Item/AddProperty）
│   ├── kanzi-screenshot.md（截图流程：先刷 Preview）
│   └── …（alias/animation/asset-create/binding/layout/…）
├── 4.1.x/                   ← 4.1.x 官方模式【纯操作】（50 篇）
│   ├── _02_task_recipes/（37 篇任务配方，官方工具名）
│   ├── _07_render_effects/（12 篇具体效果配方：ShadowMap/Reflections/Bloom…）
│   └── operations/README-index.md（导航）
├── common/                  ← 公共知识（64 篇，不按版本区分）
│   ├── concepts/（领域概念：StateManager/Trigger/属性参考，29）
│   ├── patterns/（工程模式，5）
│   ├── errors/（错误修正，16）
│   ├── best-practices/（最佳实践，6）
│   ├── render-effects/（渲染效果通用框架/约束，2）
│   ├── properties/（属性速查：全量+高频，2）
│   └── guides/（tool-mapping/命名铁律/执行铁律，3）
└── plugins/                 ← 插件知识导航（maps/monitor/particles/profilinghelper）
    └── <插件名>/README.md（正文在 zh/<插件名>/）
```

## AI 检索规则（写入 system prompt）

1. **先探测版本**：tools/list 看工具集 → 确定 3.9.x（含 kz_*）或 4.1.x（官方工具名）
2. **带版本检索**：`query_knowledge(query, version="3.9.x"|"4.1.x"|"common"|"plugin")`
3. **命中 → 取全文**：`get_knowledge_doc(name)`（默认 32000 字符，够整篇 skill）
4. **跨版本翻译**：官方 4.1.x 文档要按 3.9.x 执行时，先查 `common/guides/tool-mapping-3.9-vs-4.1.md`
5. **版本过滤说明**：version 参数按文档 front matter 的 `version`/`kanzi_version` 字段过滤；`versions/4.1.x/` 下官方目录自动标记 4.1.x；zh/ 自动标记 plugin；`versions/3.9.x/` 自动标记 3.9.x
