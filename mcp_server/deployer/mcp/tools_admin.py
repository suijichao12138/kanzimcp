#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools_admin.py — 管理连接（admin）工具注册

阶段 1：核心管理工具（状态/查更新/升级/部署/重启/任务/日志/环境）。
阶段 3 补齐：配置页（config_get/put）、设置页（settings_get/put）、技能管理、
产物编译、工具部署（scan_project_deploy_tool）。

权限铁律：本文件所有工具只在 admin 连接可见；user 连接一个都没有。
"""

from web import api
from web import scan_api
from web import skills_api

from . import registry


def _confirm_required() -> dict:
    return {"ok": False,
            "error": "该操作影响部署，需要确认：请传 confirm=true 才执行"}


# ══════════════ 状态 / 更新 ══════════════

def _status(ctx, args, identity="web"):
    return api.status(ctx)[1]


def _check_update(ctx, args, identity="web"):
    return api.check_update(ctx)[1]


# ══════════════ 升级 / 部署 / 重启（危险操作，必须 confirm） ══════════════

def _upgrade(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    return api.upgrade(ctx, {"tag": (args or {}).get("tag") or ""})[1]


def _deploy(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    return api.deploy_now(ctx, {"tag": (args or {}).get("tag") or ""})[1]


def _restart(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    name = (args or {}).get("name") or ""
    return api.restart(ctx, {"name": name})[1]


# ══════════════ 任务 / 日志 / 环境 ══════════════

def _task_status(ctx, args, identity="web"):
    tid = (args or {}).get("task_id") or ""
    if not tid:
        return {"ok": False, "error": "缺少 task_id"}
    return api.task_get(ctx, tid)[1]


def _logs(ctx, args, identity="web"):
    name = (args or {}).get("name") or ""
    try:
        lines = int((args or {}).get("lines") or 200)
    except (TypeError, ValueError):
        lines = 200
    return api.logs_get(ctx, name, lines)[1]


def _env(ctx, args, identity="web"):
    return api.env_status(ctx)[1]


# ══════════════ 配置页（4 个配置文件） ══════════════

def _config_get(ctx, args, identity="web"):
    name = (args or {}).get("name") or ""
    return api.config_get(ctx, name)[1]


def _config_put(ctx, args, identity="web"):
    name = (args or {}).get("name") or ""
    content = (args or {}).get("content") or ""
    if not content.strip():
        return {"ok": False, "error": "content 不能为空"}
    return api.config_put(ctx, name, {"content": content})[1]


# ══════════════ 设置页（更新源 / 管理页面 / 飞书通知） ══════════════

def _settings_get(ctx, args, identity="web"):
    return api.wizard_get(ctx)[1]


def _settings_put(ctx, args, identity="web"):
    body = (args or {}).get("settings") or {}
    if not isinstance(body, dict) or not body:
        return {"ok": False, "error": "settings 不能为空（先 deployer_settings_get 拿当前配置再改）"}
    return api.wizard_put(ctx, body)[1]


# ══════════════ 产物编译 / 工具部署（仅管理员） ══════════════

def _artifact_build(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    name = (args or {}).get("name") or ""
    return api.artifact_build(ctx, {"name": name})[1]


def _deploy_scan_tool(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    return scan_api.start_deploy(ctx, {})[1]


# ══════════════ 技能管理 ══════════════

def _skills_list(ctx, args, identity="web"):
    return skills_api.skills_list(ctx)[1]


def _skills_get(ctx, args, identity="web"):
    name = (args or {}).get("name") or ""
    return skills_api.skills_get(ctx, name)[1]


def _skills_upload(ctx, args, identity="web"):
    # 复用网页同款 body：{"mode": "single", "name": ..., "content": ...}
    #                     {"mode": "zip",   "name": ..., "data_b64": ...}
    body = {
        "mode": (args or {}).get("mode") or "single",
        "name": (args or {}).get("name") or "",
        "content": (args or {}).get("content") or "",
        "data_b64": (args or {}).get("data_b64") or "",
    }
    return skills_api.skills_upload(ctx, body)[1]


def _skills_delete(ctx, args, identity="web"):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    name = (args or {}).get("name") or ""
    return skills_api.skills_delete(ctx, name)[1]


def _skills_edit(ctx, args, identity="web"):
    name = (args or {}).get("name") or ""
    body = (args or {}).get("changes") or {}
    if not isinstance(body, dict):
        return {"ok": False, "error": "changes 必须是对象"}
    return skills_api.skills_edit(ctx, name, body)[1]


# ══════════════ 通知测试 ══════════════

def _test_notify(ctx, args, identity="web"):
    return api.test_notify(ctx)[1]


# ══════════════ 注册 ══════════════

def _obj(**props):
    return {"type": "object", "properties": props, "additionalProperties": False}


def register_admin_tools() -> None:
    r = registry.register

    r("admin", "deployer_status",
      "部署管理器整体状态：组件健康、本地/远端版本、配置就绪、日志统计、检查工具是否就绪。",
      _obj(),
      _status)

    r("admin", "deployer_check_update",
      "检查远端仓库最新版本，返回本地版本、远端版本、是否有更新。不改动任何东西。",
      _obj(),
      _check_update)

    r("admin", "deployer_upgrade",
      "升级部署到指定版本（tag 留空=最新）。长任务：返回 task_id，用 deployer_task_status 轮询进度。"
      "危险操作，必须 confirm=true。",
      _obj(tag={"type": "string", "description": "目标版本 tag，如 v23；留空=最新"},
           confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _upgrade, long_task=True)

    r("admin", "deployer_deploy",
      "一键部署（不比对版本，直接走完整流程：拉源码→编译→生成配置→重启组件）。长任务。"
      "危险操作，必须 confirm=true。",
      _obj(tag={"type": "string", "description": "指定版本 tag，可选；默认当前/最新"},
           confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _deploy, long_task=True)

    r("admin", "deployer_restart",
      "重启组件：relay / http / feishu / all（all 时 relay 连带重启全部）。危险操作，必须 confirm=true。",
      _obj(name={"type": "string", "enum": ["relay", "http", "feishu", "all"],
                 "description": "组件名"},
           confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _restart)

    r("admin", "deployer_task_status",
      "查询后台任务进度（升级/部署/编译/扫描等）。返回 percent / step / detail / log。",
      _obj(task_id={"type": "string", "description": "任务 id"}),
      _task_status)

    r("admin", "deployer_logs",
      "查看组件日志：relay / http / feishu / deployer。",
      _obj(name={"type": "string", "enum": ["relay", "http", "feishu", "deployer"],
                 "description": "日志源"},
           lines={"type": "number", "description": "读取末尾行数，默认 200"}),
      _logs)

    r("admin", "deployer_env",
      "环境自检：Python / PyInstaller / git 是否可用。",
      _obj(),
      _env)

    # ── 配置页（4 个配置文件） ──
    r("admin", "deployer_config_get",
      "读取配置文件：deployer / http / users / feishu（deployer 配置自动脱敏密钥）。",
      _obj(name={"type": "string", "enum": ["deployer", "http", "users", "feishu"],
                 "description": "配置文件名"}),
      _config_get)

    r("admin", "deployer_config_put",
      "保存配置文件（先 deployer_config_get 拿原文，改完整体提交）。JSON 必须合法，"
      "保存前自动备份；deployer 配置的掩码字段保留原值。",
      _obj(name={"type": "string", "enum": ["deployer", "http", "users", "feishu"]},
           content={"type": "string", "description": "完整配置文本（JSON）"}),
      _config_put)

    # ── 设置页（更新源 / 管理页面 / 飞书通知） ──
    r("admin", "deployer_settings_get",
      "读取设置页全部配置：更新源(repo) / 管理页面(web bind/端口/账号) / 飞书通知(密钥脱敏)。",
      _obj(),
      _settings_get)

    r("admin", "deployer_settings_put",
      "保存设置页配置（先 get 拿当前配置再改；密码留空=不修改）。",
      _obj(settings={"type": "object",
                     "description": "要保存的配置（结构见 deployer_settings_get 返回值）"}),
      _settings_put)

    # ── 产物编译 / 工具部署（仅管理员，危险操作需 confirm） ──
    r("admin", "deployer_artifact_build",
      "编译产物（nlp_worker / kzmcp_plugin / cppcheck_tool）。长任务，返回 task_id 轮询。"
      "危险操作，必须 confirm=true。",
      _obj(name={"type": "string", "enum": ["nlp_worker", "kzmcp_plugin", "cppcheck_tool"]},
           confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _artifact_build, long_task=True)

    r("admin", "scan_project_deploy_tool",
      "部署/更新代码检查工具（编译 cppCheck.exe 并复制到 data/tools/）。长任务。"
      "危险操作，必须 confirm=true。",
      _obj(confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _deploy_scan_tool, long_task=True)

    # ── 技能管理 ──
    r("admin", "deployer_skills_list",
      "技能清单（含文件列表）。",
      _obj(),
      _skills_list)

    r("admin", "deployer_skills_get",
      "读取单个技能内容。",
      _obj(name={"type": "string", "description": "技能名"}),
      _skills_get)

    r("admin", "deployer_skills_upload",
      "上传技能：mode=single 用 content 传 SKILL.md 文本；mode=zip 用 data_b64 传 zip。",
      _obj(mode={"type": "string", "enum": ["single", "zip"]},
           name={"type": "string", "description": "技能名"},
           content={"type": "string", "description": "SKILL.md 文本（mode=single）"},
           data_b64={"type": "string", "description": "zip base64（mode=zip）"}),
      _skills_upload)

    r("admin", "deployer_skills_delete",
      "删除技能。危险操作，必须 confirm=true。",
      _obj(name={"type": "string", "description": "技能名"},
           confirm={"type": "boolean", "description": "确认执行，必须 true"}),
      _skills_delete)

    r("admin", "deployer_skills_edit",
      "编辑技能文件（body.changes 与网页同结构）。",
      _obj(name={"type": "string", "description": "技能名"},
           changes={"type": "object", "description": "修改内容（见网页 skills 编辑）"}),
      _skills_edit)

    # ── 通知测试 ──
    r("admin", "deployer_test_notify",
      "用当前配置发一条飞书测试通知。",
      _obj(),
      _test_notify)


register_admin_tools()
