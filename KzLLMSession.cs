using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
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
        private CancellationTokenSource _loopCts;             // 当前工具循环的取消源（主动停止用）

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

                // ⚠ 2026-12-29：不用 FunctionInvokingChatClient（其内部工具循环上限
                //   对几十轮的大任务不够，且无法识别 DeepSeek DSML 原生调用）。
                //   改为裸 IChatClient + 手动工具循环（见 AskAsyncCore）。
                _chatClient = inner;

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
        /// 发送用户消息并获取回复（手动工具循环，支持 DeepSeek DSML 原生调用）。
        /// 全程在后台线程执行（Task.Run），避免任何同步段占用调用线程（可能为 UI 线程）。
        /// 2026-12-29：不依赖 FunctionInvokingChatClient 内部循环（大任务几十轮工具调用会超其
        ///   默认上限导致中途退出），改为手动循环：解析响应 → 执行工具 → 回填 → 再请求，
        ///   直到模型不再调用工具。同时做上下文压缩 + DSML 兜底。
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
                // 手动工具循环：不设轮数硬上限（2026-12-31 老隋定）——正常任务永远不截断，
                //   靠多维度检测 + 主动停止兜底（阈值见 CheckLoopHealth）：
                //   ① 死循环：连续 10 轮完全相同的工具+结果
                //   ② 无进展：最近 15 轮去重签名 < 3（模型原地打转）
                //   ③ 单工具高频：同一工具连续调用 >= 20 轮
                //   ④ 错误风暴：连续 10 轮工具全部异常
                //   ⑤ 主动停止：RequestStop() 取消 _loopCts
                var options = new ChatOptions();
                List<AITool> snapshot;
                lock (_toolsLock) { snapshot = _tools.ConvertAll(t => (AITool)t); }
                if (snapshot.Count > 0)
                    options.Tools = snapshot;

                // 新建本轮取消源（旧轮已结束则丢弃）
                _loopCts?.Dispose();
                _loopCts = new CancellationTokenSource();
                var loopCt = _loopCts.Token;

                int rounds = 0;
                bool stoppedByUser = false;   // 用户主动停止标志
                string lastText = "";
                string lastNonEmptyText = "";   // 最后一次非空 assistant 文本（含工具调用轮的过程描述）
                string lastRoundSig = "";       // 上一轮工具签名（防死循环：连续相同）
                int stallCount = 0;              // 连续相同轮数
                var recentSigs = new System.Collections.Generic.Queue<string>();  // 最近 N 轮签名（无进展检测）
                var sigHistory = new List<string>();                              // 全部签名历史（单工具频率检测）
                string lastToolName = "";       // 上一轮工具名
                int sameToolCount = 0;           // 同一工具连续轮数
                int errStormCount = 0;           // 连续全错轮数

                while (true)
                {
                    // 主动停止检查
                    if (loopCt.IsCancellationRequested)
                    {
                        FireLog($"🛑 收到停止请求，工具循环终止（已执行 {rounds} 轮）");
                        stoppedByUser = true;
                        break;
                    }
                    rounds++;

                    // 上下文压缩：历史太长时折叠早期工具轮次
                    CompactHistoryIfNeeded();

                    FireLog($"🤖 请求 LLM ...（第 {rounds} 轮）");
                    var response = await _chatClient.GetResponseAsync(_history, options, ct);
                    // 11.x：ChatResponse 用 Messages（IList<ChatMessage>），无 Message 属性；
                    // Text 是合并文本
                    var msg = (response.Messages != null && response.Messages.Count > 0)
                        ? response.Messages[0] : null;
                    lastText = msg?.Text ?? response.Text ?? "";
                    if (!string.IsNullOrWhiteSpace(lastText) && !lastText.Contains("<｜｜DSML｜｜"))
                        lastNonEmptyText = lastText;   // 记住最近一次正常文本（DSML 残骸不算）

                    // ── DSML 兜底：DeepSeek 原生工具调用标记（<｜｜DSML｜｜）──
                    // 模型在长上下文下会输出 DSML 格式而非标准 tool_calls。
                    // 若文本含 DSML 块且无标准 ToolCalls，则解析 DSML 并执行。
                    bool hasDsml = !string.IsNullOrEmpty(lastText) &&
                                   lastText.Contains("<｜｜DSML｜｜");
                    if (hasDsml)
                    {
                        FireLog("🔧 检测到 DSML 原生调用，尝试解析执行");
                        var dsmlCalls = ParseDsmlCalls(lastText);
                        if (dsmlCalls.Count > 0)
                        {
                            // 记录 assistant 消息：过程描述文本 + DSML 解析出的 FunctionCallContent
                            // （必须带 CallId/Name/Arguments，模型才能关联后续工具结果）
                            var contents = new List<AIContent>();
                            var cleanText = StripDsmlBlocks(lastText);
                            if (!string.IsNullOrWhiteSpace(cleanText))
                                contents.Add(new TextContent(cleanText.Trim()));
                            foreach (var dc in dsmlCalls)
                                contents.Add(dc);
                            _history.Add(new ChatMessage(ChatRole.Assistant, contents));
                            var roundSig = new System.Text.StringBuilder();
                            foreach (var call in dsmlCalls)
                            {
                                var sig = await ExecuteToolCallAsync(call, ct);
                                if (sig != null)
                                    roundSig.Append(sig);
                            }
                            if (roundSig.Length == 0)
                            {
                                // DSML 无法执行 → 不让它作为最终回复，强制重试
                                FireLog("⚠️ DSML 解析但执行失败，重试");
                                _history.Add(new ChatMessage(ChatRole.User,
                                    "（上一条回复含无法执行的工具调用标记，请重新输出正常的执行步骤，不要使用 DSML 格式）"));
                            }
                            else
                            {
                                // 多维度健康检测（死循环/无进展/单工具高频/错误风暴）
                                var sigNow = roundSig.ToString();
                                string stopReason = CheckLoopHealth(
                                    sigNow, ref lastRoundSig, ref stallCount,
                                    ref recentSigs, sigHistory, ref lastToolName, ref sameToolCount,
                                    roundSig.ToString(), ref errStormCount);
                                if (stopReason != null)
                                {
                                    FireLog($"⚠️ {stopReason}");
                                    break;
                                }
                            }
                            continue; // 继续循环
                        }
                        // DSML 块存在但解析不出调用 → 兜底：不让它作为最终回复
                        FireLog("⚠️ 回复含 DSML 标记但无法解析，强制重试");
                        _history.Add(new ChatMessage(ChatRole.User,
                            "（上一条回复含无效的工具调用标记，请重新输出，不要使用 DSML 格式）"));
                        continue;
                    }

                    // ── 标准工具调用（M.E.AI 11.x：Contents 里的 FunctionCallContent）──
                    var toolCalls = new List<FunctionCallContent>();
                    if (msg?.Contents != null)
                    {
                        foreach (var c in msg.Contents)
                        {
                            if (c is FunctionCallContent fc)
                                toolCalls.Add(fc);
                        }
                    }
                    if (toolCalls.Count > 0)
                    {
                        // assistant 消息必须带上 FunctionCallContent（含 CallId/Name/Arguments），
                        // 否则模型无法关联后续的工具结果。
                        // ⚠ 2026-12-29：若 CallId 为空（DeepSeek 兼容模式常见），必须统一补 id，
                        //   否则 tool 结果回填用 name 当 tool_call_id → 与 assistant 不匹配 →
                        //   OpenAI 端忽略 Tool 消息 → LLM 看到所有工具结果为空！
                        var contents = new List<AIContent>();
                        if (!string.IsNullOrWhiteSpace(lastText))
                            contents.Add(new TextContent(lastText));
                        int callIdx = 0;
                        foreach (var tc in toolCalls)
                        {
                            // ⚠ CallId 可能为空（DeepSeek 兼容模式）：统一补 id，
                            //   并写入 AdditionalProperties，回填时从那里取同一个 id
                            var effectiveId = tc.CallId;
                            if (string.IsNullOrEmpty(effectiveId))
                            {
                                effectiveId = $"call_{rounds}_{callIdx}";
                                tc.AdditionalProperties["_effectiveCallId"] = effectiveId;
                            }
                            contents.Add(tc);
                            callIdx++;
                        }
                        _history.Add(new ChatMessage(ChatRole.Assistant, contents));
                        // 汇总本轮工具签名（工具名+结果），用于死循环检测
                        var roundSig = new System.Text.StringBuilder();
                        foreach (var tc in toolCalls)
                        {
                            var sig = await ExecuteToolCallAsync(tc, ct);
                            if (sig != null)
                                roundSig.Append(sig);
                        }
                        if (roundSig.Length == 0) break; // 工具都失败（无签名），避免死循环
                        // 多维度健康检测（死循环/无进展/单工具高频/错误风暴）
                        var sigNow = roundSig.ToString();
                        string stopReason = CheckLoopHealth(
                            sigNow, ref lastRoundSig, ref stallCount,
                            ref recentSigs, sigHistory, ref lastToolName, ref sameToolCount,
                            roundSig.ToString(), ref errStormCount);
                        if (stopReason != null)
                        {
                            FireLog($"⚠️ {stopReason}");
                            break;
                        }
                        continue;
                    }

                    // 无工具调用 → 最终回复（空文本不添加 assistant 消息，避免污染历史）
                    if (!string.IsNullOrWhiteSpace(lastText))
                        _history.Add(new ChatMessage(ChatRole.Assistant, lastText));
                    break;
                }

                // 自动保存会话（工程目录）
                SaveHistory();

                // 用户主动停止 → 明确提示（不返回工具摘要）
                if (stoppedByUser)
                {
                    return $"🛑 已停止（已完成 {rounds} 轮工具调用）。如需继续，请发新指令。";
                }

                // 兜底：最终文本若仍是 DSML 残骸，说明无法执行，给提示
                if (lastText.Contains("<｜｜DSML｜｜") || lastText.Contains("<｜｜"))
                {
                    return "⚠️ 模型输出异常（含未解析的工具调用标记）。请发「继续」重试。";
                }
                // 无文本回复时：优先用最近一次非空文本；再不行取最后几个工具结果摘要
                if (string.IsNullOrWhiteSpace(lastText))
                {
                    if (!string.IsNullOrWhiteSpace(lastNonEmptyText))
                        return lastNonEmptyText;
                    var tail = _history.Where(m => m.Role == ChatRole.Tool)
                        .Select(m => m.Text ?? "")
                        .Where(t => !string.IsNullOrWhiteSpace(t))
                        .Reverse().Take(5).Reverse().ToList();
                    if (tail.Count > 0)
                        return $"✅ 已执行完成。最近结果：\n\n" + string.Join("\n\n", tail);
                    return "✅ 完成（工具已执行，无文本总结）";
                }
                return lastText;
            }
            catch (Exception ex)
            {
                FireLog($"❌ LLM 调用失败: {ex.Message}");
                return $"❌ LLM 调用失败: {ex.Message}";
            }
        }

        /// <summary>执行单个工具调用（标准 FunctionCallContent 或 DSML 解析出的调用）。
        /// 返回签名（工具名+结果摘要）用于死循环检测；执行失败也返回签名（错误也参与检测）。</summary>
        private async Task<string> ExecuteToolCallAsync(FunctionCallContent call, CancellationToken ct)
        {
            try
            {
                // 取有效 CallId：主循环若补了 id 会写在 AdditionalProperties
                var callId = GetEffectiveCallId(call);

                // 找匹配的 AIFunction
                var tool = _tools.FirstOrDefault(t =>
                    string.Equals(t.Name, call.Name, StringComparison.OrdinalIgnoreCase) ||
                    call.Name.EndsWith("_" + t.Name, StringComparison.OrdinalIgnoreCase));
                if (tool == null)
                {
                    FireLog($"⚠️ 工具不存在: {call.Name}");
                    // 仍回填错误，让模型知道（M.E.AI 11.x：工具结果用 FunctionResultContent）
                    _history.Add(new ChatMessage(ChatRole.Tool,
                        new List<AIContent> { new FunctionResultContent(callId, $"工具不存在: {call.Name}") }));
                    return $"{call.Name}:工具不存在";
                }

                // 解析参数（Arguments 已是 IDictionary<string,object>，直接转）
                var args = new Dictionary<string, object>();
                if (call.Arguments != null)
                {
                    foreach (var kv in call.Arguments)
                        args[kv.Key] = kv.Value;
                }

                FireLog($"🛠 执行工具: {call.Name}({string.Join(", ", args.Keys)}) ...");
                // AIFunctionArguments 由字典构造（M.E.AI 11.x：InvokeAsync 接收 AIFunctionArguments）
                var invokeArgs = new AIFunctionArguments(new Dictionary<string, object>(args));
                var result = await tool.InvokeAsync(invokeArgs, ct);
                var text = result?.ToString() ?? "✅ 执行完成";

                _history.Add(new ChatMessage(ChatRole.Tool,
                    new List<AIContent> { new FunctionResultContent(callId, text) }));
                FireLog($"✅ 工具完成: {call.Name} → {text.Length} 字符");
                var sig = text.Length > 100 ? text.Substring(0, 100) : text;
                return $"{call.Name}:{sig}";
            }
            catch (Exception ex)
            {
                FireLog($"❌ 工具执行异常: {call.Name}: {ex.Message}");
                _history.Add(new ChatMessage(ChatRole.Tool,
                    new List<AIContent> { new FunctionResultContent(GetEffectiveCallId(call), $"❌ 工具执行异常: {ex.Message}") }));
                return $"{call.Name}:ERROR:{ex.Message}"; // 错误也参与死循环检测
            }
        }

        /// <summary>取工具调用的有效 CallId（主循环补的 id 在 AdditionalProperties）。</summary>
        private static string GetEffectiveCallId(FunctionCallContent call)
        {
            if (!string.IsNullOrEmpty(call.CallId))
                return call.CallId;
            if (call.AdditionalProperties != null &&
                call.AdditionalProperties.TryGetValue("_effectiveCallId", out var v) &&
                v is string s && !string.IsNullOrEmpty(s))
                return s;
            return call.Name;
        }

        /// <summary>
        /// 多维度工具循环健康检测（2026-12-31 老隋定：不设轮数硬上限，靠检测+主动停止兜底）。
        /// 返回停止原因字符串；健康则返回 null。
        /// </summary>
        private string CheckLoopHealth(
            string sigNow, ref string lastRoundSig, ref int stallCount,
            ref System.Collections.Generic.Queue<string> recentSigs, List<string> sigHistory,
            ref string lastToolName, ref int sameToolCount,
            string fullSig, ref int errStormCount)
        {
            // ① 死循环：连续完全相同的工具+结果
            if (sigNow == lastRoundSig)
            {
                stallCount++;
                if (stallCount >= 10)
                    return $"检测到死循环（连续 {stallCount} 轮相同工具调用），终止";
            }
            else
            {
                stallCount = 0;
                lastRoundSig = sigNow;
            }

            // ② 无进展：最近 15 轮去重签名 < 3 个（模型原地打转）
            recentSigs.Enqueue(sigNow);
            if (recentSigs.Count > 15) recentSigs.Dequeue();
            if (recentSigs.Count >= 15)
            {
                var unique = recentSigs.Distinct().Count();
                if (unique < 3)
                    return $"检测到无进展（最近 15 轮仅 {unique} 种工具调用），终止";
            }

            // ③ 单工具高频：同一工具连续调用 >= 20 轮
            sigHistory.Add(fullSig);
            string firstTool = fullSig.Split(':')[0];
            if (firstTool == lastToolName)
            {
                sameToolCount++;
                if (sameToolCount >= 20)
                    return $"检测到单工具高频（连续 {sameToolCount} 轮调用 {firstTool}），终止";
            }
            else
            {
                sameToolCount = 1;
                lastToolName = firstTool;
            }

            // ④ 错误风暴：连续 10 轮工具全部异常
            if (fullSig.Contains("ERROR:"))
            {
                errStormCount++;
                if (errStormCount >= 10)
                    return $"检测到错误风暴（连续 {errStormCount} 轮工具异常），终止";
            }
            else
            {
                errStormCount = 0;
            }

            return null; // 健康
        }

        /// <summary>解析 DeepSeek DSML 原生工具调用文本，返回调用列表。</summary>
        private List<FunctionCallContent> ParseDsmlCalls(string text)
        {
            var calls = new List<FunctionCallContent>();
            try
            {
                // DSML 格式（兼容全角｜｜和半角||两种竖线变体）：
                // <｜｜DSML｜｜ calls>
                // <｜｜DSML｜｜ invoke name="工具名">
                // <｜｜DSML｜｜ parameter name="参数名" string="true">值<｜｜DSML｜｜ parameter>
                // <｜｜DSML｜｜ invoke>
                // <｜｜DSML｜｜ calls>
                const string DSML = @"(?:<｜｜DSML｜｜|<\|\|DSML\|\||\|\|DSML\|\|)";
                var invokeMatches = System.Text.RegularExpressions.Regex.Matches(
                    text, DSML + @"\s*invoke\s+name\s*=\s*""([^""]+)""");
                foreach (System.Text.RegularExpressions.Match m in invokeMatches)
                {
                    var name = m.Groups[1].Value;
                    // 找该 invoke 块内的全部 parameter（按 invoke 块边界提取，避免跨块误匹配）
                    var args = new Dictionary<string, string>();
                    int blockStart = m.Index;
                    int blockEnd = text.IndexOf("invoke>", blockStart);
                    if (blockEnd < 0) blockEnd = text.Length;
                    var block = text.Substring(blockStart, blockEnd - blockStart);
                    var paramMatches = System.Text.RegularExpressions.Regex.Matches(
                        block, DSML + @"\s*parameter\s+name\s*=\s*""([^""]+)""[^>]*>(.*?)" + DSML + @"\s*parameter>",
                        System.Text.RegularExpressions.RegexOptions.Singleline);                    foreach (System.Text.RegularExpressions.Match p in paramMatches)
                    {
                        args[p.Groups[1].Value] = p.Groups[2].Value;
                    }
                    // Dictionary<string,string> → Dictionary<string,object>（泛型不变性）
                    var objArgs = new Dictionary<string, object>();
                    foreach (var kv in args) objArgs[kv.Key] = kv.Value;
                    calls.Add(new FunctionCallContent(
                        $"dsml_{calls.Count}",
                        name,
                        objArgs));
                }
            }
            catch (Exception ex)
            {
                FireLog($"⚠️ DSML 解析异常: {ex.Message}");
            }
            return calls;
        }

        /// <summary>从文本中剥离 DSML 块，保留过程描述文本。</summary>
        private string StripDsmlBlocks(string text)
        {
            return System.Text.RegularExpressions.Regex.Replace(
                text, @"<｜｜DSML｜｜.*?(?:<｜｜DSML｜｜|$)", "",
                System.Text.RegularExpressions.RegexOptions.Singleline);
        }

        /// <summary>上下文压缩：历史消息总量超阈值时，折叠最早的 assistant+tool 轮次为摘要。</summary>
        private void CompactHistoryIfNeeded()
        {
            try
            {
                const int MAX_HISTORY_CHARS = 60000;  // 触发压缩的总字符阈值
                const int KEEP_LAST_MESSAGES = 12;    // 保留最近 N 条消息（不折叠）
                const int MIN_FOLD_ROUNDS = 3;        // 至少折叠 3 轮才值得

                int total = _history.Sum(m => m.Text?.Length ?? 0);
                if (total <= MAX_HISTORY_CHARS)
                    return;

                // 找最早的可折叠段：跳过 System，从第 1 条开始，保留最近 KEEP_LAST
                int keepFrom = Math.Max(1, _history.Count - KEEP_LAST_MESSAGES);
                if (keepFrom < MIN_FOLD_ROUNDS + 1)
                    return; // 历史太短没必要

                var foldable = _history.Take(keepFrom).Skip(1).ToList(); // 不含 System(0)
                // 只折叠 assistant(含工具调用) + tool 消息
                var toFold = foldable.Where(m =>
                    m.Role == ChatRole.Tool || m.Role == ChatRole.Assistant).ToList();
                if (toFold.Count < MIN_FOLD_ROUNDS)
                    return;

                // 生成摘要（前几条的文本截断拼接）
                var sb = new System.Text.StringBuilder();
                sb.AppendLine("【以下为早期执行记录摘要，已压缩以节省上下文】");
                foreach (var m in toFold.Take(6))
                {
                    var t = (m.Text ?? "").Replace("\n", " ");
                    if (t.Length > 200) t = t.Substring(0, 200) + "…";
                    sb.AppendLine($"- {RoleName(m.Role)}: {t}");
                }
                sb.AppendLine($"（共压缩 {toFold.Count} 条早期记录，如需细节请单独询问）");

                // 移除被折叠的消息，插入一条系统摘要消息
                _history.RemoveRange(1, keepFrom - 1);
                _history.Insert(1, new ChatMessage(ChatRole.System, sb.ToString()));
                FireLog($"📉 上下文压缩: 折叠 {toFold.Count} 条早期消息 → 摘要（总 {total} 字符）");
            }
            catch (Exception ex)
            {
                FireLog($"⚠️ 上下文压缩失败: {ex.Message}");
            }
        }

        private static string RoleName(ChatRole r)
        {
            if (r == ChatRole.User) return "用户";
            if (r == ChatRole.Tool) return "工具";
            if (r == ChatRole.Assistant) return "助手";
            return "系统";
        }

        /// <summary>获取当前消息历史（供上下文压缩/记忆系统使用）</summary>
        /// <summary>动态更新工具集（MCP 聚合完成后调用，线程安全）。</summary>
        public void SetTools(List<AIFunction> tools)
        {
            lock (_toolsLock) { _tools = tools ?? new List<AIFunction>(); }
            FireLog($"🛠 工具集已更新: {_tools.Count} 个");
        }

        public IReadOnlyList<ChatMessage> History => _history;

        /// <summary>请求停止当前工具循环（主动停止指令/停止按钮）。毫秒级，不阻塞。</summary>
        public void RequestStop()
        {
            try
            {
                var cts = _loopCts;
                if (cts != null && !cts.IsCancellationRequested)
                    cts.Cancel();
                FireLog("🛑 已请求停止当前任务");
            }
            catch (Exception ex)
            {
                FireLog($"⚠️ 停止请求异常: {ex.Message}");
            }
        }

        /// <summary>清空会话（/new 等价）</summary>
        public void ClearHistory()
        {
            _history.Clear();
            SaveHistory();
            FireLog("🗑️ 会话已清空");
        }

        /// <summary>
        /// 视觉分析：把图片（本地路径 / data URL / base64 / http URL）发给 LLM 判断。
        /// 独立请求（不污染主对话历史）。返回模型文本回复。
        /// 2026-12-30：多模态支持——用 DataContent（M.E.AI 11.x）承载图片，
        ///   OpenAI 适配器自动转 image_url。前提：模型支持视觉输入。
        /// </summary>
        public async Task<string> AnalyzeImageAsync(string imagePathOrBase64, string question = null,
            CancellationToken ct = default)
        {
            if (_chatClient == null)
            {
                InitializeClient();
                if (_chatClient == null)
                    return "⚠️ LLM 未初始化：请先在 config.json 配置 apikey/model";
            }
            try
            {
                var contents = new List<AIContent>();
                long imgBytes = 0;

                // ── 解析图片输入：data URL / http(s) URL / 本地路径 / 纯 base64 ──
                var input = (imagePathOrBase64 ?? "").Trim();
                if (input.StartsWith("data:", StringComparison.OrdinalIgnoreCase))
                {
                    // data:image/png;base64,xxxx
                    int comma = input.IndexOf(',');
                    if (comma < 0) return "❌ data URL 格式错误（缺少逗号）";
                    string mime = input.Substring(5, comma - 5).Split(';')[0];
                    string b64 = input.Substring(comma + 1);
                    try
                    {
                        var bytes = Convert.FromBase64String(b64);
                        imgBytes = bytes.Length;
                        contents.Add(new DataContent(new ReadOnlyMemory<byte>(bytes), mime));
                    }
                    catch (FormatException)
                    {
                        return "❌ base64 解码失败";
                    }
                }
                else if (input.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
                         input.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
                {
                    // 远程 URL（飞书图片等）——UriContent
                    contents.Add(new DataContent(new Uri(input)));
                    imgBytes = -1; // 未知大小
                }
                else if (File.Exists(input))
                {
                    // 本地文件路径
                    string ext = Path.GetExtension(input).ToLowerInvariant();
                    string mime = ext == ".jpg" || ext == ".jpeg" ? "image/jpeg"
                        : ext == ".png" ? "image/png"
                        : ext == ".gif" ? "image/gif"
                        : ext == ".webp" ? "image/webp"
                        : ext == ".bmp" ? "image/bmp"
                        : "image/png";
                    var bytes = File.ReadAllBytes(input);
                    imgBytes = bytes.Length;
                    if (bytes.Length > 15 * 1024 * 1024)
                        return $"❌ 图片过大（{bytes.Length / 1024.0 / 1024.0:F1} MB > 15MB）";
                    contents.Add(new DataContent(new ReadOnlyMemory<byte>(bytes), mime));
                }
                else
                {
                    // 纯 base64 兜底（自动按 PNG 处理；失败则明确报错）
                    try
                    {
                        var bytes = Convert.FromBase64String(input);
                        imgBytes = bytes.Length;
                        contents.Add(new DataContent(new ReadOnlyMemory<byte>(bytes), "image/png"));
                    }
                    catch (FormatException)
                    {
                        return $"❌ 无法识别图片输入（路径不存在: {input}，且不是有效 base64/data URL）";
                    }
                }

                contents.Add(new TextContent(string.IsNullOrWhiteSpace(question)
                    ? "请描述这张图片的内容，并判断它是否符合要求。"
                    : question));

                // 独立请求：不污染主对话历史
                var messages = new List<ChatMessage>
                {
                    new ChatMessage(ChatRole.System,
                        "你是视觉分析助手。请根据用户提供的图片回答。只输出分析结论，不要复述问题。"),
                    new ChatMessage(ChatRole.User, contents),
                };

                FireLog($"🖼️ 视觉分析请求（图片 {imgBytes:0} 字节）...");
                var response = await _chatClient.GetResponseAsync(messages, null, ct);
                var text = response?.Text ?? "";
                if (string.IsNullOrWhiteSpace(text) && response?.Messages != null && response.Messages.Count > 0)
                    text = response.Messages[0]?.Text ?? "";
                if (string.IsNullOrWhiteSpace(text))
                    return "⚠️ 模型未返回文本（可能不支持视觉输入）";
                return text;
            }
            catch (Exception ex)
            {
                FireLog($"❌ 视觉分析失败: {ex.Message}");
                return $"❌ 视觉分析失败: {ex.Message}";
            }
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
