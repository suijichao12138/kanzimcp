#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 kanzi-all-skills-intranet 的操作类 skill 转换成知识库版本化 md。

结构：
  versions/3.9.x/operations/<skill>.md      ← 3.9.x 插件模式操作知识
  versions/common/properties/<name>.md      ← 属性速查（properties-all/highfreq）
  versions/common/guides/<name>.md          ← 通用指引（tool-mapping、命名铁律等）
不动原 skill 文件（用户要求不修改之前的 skill）。
"""
import re
import shutil
from pathlib import Path

SRC = Path("/mnt/nas/kanzi/kanzi_mcp/kanzimcp/mcp_server/kanzi-all-skills-intranet")
KB = Path("/mnt/nas/kanzi/kanzi_mcp/kanzimcp/mcp_server/kanzi-knowledge")

# 操作类 skill → versions/3.9.x/operations
OPERATIONS = [
    "kanzi-alias", "kanzi-animation", "kanzi-asset-create", "kanzi-binding",
    "kanzi-data-source", "kanzi-layout", "kanzi-localization",
    "kanzi-material-brush", "kanzi-node-create", "kanzi-prefab",
    "kanzi-project-switch", "kanzi-prop-set", "kanzi-proptype",
    "kanzi-refresh", "kanzi-resource-create", "kanzi-resource-set",
    "kanzi-save-export", "kanzi-screenshot", "kanzi-shader",
    "kanzi-state-manager", "kanzi-textblock", "kanzi-transform",
    "kanzi-trigger",
]

# 属性速查 → versions/common/properties
PROPERTIES = ["kanzi-properties-all", "kanzi-properties-highfreq"]

# 通用指引 → versions/common/guides（手动收集，不自动转）
GUIDES = []


def strip_front_matter(text: str) -> str:
    """去掉 YAML front matter（--- 开头到第二个 ---）"""
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[2].lstrip("\n")
    return text


def strip_kb_first(text: str) -> str:
    """去掉「知识库优先」段落（2026-12-28 加的，入库后无意义）"""
    # 从 ## 🔍 知识库优先 到下一个 ## 前
    text = re.sub(r"## 🔍 知识库优先.*?(?=## |\Z)", "", text, flags=re.S)
    return text


def to_kb_doc(skill_name: str) -> tuple[str, str]:
    """返回 (输出相对路径, 文档内容)"""
    src = SRC / skill_name / "SKILL.md"
    raw = src.read_text(encoding="utf-8")
    body = strip_front_matter(raw)
    body = strip_kb_first(body)

    # 提取 description 做 front matter
    desc = ""
    m = re.search(r"description:\s*(.+)", raw)
    if m:
        desc = m.group(1).strip().strip('"').strip("'")

    if skill_name in OPERATIONS:
        out_dir = KB / "versions" / "3.9.x" / "operations"
        fm = f"""---
name: {skill_name}
version: 3.9.x
category: operations
mode: plugin
description: {desc}
---

"""
    elif skill_name in PROPERTIES:
        out_dir = KB / "versions" / "common" / "properties"
        fm = f"""---
name: {skill_name}
version: common
category: properties
description: {desc}
---

"""
    else:
        out_dir = KB / "versions" / "common" / "guides"
        fm = f"""---
name: {skill_name}
version: common
category: guides
description: {desc}
---

"""
    rel = out_dir.relative_to(KB)
    return str(rel / f"{skill_name}.md"), fm + body


def main():
    done = []
    for s in OPERATIONS + PROPERTIES:
        rel, content = to_kb_doc(s)
        out = KB / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
        done.append(rel)

    print(f"转换完成: {len(done)} 个 skill → 知识库")
    for d in done:
        print(f"  ✓ {d}")


if __name__ == "__main__":
    main()
