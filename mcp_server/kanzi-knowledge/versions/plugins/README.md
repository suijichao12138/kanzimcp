---
name: 插件知识索引
version: common
category: plugins
description: Kanzi 插件（Maps/Monitor/Particles/ProfilingHelper）知识导航。插件文档正文在 zh/<plugin>/ 目录，本文说明如何定位和检索。
---

# 插件知识（versions/plugins/）

> 插件文档正文位于 `zh/<插件名>/`（中文插件帮助文档，BGE-M3 双语检索）。
> `versions/plugins/<插件名>/README.md` 是各插件的索引与要点速查。

## 插件列表

| 插件 | 文档位置 | 说明 |
|---|---|---|
| Maps | `zh/maps/` (58篇) | Kanzi Maps 0.5.5：地图渲染、后端、数据源、教程 |
| Monitor | `zh/monitor/` (27篇) | Kanzi Monitor 1.9.2：性能分析、Overwatch、Web UI、MCP server |
| Particles | `zh/particles/` (15篇) | Kanzi Particles：粒子发射器/affector/collider |
| ProfilingHelper | `zh/profilinghelper/` (10篇) | Profiling Helper：Perfetto/Chrome 可视化 |

## 使用方式

1. `query_knowledge("maps 地图渲染", version="plugin")` 或直接查插件名
2. 命中 → `get_knowledge_doc("zh/maps/xxx.md")` 取全文
3. 插件文档按对应插件版本理解（front matter 带 kanzi_version）
