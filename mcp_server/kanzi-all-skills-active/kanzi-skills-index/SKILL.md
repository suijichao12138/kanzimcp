---
name: kanzi-skills-index
description: Kanzi 知识库导航索引（2026-12-28 改版）。操作知识已全部入知识库 versions/（3.9.x/4.1.x/common/plugins），本 skill 只导航：告诉 Copilot 用 query_knowledge 按版本检索 → get_knowledge_doc 取全文 → 执行。保留流程类 skill（main-protocol/execution-protocol）与铁律。
---

# Kanzi 知识库导航（2026-12-28 改版）

> **操作知识已全部入知识库**（`versions/` 目录，BGE-M3 双语检索）。
> 本文件是唯一常驻导航：告诉你怎么检索、按版本取知识、守住铁律。
> 已不需要子会话（2026-12-28 老隋定稿：skill 层面取消，主会话直发执行）。

## 🎛️ 版本探测（执行任何操作前，必读）

> 操作 Kanzi 前先确认当前工具集（`tools/list` 或 `kz_health`）：

- **3.9.x 插件模式**（工具集含 `kz_invoke`/`kz_create_node`/`kz_loc_*`）→ 检索 `version="3.9.x"`
- **4.1.x 官方模式**（工具集含 `create_node`/`list_nodes`/`get_property`/`create_binding`）→ 检索 `version="4.1.x"`
- 工具集为空/离线 → 反馈「Kanzi 未连接」，请先启动对应版本 Studio 并连好 relay。
- **两套工具名禁止混用**。同一轮操作只允许一套。

## 🔍 操作知识获取（唯一入口：知识库 MCP）

知识库 MCP（9001 网关 `/kanzi_knowledge_mcp`）工具：

| 工具 | 用途 |
|------|------|
| `query_knowledge(query, top_k=5, version=?)` | 按版本检索（version 可选：3.9.x / 4.1.x / common / plugin） |
| `get_knowledge_doc(name)` | 取某篇文档**全文**（默认 32000 字符，够整篇操作文档） |
| `list_knowledge_categories()` | 看知识库分类 |

> 索引重建不在此（工具已取消）：由 deployer 网页「知识库索引 → 创建/重建索引」启动独立进程（rebuild_index.py）。

**知识库结构**（versions/）：

| 版本参数 | 内容 | 位置 |
|---|---|---|
| `version="3.9.x"` | 插件模式全部操作知识（节点/属性/动画/binding/截图/资源/状态机/本地化…） | `versions/3.9.x/operations/`（23 篇） |
| `version="4.1.x"` | 官方模式操作知识（任务配方 37 篇 + 渲染效果配方 12 篇，官方工具名） | `versions/4.1.x/`（50 篇） |
| `version="common"` | 公共知识：属性速查表 + 概念 + 错误修正 + 最佳实践 + 指南（tool-mapping/命名/执行铁律） | `versions/common/`（64 篇） |
| `version="plugin"` | 插件文档（maps/monitor/particles/profilinghelper，110 篇） | `zh/<插件名>/` |

**标准执行流程**：

1. **探测版本**（见上）。
2. **检索** → `query_knowledge("任务关键词", version="当前版本")` 命中 → `get_knowledge_doc(文档名)` 取全文。
3. **跨版本翻译**（官方文档要按 3.9.x 执行）→ `get_knowledge_doc("versions/common/guides/tool-mapping-3.9-vs-4.1.md")` 翻译成 `kz_*` 再执行。
4. **属性名不确定** → `query_knowledge("属性关键词", version="common")`（属性速查表）。
5. **插件功能**（maps/monitor/particles）→ `query_knowledge("插件关键词", version="plugin")`。
6. **未命中/内容不完整** → **不脑补参数**，向用户说明缺什么，或检索别的关键词再试一次。
7. **完全按文档执行**：取到全文后必须通读，严格按照文档步骤执行，禁止自由发挥。

## 📋 任务 → 知识库文档速查（3.9.x 插件模式）

| 任务 | 文档（versions/3.9.x/operations/） |
|---|---|
| 创建节点（EmptyNode2D/TextBlock2D/插件节点/九宫格） | `kanzi-node-create.md` |
| 布局节点（StackLayout2D） | `kanzi-layout.md` |
| 属性增删改查 | `kanzi-prop-set.md` |
| 文本内容/排版 | `kanzi-textblock.md` |
| 变换定位 | `kanzi-transform.md` |
| Prefab 模板/占位符 | `kanzi-prefab.md` |
| 创建别名 Alias | `kanzi-alias.md` |
| 多工程切换 | `kanzi-project-switch.md` |
| 绑定 + 表达式 | `kanzi-binding.md` |
| 动画全流程 | `kanzi-animation.md` |
| 状态机 | `kanzi-state-manager.md` |
| 触发器 | `kanzi-trigger.md` |
| 创建 Resource 条目 | `kanzi-resource-create.md` |
| 创建素材（颜色刷/纹理/字体） | `kanzi-asset-create.md` |
| 设置资源引用 | `kanzi-resource-set.md` |
| 渐变材质笔刷 | `kanzi-material-brush.md` |
| Shader 操作 | `kanzi-shader.md` |
| 本地化全流程 | `kanzi-localization.md` |
| 保存/导出 kzb | `kanzi-save-export.md` |
| 截图（先刷 Preview） | `kanzi-screenshot.md` |
| 刷新 Preview | `kanzi-refresh.md` |

## 🗂️ 保留的流程类 skill（skill MCP 获取）

| skill | 用途 |
|---|---|
| `kanzi-main-protocol` | 任务拆解/需求理解/调度（主会话） |
| `kanzi-task-execution-protocol` | 执行铁律（正确性规则） |
| `kanzi-monitor-main` / `kanzi-monitor-task` | 实机设备测试（串口 monitor 控制台，独立体系） |

> ⚠️ 实机测试与 Studio 操作是**两套独立体系**：实机用 monitor 插件控制台，**不用** kz_* Studio 工具；Studio 操作**不用**串口命令。

## ⚠️ 上下文铁律

1. **只常驻**：本导航（小）。
2. **一切操作内容走知识库**（query_knowledge → get_knowledge_doc），不整读大文件。
3. **绝不**反复调工具试错 —— 拿不到就换关键词再试一次，或直接问。
4. **🚫 绝不重启 / 关闭 / 退出 Kanzi Studio！** 这些操作会造成未保存内容丢失、且断连后可能再也连不上。**禁止**：重启 Studio、`CloseProject()`、`CloseSolution()`、`ExitApplication()`、杀 Studio 进程。遇到 Studio 卡死/异常 → 停止当前操作、重新枚举 ref 恢复连接；需要真重启/关闭时交给老隋人工处理，不自己操作。
5. **🔁 批量操作必须成对**：`BeginBatchModification` 和 `CommitBatchModification` **必须成对出现**（不成对会卡死 Studio）。创建状态机的脚本必须把 state/stateobject 的**创建 + 设置**全部包进同一个 batch。
6. **🔌 脚本必须单连接执行所有调用**：一个脚本**只建一次连接**，**所有调用复用同一连接**提交。**禁止每次调用都重新连接/新开进程**（会造成 @obj ref 缓存失效、batch 事务跨连接错乱、触发 Studio 崩溃）。
7. **新建内容后不需要刷新；只有截图前必须刷新 Preview！**（2026-12-28 老隋定稿）任何创建操作完成后直接继续下一步（Studio 自动更新）。**只有截图之前必须先 RestartPreview 刷新 Preview**（否则截到旧画面）。

## 🚫 命名铁律（所有创建/命名操作通用）

> 所有需要命名的操作 —— **创建节点 / 资源 / 动画 / 别名 / 属性类型 / 本地化条目 / 变量 / 参数** 等 —— 名字必须满足：

1. **禁止**特殊字符：`\` `/` `|` `.` `:` `*` `?` `"` `'` `<` `>` 空格 等。
2. **允许中文，推荐英文**（中文名可用，但英文更稳妥，避免跨工具编码问题）。
3. **不能以数字开头**（部分 API 限制）。

**错误示例**（一律不能用）：`text/header` ❌ `bg.1` ❌ `a|b` ❌ `C:\temp` ❌ `new node` ❌
**正确示例**：`text_header` / `bg_1` / `header-text` / `kzGradientType_yy` / `标题文本` ✅

> 详细见 `get_knowledge_doc("versions/common/guides/naming-rules.md")`。

## 🚫 资源引用写法（两种，别混！）

| 你要引用的是… | 写法 | 示例 |
|---|---|---|
| **素材/资源对象**（brush/纹理/字体/状态机，先用 get_Children 拿到它的引用） | `@obj<引用>` | `args=["Node2D.ForegroundBrush", "<颜色刷ref>"]` |
| **Resource 条目**（ResourceDictionary 里用 resourceID 注册的条目） | `KzResourceID:资源名` | `args=["Node2D.ForegroundBrush", "KzResourceID:FFFFFF"]` |

> ⚠️ 前缀拼写：是 `KzResourceID:`，不是 `resourceID:` / `resource:`（少 `Kz` 会失败）。
