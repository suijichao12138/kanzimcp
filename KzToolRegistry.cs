using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Microsoft.Extensions.AI;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 插件内工具注册表——把 Studio 操作封装成 AIFunction 供 LLM 调用
    /// 
    /// 工具 = 直接调 KzMCPReflectionBridge（插件就在 Studio 内，无需 relay/网关中转）
    /// 阶段B：先提供最常用的几个工具（版本探测/节点操作/属性操作），后续按需扩展
    /// </summary>
    public class KzToolRegistry
    {
        private readonly KzMCPReflectionBridge _bridge;
        private readonly KzMemoryStore _memory;

        public KzToolRegistry(KzMCPReflectionBridge bridge, KzMemoryStore memory)
        {
            _bridge = bridge;
            _memory = memory;
        }

        /// <summary>构建 LLM 可用的工具集</summary>
        public List<AIFunction> BuildTools()
        {
            var tools = new List<AIFunction>
            {
                // 上下文相关工具（唯一非 MCP 的工具；Kanzi 操作全走 MCP 动态接入）
                AIFunctionFactory.Create(new Func<string, string>(GetContext), "kz_get_context",
                    "获取当前工程的关键记忆（决策/踩坑/状态，所有协作者的）。参数 topic 可选，按主题过滤"),
                AIFunctionFactory.Create(new Func<string, string>(SearchMemory), "kz_search_memory",
                    "按关键词检索工程记忆（决策/踩坑/近期会话）"),
                AIFunctionFactory.Create(new Func<string, string>(ReadHistory), "kz_read_history",
                    "读取全量历史记录（参数：日期如 2026-12-25 或主题）"),
            };
            return tools;
        }

        // ── 记忆工具实现 ──

        public string GetContext(string topic = null)
        {
            try
            {
                var memory = _memory.GetAllMemory(string.IsNullOrEmpty(topic) ? null : topic);
                var recent = _memory.GetRecent(10);
                return $"【工程记忆】\n{memory}\n\n【近期会话】\n{recent}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string SearchMemory(string keyword)
        {
            try
            {
                var all = _memory.GetAllMemory(keyword);
                var recent = _memory.GetRecent(30);
                var hit = $"{all}\n{recent}"
                    .Split('\n').Where(l => l.IndexOf(keyword, StringComparison.OrdinalIgnoreCase) >= 0);
                var result = string.Join("\n", hit);
                return string.IsNullOrWhiteSpace(result)
                    ? $"未找到包含「{keyword}」的记忆"
                    : $"检索「{keyword}」命中:\n{result}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string ReadHistory(string dateOrTopic = null)
        {
            try
            {
                return _memory.ReadHistory(dateOrTopic);
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        // ── 工具实现 ──

        public string GetProjectInfo()
        {
            try
            {
                _bridge.Refresh();
                var name = _bridge.GetProjectName();
                return $"✅ 工程: {name}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string ListNodes(string nodePath = "/", int depth = 1)
        {
            try
            {
                var obj = _bridge.ResolveObject(nodePath);
                if (obj == null) return $"❌ 节点不存在: {nodePath}";
                var result = _bridge.InvokeRaw(nodePath, "get_Children", new object[0]);
                if (result == null) return $"节点 {nodePath} 无子节点";

                // 枚举 IEnumerable（LINQ 迭代器）→ 逐个取 Name，不能直接 ToString
                var names = new List<string>();
                if (result is System.Collections.IEnumerable enumerable)
                {
                    foreach (var child in enumerable)
                    {
                        try
                        {
                            var nameProp = child.GetType().GetProperty("Name");
                            var n = nameProp?.GetValue(child)?.ToString() ?? child.ToString();
                            names.Add(n);
                        }
                        catch { names.Add(child?.ToString() ?? "?"); }
                    }
                }
                else
                {
                    names.Add(result.ToString());
                }

                if (names.Count == 0) return $"节点 {nodePath} 无子节点";
                return $"✅ {nodePath} 子节点 ({names.Count}):\n" + string.Join("\n", names);
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string CreateNode(string type, string parent, string name)
        {
            try
            {
                var result = _bridge.InvokeRaw(parent, "CreateProjectItem",
                    new object[] { type, name, null });
                _bridge.Refresh();
                return result != null ? $"✅ 节点已创建: {name}（{type}）" : "❌ 创建失败（返回空）";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string GetProperty(string nodePath, string property)
        {
            try
            {
                var result = _bridge.InvokeRaw(nodePath, "get_" + property, new object[0]);
                return $"✅ {nodePath}.{property} = {result}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string SetProperty(string nodePath, string property, string value)
        {
            try
            {
                _bridge.InvokeRaw(nodePath, "set_" + property, new object[] { value });
                _bridge.Refresh();
                return $"✅ {nodePath}.{property} 已设为 {value}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        public string InvokeRaw(string target, string method, string[] args)
        {
            try
            {
                object[] argArr = args ?? new string[0];
                var result = _bridge.InvokeRaw(target, method, argArr);
                return result != null ? $"✅ {result}" : "✅ 执行完成（无返回值）";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }
    }
}
