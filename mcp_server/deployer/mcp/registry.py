#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""registry.py — MCP 工具注册表

每个工具 = 一个注册项：角色（admin/user）+ 名称 + 描述 + JSON Schema 入参 + 处理函数。
tools/list 按当前连接角色过滤；后续新增工具只需 register() 一个函数，协议层零改动。
"""


class Tool:
    def __init__(self, role: str, name: str, description: str,
                 input_schema: dict, handler, long_task: bool = False):
        self.role = role                # "admin" | "user" | "both"（两边都可见）
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.handler = handler          # fn(ctx, args, identity) -> dict
        self.long_task = long_task      # 长任务：返回 task_id，客户端轮询

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


_TOOLS: list = []
_INDEX: dict = {}


def register(role: str, name: str, description: str,
             input_schema: dict, handler, long_task: bool = False) -> Tool:
    """注册一个工具。handler 签名：handler(ctx, args, identity) -> dict。

    identity: 当前请求认证身份（"admin" / 用户名 / "web"），供任务 owner 隔离。
    """
    t = Tool(role, name, description, input_schema, handler, long_task)
    _TOOLS.append(t)
    _INDEX[name] = t
    return t


def list_for(role: str) -> list:
    """返回某角色可见的工具列表（MCP tools/list 用）。role="both" 两边都可见。"""
    return [t.to_dict() for t in _TOOLS if t.role in (role, "both")]


def get(name: str) -> Tool | None:
    return _INDEX.get(name)
