using System;
using System.Collections.Generic;
using System.Net.WebSockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// NLP Worker 客户端——插件替代 nlp_worker 的 relay 连接
    /// 
    /// 角色：nlp_worker（与 nlp_worker.py 相同协议）
    ///   - 收：user_message（飞书消息，经 relay 从 nlp_client 转来）
    ///   - 回：thinking（思考中）/ claude_output（最终回复）
    ///   - relay 把回复转回 nlp_client → 飞书
    /// </summary>
    public class KzNlpWorkerClient : IDisposable
    {
        private ClientWebSocket _ws;
        private CancellationTokenSource _cts;
        private Task _receiveTask;
        private readonly string _relayUrl;
        private readonly string _channelName;
        private bool _running;

        /// <summary>relay 主机名（供桥 HTTP 地址推断：ws://host:58080 → http://host:8081）</summary>
        public string RelayHost { get; private set; }

        /// <summary>通道名（= 桥 bot_name，upload 路由用）</summary>
        public string ChannelName => _channelName;

        public event Action<bool> ConnectionChanged;
        public event Action<string> MessageReceived;   // 收到 user_message 原文
        public event Action<string> ErrorOccurred;

        public bool IsConnected => _ws?.State == WebSocketState.Open;

        public KzNlpWorkerClient(string relayHost, int relayPort, string channelName)
        {
            _relayUrl = $"ws://{relayHost}:{relayPort}/{channelName}";
            _channelName = channelName;
            RelayHost = relayHost;
        }

        public async Task ConnectAsync()
        {
            if (_ws != null)
            {
                try { _ws.Dispose(); } catch { }
            }

            _ws = new ClientWebSocket();
            _ws.Options.KeepAliveInterval = TimeSpan.FromSeconds(30);
            _cts = new CancellationTokenSource();
            _running = true;

            try
            {
                await _ws.ConnectAsync(new Uri(_relayUrl), _cts.Token);

                // 身份：nlp_worker 角色（替代 nlp_worker.py）
                var authMsg = SimpleJson(new Dictionary<string, object>
                {
                    ["role"] = "nlp_worker",
                    ["name"] = _channelName
                });
                var authBytes = Encoding.UTF8.GetBytes(authMsg);
                await _ws.SendAsync(new ArraySegment<byte>(authBytes),
                    WebSocketMessageType.Text, true, _cts.Token);

                ConnectionChanged?.Invoke(true);
                _receiveTask = ReceiveLoopAsync();
            }
            catch (Exception ex)
            {
                ErrorOccurred?.Invoke($"连接失败: {ex.Message}");
                ConnectionChanged?.Invoke(false);
            }
        }

        /// <summary>发送思考中提示（relay → nlp_client → 飞书显示）</summary>
        public async Task SendThinkingAsync(string text)
        {
            await SendAsync(new Dictionary<string, object>
            {
                ["type"] = "thinking",
                ["text"] = text
            });
        }

        /// <summary>发送最终回复（relay → nlp_client → 飞书显示）</summary>
        public async Task SendReplyAsync(string text)
        {
            await SendAsync(new Dictionary<string, object>
            {
                ["type"] = "claude_output",
                ["text"] = text
            });
        }

        private async Task SendAsync(Dictionary<string, object> msg)
        {
            if (_ws?.State != WebSocketState.Open) return;
            var bytes = Encoding.UTF8.GetBytes(SimpleJson(msg));
            await _ws.SendAsync(new ArraySegment<byte>(bytes),
                WebSocketMessageType.Text, true, CancellationToken.None);
        }

        private async Task ReceiveLoopAsync()
        {
            var buffer = new byte[8192];
            var sb = new StringBuilder();
            try
            {
                while (_running && _ws?.State == WebSocketState.Open && !_cts.IsCancellationRequested)
                {
                    var result = await _ws.ReceiveAsync(
                        new ArraySegment<byte>(buffer), _cts.Token);
                    if (result.MessageType == WebSocketMessageType.Close)
                        break;
                    sb.Append(Encoding.UTF8.GetString(buffer, 0, result.Count));
                    if (result.EndOfMessage)
                    {
                        var msg = sb.ToString();
                        sb.Clear();
                        MessageReceived?.Invoke(msg);
                    }
                }
            }
            catch (OperationCanceledException) { }
            catch (WebSocketException ex)
            {
                ErrorOccurred?.Invoke($"连接断开: {ex.Message}");
            }
            catch (Exception ex)
            {
                ErrorOccurred?.Invoke($"接收异常: {ex.Message}");
            }
            finally
            {
                ConnectionChanged?.Invoke(false);
            }
        }

        public async Task DisconnectAsync()
        {
            _running = false;
            _cts?.Cancel();
            var ws = _ws;
            if (ws != null)
            {
                try { await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "", CancellationToken.None); } catch { }
                try { ws.Dispose(); } catch { }
                _ws = null;
            }
        }

        public void Dispose()
        {
            try { DisconnectAsync().Wait(1000); } catch { }
        }

        private static string SimpleJson(Dictionary<string, object> dict)
        {
            var sb = new StringBuilder("{");
            bool first = true;
            foreach (var kv in dict)
            {
                if (!first) sb.Append(",");
                first = false;
                sb.Append($"\"{kv.Key}\":\"{Escape(kv.Value?.ToString() ?? "")}\"");
            }
            sb.Append("}");
            return sb.ToString();
        }

        private static string Escape(string s)
        {
            return s.Replace("\\", "\\\\").Replace("\"", "\\\"")
                .Replace("\r", "\\r").Replace("\n", "\\n");
        }
    }
}
