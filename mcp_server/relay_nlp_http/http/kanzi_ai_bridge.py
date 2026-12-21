#!/usr/bin/env python3
"""
kanzi_ai_bridge.py —— 官方 Kanzi AI Assistant MCP 桥接工具（部署机运行）

把官方 AI Assistant 的本地 MCP 端点（http://localhost:<port>/mcp/）转发到
咱们的 relay 中继，使网关/AI 侧可以像调用 Kanzi 插件一样调用官方工具。

网络模型（满足"部署机只能出站"）：
  部署机: 官方 AI MCP (localhost) ←→ 本桥 (relay ws client) ——→ relay 网关

用法（部署机）：
  python kanzi_ai_bridge.py --mcp-port 8765 --relay ws://192.168.1.100:58080 --user suijichao
  可选:
    --mcp-host 127.0.0.1         官方 MCP 监听地址（默认 127.0.0.1）
    --mcp-path /mcp/             官方 MCP 路径（默认 /mcp/）
    --log-file kanzi_ai_bridge.log   日志文件（默认仅控制台）

依赖：python3 + websockets（部署机 Python 环境，同 relay/nlp_worker 依赖）
"""
import argparse
import asyncio
import json
import logging
import os
import signal
import sys

# 复用 http/official_mcp.py 的官方 MCP HTTP 客户端（会话管理/失效重连）
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "http"))
from official_mcp import OfficialMcpHttpClient, KANZI_API_MCP_URL  # noqa: E402

log = logging.getLogger("kanzi-ai-bridge")

HEARTBEAT_INTERVAL = 15.0   # relay 侧有超时清理，桥定期发 ping 保持
RECONNECT_DELAY = 5.0


class AiBridge:
    def __init__(self, relay_url: str, user: str, mcp_client: OfficialMcpHttpClient):
        self.relay_url = relay_url      # ws://host:58080/<user>
        self.user = user
        self.mcp = mcp_client           # 官方 AI MCP 客户端
        self.ws = None
        self.running = True
        # ★ 执行状态跟踪（对齐插件 KzMCPServerClient）：
        #   正在执行的官方 MCP 请求 id，供 kz_health 回填 → 网关动态判定"该等还是秒级 fail"
        self._active_request_id = None

    # ── relay 连接（与 Kanzi 插件同协议：首条消息 role=server）──
    async def _connect(self) -> None:
        import websockets
        url = f"{self.relay_url.rstrip('/')}/{self.user}"
        log.info(f"🔌 连接 relay: {url} (角色 server)")
        self.ws = await websockets.connect(url, ping_interval=None)
        auth = json.dumps({"role": "server", "name": self.user})
        await self.ws.send(auth)
        reply = await asyncio.wait_for(self.ws.recv(), timeout=10)
        log.info(f"✅ relay 握手: {reply[:120]}")

    async def _reconnect_loop(self):
        while self.running:
            try:
                await self._connect()
                await self._serve()
            except Exception as e:
                log.warning(f"⚠️ 连接中断: {e}")
            finally:
                self.ws = None
            if not self.running:
                break
            await asyncio.sleep(RECONNECT_DELAY)

    # ── 消息服务 ──
    async def _serve(self):
        import websockets
        heartbeat_task = asyncio.create_task(self._heartbeat())
        try:
            async for raw in self.ws:
                try:
                    req = json.loads(raw)
                except json.JSONDecodeError:
                    log.warning(f"❌ 非 JSON 消息: {raw[:80]}")
                    continue
                resp = await self._handle(req)
                if resp is not None:
                    await self.ws.send(json.dumps(resp, ensure_ascii=False))
        except websockets.ConnectionClosed:
            log.warning("🔌 relay 连接关闭")
        finally:
            heartbeat_task.cancel()

    async def _heartbeat(self):
        while True:
            await asyncio.sleep(HEARTBEAT_INTERVAL)
            try:
                await self.ws.send(json.dumps({"jsonrpc": "2.0", "id": "hb",
                                               "method": "ping", "params": {}}))
            except Exception:
                return

    # ── JSON-RPC 处理 ──
    async def _handle(self, req: dict):
        method = req.get("method", "")
        req_id = req.get("id")
        log.info(f"📩 收到请求: {method} (id={req_id})")
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": "pong"}
        if method == "initialize":
            # 与插件一致：直接返回固定握手信息（不必转发官方，官方 sid 由
            # OfficialMcpHttpClient 内部管理，客户端不需要知道）
            return {"jsonrpc": "2.0", "id": req_id, "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "serverInfo": {"name": "KanziAIAssistant MCP", "version": "1.5.0"}
            }}
        if method == "notifications/initialized":
            return None
        if method == "tools/list":
            try:
                r = await self.mcp.list_tools()
                return {"jsonrpc": "2.0", "id": req_id, "result": r}
            except Exception as e:
                # ★ 不能回 JSON-RPC error：网关会 fallback 到本地 kz_* TOOLS 表，
                #   导致 Copilot 误以为 3.9.9 插件在线（版本探测误判）。
                #   回空工具列表（带 result）→ 网关原样返回 → Copilot 知道官方 MCP 不可用。
                log.warning(f"⚠️ 官方 MCP 不可用: {e}")
                return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": []}}
        if method == "tools/call":
            params = req.get("params", {})
            name = params.get("name", "")
            args = params.get("arguments", {}) or {}
            # kz_health 是网关喂狗探活：直接回健康状态，不转发官方 MCP（官方无此工具）
            # ★ 返回格式对齐插件（文本 content，网关 _parse_health 从 text 里提取
            #   active_request_id，据此判断"桥在执行长任务 → 继续等"）：
            if name == "kz_health":
                cur = self._active_request_id
                busy = cur is not None
                text = (
                    f"✅ 连接正常\n"
                    f"  ok: true\n"
                    f"  busy: {busy}\n"
                    f"  active_request_id: {(cur or 'null')}\n"
                    f"  引擎: Kanzi AI Assistant 桥接")
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "content": [{"type": "text", "text": text}]
                }}
            # 普通工具：转发官方 MCP（同步等结果，期间 active_request_id 置位供喂狗）
            self._active_request_id = str(req_id) if req_id is not None else ""
            try:
                r = await self.mcp.call_raw(name, args)
                # ★ 对齐插件：成功回 result.content；失败也回 result（带 isError），
            #   而不是 JSON-RPC error——网关/Copilot 两侧都按 result 处理，
            #   且 isError 标记让 Copilot 明确知道"调用了但执行失败"。
                if isinstance(r, dict) and "content" in r:
                    return {"jsonrpc": "2.0", "id": req_id, "result": r}
                # 官方返回可能直接是 result（部分工具）——包装成统一 content 格式
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "content": [{"type": "text",
                                  "text": json.dumps(r, ensure_ascii=False)}]
                }}
            except Exception as e:
                return {"jsonrpc": "2.0", "id": req_id, "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": f"❌ {e}"}]
                }}
            finally:
                self._active_request_id = None
        log.warning(f"❓ 未知方法: {method}")
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": "Method not found"}}

    async def run(self):
        await self._reconnect_loop()


def main():
    ap = argparse.ArgumentParser(description="Kanzi AI Assistant MCP 桥接工具")
    ap.add_argument("--mcp-port", type=int, required=True, help="官方 AI Assistant MCP 端口")
    ap.add_argument("--relay", required=True, help="relay 地址, 如 ws://192.168.1.100:58080")
    ap.add_argument("--user", required=True, help="用户名(通道名), 与 Kanzi 插件相同")
    ap.add_argument("--mcp-host", default="localhost", help="官方 MCP 地址(默认 localhost——Kestrel/IIS 的 Host 校验只认 localhost, 用 127.0.0.1 会被 400 Invalid Hostname 拒绝)")
    ap.add_argument("--mcp-path", default="/mcp/", help="官方 MCP 路径(默认 /mcp/)")
    ap.add_argument("--log-file", default=None, help="日志文件路径")
    args = ap.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[logging.StreamHandler()] + (
            [logging.FileHandler(args.log_file, encoding="utf-8")] if args.log_file else []),
    )

    mcp_url = f"http://{args.mcp_host}:{args.mcp_port}{args.mcp_path}"
    # ★ 官方 AI Assistant 本地 MCP：复用 session（fresh_each_call=False）+ 完整握手
    #   （_init 已补发 notifications/initialized，v7）。不要每次调用都 initialize——
    #   官方 server 有 session 数量限制（"Session limit reached"），频繁 initialize
    #   会导致新 session 被拒（initialize 未返回 Mcp-Session-Id）。
    mcp = OfficialMcpHttpClient("kanzi-ai-assistant", mcp_url, fresh_each_call=False)
    bridge = AiBridge(args.relay, args.user, mcp)

    log.info(f"🚀 Kanzi AI Assistant 桥接启动")
    log.info(f"   官方 MCP: {mcp_url}")
    log.info(f"   relay:    {args.relay} 用户: {args.user}")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, lambda: bridge.__setattr__("running", False))
        except Exception:
            pass
    try:
        loop.run_until_complete(bridge.run())
    except KeyboardInterrupt:
        log.info("已退出")
    finally:
        loop.close()


if __name__ == "__main__":
    main()
