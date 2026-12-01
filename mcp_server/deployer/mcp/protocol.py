#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""protocol.py — JSON-RPC 2.0 + MCP 方法分发（纯标准库）

支持的方法：
  - initialize            握手（回显客户端支持的协议版本）
  - notifications/initialized  客户端就绪通知（无响应）
  - ping                  心跳
  - tools/list            按角色列工具
  - tools/call            调用工具

长任务工具：tools/call 立即返回 task 信息（含 task_id），客户端轮询
deployer_task_status / scan_task_status 拿进度。
"""

import json
import logging

log = logging.getLogger("deployer.mcp")

PROTOCOL_VERSION = "2025-06-18"
KNOWN_VERSIONS = {
    "2025-06-18", "2025-03-26", "2024-11-05",
    "2024-10-07", "2024-06-25", "2024-05-25",
}

# JSON-RPC 2.0 标准错误码
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
# MCP 扩展错误码
UNAUTHORIZED = -32001

SERVER_INFO = {"name": "kanzi-deployer", "version": "1.1.0"}


def _error(code: int, message: str, req_id=None) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_request(raw: bytes, role: str, registry, ctx, identity: str = "web") -> dict | None:
    """处理一个 JSON-RPC 请求。返回响应 dict；通知类（无 id）返回 None（不响应）。

    role: "admin" | "user"（端点角色）；identity: 认证身份（"admin" / 用户名）。
    """
    try:
        req = json.loads(raw.decode("utf-8"))
    except Exception:
        return _error(PARSE_ERROR, "Parse error: invalid JSON")
    if not isinstance(req, dict):
        return _error(INVALID_REQUEST, "Invalid Request: not an object")
    if req.get("jsonrpc") != "2.0":
        return _error(INVALID_REQUEST, "Invalid Request: jsonrpc must be \"2.0\"", req.get("id"))

    req_id = req.get("id")
    method = req.get("method") or ""
    params = req.get("params") or {}
    if not isinstance(params, dict):
        params = {}

    # ── 通知类（无 id）→ 不响应 ──
    if req_id is None:
        return None

    if method == "initialize":
        client_v = str(params.get("protocolVersion") or "")
        v = client_v if client_v in KNOWN_VERSIONS else PROTOCOL_VERSION
        return {"jsonrpc": "2.0", "id": req_id, "result": {
            "protocolVersion": v,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }}

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        tools = registry.list_for(role)
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    if method == "tools/call":
        name = str(params.get("name") or "")
        args = params.get("arguments") or {}
        if not isinstance(args, dict):
            args = {}
        tool = registry.get(name)
        if tool is None or (tool.role not in (role, "both")):
            return _error(METHOD_NOT_FOUND, f"Unknown tool: {name}", req_id)
        try:
            result = tool.handler(ctx, args, identity)
            if not isinstance(result, dict):
                result = {"ok": True, "data": result}
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "content": [{"type": "text",
                             "text": json.dumps(result, ensure_ascii=False)}],
                "isError": False,
            }}
        except Exception as e:                                # noqa: BLE001
            log.error(f"工具 {name} 执行异常: {e}", exc_info=True)
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "content": [{"type": "text",
                             "text": json.dumps(
                                 {"ok": False, "error": f"工具执行异常: {e}"},
                                 ensure_ascii=False)}],
                "isError": True,
            }}

    if method in ("notifications/initialized", "tools/list_changed"):
        return None

    return _error(METHOD_NOT_FOUND, f"Method not found: {method}", req_id)
