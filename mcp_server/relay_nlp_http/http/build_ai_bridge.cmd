@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo [1/4] Checking Python environment...
set "PYTHON="
if exist "%CD%\.venv\Scripts\python.exe" set "PYTHON=%CD%\.venv\Scripts\python.exe"
if not defined PYTHON for /f "delims=" %%I in ('where python') do if not defined PYTHON set "PYTHON=%%I"
if not defined PYTHON (
  echo Python not found. Install Windows x64 Python first.
  exit /b 1
)
"%PYTHON%" -c "import sys; assert sys.platform=='win32' and sys.maxsize>2**32, 'Need 64-bit Windows Python'"
if errorlevel 1 exit /b 1
echo     Python: %PYTHON%

echo [2/4] Installing PyInstaller + websockets...
"%PYTHON%" -m pip install pyinstaller websockets
if errorlevel 1 exit /b 1

echo [3/4] Cleaning old artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [4/4] Building with PyInstaller (spec includes official_mcp dependency)...
"%PYTHON%" -m PyInstaller --noconfirm --clean kanzi_ai_bridge.spec
if errorlevel 1 (
  echo BUILD FAILED!
  exit /b 1
)

echo.
echo Build OK: dist\kanzi_ai_bridge.exe
echo.
echo Usage:
echo   dist\kanzi_ai_bridge.exe --mcp-port 18080 --relay ws://10.10.118.152:58080 --user suijichao
pause
