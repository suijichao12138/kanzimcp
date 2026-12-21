#!/usr/bin/env python3
"""
official_mcp_probe.py —— 官方 Kanzi AI Assistant MCP 直连探测（部署机运行）

直接连官方 MCP 端点，逐步验证：
1. initialize 返回什么（sid 在哪？body 什么样？）
2. 带 sid 后 tools/list 是否成功
3. 不带 sid 直接 tools/list 是否成功（也许它不需要 session？）

用法：python official_mcp_probe.py [--url http://localhost:18080/mcp/]
"""
import argparse
import json
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def post(url, payload, headers_extra=None):
    headers = {"Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if headers_extra:
        headers.update(headers_extra)
    req = Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", "replace")
            sid = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
            return resp.status, dict(resp.headers), sid, body
    except HTTPError as e:
        body = e.read().decode("utf-8", "replace") if e.fp else ""
        return e.code, dict(e.headers), e.headers.get("Mcp-Session-Id") or e.headers.get("mcp-session-id"), body


def main():
    ap = argparse.ArgumentParser(description="官方 AI Assistant MCP 直连探测")
    ap.add_argument("--url", default="http://localhost:18080/mcp/", help="官方 MCP URL")
    args = ap.parse_args()
    url = args.url

    print("=" * 60)
    print("1) initialize（不带 sid）")
    st, hdrs, sid, body = post(url, {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "probe", "version": "1.0"}}
    })
    print(f"   HTTP {st}")
    print(f"   Mcp-Session-Id 头: {sid!r}")
    print(f"   body 前 800 字符: {body[:800]!r}")
    print()

    print("2) tools/list（带 sid，若拿到）")
    hx = {"Mcp-Session-Id": sid} if sid else {}
    st, hdrs, sid2, body = post(url, {
        "jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}
    }, hx)
    print(f"   HTTP {st}")
    print(f"   body 前 1200 字符: {body[:1200]!r}")
    print()

    print("3) tools/list（不带 sid）")
    st, hdrs, sid3, body = post(url, {
        "jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}
    })
    print(f"   HTTP {st}")
    print(f"   body 前 800 字符: {body[:800]!r}")
    print()

    print("4) 尝试标准 MCP 握手（initialize + notifications/initialized + tools/list）")
    st, hdrs, sid4, body = post(url, {
        "jsonrpc": "2.0", "id": 4, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                   "clientInfo": {"name": "probe", "version": "1.0"}}
    })
    print(f"   initialize HTTP {st}, sid={sid4!r}")
    if sid4:
        st, hdrs, _, body = post(url, {
            "jsonrpc": "2.0", "method": "notifications/initialized", "params": {}
        }, {"Mcp-Session-Id": sid4})
        print(f"   notifications/initialized HTTP {st}")
        st, hdrs, _, body = post(url, {
            "jsonrpc": "2.0", "id": 5, "method": "tools/list", "params": {}
        }, {"Mcp-Session-Id": sid4})
        print(f"   tools/list HTTP {st}")
        print(f"   body 前 800 字符: {body[:800]!r}")


if __name__ == "__main__":
    main()
