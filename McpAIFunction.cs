using System;
using System.Collections.Generic;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Extensions.AI;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 把 MCP 工具包装成 AIFunction（统一工具架构：LLM 工具 = MCP 工具 + 上下文工具）。
    /// 名称带 server 前缀防冲突（如 kanzi-studio-mcp_create_node）。
    /// 执行时转发给对应 KzMCPClient（进程内直调 MCP 端点，不走 relay）。
    /// </summary>
    public class McpAIFunction : AIFunction
    {
        private readonly KzMCPClient _client;
        private readonly string _toolName;
        private readonly JsonElement _schema;

        public McpAIFunction(KzMCPClient client, string toolName, string name, string description, JsonElement? inputSchema = null)
        {
            _client = client;
            _toolName = toolName;
            Name = name;
            Description = description;
            _schema = inputSchema ?? JsonDocument.Parse("{\"type\":\"object\",\"properties\":{}}").RootElement.Clone();
        }

        public override string Name { get; }

        public override string Description { get; }

        public override JsonElement JsonSchema => _schema;

        /// <summary>LLM 调用入口：args 转字典 → MCP tools/call。</summary>
        protected override async ValueTask<object?> InvokeCoreAsync(AIFunctionArguments arguments, CancellationToken cancellationToken = default)
        {
            var dict = new Dictionary<string, object>();
            foreach (var kv in arguments)
                dict[kv.Key] = kv.Value;

            var result = await _client.CallAsync(_toolName, dict);
            return result;
        }
    }
}
