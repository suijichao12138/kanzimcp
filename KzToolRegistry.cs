using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using Microsoft.Extensions.AI;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 插件内工具注册表——把 Studio 操作封装成 AIFunction 供 LLM 调用
    /// 
    /// 工具 = 直接调 KzMCPReflectionBridge（插件就在 Studio 内，无需 relay/网关中转）
    /// 阶段B：先提供最常用的几个工具（版本探测/节点操作/属性操作），后续按需扩展
    /// 2026-12-29：新增文件工具组（本地文件读写/批量处理/JSON转图片）——插件本地能力，
    ///   供 LLM 按用户给定文件夹批量读取操作文件；截图 JSON(base64) 转图片写盘供飞书上传。
    /// </summary>
    public class KzToolRegistry
    {
        private readonly KzMCPReflectionBridge _bridge;
        private readonly KzMemoryStore _memory;
        private readonly string _baseDir;   // 工程目录 kanzi-ai\files\ 作为默认工作区

        public KzToolRegistry(KzMCPReflectionBridge bridge, KzMemoryStore memory)
        {
            _bridge = bridge;
            _memory = memory;
            _baseDir = Path.Combine(memory.BaseDir, "files");
            try { Directory.CreateDirectory(_baseDir); } catch { }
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

                // ── 文件工具组（2026-12-29）：本地文件读写/批量/JSON转图片 ──
                AIFunctionFactory.Create(new Func<string, bool, string>(ListFiles), "kz_list_files",
                    "列出指定文件夹的内容（文件+大小+修改时间）。参数 dir 文件夹路径，recursive 是否递归子目录（默认 false）"),
                AIFunctionFactory.Create(new Func<string, string>(ReadFile), "kz_read_file",
                    "读取文本文件内容。参数 path 文件绝对路径。超大文件自动截断（默认前 30000 字符）"),
                AIFunctionFactory.Create(new Func<string, string, bool, string>(WriteFile), "kz_write_file",
                    "写入文本文件（自动创建目录）。参数 path 文件绝对路径，content 内容，append 是否追加（默认 false 覆盖）"),
                AIFunctionFactory.Create(new Func<string, string, string>(MaterializeImage), "kz_materialize_image",
                    "从截图返回的 JSON 文本中提取图片（base64 data URL）写盘。参数 json_text 截图返回的原始 JSON，out_dir 输出目录（默认工程 files 目录）。返回图片绝对路径供飞书上传"),
                AIFunctionFactory.Create(new Func<string, string, string>(BatchProcess), "kz_batch_process",
                    "批量处理文件夹：参数 folder 文件夹路径，instructions 需求说明。列出全部可读文件+内容摘要，供 LLM 逐文件批量操作（配合 kz_read_file/kz_write_file 使用）"),
                AIFunctionFactory.Create(new Func<string, string, int, string>(RunCommand), "kz_run_command",
                    "执行任意命令/脚本（cmd/powershell/python 均可，python 处理 excel/word/pdf 等任意文件格式）。参数 command 完整命令行（如 powershell -File xxx.ps1 或 python xxx.py 或 cmd /c xxx），workdir 工作目录（默认空=当前目录），timeout 超时秒数（默认 30，最大 120）。返回 stdout+stderr。注意：只返回文本输出，文件内容用 kz_read_file 读；中文输出若乱码可加 chcp 65001 或用 python 侧 utf-8 重配置"),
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

        // ── 文件工具组实现（2026-12-29）──

        /// <summary>列出目录内容：文件+大小+修改时间；recursive 递归子目录。</summary>
        public string ListFiles(string dir, bool recursive = false)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(dir)) dir = _baseDir;
                if (!Directory.Exists(dir))
                    return $"❌ 目录不存在: {dir}";
                // ⚠ 不用 EnumerationOptions（.NET Core 5+ 才有，插件是 .NET Framework 4.8）
                var opt = recursive ? SearchOption.AllDirectories : SearchOption.TopDirectoryOnly;
                var files = Directory.EnumerateFiles(dir, "*", opt)
                    .Select(f => new FileInfo(f))
                    .OrderBy(f => f.Name)
                    .ToList();
                if (files.Count == 0)
                    return $"📁 {dir} 下无文件（{(recursive ? "含子目录" : "不含子目录")}）";
                var sb = new StringBuilder();
                sb.AppendLine($"📁 {dir} 共 {files.Count} 个文件：");
                int shown = 0;
                foreach (var f in files)
                {
                    if (shown >= 300) { sb.AppendLine($"… 还有 {files.Count - shown} 个未列出"); break; }
                    sb.AppendLine($"  {f.Name}  ({f.Length / 1024.0:F1} KB, {f.LastWriteTime:yyyy-MM-dd HH:mm})");
                    shown++;
                }
                return sb.ToString();
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        /// <summary>读文本文件（自动截断，默认前 30000 字符）。</summary>
        public string ReadFile(string path)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(path))
                    return "❌ 请提供文件绝对路径";
                if (!File.Exists(path))
                    return $"❌ 文件不存在: {path}";
                var fi = new FileInfo(path);
                if (fi.Length > 50 * 1024 * 1024)
                    return $"❌ 文件过大 ({fi.Length / 1024.0 / 1024.0:F1} MB)，拒绝读取";
                string text = File.ReadAllText(path);
                const int maxChars = 30000;
                if (text.Length > maxChars)
                    text = text.Substring(0, maxChars) + $"\n…（已截断，全文 {text.Length} 字符，如需更多分段读取请说明）";
                return $"📄 {path} ({text.Length} 字符)\n\n{text}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        /// <summary>写文本文件（自动建目录；append=true 追加）。</summary>
        public string WriteFile(string path, string content, bool append = false)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(path))
                    return "❌ 请提供文件绝对路径";
                var dir = Path.GetDirectoryName(path);
                if (!string.IsNullOrEmpty(dir))
                    Directory.CreateDirectory(dir);
                if (append)
                    File.AppendAllText(path, content ?? "");
                else
                    File.WriteAllText(path, content ?? "");
                return $"✅ 已写入: {path}（{((content ?? "").Length)} 字符，{(append ? "追加" : "覆盖")}）";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        /// <summary>从截图 JSON/base64 data URL 提取图片写盘，返回绝对路径（供飞书 [FILE] 上传）。</summary>
        public string MaterializeImage(string jsonText, string outDir = null)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(jsonText))
                    return "❌ 缺少 JSON 文本";
                var dict = ParseJson(jsonText);
                // 候选字段：image / img / base64 / data / url / png / screenshot / file_content
                string value = null;
                foreach (var k in new[] { "image", "img", "base64", "data", "url", "png", "screenshot", "file_content", "content" })
                {
                    if (dict.TryGetValue(k, out var v) && v is string s && !string.IsNullOrWhiteSpace(s))
                    { value = s; break; }
                }
                if (value == null)
                    return $"❌ 未在 JSON 中找到图片字段（现有字段: {string.Join(", ", dict.Keys)}）\n原文: {jsonText.Substring(0, Math.Min(jsonText.Length, 300))}";

                // 支持 data:image/png;base64,... 或纯 base64
                string encoded = value;
                string ext = ".png";
                if (value.StartsWith("data:"))
                {
                    var idx = value.IndexOf(",");
                    if (idx < 0) return "❌ data URL 格式错误";
                    var header = value.Substring(5, idx - 5);
                    if (header.Contains("image/jpeg") || header.Contains("image/jpg")) ext = ".jpg";
                    else if (header.Contains("image/webp")) ext = ".webp";
                    encoded = value.Substring(idx + 1);
                }
                if (encoded.Contains("http://") || encoded.Contains("https://"))
                    return $"⚠️ 这是 URL 不是 base64，无法本地转图片: {encoded.Substring(0, Math.Min(encoded.Length, 200))}";

                byte[] bytes;
                try
                {
                    bytes = Convert.FromBase64String(encoded.Trim());
                }
                catch (FormatException)
                {
                    return "❌ base64 解码失败（可能不是有效 base64）";
                }
                if (bytes.Length == 0)
                    return "❌ 解码结果为空";

                var dir = string.IsNullOrWhiteSpace(outDir) ? _baseDir : outDir;
                Directory.CreateDirectory(dir);
                var name = $"img_{DateTime.Now:yyyyMMdd_HHmmss}{ext}";
                var path = Path.Combine(dir, name);
                File.WriteAllBytes(path, bytes);
                return $"✅ 图片已保存: {path}（{bytes.Length / 1024.0:F1} KB）\n[FILE]\npath={path}";
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        /// <summary>批量处理：列出文件夹全部可读文件 + 内容摘要，供 LLM 逐文件操作。</summary>
        public string BatchProcess(string folder, string instructions)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(folder) || !Directory.Exists(folder))
                    return $"❌ 文件夹不存在: {folder}";
                var sb = new StringBuilder();
                sb.AppendLine($"📁 批量处理目标: {folder}");
                if (!string.IsNullOrWhiteSpace(instructions))
                    sb.AppendLine($"📋 需求: {instructions}");
                sb.AppendLine();
                var files = Directory.EnumerateFiles(folder, "*", SearchOption.AllDirectories)
                    .Select(f => new FileInfo(f))
                    .OrderBy(f => f.Name)
                    .ToList();
                sb.AppendLine($"共 {files.Count} 个文件：");
                int listed = 0;
                foreach (var f in files)
                {
                    if (listed >= 200) { sb.AppendLine($"… 还有 {files.Count - listed} 个未列出"); break; }
                    string ext = f.Extension.ToLowerInvariant();
                    bool textLike = ext is ".md" or ".txt" or ".json" or ".csv" or ".xml" or ".yaml" or ".yml" or ".html" or ".cs" or ".py" or ".xaml";
                    if (textLike && f.Length < 200 * 1024)
                    {
                        try
                        {
                            var head = File.ReadAllText(f.FullName);
                            if (head.Length > 800) head = head.Substring(0, 800) + "…";
                            sb.AppendLine($"▸ {f.Name} ({f.Length / 1024.0:F1} KB) — {head.Replace("\n", " ").Replace("\r", "")}");
                        }
                        catch { sb.AppendLine($"▸ {f.Name} ({f.Length / 1024.0:F1} KB)"); }
                    }
                    else
                    {
                        sb.AppendLine($"▸ {f.Name} ({f.Length / 1024.0:F1} KB, 二进制)");
                    }
                    listed++;
                }
                sb.AppendLine();
                sb.AppendLine("接下来：用 kz_read_file 读具体文件内容，按需求用 kz_write_file 修改/生成文件。");
                return sb.ToString();
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        /// <summary>执行任意命令/脚本（cmd/powershell/python），捕获 stdout+stderr，超时杀进程。</summary>
        public string RunCommand(string command, string workdir = null, int timeout = 30)
        {
            try
            {
                if (string.IsNullOrWhiteSpace(command))
                    return "❌ 请提供命令";
                if (timeout < 1) timeout = 30;
                if (timeout > 120) timeout = 120;

                var psi = new ProcessStartInfo
                {
                    FileName = "cmd.exe",
                    // 统一用 cmd /c 执行：powershell/python/任何命令都能跑（cmd 会找 PATH）
                    Arguments = $"/c {command}",
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    StandardOutputEncoding = Encoding.UTF8,
                    StandardErrorEncoding = Encoding.UTF8,
                };
                if (!string.IsNullOrEmpty(workdir) && Directory.Exists(workdir))
                    psi.WorkingDirectory = workdir;

                using var proc = new Process { StartInfo = psi };
                proc.Start();

                // 异步读输出防管道死锁
                var outTask = proc.StandardOutput.ReadToEndAsync();
                var errTask = proc.StandardError.ReadToEndAsync();

                if (!proc.WaitForExit(timeout * 1000))
                {
                    try { proc.Kill(); } catch { }
                    return $"❌ 命令超时（{timeout}s），已终止。\nstdout: {outTask.Result}\nstderr: {errTask.Result}";
                }

                var stdout = outTask.Result;
                var stderr = errTask.Result;
                var sb = new StringBuilder();
                sb.AppendLine($"✅ 命令执行完成 (exit {proc.ExitCode}, {timeout}s 内)");
                if (!string.IsNullOrEmpty(stdout))
                    sb.AppendLine($"── stdout ──\n{stdout.TrimEnd()}");
                if (!string.IsNullOrEmpty(stderr))
                    sb.AppendLine($"── stderr ──\n{stderr.TrimEnd()}");
                if (string.IsNullOrEmpty(stdout) && string.IsNullOrEmpty(stderr))
                    sb.AppendLine("（无输出）");
                if (proc.ExitCode != 0)
                    sb.Insert(0, $"⚠️ 退出码 {proc.ExitCode}\n");
                return sb.ToString();
            }
            catch (Exception ex)
            {
                return $"❌ {ex.Message}";
            }
        }

        // ── 简易 JSON 解析（与主窗口一致）──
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

        private static int FindJsonStringEnd(string json, int start)
        {
            int i = start;
            while (i < json.Length)
            {
                if (json[i] == '\\') { i += 2; continue; }
                if (json[i] == '"') return i;
                i++;
            }
            return -1;
        }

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
