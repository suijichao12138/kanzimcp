#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""envcheck.py — 环境检测（Python / PyInstaller / git）

首次部署前必须确认这些工具可用；缺什么要明确报出来，供页面红字提示。
"""
import shutil
import subprocess
import sys

CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def _probe(cmd: list[str], timeout: int = 15) -> tuple[bool, str]:
    """跑一个命令看是否可用，返回 (是否成功, 版本/错误信息)。"""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace",
                           creationflags=CREATE_NO_WINDOW)
        if p.returncode == 0:
            first = (p.stdout or p.stderr or "").strip().splitlines()
            return True, first[0] if first else "ok"
        return False, (p.stderr or p.stdout or "").strip()[:200]
    except FileNotFoundError:
        return False, "未找到命令"
    except subprocess.TimeoutExpired:
        return False, "执行超时"
    except Exception as e:                                  # noqa: BLE001
        return False, str(e)[:200]


def check_all(python_exe: str = "python", pyinstaller: str = "pyinstaller") -> dict:
    """检查全部依赖，返回逐项结果 + 汇总是否可以编译。

    {
      "ok": bool,               # 是否具备编译条件
      "items": [
        {"name": "Python", "ok": bool, "detail": "...", "required": bool},
        ...
      ]
    }
    """
    items = []

    # ── Python ──
    ok, detail = _probe([python_exe, "--version"])
    items.append({"name": "Python", "ok": ok, "detail": detail, "required": True})

    # ── PyInstaller ──
    ok2, detail2 = _probe([pyinstaller, "--version"])
    if not ok2:
        # 退一步：python -m PyInstaller
        ok2, detail2 = _probe([python_exe, "-m", "PyInstaller", "--version"])
        if ok2:
            detail2 = f"(via python -m PyInstaller) {detail2}"
    items.append({"name": "PyInstaller", "ok": ok2, "detail": detail2, "required": True})

    # ── git ──
    ok3, detail3 = _probe(["git", "--version"])
    items.append({"name": "git", "ok": ok3, "detail": detail3, "required": True})

    # ── http 组件 Python 包依赖（知识库 BGE-M3 / onnxruntime / tokenizers）──
    # 这些是最近新增的运行时依赖，pyinstaller 编译时不校验版本，缺了/版本错
    # 会编译成功但运行时直接崩（如 tokenizers 1.x 移除了 encode API）。
    # 一键部署前必须确认编译机 python 具备，否则 http exe 打包后不可用。
    ok4, detail4 = _probe([python_exe, "-c",
                           "import onnxruntime; print(onnxruntime.__version__)"])
    items.append({"name": "onnxruntime", "ok": ok4,
                  "detail": f"{detail4}" if ok4 else detail4, "required": True})

    ok5, detail5 = _probe([python_exe, "-c", "import numpy; print(numpy.__version__)"])
    items.append({"name": "numpy", "ok": ok5,
                  "detail": f"{detail5}" if ok5 else detail5, "required": True})

    # tokenizers：必须可导入且版本 < 1.0（1.x 移除了 encode/encode_batch API，知识库必崩）
    ok6, detail6 = _probe([python_exe, "-c",
                           "import tokenizers; print(tokenizers.__version__)"])
    tk_ok = ok6
    tk_detail = detail6
    if ok6:
        try:
            ver = detail6.strip()
            major = int(ver.split(".")[0])
            if major >= 1:
                tk_ok = False
                tk_detail = f"{ver} 不兼容：tokenizers 1.x 移除了 encode/encode_batch API（知识库必崩），请降级 pip install tokenizers==0.21.1"
        except Exception:                                   # noqa: BLE001
            tk_ok = False
            tk_detail = f"版本无法解析: {detail6}"
    items.append({"name": "tokenizers(<1.0)", "ok": tk_ok, "detail": tk_detail,
                  "required": True})

    # 必需项全通过才算具备编译条件
    ready = all(i["ok"] for i in items if i["required"])
    return {"ok": ready, "items": items}


def which(cmd: str) -> str | None:
    return shutil.which(cmd)
