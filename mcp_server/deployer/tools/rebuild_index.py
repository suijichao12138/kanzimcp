# -*- coding: utf-8 -*-
"""rebuild_index.py — 独立子进程重建知识库向量索引（方案A，2026-12-29 老隋定稿）。

背景：重建索引需要跑 BGE-M3（峰值内存大），之前在 http 网关进程内后台线程跑，
      onnxruntime arena + glibc 不归还内存 → 重建完网关内存降不下来，只能重启。
方案：deployer 用 subprocess 启动本脚本独立重建，进程退出 → 内存 100% 归还 OS，
      http 网关内存完全不受影响。http 内的 rebuild 工具已取消。

用法：
    python rebuild_index.py --kb <知识库目录> [--models <模型目录>] [--batch 16] [--max-len 2048]
                             [--status <状态文件>] [--log <日志文件>]

输出：
    - 索引写盘 <kb>/index/embeddings.json（与 knowledge_mcp.py 相同格式）
    - 状态文件（默认 <kb>/index/rebuild_status.json）：
        {"state": "running|done|error", "message": "...", "docs": N, "updated_at": ts}
      deployer 轮询该文件直到 state 为 done/error。

依赖：knowledge_mcp.py 在同一目录（或 sys.path 可找到），复用 KnowledgeIndex /
      BgeM3Embedder / KnowledgeSearch 类，逻辑与 http 内重建完全一致。
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path


def _find_knowledge_mcp():
    """定位 knowledge_mcp.py：优先脚本同目录，再退回当前目录。"""
    here = Path(__file__).resolve().parent
    if (here / "knowledge_mcp.py").exists():
        sys.path.insert(0, str(here))
        return
    # 常见部署布局：deployer/tools/ 与 relay_nlp_http/http/ 相对 src 的位置
    src_candidates = [
        here.parent.parent / "relay_nlp_http" / "http",
        here.parent.parent.parent / "relay_nlp_http" / "http",
    ]
    for c in src_candidates:
        if (c / "knowledge_mcp.py").exists():
            sys.path.insert(0, str(c))
            return
    raise SystemExit(f"找不到 knowledge_mcp.py（脚本目录: {here}）")


def write_status(path: Path, state: str, message: str, docs: int = 0):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"state": state, "message": message, "docs": docs,
                        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")},
                       ensure_ascii=False, indent=2),
            encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        print(f"⚠ 状态写盘失败: {e}", flush=True)


def main():
    ap = argparse.ArgumentParser(description="重建知识库向量索引（独立进程）")
    ap.add_argument("--kb", required=True, help="知识库目录（含 index/ 子目录）")
    ap.add_argument("--models", default="", help="BGE-M3 模型目录（默认 <kb>/models）")
    ap.add_argument("--batch", type=int, default=16, help="嵌入批次大小（内存紧张调 4-8）")
    ap.add_argument("--max-len", type=int, default=2048, help="序列最大长度")
    ap.add_argument("--status", default="", help="状态文件路径（默认 <kb>/index/rebuild_status.json）")
    args = ap.parse_args()

    kb = Path(args.kb)
    if not kb.exists():
        raise SystemExit(f"知识库目录不存在: {kb}")
    models = Path(args.models) if args.models else kb / "models"
    status_file = Path(args.status) if args.status else kb / "index" / "rebuild_status.json"
    index_file = kb / "index" / "embeddings.json"

    _find_knowledge_mcp()
    import knowledge_mcp as km  # noqa: PLC0415

    write_status(status_file, "running", "索引重建启动", 0)
    t0 = time.time()
    last = [0]
    try:
        h = km.KnowledgeMcpHandler(kb, models, index_file=index_file)
        def cb(done, total):
            if done - last[0] >= 16 or done == total:
                last[0] = done
                msg = f"索引重建中 ({done}/{total} 篇)"
                print(f"  [{time.time()-t0:.0f}s] {msg}", flush=True)
                write_status(status_file, "running", msg, total)
        h.search.rebuild(progress_cb=cb)
        docs = len(h.index.all())
        elapsed = time.time() - t0
        msg = f"索引重建完成: {docs} 篇（{elapsed:.1f}s）"
        print(f"✅ {msg}", flush=True)
        write_status(status_file, "done", msg, docs)
        # 校验产物
        if index_file.exists():
            d = json.loads(index_file.read_text(encoding="utf-8"))
            print(f"  索引文件: docs={len(d['docs'])} vectors={len(d['vectors'])} "
                  f"dim={len(d['vectors'][0])}", flush=True)
        else:
            print("!!! 索引文件未生成", flush=True)
            write_status(status_file, "error", "索引文件未生成", docs)
            sys.exit(1)
    except Exception as e:  # noqa: BLE001
        msg = f"索引重建失败: {e}"
        print(f"❌ {msg}", flush=True)
        write_status(status_file, "error", msg)
        sys.exit(1)


if __name__ == "__main__":
    main()
