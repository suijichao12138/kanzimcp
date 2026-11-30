# -*- mode: python ; coding: utf-8 -*-
"""cppCheck.spec — PyInstaller onedir 打包配置（对齐 nlp_worker portable 结构）

产物：dist/cppCheck/ 目录（onedir，与 nlp_worker 一致）：
    dist/cppCheck/
        cppCheck.exe
        _internal/                 ← SDK 包 + 数据 + runtime
            runtime/copilot.exe    ← Copilot CLI runtime（外置，不塞进 exe 本体）
            config/  data/  tools/

打包要点：
  1. onedir 模式：exe 本体小，SDK/数据/runtime 都在 _internal/，部署时整个目录拷贝
  2. config/ data/ tools/ 进 _internal/（--add-data）
  3. Copilot runtime（copilot.exe）通过 binaries 进 _internal/runtime/
  4. github-copilot-sdk Python 包进 _internal/（collect_all）
"""
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules, collect_all, copy_metadata

BASE = Path(SPECPATH).resolve()

# Copilot runtime（完整目录，对齐 nlp_worker）：
#   1) 优先用 build.cmd 缓存的 tools/_internal/runtime/
#   2) 其次用户/构建机已放置的 build/copilot-runtime/（nlp_worker 同款）
#   3) 或环境变量 COPILOT_RUNTIME_BUNDLE / COPILOT_RUNTIME_SOURCE 指定
# 均不存在时跳过（--ai 功能不可用，不影响其他静态检查）。
import os as _os
from PyInstaller.utils.hooks import collect_all, copy_metadata, collect_submodules, collect_data_files

_runtime_bundle = None
for _cand in (
    BASE / "tools" / "_internal" / "runtime",
    BASE / "build" / "copilot-runtime",
):
    if _cand.is_dir() and (_cand / "copilot.exe").is_file():
        _runtime_bundle = _cand
        break
if _runtime_bundle is None:
    _b = _os.environ.get("COPILOT_RUNTIME_BUNDLE", "")
    if _b and Path(_b).is_dir():
        _runtime_bundle = Path(_b)
if _runtime_bundle is None:
    _s = _os.environ.get("COPILOT_RUNTIME_SOURCE", "")
    if _s:
        _src_path = Path(_s)
        if not _src_path.is_file():
            raise SystemExit("COPILOT_RUNTIME_SOURCE 指向的文件不存在: %s" % _s)
        _runtime_bundle = _src_path.parent

# ── 数据文件：把整个工具目录打进去 ──
datas = []

for sub in ("config", "data"):
    src = BASE / sub
    if src.exists():
        datas.append((str(src), sub))

# tools 目录包含 cppcheck（29MB）和 pylibs（119MB）
tools = BASE / "tools"
if tools.exists():
    datas.append((str(tools), "tools"))

# Copilot SDK 打包（存在时）
_copilot_datas, _copilot_binaries, _copilot_hiddenimports = collect_all("copilot")
datas += list(_copilot_datas) + list(copy_metadata("github-copilot-sdk"))
binaries = list(_copilot_binaries)

# Copilot runtime 完整目录（copilot.exe + dpapi.node + msalruntime.dll + runtime.node 等，
# 缺一不可；对齐 nlp_worker 的 COPILOT_RUNTIME_BUNDLE 方式整体打包到 _internal/runtime/）
if _runtime_bundle is not None:
    datas.append((str(_runtime_bundle), "runtime"))

hiddenimports = collect_submodules("codescan") + [
    # flawfinder 依赖 xml.sax.saxutils（标准库，需显式声明）
    "xml", "xml.sax", "xml.sax.saxutils",
    # lizard 的依赖
    "lizard", "lizard_core", "lizard_core.cli", "lizard_ext", "lizard_languages",
    "pygments", "pygments.lexers", "pygments.styles",
    "json", "zipfile", "hashlib", "subprocess", "csv", "io",
] + list(_copilot_hiddenimports) + ["pydantic_core._pydantic_core", "yaml._yaml"]

a = Analysis(
    [str(BASE / "run.py")],
    pathex=[str(BASE), str(BASE / "tools" / "pylibs")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 排除用不到的重型库，减小体积
    excludes=[
        "tkinter", "matplotlib", "numpy", "pandas", "PIL",
        "scipy", "IPython", "pytest", "setuptools", "pip",
        "pydoc", "doctest",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="cppCheck",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                 # 不对 tools 里的 exe 做 upx，避免损坏
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,              # 需要控制台输出，deployer 要读进度
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
    contents_directory="_internal",
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="cppCheck",
)
