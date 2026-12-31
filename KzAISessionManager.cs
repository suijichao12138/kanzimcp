using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net.Http;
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

        /// <summary>视觉分析：把图片（路径/data URL/base64/URL）发给 LLM 判断（独立请求，不污染主对话）。</summary>
        public async Task<string> AnalyzeImageAsync(string imagePathOrBase64, string question = null)
        {
            try
            {
                return await _llmSession.AnalyzeImageAsync(imagePathOrBase64, question);
            }
            catch (Exception ex)
            {
                LogReceived?.Invoke($"❌ 视觉分析异常: {ex.Message}");
                return $"❌ 视觉分析异常: {ex.Message}";
            }
        }

        /// <summary>请求停止当前工具循环（停止按钮/飞书停止指令用）。毫秒级不阻塞。</summary>
        public void StopCurrentTask()
        {
            _llmSession.RequestStop();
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

            // ── 停止指令（2026-12-31）：飞书侧发「停止」「停」「stop」→ 取消当前工具循环 ──
            var t = text.Trim().ToLowerInvariant();
            if (t == "停止" || t == "停" || t == "stop")
            {
                // 只取消循环；不回复（旧循环被取消后 AskAsync 会返回"已停止"，由它回复，避免重复）
                _llmSession.RequestStop();
                LogReceived?.Invoke("🛑 收到停止指令，已请求取消当前任务");
                return;
            }

            // ── [FILE_DOWNLOAD] 指令：飞书桥发来的文件/图片下载请求（2026-12-30）──
            // 格式：[FILE_DOWNLOAD]\nurl=http://host:port/bot/inbox/xxx\nname=xxx
            // 下载到 <工程>/kanzi-ai/inbox/，然后告知 LLM 路径（图片可用 kz_analyze_image 查看）
            if (text.StartsWith("[FILE_DOWNLOAD]"))
            {
                string localPath = await DownloadFileToInbox(text);
                if (localPath == null)
                {
                    await _workerClient.SendReplyAsync("❌ 文件下载失败（无法从飞书桥获取文件）");
                    return;
                }
                string fileName = ExtractFileName(text);
                bool isImage = IsImageExtension(localPath);
                string msg = isImage
                    ? $"收到用户发来的图片，已保存到: {localPath}\n请用 kz_analyze_image 工具查看这张图片并判断（图片路径={localPath}）。"
                    : $"收到用户发来的文件，已保存到: {localPath}\n请用 kz_read_file 读取内容（如需）。文件名: {fileName}";
                await _workerClient.SendThinkingAsync("🤔 思考中...");
                await _llmSession.AskAsync(msg);
                await _workerClient.SendReplyAsync($"✅ 已收到{(isImage ? "图片" : "文件")}: {fileName}\n保存路径: {localPath}");
                return;
            }

            await _workerClient.SendThinkingAsync("🤔 思考中...");

            // 调用 LLM（自动工具循环）
            string reply = await _llmSession.AskAsync(text);

            // 记忆：对话写入 recent（按作者分文件，append-only）
            _memory.AppendRecent(text, reply);

            // ── [FILE] 截图/文件回传（2026-12-30）：解析回复里的 [FILE]path= 标记，
            //    读文件 POST 到桥 /upload 回发飞书（桥 open_id 为空时自动用 last_sender）──
            var uploadResults = await UploadMarkedFiles(reply);

            // 清理 [FILE] 标记后发纯文本
            string cleanReply = CleanFileMarkers(reply);
            await _workerClient.SendReplyAsync(cleanReply);
            LogReceived?.Invoke($"📤 回复: {cleanReply}" + (uploadResults.Count > 0
                ? $"\n🖼️ 已回传 {uploadResults.Count} 个文件到飞书" : ""));
        }

        // ── [FILE] 回传辅助（2026-12-30）──

        /// <summary>从回复里提取 [FILE] path= 标记，读文件 POST 到桥 /upload 回发飞书。</summary>
        private async Task<List<string>> UploadMarkedFiles(string reply)
        {
            var results = new List<string>();
            try
            {
                if (string.IsNullOrEmpty(reply) || !reply.Contains("[FILE]")) return results;
                var paths = ExtractFileMarkers(reply);
                if (paths.Count == 0) return results;

                // 桥 HTTP 地址：ws://<relay_host>:58080 → http://<relay_host>:8081/<channel>/upload
                string relayHost = _workerClient?.RelayHost;
                if (string.IsNullOrEmpty(relayHost))
                {
                    LogReceived?.Invoke("⚠️ 无法回传文件：未知 relay host");
                    return results;
                }
                const int bridgeHttpPort = 8081;   // 桥 HTTP 文件服务端口（配置 http_port）
                string botName = _workerClient?.ChannelName ?? "default";
                string uploadUrl = $"http://{relayHost}:{bridgeHttpPort}/{botName}/upload";

                using var client = new HttpClient();
                client.Timeout = TimeSpan.FromSeconds(120);
                foreach (var path in paths)
                {
                    try
                    {
                        if (!File.Exists(path))
                        {
                            LogReceived?.Invoke($"⚠️ 回传文件不存在: {path}");
                            continue;
                        }
                        var bytes = File.ReadAllBytes(path);
                        var name = Path.GetFileName(path);
                        // 无后缀按文件头识别图片类型（截图常存成裸名）
                        if (string.IsNullOrEmpty(Path.GetExtension(name)))
                        {
                            var ext = SniffImageExt(bytes);
                            if (ext != null) name += ext;
                        }
                        var content = new ByteArrayContent(bytes);
                        content.Headers.ContentType =
                            new System.Net.Http.Headers.MediaTypeHeaderValue("application/octet-stream");
                        var url = $"{uploadUrl}?name={Uri.EscapeDataString(name)}";
                        var resp = await client.PostAsync(url, content);
                        if (resp.IsSuccessStatusCode)
                        {
                            results.Add(path);
                            LogReceived?.Invoke($"🖼️ 已回传: {path} → 飞书");
                        }
                        else
                        {
                            LogReceived?.Invoke($"⚠️ 回传失败 HTTP {(int)resp.StatusCode}: {path}");
                        }
                    }
                    catch (Exception ex)
                    {
                        LogReceived?.Invoke($"❌ 回传异常 {path}: {ex.Message}");
                    }
                }
            }
            catch (Exception ex)
            {
                LogReceived?.Invoke($"❌ 文件回传处理失败: {ex.Message}");
            }
            return results;
        }

        /// <summary>从回复里提取所有 [FILE] 标记的 path= 路径。</summary>
        private static List<string> ExtractFileMarkers(string reply)
        {
            var paths = new List<string>();
            int idx = 0;
            while (idx < reply.Length)
            {
                int fi = reply.IndexOf("[FILE]", idx, StringComparison.OrdinalIgnoreCase);
                if (fi < 0) break;
                int pe = reply.IndexOf("path=", fi, StringComparison.OrdinalIgnoreCase);
                if (pe < 0 || pe > fi + 60) { idx = fi + 6; continue; }
                int start = pe + 5;
                // 路径到行尾（支持引号包裹）
                int lineEnd = reply.IndexOf('\n', start);
                if (lineEnd < 0) lineEnd = reply.Length;
                string path = reply.Substring(start, lineEnd - start).Trim();
                path = path.Trim('"', '\'', ' ', '\r');
                if (path.Length > 0) paths.Add(path);
                idx = lineEnd;
            }
            return paths;
        }

        /// <summary>清理回复里的 [FILE]path= 标记（保留正文）。</summary>
        private static string CleanFileMarkers(string reply)
        {
            if (string.IsNullOrEmpty(reply) || !reply.Contains("[FILE]")) return reply;
            var lines = reply.Split('\n').ToList();
            var kept = lines.Where(l =>
            {
                var t = l.Trim();
                return !(t.StartsWith("[FILE]", StringComparison.OrdinalIgnoreCase) ||
                         t.StartsWith("path=", StringComparison.OrdinalIgnoreCase) ||
                         (t.Contains("[FILE]") && t.Contains("path=")));
            }).ToList();
            return string.Join("\n", kept).Trim();
        }

        /// <summary>按文件头识别图片扩展名（无后缀截图）。</summary>
        private static string SniffImageExt(byte[] data)
        {
            if (data == null || data.Length < 8) return null;
            // PNG
            if (data[0] == 0x89 && data[1] == 0x50 && data[2] == 0x4E && data[3] == 0x47) return ".png";
            // JPEG
            if (data[0] == 0xFF && data[1] == 0xD8) return ".jpg";
            // GIF
            if (data[0] == 0x47 && data[1] == 0x49 && data[2] == 0x46) return ".gif";
            // BMP
            if (data[0] == 0x42 && data[1] == 0x4D) return ".bmp";
            // WEBP
            if (data.Length > 11 && data[0] == 0x52 && data[1] == 0x49 && data[2] == 0x46 && data[3] == 0x46
                && data[8] == 0x57 && data[9] == 0x45 && data[10] == 0x42 && data[11] == 0x50) return ".webp";
            return null;
        }

        // ── [FILE_DOWNLOAD] 下载辅助（2026-12-30）──

        /// <summary>从 [FILE_DOWNLOAD] 指令里解析 url 并下载到 <工程>/kanzi-ai/inbox/，返回本地路径。</summary>
        private async Task<string> DownloadFileToInbox(string instruction)
        {
            try
            {
                var url = ExtractFileUrl(instruction);
                if (string.IsNullOrEmpty(url)) return null;
                var name = ExtractFileName(instruction);
                string inboxDir = Path.Combine(_projectPath, "kanzi-ai", "inbox");
                Directory.CreateDirectory(inboxDir);
                // 时间戳防重名
                string localPath = Path.Combine(inboxDir,
                    $"{DateTime.Now:yyyyMMdd_HHmmss}_{SanitizeFileName(name)}");

                using var client = new HttpClient();
                client.Timeout = TimeSpan.FromSeconds(120);
                var bytes = await client.GetByteArrayAsync(url);
                File.WriteAllBytes(localPath, bytes);
                LogReceived?.Invoke($"📥 已下载文件: {url} → {localPath}（{bytes.Length / 1024.0:F1} KB）");
                return localPath;
            }
            catch (Exception ex)
            {
                LogReceived?.Invoke($"❌ 下载失败: {ex.Message}");
                return null;
            }
        }

        private static string ExtractFileUrl(string instruction)
        {
            // 格式：url=http://host:port/bot/inbox/xxx.png
            var lines = (instruction ?? "").Split('\n');
            foreach (var line in lines)
            {
                var t = line.Trim();
                if (t.StartsWith("url=", StringComparison.OrdinalIgnoreCase))
                    return t.Substring(4).Trim();
            }
            return null;
        }

        private static string ExtractFileName(string instruction)
        {
            var lines = (instruction ?? "").Split('\n');
            foreach (var line in lines)
            {
                var t = line.Trim();
                if (t.StartsWith("name=", StringComparison.OrdinalIgnoreCase))
                    return t.Substring(5).Trim();
            }
            return "file";
        }

        private static string SanitizeFileName(string name)
        {
            var invalid = Path.GetInvalidFileNameChars();
            var chars = name.Select(c => invalid.Contains(c) ? '_' : c).ToArray();
            return new string(chars);
        }

        private static bool IsImageExtension(string path)
        {
            var ext = Path.GetExtension(path ?? "").ToLowerInvariant();
            return ext == ".png" || ext == ".jpg" || ext == ".jpeg" || ext == ".gif" || ext == ".webp" || ext == ".bmp";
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
