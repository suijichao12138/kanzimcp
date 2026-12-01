#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools_user.py — 用户连接（user）工具注册

阶段 2：代码检查工具（建工程/传代码/扫描/取报告/删工程）
+ 下载已编译产物（nlp_worker / 插件）+ 查自己触发的任务。

权限铁律：用户连接只有「使用 + 下载已编译产物」，没有任何部署/编译/配置能力。
"""

import base64
import json

from web import api
from web import scan_api
from web import tasks as tasks_mod

from . import registry


# ══════════════ 工程管理（代码检查） ══════════════

def _project_list(ctx, args, identity="web"):
    return scan_api.list_all(ctx)[1]


def _project_detail(ctx, args, identity="web"):
    pid = (args or {}).get("project_id") or ""
    return scan_api.detail(ctx, pid)[1]


def _project_create(ctx, args, identity="web"):
    return scan_api.create(ctx, {"name": (args or {}).get("name") or ""})[1]


def _project_upload(ctx, args, identity="web"):
    body = {
        "id": (args or {}).get("project_id") or "",
        "data_b64": (args or {}).get("data_b64") or "",
    }
    return scan_api.upload(ctx, body)[1]


def _project_scan(ctx, args, identity="web"):
    body = {
        "id": (args or {}).get("project_id") or "",
        "ai_check": (args or {}).get("ai_check", True),
    }
    # owner=identity：任务归属当前用户（用户名），各用户任务互相隔离
    return scan_api.start_scan(ctx, body, owner=identity or "web")[1]


def _project_report(ctx, args, identity="web"):
    """取检查报告。project_id + name（report.html/scan_result.json/summary.md/coverage.html）。

    scan_result.json → 解析成结构化对象；summary.md → 全文；
    html 报告 → 返回内容预览（超过 100KB 截断，提示浏览器查看完整版）。
    """
    pid = (args or {}).get("project_id") or ""
    name = (args or {}).get("name") or "scan_result.json"
    code, out = scan_api.report_path(ctx, pid, name)
    if code != 200:
        return out
    path = out.get("data", {}).get("path") or ""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except Exception as e:                                 # noqa: BLE001
        return {"ok": False, "error": f"读取报告失败: {e}"}

    size = len(data)
    if name == "scan_result.json":
        try:
            items = json.loads(data.decode("utf-8"))
            return {"ok": True, "data": {
                "name": name, "size": size, "count": len(items),
                "items": items,
            }}
        except Exception as e:                             # noqa: BLE001
            return {"ok": True, "data": {"name": name, "size": size,
                                         "text": data.decode("utf-8", "replace")}}
    text = data.decode("utf-8", "replace")
    truncated = size > 100 * 1024
    if truncated:
        text = text[:100 * 1024] + "\n...[已截断，完整报告请在浏览器打开查看]"
    return {"ok": True, "data": {"name": name, "size": size,
                                 "truncated": truncated, "text": text}}


def _project_delete(ctx, args, identity="web"):
    pid = (args or {}).get("project_id") or ""
    return scan_api.delete(ctx, pid)[1]


# ══════════════ 下载已编译产物（nlp_worker / 插件） ══════════════

def _artifact_list(ctx, args, identity="web"):
    return api.artifacts_list(ctx)[1]


def _artifact_download(ctx, args, identity="web"):
    """下载已编译产物（nlp_worker / KzMCPChatPlugin DLL）。

    只读 data/artifacts/ 下的已编译文件；未编译时返回明确错误。
    文件以 base64 返回（zip/dll），超 100MB 提示用网页下载。
    """
    name = (args or {}).get("name") or ""
    code, out = api.artifact_download(ctx, name)
    if code != 200:
        return out
    path = out.get("data", {}).get("path") or ""
    fname = out.get("data", {}).get("filename") or name
    try:
        data = open(path, "rb").read()
    except Exception as e:                                 # noqa: BLE001
        return {"ok": False, "error": f"读取产物失败: {e}"}
    if len(data) > 100 * 1024 * 1024:
        return {"ok": False,
                "error": "产物超过 100MB，MCP 传输吃力，请在浏览器下载（产物页「编译下载」）"}
    return {"ok": True, "data": {
        "name": fname,
        "size": len(data),
        "data_b64": base64.b64encode(data).decode("ascii"),
    }}


# ══════════════ 任务查询（只能看自己触发的） ══════════════

def _task_status(ctx, args, identity="web"):
    tid = (args or {}).get("task_id") or ""
    if not tid:
        return {"ok": False, "error": "缺少 task_id"}
    d = tasks_mod.get(tid, owner=identity or "web")
    if not d:
        return {"ok": False, "error": f"任务不存在（或不是用户「{identity}」触发的任务）"}
    return {"ok": True, "data": d}


# ══════════════ 注册 ══════════════

def _obj(**props):
    return {"type": "object", "properties": props, "additionalProperties": False}


def register_user_tools() -> None:
    r = registry.register

    r("user", "scan_project_list",
      "列出代码检查工程（含状态/问题数/工具分布/检查工具是否就绪）。",
      _obj(), _project_list)

    r("user", "scan_project_detail",
      "查看单个工程详情（元数据/报告文件列表/代码体积）。",
      _obj(project_id={"type": "string", "description": "工程 id"}),
      _project_detail)

    r("user", "scan_project_create",
      "新建代码检查工程，返回工程 id。",
      _obj(name={"type": "string", "description": "工程名（1-50 字符）"}),
      _project_create)

    r("user", "scan_project_upload",
      "上传代码到工程（zip 的 base64）。只保留 .c/.cpp/.cc/.cxx/.h/.hpp/.hxx 源码。",
      _obj(project_id={"type": "string", "description": "工程 id"},
           data_b64={"type": "string",
                     "description": "zip 文件的 base64（最大 200MB）"}),
      _project_upload)

    r("user", "scan_project_scan",
      "启动代码检查（ai_check 默认开启 AI 语义审查）。长任务：返回 task_id，"
      "用 scan_task_status 轮询进度。",
      _obj(project_id={"type": "string", "description": "工程 id"},
           ai_check={"type": "boolean", "description": "是否开启 AI 审查，默认 true"}),
      _project_scan, long_task=True)

    r("user", "scan_project_report",
      "取检查报告。name: scan_result.json（结构化问题列表，默认）/ summary.md / report.html / coverage.html。",
      _obj(project_id={"type": "string", "description": "工程 id"},
           name={"type": "string",
                 "description": "报告名：scan_result.json / summary.md / report.html / coverage.html"}),
      _project_report)

    r("user", "scan_project_delete",
      "删除工程（代码 + 报告）。检查中不可删。",
      _obj(project_id={"type": "string", "description": "工程 id"}),
      _project_delete)

    r("both", "deployer_artifact_list",
      "列出可下载的已编译产物（nlp_worker / KzMCPChatPlugin 插件）+ 是否已编译。",
      _obj(), _artifact_list)

    r("user", "deployer_artifact_download",
      "下载已编译产物（nlp_worker portable 包 / KzMCPChatPlugin DLL），base64 返回。"
      "未编译时返回错误「请管理员先编译」。",
      _obj(name={"type": "string",
                 "description": "产物名：nlp_worker / kzmcp_plugin"}),
      _artifact_download)

    r("user", "scan_task_status",
      "查询自己触发的检查任务进度（percent/step/detail/log）。只能查本连接发起的任务。",
      _obj(task_id={"type": "string", "description": "任务 id"}),
      _task_status)


register_user_tools()
