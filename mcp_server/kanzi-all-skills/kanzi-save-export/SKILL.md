---
name: kanzi-save-export
description: Kanzi Studio 工程保存和 kzb 导出操作。通过 GeneratedCommandInvoker（@studio.get_Commands 获取）执行 SaveProject(Project) 和 ExportBinary(Project) 命令。
---
## 🔍 知识库优先（2026-12-28 老隋定稿）

> 执行本 skill 前，**先调 `query_knowledge` 检索相关知识**（9001 网关 `/kanzi_knowledge_mcp`，BGE-M3 中英双语）：
> - **命中且适用于当前版本** → 按知识库内容执行（注意版本：官方文档是 4.1.x 工具名，3.9.x 插件模式须先查 `tool-mapping-3.9-vs-4.1` 映射表翻译成 `kz_*` 再执行；zh/ 插件文档按对应插件版本理解）。
> - **未命中/不完整** → 按本 skill 步骤执行（skill 是 3.9.x 插件模式的完整任务单元）。
> 检索关键词用任务主题（如"创建按钮" / "动画关键帧" / "binding"）。


# Kanzi Studio 保存 & 导出

## 🚀 多工程切换（2026-08-17 实测打通，v12）

bridge 支持多工程操作。默认 `@project` 指向 ActiveProject，可在多工程间随时切换，两种方式：

**① `kz_select_project` 切换 `@project` 作用目标（推荐）**
```json
{"name":"kz_select_project","arguments":{"name":"hmi-alarm"}}
// ✅ 已切换到工程: hmi-alarm（之后 @project 相关操作作用于该工程；ActiveProject 不变）

{"name":"kz_select_project","arguments":{"name":""}}
// ✅ 已切回 ActiveProject: cluster_hmi
```

**② `@proj:<工程名>[/路径]` 前缀独立引用某工程（不切 @project）**
```json
{"name":"kz_invoke","arguments":{"target":"@proj:hmi-alarm/Prefabs/warning","method":"get_Name","args":[]}}
```

**要点：**
- `kz_list_projects` 列出所有已打开工程（标 `[Active]` / `[Primary]`）。
- **select 到哪个工程就操作哪个；与工程是否 Active 无关**——次级工程上读写（建节点/保存）都正常。
- 切到某工程后，`/Screens/...`、`/Prefabs/...` 等路径都指该工程；要回 ActiveProject 再 select 空串。
- 全程 **ActiveProject 不变**（方案 A 承诺），不打扰你在 Studio 正编辑的工程。


> ⚠️ **不要用 `kz_save_project` 工具保存！** 该工具分派到 `SaveProject()` 内部找 `Save` 方法反射不到（@project 包装类型无公开 Save），落到 `ExecuteCommand("Save")` fallback 又反射不到 `ExecutePluginCommand`，报 "找不到 ExecutePluginCommand"。**正确保存方式如下（通过 GeneratedCommandInvoker）**。

## 概述

Kanzi ProjectPluginWrapper 没有直接暴露 Save/ExportKZB 方法。保存和导出操作通过 `@studio` 的 `Commands` 属性（`GeneratedCommandInvoker` 类型）执行。

## 执行流程

### 第1步：获取命令执行器

通过 `@studio.get_Commands()` 获取 `GeneratedCommandInvoker` 对象。

```python
r = mcp({
    "jsonrpc": "2.0", "id": "1",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": "@studio",
            "method": "get_Commands",
            "args": []
        }
    }
})
```

返回示例：
```json
{
  "ref_id": "<命令执行器ref>",
  "type": "GeneratedCommandInvoker",
  "fullType": "Rightware.Kanzi.Tool.ApplicationCommon.Plugin.GeneratedCommandInvoker"
}
```

**注意**：ref_id 每次连接或不同上下文可能变化，需要动态获取，不要硬编码。

### 第2步：保存工程

使用 `SaveProject(Project)` 方法，参数传 `@project`。

```python
r = mcp({
    "jsonrpc": "2.0", "id": "2",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": "<命令执行器ref>",      # GeneratedCommandInvoker 的 ref
            "method": "SaveProject",
            "args": ["@project"]       # @project 自动解析为当前工程对象（v4 已修复 args 解析）
        }
    }
})
```

成功返回：`✅ 调用成功（无返回值）`

> ✅ **v4 实测确认**：`@project` 作为 `args` 参数现在能正确解析成工程对象（此前会当字符串导致"找不到与参数(String)匹配"）。

### 第3步：导出 kzb

使用 `ExportBinary(Project)` 方法。

```python
r = mcp({
    "jsonrpc": "2.0", "id": "3",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": "<命令执行器ref>",
            "method": "ExportBinary",
            "args": ["@project"]
        }
    }
})
```

成功返回：`✅ 调用成功（无返回值）`

> ⚠️ **地址规则**：若环境已配置好相关 MCP（如 nlp_worker config.yaml 的 `mcp_servers` 或部署机已建网关），**必须使用已配置的 MCP 地址**；`<kz_mcp_http机IP>` 仅为通用占位符（未配置时的示例写法）。

## 完整 Python 示例

> 💡 以下脚本 = 上方第 1~3 步的完整拼装版（同一调用序列：get_Commands → SaveProject → ExportBinary），便于直接复制执行；不是另一套流程。

```python
# HTTP MCP：POST http://<kz_mcp_http机IP>:9001/mcp（Header X-Kanzi-User: <用户名>）
# 调用：JSON-RPC tools/call {"name":"kz_invoke","arguments":{"target":...,"method":...,"args":[...]}}
# 下面 mcp({...}) 调用 = 对 kz_invoke 工具的一次调用（tools/call JSON-RPC）。

# 1. 获取命令执行器
r = mcp({
    "jsonrpc": "2.0", "id": "1",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": "@studio",
            "method": "get_Commands",
            "args": []
        }
    }
})

lines = r["result"]["content"][0]["text"]
m = re.search(r'@obj(\d+)', lines)
cmd_ref = '@obj' + m.group(1)

# 2. 保存
mcp({
    "jsonrpc": "2.0", "id": "2",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": cmd_ref,
            "method": "SaveProject",
            "args": ["@project"]
        }
    }
})

# 3. 导出 kzb
mcp({
    "jsonrpc": "2.0", "id": "3",
    "method": "tools/call",
    "params": {
        "name": "kz_invoke",
        "arguments": {
            "target": cmd_ref,
            "method": "ExportBinary",
            "args": ["@project"]
        }
    }
})

ws.close()
```

## 相关类的关键方法

### GeneratedCommandInvoker 可用方法（部分）

| 方法 | 说明 |
|------|------|
| `SaveProject(Project)` | 保存指定工程（实测 ✅） |
| `SaveProject(Project, String, Boolean, Boolean, Boolean, Boolean)` | 保存到指定路径（第二参 savePath，另存） |
| `SaveAllProjects()` | 保存所有打开工程 |
| `ExportBinary(Project)` | 导出指定工程的 kzb（实测 ✅） |
| `ExportBinary(Project, Boolean)` | 导出，第二参 = 主题/本地化资源是否分开导出 |
| `ExportBinary(Project, Boolean, Boolean)` | 导出，第二参同上 + 第三参是否导出 XML |
| `ExportBinary(Project, FileInfo)` | 导出到指定文件（第二参必须是 FileInfo 对象） |
| `ExportAllProjectBinaries()` | 导出所有工程的 kzb |
| `ExportBinaryWithApplication(Project)` | 导出含 application 配置的 kzb |
| `RestartPreview()` | **刷新 Preview**（重启 Preview 进程；截图前必须先调它，见 kanzi-refresh） |
| `SelectProjectItems(ProjectItem)` / `SelectProjectItems(string 路径)` | **刷新工程树**：选中工程项（传 @obj 引用或 `/Screens/...` 路径），工程树滚动定位并刷新显示。**2026-12-28 新规则：新建后默认不需要调用**（Studio 自动更新），仅确认未更新时用（见 kanzi-refresh + index 铁律 8） |
| `StartPreview(Project, bool, bool)` / `StopPreview()` | Preview 启停 |

> 🔁 **刷新工程树 / 刷新 Preview 的完整用法见 `kanzi-refresh` skill**（拿 Commands → SelectProjectItems / RestartPreview 三步）。

> ⚠️ **重载签名区分（2026-11-09 实机探测确认）**：反射桥按参数类型自动匹配重载，传参必须对号（下面签名是 kz_type_probe 对 GeneratedCommandInvoker 的实测结果）：
> - **`SaveProject` 常用形态**：
>   - `SaveProject(Project)` → 传 `["@project"]` → 保存工程到当前路径（**最常用，实测 ✅**）；
>   - `SaveProject(Project, string savePath, bool continueWorkingInOldPath, bool isAsynchronous, bool clearDirtyFlag, ...)` → 第二参 `@string:` 绝对路径另存（参数多，不常用）。
> - **`ExportBinary` 常用形态**：
>   - `ExportBinary(Project)` → 传 `["@project"]` → 导出到 Binary Export Directory（**最常用，实测 ✅**）；
>   - `ExportBinary(Project, FileInfo fileName)` → 第二参必须是 **FileInfo 对象**（字符串路径不能直接转，实测 `@string:` 路径报「找不到与参数 (Project, String) 匹配的重载」）；指定路径导出需先构造 FileInfo（反射桥暂不支持直接传，如确需指定路径改用官方命令 `ExportBinary "路径.kzb"`）。
>   - `ExportBinary(Project, bool exportThemesAndLocaleResourcesSeparately[, bool exportXml])` → 第二参 bool 控制**主题/本地化资源是否分开导出**（不是“覆盖”）。
> - **判断口诀**：默认位置保存/导出传 `["@project"]`；要传第二参先 `kz_type_probe` 确认该参数类型再传。参数类型写错会报「找不到与参数匹配的重载」。

> 🚫 **禁止调用的方法（会造成关闭/退出，绝不能用）**：
> - `CloseProject()`（关闭当前工程）
> - `CloseSolution()`（关闭解决方案）
> - `ExitApplication()`（退出 Kanzi Studio）
>
> 关闭/退出 Studio 会丢失未保存内容，且断连后可能再也连不上。**助手绝不执行这些**；需要关闭/退出时交给用户人工操作。

## 相关路径

- 工程路径：`@project.get_FileSystemPath()`
- 导出目录：`@project.get_BinaryExportDirectory()`

## v4 参数标识符总表（通用）

所有 Kanzi skill 共用。`target` 与 `args` 参数都支持以下标识符（v4 插件已全部实测通过）。

### 基础类型

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@string:值` | 强制字符串（数字/布尔不再自动转） | `@string:123` → `"123"` |
| `@int:` / `@long:` | 强制整数 | `@int:255` |
| `@float:` / `@double:` / `@decimal:` | 强制浮点 | `@float:36` |
| `@bool:true` | 强制布尔 | `@bool:true` |
| `@byte:` / `@char:` | 字节 / 字符 | `@byte:200` |
| `@null` | 可空参数置 null（无冒号） | `CreateIntProperty(...,"@null")` |

### 引用 / 对象

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@obj:X` | 对象缓存引用（等价 `@objX`，target 与 args 均可用） | `@obj:706`（示例） |
| `@node:/path` | 节点路径（target 与 args 均可用） | `@node:/Screens/.../text` |
| `@project` / `@studio` | 工程/Studio 对象（target 与 args 均可用，v4 已修 args 解析） | `args:["@project"]` |
| `@type:名字` | .NET Type 对象（如 `@type:string`） | `CreateProperty<T>` |
| `@enum:名字` | 精准枚举转换（如 `@enum:WHOLE_PROPERTY`） | `@enum:WHOLE_PROPERTY` |
| `@dict:k=v,k=v` | 字典（CreateCustomEnumProperty options） | `@dict:off=0,on=1` |

### 向量

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@vector:x,y` | Vector2 | `@vector:0,0` |
| `@vector3d:x,y,z` | Vector3 | `@vector3d:0,0,0` |
| `@quaternion:x,y,z,w` | Vector4/四元数 | `@quaternion:0,0,0,1` |

> **规则**：有标识 → 必须按标识解析；无标识 → 自动猜测兜底（兼容旧调用）。`@obj:` / `@node:` 在 `target` 位置（走 `ResolveObject`）与 `args` 位置（走 `ResolveSingleArg`）都支持。
