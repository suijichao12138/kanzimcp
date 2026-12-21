@echo off
rem ============================================================
rem  kanzi_ai_bridge start script (run on deploy machine)
rem  connect official Kanzi AI Assistant MCP to relay gateway
rem ============================================================
rem Edit the three parameters below:
set MCP_PORT=18080
set RELAY=ws://10.10.118.152:58080
set USER=suijichao

cd /d %~dp0
python kanzi_ai_bridge.py --mcp-port %MCP_PORT% --relay %RELAY% --user %USER% --log-file kanzi_ai_bridge.log
pause
