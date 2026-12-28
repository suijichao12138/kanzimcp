---
name: 命名铁律（通用）
version: common
category: guides
description: Kanzi 创建任何东西（节点/资源/动画/别名/条目）的命名规则，3.9.x 与 4.1.x 通用。
---

# 命名铁律（创建前必读，双版本通用）

> 创建任何东西（节点/资源/动画/别名/条目）时，**名字禁止特殊字符**：`\` `/` `|` `.` `:` `*` `?` `"` `'` `<` `>` 空格。
> **允许中文，推荐英文**（中文名可用，但英文更稳妥，避免跨工具编码问题）。
> 不要以数字开头（部分 API 限制）。
> 错误：`text/header` `bg.1` `a|b` `C:\temp` `new node`；正确：`text_header` `bg_1` `标题文本` `header-text`。

## 创建前查重（幂等铁律）

> 操作可能被重派重试，**不假设本次任务全新**。创建前先查父节点下是否已存在同名节点，**已存在则跳过创建**，回报注明「N 个已存在跳过」。

```python
# 3.9.x 插件模式：枚举父节点子项，比对名称（同名即已存在）：
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<父节点路径>","method":"get_Children","args":[]}}})
# 4.1.x 官方模式：list_nodes(root_path, depth) 看返回项 name。
#   本次要创建的节点名已在列表 → 跳过创建（记入「已存在跳过」）；
#   不在 → 才创建。
```

## 资源/别名/条目同规则

- 资源条目 resourceID 用 `@string:` 前缀（3.9.x 插件模式）
- 别名 Alias 名同样遵守上述字符限制
- 本地化条目 key 命名同理
