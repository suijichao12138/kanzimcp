#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""config.py — 部署管理器配置的加载 / 保存 / 默认值

配置文件: <install>/deployer_config.json
"""
import json
import os
import tempfile
from pathlib import Path

# ── 三个组件的默认定义（可被配置覆盖）──────────────────────────────
DEFAULT_COMPONENTS = {
    "relay": {
        "exe_name": "relay_multi.exe",
        "src": "mcp_server/relay_nlp_http/relay/relay_multi.py",
        "cwd": "mcp_server/relay_nlp_http/relay",
        "pyinstaller_args": "--clean --onefile --noconsole --name relay_multi "
                            "--hidden-import websockets",
        "args_template": ["--log-path", "{logs}/relay.log"],
        # relay 是 WebSocket 服务：发真握手探测（避免纯 TCP 探活给它制造
        # "opening handshake failed" 日志噪音）
        "health": {"type": "port", "host": "127.0.0.1", "port": 58080, "ws": True},
    },
    "http": {
        "exe_name": "kz_mcp_http.exe",
        "src": "mcp_server/relay_nlp_http/http/kz_mcp_http.py",
        "cwd": "mcp_server/relay_nlp_http/http",
        "pyinstaller_args": "--onefile --noconsole --name kz_mcp_http "
                            "--hidden-import websockets "
                            "--hidden-import knowledge_mcp "
                            "--collect-all onnxruntime "
                            "--collect-all tokenizers "
                            "--collect-all numpy",
        "args_template": ["--config", "{conf}/config.json",
                          "--log-path", "{logs}/http.log",
                          "--skills-dir", "{skills}",
                          "--plugins-dir", "{plugins}",
                          "--knowledge-dir", "{knowledge}"],
        # http 组件是裸 HTTP MCP 端点（asyncio.start_server），不是 WebSocket：
        # 用 http 探测（收到任意 HTTP 响应即健康），发 Upgrade 握手会失败
        "health": {"type": "http", "host": "127.0.0.1", "port": 9001},
    },
    "feishu": {
        "exe_name": "feishu_bridge.exe",
        "src": "mcp_server/relay_nlp_http/feishu/feishu_bridge.py",
        "cwd": "mcp_server/relay_nlp_http/feishu",
        "pyinstaller_args": "--clean --onefile --noconsole --name feishu_bridge "
                            "--hidden-import websockets --hidden-import lark_oapi",
        "args_template": ["--config", "{conf}/feishu_config.json",
                          "--log-path", "{logs}/feishu.log"],
        "health": {"type": "process", "process": "feishu_bridge.exe"},
    },
}

# 组件的启动顺序（启动按此顺序，停止按反序）
START_ORDER = ["relay", "http", "feishu"]

# 配置模板初始内容
DEFAULT_CONFIG = {
    "paths": {
        "bin": "bin", "conf": "conf", "logs": "logs",
        "src": "src", "tmp": "tmp_results", "data": "data",
        "skills": "data/skills", "backup": "_backup",
        "knowledge": "data/knowledge",
    },
    "web": {
        "bind": "0.0.0.0",
        "port": 9100,
        "auth": {"enabled": True, "user": "admin", "password_sha256": ""},
    },
    # MCP 接入（其他 AI 通过标准 MCP 协议驱动 deployer）
    # 两个端点：/mcp/admin（管理连接）+ /mcp/tools（用户连接）
    # 管理 token 单；用户 token 多（users 列表，每个用户独立 token）
    # token 只存 SHA-256（mcp/auth.py），明文首次启动打印到日志
    "mcp": {
        "enabled": True,
        "admin_token_sha256": "",
        "users": [],                  # [{name, token_sha256}] 多用户
        "max_body_mb": 200,      # tools/call 请求体上限（代码上传 base64 膨胀）
    },
    # 组件健康监控：relay / http / feishu 挂了或端口不通 → 飞书通知（只通知不重启）
    # 状态变化才通知（挂了发一条、恢复了发一条），持续挂着不重复发。
    "monitor": {
        "enabled": True,      # 是否开启健康监控
        "interval_s": 30,     # 检测间隔（秒）
        "grace_s": 90,        # 启动后冷静期（秒）：这期间发现问题也不通知，避免组件还在起就误报
    },
    "repo": {
        "url": "https://gitee.com/suijichao/kanzimcp.git",
        "vcs": "git",           # git | svn（svn 时 url 填 svn 地址，版本号用 revision）
        "branch": "main",
        "use_tag": True,
        "poll_interval_s": 60,
        "auto_upgrade": False,          # 保留开关，默认关（只提示，不自动升）
    },
    "build": {
        "python_exe": "python",
        "pyinstaller": "pyinstaller",
        "timeout_s": 1800,
    },
    # 按需下载的产物（不进组件启停/健康管理，只编译 + 下载）
    # nlp_worker：跑现有 build_portable.cmd；kzmcp_plugin：msbuild 编 dll
    "artifacts": {
        "nlp_worker": {
            "label": "NLP Worker",
            "build_type": "script",
            "cwd": "mcp_server/relay_nlp_http/nlp_worker",
            "script": "build_portable.cmd",
            "output": "dist/nlp-worker-portable-win-x64.zip",
        },
        "kzmcp_plugin": {
            "label": "KzMCPChatPlugin (DLL)",
            "build_type": "script",
            "cwd": ".",
            "script": "build.bat",
            "output": "bin/Release/KzMCPChatPlugin.dll",
            "timeout_s": 3600,
        },
        "cppcheck_tool": {
            "label": "静态检查工具",
            "build_type": "script",
            "cwd": "mcp_server/cppCheck",
            "script": "build.cmd",
            "output": "dist/cppCheck",
            "timeout_s": 1800,
        },
    },
    "kill_wait_ms": 2000,
    # 健康检查等待：interval_s 探测间隔（放宽到 5s，2s 太密会刷探测日志）
    "health": {"timeout_s": 30, "interval_s": 5},
    "log": {"max_bytes": 10485760, "backup_count": 5},
    "feishu_notify": {
        "enabled": True,
        "app_id": "",
        "app_secret": "",
        "receive_id": "",
        "receive_id_type": "open_id",
    },
    # 组件的连接参数（用于生成 conf/ 下的配置文件）
    # 注意: 字段名必须与组件源码读取的键严格一致，否则组件会静默走默认值
    "comp_params": {
        "http": {
            "listen_host": "0.0.0.0",          # → listen: "<host>:<port>"
            "listen_port": 9001,
            "relay_base": "ws://127.0.0.1:58080",
            "mcp_timeout": 1800,
            "heartbeat_interval": 30,
            "heartbeat_max_fails": 3,
            "req_check_interval": 2,
            "result_ttl": 1800,
            "result_public_host": "",
            "result_threshold_entries": 50,
            "result_threshold_bytes": 4096,
        },
        # relay 无配置文件，仅端口（用于健康检查与生成组件参数）
        "relay": {"port": 58080},
        "feishu": {
            "http_host": "0.0.0.0",
            "http_port": 8081,
            # 顶层 cleanup.inbox —— 各 bot 未填时继承这里
            "cleanup": {
                "enabled": True,
                "max_age_days": 7,      # 组件字段名: max_age_days
                "max_files": 500,       # 组件字段名: max_files
                "interval_s": 3600,     # 组件字段名: interval_s
            },
            "bots": [],
        },
    },
    # http 白名单（写 conf/users.json；改它不需要重启）
    "users": [],
}

SECRET_MASK = "********"


def deep_merge(base: dict, override: dict) -> dict:
    """把 override 合并进 base（dict 递归，列表合并去重，其余覆盖）。返回新 dict。"""
    out = dict(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        elif isinstance(v, list) and isinstance(out.get(k), list):
            # 列表合并去重：保留 base 的元素，再追加 override 里的新元素
            # （关键：旧配置的 args_template 缺 --knowledge-dir 等新参数时，
            #   新默认值仍会补上，而不是被旧列表整体覆盖）
            merged_list = list(out[k])
            for item in v:
                if item not in merged_list:
                    merged_list.append(item)
            out[k] = merged_list
        else:
            out[k] = v
    return out


def load(path: Path) -> dict:
    """读配置；不存在则用默认值。缺失的键用默认值补齐。"""
    if not path.exists():
        merged = json.loads(json.dumps(DEFAULT_CONFIG))
        merged["components"] = json.loads(json.dumps(DEFAULT_COMPONENTS))
        return merged
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        raw = {}
    merged = deep_merge(DEFAULT_CONFIG, raw)
    # components 以代码内置 DEFAULT_COMPONENTS 为基座，再合并配置里的覆盖：
    # （旧配置的 components 缺新字段/新参数时，代码里的新默认仍生效，
    #   而不是被旧配置整体覆盖 —— 例如 http 组件 args_template 的 --knowledge-dir）
    comp_override = raw.get("components") or {}
    merged["components"] = deep_merge(
        json.loads(json.dumps(DEFAULT_COMPONENTS)), comp_override)
    # pyinstaller_args 是代码级打包行为：一律以代码内置为准，忽略配置里的旧值
    # （否则部署机旧配置会把 --collect-all onnxruntime 等新参数冻结成旧命令，
    #   编译出的 exe 缺 onnxruntime 等依赖 → 知识库 MCP 初始化失败）
    for _name, _comp in merged["components"].items():
        _default = DEFAULT_COMPONENTS.get(_name, {})
        if _default.get("pyinstaller_args"):
            _comp["pyinstaller_args"] = _default["pyinstaller_args"]
    # artifacts 同理：以代码内置为基座合并。
    # kzmcp_plugin 强制走 build.bat（老隋要求一键部署编译插件必须用仓库里的 build.bat，
    # 不能 deployer 自己拼 MSBuild —— 旧配置若是 msbuild 类型会报 MSBuild 版本错误）
    _art_override = raw.get("artifacts") or {}
    merged["artifacts"] = deep_merge(
        json.loads(json.dumps(DEFAULT_CONFIG["artifacts"])), _art_override)
    _plugin_default = DEFAULT_CONFIG["artifacts"]["kzmcp_plugin"]
    if "kzmcp_plugin" in merged["artifacts"]:
        merged["artifacts"]["kzmcp_plugin"] = deep_merge(
            json.loads(json.dumps(_plugin_default)),
            merged["artifacts"]["kzmcp_plugin"])
        # build_type / script 是结构字段：一律以代码内置为准，配置不可覆盖
        merged["artifacts"]["kzmcp_plugin"]["build_type"] = _plugin_default["build_type"]
        merged["artifacts"]["kzmcp_plugin"]["script"] = _plugin_default["script"]
    return merged


def save(path: Path, cfg: dict) -> None:
    """原子写入（先写临时文件再 rename），避免中途损坏配置。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".cfg-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def mask_secret(value: str) -> str:
    """密钥脱敏：接口返回时用掩码，不回显明文。"""
    return SECRET_MASK if value else ""


def is_masked(value: str) -> bool:
    """提交上来的值是不是掩码（是则保留原值不覆盖）。"""
    return value == SECRET_MASK
