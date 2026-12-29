using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// AI 会话管理器——串联 nlp_worker 客户端 + LLM 会话 + 工具 + 记忆
    /// 
    /// 流程：飞书消息（经 relay 从 nlp_client 来）
    ///   → 收到 user_message → 调用 KzLLMSession.AskAsync（自动工具循环）
    ///   → 回复 claude_output → relay → 飞书
    /// 
    /// 阶段A：核心闭环（消息 → LLM → 回复）
    /// 阶段B/C：工具注册 + 记忆系统（后续接入）
    /// </summary>
    public class KzAISessionManager : IDisposable
    {
        private readonly KzNlpWorkerClient _workerClient;
        private readonly KzLLMSession _llmSession;
        private readonly KzMemoryStore _memory;
        private readonly string _projectPath;

        public event Action<string> LogReceived;

        public KzAISessionManager(KzNlpWorkerClient workerClient, string projectPath, string author,
            List<Microsoft.Extensions.AI.AIFunction> tools)
        {
            _workerClient = workerClient;
            _projectPath = projectPath;
            _memory = new KzMemoryStore(projectPath, author);
            _llmSession = new KzLLMSession(projectPath, tools);
            _llmSession.LogReceived += msg => LogReceived?.Invoke(msg);

            _workerClient.MessageReceived += OnWorkerMessage;
        }

        /// <summary>动态注入工具集（MCP 聚合完成后调用）。</summary>
        public void SetTools(List<Microsoft.Extensions.AI.AIFunction> tools)
        {
            _llmSession.SetTools(tools);
        }

        /// <summary>注入技能内容（MCP 聚合后按 main_skills 拉取，可随时更新；已提问过也会就地追加）。</summary>
        public void SetSkillContext(string content)
        {
            _llmSession.SkillContext = content ?? "";
            LogReceived?.Invoke($"📚 技能上下文已注入: {_llmSession.SkillContext.Length} 字符");
        }

        /// <summary>配置 LLM（加载配置后调用）</summary>
        public void Configure(KzConfig config)
        {
            _llmSession.Provider = config.Provider;
            _llmSession.Model = config.Model;
            _llmSession.ApiKey = config.ApiKey;
            _llmSession.Endpoint = config.Endpoint;
            _llmSession.SystemPrompt = config.SystemPrompt;
            _llmSession.InitializeClient();
        }

        /// <summary>供主窗口转发 relay 消息（收到 user_message 时调用）</summary>
        public void OnRelayMessage(string raw)
        {
            try
            {
                var msg = ParseJson(raw);
                string type = GetStr(msg, "type");
                string text = GetStr(msg, "text");
                switch (type)
                {
                    case "user_message":
                        _ = HandleUserMessage(text);
                        break;
                    case "user_choice":
                        _ = HandleUserMessage($"（用户选择）{GetStr(msg, "selected")}");
                        break;
                    case "connected":
                        LogReceived?.Invoke($"✅ AI 会话已连接通道");
                        break;
                }
            }
            catch (Exception ex)
            {
                LogReceived?.Invoke($"❌ 消息处理异常: {ex.Message}");
            }
        }

        /// <summary>本地 UI 直接提问（插件窗口聊天框），返回回复文本</summary>
        public async Task<string> AskLocalAsync(string text)
        {
            if (string.IsNullOrWhiteSpace(text)) return "";
            var reply = await _llmSession.AskAsync(text);
            _memory.AppendRecent(text, reply);
            return reply;
        }

        private async void OnWorkerMessage(string raw)
        {
            try
            {
                var msg = ParseJson(raw);
                string type = GetStr(msg, "type");
                string text = GetStr(msg, "text");

                switch (type)
                {
                    case "user_message":
                        await HandleUserMessage(text);
                        break;
                    case "user_choice":
                        await HandleUserMessage($"（用户选择）{GetStr(msg, "selected")}");
                        break;
                    case "connected":
                        LogReceived?.Invoke($"✅ AI 会话已连接通道");
                        break;
                }
            }
            catch (Exception ex)
            {
                LogReceived?.Invoke($"❌ 消息处理异常: {ex.Message}");
            }
        }

        private async Task HandleUserMessage(string text)
        {
            if (string.IsNullOrWhiteSpace(text)) return;

            LogReceived?.Invoke($"📩 收到: {text}");
            await _workerClient.SendThinkingAsync("🤔 思考中...");

            // 调用 LLM（自动工具循环）
            string reply = await _llmSession.AskAsync(text);

            // 记忆：对话写入 recent（按作者分文件，append-only）
            _memory.AppendRecent(text, reply);

            // 回复飞书
            await _workerClient.SendReplyAsync(reply);
            LogReceived?.Invoke($"📤 回复: {reply}");
        }

        /// <summary>清空会话（/new）</summary>
        public void ClearSession()
        {
            _llmSession.ClearHistory();
        }

        // ── JSON 工具（与现有代码一致）──

        private static Dictionary<string, object> ParseJson(string json)
        {
            var dict = new Dictionary<string, object>();
            try
            {
                using var doc = System.Text.Json.JsonDocument.Parse(json);
                foreach (var prop in doc.RootElement.EnumerateObject())
                {
                    dict[prop.Name] = prop.Value.ValueKind == System.Text.Json.JsonValueKind.String
                        ? prop.Value.GetString() : prop.Value.ToString();
                }
            }
            catch { }
            return dict;
        }

        private static string GetStr(Dictionary<string, object> dict, string key)
        {
            return dict.TryGetValue(key, out var v) ? v?.ToString() ?? "" : "";
        }

        public void Dispose()
        {
            _llmSession?.Dispose();
            _workerClient?.Dispose();
        }
    }
}
