#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mcp 包 — kanzi-deployer 的 MCP Server（Streamable HTTP，双角色）

- /mcp/admin  管理连接：升级/部署/重启/配置/设置/工具部署/编译产物/技能/日志
- /mcp/tools  用户连接：使用部署好的工具（代码检查）+ 下载已编译产物

纯 Python 标准库实现（延续 deployer 零依赖哲学）。
"""
from . import registry          # noqa: F401  工具注册表
from . import tools_admin       # noqa: F401  注册 admin 工具
from . import tools_user        # noqa: F401  注册 user 工具
from . import transport         # noqa: F401  HTTP 传输层（挂在 web/server.py 上）
