#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools_admin.py — 管理连接（admin）工具注册

阶段 1：核心管理工具（状态/查更新/升级/部署/重启/任务/日志/环境）。
阶段 3 补齐：配置页（config_get/put）、设置页（settings_get/put）、技能管理、
产物编译、工具部署（scan_project_deploy_tool）。

权限铁律：本文件所有工具只在 admin 连接可见；user 连接一个都没有。
"""

from web import api

from . import registry


def _confirm_required() -> dict:
    return {"ok": False,
            "error": "该操作影响部署，需要确认：请传 confirm=true 才执行"}


# ══════════════ 状态 / 更新 ══════════════

def _status(ctx, args):
    return api.status(ctx)[1]


def _check_update(ctx, args):
    return api.check_update(ctx)[1]


# ══════════════ 升级 / 部署 / 重启（危险操作，必须 confirm） ══════════════

def _upgrade(ctx, args):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    return api.upgrade(ctx, {"tag": (args or {}).get("tag") or ""})[1]


def _deploy(ctx, args):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    return api.deploy_now(ctx, {"tag": (args or {}).get("tag") or ""})[1]


def _restart(ctx, args):
    if not (args or {}).get("confirm"):
        return _confirm_required()
    name = (args or {}).get("name") or ""
    return api.restart(ctx, {"name": name})[1]


# ══════════════ 任务 / 日志 / 环境 ══════════════

def _task_status(ctx, args):
    tid = (args or {}).get("task_id") or ""
    if not tid:
        return {"ok": False, "error": "缺少 task_id"}
    return api.task_get(ctx, tid)[1]


def _logs(ctx, args):
    name = (args or {}).get("name") or ""
    try:
        lines = int((args or {}).get("lines") or 200)
    except (TypeError, ValueError):
        lines = 200
    return api.logs_get(ctx, name, lines)[1]


def _env(ctx, args):
    return api.env_status(ctx)[1]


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


register_admin_tools()
