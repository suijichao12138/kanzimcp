@echo off
rem ============================================================
rem  Build KzMCPChatPlugin (Kanzi Studio plugin) - one click
rem  Usage: double-click build.bat or run from command line
rem  Output: bin\Release\KzMCPChatPlugin.dll (ILRepack merged, single DLL)
rem          + bin\Release\PluginInterface.dll (Kanzi plugin interface)
rem  Requires: .NET SDK (net48 + Windows Desktop support)
rem  NuGet deps auto-restored; ILRepack.MSBuild.Task merges at build
rem ============================================================
setlocal EnableDelayedExpansion

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo.
echo [1/5] Check .NET SDK ...
where dotnet >nul 2>nul
if errorlevel 1 (
    echo ERROR: dotnet not found. Install .NET SDK first.
    echo https://dotnet.microsoft.com/download
    pause
    exit /b 1
)
dotnet --version

echo.
echo [2/5] NuGet restore ...
dotnet restore "KzMCPChatPlugin.csproj"
if errorlevel 1 (
    echo ERROR: NuGet restore failed.
    pause
    exit /b 1
)

echo.
echo [3/5] Build Release ...
dotnet build "KzMCPChatPlugin.csproj" -c Release -v m
if errorlevel 1 (
    echo ERROR: build failed. See output above.
    pause
    exit /b 1
)

echo.
echo [4/5] ILRepack merge dependencies ...
set OUT_DIR=%SCRIPT_DIR%bin\Release
if not exist "%OUT_DIR%" (
    echo ERROR: output dir not found: %OUT_DIR%
    pause
    exit /b 1
)

rem Use project-bundled ILRepack 2.0.35 (fixes WPF Win32 resources crash of 2.0.13)
set ILREPACK=%SCRIPT_DIR%libs\ILRepack.exe
if not exist "%ILREPACK%" (
    echo WARN: ilrepack.exe not found at %ILREPACK%
    echo       Will skip merging. Plugin DLL will need deps beside it.
    goto collect
)

rem Build merge arg list: merge only app deps (Microsoft.Extensions.*, OpenAI, System.ClientModel)
rem Skip: our plugin, PluginInterface, Microsoft.Build.* (MSBuild runtime), System.* core libs, Microsoft.Bcl.*
set MERGE_ARGS=
for %%f in ("%OUT_DIR%\*.dll") do (
    set SKIP=0
    if /I "%%~nxf"=="KzMCPChatPlugin.dll" set SKIP=1
    if /I "%%~nxf"=="PluginInterface.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Framework.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Utilities.Core.dll" set SKIP=1
    if /I "%%~nxf"=="System.Memory.dll" set SKIP=1
    if /I "%%~nxf"=="System.Buffers.dll" set SKIP=1
    if /I "%%~nxf"=="System.Numerics.Vectors.dll" set SKIP=1
    if /I "%%~nxf"=="System.Runtime.CompilerServices.Unsafe.dll" set SKIP=1
    if /I "%%~nxf"=="System.Threading.Tasks.Extensions.dll" set SKIP=1
    if /I "%%~nxf"=="System.Text.Encodings.Web.dll" set SKIP=1
    if /I "%%~nxf"=="System.Diagnostics.DiagnosticSource.dll" set SKIP=1
    if !SKIP!==0 set MERGE_ARGS=!MERGE_ARGS! "%%~f"
)

rem Merge into plugin DLL (internalize deps, lib dir = output)
"%ILREPACK%" /out:"%OUT_DIR%\KzMCPChatPlugin.dll" /internalize /lib:"%OUT_DIR%" "%OUT_DIR%\KzMCPChatPlugin.dll"!MERGE_ARGS!
if errorlevel 1 (
    echo ERROR: ILRepack merge failed.
    pause
    exit /b 1
)

rem Clean intermediate dependency DLLs (keep plugin + PluginInterface only)
for %%f in ("%OUT_DIR%\*.dll") do (
    if /I not "%%~nxf"=="KzMCPChatPlugin.dll" if /I not "%%~nxf"=="PluginInterface.dll" (
        del "%%f" >nul 2>nul
    )
)

:collect
echo.
echo [5/5] Collect output ...
if not exist "%SCRIPT_DIR%PluginInterface.dll" (
    echo WARN: PluginInterface.dll missing in source dir (build dependency).
    echo       Get it from Kanzi SDK and place next to this script.
) else (
    copy /y "%SCRIPT_DIR%PluginInterface.dll" "%OUT_DIR%\PluginInterface.dll" >nul
)

echo.
echo ============================================
echo  BUILD OK!
echo  Output: %OUT_DIR%
echo  Plugin : KzMCPChatPlugin.dll (deps merged)
echo ============================================
echo.
pause
endlocal
