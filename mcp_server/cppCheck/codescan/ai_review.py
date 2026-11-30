# -*- coding: utf-8 -*-
"""ai_review.py — AI 语义审查（第 4 期）

按方案 v1.3 实现：
- 审查范围自动推导：从 spec_coverage.json 提取 grade=C 的条款，
  生成 data/ai_review_clauses.json（非配置项，随覆盖进展自动收缩）
- 配置走单个 YAML（对齐 nlp_worker 方式），不用 .env
- SDK 探测不可用时优雅降级：报告标注「AI 不可用」，不阻塞静态结果
- 每个批次新建 session、用完销毁；并发上限由配置控制
"""
from __future__ import annotations

import asyncio
import json
import re
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

try:
    import yaml
    HAS_YAML = True
except ImportError:          # pragma: no cover
    HAS_YAML = False

# Copilot SDK 可选导入（部署机才装；本机无 SDK 时降级）
try:
    from copilot import CopilotClient
    from copilot.generated.session_events import AssistantMessageData
    HAS_SDK = True
except Exception:            # pragma: no cover
    HAS_SDK = False

_SPEC_PATH = Path(__file__).resolve().parent.parent / "data" / "spec_coverage.json"
_CLAUSES_PATH = Path(__file__).resolve().parent.parent / "data" / "ai_review_clauses.json"
_DEFAULT_CFG = Path(__file__).resolve().parent.parent / "config" / "ai_review.yaml"


def _default_cfg_path() -> Path:
    """定位 ai_review.yaml 的默认位置（可编辑优先级从高到低）：

    1. 打包态：exe 旁的 config/ai_review.yaml（部署目录，可持久编辑）
    2. 源码态：仓库 mcp_server/cppCheck/config/ai_review.yaml
    3. 打包内置：sys._MEIPASS/config/ai_review.yaml（只读兜底）

    对齐 nlp_worker portable 结构：配置文件放 exe 旁边供用户编辑。
    """
    if getattr(sys, "frozen", False):
        # exe 旁的 config/（用户可编辑）
        ext_cfg = Path(sys.executable).resolve().parent / "config" / "ai_review.yaml"
        if ext_cfg.is_file():
            return ext_cfg
        # 打包内置（只读，兜底）
        int_cfg = Path(getattr(sys, "_MEIPASS", "")) / "config" / "ai_review.yaml"
        if int_cfg.is_file():
            return int_cfg
    return _DEFAULT_CFG

# ══════════════════════════════════════════════════════════════════
# 1. 配置加载（对齐 nlp_worker：单个 YAML，不用 .env）
# ══════════════════════════════════════════════════════════════════

_DEFAULTS = {
    "copilot": {
        "use_logged_in_user": True,
        "github_token": None,
        "working_directory": ".",
        "base_directory": "./.copilot-data",
        "response_timeout_seconds": 90,
        "max_idle_seconds": 300,
        "resume_failure": "error",
        "configuration_change": "error",
        "enable_session_store": True,
        "large_output": {
            "enabled": True,
            "max_size_bytes": 51200,
            "output_directory": "./.copilot-data/session-state/{session_id}/files",
        },
        "model": {
            "name": "",
            "reasoning_effort": "medium",
            "provider": {"type": "github"},
        },
        "agent": {
            "system_prompt": "",
            "system_prompt_mode": "append",
            "available_tools": [],
            "excluded_tools": [],
        },
        "permissions": {
            "default": "deny",
            "allow": ["read", "read_file"],
            "deny": ["shell", "write_file", "edit_file"],
            "ask": [],
        },
    },
    "ai_check": {
        "enabled": False,
        "max_concurrency": 3,
        "batch_size": 8,
        "retry_on_parse_fail": 1,
        "confidence_threshold": "低",
        "max_file_size_kb": 512,
        "max_function_lines": 200,
    },
}


def _deep_merge(base: dict, override: dict) -> dict:
    out = dict(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_ai_config(path=None) -> dict:
    """加载 ai_review.yaml；不存在时用默认值。纯 YAML，不用 .env。"""
    cfg_path = Path(path) if path else _default_cfg_path()
    cfg = _deep_merge(_DEFAULTS, {})
    if cfg_path.exists():
        if not HAS_YAML:
            raise RuntimeError("缺少 PyYAML，无法读取 %s" % cfg_path)
        raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        cfg = _deep_merge(cfg, raw)
    # 路径解析：相对路径基于配置文件所在目录
    base = cfg_path.resolve().parent
    for key in ("working_directory", "base_directory"):
        v = cfg["copilot"].get(key)
        if v and not Path(v).is_absolute():
            cfg["copilot"][key] = str(base / v)
    lo = cfg["copilot"]["large_output"].get("output_directory")
    if lo and not Path(lo).is_absolute():
        cfg["copilot"]["large_output"]["output_directory"] = str(base / lo)
    return cfg


# ══════════════════════════════════════════════════════════════════
# 2. 自动生成「未覆盖条款清单」（审查范围来源，非配置项）
# ══════════════════════════════════════════════════════════════════

_FOCUS_BY_CAT = {
    "命名": "命名是否符合规范风格与可读性",
    "注释": "注释是否有信息量、位置是否合理",
    "函数": "函数命名/参数/返回值的设计意图",
    "变量": "变量用途单一性、生命周期",
    "类": "类设计与封装意图",
    "内存": "内存管理语义正确性",
    "STL": "STL 用法与设计意图",
    "控制": "控制流语义与防错逻辑",
    "性能": "性能与规模的设计权衡",
    "超时": "超时与状态初始化语义",
}


def _review_focus(clause: dict) -> str:
    note = clause.get("note") or ""
    if note:
        return note
    cat = clause.get("cat") or ""
    for kw, focus in _FOCUS_BY_CAT.items():
        if kw in cat:
            return focus
    return "按条款原文判断语义/设计意图"


def generate_clause_list(spec_path=None, out_path=None) -> Path:
    """从 spec_coverage.json 推导 grade=C 条款，生成 ai_review_clauses.json。

    返回生成的文件路径。AI 审查时读取该文件确定审查范围。
    """
    sp = Path(spec_path) if spec_path else _SPEC_PATH
    op = Path(out_path) if out_path else _CLAUSES_PATH
    spec = json.loads(sp.read_text(encoding="utf-8"))
    uncovered = [x for x in spec if x.get("grade") == "C"]
    doc = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source": "spec_coverage.json grade=C（自动推导，非人工配置）",
        "total": len(uncovered),
        "clauses": [
            {
                "no": x["no"],
                "level": x.get("level", ""),
                "category": x.get("cat", ""),
                "text": x.get("text", ""),
                "review_focus": _review_focus(x),
            }
            for x in sorted(uncovered, key=lambda i: i["no"])
        ],
    }
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(doc, ensure_ascii=False, indent=2),
                  encoding="utf-8")
    return op


def load_clauses() -> list:
    """读取 ai_review_clauses.json；不存在则先自动生成。"""
    if not _CLAUSES_PATH.exists():
        generate_clause_list()
    doc = json.loads(_CLAUSES_PATH.read_text(encoding="utf-8"))
    return doc.get("clauses", [])


# ══════════════════════════════════════════════════════════════════
# 3. 代码切分（按函数边界，控制 token）
# ══════════════════════════════════════════════════════════════════

_SRC_EXT = (".c", ".cpp", ".cc", ".cxx", ".h", ".hpp", ".hxx")
_RE_FUNC = re.compile(
    r"^\s*(?:(?:const|static|inline|virtual|explicit|friend)\s+)*"
    r"(?:[\w:<>,*&\s]+?)\s+(\w+)\s*\([^;]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{",
    re.M)


def _func_end(raw: list, start_ln: int) -> int:
    dep = 0
    for i in range(start_ln - 1, len(raw)):
        dep += raw[i].count("{") - raw[i].count("}")
        if dep <= 0 and i > start_ln - 1:
            return i + 1
    return 0


def split_units(src, cfg: dict) -> list:
    """按函数边界切分源码，返回 [{"file","line","name","code"}]。"""
    src = Path(src)
    max_kb = cfg["ai_check"].get("max_file_size_kb", 512) * 1024
    max_lines = cfg["ai_check"].get("max_function_lines", 200)
    units = []
    for p in sorted(src.rglob("*")):
        if not (p.is_file() and p.suffix.lower() in _SRC_EXT):
            continue
        if p.stat().st_size > max_kb:
            continue
        try:
            raw = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        joined = "\n".join(raw)
        for m in _RE_FUNC.finditer(joined):
            name = m.group(1)
            if name in ("if", "for", "while", "switch", "catch"):
                continue
            ln = joined[: m.start()].count("\n") + 1
            end = _func_end(raw, ln)
            if not end:
                continue
            size = end - ln
            if size > max_lines:
                continue
            code = "\n".join(raw[ln - 1:end])
            rel = p.relative_to(src).as_posix()
            units.append({"file": rel, "line": ln, "name": name,
                          "code": code})
    return units


# ══════════════════════════════════════════════════════════════════
# 4. Prompt 模板
# ══════════════════════════════════════════════════════════════════

_SYSTEM_PROMPT = """你是 C++ 编码规范审查员。你的任务：按给定规范条款检查代码片段，
只判断条款涉及的语义、设计意图、主观质量问题。要求：
1. 严格按输出 JSON 格式，不要输出额外文字
2. 不确定时 hit=false，不要勉强（宁缺毋滥）
3. 每条 finding 必须带 confidence（高/中/低）
4. 只报告真实问题，不编造"""


def build_batch_prompt(clauses: list, units: list) -> str:
    """构造一批次的 prompt。"""
    clause_lines = "\n".join(
        "%d. %s（%s）：%s" % (i + 1, c["no"], c["level"], c["text"])
        for i, c in enumerate(clauses))
    unit_blocks = []
    for u in units:
        unit_blocks.append(
            "--- 单元: %s 函数 %s (行 %d) ---\n%s"
            % (u["file"], u["name"], u["line"], u["code"]))
    return (
        "请检查以下代码片段，依据条款逐条判定：\n\n"
        "【规范条款】\n%s\n\n"
        "【代码片段】\n%s\n\n"
        "【输出格式】\n"
        '{"findings": [{"clause": "YB-No.80", "hit": true, '
        '"file": "src/a.cpp", "line": 31, '
        '"reason": "判断依据说明", "confidence": "中"}]}'
        % (clause_lines, "\n".join(unit_blocks)))


# ══════════════════════════════════════════════════════════════════
# 5. 结果解析与容错
# ══════════════════════════════════════════════════════════════════

def parse_response(text: str) -> list:
    """提取 JSON findings；失败返回 []（由调用方决定重试）。"""
    if not text:
        return []
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return []
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    findings = data.get("findings", []) if isinstance(data, dict) else []
    out = []
    for f in findings:
        if not isinstance(f, dict):
            continue
        clause = f.get("clause", "")
        hit = f.get("hit")
        if not clause or not hit:
            continue
        out.append({
            "clause": clause,
            "hit": True,
            "file": f.get("file", ""),
            "line": int(f.get("line", 0) or 0),
            "reason": f.get("reason", ""),
            "confidence": f.get("confidence", "低"),
        })
    return out


# ══════════════════════════════════════════════════════════════════
# 6. SDK 封装（部署机才可用；本机降级）
# ══════════════════════════════════════════════════════════════════

def sdk_available() -> bool:
    """探测 Copilot SDK 是否可用（不阻塞）。"""
    return HAS_SDK


def _client_runtime_path():
    """打包态返回内置 runtime 路径；源码态返回 None（SDK 自带/系统路径）。"""
    if getattr(sys, "frozen", False):
        runtime = Path(getattr(sys, "_MEIPASS", "")) / "runtime" / "copilot.exe"
        return runtime if runtime.is_file() else None
    return None


def _client_kwargs(cfg: dict) -> dict:
    """构造 CopilotClient 参数。打包态自动带上内置 copilot.exe runtime。"""
    cop = cfg["copilot"]
    kwargs = {
        "working_directory": cop["working_directory"],
        "github_token": cop["github_token"],
        "use_logged_in_user": cop["use_logged_in_user"],
        "base_directory": cop["base_directory"],
        "log_level": "warning",
    }
    # 打包态（PyInstaller）：runtime 在 sys._MEIPASS/runtime/copilot.exe
    runtime = _client_runtime_path()
    if runtime is not None:
        try:
            from copilot import RuntimeConnection
            kwargs["connection"] = RuntimeConnection.for_stdio(
                path=str(runtime))
        except Exception:
            pass
    return kwargs


def probe_sdk() -> dict:
    """轻量探测：SDK 可导入 + 认证配置有效。返回 {ok, reason}。

    - GitHub 模式（use_logged_in_user / github_token）：
      调 list_models 验证登录态
    - BYOK 模式（provider.type=openai/azure/anthropic）：
      跳过 list_models（那是 GitHub 专属），直接验证配置有 base_url/api_key
    """
    if not HAS_SDK:
        return {"ok": False,
                "reason": "未安装 github-copilot-sdk（部署机需 pip install）"}
    try:
        cfg = load_ai_config()
        prov = cfg["copilot"]["model"].get("provider") or {}
        ptype = prov.get("type", "github")
        if ptype == "github":
            if not (cfg["copilot"].get("use_logged_in_user")
                    or cfg["copilot"].get("github_token")):
                return {"ok": False,
                        "reason": "GitHub 模式需要 use_logged_in_user=true 或 github_token"}
            client = CopilotClient(**_client_kwargs(cfg))
            models = asyncio.run(_list_models(client))
            if not models:
                return {"ok": False,
                        "reason": "list_models 返回空（未登录或 token 无效）"}
            return {"ok": True, "reason": "", "models": len(models)}
        # BYOK：校验必填字段
        if not prov.get("base_url"):
            return {"ok": False,
                    "reason": "provider.base_url 缺失（BYOK 必需）"}
        if not (prov.get("api_key") or prov.get("bearer_token")):
            return {"ok": False,
                    "reason": "provider.api_key/bearer_token 缺失（BYOK 必需）"}
        return {"ok": True, "reason": "", "mode": ptype}
    except Exception as exc:
        return {"ok": False, "reason": str(exc)[:200]}


async def _list_models(client) -> list:
    try:
        await client.start()
        return await client.list_models()
    finally:
        with suppress(Exception):
            await client.stop()


from contextlib import suppress  # noqa: E402


async def _run_one_batch(client, session_kwargs, prompt: str, log=None) -> str:
    """单批次：新建 session → 发 prompt → 收结果 → 销毁。"""
    session = await client.create_session(**session_kwargs)
    last = {"text": ""}

    def on_event(event):
        try:
            if isinstance(getattr(event, "data", None), AssistantMessageData):
                last["text"] = getattr(event, "data", "").content or ""
        except Exception:
            pass

    session.on(on_event)
    await session.send(prompt)
    # 等待结果：轮询 last 直到非空或超时
    timeout = session_kwargs.get("response_timeout_seconds", 90)
    t0 = time.time()
    while time.time() - t0 < timeout:
        if last["text"]:
            break
        await asyncio.sleep(1)
    with suppress(Exception):
        await session.disconnect()
    if not last["text"] and log is not None:
        log.warn("AI 批次响应超时（%ds），返回空结果" % timeout)
    return last["text"]


# ══════════════════════════════════════════════════════════════════
# 7. 主流程：run_ai_review
# ══════════════════════════════════════════════════════════════════

def run_ai_review(src, out_dir, cfg, log, spec=None) -> dict:
    """执行 AI 语义审查。

    返回 {"ai_meta": {...}, "ai_findings": [...]}：
    - 无 SDK/未启用 → ai_meta.ok=False，ai_findings=[]
    - 成功 → ai_findings 为结构化结果
    不抛异常、不阻塞调用方。
    """
    ai_cfg = cfg.get("ai_check") or {}
    if not ai_cfg.get("enabled"):
        return {"ai_meta": {"ok": False, "skipped": True,
                            "reason": "ai_check.enabled=false"},
                "ai_findings": []}
    if not HAS_SDK:
        return {"ai_meta": {"ok": False,
                            "reason": "未安装 github-copilot-sdk"},
                "ai_findings": []}

    # 0. 详细环境信息（便于排查）
    log.info("AI SDK 可用；runtime: %s"
             % (str(_client_runtime_path()) or "未指定（SDK 自带）"))

    # 1. 自动生成审查范围
    try:
        clauses = generate_clause_list() and load_clauses()
    except Exception as exc:
        log.warn("生成未覆盖条款清单失败: %s" % exc)
        clauses = []
    if not clauses:
        return {"ai_meta": {"ok": True, "reason": "无未覆盖条款（全部已覆盖）"},
                "ai_findings": []}
    log.info("AI 审查范围：%d 条未覆盖条款（来自 spec_coverage.json grade=C）"
             % len(clauses))

    # 2. 切分代码
    units = split_units(Path(src), cfg)
    if not units:
        return {"ai_meta": {"ok": True, "reason": "无可审代码单元"},
                "ai_findings": []}

    # 3. 分批 + 并发
    batch_size = ai_cfg.get("batch_size", 8)
    concurrency = ai_cfg.get("max_concurrency", 3)
    batches = [units[i:i + batch_size]
               for i in range(0, len(units), batch_size)]
    log.info("AI 审查：%d 条未覆盖条款，%d 个函数单元，%d 批（并发 %d）"
             % (len(clauses), len(units), len(batches), concurrency))

    cop = cfg["copilot"]
    client_kwargs = _client_kwargs(cfg)
    session_kwargs = {
        "model": cop["model"]["name"] or "claude-sonnet-4-20250514",
        "working_directory": cop["working_directory"],
        "streaming": False,
    }
    sp = cop["agent"].get("system_prompt") or _SYSTEM_PROMPT
    session_kwargs["system_message"] = {
        "mode": cop["agent"].get("system_prompt_mode", "append"),
        "content": sp,
    }
    if cop["model"].get("reasoning_effort"):
        session_kwargs["reasoning_effort"] = cop["model"]["reasoning_effort"]
    prov = cop["model"].get("provider") or {}
    if prov.get("type") != "github":
        # BYOK：对齐 nlp_worker 的 to_sdk()，只传非空字段
        sdk_prov = {"type": prov["type"], "base_url": prov["base_url"]}
        for k in ("api_key", "bearer_token", "wire_api", "transport",
                  "model_id", "wire_model", "max_prompt_tokens",
                  "max_output_tokens"):
            v = prov.get(k)
            if v:
                sdk_prov[k] = v
        if prov.get("headers"):
            sdk_prov["headers"] = prov["headers"]
        if prov.get("azure_api_version"):
            sdk_prov["azure"] = {"api_version": prov["azure_api_version"]}
        session_kwargs["provider"] = sdk_prov

    async def _run():
        client = CopilotClient(**client_kwargs)
        await client.start()
        sem = asyncio.Semaphore(concurrency)

        async def _work(idx, batch):
            async with sem:
                t0b = time.time()
                log.info("AI 审查批次 %d/%d 开始（%d 个单元）..."
                         % (idx + 1, len(batches), len(batch)))
                prompt = build_batch_prompt(clauses, batch)
                text = await _run_one_batch(client, session_kwargs, prompt, log)
                findings = parse_response(text)
                # 每批完成即打进度日志（避免长时间无输出像卡死）
                log.info("AI 审查批次 %d/%d 完成：%d 条初步建议（耗时 %.0fs）"
                         % (idx + 1, len(batches), len(findings),
                            time.time() - t0b))
                return findings

        results = await asyncio.gather(
            *[_work(i, b) for i, b in enumerate(batches)])
        with suppress(Exception):
            await client.stop()
        return [f for r in results for f in r]

    try:
        findings = asyncio.run(_run())
    except Exception as exc:
        return {"ai_meta": {"ok": False, "reason": str(exc)[:200]},
                "ai_findings": []}

    # 置信度过滤
    thr = ai_cfg.get("confidence_threshold", "低")
    _ORDER = {"高": 0, "中": 1, "低": 2}
    keep = [f for f in findings
            if _ORDER.get(f.get("confidence"), 2) <= _ORDER.get(thr, 2)]
    log.ok("AI 审查完成：%d 条建议（置信度过滤后 %d 条）"
           % (len(findings), len(keep)))
    return {"ai_meta": {"ok": True, "findings": len(keep),
                        "clauses": len(clauses), "units": len(units)},
            "ai_findings": keep}
