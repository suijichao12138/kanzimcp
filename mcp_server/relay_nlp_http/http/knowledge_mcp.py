#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""knowledge_mcp.py — 统一知识库 MCP 处理器（BGE-M3 双语语义检索 + BM25 兜底）。

挂载在 kz_mcp_http.py 的 9001 网关 /kanzi_knowledge_mcp 端点。
数据源：deployer 维护的 data/knowledge 目录（官方 108 篇英文 + zh/ 中文文件）。

工具（对齐官方 query_knowledge 风格，带引用）：
  query_knowledge(query, top_k=5)
      → BGE-M3 嵌入问题 → 向量库余弦相似度 top-k → 片段 + 引用(分类/文件名)
      → 语义分数过低时 BM25 关键词兜底
  list_knowledge_categories()
      → 分类目录 + 文档数
  get_knowledge_doc(name)
      → 取某篇完整内容
  rebuild_knowledge_index()
      → 重新扫描 knowledge/ 生成向量索引（启动自动 + 手动双保险）

模型：BGE-M3 onnx（int8 优先，fp16 兜底），从 ModelScope 下载（见 deployer/tools/download_bge_m3.py）。
检索：numpy 点积相似度（文档量 <1000 时毫秒级，无需向量库）。
"""
import json
import os
import re
import threading
import time
from pathlib import Path

log = None  # 由宿主注入


def set_logger(logger):
    global log
    log = logger


# ── 工具定义（MCP schema）───────────────────────────────────────
TOOLS = [
    {
        "name": "query_knowledge",
        "description": "在知识库中检索与问题最相关的文档片段（BGE-M3 中英双语语义检索，官方 108 篇 + 中文文件 + versions/ 版本化知识）。返回片段+引用(分类/文件名)。语义检索分数过低时自动 BM25 兜底。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索问题（中英文均可）"},
                "top_k": {"type": "integer", "description": "返回条数（默认 5，最大 10）"},
                "version": {"type": "string", "description": "按版本过滤（可选）：3.9.x=插件模式操作知识；4.1.x=官方 AI Assistant 模式；common=公共属性/指南；plugin=插件文档；空=全部版本混合检索"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "list_knowledge_categories",
        "description": "列出知识库全部分类目录与各分类文档数（含 zh/ 中文目录）。",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_knowledge_doc",
        "description": "取知识库某篇文档的完整内容（先 query_knowledge 定位，再取全文）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "文档名（含相对路径，如 _02_task_recipes/xxx.md）"},
                "max_chars": {"type": "integer", "description": "最大字符数（默认 32000）"}
            },
            "required": ["name"]
        }
    },
    {
        "name": "rebuild_knowledge_index",
        "description": "重建知识库向量索引（扫描全部 .md 重新嵌入，后台异步执行，立即返回）。完成后用 get_rebuild_status 查询结果。",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_rebuild_status",
        "description": "查询知识库索引重建状态（idle/running/done/error）与结果。",
        "inputSchema": {"type": "object", "properties": {}}
    },
]


# ── 文档索引 ────────────────────────────────────────────────────
class KnowledgeIndex:
    """扫描 knowledge/ 目录，维护 {docs: [{name, category, text, mtime}], by_name}。"""

    def __init__(self, knowledge_dir: str | Path):
        self.root = Path(knowledge_dir)
        self.docs = []
        self.by_name = {}
        self.lock = threading.Lock()
        self._scan()

    def _scan(self):
        with self.lock:
            docs = []
            by_name = {}
            if not self.root.exists():
                self.docs, self.by_name = [], {}
                return
            for md in sorted(self.root.rglob("*.md")):
                rel = str(md.relative_to(self.root)).replace("\\", "/")
                cat = rel.split("/")[0] if "/" in rel else "_root"
                try:
                    text = md.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                doc = {
                    "name": rel,
                    "category": cat,
                    "text": text,
                    "mtime": md.stat().st_mtime if hasattr(md.stat(), "st_mtime") else 0,
                    "version": _front_version(text, rel),
                }
                docs.append(doc)
                by_name[rel] = doc
            self.docs = docs
            self.by_name = by_name
            if log:
                log.info(f"📚 知识库扫描: {len(docs)} 篇文档")

    def get(self, name: str):
        return self.by_name.get(name)

    def all(self):
        return self.docs


# ── BGE-M3 嵌入 + 语义检索 ──────────────────────────────────────
class BgeM3Embedder:
    """加载 BGE-M3 onnx（int8 优先，fp16 兜底），提供 embed(texts)->ndarray。"""

    def __init__(self, models_dir: str | Path):
        self.models_dir = Path(models_dir)
        self.session = None
        self.tokenizer = None
        self._load()

    def _load(self):
        import onnxruntime as ort  # noqa: PLC0415

        # 模型文件：优先 fp16（model.onnx + model.onnx_data，官方原样）；
        # int8 动态量化会破坏 MatMulScaleFusion 节点（实测请求 463GB 内存），不可用。
        fp16_path = self.models_dir / "model.onnx"
        int8_path = self.models_dir / "model_int8.onnx"
        model_path = fp16_path if fp16_path.exists() else int8_path
        if not model_path.exists():
            raise FileNotFoundError(
                f"BGE-M3 onnx 未找到: {model_path}。"
                f"请先运行 download_bge_m3.py 下载模型到 {self.models_dir}")
        if log:
            log.info(f"🧠 加载 BGE-M3: {model_path.name}")
        t0 = time.time()
        # fp16 的权重在外部 data 文件，需确保同目录可访问
        sess_options = ort.SessionOptions()
        sess_options.log_severity_level = 3
        # 关键：禁用图优化 —— onnxruntime 1.32 的 MatMulScaleFusion 会错误请求
        # 463GB 内存（BGE-M3 的 attention MatMul），实测 ORT_DISABLE_ALL 才能跑。
        sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
        self.session = ort.InferenceSession(str(model_path), sess_options)
        self.output_names = [o.name for o in self.session.get_outputs()]
        if log:
            log.info(f"🧠 onnx 输出: {self.output_names}")
        # tokenizer：直接用 tokenizers 库加载 tokenizer.json（轻量，免 transformers）
        try:
            from tokenizers import Tokenizer as _Tok  # noqa: PLC0415
            tok_path = self.models_dir / "tokenizer.json"
            if not tok_path.exists():
                raise FileNotFoundError(f"tokenizer.json 未找到: {tok_path}")
            self.tokenizer = _Tok.from_file(str(tok_path))
        except ImportError:
            from transformers import AutoTokenizer  # noqa: PLC0415
            self.tokenizer = AutoTokenizer.from_pretrained(str(self.models_dir))
        if log:
            log.info(f"🧠 模型加载完成 ({time.time()-t0:.1f}s)")

    def embed(self, texts: list[str], max_len: int = 2048, batch_size: int = 16,
              progress_cb=None) -> "list[list[float]]":
        """BGE-M3 无指令模式嵌入（检索用，query 和文档同空间）。

        max_len 限制序列长度（防 attention 矩阵爆炸：seq 8192 × 大 batch 时
        Q@K^T 请求 463GB 内存；2048 足够文档语义）。
        batch_size 分批嵌入，控制峰值内存（默认 16；部署机内存紧张时
        可调小到 4-8 防 bad allocation OOM）。
        progress_cb(done, total) 可选回调，每批完成后调用（供 rebuild 报告进度）。
        """
        if not texts:
            return []
        import numpy as np  # noqa: PLC0415
        results = []
        has_batch = hasattr(self.tokenizer, "encode_batch")
        total = len(texts)
        for i in range(0, total, batch_size):
            batch = texts[i:i + batch_size]
            if has_batch:
                enc = self.tokenizer.encode_batch(batch, add_special_tokens=True)
            else:
                # tokenizers>=1.0 移除了 encode_batch，逐条 encode
                enc = [self.tokenizer.encode(t, add_special_tokens=True) for t in batch]
            ids = []
            masks = []
            for e in enc:
                t = e.ids[:max_len]
                ids.append(t)
                masks.append([1] * len(t))
            real_max = max(len(x) for x in ids)
            ids = [x + [1] * (real_max - len(x)) for x in ids]
            masks = [m + [0] * (real_max - len(m)) for m in masks]
            ort_inputs = {
                "input_ids": np.array(ids, dtype="int64"),
                "attention_mask": np.array(masks, dtype="int64"),
            }
            target = ["sentence_embedding"] if "sentence_embedding" in self.output_names else None
            outs = self.session.run(target, ort_inputs)
            vec = outs[0] if isinstance(outs, (list, tuple)) else outs
            results.extend(vec.tolist())
            if progress_cb:
                progress_cb(min(i + len(batch), total), total)
        arr = np.array(results, dtype="float32")
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        return (arr / np.maximum(norms, 1e-9)).tolist()


# ── 语义 + BM25 检索 ────────────────────────────────────────────
class KnowledgeSearch:
    """向量索引（懒加载）+ 余弦检索 + BM25 兜底。"""

    def __init__(self, index: KnowledgeIndex, embedder: BgeM3Embedder, index_file: str | Path):
        self.index = index
        self.embedder = embedder
        self.index_file = Path(index_file)
        self.vecs = None
        self.docs_snapshot = []
        self.lock = threading.Lock()
        self._auto_load()

    def _auto_load(self):
        # 启动不自动重建：有向量文件且文档未变 → 加载；
        # 否则进入「未建索引」状态（检索返回提示），由 deployer 手动触发 rebuild。
        try:
            if self.index_file.exists():
                data = json.loads(self.index_file.read_text(encoding="utf-8"))
                if data.get("docs") == [d["name"] for d in self.index.all()]:
                    import numpy as np  # noqa: PLC0415
                    self.vecs = np.array(data["vectors"], dtype="float32")
                    self.docs_snapshot = self.index.all()
                    if log:
                        log.info(f"🔍 向量索引已加载: {len(self.docs_snapshot)} 篇")
                    return
        except Exception as e:
            if log:
                log.warning(f"向量索引加载失败: {e}")
        # 不自动重建：启动保持未就绪，等 deployer 手动创建索引（rebuild_knowledge_index）
        self.vecs, self.docs_snapshot = None, []
        if log:
            log.info("⚠️ 向量索引未就绪（无缓存或文档已变更），等待手动创建索引（deployer 知识库管理）")

    def rebuild(self, progress_cb=None):
        with self.lock:
            docs = self.index.all()
            if not docs:
                self.vecs, self.docs_snapshot = None, []
                return
            if log:
                log.info(f"🔨 重建向量索引: {len(docs)} 篇 ...")
            t0 = time.time()
            texts = [d["text"][:12000] for d in docs]  # 超长截断防 OOM
            vecs = self.embedder.embed(texts, progress_cb=progress_cb)
            import numpy as np  # noqa: PLC0415
            self.vecs = np.array(vecs, dtype="float32")
            self.docs_snapshot = docs
            try:
                self.index_file.parent.mkdir(parents=True, exist_ok=True)
                # ⚠ self.vecs 是 np.array（embed 已返回 list，直接 .tolist() 会
                #   AttributeError 被 except 吞掉 → 状态 done 但文件没写盘）
                self.index_file.write_text(
                    json.dumps({"docs": [d["name"] for d in docs],
                                "vectors": self.vecs.tolist()},
                               ensure_ascii=False), encoding="utf-8")
            except Exception as e:
                if log:
                    log.error(f"❌ 向量索引写盘失败: {e}")
                raise  # 写盘失败必须暴露：worker 置 error 状态，deployer 能看到
            if log:
                log.info(f"🔨 索引完成 ({time.time()-t0:.1f}s, {len(docs)} 篇)")

    def search(self, query: str, top_k: int = 5, version: str = "") -> list[dict]:
        import numpy as np  # noqa: PLC0415
        qvec = np.array(self.embedder.embed([query])[0], dtype="float32")
        if self.vecs is None or len(self.docs_snapshot) == 0:
            if log:
                log.warning("⚠️ 检索被跳过：向量索引未就绪，请先在 deployer 创建索引")
            return []
        scores = self.vecs @ qvec  # 已归一化 → 余弦
        order = np.argsort(-scores)
        results = []
        for i in order:
            doc = self.docs_snapshot[i]
            if version and doc.get("version") != version:
                continue
            snippet = _snippet(doc["text"])
            results.append({
                "score": round(float(scores[i]), 4),
                "name": doc["name"],
                "category": doc["category"],
                "version": doc.get("version", ""),
                "snippet": snippet,
            })
            if len(results) >= top_k:
                break
        return results

    def bm25(self, query: str, top_k: int = 5, version: str = "") -> list[dict]:
        """BM25 兜底：中文按字切分 + 英文按词切分。"""
        terms = _tokenize(query)
        if not terms:
            return []
        scored = []
        for doc in self.index.all():
            if version and doc.get("version") != version:
                continue
            text = doc["text"].lower()
            # 简化 BM25: 命中词数加权（文档短权重高）
            hits = sum(1 for t in terms if t in text)
            if hits:
                scored.append({
                    "score": round(hits / max(1, len(doc["text"]) // 2000), 4),
                    "name": doc["name"],
                    "category": doc["category"],
                    "version": doc.get("version", ""),
                    "snippet": _snippet(doc["text"]),
                })
        scored.sort(key=lambda x: -x["score"])
        return scored[:top_k]


def _tokenize(text: str) -> list[str]:
    """中文按单字 + 2字组合切分，英文按词切分（小写）。"""
    text = text.lower()
    cjk = re.findall(r"[\u4e00-\u9fff]", text)
    en = re.findall(r"[a-z0-9_]+", text)
    terms = set(cjk)
    for i in range(len(cjk) - 1):
        terms.add(cjk[i] + cjk[i + 1])
    terms.update(en)
    return [t for t in terms if len(t) > 0]


def _snippet(text: str, max_chars: int = 900) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text[:max_chars] + ("..." if len(text) > max_chars else "")


def _front_version(text: str, name: str = "") -> str:
    """从 front matter 解析版本标记。

    优先级：目录名推断（versions/zh 新结构） > 显式 version 字段 > kanzi_version 字段。
    返回: "3.9.x" / "4.1.x" / "common" / "plugin" / ""（未知）
    """
    # 目录名推断（versions/ 新结构）——最可靠，插件区独立不参与版本判定
    if name.startswith("versions/3.9.x/"):
        return "3.9.x"
    if name.startswith("versions/4.1.x/"):
        return "4.1.x"
    if name.startswith("versions/common/"):
        return "common"
    if name.startswith("versions/plugins/") or name.startswith("zh/"):
        return "plugin"
    # 旧结构：官方 docs 目录默认 4.1.x
    if name.startswith("_02_task_recipes/") or name.startswith("_03_domain_concepts/") \
       or name.startswith("_04_project_patterns/") or name.startswith("_05_error_corrections/") \
       or name.startswith("_06_best_practices/") or name.startswith("_07_render_effects/"):
        return "4.1.x"
    m = re.search(r"^---\s*\n(.*?)\n---", text, flags=re.S)
    if m:
        fm = m.group(1)
        mv = re.search(r"^version:\s*([^\n]+)", fm, flags=re.M)
        if mv:
            return mv.group(1).strip().strip('"').strip("'")
        mk = re.search(r"^kanzi_version:\s*([^\n]+)", fm, flags=re.M)
        if mk:
            v = mk.group(1).strip().strip('"').strip("'")
            if v.startswith("3.9"):
                return "3.9.x"
            if v.startswith("4.1") or v.startswith("4.0") or v.startswith("4."):
                return "4.1.x"
            return v
    return ""


# ── MCP Handler ─────────────────────────────────────────────────
class KnowledgeMcpHandler:
    def __init__(self, knowledge_dir: str | Path, models_dir: str | Path,
                 index_file: str | Path = None):
        self.kb_dir = Path(knowledge_dir)
        self.models_dir = Path(models_dir)
        self.index = KnowledgeIndex(self.kb_dir)
        self.embedder = BgeM3Embedder(self.models_dir)
        self.search = KnowledgeSearch(
            self.index, self.embedder,
            index_file or (self.kb_dir / "index" / "embeddings.json"))
        self.lock = threading.Lock()
        # ── rebuild 异步化：后台线程跑长任务，不阻塞网关事件循环 ──
        self._rebuild_thread = None
        self._rebuild_state = "idle"  # idle | running | done | error
        self._rebuild_message = ""
        self._rebuild_docs = 0

    def handle(self, req: dict) -> dict:
        if not isinstance(req, dict) or "method" not in req:
            return self._error(-32600, "Invalid Request", req)
        method = req.get("method", "")
        rid = req.get("id")
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "kanzi-knowledge-mcp", "version": "1.0.0"},
            }}
        if method == "notifications/initialized":
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": rid, "result": {}}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
        if method == "tools/call":
            return self._call(req)
        return self._error(-32601, f"未知方法: {method}", req)

    def _call(self, req: dict) -> dict:
        params = req.get("params") or {}
        name = params.get("name", "")
        args = params.get("arguments") or {}
        rid = req.get("id")
        try:
            if name == "list_knowledge_categories":
                result = self._categories()
            elif name == "query_knowledge":
                result = self._query(str(args.get("query", "")),
                                     int(args.get("top_k", 5) or 5),
                                     str(args.get("version", "") or ""))
            elif name == "get_knowledge_doc":
                result = self._get_doc(str(args.get("name", "")),
                                       int(args.get("max_chars", 32000) or 32000))
            elif name == "rebuild_knowledge_index":
                result = self._start_rebuild()
            elif name == "get_rebuild_status":
                result = self._rebuild_status()
            else:
                return self._error(-32602, f"未知工具: {name}", req)
        except Exception as e:                               # noqa: BLE001
            return self._error(-32603, f"工具执行失败: {e}", req)
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "content": [{"type": "text", "text": _json_str(result)}],
            "structuredContent": result,
        }}

    def _categories(self) -> dict:
        cats = {}
        for d in self.index.all():
            cats.setdefault(d["category"], 0)
            cats[d["category"]] += 1
        return {"ok": True, "categories": [
            {"name": k, "count": v} for k, v in sorted(cats.items())],
            "total": len(self.index.all())}

    def _start_rebuild(self) -> dict:
        """异步启动索引重建（后台线程，立即返回，不阻塞网关事件循环）。
        完成后可轮询 get_rebuild_status 获取结果。"""
        if self._rebuild_state == "running":
            return {"ok": False, "error": "索引重建已在进行中", "state": "running"}

        def _worker():
            try:
                with self.lock:
                    self.index._scan()
                    self.search.rebuild(
                        progress_cb=lambda done, total: (
                            setattr(self, "_rebuild_message",
                                    f"索引重建中 ({done}/{total} 篇)")
                        ))
                self._rebuild_state = "done"
                self._rebuild_docs = len(self.index.all())
                self._rebuild_message = f"索引重建完成: {self._rebuild_docs} 篇"
            except Exception as e:                       # noqa: BLE001
                self._rebuild_state = "error"
                self._rebuild_message = str(e)
                if log:
                    log.error(f"❌ 索引重建失败: {e}")

        self._rebuild_state = "running"
        self._rebuild_message = "索引重建中 ..."
        self._rebuild_docs = 0
        self._rebuild_thread = threading.Thread(target=_worker, daemon=True)
        self._rebuild_thread.start()
        return {"ok": True, "state": "running", "message": "索引重建已启动（后台执行）",
                "docs": len(self.index.all())}

    def _rebuild_status(self) -> dict:
        """查询索引重建进度/结果。"""
        return {"ok": True, "state": self._rebuild_state,
                "message": self._rebuild_message,
                "docs": self._rebuild_docs}


    def _query(self, query: str, top_k: int, version: str = "") -> dict:
        if not query.strip():
            return {"ok": False, "error": "query 不能为空"}
        top_k = max(1, min(top_k, 10))
        if self.search.vecs is None or not self.search.docs_snapshot:
            return {"ok": False, "error": "向量索引未就绪，请先在 deployer 知识库管理中创建索引（rebuild_knowledge_index）",
                    "mode": "no-index"}
        semantic = self.search.search(query, top_k, version=version)
        # 语义分数过低(阈值) → BM25 兜底（官方设计：ONNX + BM25）
        if not semantic or max(r["score"] for r in semantic) < 0.35:
            fallback = self.search.bm25(query, top_k, version=version)
            if fallback:
                return {"ok": True, "mode": "bm25", "results": fallback}
        return {"ok": True, "mode": "semantic", "results": semantic}

    def _get_doc(self, name: str, max_chars: int) -> dict:
        doc = self.index.get(name)
        if not doc:
            # 模糊匹配：支持只传文件名
            matches = [d for d in self.index.all() if d["name"].endswith(name)]
            if len(matches) == 1:
                doc = matches[0]
            elif matches:
                return {"ok": False, "error": "名称不唯一，请用完整路径",
                        "candidates": [m["name"] for m in matches[:10]]}
            else:
                return {"ok": False, "error": f"未找到文档: {name}"}
        return {"ok": True, "name": doc["name"], "category": doc["category"],
                "version": doc.get("version", ""),
                "content": doc["text"][:max_chars]}

    @staticmethod
    def _error(code, message, req):
        return {"jsonrpc": "2.0", "id": req.get("id") if isinstance(req, dict) else None,
                "error": {"code": code, "message": message}}


def _json_str(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1)
