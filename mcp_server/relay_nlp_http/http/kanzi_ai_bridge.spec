# -*- mode: python ; coding: utf-8 -*-
# kanzi_ai_bridge.spec - PyInstaller build config
# Usage: pyinstaller --noconfirm --clean kanzi_ai_bridge.spec

a = Analysis(
    ['kanzi_ai_bridge.py'],
    pathex=['.'],
    # official_mcp.py is imported dynamically via sys.path.insert in the bridge,
    # so it MUST be listed here or the built exe fails with ModuleNotFoundError
    hiddenimports=['official_mcp'],
    datas=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='kanzi_ai_bridge',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
)
