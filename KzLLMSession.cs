using System;
using System.Collections.Generic;
using System.IO;
using System.Threading;
using System.Threading.Tasks;

// Microsoft.Extensions.AI
using Microsoft.Extensions.AI;
using OpenAI;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 插件内 LLM 会话（替换 nlp_worker 的 Copilot SDK）
    /// 
    /// 职责：
    ///   - 维护当前工程的会话上下文（消息历史）
    ///   - 通过 M.E.AI 调用云端 LLM（OpenAI 兼容端点，如 DeepSeek）
    ///   - FunctionInvokingChatClient 自动处理工具调用回填（tools 经 ChatOptions.Tools 传入）
    ///   - 会话文件按工程存到 <工程目录>\kanzi-ai\sessions\
    /// 
    /// 用法：
    ///   var session = new KzLLMSession(projectPath, tools);
    ///   var reply = await session.AskAsync(userText);
    /// </summary>
    public class KzLLMSession : IDisposable
    {
        // ── 配置 ──
        public string Provider { get; set; } = "deepseek";     // openai / deepseek / 自定义
        public string Model { get; set; } = "deepseek-chat";   // 默认 DeepSeek 模型
        public string ApiKey { get; set; } = "";
        public string Endpoint { get; set; } = "";             // 空 = 用 provider 默认
        public string SystemPrompt { get; set; } = "";         // 人设（远程配置 agent.system_prompt）
        public string SkillContext { get; set; } = "";         // 技能内容（远程配置 agent.main_skills 对应 skill 全文拼接，经 kanzi-skill-mcp 拉取）

        // ── 会话状态 ──
        private readonly string _sessionDir;                   // <工程>\kanzi-ai\sessions\
        private List<ChatMessage> _history = new List<ChatMessage>();
        private List<AIFunction> _tools;                      // 工具集（MCP 聚合后动态注入）
        private readonly object _toolsLock = new object();
        private IChatClient _chatClient;

        private static readonly object _saveLock = new object();

        /// <summary>日志回调（输出到插件 UI）</summary>
        public event Action<string> LogReceived;

        public KzLLMSession(string projectPath, List<AIFunction> tools)
        {
            // 会话目录：<工程>\kanzi-ai\sessions\（非隐藏，可提交）
            _sessionDir = Path.Combine(projectPath, "kanzi-ai", "sessions");
            Directory.CreateDirectory(_sessionDir);
            _tools = tools ?? new List<AIFunction>();
            LoadHistory();
        }

        /// <summary>初始化 LLM 客户端（每次配置变更后调用）</summary>
        public void InitializeClient()
        {
            try
            {
                string endpoint = ResolveEndpoint();
                if (string.IsNullOrEmpty(ApiKey))
                {
                    FireLog("⚠️ 未配置 API Key（config.json 里设置 apikey）");
                    return;
                }

                // OpenAI 兼容客户端（DeepSeek / OpenAI / 自定义端点均可）
                var openAiClient = new OpenAIClient(new System.ClientModel.ApiKeyCredential(ApiKey),
                    new OpenAIClientOptions { Endpoint = new Uri(endpoint) });

                // 正确用法（11.x）：GetChatClient → OpenAI.Chat.ChatClient
                //   → 扩展方法 AsIChatClient() → M.E.AI IChatClient
                var chatClient = openAiClient.GetChatClient(Model);
                var inner = chatClient.AsIChatClient();

                // 函数调用自动回填（工具经 ChatOptions.Tools 传入，构造不再传 tools）
                _chatClient = new FunctionInvokingChatClient(inner);

                FireLog($"✅ LLM 客户端就绪: {endpoint} / {Model}（工具 {_tools.Count} 个）");
            }
            catch (Exception ex)
            {
                FireLog($"❌ LLM 客户端初始化失败: {ex.Message}");
                _chatClient = null;
            }
        }

        /// <summary>拼接完整系统提示：人设 + 已加载技能（技能内容在后，供 LLM 按需参考）。</summary>
        private string BuildSystemPrompt()
        {
            var sb = new System.Text.StringBuilder();
            if (!string.IsNullOrEmpty(SystemPrompt)) sb.Append(SystemPrompt);
            if (!string.IsNullOrEmpty(SkillContext))
            {
                if (sb.Length > 0) sb.Append("\n\n");
                sb.Append("===== 已加载技能（执行 Kanzi 操作前先通读相关技能全文，严格按其步骤执行）=====\n");
                sb.Append(SkillContext);
            }
            return sb.ToString();
        }

        private string ResolveEndpoint()
        {
            if (!string.IsNullOrEmpty(Endpoint))
                return Endpoint;
            if (Provider == "deepseek")
                return "https://api.deepseek.com/v1";
            if (Provider == "openai")
                return "https://api.openai.com/v1";
            return Endpoint;
        }

        /// <summary>
        /// 发送用户消息并获取回复（自动执行工具循环）。
        /// 全程在后台线程执行（Task.Run），避免任何同步段占用调用线程（可能为 UI 线程）。
        /// </summary>
        public async Task<string> AskAsync(string userText, CancellationToken ct = default)
        {
            return await Task.Run(async () => await AskAsyncCore(userText, ct));
        }

        private async Task<string> AskAsyncCore(string userText, CancellationToken ct)
        {
            if (_chatClient == null)
            {
                InitializeClient();
                if (_chatClient == null)
                    return "⚠️ LLM 未初始化：请先在 config.json 配置 apikey/model";
            }

            // 首次注入系统人设（远程配置 agent.system_prompt + 技能上下文）
            if (!_history.Exists(m => m.Role == ChatRole.System))
            {
                string sysText = BuildSystemPrompt();
                if (!string.IsNullOrEmpty(sysText))
                {
                    _history.Insert(0, new ChatMessage(ChatRole.System, sysText));
                    FireLog("📋 已注入系统人设" + (string.IsNullOrEmpty(SkillContext) ? "" : $" + 技能 {SkillContext.Length} 字符"));
                }
            }
            else if (!string.IsNullOrEmpty(SkillContext))
            {
                // 人设已注入但技能后到（MCP 聚合是异步的）：移除旧系统消息，插入含技能的新消息
                // 注意：ChatMessage.Text 是只读，不能原地改值，必须替换消息对象
                var sys = _history.Find(m => m.Role == ChatRole.System);
                if (sys != null)
                {
                    int idx = _history.IndexOf(sys);
                    _history.RemoveAt(idx);
                    _history.Insert(idx, new ChatMessage(ChatRole.System, BuildSystemPrompt()));
                    FireLog("📋 已追加技能上下文");
                }
            }

            _history.Add(new ChatMessage(ChatRole.User, userText));

            try
            {
                FireLog("🤖 请求 LLM ...");
                // 工具经 ChatOptions.Tools 传入（11.x 用法；AIFunction 是 AITool 子类）
                var options = new ChatOptions();
                List<AITool> snapshot;
                lock (_toolsLock) { snapshot = _tools.ConvertAll(t => (AITool)t); }
                if (snapshot.Count > 0)
                    options.Tools = snapshot;

                var response = await _chatClient.GetResponseAsync(_history, options, ct);

                var reply = response.Text ?? "";
                _history.Add(new ChatMessage(ChatRole.Assistant, reply));

                // 自动保存会话（工程目录）
                SaveHistory();

                return reply;
            }
            catch (Exception ex)
            {
                FireLog($"❌ LLM 调用失败: {ex.Message}");
                return $"❌ LLM 调用失败: {ex.Message}";
            }
        }

        /// <summary>获取当前消息历史（供上下文压缩/记忆系统使用）</summary>
        /// <summary>动态更新工具集（MCP 聚合完成后调用，线程安全）。</summary>
        public void SetTools(List<AIFunction> tools)
        {
            lock (_toolsLock) { _tools = tools ?? new List<AIFunction>(); }
            FireLog($"🛠 工具集已更新: {_tools.Count} 个");
        }

        public IReadOnlyList<ChatMessage> History => _history;

        /// <summary>清空会话（/new 等价）</summary>
        public void ClearHistory()
        {
            _history.Clear();
            SaveHistory();
            FireLog("🗑️ 会话已清空");
        }

        // ── 会话持久化（工程目录，可提交）──

        private string SessionFile
        {
            get
            {
                // 会话文件名：main.json（主线会话；后续按主题分文件）
                return Path.Combine(_sessionDir, "main.json");
            }
        }

        private void LoadHistory()
        {
            try
            {
                if (!File.Exists(SessionFile)) return;
                string json = File.ReadAllText(SessionFile);
                // 简单格式：{"messages":[{"role":"user","content":"..."},...]}
                var doc = System.Text.Json.JsonDocument.Parse(json);
                var arr = doc.RootElement.GetProperty("messages");
                foreach (var m in arr.EnumerateArray())
                {
                    string role = m.GetProperty("role").GetString();
                    string content = m.GetProperty("content").GetString();
                    if (role == "user")
                        _history.Add(new ChatMessage(ChatRole.User, content));
                    else if (role == "assistant")
                        _history.Add(new ChatMessage(ChatRole.Assistant, content));
                    else if (role == "system")
                        _history.Add(new ChatMessage(ChatRole.System, content));
                }
                FireLog($"📂 已加载会话历史: {_history.Count} 条");
            }
            catch (Exception ex)
            {
                FireLog($"⚠️ 加载会话失败（忽略）: {ex.Message}");
            }
        }

        private void SaveHistory()
        {
            try
            {
                lock (_saveLock)
                {
                    var msgs = new List<object>();
                    foreach (var m in _history)
                    {
                        msgs.Add(new { role = RoleToString(m.Role), content = m.Text ?? "" });
                    }
                    var payload = new { messages = msgs };
                    string json = System.Text.Json.JsonSerializer.Serialize(payload,
                        new System.Text.Json.JsonSerializerOptions { WriteIndented = true });
                    File.WriteAllText(SessionFile, json);
                }
            }
            catch (Exception ex)
            {
                FireLog($"⚠️ 保存会话失败: {ex.Message}");
            }
        }

        private static string RoleToString(ChatRole role)
        {
            if (role == ChatRole.User) return "user";
            if (role == ChatRole.Assistant) return "assistant";
            return "system";
        }

        private void FireLog(string msg)
        {
            LogReceived?.Invoke(msg);
        }

        public void Dispose()
        {
            _chatClient?.Dispose();
        }
    }
}
