#!/usr/bin/env python3
"""
relay_link_probe.py —— relay 链路探测（部署机运行）

模拟网关的 client 连接，直接连 relay 通道发请求，验证：
1. relay 是否在线
2. 通道里 server 槽（桥/插件）是否在线
3. 请求能否转发到 server 并收到响应

用法：python relay_link_probe.py --relay ws://10.10.118.152:58080 --user suijichao
"""
import argparse
import asyncio
import json
import sys


async def main(relay_url: str, user: str):
    import websockets
    url = f"{relay_url.rstrip('/')}/{user}"
    print(f"🔌 连接 relay: {url} (角色 client)")
    try:
        ws = await websockets.connect(url, ping_interval=None, open_timeout=10)
    except Exception as e:
        print(f"❌ 连不上 relay: {e}")
        sys.exit(1)
    # 首条消息 role=client（与网关 RelayClient 相同）
    await ws.send(json.dumps({"role": "client", "name": user}))
    try:
        reply = await asyncio.wait_for(ws.recv(), timeout=5)
        print(f"✅ relay 握手: {reply[:150]}")
    except asyncio.TimeoutError:
        print("❌ relay 无握手响应")
        sys.exit(1)

    # 发 tools/list
    print("📤 发送 tools/list ...")
    await ws.send(json.dumps({"jsonrpc": "2.0", "id": "probe-1", "method": "tools/list", "params": {}}))
    try:
        resp = await asyncio.wait_for(ws.recv(), timeout=15)
        print(f"📥 响应: {resp[:500]}")
        data = json.loads(resp)
        if "result" in data:
            tools = data["result"].get("tools", [])
            names = [t.get("name", "?") for t in tools]
            print(f"✅ server 在线! 工具数={len(tools)}")
            print(f"   工具: {names[:15]}{'...' if len(names) > 15 else ''}")
        elif "error" in data:
            print(f"❌ relay 回错误: {data['error'].get('message', data['error'])}")
            print("   → server 槽不在线（桥没连上/被顶替/relay 重启过）")
    except asyncio.TimeoutError:
        print("❌ 15s 无响应（server 在线但桥没回？）")
    await ws.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="relay 链路探测")
    ap.add_argument("--relay", required=True, help="relay 地址, 如 ws://10.10.118.152:58080")
    ap.add_argument("--user", required=True, help="用户名(通道名)")
    args = ap.parse_args()
    asyncio.run(main(args.relay, args.user))
