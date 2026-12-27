using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 动态 MCP Client（统一工具架构核心，2026-12-25 老隋定稿）：
    ///   插件作为 MCP client 连接公共配置 mcp_servers 里的任意端点（JSON-RPC over HTTP）。
    ///   后期新增 MCP 只需在公共配置加一项，插件自动接入——不写死端点。
    ///   - ToolsList()  → tools/list 拉取工具清单（name/description/inputSchema）
    ///   - Call(name, args) → tools/call 执行工具
    ///   - 请求头：X-Kanzi-User = 连接时输入的通道名
    /// </summary>
    public class KzMCPClient : IDisposable
    {
        public string Name { get; }
        public string Url { get; }
        private readonly string _userHeader;
        private readonly Action<string> _log;
        private readonly HttpClient _http;

        public KzMCPClient(string name, string url, string userHeader, Action<string> log = null)
        {
            Name = name;
            Url = url;
            _userHeader = userHeader;
            _log = log;
            _http = new HttpClient();
            // tools/list 用短超时（连接期快速失败，避免卡住连接流程）；工具调用超时另设
            _http.Timeout = TimeSpan.FromSeconds(8);
        }

        /// <summary>拉取工具清单（异步）：返回 [{name, description, inputSchema}]。</summary>
        public async Task<List<McpToolInfo>> ToolsListAsync()
        {
            var result = new List<McpToolInfo>();
            try
            {
                var json = await RpcAsync("tools/list", null);
                using var doc = JsonDocument.Parse(json);
                if (!doc.RootElement.TryGetProperty("result", out var r)) return result;
                if (!r.TryGetProperty("tools", out var tools)) return result;
                foreach (var t in tools.EnumerateArray())
                {
                    var info = new McpToolInfo
                    {
                        Name = t.TryGetProperty("name", out var n) ? n.GetString() : "",
                        Description = t.TryGetProperty("description", out var d) ? d.GetString() : "",
                        InputSchema = t.TryGetProperty("inputSchema", out var s) ? s.GetRawText() : "{}"
                    };
                    result.Add(info);
                }
                _log?.Invoke($"[MCP] {Name}: {result.Count} 个工具");
            }
            catch (Exception ex)
            {
                _log?.Invoke($"[MCP] {Name} tools/list 失败: {ex.Message}");
            }
            return result;
        }

        /// <summary>执行工具（异步）：返回结果文本（content[0].text 或原始 result JSON）。</summary>
        public async Task<string> CallAsync(string toolName, Dictionary<string, object> arguments)
        {
            try
            {
                var argsJson = arguments == null ? "{}" : JsonSerializer.Serialize(arguments);
                var json = await RpcAsync("tools/call", new { name = toolName, arguments = JsonDocument.Parse(argsJson).RootElement });
                using var doc = JsonDocument.Parse(json);
                if (!doc.RootElement.TryGetProperty("result", out var r))
                {
                    // 错误响应
                    if (doc.RootElement.TryGetProperty("error", out var err))
                        return $"❌ MCP 错误: {err.GetRawText()}";
                    return $"❌ 响应无 result: {json}";
                }
                // content[0].text 优先；否则 result 原文
                if (r.TryGetProperty("content", out var content))
                {
                    foreach (var item in content.EnumerateArray())
                    {
                        if (item.TryGetProperty("text", out var text))
                            return text.GetString();
                    }
                }
                return r.GetRawText();
            }
            catch (Exception ex)
            {
                return $"❌ {Name}.{toolName} 调用失败: {ex.Message}";
            }
        }

        /// <summary>JSON-RPC 请求（异步 POST，X-Kanzi-User 头）。</summary>
        private async Task<string> RpcAsync(string method, object @params)
        {
            var payload = new
            {
                jsonrpc = "2.0",
                id = Guid.NewGuid().ToString("N"),
                method,
                @params
            };
            var body = JsonSerializer.Serialize(payload);
            var req = new HttpRequestMessage(HttpMethod.Post, Url);
            req.Content = new StringContent(body, Encoding.UTF8, "application/json");
            if (!string.IsNullOrEmpty(_userHeader))
                req.Headers.Add("X-Kanzi-User", _userHeader);

            var resp = await _http.SendAsync(req);
            if (!resp.IsSuccessStatusCode)
                throw new Exception($"HTTP {(int)resp.StatusCode}");
            return await resp.Content.ReadAsStringAsync();
        }

        public void Dispose() => _http.Dispose();
    }

    /// <summary>MCP 工具信息（tools/list 返回项）。</summary>
    public class McpToolInfo
    {
        public string Name { get; set; }
        public string Description { get; set; }
        public string InputSchema { get; set; }
    }
}
