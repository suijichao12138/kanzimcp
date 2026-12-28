---
name: kanzi-layout
description: Kanzi 布局节点：StackLayout2D 创建、方向设置（StackLayoutConcept.Direction 用 @int 强转）、要点。节点创建基础见 kanzi-node-create。
---
## 🔍 知识库优先（2026-12-28 老隋定稿）

> 执行本 skill 前，**先调 `query_knowledge` 检索相关知识**（9001 网关 `/kanzi_knowledge_mcp`，BGE-M3 中英双语）：
> - **命中且适用于当前版本** → 按知识库内容执行（注意版本：官方文档是 4.1.x 工具名，3.9.x 插件模式须先查 `tool-mapping-3.9-vs-4.1` 映射表翻译成 `kz_*` 再执行；zh/ 插件文档按对应插件版本理解）。
> - **未命中/不完整** → 按本 skill 步骤执行（skill 是 3.9.x 插件模式的完整任务单元）。
> 检索关键词用任务主题（如"创建按钮" / "动画关键帧" / "binding"）。


# 布局节点

### 🌟 布局节点（StackLayout2D 横向/纵向，2026-08-10 实测打通）

> 在 2D 界面里做横向/纵向自动排布，用 **`StackLayout2D`** 节点（不是 3D 的 `StackLayout3D`）。方向由 `StackLayoutConcept.Direction` 控制。

### 创建（kz_create_node type=StackLayout2D）
```python
# 横向布局节点
kz_create_node parent=<父节点路径> type=StackLayout2D name=layout_h   # → <新节点ref>
# 纵向布局节点
kz_create_node parent=<父节点路径> type=StackLayout2D name=layout_v   # → <新节点ref>
```

### 设方向（⚠️ 必须用 @int: 强转整数）
> `StackLayoutConcept.Direction` 是 **CustomEnum**，枚举值（get_Options 查到）：**X=0(横向) / Y=1(纵向) / Z=2**。
> ⚠️ **唯一能设成功的方式是 `set_Item` + `@int:` 前缀**。裸 `int`、`@enum:Y`、字符串 `"Y"`、`Set` 方法**全部报错** `cannot be converted to studio internal property value`。

```python
# layout_h 横向 = X = 0（默认即是 0）
# layout_v 纵向 = Y = 1 → 必须 @int:1
kz_invoke target=/Screens/Screen/RootPage/layout_v method=set_Item args=["StackLayoutConcept.Direction", "@int:1"]  # ✅
# 读回 get_Item → 1 即成功
kz_invoke target=.../layout_v method=get_Item args=["StackLayoutConcept.Direction"]  # → 1
```

### 要点
- 类型 `StackLayout2D`（2D），方向属性是 `StackLayoutConcept.Direction`（不是 `Layout2D.Orientation`）。
- 方向枚举：X=横向排 / Y=纵向排 / Z。查询用 `get_Properties` 拿 Direction 属性 → `get_Options` 看 KeyValuePair [X,0]/[Y,1]/[Z,2]。
- 设值铁律：CustomEnum + `set_Item` → **必须 `@int:枚举值`**。

