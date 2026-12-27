using System;
using System.IO;
using System.Net.Http;
using System.Text.Json;
using System.Threading.Tasks;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 服务端配置拉取（阶段D完整版）：插件从 relay 的 HTTP 配置端点拉取配置。
    ///   GET http://<relay_host>:<config_port>/config/<通道名>
    /// 设计（需求文档第三章 + 2026-12-25 老隋定稿）：
    ///   - relay 侧：config.json（全局）或 config/<通道名>.json（通道级），端口默认 58081
    ///   - 插件侧：启动连接时拉取 → 解析 → 应用；拉取失败/超时 → 本地缓存兜底
    ///   - 本地缓存：%USERPROFILE%\kanzi-ai\config.json 已有（用户级）+ 工程级
    /// </summary>
    public class KzRemoteConfig
    {
        /// <summary>从 relay 拉取公共配置（异步，不阻塞 UI 线程）；失败返回 null（调用方走本地兜底）。</summary>
        public static async Task<KzConfig> FetchAsync(string relayHost, int configPort, Action<string> log = null)
        {
            try
            {
                var url = $"http://{relayHost}:{configPort}/config";
                log?.Invoke($"[远程配置] 拉取: {url}");
                using var client = new HttpClient();
                client.Timeout = TimeSpan.FromSeconds(10);
                var resp = await client.GetAsync(url).ConfigureAwait(false);
                if (!resp.IsSuccessStatusCode)
                {
                    log?.Invoke($"[远程配置] HTTP {(int)resp.StatusCode}，回退本地配置");
                    return null;
                }
                var json = await resp.Content.ReadAsStringAsync().ConfigureAwait(false);
                log?.Invoke($"[远程配置] 收到 {json.Length} 字符");
                return Parse(json, log);
            }
            catch (Exception ex)
            {
                log?.Invoke($"[远程配置] 拉取失败: {ex.Message}，回退本地配置");
                return null;
            }
        }

        /// <summary>把 relay 配置 JSON 解析成插件 KzConfig（兼容字段缺失）。</summary>
        public static KzConfig Parse(string json, Action<string> log = null)
        {
            try
            {
                using var doc = JsonDocument.Parse(json);
                var root = doc.RootElement;
                var cfg = new KzConfig();

                if (root.TryGetProperty("agent", out var agent))
                {
                    cfg.SystemPrompt = GetStr(agent, "system_prompt") ?? "";
                    if (!string.IsNullOrEmpty(cfg.SystemPrompt))
                        log?.Invoke($"[远程配置] 人设已加载 ({cfg.SystemPrompt.Length} 字符)");
                    // main_skills：启动注入的 skill 列表
                    if (agent.TryGetProperty("main_skills", out var ms) && ms.ValueKind == JsonValueKind.Array)
                    {
                        foreach (var item in ms.EnumerateArray())
                        {
                            var s = item.GetString();
                            if (!string.IsNullOrEmpty(s)) cfg.MainSkills.Add(s);
                        }
                        log?.Invoke($"[远程配置] main_skills: {string.Join(", ", cfg.MainSkills)}");
                    }
                }

                // ===== 公共配置：模型/密钥不碰（留本地 config.json），MCP/人设/skill 团队共享 =====
                // mcp_servers：动态 MCP 列表（数组），插件遍历接入
                if (root.TryGetProperty("mcp_servers", out var servers) && servers.ValueKind == JsonValueKind.Array)
                {
                    foreach (var s in servers.EnumerateArray())
                    {
                        var item = new McpServerConfig
                        {
                            Name = GetStr(s, "name") ?? "",
                            Url = GetStr(s, "url") ?? "",
                            Enabled = !s.TryGetProperty("enabled", out var en) || en.GetBoolean()
                        };
                        if (!string.IsNullOrEmpty(item.Name) && !string.IsNullOrEmpty(item.Url))
                            cfg.McpServers.Add(item);
                    }
                    log?.Invoke($"[远程配置] mcp_servers: {cfg.McpServers.Count} 个 ({string.Join(", ", cfg.McpServers.ConvertAll(m => m.Name))})");
                }
                // 兼容旧结构：mcp.kanzi_skill → 并入 McpServers
                if (cfg.McpServers.Count == 0 && root.TryGetProperty("mcp", out var mcp))
                {
                    cfg.UserHeader = GetStr(mcp, "username_header") ?? "";
                    var skillUrl = GetStr(mcp, "kanzi_skill") ?? GetStr(mcp, "kanzi_skill_mcp") ?? "";
                    if (!string.IsNullOrEmpty(skillUrl))
                        cfg.McpServers.Add(new McpServerConfig { Name = "kanzi-skill-mcp", Url = skillUrl, Enabled = true });
                    if (!string.IsNullOrEmpty(cfg.UserHeader))
                        log?.Invoke($"[远程配置] 兼容旧 mcp 段（username_header 保留）");
                }
                if (root.TryGetProperty("skills", out var skills))
                    cfg.RemoteSkills = skills.GetRawText();
                if (root.TryGetProperty("permissions", out var perms))
                    cfg.RemotePermissions = perms.GetRawText();
                if (root.TryGetProperty("tools", out var tools))
                    cfg.RemoteTools = tools.GetRawText();
                return cfg;
            }
            catch (Exception ex)
            {
                log?.Invoke($"[远程配置] 解析失败: {ex.Message}");
                return null;
            }
        }

        private static string GetStr(JsonElement el, string name)
        {
            foreach (var prop in el.EnumerateObject())
            {
                if (string.Equals(prop.Name, name, StringComparison.OrdinalIgnoreCase))
                    return prop.Value.GetString() ?? "";
            }
            return null;
        }
    }
}
