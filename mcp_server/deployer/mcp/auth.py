#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""auth.py — MCP Bearer token 认证（SHA-256 存储，明文不落盘）

角色模型：
  - admin：单 token（cfg.mcp.admin_token_sha256），管理连接 /mcp/admin
  - user：多用户（cfg.mcp.users = [{name, token_sha256}]），用户连接 /mcp/tools
    —— 每个用户独立 token，任务按用户名隔离

管理 token 不在网页重置（防网页被攻破直接接管 MCP），
重置只能走命令行：kanzi-deployer.exe --mcp-reset-admin
"""

import hashlib
import hmac
import secrets


def hash_token(token: str) -> str:
    """token → SHA-256 十六进制（配置里只存这个）。"""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def gen_token(nbytes: int = 24) -> str:
    """生成随机 token（urlsafe，约 32 字符）。"""
    return secrets.token_urlsafe(nbytes)


def _bearer_token(auth_header: str) -> str:
    """从 Authorization 头提取 token。

    兼容两种格式（WorkBuddy 等客户端常直接填裸 token）：
      - "Bearer <token>"（标准）
      - "<token>"（裸 token）
    """
    if not auth_header:
        return ""
    h = auth_header.strip()
    if h.lower().startswith("bearer "):
        return h.split(None, 1)[1].strip()
    # 裸 token：整段当作 token（排除 Basic 之类其他 scheme）
    if h.lower().startswith("basic ") or h.lower().startswith("digest "):
        return ""
    return h


def verify(role: str, auth_header: str, cfg: dict) -> str | None:
    """校验 Bearer token，返回身份标识；失败返回 None。

    role="admin" → 通过返回 "admin"
    role="user"  → 通过返回用户名（cfg.mcp.users 里的 name）
    """
    m = (cfg.get("mcp") or {})
    if not m.get("enabled"):
        return None
    token = _bearer_token(auth_header)
    if not token:
        return None
    digest = hash_token(token)
    if role == "admin":
        expected = m.get("admin_token_sha256") or ""
        if expected and hmac.compare_digest(digest, expected):
            return "admin"
        return None
    # user：遍历用户列表
    for u in (m.get("users") or []):
        if not isinstance(u, dict):
            continue
        exp = u.get("token_sha256") or ""
        if exp and hmac.compare_digest(digest, exp):
            return str(u.get("name") or "")
    return None


def users_list(cfg: dict) -> list:
    """用户列表（脱敏，不含 token）。"""
    out = []
    for u in ((cfg.get("mcp") or {}).get("users") or []):
        if isinstance(u, dict) and u.get("name"):
            out.append({"name": u.get("name"),
                        "token_set": bool(u.get("token_sha256"))})
    return out


def ensure_tokens(ctx) -> None:
    """首次启动：确保 admin token 已生成；用户列表为空时创建默认用户。

    新生成的 token 打印明文到日志（只存 sha256）。
    旧版单 user_token_sha256 自动迁移成默认用户。
    """
    import logging
    log = logging.getLogger("deployer.mcp")
    from core import config as cfgmod

    m = ctx.cfg.get("mcp") or {}
    if not m.get("enabled"):
        return
    changed = False

    # 管理 token
    if not m.get("admin_token_sha256"):
        tok = gen_token()
        m["admin_token_sha256"] = hash_token(tok)
        log.info(f"🔑 MCP 管理连接 token 已生成: {tok}")
        log.info("   管理端点: /mcp/admin  （升级/部署/配置/设置/工具部署/产物编译）")
        log.info("   重置管理 token：命令行 kanzi-deployer.exe --mcp-reset-admin（网页不可重置）")
        changed = True

    # 用户列表：旧版单 token 迁移 + 默认用户
    users = m.get("users")
    if not isinstance(users, list):
        users = []
    legacy = m.get("user_token_sha256") or ""
    if legacy and not users:
        users.append({"name": "user1", "token_sha256": legacy})
        m["user_token_sha256"] = ""
        log.info("已迁移旧版单用户 token → 用户 user1")
        changed = True
    if not users:
        tok = gen_token()
        users.append({"name": "user1", "token_sha256": hash_token(tok)})
        log.info(f"🔑 MCP 默认用户 token 已生成（用户 user1）: {tok}")
        log.info("   用户端点: /mcp/tools  （使用代码检查工具 / 下载已编译产物）")
        log.info("   更多用户：网页「MCP 接入」页添加")
        changed = True
    m["users"] = users

    if changed:
        try:
            cfgmod.save(ctx.cfg_path, ctx.cfg)
            ctx.reload_cfg()
        except Exception as e:                                # noqa: BLE001
            log.warning(f"MCP token 保存失败: {e}")
