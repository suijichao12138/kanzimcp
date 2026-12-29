using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

namespace KzMCPChatPlugin
{
    /// <summary>
    /// 工程记忆存储（阶段C）
    /// 
    /// 目录结构（<工程目录>\kanzi-ai\，非隐藏，可提交）：
    ///   memory\<作者>.md    ← 关键记忆（决策/踩坑/状态），append-only，启动加载
    ///   recent\<作者>.md    ← 近期会话（最近 N 轮）
    ///   history\<作者>\<月>\ ← 全量历史（永久归档，按需读）
    /// 
    /// 设计要点（老隋定稿）：
    ///   - 按人分文件 → SVN 永不冲突、防覆盖
    ///   - 启动加载整个 memory\ 文件夹 = 全工程所有人的记忆
    ///   - 决策/坑/状态永久保；操作滚 30 条；全量永久归档
    /// </summary>
    public class KzMemoryStore
    {
        private readonly string _baseDir;      // <工程>\kanzi-ai\
        private readonly string _memoryDir;    // memory\
        private readonly string _recentDir;    // recent\
        private readonly string _historyDir;   // history\
        private readonly string _author;       // 当前写入者（通道名）

        /// <summary>工程 kanzi-ai 根目录（文件工具默认工作区用）。</summary>
        public string BaseDir => _baseDir;

        private const int RECENT_MAX_ROUNDS = 30;   // recent 保留最近 N 轮
        private const int HISTORY_PER_FILE = 200;   // 每个 history 文件条数上限

        public KzMemoryStore(string projectPath, string author)
        {
            _baseDir = Path.Combine(projectPath, "kanzi-ai");
            _memoryDir = Path.Combine(_baseDir, "memory");
            _recentDir = Path.Combine(_baseDir, "recent");
            _historyDir = Path.Combine(_baseDir, "history");
            _author = Sanitize(author);

            Directory.CreateDirectory(_memoryDir);
            Directory.CreateDirectory(_recentDir);
            Directory.CreateDirectory(_historyDir);
        }

        // ── ① 关键记忆（memory\<作者>.md，append-only）──

        /// <summary>追加关键记忆（决策/踩坑/状态）</summary>
        public void AppendMemory(string section, string content)
        {
            // section: 决策 / 踩坑 / 状态
            var file = Path.Combine(_memoryDir, _author + ".md");
            var entry = $"### {DateTime.Now:yyyy-MM-dd HH:mm} | {_author} | {content}";
            lock (_writeLock)
            {
                var text = File.Exists(file) ? File.ReadAllText(file) : "";
                // 找到对应 ## section，插到它下面；没有则追加新 section
                var marker = $"## {section}";
                if (text.Contains(marker))
                {
                    var idx = text.IndexOf(marker);
                    var nl = text.IndexOf('\n', idx);
                    var insertPos = nl < 0 ? text.Length : nl + 1;
                    text = text.Insert(insertPos, entry + "\n");
                }
                else
                {
                    text = text.TrimEnd() + "\n\n" + marker + "\n" + entry + "\n";
                }
                File.WriteAllText(file, text, Encoding.UTF8);
            }
        }

        /// <summary>读取全部关键记忆（启动加载：整个 memory\ 文件夹所有人的）</summary>
        public string GetAllMemory(string topicFilter = null)
        {
            var sb = new StringBuilder();
            var files = Directory.GetFiles(_memoryDir, "*.md")
                .OrderBy(f => Path.GetFileName(f));
            foreach (var f in files)
            {
                var text = File.ReadAllText(f, Encoding.UTF8);
                if (!string.IsNullOrEmpty(topicFilter))
                {
                    // 简单主题过滤：包含关键词的行保留（net48 用 IndexOf）
                    var lines = text.Split('\n')
                        .Where(l => l.IndexOf(topicFilter, StringComparison.OrdinalIgnoreCase) >= 0);
                    text = string.Join("\n", lines);
                }
                if (!string.IsNullOrWhiteSpace(text))
                {
                    sb.AppendLine($"## [{Path.GetFileNameWithoutExtension(f)}]");
                    sb.AppendLine(text.Trim());
                    sb.AppendLine();
                }
            }
            return sb.ToString().Trim();
        }

        // ── ② 近期会话（recent\<作者>.md）──

        /// <summary>追加一轮对话（user + assistant），超过 N 轮滚动进 history</summary>
        public void AppendRecent(string userText, string replyText)
        {
            var file = Path.Combine(_recentDir, _author + ".md");
            var entry = $"- {DateTime.Now:yyyy-MM-dd HH:mm} | U: {OneLine(userText)} | A: {OneLine(replyText)}";
            lock (_writeLock)
            {
                var lines = File.Exists(file)
                    ? File.ReadAllLines(file, Encoding.UTF8).ToList()
                    : new List<string>();
                lines.Add(entry);
                // 滚动：超过上限，旧行移入 history
                if (lines.Count > RECENT_MAX_ROUNDS)
                {
                    var overflow = lines.Take(lines.Count - RECENT_MAX_ROUNDS).ToList();
                    lines = lines.Skip(lines.Count - RECENT_MAX_ROUNDS).ToList();
                    AppendHistory(overflow);
                }
                File.WriteAllLines(file, lines, Encoding.UTF8);
            }
        }

        /// <summary>读取近期会话（跨文件，按时间戳排序取最新 N 轮）</summary>
        public string GetRecent(int maxRounds = 10)
        {
            var sb = new StringBuilder();
            var files = Directory.GetFiles(_recentDir, "*.md");
            var allLines = new List<string>();
            foreach (var f in files)
                allLines.AddRange(File.ReadAllLines(f, Encoding.UTF8));
            // 简单按行数截取最新 N 轮（每轮 1 行）
            var recent = allLines.Skip(Math.Max(0, allLines.Count - maxRounds));
            foreach (var l in recent)
                sb.AppendLine(l);
            return sb.ToString().Trim();
        }

        // ── ③ 全量历史（history\<作者>\<月>\）──

        private void AppendHistory(List<string> entries)
        {
            var monthDir = Path.Combine(_historyDir, _author, DateTime.Now.ToString("yyyy-MM"));
            Directory.CreateDirectory(monthDir);
            var file = Path.Combine(monthDir, DateTime.Now.ToString("dd") + ".md");
            lock (_writeLock)
            {
                File.AppendAllLines(file, entries, Encoding.UTF8);
            }
        }

        /// <summary>按时间/主题读全量历史（kz_read_history 工具）</summary>
        public string ReadHistory(string dateOrTopic = null)
        {
            var sb = new StringBuilder();
            if (!string.IsNullOrEmpty(dateOrTopic) && dateOrTopic.Length >= 7)
            {
                // 按月/按天：history\<作者>\yyyy-MM\dd.md
                var dir = Path.Combine(_historyDir, _author, dateOrTopic.Substring(0, 7));
                if (Directory.Exists(dir))
                {
                    foreach (var f in Directory.GetFiles(dir, "*.md"))
                    {
                        if (dateOrTopic.Length >= 10 && !Path.GetFileName(f).StartsWith(dateOrTopic.Substring(8, 2)))
                            continue;
                        sb.AppendLine($"--- {Path.GetFileName(f)} ---");
                        sb.AppendLine(File.ReadAllText(f, Encoding.UTF8));
                    }
                }
            }
            else
            {
                // 全量遍历（限最近 30 个文件防爆）
                var files = Directory.GetFiles(_historyDir, "*.md", SearchOption.AllDirectories)
                    .OrderByDescending(f => f).Take(30);
                foreach (var f in files)
                {
                    sb.AppendLine($"--- {f} ---");
                    sb.AppendLine(File.ReadAllText(f, Encoding.UTF8));
                }
            }
            return sb.ToString().Trim();
        }

        // ── 工具 ──

        private static readonly object _writeLock = new object();

        private static string OneLine(string s)
        {
            s = (s ?? "").Replace('\n', ' ').Replace('\r', ' ');
            return s.Length > 120 ? s.Substring(0, 120) + "..." : s;
        }

        private static string Sanitize(string name)
        {
            if (string.IsNullOrEmpty(name)) return "default";
            var invalid = Path.GetInvalidFileNameChars();
            return new string(name.Where(c => !invalid.Contains(c)).ToArray());
        }
    }
}
