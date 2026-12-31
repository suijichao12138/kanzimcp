using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using Media = System.Windows.Media;
using Rightware.Kanzi.Studio.PluginInterface;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 主窗口：上下结构 — 连接栏 / MCP 日志 / 聊天消息 / 输入框
    /// </summary>
    public partial class KzMainWindow : UserControl, PluginWindow, IDisposable
    {
        #pragma warning disable CS0067
        public event EventHandler TitleChanged;
        #pragma warning restore CS0067

        public string Icon => null;
        public string Title => "AI MCP 助手";
        public PluginWindowState SerializeState() => null;

        private readonly KanziStudio _studio;
        private readonly KzMCPReflectionBridge _bridge;
        private readonly KzMCPServerClient _mcpClient;
#pragma warning disable CS0649
        private KzWSClient _wsClient;
#pragma warning restore CS0649
        private bool _chatConnected;
        // ★ 新架构：插件内 AI 会话（nlp_worker 角色 + LLM）
        private KzNlpWorkerClient _aiWorker;
        private KzAISessionManager _aiSession;
        private List<KzMCPClient> _mcpClients = new List<KzMCPClient>();

        // 颜色常量（聊天气泡用）
        private static readonly Media.SolidColorBrush
            CUser = new Media.SolidColorBrush(Media.Color.FromRgb(0x3A, 0x3A, 0x3A)),
            CAi = new Media.SolidColorBrush(Media.Color.FromRgb(0x2A, 0x2A, 0x2A)),
            CSys = new Media.SolidColorBrush(Media.Color.FromRgb(0x1E, 0x3A, 0x5F)),
            CThink = new Media.SolidColorBrush(Media.Color.FromRgb(0x33, 0x33, 0x33)),
            CError = new Media.SolidColorBrush(Media.Color.FromRgb(0x5C, 0x1A, 0x1A)),
            W = Media.Brushes.White,
            G = new Media.SolidColorBrush(Media.Color.FromRgb(0xCC, 0xCC, 0xCC));

        public KzMainWindow(KanziStudio studio)
        {
            InitializeComponent();

            _studio = studio;
            _bridge = new KzMCPReflectionBridge(studio);
            _mcpClient = new KzMCPServerClient(_bridge);

            _mcpClient.ConnectionChanged += OnMCPConnectionChanged;
            _mcpClient.LogReceived += OnMCPLog;

            // 从 Kanzi 用户偏好恢复上次的地址(无存量值则用 XAML 默认值)
            LoadSavedUrls();

            // 工程信息
            try
            {
                _bridge.Refresh();
                MCPLog("工程: " + _bridge.GetProjectName());
            }
            catch { }

            MCPLog("AI MCP 助手已加载");
        }

        #region MCP Server 连接

        private void OnMCPConnectionChanged(bool connected)
        {
            Dispatcher.Invoke(() =>
            {
                MCPLog($"MCP Server {(connected ? "已连接" : "已断开")}");
                if (connected)
                {
                    // 连接成功时覆盖式保存当前地址
                    KzSettings.Set(_studio, KzSettings.KeyMcpUrl, UrlBox.Text.Trim());
                    RefreshProjectInfo();
                }
                UpdateConnState();
            });
        }

        /// <summary>插件窗口构造时, 用用户偏好里存过的地址覆盖 XAML 默认值。</summary>
        private void LoadSavedUrls()
        {
            try
            {
                UrlBox.Text = KzSettings.Get(_studio, KzSettings.KeyMcpUrl, KzSettings.DefaultMcpUrl);
            }
            catch { }
        }

        private void OnMCPLog(string msg)
        {
            Dispatcher.Invoke(() => MCPLog(msg));
        }

        private void MCPLog(string msg)
        {
            MCPLogBox.AppendText($"[{DateTime.Now:HH:mm:ss}] {msg}\n");
            MCPLogBox.ScrollToEnd();
        }

        private void RefreshProjectInfo()
        {
            try
            {
                _bridge.Refresh();
                MCPLog("工程: " + _bridge.GetProjectName());
            }
            catch { }
        }

        /// <summary>统一连接：先连 MCP Server（外部 AI 工具入口），再连聊天（内置 LLM 收飞书消息）。</summary>
        private async void ConnectAll_Click(object sender, RoutedEventArgs e)
        {
            string url = UrlBox.Text.Trim();
            if (string.IsNullOrEmpty(url)) return;
            ConnectBtn.IsEnabled = false;
            MCPLog($"正在连接 MCP Server: {url}");
            await _mcpClient.ConnectAsync(url);
            // ConnectAsync 是异步启动（后台连接），需等待真正连上（最多 10s）
            for (int i = 0; i < 100 && !_mcpClient.IsConnected; i++)
                await Task.Delay(100);
            if (!_mcpClient.IsConnected)
            {
                AddErrMsg("MCP Server 连接超时（10s），聊天未连接");
                UpdateConnState();
                return;
            }
            await ConnectChatCore(url);
        }

        private async void DisconnectAll_Click(object sender, RoutedEventArgs e)
        {
            await _mcpClient.DisconnectAsync();
            await DisconnectChatCore();
            UpdateConnState();
        }

        private void UpdateConnState()
        {
            bool conn = _mcpClient.IsConnected;
            ConnectBtn.IsEnabled = !conn;
            DisconnectBtn.IsEnabled = conn;
            UrlBox.IsEnabled = !conn;
            ConnStatus.Text = conn ? "●" : "○";
            ConnStatus.Foreground = conn ? new Media.SolidColorBrush(Media.Colors.Lime) : new Media.SolidColorBrush(Media.Colors.Gray);
        }

        #endregion

        #region 聊天助手

        private async Task ConnectChatCore(string url)
        {
            if (string.IsNullOrEmpty(url))
            {
                AddSysMsg("请输入中继地址");
                return;
            }
            if (!url.StartsWith("ws://") && !url.StartsWith("wss://"))
            {
                AddSysMsg("地址格式：ws://host:port/用户名");
                return;
            }

            // 解析 host, port, channel
            string remain = url.StartsWith("ws://") ? url.Substring(5) : url.Substring(6);
            string channel = "default";
            int slashIdx = remain.IndexOf('/');
            if (slashIdx >= 0)
            {
                channel = remain.Substring(slashIdx + 1);
                remain = remain.Substring(0, slashIdx);
            }
            int colonIdx = remain.IndexOf(':');
            string host = remain;
            int port = 58080;
            if (colonIdx >= 0)
            {
                host = remain.Substring(0, colonIdx);
                int.TryParse(remain.Substring(colonIdx + 1), out port);
            }

            AddSysMsg($"正在连接 {host}:{port}/{channel} ...");

            // ★ 新架构：用 nlp_worker 角色连接（插件内 LLM 会话替代 nlp_worker）
            try
            {
                _aiWorker = new KzNlpWorkerClient(host, port, channel);

                // 配置：工程级优先，回退用户级
                string projectPath = GetProjectPath();
                // 工程路径探测调试（拿不到时输出 Project 类型信息，便于定位）
                if (projectPath == null || projectPath.Contains("default-project"))
                {
                    string dbg = _bridge.DebugProjectTypeInfo();
                    Dispatcher.Invoke(() => { MCPLog("工程路径探测失败，Project 类型信息:"); MCPLog(dbg); });
                }
                // 配置：本地两层兜底 → 远程 relay 配置覆盖（服务端优先）
                var config = KzConfig.Load(projectPath, msg => Dispatcher.Invoke(() => { MCPLog(msg); AddSysMsg(msg); }));
                try
                {
                    // 远程公共配置：从 relay HTTP 端点拉取（只应用公共项：人设；模型/密钥走本地 config.json）
                    var remote = await KzRemoteConfig.FetchAsync(host, 58081,
                        msg => Dispatcher.Invoke(() => { MCPLog(msg); AddSysMsg(msg); }));
                    if (remote != null)
                    {
                        // 公共项全覆盖：人设/MCP/技能/端点；模型/key 保留本地
                        if (!string.IsNullOrEmpty(remote.SystemPrompt)) config.SystemPrompt = remote.SystemPrompt;
                        if (remote.MainSkills.Count > 0) config.MainSkills = remote.MainSkills;
                        if (!string.IsNullOrEmpty(remote.SkillEndpoint)) config.SkillEndpoint = remote.SkillEndpoint;
                        if (!string.IsNullOrEmpty(remote.UserHeader)) config.UserHeader = remote.UserHeader;
                        // 关键：MCP 列表必须来自远程配置（本地不配置 mcp_servers）
                        if (remote.McpServers.Count > 0) config.McpServers = remote.McpServers;
                        AddSysMsg($"✅ 远程公共配置已应用（人设 {(config.SystemPrompt?.Length ?? 0)} 字符，skill {config.MainSkills.Count} 个，MCP {config.McpServers.Count} 个）");
                    }
                    else
                    {
                        AddSysMsg("ℹ️ 远程公共配置不可用，仅使用本地配置");
                    }
                }
                catch (Exception ex)
                {
                    Dispatcher.Invoke(() => MCPLog($"[远程配置] 异常: {ex.Message}"));
                }

                // ── 先创建 AI 会话（空工具集，MCP 聚合完成后 SetTools 注入）──
                _aiSession = new KzAISessionManager(_aiWorker, projectPath, channel, new List<Microsoft.Extensions.AI.AIFunction>());
                _aiSession.LogReceived += msg => Dispatcher.Invoke(() => MCPLog(msg));
                _aiSession.Configure(config);

                // ── 先连 relay（快），MCP 聚合放后面异步并行，不阻塞连接 ──
                _aiWorker.ConnectionChanged += OnChatConnectionChanged;
                // 注意：MessageReceived 不在此重复订阅——KzAISessionManager 构造已订阅
                // OnWorkerMessage 处理 user_message（重复订阅会导致同一消息处理两次、发两条回复）。
                _aiWorker.ErrorOccurred += OnChatError;
                await _aiWorker.ConnectAsync();

                AddSysMsg($"LLM 配置: {config.Provider}/{config.Model}（工程级或用户级 config.json）");
                if (string.IsNullOrEmpty(config.ApiKey))
                {
                    AddSysMsg($"⚠️ 未配置 API Key：请创建 {projectPath}\\kanzi-ai\\config.json");
                    AddSysMsg(KzConfig.Template());
                }

                // ── MCP 聚合（异步并行，不阻塞连接流程；失败端点快速跳过）──
                _ = Task.Run(async () =>
                {
                    try
                    {
                        var tools = new List<Microsoft.Extensions.AI.AIFunction>();
                        var mcpClients = new List<KzMCPClient>();
                        // 运行时替换占位符：<RELAY_HOST> → 实际连接的 relay host（源码保持占位符，公开仓库安全）
                        foreach (var srv in config.McpServers)
                        {
                            if (!string.IsNullOrEmpty(srv.Url) && srv.Url.Contains("<RELAY_HOST>"))
                                srv.Url = srv.Url.Replace("<RELAY_HOST>", host);
                        }
                        // 诊断：打印每个 MCP 实际 URL（替换后），便于定位无效 URI 来源
                        foreach (var srv in config.McpServers)
                        {
                            Dispatcher.Invoke(() => MCPLog($"[MCP] {srv.Name} URL = {srv.Url}"));
                        }
                        // X-Kanzi-User 值 = 连接时输入的通道名（channel）
                        string userHeader = channel;
                        // MCP 配置全部来自远端配置文件（无兜底）：远端没给 mcp_servers 则明确报错
                        if (config.McpServers.Count == 0)
                        {
                            Dispatcher.Invoke(() => AddErrMsg("❌ 远端配置未提供 mcp_servers，无 MCP 工具可用（MCP 配置全部来自远端 config.json）"));
                            return;
                        }
                        // 并行拉所有端点的工具清单
                        var clients = new List<KzMCPClient>();
                        foreach (var server in config.McpServers)
                        {
                            if (!server.Enabled || string.IsNullOrEmpty(server.Url)) continue;
                            clients.Add(new KzMCPClient(server.Name, server.Url, userHeader,
                                msg => Dispatcher.Invoke(() => MCPLog(msg))));
                        }
                        var listTasks = clients.ConvertAll(c => new { c, task = c.ToolsListAsync() });
                        await Task.WhenAll(listTasks.Select(x => x.task));
                        foreach (var item in listTasks)
                        {
                            var infos = item.task.Result;
                            foreach (var ti in infos)
                            {
                                if (string.IsNullOrEmpty(ti.Name)) continue;
                                // 2026-12-31 聚合端点：工具名已是网关加好的统一前缀
                                //   （kz_studio_kz_health 等），插件不再拼 serverName 前缀
                                string toolName = (item.c.Name == "kanzi-all")
                                    ? ti.Name
                                    : item.c.Name + "_" + ti.Name;
                                tools.Add(new McpAIFunction(item.c, ti.Name,
                                    toolName, ti.Description));
                            }
                            mcpClients.Add(item.c);
                            Dispatcher.Invoke(() => AddSysMsg($"✅ MCP {item.c.Name}: {infos.Count} 个工具"));
                        }
                        // 上下文工具（记忆/历史，非 MCP）：与 MCP 工具合并
                        var memory = new KzMemoryStore(projectPath, channel);
                        var contextTools = new KzToolRegistry(_bridge, memory).BuildTools();
                        tools.AddRange(contextTools);

                        // ── 视觉分析工具（2026-12-30）：图片路径/data URL/URL → LLM 判断 ──
                        // 实现走 KzAISessionManager（内部有 KzLLMSession + 模型配置）。
                        // ⚠ 参数名必须用 image/question：AIFunctionFactory 从委托参数推断，
                        //   lambda 参数名(img/q)会变成工具 schema 参数名，LLM 按 image 传参报不支持。
                        //   改用真实方法 AnalyzeImageTool，参数名即 image/question。
                        var visionTool = new AnalyzeImageTool(_aiSession);
                        tools.Add(Microsoft.Extensions.AI.AIFunctionFactory.Create(
                            visionTool.GetType().GetMethod(nameof(AnalyzeImageTool.Invoke)),
                            visionTool,
                            "kz_analyze_image",
                            "视觉分析：把图片发给 LLM 判断。参数 image 支持：本地文件路径（如 C:\\shot.png）、" +
                            "data:image/png;base64,...（kz_capture_screen 返回格式）、http(s) URL（飞书图片）。" +
                            "参数 question 可选，分析指令（默认：描述内容并判断是否符合要求）。" +
                            "返回模型的视觉判断文本。前提：当前模型支持视觉输入（不支持会提示）。"));

                        Dispatcher.Invoke(() => AddSysMsg($"📚 共接入 {mcpClients.Count} 个 MCP，{tools.Count} 个工具"));
                        _mcpClients = mcpClients;

                        // 注入工具到 LLM 会话（配置已完成）
                        Dispatcher.Invoke(() => _aiSession?.SetTools(tools));

                        // ── 技能加载：按 agent.main_skills 从 kanzi-skill-mcp 拉取 skill 全文注入会话 ──
                        // 2026-12-31 聚合端点：技能走 kz_skill_get_skill（网关前缀路由到 skill 端点）
                        if (config.MainSkills.Count > 0)
                        {
                            // 优先聚合端点（工具名 kz_skill_get_skill），否则旧 kanzi-skill-mcp 端点
                            var skillClient = mcpClients.Find(c => c.Name == "kanzi-all");
                            string skillCallName = "kz_skill_get_skill";
                            if (skillClient == null)
                            {
                                skillClient = mcpClients.Find(c => c.Name == "kanzi-skill-mcp");
                                skillCallName = "get_skill";
                            }
                            if (skillClient == null)
                            {
                                Dispatcher.Invoke(() => AddSysMsg($"⚠️ main_skills 配置了 {config.MainSkills.Count} 个，但 mcp_servers 无 kanzi-all/kanzi-skill-mcp，技能未加载"));
                            }
                            else
                            {
                                var skillSb = new StringBuilder();
                                foreach (var skillName in config.MainSkills)
                                {
                                    var resp = await skillClient.CallAsync(skillCallName,
                                        new Dictionary<string, object> { ["name"] = skillName });
                                    var content = ExtractSkillContent(resp);
                                    if (!string.IsNullOrEmpty(content))
                                    {
                                        skillSb.AppendLine($"===== 技能：{skillName} =====");
                                        skillSb.AppendLine(content);
                                        skillSb.AppendLine();
                                        Dispatcher.Invoke(() => AddSysMsg($"📚 skill {skillName}: {content.Length} 字符"));
                                    }
                                    else
                                    {
                                        Dispatcher.Invoke(() => AddSysMsg($"⚠️ skill {skillName} 拉取失败: {resp}"));
                                    }
                                }
                                if (skillSb.Length > 0)
                                    Dispatcher.Invoke(() => _aiSession?.SetSkillContext(skillSb.ToString()));
                            }
                        }
                    }
                    catch (Exception ex)
                    {
                        Dispatcher.Invoke(() => MCPLog($"[MCP] 聚合异常: {ex.Message}"));
                    }
                });


                AddSysMsg($"LLM 配置: {config.Provider}/{config.Model}（工程级或用户级 config.json）");
                if (string.IsNullOrEmpty(config.ApiKey))
                {
                    AddSysMsg($"⚠️ 未配置 API Key：请创建 {projectPath}\\kanzi-ai\\config.json");
                    AddSysMsg(KzConfig.Template());
                }
            }
            catch (Exception ex)
            {
                AddErrMsg($"AI 会话初始化失败: {ex.Message}");
                UpdateConnState();
            }
        }

        private async Task DisconnectChatCore()
        {
            if (_wsClient != null)
                await _wsClient.DisconnectAsync();
        }

        private void OnChatConnectionChanged(bool connected)
        {
            Dispatcher.Invoke(() =>
            {
                _chatConnected = connected;
                SendButton.IsEnabled = connected;
                StopButton.IsEnabled = connected;
                InputBox.IsEnabled = connected;
                AddSysMsg(connected ? "已连接" : "已断开");
                if (connected)
                {
                    // 连接成功时覆盖式保存当前地址
                    KzSettings.Set(_studio, KzSettings.KeyChatUrl, UrlBox.Text.Trim());
                }
                UpdateConnState();
            });
        }

        private void OnChatMessage(string raw)
        {
            Dispatcher.Invoke(() =>
            {
                try
                {
                    var msg = ParseJson(raw);
                    string type = GetStr(msg, "type");
                    string text = GetStr(msg, "text");

                    switch (type)
                    {
                        case "connected":
                            if (!GetBool(msg, "server_online"))
                                AddSysMsg("提示：当前通道没有 Kanzi MCP Server 在线");
                            break;
                        case "thinking":
                            AddThinkMsg(text);
                            break;
                        case "claude_output":
                            AddAiMsg(text);
                            break;
                        case "error":
                            AddErrMsg(text);
                            break;
                        case "server_disconnected":
                            AddSysMsg($"MCP 连接断开: {text}");
                            break;
                        default:
                            AddAiMsg(text);
                            break;
                    }
                }
                catch
                {
                    AddErrMsg($"消息解析失败:\n{raw}");
                }
            });
        }

        private void OnChatError(string err)
        {
            Dispatcher.Invoke(() => AddErrMsg(err));
        }

        private void InputBox_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Enter) { SendChat(); e.Handled = true; }
        }

        private void SendButton_Click(object sender, RoutedEventArgs e) => SendChat();

        /// <summary>停止按钮：请求取消当前工具循环（毫秒级，不阻塞）。
        /// 注：Kanzi 反射操作占用 UI 线程期间按钮可能不响应，属预期（老隋确认可接受）。</summary>
        private void StopButton_Click(object sender, RoutedEventArgs e)
        {
            _aiSession?.StopCurrentTask();
            AddSysMsg("🛑 已请求停止当前任务");
        }

        private async void SendChat()
        {
            string text = InputBox.Text.Trim();
            if (string.IsNullOrEmpty(text) || !_chatConnected) return;
            InputBox.Clear();
            AddUserMsg(text);
            try
            {
                // ★ 新架构：直接走插件内 LLM 会话（自动工具循环）
                if (_aiSession != null)
                {
                    await _aiWorker.SendThinkingAsync("🤔 思考中...");
                    string reply = await _aiSession.AskLocalAsync(text);
                    AddAiMsg(reply);
                }
                else
                {
                    await _wsClient.SendMessageAsync(text);
                }
            }
            catch (Exception ex) { AddErrMsg($"发送失败: {ex.Message}"); }
        }

        /// <summary>从 get_skill 返回文本提取 SKILL.md 内容（text 是 JSON 字符串，取 content 字段）。</summary>
        private static string ExtractSkillContent(string resp)
        {
            try
            {
                var dict = ParseJson(resp);
                return GetStr(dict, "content");
            }
            catch
            {
                return "";
            }
        }

        /// <summary>获取当前工程目录（Kanzi ActiveProject 的工程文件所在目录）</summary>
        /// <summary>
        /// 获取当前工程目录（Kanzi ActiveProject 的工程文件所在目录）。
        /// 安全规则：绝不允许返回 Studio 安装目录（会污染安装环境）。
        /// 兜底顺序：真实工程目录 → 用户配置文件目录 → 拒绝安装目录。
        /// </summary>
        private string GetProjectPath()
        {
            try
            {
                _bridge.Refresh();
                // 直接调 GetProjectFilePath（内部用 _project 字段，不依赖 @project 注册）
                // 返回的是目录路径（或 null）
                var p = _bridge.GetProjectFilePath(msg => Dispatcher.Invoke(() => MCPLog(msg)));
                if (!string.IsNullOrEmpty(p))
                {
                    var di = new System.IO.DirectoryInfo(p);
                    if (di.Exists && !IsStudioInstallDir(p))
                        return di.FullName;
                }
            }
            catch { }

            // 方案2：当前工作目录（仅当它不是 Studio 安装目录时使用）
            try
            {
                string cwd = System.IO.Directory.GetCurrentDirectory();
                if (!IsStudioInstallDir(cwd))
                    return cwd;
            }
            catch { }

            // 方案3：用户配置文件目录（%USERPROFILE%\kanzi-ai\default-project\）——绝对安全
            string userDir = System.IO.Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                "kanzi-ai", "default-project");
            return userDir;
        }

        /// <summary>判断路径是否是 Kanzi Studio 安装目录（严禁在其下创建文件）</summary>
        private static bool IsStudioInstallDir(string path)
        {
            if (string.IsNullOrEmpty(path)) return false;
            string p = path.ToLowerInvariant();
            // 安装目录特征：\Studio\Bin\ 或含 \Kanzi <版本>\（如 Kanzi 3_9_8_216 / Kanzi 4_1_2_68）
            return p.Contains("\\studio\\bin") ||
                   p.Contains("\\kanzi ") ||
                   p.Contains("\\kanzi 3_") ||
                   p.Contains("\\kanzi 4_") ||
                   p.Contains("rightware");
        }

        #endregion

        #region 消息渲染

        private void AddUserMsg(string text) => AddBubble(CUser, "👤", text, W);
        private void AddAiMsg(string text) => AddBubble(CAi, "🤖", text, W);
        private void AddThinkMsg(string text) => AddBubble(CThink, "⏳", text, G);
        private void AddErrMsg(string text) => AddBubble(CError, "❌", text, new Media.SolidColorBrush(Media.Color.FromRgb(0xFF, 0x99, 0x99)));
        private void AddSysMsg(string text) => AddBubble(CSys, "ℹ️", text, new Media.SolidColorBrush(Media.Color.FromRgb(0xBB, 0xBB, 0xFF)));

        private void AddBubble(Media.SolidColorBrush bg, string prefix, string text, Media.Brush fg)
        {
            var border = new Border
            {
                Background = bg,
                CornerRadius = new CornerRadius(5),
                Margin = new Thickness(0, 2, 0, 2),
                BorderThickness = new Thickness(0)
            };
            var tb = new TextBox
            {
                Text = $"{prefix} {text}",
                TextWrapping = TextWrapping.Wrap,
                FontSize = 13,
                Foreground = fg,
                Background = Media.Brushes.Transparent,
                BorderThickness = new Thickness(0),
                IsReadOnly = true,
                IsTabStop = false,
                Margin = new Thickness(8, 5, 8, 5),
                MinHeight = 20
            };
            border.Child = tb;
            MessagePanel.Children.Add(border);
            MessageScroller.ScrollToBottom();
        }

        #endregion

        #region 清空日志

        private void ClearLog_Click(object sender, RoutedEventArgs e)
        {
            MCPLogBox.Clear();
            MCPLog("日志已清空");
        }

        #endregion

        #region 简易 JSON 解析

        private static Dictionary<string, object> ParseJson(string json)
        {
            var r = new Dictionary<string, object>();
            json = json.Trim();
            if (!json.StartsWith("{") || !json.EndsWith("}")) return r;
            json = json.Substring(1, json.Length - 2);
            int i = 0;
            while (i < json.Length)
            {
                while (i < json.Length && char.IsWhiteSpace(json[i])) i++;
                if (i >= json.Length || json[i] != '"') break;
                int ks = i + 1;
                i = FindJsonStringEnd(json, ks); if (i < 0) break;
                string k = Unescape(json.Substring(ks, i - ks)); i++;
                while (i < json.Length && json[i] != ':') i++; i++;
                while (i < json.Length && char.IsWhiteSpace(json[i])) i++;
                if (i >= json.Length) break;
                object v = null;
                if (json[i] == '"')
                {
                    int vs = i + 1; i = FindJsonStringEnd(json, vs); if (i < 0) break;
                    v = Unescape(json.Substring(vs, i - vs)); i++;
                }
                else if (json[i] == '{' || json[i] == '[')
                {
                    int d = 1, ns = i; i++;
                    while (i < json.Length && d > 0)
                    {
                        if (json[i] == '{' || json[i] == '[') d++;
                        else if (json[i] == '}' || json[i] == ']') d--;
                        i++;
                    }
                    v = json.Substring(ns, i - ns);
                }
                else
                {
                    int vs = i;
                    while (i < json.Length && json[i] != ',' && json[i] != '}' && !char.IsWhiteSpace(json[i])) i++;
                    string seg = json.Substring(vs, i - vs);
                    if (seg == "true") v = true;
                    else if (seg == "false") v = false;
                    else if (seg == "null") v = null;
                    else v = seg;
                }
                r[k] = v;
                while (i < json.Length && (char.IsWhiteSpace(json[i]) || json[i] == ',')) i++;
            }
            return r;
        }

        private static string GetStr(Dictionary<string, object> d, string k) =>
            d.TryGetValue(k, out var v) ? v?.ToString() ?? "" : "";

        // ★ 转义感知的 JSON 字符串结束引号查找:
        //   从 start(开引号之后的索引) 开始跳过 \x 转义序列,
        //   返回真正的结束引号索引。绝不把 \" 里的引号误当字符串结束。
        //   (修复: 手写 IndexOf('"') 会在含 \" 的长回答处截断 text,
        //    导致显示不全、末尾停在反斜杠 \ 上。)
        private static int FindJsonStringEnd(string json, int start)
        {
            int i = start;
            while (i < json.Length)
            {
                if (json[i] == '\\') { i += 2; continue; } // 跳过转义序列 \x
                if (json[i] == '"') return i;               // 真正的结束引号
                i++;
            }
            return -1;
        }

        private static bool GetBool(Dictionary<string, object> d, string k) =>
            d.TryGetValue(k, out var v) && v is true;

        private static string Unescape(string s)
        {
            if (string.IsNullOrEmpty(s) || !s.Contains("\\")) return s;
            var sb = new StringBuilder(s.Length);
            for (int i = 0; i < s.Length; i++)
            {
                if (s[i] == '\\' && i + 1 < s.Length)
                {
                    var n = s[i + 1];
                    if (n == '"') sb.Append('"');
                    else if (n == '\\') sb.Append('\\');
                    else if (n == 'n') sb.Append('\n');
                    else if (n == 'r') sb.Append('\r');
                    else if (n == 't') sb.Append('\t');
                    else sb.Append(n);
                    i++; continue;
                }
                sb.Append(s[i]);
            }
            return sb.ToString();
        }

        #endregion

        public void Dispose()
        {
            _wsClient?.Dispose();
            _mcpClient?.Dispose();
        }
    }

    /// <summary>
    /// 视觉分析工具实现（2026-12-30）。
    /// 用真实方法而非 lambda：AIFunctionFactory 从方法参数名生成工具 schema，
    /// 参数名必须为 image/question，LLM 才能正确传参。
    /// </summary>
    public class AnalyzeImageTool
    {
        private readonly KzAISessionManager _aiSession;

        public AnalyzeImageTool(KzAISessionManager aiSession)
        {
            _aiSession = aiSession;
        }

        /// <summary>把图片发给 LLM 判断，返回视觉分析文本。</summary>
        public string Invoke(string image, string question = null)
        {
            if (_aiSession == null) return "❌ AI 会话未就绪";
            return _aiSession.AnalyzeImageAsync(image, question).GetAwaiter().GetResult();
        }
    }
}
