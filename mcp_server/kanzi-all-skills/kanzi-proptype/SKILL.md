---
name: kanzi-proptype
description: Kanzi 创建自定义属性类型（Property Types / DynamicProperty）：AddDynamicPropertyType、属性类型创建与使用。
---
## 🔍 知识库优先（2026-12-28 老隋定稿）

> 执行本 skill 前，**先调 `query_knowledge` 检索相关知识**（9001 网关 `/kanzi_knowledge_mcp`，BGE-M3 中英双语）：
> - **命中且适用于当前版本** → 按知识库内容执行（注意版本：官方文档是 4.1.x 工具名，3.9.x 插件模式须先查 `tool-mapping-3.9-vs-4.1` 映射表翻译成 `kz_*` 再执行；zh/ 插件文档按对应插件版本理解）。
> - **未命中/不完整** → 按本 skill 步骤执行（skill 是 3.9.x 插件模式的完整任务单元）。
> 检索关键词用任务主题（如"创建按钮" / "动画关键帧" / "binding"）。


## 自定义属性类型 — 创建属性（Property Types）

### 🔍 创建前查重（幂等，2026-10-26 加，协议铁律第17条）

> 子会话可能被重派重试，**不假设本次任务全新**。创建属性类型前先查 PropertyTypeLibrary 里是否已存在同名属性类型，**已存在则跳过创建**，回报注明「N 个已存在跳过」。

```python
# 枚举已有属性类型（名称唯一）：
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"@project","method":"get_PropertyTypeLibrary","args":[]}}})
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<PropertyTypeLibrary ref>","method":"get_ProjectPropertyTypes","args":[]}}})
# → 比对名称（get_Name），本次要创建的属性名已存在 → 跳过创建（记入「已存在跳过」）
```

### 获取属性类型库

```python
r = mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"@project","method":"get_PropertyTypeLibrary","args":[]}}})
# 返回 ref_id = <属性库ref>（编号每次连接会变）

ptlib = "<属性库ref>"  # 每次 Studio 重启（仅人工操作，助手绝不重启）后需要重新获取
```

### 1. 创建 String / Text 属性（v4 实测通过）

用 `CreateProperty` + `@type:string` 创建 string 类型属性。

`CreateProperty(Type dataType, string name, string displayName, string category)` — 4 参数（泛型 `CreateProperty<T>(name,displayName,category)` 也可）

```python
# @type:string → 解析成 System.String 类型，泛型<T> 构造成功（实测 ✅）
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateProperty","args":["@type:string", "mcptest.text", "文本属性", "mcptest"]}}})
# 返回 PropertyTypePluginWrapper`1[[System.String]] 的 ref_id，即创建成功
# 等价泛型写法（若想走泛型重载）:
#   args:["mcptest.text", "文本属性", "mcptest"]  → CreateProperty<string>
```

**其他数据类型也可用 `@type:` 创建**（`@type:int`/`@type:float`/`@type:bool` 等 CLR 类型，及 `Vector2`/`Vector3` 等 Kanzi 数学类型）。

> 提示：给节点加 string 属性实例用 `AddProperty` + `@string:属性名`（见上方核心原则），这里 `CreateProperty` 是**创建属性类型**。

### 2. 创建 IntProperty

`CreateIntProperty(name, displayName, category, lowerBound, upperBound, step)` — 6 参数，**没有 Description 参数**。

**可空边界参数用 `@null`（v4 实测通过）**：

```python
# 带上界/下界/步长
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateIntProperty","args":["mcptest.value", "mcp创建属性测试", "mcptest", 0, 255, 1]}}})

# 边界/步长全部不限制（传 @null）— 实测通过
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateIntProperty","args":["V4Test.intNull", "Int Null", "V4Test", "@null", "@null", "@null"]}}})
# 同理 CreateFloatProperty 也可用 @null 省略 bounds
```

### 3. 创建 CustomEnumProperty

`CreateCustomEnumProperty(name, displayName, category, Dictionary<string,int>)` — 4 参数

```python
# 用 @dict:k=v,k=v 传 options（v4 实测通过）
mcp({"jsonrpc":"2.0","id":"3","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateCustomEnumProperty","args":["mcptest.state", "mcp创建属性测试", "mcptest", "@dict:off=0,on=1,ss=3"]}}})
# 也兼容直接传 dict: args:["...", "...", "...", {"off":0,"on":1,"ss":3}]
# 优先使用@dict:一次性创建。
```

### 3a. 枚举属性创建后单键值对增删改（2026-11-03 实测通过）

> 创建后对 `Options` 做**单键值对**增/删/改：一次只传一个键值对，不需要全量重写字典。
> 用现有插件工具 `kz_get_raw_ref` 拿到底层 `Dictionary<string,int>` 对象引用（不展开），再对字典调 `Add` / `set_Item` / `Remove`。

**操作对象（两个 ref，必须先定位）**

| 变量 | 含义 | 怎么拿到 |
|---|---|---|
| `<枚举属性ref>` | 目标 CustomEnumProperty 属性对象 | 先 `get_PropertyTypeLibrary` 拿属性库 ref → `get_ProjectPropertyTypes` 列全部属性 → 按名称（get_Name）找到目标枚举属性，取其 ref_id（ref 编号每次连接都会变，见步骤 0） |
| `<字典ref>` | 该属性的 `Options` 底层 `Dictionary<string,int>` 对象 | 对 `<枚举属性ref>` 调 `kz_get_raw_ref` + `get_Options`（下方 ①），返回的裸对象即字典 ref |

> ⚠️ ref 编号（@objN）每次连接/重连都会变，**禁止硬编码**，每次操作前必须重新定位。

**0. 定位枚举属性 ref（先做这步，后续 target 都填它）**

```python
# 拿属性类型库
mcp({"jsonrpc":"2.0","id":"0","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"@project","method":"get_PropertyTypeLibrary","args":[]}}})
# → 返回 ref_id（如 @obj2，编号每次连接会变）→ 记作 <属性库ref>

# 列出全部属性类型，按名称找到目标枚举属性（如 warning.level），取它的 ref_id 作 <枚举属性ref>
mcp({"jsonrpc":"2.0","id":"0","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<属性库ref>","method":"get_ProjectPropertyTypes","args":[]}}})
# → 每条含 ref_id + name（get_Name），name 匹配目标属性（如 warning.level）的 ref_id 即 <枚举属性ref>
```

**① 拿字典 ref（不展开）——之后增/改/删都对着这个 ref 调**

```python
# target = <枚举属性ref>（第 0 步拿到），method = get_Options，args = 空
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_get_raw_ref","arguments":{"target":"<枚举属性ref>","method":"get_Options","args":[]}}})
# → ✅ 裸对象: @objXXXX  （类型 = System.Collections.Generic.Dictionary`2[string,int]）→ 记作 <字典ref>
# 注意：普通 get_Options 会把字典展开成 KeyValuePair 元素（值类型，无法调方法），必须用 kz_get_raw_ref
```

**② 增（Add 单个键值对）**

```python
# target = <字典ref>（① 拿到），method = Add，args = [键, 值]（键是字符串，值是整数）
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<字典ref>","method":"Add","args":["level_7","7"]}}})
# → ✅ 调用成功；用 ⑤ get_Options 读回确认新增 level_7=7
```

**③ 改（set_Item 修改单个键值对）**

```python
# target = <字典ref>，method = set_Item，args = [键, 新值]（改已存在的键的值）
mcp({"jsonrpc":"2.0","id":"3","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<字典ref>","method":"set_Item","args":["level_3","30"]}}})
# → ✅ 调用成功；用 ⑤ 读回确认 level_3 由 3 变为 30
```

**④ 删（Remove 删除单个键值对）**

```python
# target = <字典ref>，method = Remove，args = [键]
mcp({"jsonrpc":"2.0","id":"4","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<字典ref>","method":"Remove","args":["level_7"]}}})
# → ✅ 结果: True；用 ⑤ 读回确认 level_7 已删除
```

**⑤ 查（任意时刻读回全部键值对）**

```python
# target = <枚举属性ref>，method = get_Options，args = 空
mcp({"jsonrpc":"2.0","id":"5","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<枚举属性ref>","method":"get_Options","args":[]}}})
# → 每个选项一个 KeyValuePair ref，name = [key, value]
```

> **要点**：
> - `kz_get_raw_ref` 是插件已有工具（KzMCPServerClient 实现），**不改代码**；HTTP 网关 `tools/call` 原样转发（不过滤工具名）。
> - 三个方法参数：`Add(键, 值)` 新增；`set_Item(键, 新值)` 修改已存在键；`Remove(键)` 删除。
> - `Add` 遇到已存在键会抛异常（Dictionary 语义），改值用 `set_Item`；`Remove` 删除不存在的键返回 False 不抛错。

### 3b. 创建 Vector 属性（v4 实测通过）

```python
# Vector2D — @vector:x,y
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateVector2DProperty","args":["V4Test.vec2","Vec2","V4Test","@vector:0,0","@vector:50,50","@vector:1,1"]}}})

# Vector3D — @vector3d:x,y,z
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateVector3DProperty","args":["V4Test.vec3","Vec3","V4Test","@vector3d:0,0,0","@vector3d:10,10,10","@vector3d:1,1,1"]}}})

# Vector4 / 四元数 — @quaternion:x,y,z,w
mcp({"jsonrpc":"2.0","id":"3","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"CreateVector4DProperty","args":["V4Test.quat","Quat","V4Test","@quaternion:0,0,0,1","@quaternion:0,0,0,1","@quaternion:0,0,0,0.1"]}}})
```

> 注意：没有 `CreatePointProperty` 这个 API，Point 类型用 `CreateVector4DProperty` + `@quaternion:`。

### 4. 删除属性类型

```python
# 先列出
r = mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"get_ProjectPropertyTypes","args":[]}}})
# 找到 ref_id，再删除
mcp({"jsonrpc":"2.0","id":"2","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":ptlib,"method":"DeleteProperty","args":["<属性ref>"]}}})
```

### 5. 读取属性字段值

```python
# 方法签名：get_Name, get_DisplayName, get_Category, get_Description, get_Options
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<属性ref>","method":"get_DisplayName","args":[]}}})

# 批量查看所有属性
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_ref_properties","arguments":{"ref_id":"<属性ref>"}}})
```

### 6. 设置 Description（单独设置）

CreateIntProperty 没有 Description 参数，创建后单独设：

```python
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_invoke","arguments":{"target":"<属性ref>","method":"set_Description","args":["这是一个测试属性"]}}})
```

## 调试工具

```python
# 列出所有已缓存的引用
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_list_refs","arguments":{}}})

# 查看对象可调用的方法
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_ref_methods","arguments":{"target":"@obj123"}}})

# 查看对象实现的接口
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_ref_interfaces","arguments":{"target":"@obj123"}}})

# 查看对象的属性/字段
mcp({"jsonrpc":"2.0","id":"1","method":"tools/call","params":{"name":"kz_ref_properties","arguments":{"target":"@obj123"}}})
```

## v4 参数标识符总表（通用，已实测）

### 基础类型

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@string:值` | 强制字符串 | `@string:123` → `"123"` |
| `@int:` / `@long:` | 强制整数 | `@int:255` |
| `@float:` / `@double:` / `@decimal:` | 强制浮点 | `@float:36` |
| `@bool:true` | 强制布尔 | `@bool:true` |
| `@byte:` / `@char:` | 字节 / 字符 | `@byte:200` |
| `@null` | 可空参数置 null | `CreateIntProperty(...,"@null")` |

### 引用 / 对象

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@obj:X` | 对象缓存引用（等价 `@objX`，target/args 均可） | `@obj:238` |
| `@node:/path` | 节点路径（target/args 均可） | `@node:/Screens/.../text` |
| `@project` / `@studio` | 工程/Studio 对象（args 已修复） | `@project` |
| `@type:名字` | .NET Type 对象 | `@type:string` |
| `@enum:名字` | 精准枚举转换 | `@enum:WHOLE_PROPERTY` |
| `@dict:k=v,k=v` | 字典（CreateCustomEnumProperty） | `@dict:off=0,on=1` |

### 向量

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@vector:x,y` | Vector2 | `@vector:0,0` |
| `@vector3d:x,y,z` | Vector3 | `@vector3d:0,0,0` |
| `@quaternion:x,y,z,w` | Vector4/四元数 | `@quaternion:0,0,0,1` |
| `@transformation2d:sx,sy,rot,tx,ty` | Transformation2D（v11 新加） | `@transformation2d:1,1,0,0,115` |

> **`@transformation2d:` 说明（v11 2026-08-13 实测打通）**：
> - 构造 `Rightware.Kanzi.Studio.PluginInterface.Transformation2D`，**不是**普通 Vector。
> - 格式：`scaleX,scaleY,rotation,tx,ty`（逗号分隔 5 个 double），对应属性原始值 `scaleX; scaleY; rotation; tx; ty`。
> - **构造函数签名是反编译 PluginInterface.dll 确认的**（非脑补）：`(System.Windows.Vector scale, double rotation, System.Windows.Vector translation)`，另有一个 `(Matrix)` 重载。
> - 用于 `Node2D.RenderTransformation` 等**只接受 Transformation2D 类型值**的属性（Kanzi 2D 节点定位就是用这个）。
> - ⚠️ **不要用 `@vector:` 或裸字符串设 RenderTransformation**：会存错类型（2 分量 Vector / string）导致读回 null，污染属性。必须用 `@transformation2d:`（详见文末「节点定位」章节）。
> - 示例：位置 X:0, Y:115（无缩放无旋转）→ `@transformation2d:1,1,0,0,115`

### 颜色（v6 新加）

| 标识符 | 作用 | 示例 |
|--------|------|------|
| `@color:AARRGGBB` | System.Windows.Media.Color（WPF Color 对象） | `@color:#FF9BA014`（R=9B G=A0 B=14 A=FF） |

> **`@color:` 说明**：
> - 解析成 `System.Windows.Media.Color`（WPF Color 对象），**不是字符串**——用于 `ColorBrush.Color` 等只接受 Color 值的属性。
> - 格式：8 位 `AARRGGBB` 或 6 位 `RRGGBB`（A 默认 255），`#` 前缀可有可无。
> - 颜色值（R/G/B）用 16 进制：`@color:#FF9BA014` = A=FF(255) R=9B(155) G=A0(160) B=14(20)。
> - ⚠️ 平台舍入：中间色值读回可能差 1（如 B=0x14→读回 0x13），边界色(00/FF)精确，非解析问题。
> - 配套：`Set("ColorBrush.Color", "@color:#FF9BA014")` 设颜色笔刷（见「创建颜色笔刷」章节）。

> **规则**：有标识 → 按标识解析；无标识 → 自动猜测兜底。

---
