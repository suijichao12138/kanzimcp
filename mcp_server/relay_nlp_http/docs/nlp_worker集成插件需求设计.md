# nlp_worker 集成到 Kanzi 插件内 —— 需求设计文档

日期：2026-12-25
状态：需求讨论收敛版（已定方向，待细化实现）
范围：把 nlp_worker（Copilot SDK 会话）能力集成到 Kanzi 插件内，替换现有链路

---

## 一、背景与目标

### 现状
```
飞书 → feishu_bridge → nlp_worker(Copilot SDK 会话) → kz_mcp_http 网关 → relay → Kanzi 插件
```

### 问题
1. **GitHub Copilot SDK 体积大**（runtime 100MB+），且依赖订阅
2. 链路长：nlp_worker + 网关 两个中间组件都要维护
3. 希望**更简单小巧**，少维护一个工具

### 目标
把「LLM 会话 + 工具执行 + 知识库」整体集成到插件内，链路简化为：
```
飞书 → feishu_bridge → relay → 插件（插件内：LLM 会话 + 工具 + 知识库）
```

### 功能要求
- 功能不需要太复杂，主要给 Kanzi Studio 使用
- **每个 Kanzi Studio 一个独立上下文**（会话跟工程走）
- 每个 Studio 的模型配置独立
- 多人协作、SVN 可提交、防覆盖

---

## 二、已确认的 5 个决策点（老隋拍板）

| # | 决策 | 内容 |
|---|---|---|
| 1 | 会话目录 | `<工程目录>\kanzi-ai\sessions\`，**不用隐藏目录**，可提交 |
| 2 | 会话维度 | **工程维度**，一个工程一个会话、共享上下文；需考虑多人并发合并 |
| 3 | 服务端配置 | 配置在 **relay**，插件启动连接 relay 后拉取相应配置 |
| 4 | LLM 方案 | **Microsoft.Extensions.AI**（评估中，倾向采用）|
| 5 | 飞书链路 | 先用原流程：`飞书 → feishu_bridge → relay → 插件` |

---

## 三、配置设计（三层）

```
┌─ 服务端配置（relay 提供，拉取式）────────────────────────┐
│  mcp 配置 / skill 列表 / 人设 prompt / 知识库 / 工具集版本   │
│  插件启动连上 relay 后 HTTP 拉取最新 → 缓存本地              │
│  拉取不到 → 用上一次拉取的内容（缓存兜底）                    │
└──────────────────────────────────────────────────────┘
        ▲ 启动拉取
┌─ 本地配置（两层，用户可选）──────────────────────────────┐
│  ① 用户级默认：%USERPROFILE%\kanzi-ai\config.json           │
│  ② 工程级：   <工程目录>\kanzi-ai\config.json               │
│  内容极少：apikey / provider / model 等基本信息               │
│  用户选择用哪一层（或工程级覆盖用户级）                        │
└──────────────────────────────────────────────────────┘
```

**要点**：
- 轻配置（密钥/模型）在本地；重配置（mcp/skill/人设/知识库）在服务端
- 服务端配置版本化，启动自动拉取，失败用缓存
- 配置文件只设 apikey、模型等基本信息

---

## 四、会话与记忆存储设计（核心）

### 4.1 目录结构（按人分文件，消灭 SVN 冲突）

```
<工程目录>\kanzi-ai\
  ├── memory\                    ← ① 关键记忆（启动加载）
  │   ├── laosui.md              ← 老隋的：做过什么/踩坑/决策/状态
  │   ├── wang.md                ← 小王的：同上
  │   └── (每人一个文件，谁写谁的)
  │
  ├── recent\                    ← ② 近期会话（短期连续感）
  │   ├── laosui.md
  │   ├── wang.md
  │   └── (每人一个，最近 N 轮)
  │
  └── history\                   ← ③ 全量历史（按需查询，不常驻）
      ├── laosui\2026-12\01.json
      ├── wang\2026-12\01.json
      └── (按人/按月归档)
```

### 4.2 为什么按人分文件（防冲突的根）

- **每人一个文件 → SVN 永不冲突**（老隋提交只动 laosui.md，小王提交只动 wang.md）
- **天然防覆盖**：谁也不会动别人的文件
- **记忆是所有人的**：启动时读整个 memory\ 文件夹 → 全部协作者的记忆都在

### 4.3 各文件结构

**memory\<人>.md**（关键记忆，启动加载）：
```markdown
# 记忆：老隋
## 做过什么（里程碑）
### 2026-12-25 | 建 warning 节点 + 动画
## 踩坑记录
### 2026-12-24 | TextBlock 中文乱码 → 设 FontFamily
## 关键决策
### 2026-12-23 | 用 EmptyNode2D 不用 PageNode
## 当前状态
### 进行中：warning 动画关键帧
```
- 每段带 `日期 | 作者`（时间轴）
- 同文件内 append-only（自己文件自己写，可随时整理）

**recent\<人>.md**（近期会话）：按轮追加，跨文件按时间戳取最近 N 轮。

**history\<人>\<月>\**（全量归档）：纯归档只增不改，AI 通过 read_history 工具按需查询。

### 4.4 启动加载逻辑（不全量，但精华必在）

```
启动（任何人打开工程）：
  1. 读 memory\ 全部 *.md（所有协作者的关键记忆）→ 常驻
     ├─ 关键决策 ✅ 踩坑记录 ✅ 当前状态 ✅（所有人的）
  2. 读 recent\ 全部（每人最近 N 轮）→ 短期连续感
  3. history\ 不加载 → read_history 工具按需查
```

### 4.5 压缩/归档规则
- memory：各人文件 append-only；过大时自己压缩（旧段移入 history）
- recent：每轮结束把 N 轮之前的移入 history\<人>\<月>\
- history：纯归档，永不改（只增）

---

## 五、多人协作方案

### 5.1 写入模型
- memory/recent：**谁操作的写谁的**（但内容是工程级视角——提炼时记工程相关）
- 任何人的操作提炼后进自己的 memory 文件 → 大家启动都能读到 → 协作共享 ✅

### 5.2 SVN 友好
- 三个文件夹都进 SVN（可提交、可回溯）
- 纯文本、按人分、diff 清晰
- 不跨人覆盖 → 无冲突 → 无需合并

### 5.3 并发场景
| 场景 | 处理 |
|---|---|
| 不同人不同文件 | 零冲突（各写各的）|
| 同人自己文件 | 自己写自己，随意整理 |
| 共享状态（可选）| 生成 memory\_summary.md（LLM 汇总生成物，覆盖无损失）|

---

## 六、LLM 方案：Microsoft.Extensions.AI（评估结论）

### 6.1 它提供的（不用自己写）
| 能力 | 说明 |
|---|---|
| IChatClient 统一接口 | CompleteAsync / 流式输出，多模态 |
| **自动函数调用回填** | FunctionInvokingChatClient：模型返回 tool call → 自动执行本地函数 → 自动回填 → 自动再请求（loop 内置）|
| AIFunctionFactory.Create | C# 方法自动转函数定义（自动生成 JSON schema）|
| 函数选择策略 | FunctionChoice：自动/必须/指定 |
| 中间件管道 | 日志/缓存/OpenTelemetry/自定义 |
| IEmbeddingGenerator | 统一嵌入接口（知识库检索可用）|
| 多 Provider | OpenAI（自定义 Endpoint→DeepSeek）/Anthropic/Gemini/Azure/Ollama |

### 6.2 它不提供的（要自己写，量很小）
| 缺失 | 工作量 |
|---|---|
| 会话存储 | 小（按工程目录存，正好自己管）|
| 上下文压缩 | 中（截断/摘要中间件，几十行）|
| 多会话隔离 | 小（按工程路径建字典）|
| MCP 客户端 | 无（插件内工具 = 本地 C# 函数，不需要 MCP）|
| agent 任务规划 | 不做（功能简单化，单 agent loop）|

### 6.3 体积预算（插件内新增）
```
Microsoft.Extensions.AI 包      ~400KB
知识库（中文翻译版）           ~2MB
BGE-M3 量化模型（可选）        ~180MB（不做本地检索可省）
─────────────────────────────
不含检索模型：~3MB（远小于 Copilot runtime）
```

### 6.4 插件内集成结构（示意）
```csharp
// 每个打开的工程 = 一个 StudioSession
class StudioSession {
    string ProjectPath;
    List<ChatMessage> History;      // 从 <工程>\kanzi-ai\ 加载（memory + recent）
    IChatClient Client;             // 按本地配置创建（DeepSeek/OpenAI...）
    List<AIFunction> Tools;         // 插件内 Studio 操作函数（本地直接调）
}

// 收到飞书消息（经 relay 转发）
async Task HandleMessage(StudioSession s, string text) {
    s.History.Add(new ChatMessage(ChatRole.User, text));
    var chat = new FunctionInvokingChatClient(s.Client, s.Tools);
    var reply = await chat.GetResponseAsync(s.History);  // 自动 tool loop
    s.History.Add(reply.Message);
    SaveSession(s);                 // 写回工程目录
    return reply.Text;              // 回飞书
}
```

---

## 七、知识库（结合官方逆向成果）

### 7.1 现状（已拿到）
- 官方 108 篇知识库文档（纯英文）+ BGE-small-en-v1.5 ONNX 模型（34MB）+ 预计算向量
- 官方知识库 = 任务配方 41 篇 / 领域概念 29 篇 / 工程模式 5 篇 / 错误纠正 17 篇 / 最佳实践 7 篇 / 渲染特效 9 篇

### 7.2 中文场景处理（老隋确认需要中文）
- 官方模型 BGE-small-**en** 只支持英文 → 中文查询失效
- **方案**：换 BGE-M3（中英双语）重新向量化；文档可先保留英文，中文 description/tags 增强；最优是 LLM 批量翻译成中文（108 篇 888KB，成本几元）
- 向量化一次性后台任务（部署机现有配置即可流畅跑，分钟级）

---

## 八、与官方工具结合（讨论中方向）

### 8.1 官方机制移植（近期可做）
| 机制 | 官方实现 | 移植到插件 |
|---|---|---|
| 调用前预检 | ToolCallValidator | 执行前校验路径/属性/资源，失败返回建议 |
| 批处理 | batch_create_nodes / batch_set_properties | kz_batch_* 工具，一次 N 个操作 |
| 错误自纠正 | 路径/属性最近匹配建议 | 错误返回带建议 |
| 统一属性 | get_property/set_property（target_kind）| 统一入口 + 分发 |

### 8.2 咱们特色（官方没有，保留）
本地化表 CRUD / 动画关键帧 / 代码扫描 / 实机测试 / 任务拆解 / skill 操作规范

---

## 九、编译验证结果（2026-12-25 实测）

### 环境
- 新 Windows 机器：**<BUILD_HOST>**（SSH 可连）
- **Kanzi Studio 4.1.2** 安装于 `D:\kanzi\4.1.2\Kanzi 4_1_2_68\`
- .NET Framework 4.8 引用程序集 + dotnet 9 SDK（无 Visual Studio/MSBuild）

### 编译方案（已验证成功）
- 插件源码（12 文件）→ `E:\kanzi\src\`
- PluginInterface.dll（4.1.2 版）从 Studio\Bin 复制到 src\
- **csproj 改造**：旧式（ToolsVersion 14.0）→ **SDK-style**（net48 + UseWPF + System.ComponentModel.Composition）
- 编译命令：`dotnet build KzMCPChatPlugin.csproj -c Release`
- **结果**：`KzMCPChatPlugin -> E:\kanzi\src\bin\Release\KzMCPChatPlugin.dll`，0 错误（2 个原代码警告）

### 意义
- 插件编译不再依赖 Visual Studio（dotnet 9 SDK 即可）
- 为后续「插件内集成 LLM/知识库」的持续开发提供轻量构建链

---

## 十、待确认/待细化

1. 本地配置：用户级 vs 工程级的选择交互（谁选？怎么选？）
2. recent 的 N 轮阈值（多少轮算"近期"）
3. 服务端配置端点格式（relay 加 /config 端点，返回 JSON）
4. 会话文件格式细节（recent 按轮 vs 按天）
5. 上下文压缩策略（触发时机：token 阈值？）
6. memory 的 LLM 提炼触发（每轮结束？批量？）
7. BGE-M3 获取渠道 + 向量化脚本
8. 插件在 4.1.2 Studio 加载测试（复制 dll 到插件目录验证）

---

## 十一、对外 MCP 记忆支持（2026-12-25 老隋定稿）

> 插件保留对外 MCP（现有 kanzi-studio-mcp 网关），其他工具（Claude Code/Cursor/Copilot）使用时也能获得工程记忆上下文。

### 核心设计（3 点）

```
┌─ ① 插件提供上下文检索工具（读）────────────────────────┐
│   kz_get_context(topic?) → 返回工程记忆摘要               │
│   （memory\ 文件夹内容：决策/踩坑/状态/最近动态）           │
│   · 不带参数：全量摘要（决策+坑+状态）                    │
│   · 带参数：按主题检索（如 topic=localization）            │
└────────────────────────────────────────────────────────┘
┌─ ② MCP 调用时记忆摘要保留到工程目录（写）──────────────────┐
│  每次 tools/call 执行后：                                  │
│   插件把「本次操作 + 结果」提炼成摘要                      │
│   → 追加到 <工程>\kanzi-ai\memory\<通道>.md              │
│   （谁调用写谁的，append-only，SVN 友好）                  │
└────────────────────────────────────────────────────────┘
┌─ ③ 工具加载上下文的方式 ──────────────────────────────────┐
│   写进 skill：外部工具加载插件 skill 时，skill 里写明        │
│   "先调 kz_get_context 读工程记忆"                       │
│   或用户主动让 AI 工具加载                                  │
└────────────────────────────────────────────────────────┘
```

### ① kz_get_context 工具（插件新增）

```
工具名：kz_get_context
参数：topic（可选，主题过滤：node/binding/localization/material/animation...）
返回：工程记忆摘要（JSON）
  {
    "project": "ClusterHMI",
    "decisions": [...],    // 关键决策（所有人的）
    "pitfalls": [...],     // 踩坑记录（所有人的）
    "state": [...],        // 当前状态/进行中任务
    "recent": [...],       // 最近动态（最近 N 条）
  }
无 topic → 全量摘要；有 topic → 过滤相关段落
```

### ② 记忆写回（工具执行后自动）

```
每次 tools/call 执行：
  插件执行工具 → 结果
  → 异步提炼（本地 LLM 会话或简单模板）→ 追加摘要
  → 写 <工程>\kanzi-ai\memory\<调用者>.md
  （调用者 = X-Kanzi-User / relay 通道名）

例：外部工具调 create_node 成功 → 追加到 memory\claude.md：
  ## 2026-12-25 | 外部工具 | 创建 warning 节点（EmptyNode2D）
```

### ③ 上下文加载方式（两种，由外部工具选择）

```
方式 1：skill 引导（推荐）
  插件对外提供 skill（如 kanzi-mcp-client skill）：
  里面写"使用本插件前，先调用 kz_get_context 获取工程记忆"
  → Claude Code/Cursor 加载 skill 后自动先读记忆

方式 2：用户主动
  用户直接告诉 AI 工具："先看下工程上下文"
  → AI 调 kz_get_context
```

### 与飞书会话的关系（统一记忆源）

```
飞书会话 → 插件内 LLM → 读/写 memory\
外部工具 → kz_get_context 读 + 执行后写 memory\
                ↓
        同一个 <工程>\kanzi-ai\memory\ 文件夹
        → 双向共享，谁都能看到谁的记忆 ✅
```

### 关键优势
- 协议零改动：插件加一个工具（kz_get_context）+ 执行后写文件
- 外部工具无感知适配：Claude Code/Cursor/Copilot 都能用（标准 MCP 工具调用）
- 记忆源统一：飞书和 MCP 共享同一份工程记忆
- SVN 友好：按调用者分文件 + append-only

---

## 十二、记忆保留程度与检索机制（2026-12-25 定稿）

> 核心原则：**文件系统是存储，不是检索界面**。AI 接触的是「检索工具 + 结果片段」，不是文件本身——文件积累再多，AI 上下文开销恒定。

### 12.1 保留程度（记忆分三级，各有上限）

```
┌─ L1 常驻摘要（memory\<人>.md 的核心节）─────────────── 保留最精华
│   目标：启动必载，全文进上下文
│   内容：决策（为什么）+ 坑（怎么解决）+ 进行中任务
│   规模：每人 ≤ 50 条 / 10KB（超了压缩）
│   形式：结构化条目（每条 ≤ 200 字，带 tags/时间戳/状态标记）
│
├─ L2 操作日志（memory\<人>.md 的 append 段）────────── 保留较全
│   目标：近期可查（kz_search_memory 按需读）
│   内容：每次操作（做了什么/结果）
│   规模：保留最近 N=30 条（滚动淘汰，旧的进 history）
│   形式：一条一行（时间|作者|动作|结果）
│
└─ L3 全量历史（history\<人>\<月>\）────────────────── 永久保留
    目标：任何时刻可回溯
    内容：全部操作 + 完整对话轮次
    规模：不设限（SVN 归档）
    形式：原始 JSON（不提炼）
```

**保留原则**：
- 决策/坑/状态 = 永久保（L1 压缩只合并去重，不删）
- 操作记录 = 滚 30 条（L2）
- 全量 = 永久归档（L3）
- 一句话：**"为什么"和"坑"永远留，"做了什么"留最近，"细节"全归档**

### 12.2 摘要生成（提炼管线）

```
原始操作（工具调用 + 结果）
  ↓ ① 事件化：插件把每次执行转成结构化事件
     { ts, actor, tool, target, result: ok/fail, detail }
  ↓ ② 增量提炼（触发：每轮结束 or 每 5 次操作）
     本地 LLM（M.E.AI 会话）把新事件批提炼：
     - 有"决策意义" → 进 L1 决策节
     - 有"教训意义" → 进 L1 踩坑节
     - 普通操作 → 进 L2 日志
  ↓ ③ 写回 memory\<人>.md（append-only）
```

**提炼分类规则**（LLM 按此分类，防止什么都写进 L1）：
| 事件类型 | 归属 |
|---|---|
| 创建/删除关键对象（节点/状态机/动画/资源）| L1 决策 + L2 |
| 报错 + 解决（"什么错，怎么解决"）| L1 踩坑 |
| 用户明确说"记住这个/以后注意" | L1 强制 |
| 普通设置/查询/重复操作 | 仅 L2 |
| 失败但未解决（遗留问题）| L1 状态（标记"待解决"）|

### 12.3 AI 检索方式（只暴露 4 个检索工具，AI 不直接读文件）

```
外部工具 / 飞书会话
  ↓ 只通过这几个工具（AI 不遍历文件！）
┌─ kz_get_context()          → 立即返回 L1 常驻摘要（决策/坑/状态，≤10KB）
├─ kz_search_memory(keyword) → 关键词检索 L1+L2（返回命中条目）
├─ kz_query_memory(question) → 语义检索（BGE-M3 向量，冷门/模糊问题用）
└─ kz_read_history(date/topic) → 精确翻 L3 全量（指定时间/主题）
```

**关键**：AI 永远不遍历文件——它调工具，插件内部处理检索（读索引/向量/文件），只返回结果片段。这样：
- AI 上下文只进"检索结果"，不进"整个文件"
- 文件再大也不影响 AI（插件按需切片返回）
- 与现有 skill MCP（get_skill 按需拿）同一模式

**AI 检索完整流程（逐级兜底）**：
```
场景：Claude Code 问"之前材质那块怎么处理的？"

1. kz_get_context() → L1 摘要里有 → 直接用（结束）
2. 没有 → kz_search_memory("材质") → 索引关键词命中 → 返回片段
3. 不够 → kz_query_memory("PBR 材质之前遇到什么问题") → 向量相似度 → top-3
4. 要某天完整记录 → kz_read_history("2026-12-20") → 读当天操作列表

摘要(快) → 关键词(准) → 语义(模糊) → 全量(精确)，逐级深入，不一次拉大文件
```

### 12.4 文件大了怎么办（索引与内容分离 + 滚动归档）

**机制 1：独立索引文件（检索不碰大文件）**
```
<工程>\kanzi-ai\
  ├── memory\          ← L1+L2（小，KB 级）
  ├── history\         ← L3（大，永久归档，不常读）
  ├── index\           ← ★ 检索索引（关键！）
  │   ├── entries.json      ← 所有条目元数据（时间/作者/tags/位置指针）
  │   ├── embeddings.bin    ← 向量（BGE-M3 预计算）
  │   └── search_map.json   ← 关键词→条目映射（BM25 式）
```
- 检索 = 查 index\（小、快），命中后按位置指针去 history\ 取那一段
- history\ 是"冷存储"（大但几乎不读），index\ 是"热检索"（小但每次用）
- 如同数据库：索引文件小，数据文件大，查数据走索引

**机制 2：滚动归档 + 压缩（控制文件规模）**
```
时间线（按体积触发，不按时间）：
  L2 日志滚到 30 条 → 旧日志移入 history\<人>\<月>\
  history\<人>\<月>\ 超 5MB → LLM 压缩：同类条目合并成月度总结
    （月度总结进 L1 或独立 annual.md，原始记录仍留档）
  索引随之增量更新（只加新条目，不重建全量）
```

**规模预估**（长期运行后）：
```
memory\     ~50KB/人（常驻，永远这个量级）★ 启动加载的只有这个
index\      ~200KB（条目元数据 + 向量，可控）
history\    会增长（几 MB~几十 MB/年）→ 只在 read_history 时被切片读取
```

### 12.5 回答核心问题

| 问题 | 答案 |
|---|---|
| AI 怎么检索保留的上下文 | 只暴露 4 个检索工具（get_context/search/query/read_history），插件内部查索引+向量，只返回结果片段，**AI 永不遍历文件** |
| 时间长了文件很多很大 | ① 索引与内容分离（检索只走小索引，大文件冷存储）② L2 滚 30 条 + 月度压缩 ③ history 按需切片读。**常驻加载只有 memory\（永远 ≤50KB/人）**，其他再大都影响不了 AI |

---

## 附：链路变化总览

```
现在：飞书 → feishu_bridge → nlp_worker(Copilot SDK) → 网关 → relay → 插件
目标：飞书 → feishu_bridge → relay → 插件（内置 M.E.AI 会话 + 工具 + 知识库 + 记忆）
      （nlp_worker + 网关 移除）
```
