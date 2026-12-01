#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""transport.py — MCP Streamable HTTP 传输层（挂在 deployer 的 HTTP Handler 上）

- POST /mcp/admin | /mcp/tools：JSON-RPC 请求 → JSON 响应
- GET  /mcp/admin | /mcp/tools：暂不支持（仅 POST，返回 405）

认证：Bearer token（admin_token / 任一用户 token），与网页 Basic Auth 完全独立。
认证通过后把身份（admin / 用户名）写入请求级 thread-local，
工具内可用 current_user() 获取（用于任务 owner 隔离）。
"""

import json
import logging
import threading

from . import auth, protocol, registry

log = logging.getLogger("deployer.mcp")

# 请求级身份（ThreadingHTTPServer 每请求一线程，thread-local 安全）
_local = threading.local()


def current_user() -> str:
    """当前请求的认证身份：\"admin\" / 用户名 / \"web\"（网页请求）。"""
    return getattr(_local, "user", "web")


def _role_for(path: str) -> str | None:
    """端点路径 → 角色。未知路径返回 None。"""
    if path == "/mcp/admin":
        return "admin"
    if path == "/mcp/tools":
        return "user"
    return None


def _enabled(ctx) -> bool:
    return bool((ctx.cfg.get("mcp") or {}).get("enabled"))


def _send(status: int, obj: dict) -> tuple:
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    return status, "application/json; charset=utf-8", body


def handle_get(path: str, headers, ctx) -> tuple:
    """GET 处理。阶段 1 仅支持 POST；返回 405 + Allow 头。"""
    role = _role_for(path)
    if role is None or not _enabled(ctx):
        return _send(404, protocol._error(protocol.INVALID_REQUEST,
                                          "MCP endpoint not found"))
    return (405, "application/json; charset=utf-8",
            json.dumps(protocol._error(
                protocol.INVALID_REQUEST,
                "this endpoint supports POST only (Streamable HTTP without SSE)"),
                ensure_ascii=False).encode("utf-8"))


def handle_post(path: str, headers, raw: bytes, ctx) -> tuple:
    """POST 处理：Bearer 认证 → JSON-RPC 分发。"""
    role = _role_for(path)
    if role is None:
        return _send(404, protocol._error(protocol.INVALID_REQUEST,
                                          "MCP endpoint not found"))
    if not _enabled(ctx):
        return _send(404, protocol._error(protocol.INVALID_REQUEST,
                                          "MCP disabled"))

    # 认证（Bearer，独立于网页 Basic Auth）；返回身份
    identity = auth.verify(role, headers.get("Authorization", "") or "", ctx.cfg)
    if identity is None:
        return _send(401, protocol._error(
            protocol.UNAUTHORIZED,
            "unauthorized: missing or invalid Bearer token for this endpoint"))

    _local.user = identity
    try:
        resp = protocol.handle_request(raw, role, registry, ctx, identity)
    finally:
        _local.user = None
    if resp is None:
        # 通知类请求：202 Accepted，无 body
        return 202, "application/json; charset=utf-8", b""
    return _send(200, resp)
