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
echo [1/6] Check .NET SDK ...
where dotnet >nul 2>nul
if errorlevel 1 (
    echo ERROR: dotnet not found. Install .NET SDK first.
    echo https://dotnet.microsoft.com/download
    pause
    exit /b 1
)
dotnet --version

echo.
echo [2/6] Clean old build artifacts ...
if exist "%SCRIPT_DIR%obj" (
    rmdir /s /q "%SCRIPT_DIR%obj" >nul 2>nul
)
if exist "%SCRIPT_DIR%bin" (
    rmdir /s /q "%SCRIPT_DIR%bin" >nul 2>nul
)
echo Cleaned obj/ and bin/

echo.
echo [3/6] NuGet restore ...
dotnet restore "KzMCPChatPlugin.csproj"
if errorlevel 1 (
    echo ERROR: NuGet restore failed.
    pause
    exit /b 1
)

echo.
echo [4/6] Build Release ...
dotnet build "KzMCPChatPlugin.csproj" -c Release -v m
if errorlevel 1 (
    echo ERROR: build failed. See output above.
    pause
    exit /b 1
)

echo.
echo [5/6] ILRepack merge dependencies ...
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

rem Merge ALL dependency DLLs into plugin (matching the known-good 101 merge_list:
rem System.* / Microsoft.Bcl.* / Microsoft.Extensions.* / OpenAI all get internalized,
rem because Kanzi Studio runs on .NET Framework 4.8 which lacks these newer libs).
rem Skip only: our plugin output, PluginInterface (Kanzi-provided), Microsoft.Build.* (MSBuild runtime).
set MERGE_ARGS=
for %%f in ("%OUT_DIR%\*.dll") do (
    set SKIP=0
    if /I "%%~nxf"=="KzMCPChatPlugin.dll" set SKIP=1
    if /I "%%~nxf"=="PluginInterface.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Framework.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Utilities.Core.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Tasks.Core.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.Engine.dll" set SKIP=1
    if /I "%%~nxf"=="Microsoft.Build.dll" set SKIP=1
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
    set KEEP=0
    if /I "%%~nxf"=="KzMCPChatPlugin.dll" set KEEP=1
    if /I "%%~nxf"=="PluginInterface.dll" set KEEP=1
    if !KEEP!==0 (
        del "%%f" >nul 2>nul
    )
)

:collect
echo.
echo [6/6] Collect output ...
if not exist "%SCRIPT_DIR%PluginInterface.dll" (
    echo WARN: PluginInterface.dll missing in source dir - build dependency.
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
