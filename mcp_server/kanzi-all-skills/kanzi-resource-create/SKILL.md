---
name: kanzi-resource-create
description: Kanzi 创建 Resource 资源条目（ResourceDictionary + CreateResourceEntry）。在节点/页面创建资源条目（颜色刷/图片等），resourceID 的 @string 前缀坑。不含节点上设置资源引用（那是 kanzi-resource-set）。
---
## 🔍 知识库优先（2026-12-28 老隋定稿）

> 执行本 skill 前，**先调 `query_knowledge` 检索相关知识**（9001 网关 `/kanzi_knowledge_mcp`，BGE-M3 中英双语）：
> - **命中且适用于当前版本** → 按知识库内容执行（注意版本：官方文档是 4.1.x 工具名，3.9.x 插件模式须先查 `tool-mapping-3.9-vs-4.1` 映射表翻译成 `kz_*` 再执行；zh/ 插件文档按对应插件版本理解）。
> - **未命中/不完整** → 按本 skill 步骤执行（skill 是 3.9.x 插件模式的完整任务单元）。
> 检索关键词用任务主题（如"创建按钮" / "动画关键帧" / "binding"）。


# 创建 Resource 资源条目（在节点/页面创建资源条目）

### 🌟 创建 Resource 资源条目（ResourceDictionary + CreateResourceEntry，2026-08-07 v6 实测打通）

> **背景**：之前 `CreateResourceDictionary()` 返回空、拿不到对象去调 `CreateResourceEntry` 的根因，已在 **v6** 修复：`WrapResult` 增加 `ResourceDictionary` 特判（类型名含 ResourceDictionary 时 `RegisterObject` 返回对象引用，不再被当成空集合展开）。**v6 之后可用此方法在节点/页面上创建资源条目**（如颜色刷、图片）。

### 🔍 创建前查重（幂等，2026-10-26 加，协议铁律第17条）

> 子会话可能被重派重试，**不假设本次任务全新**。创建资源条目前先查目标节点的资源字典里是否已有同 resourceID/资源名，**已存在则跳过创建**，回报注明「N 个已存在跳过」。

```python
# 取目标节点资源字典，枚举已有条目：
mcp kz_invoke target=<节点> method=get_ResourceDictionary args=[]
mcp kz_invoke target=<RD ref> method=get_Resources args=[]
# → 返回 KeyValuePair [resourceID, 资源名]，逐个比对：
#   本次要创建的 resourceID 或资源名已存在 → 跳过创建（记入「已存在跳过」）
```

#### 核心流程（两步）

**第1步：在目标节点上创建（或取）ResourceDictionary**
```python
# 写法A：新建 — 节点调用 CreateResourceDictionary()
mcp kz_invoke target=/Screens/Screen/RootPage/Info/text_1 method=CreateResourceDictionary args=[]
# → 返回 ref_id = @objXXX (类型 ResourceDictionaryWrapper)

# 写法B：取已有 — 节点调用 get_ResourceDictionary()
mcp kz_invoke target=@节点 method=get_ResourceDictionary args=[]
```

**第2步：往字典里加资源条目 CreateResourceEntry(resourceID, 资源对象)**
```python
mcp kz_invoke target=<资源字典ref> method=CreateResourceEntry args=["@string:FFFFFF", "<颜色刷ref>"]
```

#### ⚠️🌟 最关键的坑：resourceID 纯数字必须加 `@string:` 前缀！

> **resourceID 是数字字符串（如 `000000`）时，必须写 `@string:000000`**，否则会被插件的参数解析层 `int.TryParse` 误转成整数 `0`，导致 `CreateResourceEntry` 匹配失败报错：*"类型 System.Int32 的对象无法转换为类型 System.String"*。
> `FFFFFF` 这类含字母的不是数字，不转 int，但**统一加 `@string:` 前缀最稳**。

#### 完整实测示例（cluster_hmi，2026-08-07）

```python
# 1. 先拿到要注册的资源对象引用（颜色刷 / 图片）
#    颜色刷：Brushes 库 get_Children → Color Brush_FFFFFF = <颜色刷ref>（现场枚举）
#    图片：   Textures 库 → adas 子库 → get_Children → green_sig_num = <图片ref>（现场枚举）

# 2. text_1 节点：创建 RD 并加颜色刷
mcp kz_invoke target=<目标节点路径> method=CreateResourceDictionary args=[]   # → <资源字典ref>
mcp kz_invoke target=<资源字典ref> method=CreateResourceEntry args=["@string:FFFFFF", "<颜色刷ref>"]          # ✅ (第二次报 already exists 正常)
mcp kz_invoke target=<资源字典ref> method=CreateResourceEntry args=["@string:000000", "<颜色刷ref>"]          # ✅

# 3. image_1 节点：创建 RD 并加图片
mcp kz_invoke target=<目标节点路径> method=CreateResourceDictionary args=[] # → <资源字典ref>
mcp kz_invoke target=<资源字典ref> method=CreateResourceEntry args=["@string:green_sig_num", "<图片ref>"] # ✅

# 4. 验证：get_Resources 应列出 KeyValuePair 条目 [resourceID, 资源名]
mcp kz_invoke target=<资源字典ref> method=get_Resources args=[]
# → name = [FFFFFF, ... Name = Color Brush_FFFFFF]
# → name = [000000, ... Name = Color Brush_000000]
# → name = [green_sig_num, ...SingleTexturePluginWrapper Name = green_sig_num]
```

#### 要点
- `CreateResourceDictionary()` 返回 `ResourceDictionaryWrapper` ref；**重复创建同 ID 的条目报 "Another entry with the same Resource ID already exists"（正常保护）**。
- 资源 ref 每次连接 Studio 动态分配，需重新定位，不能硬编码。
- **保存用正规路径**：`@studio.get_Commands()` → `GeneratedCommandInvoker` → `SaveProject(@project)`（⚠️ 不要用 `kz_save_project`，那个工具是坏的/残缺的，见 kanzi-save-export skill）。

> 颜色笔刷/纹理/字体等素材创建 → `kanzi-asset-create` skill。

