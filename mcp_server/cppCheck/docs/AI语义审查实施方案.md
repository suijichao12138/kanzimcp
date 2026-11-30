# cppCheck AI 语义审查方案（第 4 期）

> 版本：v1.4　日期：2026-11-30　状态：**已实施（第 4 期首版落地）**
>
> **v1.5 修订：AI 审查配置目录对齐 nlp_worker——部署后配置文件在 exe 旁 config/ai_review.yaml（可持久编辑），内置 _internal/config/ 只读兜底。**
>
> **v1.4 修订：打包方式对齐 nlp_worker portable 结构——onedir 打包，Copilot SDK 与 runtime 外置在 _internal/，部署时整个目录拷贝，不打包进 exe 本体。**
>
> **v1.3 修订：AI 审查范围不设配置项，改为自动生成「未覆盖条款清单」文件喂给 AI——工具从 spec_coverage.json 推导 grade=C 的条款，永远只审未覆盖部分。**
>
> 前置：第 0~3 期已完成，覆盖率 A+B = 84.4%（189/224）。
> 本期目标：覆盖剩余 C 级条款中的 **35 条 A 类（AI 语义审查）**，覆盖率 → 100%（35 条标注【AI 判定需人工复核】）。

---

## 1. 背景

### 1.1 当前覆盖率（第 3.5 期后）

| 等级 | 条数 | 说明 |
|---|---|---|
| A（自动） | 172 | 引擎 + 自研脚本规则 |
| B（部分自动） | 17 | clang-format 等，能检出但对不上条款号 |
| C（需人工） | **35** | 剩余缺口（全部归 AI 审查） |
| 合计 | 224 | |

**A+B 覆盖率：84.4%（189/224）**

35 条 C 级缺口构成：
- 34 条 A 类（设计意图、命名语义、主观判断）
- BT-4.5-3（变量先定义后使用，纯正则误报率高，降级归 AI）

### 1.2 为什么必须用 Copilot SDK

- 部署环境为**内网**，不保证有外网 AI API
- 本机已有成熟实现：`nlp_worker_sdk_runtime/copilot_runtime.py`（1802 行，运行中）
- SDK 用本机 Copilot CLI 登录态（`use_logged_in_user: true`），**无需把 token 写进配置**
- 支持 PyInstaller 打包（`bundled_runtime_path()`），可随 cppCheck.exe 一起发布

---

## 2. 审查范围：35 条 A 类条款

### 2.1 命名语义类（6 条）

| 条款 | 规范要求 | AI 判断要点 |
|---|---|---|
| YB-No.1 | 缩略语应保留可读性 | 缩写是否可理解、是否符合习惯 |
| YB-No.11 | 布尔用正谓词（IS_AVAILABLE 而非 IS_NOT_AVAILABLE） | 布尔变量/函数名是否含否定前缀 |
| YB-No.13 | 模块命名反映功能 | 模块名是否与职责相符 |
| BT-4.6-1 | 小驼峰 / 成员 m 前缀 / 指针 p 前缀 | 命名风格是否符合 |
| YB-No.55 | 函数名首字母大写、不以大小写区分 | 同上 |
| YB-No.103 | 成员函数名每单词首字母大写 | 同上 |

### 2.2 函数命名与说明类（6 条）

| 条款 | 规范要求 | AI 判断要点 |
|---|---|---|
| YB-No.56 | 动宾形式命名（OpenDevice） | 函数名是否动宾结构 |
| YB-No.57 | 函数名描述返回值 | 名与返回值是否相符（IsBusReady） |
| YB-No.58 | 对仗命名（add/remove、open/close） | 是否成对出现 |
| YB-No.59 | 函数应有说明注释块 | 注释块是否完整 |
| YB-No.67 | 参数按输入/修改/输出排序并标注 | 注释是否标注 in/out/inout |
| YB-No.68 | 同类参数顺序一致 | 跨函数参数顺序一致性 |

### 2.3 注释质量类（4 条）

| 条款 | 规范要求 | AI 判断要点 |
|---|---|---|
| YB-No.42 | 单行注释在上方或行尾；多行注释在上方 | 注释位置 |
| YB-No.43 | 注释解释目的与功能，不重复代码 | 注释是否有信息量 |
| YB-No.46 | 难懂的分支条件加注释 | 复杂条件是否缺注释 |
| YB-No.47 | 难懂的循环说明出口条件 | 复杂循环是否缺注释 |

### 2.4 设计意图类（10 条）

| 条款 | 规范要求 | AI 判断要点 |
|---|---|---|
| YB-No.53 | 构建函数的 5 个理由 | 函数是否过度拆分/职责单一 |
| YB-No.80 | 变量只承担一个用途 | 变量是否被复用 |
| YB-No.61 | 结构体参数用指针传递 | 大结构体是否按值传参 |
| YB-No.109 | 全局静态对象使用前已初始化 | 静态对象初始化顺序风险 |
| YB-No.115 | 派生类赋值函数重赋基类成员 | operator= 是否遗漏基类 |
| YB-No.119 | 尽量推迟变量定义 | 变量是否过早定义 |
| YB-No.123 | 慎用友元 | 友元是否滥用 |
| YB-No.170 | 避免类模板潜在冲突方法 | 模板实例化冲突风险 |
| YB-No.171 | 模板仅在与类型无关时使用 | 模板是否依赖具体类型行为 |
| BT-4.3-2 | 少用全局变量、少暴露 public | 全局/公开成员数量 |

### 2.5 控制流语义类（8 条）

| 条款 | 规范要求 | AI 判断要点 |
|---|---|---|
| YB-No.148 | 建议一个函数一个 return | 多 return 函数 |
| BT-4.4-1 | 有返回值函数需判断返回值 | 返回值被忽略 |
| BT-4.4-2 | 不存在死循环 | while(true) 无退出条件 |
| BT-4.4-7 | 调用可能出错的函数后立即判断 | malloc 后未判空即使用 |
| BT-4.7-6 | switch 逻辑复杂时用状态机 | 大 switch 建议重构 |
| YB-No.184 | 等待外部消息要有超时 | 无超时的等待 |
| YB-No.185 | 状态变量使用前后初始化 | 状态变量未初始化 |
| YB-No.186 | 等待条件变量要有超时（2 倍） | 无超时/超时不合理 |

---

## 3. 架构设计

### 3.1 分层：静态工具先筛，AI 只审语义

```
扫描开始
  │
  ├─ 静态层（已有）：五引擎 + 自研规则 → 输出确定性 finding
  │
  └─ AI 层（本期新增）：只审静态工具无法判定的 35 条
       ├─ 前置探测：Copilot SDK 可用性
       ├─ 代码切分（按函数边界）
       ├─ 条款-单元配对（不是每段代码查所有条款）
       ├─ 批量调用（并发 2~3）
       └─ 解析 JSON → 合并报告
```

### 3.2 关键原则

1. **AI 只兜底规则表达不了的部分** —— 35 条全是语义/意图/主观
2. **结果单独成栏**，标注【AI 判定需人工复核】，不计入正式问题数
3. **SDK 不可用静默降级** —— 不阻塞静态结果
4. **确定性优先** —— 同一代码重复运行结果应稳定（用固定 system prompt + 低温度）

---

## 4. 技术细节

### 4.1 SDK 调用封装（新文件 `codescan/ai_review.py`）

核心 API（已从 `copilot_runtime.py` 实机确认）。模型与 provider 全部从 YAML 配置读取：

```python
from copilot import CopilotClient, RuntimeConnection

# 0. 加载配置（对齐 nlp_worker：单个 YAML 承载全部配置）
cfg = load_ai_config(CFG_PATH)          # model.name / provider / 审查参数
cop = cfg.copilot

# 1. 客户端（github_token/use_logged_in_user 来自配置）
client = CopilotClient(
    working_directory=str(cop.working_directory),
    github_token=cop.github_token,      # None 则用登录态
    use_logged_in_user=cop.use_logged_in_user,
    base_directory=str(cop.base_directory),
    log_level="warning",
    connection=RuntimeConnection.for_stdio(path=runtime_path),  # 打包后
)
await client.start()

# 2. 会话（每个批次新建，用完销毁；模型名 = config.model.name）
kwargs = {
    "session_id": uuid.uuid4().hex,
    "model": cop.model.name,           # 从配置读取，可切换
    "working_directory": str(cop.working_directory),
    "system_message": {"mode": "append", "content": SYSTEM_PROMPT},
    "streaming": False,
}
if cop.model.reasoning_effort:
    kwargs["reasoning_effort"] = cop.model.reasoning_effort
if provider := cop.model.provider:
    # BYOK：openai/azure/anthropic 的 base_url/api_key 等
    kwargs["provider"] = provider.to_sdk()
session = await client.create_session(**kwargs)

# 3. 提问 + 订阅事件收结果
last_assistant = None
def on_event(event):
    match getattr(event, "data", None):
        case AssistantMessageData():
            nonlocal last_assistant
            last_assistant = event
unsubscribe = session.on(on_event)
await session.send(prompt)
# 等待 last_assistant 产生后提取文本
await session.disconnect()
await client.stop()
```

### 4.2 可用性探测（检查开始，不阻塞）

```python
async def probe(client):
    try:
        await client.start()
        models = await client.list_models()
        return True, models
    except Exception as e:
        return False, str(e)
```

结果写入 `scan_result.json` 的 `ai_meta` 字段：
```json
"ai_meta": {"available": false, "reason": "Copilot SDK 未登录", "skipped": true}
```

### 4.3 代码切分（`ai_review.py` 内实现）

| 策略 | 做法 |
|---|---|
| 只审有实现代码的文件 | 跳过空文件、纯声明头文件 |
| 按函数切段 | 每个函数（含上方注释块）为一个单元，通常 20~80 行 |
| 条款-单元配对 | 命名类 → 函数签名+首几行；注释类 → 注释块；设计意图类 → 整个函数体 |
| 批量提交 | 一次 prompt 送 5~10 个函数单元 + 对应条款 |
| 并发限制 | 最多 2~3 个并发 session（asyncio.Semaphore） |

### 4.4 Prompt 模板

```
SYSTEM_PROMPT = """你是 C++ 编码规范审查员。你的任务：按给定规范条款检查代码片段，
只判断条款涉及的语义/设计意图/主观质量问题。要求：
1. 严格按输出 JSON 格式，不要输出额外文字
2. 不确定时 hit=false，不要勉强
3. 每条 finding 必须带 confidence（高/中/低）
4. 只报告真实问题，宁缺毋滥"""

BATCH_PROMPT = """请检查以下代码片段，依据条款逐条判定：

【规范条款】
1. YB-No.80 变量的使用目的只能有一个，禁止以多个目的使用变量。
2. YB-No.43 注释的目的是解释代码的目的、功能和采用的方法...。

【代码片段】
--- 单元 1: src/amap_backend.cpp 函数 AmapBackend::initialize (行 25-41) ---
void AmapBackend::initialize(...)
{
    uint32_t minZoom = 1;
    ...
}

【输出格式】
{"findings": [{"clause": "YB-No.80", "hit": true, "file": "src/amap_backend.cpp",
  "line": 31, "reason": "minZoom 仅用于初始化 m_tilingScheme，用途单一",
  "confidence": "低"}]}"""
```

### 4.5 输出 JSON 校验与容错

```python
def parse_response(text: str) -> list:
    """提取 JSON 数组；失败重试 1 次；仍失败丢弃并记日志。"""
```

- 必须包含 `clause / hit / file / line / reason / confidence` 六字段
- `hit=false` 的不进入报告
- 解析失败 → 重试 1 次（换会话）→ 仍失败 → 丢弃，写日志

### 4.6 配置项（对齐 nlp_worker 方式，全部 YAML）

**配置方式与 nlp_worker 一致：YAML 单文件承载全部配置，不用 .env。**

```yaml
# config/ai_review.yaml
copilot:
  # ── 认证 ──
  # 二选一：
  #  1) use_logged_in_user: true（默认，用本机 Copilot CLI 登录态，token 不入配置）
  #  2) github_token: "ghp_xxx"（直接放 yaml，适用于无登录态的 CI/内网机器）
  use_logged_in_user: true
  github_token: null          # 与 use_logged_in_user 二选一

  # ── 目录 ──
  working_directory: .        # 相对此 yaml 所在目录解析
  base_directory: ./.copilot-data   # session 状态/大输出落盘目录

  # ── 超时与恢复 ──
  response_timeout_seconds: 600      # 单次响应超时（1~36000）
  max_idle_seconds: 300              # 无事件判定死寂超时（活动刷新式）
  resume_failure: error              # error=会话恢复失败报错；new=新建
  configuration_change: error        # error=配置变更拒绝恢复；new=新建
  enable_session_store: true         # 会话持久化到 base_directory

  # ── 大输出处理 ──
  large_output:
    enabled: true
    max_size_bytes: 51200            # 超过则落盘不塞上下文
    output_directory: ./.copilot-data/session-state/{session_id}/files

  # ── 模型（核心可配置项）──
  model:
    name: gpt-5.4             # 必须是 --list-models 输出的模型 ID
    reasoning_effort: medium  # low / medium / high / xhigh / max
    provider:
      type: github            # github（默认，用登录态）
      # BYOK 示例（全部字段均可直接写 yaml）：
      # type: openai
      # base_url: https://oneapi.example.com/v1
      # api_key: "sk-xxx"
      # wire_api: responses           # completions / responses
      # transport: http                # http / websockets
      # headers:
      #   X-Custom: "value"
      # model_id: "gpt-4o"            # 线模型 ID（与 name 不同时）
      # wire_model: "gpt-4o"          # 线上模型名
      # max_prompt_tokens: 32000
      # max_output_tokens: 8000
      # type: azure
      # azure_api_version: "2024-02-15-preview"
      # type: anthropic
      # base_url: https://api.anthropic.com
      # api_key: "sk-ant-xxx"

  # ── Agent 提示词（可配置）──
  agent:
    system_prompt: |
      你是 C++ 编码规范审查员。按条款检查代码的语义、设计意图、主观质量。
      严格输出 JSON，宁缺毋滥，不确定时 hit=false。
    system_prompt_mode: append    # append / replace
    available_tools: []           # AI 审查不需要工具，默认空
    excluded_tools: []

  # ── 权限（AI 审查只读，全 deny 最安全）──
  permissions:
    default: deny
    allow:
      - read
      - read_file
    deny:
      - shell
      - write_file
      - edit_file
    ask: []

# ── 审查参数（cppCheck 特有）──
# 注意：审查范围不是配置项！由工具自动生成「未覆盖条款清单」，
# 见 4.7 节。这里只配执行参数。
ai_check:
  enabled: false               # 默认关（网页勾选框控制）
  max_concurrency: 2           # 并发 session 上限
  batch_size: 8                # 每批函数单元数
  retry_on_parse_fail: 1       # JSON 解析失败重试次数
  confidence_threshold: 低     # 低于此置信度不写入报告（高/中/低）
  max_file_size_kb: 512        # 超过此大小的文件跳过（保护 token）
  max_function_lines: 200      # 超过此长度的函数跳过
```

**加载方式**（复用 nlp_worker 的 `load_config` 逻辑，去掉 `.env` 依赖）：

```python
def load_ai_config(path):
    """纯 YAML 加载（不用 .env）：
    1. yaml.safe_load 解析
    2. StrictModel 校验（extra=forbid，字段名拼错直接报错）
    3. 路径解析：relative 基于 yaml 所在目录
    """
```

**与 nlp_worker 的差异**：

| 项 | nlp_worker | cppCheck AI 审查 |
|---|---|---|
| 配置文件 | `config.yaml` | `config/ai_review.yaml` |
| `.env` 支持 | ✅ | ❌ **不用，全 YAML** |
| provider 类型 | github/openai/azure/anthropic | 同 |
| 模型选择 | `model.name` = list-models ID | 同 |
| 审查参数 | 无（relay 场景） | `ai_check` 节：并发/批次/超时/置信度（范围自动生成） |
| 敏感信息 | `.env` 存 token | **直接 yaml（可配 `github_token`/`api_key`）** |

**可放入 yaml 的敏感项**（用户要求不用 .env）：

| 项 | 放哪 | 说明 |
|---|---|---|
| `github_token` | `copilot.github_token` | GitHub 登录态替代（无 CLI 登录的机器） |
| `api_key` | `model.provider.api_key` | BYOK（openai/anthropic 等） |
| `bearer_token` | `model.provider.bearer_token` | 自定义 bearer |
| `headers` | `model.provider.headers` | 自定义请求头（如网关鉴权） |
| `base_url` | `model.provider.base_url` | 私有网关/代理地址 |

⚠️ **安全提示**：token 直接写 yaml 有泄漏风险。建议：
1. 配置文件权限设为仅本机用户可读（`chmod 600` / Windows ACL）
2. 生产环境若允许，仍推荐 `use_logged_in_user: true`（token 由 CLI 保管）
3. 若必须写 token，确保 `ai_review.yaml` 不进 git（`.gitignore` 加一行）

**模型可配置性保证**：
1. 部署后可用 `--list-models` 查询当前登录账号可用模型
2. 改 `model.name` 即切换模型，无需改代码
3. BYOK 场景（openai/azure/anthropic）直接 yaml 写 key/base_url
4. `model.reasoning_effort` 可调（低 = 快/省，高 = 更严谨，推荐 medium）

### 4.7 自动生成「未覆盖条款清单」（AI 审查范围来源，非配置项）

**核心设计：AI 审什么不由人配置，而是由工具自动推导。**

#### 生成机制

```
scan 流程：
  ├─ 读 spec_coverage.json（224 条，每条有 grade 字段）
  ├─ 提取 grade == "C" 的条款（当前 35 条）
  ├─ 自动生成 data/ai_review_clauses.json
  └─ AI 审查读取该文件作为审查范围
```

**文件内容示例（`data/ai_review_clauses.json`，自动生成）：**

```json
{
  "generated_at": "2026-11-30T02:16:00Z",
  "source": "spec_coverage.json 中 grade=C 的条款（自动推导，无需人工配置）",
  "total": 35,
  "clauses": [
    {
      "no": "YB-No.1",
      "level": "必须",
      "category": "通用规则",
      "text": "缩略语应代表原来名称的意义，不丢失可读性。",
      "review_focus": "缩写是否可理解、是否符合习惯"
    },
    {
      "no": "YB-No.80",
      "level": "必须",
      "category": "变量规则",
      "text": "变量的使用目的只能有一个，禁止以多个目的使用变量。",
      "review_focus": "变量是否被复用承担多用途"
    }
  ]
}
```

**自动更新的时机：**

| 时机 | 触发 |
|---|---|
| 每次 scan 开始前 | 重新生成（保证最新） |
| 某条款被工具补上（grade C→A） | 下次 scan 自动从清单消失 |
| 新增规范条款 | 自动纳入（只要 spec_coverage.json 更新） |

**关键特性：**

1. **永远只审未覆盖部分** —— 工具覆盖越多，AI 审得越少，无需人维护
2. **清单是自动生成的中间产物** —— 不是配置，是推导结果
3. **人可查** —— 打开 `ai_review_clauses.json` 就能看到当前哪些条款要靠 AI
4. **可追溯** —— `source` 字段标注推导来源，`generated_at` 记录时间

**`review_focus` 字段来源**（自动生成时附带，作为 AI 的判定提示）：

| 来源 | 说明 |
|---|---|
| `spec_coverage.json` 的 `note` 字段 | 已有的人工说明（如 YB-1 的「缩略语是否达意，属自然语言判断」） |
| 条款类别映射 | 按 cat 自动补充通用判定要点（命名类/注释类/设计类/控制流类） |

**生成函数**（`ai_review.py` 内）：

```python
def generate_clause_list(spec_path: Path) -> Path:
    """从 spec_coverage.json 推导未覆盖条款，生成 ai_review_clauses.json。
    返回生成的文件路径；AI 审查时读取它确定审查范围。
    """
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    uncovered = [x for x in spec if x.get("grade") == "C"]
    doc = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source": "spec_coverage.json grade=C（自动推导，非人工配置）",
        "total": len(uncovered),
        "clauses": [
            {
                "no": x["no"],
                "level": x.get("level", ""),
                "category": x.get("cat", ""),
                "text": x.get("text", ""),
                "review_focus": focus_for(x),   # note 字段或按 cat 推导
            }
            for x in sorted(uncovered, key=lambda i: i["no"])
        ],
    }
    out = Path("data/ai_review_clauses.json")
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return out
```

**与配置的关系（重要区分）：**

| 概念 | 性质 | 例子 |
|---|---|---|
| `model.name` / `api_key` | **配置**（人决定） | 用哪个模型、谁的密钥 |
| `max_concurrency` / `batch_size` | **配置**（人决定） | 并发几路、每批几个函数 |
| **审查范围（审哪些条款）** | **自动推导**（工具决定） | grade=C 的 35 条，随覆盖进展自动收缩 |

## 5. 报告呈现

### 5.1 结构

```markdown
## 检查概览
静态问题：23 条
AI 建议：7 条【需人工复核】
规范覆盖率：204 / 224（91.1%）

## 静态检查问题（可复现）
| 文件:行号 | 条款 | 级别 | 描述 |

## AI 语义审查建议【AI 判定需人工复核】
| 文件:行号 | 条款 | 级别 | AI 判断 | 置信度 |
| UI_Main.cpp:88 | YB-No.80 | 必须 | 变量 used 同时承担两种用途 | 中 |
```

### 5.2 硬性规则

1. AI 结果**单独成栏**，绝不混入静态问题
2. 每条带 **【AI 判定需人工复核】** 标记
3. AI 结果**不计入**正式问题数（`total` 字段）
4. AI 不可用 → 报告加一行说明，其余正常输出
5. `scan_result.json` 存 `ai_meta`（可用性/耗时/失败原因）

### 5.3 统计口径

| 字段 | 计算 |
|---|---|
| `total`（正式问题数） | 仅静态 finding |
| `ai_total` | AI finding 数 |
| `coverage` | A+B 条款数 + AI 命中的 A 类条款数（去重） |
| 覆盖率上限 | 224（35 条 AI 条款全命中时） |

---

## 6. 代码改造清单（本期不实施）

| 文件 | 改动 |
|---|---|
| `codescan/ai_review.py` | **新建**：SDK 封装、探测、切分、prompt、解析、并发、`load_ai_config()`（对齐 nlp_worker 的 YAML 加载）、`generate_clause_list()`（自动推导审查范围） |
| `config/ai_review.yaml` | **新建**：模型/provider/审查参数配置（与 nlp_worker 的 config.yaml 同构） |
| `config/ai_review.yaml.example` | **新建**：示例配置（含 BYOK/认证注释，全字段；**无审查范围配置项**） |
| `codescan/engines.py` | 新增 `run_ai_review()`，`run_all()` 按开关调用 |
| `codescan/cli.py` | `scan` 加 `--ai` / `--no-ai` 参数；`--ai` 时传 AI 配置路径 |
| `codescan/report.py` | 报告加「AI 语义审查建议」分栏 + `ai_meta` + 统计 |
| `codescan/common.py` | 配置路径解析支持 `ai_review.yaml` |
| `cppCheck.spec` | `hiddenimports` 加 `copilot`；`datas` 加 runtime + 配置文件 |
| `deployer/web/scan_api.py` | 工程 meta 加 `ai_check` 字段；透传 `--ai/--no-ai` |
| `deployer/web/static/app.js` | 工程标题行加勾选框（默认勾选），提交时带 `ai_check` |
| `data/ai_review_clauses.json` | **自动生成**（不入 git）：grade=C 条款清单，AI 审查范围来源 |

**配置优先级**（与 nlp_worker 相同）：
```
命令行 --ai-config <path>  >  环境变量 AICOPILOT_CONFIG  >  config/ai_review.yaml  >  默认值
```

---

## 7. 部署要求

| 项 | 要求 |
|---|---|
| Python 包 | `github-copilot-sdk>=1.0.11,<1.1`（构建机 pip 安装，打包进 `_internal/`） |
| 本机 CLI | 安装 GitHub Copilot CLI 并登录（`login_copilot.cmd`） |
| 打包 | **onedir（对齐 nlp_worker）**：`dist/cppCheck/` 目录，runtime 在 `_internal/runtime/copilot.exe` |
| runtime 获取 | build.cmd 自动 `python -m copilot download-runtime`；已存在（`tools/_internal/runtime/copilot.exe`）则跳过；可 `COPILOT_RUNTIME_SOURCE` 指定 |
| 部署 | **整个 `dist/cppCheck/` 目录**拷贝到 `data/tools/cppCheck/`（不再是单文件） |
| 运行时目录 | `.copilot-data/` 存 session 状态（可写） |
| 配置文件 | **exe 旁** `config/ai_review.yaml`（部署后自动生成，可持久编辑；内置 `_internal/config/` 只读兜底） |
| 敏感信息 | 直接写 `ai_review.yaml`（`github_token`/`api_key`），见 4.6 安全提示 |

**模型配置与切换（对齐 nlp_worker）**：

```cmd
# 1. 查看当前登录账号可用模型
cppCheck.exe ai-list-models

# 2. 改模型：编辑 config/ai_review.yaml 的 model.name
model:
  name: gpt-5.4        # ← 改成 list-models 输出的任意 ID

# 3. BYOK（用自己的 API 密钥，不走 GitHub 登录态）
model:
  name: gpt-4o
  provider:
    type: openai
    base_url: https://oneapi.example.com/v1
    api_key: "sk-xxx"   # 直接写 yaml（权限收紧 + .gitignore 保护）
```

**首次部署检查**：
```cmd
cppCheck.exe scan --src <src> --out <out> --ai
# 若 SDK 不可用，报告应显示：
#   AI 语义审查：不可用（原因: xxx），已跳过
```

---

## 8. 成本与时长预估

以 5000 行中等工程为例：

| 项 | 估算 |
|---|---|
| 函数单元数 | 约 100 个 |
| 批次（每批 8 单元） | 12~15 批 |
| 每批耗时 | 10~20 秒 |
| 总耗时 | 3~5 分钟 |
| 并发 | 2（默认） |

> 相比 clang-tidy（单文件 1200s 超时），AI 审查在函数级切分下反而更快。

---

## 9. 风险与应对

| 风险 | 应对 |
|---|---|
| SDK 未登录 | 探测 + 静默降级 + 报告注明 |
| AI 结果不稳定 | 固定 prompt + 低温度 + 标注复核 + 不计入正式数 |
| 解析失败 | 重试 1 次 + 丢弃 + 日志 |
| 审查耗时过长 | 并发控制 + 分批 + 进度 |
| 误报（AI 瞎猜） | hit=false 宁缺毋滥 + confidence 分级 |
| 打包体积增大 | runtime 单独压缩，`datas` 只加必需的 |

---

## 10. 验收标准

1. 无 AI 环境：检查照常完成，报告标注「AI 不可用，已跳过」
2. 有 AI 环境：35 条 A 类条款有 AI finding（命中率可解释）
3. AI 结果独立成栏 + 带【AI 判定需人工复核】标记
4. `scan_result.json` 含 `ai_meta` 与 AI finding 数组
5. 同一代码跑两次，AI 结果差异 ≤ 10%（稳定性抽查）
6. deployer 网页勾选框默认勾选，检查/重新检查按勾选状态执行

---

## 11. 实施步骤

| 步骤 | 内容 | 工期 |
|---|---|---|
| 1 | `ai_review.py` 骨架：SDK 封装 + 探测 + 单批调用 | 1 天 |
| 2 | 代码切分 + 条款配对 + prompt 模板（35 条逐条写判定要点） | 1 天 |
| 3 | 结果解析 + 容错 + 报告分栏 + `ai_meta` | 1 天 |
| 4 | cli 参数 + config + 打包 spec | 0.5 天 |
| 5 | deployer 勾选框 + 透传（网页） | 1 天 |
| 6 | 实机联调 + 稳定性验证 | 1 天 |
| **合计** | | **约 5~6 天** |

---

*本文档仅为方案设计，不含代码改动。经确认后方可进入实施。*
