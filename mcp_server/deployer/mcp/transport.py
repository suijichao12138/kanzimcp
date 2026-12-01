#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""transport.py — MCP Streamable HTTP 传输层（挂在 deployer 的 HTTP Handler 上）

- POST /mcp/admin | /mcp/tools：JSON-RPC 请求 → JSON 响应
- GET  /mcp/admin | /mcp/tools：暂不支持（阶段 1 仅 POST，返回 405）

认证：Bearer token（admin_token / user_token），与网页 Basic Auth 完全独立。
"""

import json
import logging

from . import auth, protocol, registry

log = logging.getLogger("deployer.mcp")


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
    # 阶段 1 不做 SSE 推送：明确 405，客户端会退回 POST-only 模式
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

    # 认证（Bearer，独立于网页 Basic Auth）
    if not auth.verify(role, headers.get("Authorization", "") or "", ctx.cfg):
        return _send(401, protocol._error(
            protocol.UNAUTHORIZED,
            "unauthorized: missing or invalid Bearer token for this endpoint"))

    resp = protocol.handle_request(raw, role, registry, ctx)
    if resp is None:
        # 通知类请求：202 Accepted，无 body
        return 202, "application/json; charset=utf-8", b""
    return _send(200, resp)
