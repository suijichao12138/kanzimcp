using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 配置加载（两层）：
    ///   ① 用户级默认：%USERPROFILE%\kanzi-ai\config.json
    ///   ② 工程级：   <工程目录>\kanzi-ai\config.json（优先）
    /// 内容极少：apikey / provider / model / endpoint（其他重配置在服务端，阶段D扩展）
    /// </summary>
    public class KzConfig
    {
        public string Provider { get; set; } = "deepseek";
        public string Model { get; set; } = "deepseek-chat";
        public string ApiKey { get; set; } = "";
        public string Endpoint { get; set; } = "";   // 空 = provider 默认
        public string SystemPrompt { get; set; } = "";   // 人设（远程配置 agent.system_prompt）
        public List<string> MainSkills { get; set; } = new List<string>();  // 启动注入的 skill 列表（agent.main_skills）
        public string UserHeader { get; set; } = "";          // X-Kanzi-User 值（mcp.username_header）
        public string SkillEndpoint { get; set; } = "";       // kanzi_skill_mcp 端点（mcp.kanzi_skill）
        public List<McpServerConfig> McpServers { get; set; } = new List<McpServerConfig>();  // 动态 MCP server 列表（mcp_servers 数组）
        public string RemoteMcp { get; set; } = "";           // 远程公共配置 mcp 段（原始 JSON，预留）
        public string RemoteSkills { get; set; } = "";        // 远程公共配置 skills 段（原始 JSON，预留）
        public string RemotePermissions { get; set; } = "";   // 远程公共配置 permissions 段（原始 JSON，预留）
        public string RemoteTools { get; set; } = "";         // 远程公共配置 tools 段（原始 JSON，预留）

        /// <summary>加载配置：工程级优先，缺失字段回退用户级，再回退默认</summary>
        public static KzConfig Load(string projectPath, Action<string> log = null)
        {
            var cfg = new KzConfig();

            // ① 用户级
            string userCfgPath = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                "kanzi-ai", "config.json");
            TryMerge(cfg, userCfgPath, "用户级", log);

            // ② 工程级（优先覆盖）
            string projectCfgPath = Path.Combine(projectPath, "kanzi-ai", "config.json");
            TryMerge(cfg, projectCfgPath, "工程级", log);

            return cfg;
        }

        private static void TryMerge(KzConfig cfg, string path, string level, Action<string> log)
        {
            try
            {
                if (!File.Exists(path))
                {
                    log?.Invoke("   [" + level + "] 未找到配置文件: " + path);
                    return;
                }
                log?.Invoke("   [" + level + "] 读取配置文件: " + path);
                var text = File.ReadAllText(path);
                log?.Invoke("   [" + level + "] 内容长度: " + text.Length + " 字符");

                // 用 JsonDocument 手动解析：兼容大小写/常见拼写（apikey/apiKey/APIKey/api_key）
                using var doc = JsonDocument.Parse(text);
                var root = doc.RootElement;
                var names = new List<string>();
                foreach (var prop in root.EnumerateObject())
                    names.Add(prop.Name);
                log?.Invoke("   [" + level + "] JSON 字段: " + string.Join(", ", names));

                var parsed = new KzConfig();
                parsed.Provider = GetStr(root, "provider") ?? parsed.Provider;
                parsed.Model = GetStr(root, "model") ?? parsed.Model;
                parsed.Endpoint = GetStr(root, "endpoint") ?? parsed.Endpoint;
                parsed.ApiKey = GetStr(root, "apikey", "apiKey", "APIKey", "api_key", "ApiKey", "key") ?? parsed.ApiKey;
                // main_skills：本地 config.json 也可配置（数组）；远程配置优先，本地兜底
                if (root.TryGetProperty("main_skills", out var ms) && ms.ValueKind == JsonValueKind.Array)
                {
                    var list = new List<string>();
                    foreach (var item in ms.EnumerateArray())
                    {
                        var s = item.GetString();
                        if (!string.IsNullOrEmpty(s)) list.Add(s);
                    }
                    if (list.Count > 0) parsed.MainSkills = list;
                }



                cfg.Merge(parsed);
                string apiKeyState = string.IsNullOrEmpty(cfg.ApiKey) ? "(空)" : "(已设置 " + cfg.ApiKey.Length + " 字符)";
                log?.Invoke("   [" + level + "] 解析成功: provider=" + cfg.Provider + ", model=" + cfg.Model + ", endpoint=" + (cfg.Endpoint ?? "") + ", apikey=" + apiKeyState + ", main_skills=" + cfg.MainSkills.Count);
            }
            catch (Exception ex)
            {
                log?.Invoke("   ❌ [" + level + "] 解析失败: " + ex.Message);
            }
        }

        /// <summary>从 JSON 元素按候选名取字符串值（大小写不敏感）</summary>
        private static string GetStr(JsonElement root, params string[] names)
        {
            foreach (var n in names)
            {
                foreach (var prop in root.EnumerateObject())
                {
                    if (string.Equals(prop.Name, n, StringComparison.OrdinalIgnoreCase))
                    {
                        return prop.Value.GetString() ?? "";
                    }
                }
            }
            return null;
        }

        /// <summary>合并另一份配置（非空字段覆盖）</summary>
        private void Merge(KzConfig other)
        {
            if (other == null) return;
            if (!string.IsNullOrEmpty(other.Provider)) Provider = other.Provider;
            if (!string.IsNullOrEmpty(other.Model)) Model = other.Model;
            if (!string.IsNullOrEmpty(other.ApiKey)) ApiKey = other.ApiKey;
            if (!string.IsNullOrEmpty(other.Endpoint)) Endpoint = other.Endpoint;
        }

        /// <summary>生成配置模板（用户/工程目录都没有时提示）</summary>
        public static string Template()
        {
            return JsonSerializer.Serialize(new KzConfig
            {
                Provider = "deepseek",
                Model = "deepseek-chat",
                ApiKey = "",
                Endpoint = ""
            }, new JsonSerializerOptions { WriteIndented = true });
        }
    }
}

    /// <summary>MCP server 配置项（公共配置 mcp_servers 数组元素）。</summary>
    public class McpServerConfig
    {
        public string Name { get; set; } = "";
        public string Url { get; set; } = "";
        public bool Enabled { get; set; } = true;
    }
