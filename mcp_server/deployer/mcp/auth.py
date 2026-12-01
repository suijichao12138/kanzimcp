#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auth.py — MCP Bearer token 认证（SHA-256 存储，明文不落盘）"""

import hashlib
import hmac
import secrets


def hash_token(token: str) -> str:
    """token → SHA-256 十六进制（配置里只存这个）。"""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def gen_token(nbytes: int = 24) -> str:
    """生成随机 token（urlsafe，约 32 字符）。"""
    return secrets.token_urlsafe(nbytes)


def verify(role: str, auth_header: str, cfg: dict) -> bool:
    """校验 Authorization: Bearer <token>。

    role: "admin" | "user"。配置：cfg["mcp"]["{role}_token_sha256"]。
    """
    m = (cfg.get("mcp") or {})
    if not m.get("enabled"):
        return False
    if not auth_header or not auth_header.lower().startswith("bearer"):
        return False
    token = auth_header.split(None, 1)[1].strip() if len(auth_header.split(None, 1)) > 1 else ""
    if not token:
        return False
    key = "admin_token_sha256" if role == "admin" else "user_token_sha256"
    expected = m.get(key) or ""
    if not expected:
        return False
    return hmac.compare_digest(hash_token(token), expected)


def ensure_tokens(ctx) -> None:
    """首次启动时确保两个 token 已生成；新生成时打印明文并持久化（只存 sha256）。"""
    import logging
    log = logging.getLogger("deployer.mcp")
    from core import config as cfgmod

    m = ctx.cfg.get("mcp") or {}
    if not m.get("enabled"):
        return
    changed = False
    if not m.get("admin_token_sha256"):
        tok = gen_token()
        m["admin_token_sha256"] = hash_token(tok)
        log.info(f"🔑 MCP 管理连接 token 已生成: {tok}")
        log.info("   管理端点: /mcp/admin  （升级/部署/配置/设置/工具部署/产物编译）")
        changed = True
    if not m.get("user_token_sha256"):
        tok = gen_token()
        m["user_token_sha256"] = hash_token(tok)
        log.info(f"🔑 MCP 用户连接 token 已生成: {tok}")
        log.info("   用户端点: /mcp/tools  （使用代码检查工具 / 下载已编译产物）")
        changed = True
    if changed:
        try:
            cfgmod.save(ctx.cfg_path, ctx.cfg)
            ctx.reload_cfg()
        except Exception as e:                                # noqa: BLE001
            log.warning(f"MCP token 保存失败: {e}")
