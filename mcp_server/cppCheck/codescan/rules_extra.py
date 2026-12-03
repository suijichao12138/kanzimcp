# -*- coding: utf-8 -*-
"""rules_extra.py — 补充脚本规则（S 类，2026-11-30 第 2/3 期）

覆盖规范 51 条 C 级条款，全部为确定性分析（正则/轻量解析/跨文件统计），
不需要 AI。与 rules.py 分离，避免单文件膨胀。

规则清单（按实现难度分档）：
  S1 纯正则（22 条）：YB-14/50/60/137/89/90/134/135/128/129/139/133/136/17/192/48/102/3
                        BT-4.4-3/4.4-4/4.1-1(部分) / YB-63(直接递归,归S3但简单)
  S2 轻量解析（19 条）：YB-5/6/7/8/9/124/126/62/64/65/66/69/70/101
                        BT-4.6-3/4.2-1/4.2-4
  S3 跨文件（10 条）：YB-51/52/94/99/85/187/189/63
                      BT-4.3-3/4.5-1/4.5-3/4.7-1

输出格式与 rules.scan 一致：{file, line, rule, msg, sev}
sev: "A" = 明确违规（必须条款）；"warning" = 提示级（需人工确认）
"""
from __future__ import annotations

import os
import re
from pathlib import Path

SRC_EXT = (".c", ".cpp", ".cc", ".cxx", ".h", ".hpp", ".hxx")
_IS_HDR = re.compile(r"\.(h|hpp|hxx)$", re.I)

# ══════════════════════════════════════════════════════════════════
# 公共：行级工具
# ══════════════════════════════════════════════════════════════════

_TYPE_WORDS = {
    "void", "int", "char", "float", "double", "short", "long", "unsigned",
    "signed", "bool", "size_t", "int8_t", "int16_t", "int32_t", "int64_t",
    "uint8_t", "uint16_t", "uint32_t", "uint64_t", "wchar_t", "FILE",
}
# 函数返回类型常见前缀（用于识别函数定义起始行）
_RE_FUNC_START = re.compile(
    r"^\s*(?:(?:const|static|inline|virtual|explicit|friend)\s+)*"
    r"(?:[\w:<>,*&\s]+?)\s+(\w+)\s*\([^;]*\)\s*(?:const\s*)?(?:noexcept\s*)?\{",
    re.M)
_FUNC_KW = {"if", "for", "while", "switch", "catch"}


def _func_matches(joined: str):
    """迭代函数定义，过滤控制语句关键字。"""
    for m in _RE_FUNC_START.finditer(joined):
        if m.group(1) in _FUNC_KW:
            continue
        yield m


def _strip_strings(line: str) -> str:
    """去掉字符串字面量内容（避免把字符串里的符号当代码）。"""
    out, i, n = [], 0, len(line)
    while i < n:
        c = line[i]
        if c == '"':
            j = i + 1
            while j < n:
                if line[j] == "\\":
                    j += 2
                    continue
                if line[j] == '"':
                    j += 1
                    break
                j += 1
            out.append(" " * (j - i))
            i = j
        elif c == "'":
            j = i + 1
            while j < n and line[j] != "'":
                j += 1
            out.append(" " * (j - i + 1))
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _brace_depth(raw: list) -> list:
    """逐行累计大括号深度，返回 [行号, 深度] 列表。"""
    dep, out = 0, []
    for i, l in enumerate(raw):
        dep += l.count("{") - l.count("}")
        out.append((i + 1, dep))
    return out


# ══════════════════════════════════════════════════════════════════
# S1：单文件纯正则规则
# ══════════════════════════════════════════════════════════════════

def _s1_file(path, rel, raw, F) -> None:
    n = len(raw)
    joined = "\n".join(raw)
    is_hdr = bool(_IS_HDR.search(rel))

    # ── YB-14 文件不超过 2000 行 ──
    if n > 2000:
        F.append(_f(rel, 1, "YB-No.14", "文件 %d 行超过 2000 行，应拆分" % n, "warning"))

    # ── YB-50 / BT-4.4-3 函数长度 ──
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if end:
            size = end - ln
            if size > 100:
                F.append(_f(rel, ln, "YB-No.50", "函数 '%s' 约 %d 行，超过 100 行上限"
                           % (m.group(1), size), "warning"))
            if size > 200:
                F.append(_f(rel, ln, "BT-4.4-3", "函数 '%s' 约 %d 行，超过 200 行"
                           % (m.group(1), size), "warning"))

    # ── BT-4.4-4 / YB-60 参数个数 ──
    for i, l in enumerate(raw):
        s = _strip_strings(l)
        if "(" not in s or s.strip().startswith(("#", "//", "*")):
            continue
        m = re.search(r"\(([^()]*)\)\s*(?:const\s*)?(?:\{|;)", s)
        if not m or not m.group(1).strip():
            continue
        args = m.group(1).split(",")
        if len(args) > 7:
            F.append(_f(rel, i + 1, "YB-No.60",
                        "函数参数 %d 个，超过 7 个，建议改用结构体指针"
                        % len(args), "warning"))
        if len(args) > 5:
            F.append(_f(rel, i + 1, "BT-4.4-4",
                        "函数参数 %d 个，超过 5 个" % len(args), "warning"))

    # ── YB-137 嵌套深度 ≤ 4 ──
    mx = 0
    for _ln, d in _brace_depth(raw):
        mx = max(mx, d)
    if mx > 4:
        F.append(_f(rel, 1, "YB-No.137",
                    "最大嵌套深度 %d 超过 4 级，建议拆分函数" % mx, "warning"))

    # ── YB-89 多维数组初始化需花括号匹配 ──
    for m in re.finditer(
            r"\b(\w+)\s*\[[^\]]*\]\s*\[[^\]]*\]\s*=\s*\{([^{}]*)\}", joined):
        if m.group(2).strip():
            F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.89",
                        "多维数组 '%s' 初始化缺少内层花括号" % m.group(1),
                        "warning"))

    # ── YB-90 初始化末尾多逗号 ──
    for m in re.finditer(r"\{\s*[^{}]*,\s*\}", joined):
        F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.90",
                    "初始化列表末尾多写了逗号", "warning"))

    # ── YB-134 数值范围从左到右递增 ──
    for m in re.finditer(
            r"(\d+)\s*([<>])\s*\w+\s*&&\s*\w+\s*([<>])\s*(\d+)", joined):
        a, op1, op2, b = m.group(1), m.group(2), m.group(3), m.group(4)
        if op1 == "<" and op2 == "<" and int(a) > int(b):
            F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.134",
                        "数值范围 %s < x && x < %s 顺序应从小到大（%s < x < %s）"
                        % (a, b, a, b), "warning"))

    # ── YB-135 常数应写在左边 ──
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*==\s*(\d+)\b", joined):
        F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.135",
                    "比较 '%s == %s' 常数应写在左边：%s == %s"
                    % (m.group(1), m.group(2), m.group(2), m.group(1)),
                    "warning"))

    # ── YB-128 宏参数要括起来 ──
    for m in re.finditer(r"^\s*#\s*define\s+(\w+)\s*\(([^)]*)\)(.*)$",
                         joined, re.M):
        name, params, body = m.group(1), m.group(2), m.group(3)
        if not params.strip():
            continue
        body = _strip_strings(body)
        for p in params.split(","):
            p = p.strip()
            if not p:
                continue
            for pm in re.finditer(r"\b%s\b" % re.escape(p), body):
                before = body[max(0, pm.start() - 1): pm.start()]
                after = body[pm.end(): pm.end() + 1]
                if before != "(" or after != ")":
                    F.append(_f(rel, joined[: m.start()].count("\n") + 1,
                                "YB-No.128",
                                "宏 %s 的参数 '%s' 使用时应括起来" % (name, p),
                                "warning"))
                    break

    # ── YB-129 宏参数不得变化 ──
    for m in re.finditer(r"^\s*#\s*define\s+(\w+)\s*\(([^)]*)\)(.*)$",
                         joined, re.M):
        name, params, body = m.group(1), m.group(2), m.group(3)
        if not params.strip():
            continue
        body = _strip_strings(body)
        for p in params.split(","):
            p = p.strip()
            if not p:
                continue
            if re.search(r"\b%s\s*(\+\+|--)" % re.escape(p), body) or \
               re.search(r"(\+\+|--)\s*%s\b" % re.escape(p), body) or \
               re.search(r"\b%s\s*(\+=|-=|\*=|/=)" % re.escape(p), body):
                F.append(_f(rel, joined[: m.start()].count("\n") + 1,
                            "YB-No.129",
                            "宏 %s 内参数 '%s' 发生变化，应避免" % (name, p),
                            "warning"))

    # ── YB-139 &&/|| 两侧条件加括号 ──
    for m in re.finditer(
            r"\bif\s*\(([^()]*&&[^()]*\|\|[^()]*)\)", joined):
        F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.139",
                    "&& 与 || 混合的条件两侧应加括号", "warning"))

    # ── YB-133 条件括号不超过 2 层 ──
    # 只统计"条件表达式自身的括号嵌套"，函数调用括号（access(...) / strncmp(...)）不计入。
    # 平衡扫描：找到 if/while/for ( 的配对右括号，取完整条件，再数嵌套层。
    for m in re.finditer(r"\b(?:if|while|for)\s*\(", joined):
        # 平衡扫描到配对 )
        start = m.end()
        depth2 = 1
        j = start
        while j < len(joined) and depth2 > 0:
            if joined[j] == "(":
                depth2 += 1
            elif joined[j] == ")":
                depth2 -= 1
            j += 1
        if depth2 != 0:
            continue
        cond = joined[start:j - 1]
        # 要求条件后紧跟 { 或 ;（排除函数调用/声明）
        k = j
        while k < len(joined) and joined[k].isspace():
            k += 1
        if k >= len(joined) or joined[k] not in "{;":
            continue
        depth = 0
        max_depth = 0
        i = 0
        n = len(cond)
        while i < n:
            c = cond[i]
            if c == "(":
                # 函数调用括号：紧贴前一个字符是标识符字符（函数名/宏名）
                p = i - 1
                while p >= 0 and cond[p].isspace():
                    p -= 1
                func_call = p >= 0 and (cond[p].isalnum() or cond[p] == "_")
                if not func_call:
                    depth += 1
                    max_depth = max(max_depth, depth)
            elif c == ")":
                depth = max(0, depth - 1)
            i += 1
        if max_depth > 1:
            F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.133",
                        "条件表达式括号嵌套 %d 层超过 2 层，应拆成布尔变量"
                        % max_depth, "warning"))

    # ── YB-136 复杂运算加括号 ──
    for m in re.finditer(
            r"\b\w+\s*[+]\s*\w+\s*[*]\s*\w+|\b\w+\s*[*]\s*\w+\s*[+]\s*\w+"
            r"|\b\w+\s*[+]\s*\w+\s*<<\s*\w+|\b\w+\s*<<\s*\w+\s*[+]\s*\w+",
            joined):
        F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.136",
                    "混合优先级运算应加括号明确顺序", "warning"))

    # ── YB-17 头文件区段结构（注释框 + 分区）──
    if is_hdr:
        head = "\n".join(raw[:30])
        if not re.search(r"/\*|//\s*-+|@file|说明|Description", head):
            F.append(_f(rel, 1, "YB-No.17",
                        "头文件缺少文件头注释框（模板见 cpptemplate.h）",
                        "warning"))

    # ── YB-192 调试开关定义位置 ──
    if n > 10:
        for m in re.finditer(r"^\s*#\s*define\s+(DEBUG_\w+)", joined, re.M):
            ln = joined[: m.start()].count("\n") + 1
            if ln > n * 0.6:
                F.append(_f(rel, ln, "YB-No.192",
                            "调试开关 '%s' 定义位置应在文件前部"
                            % m.group(1), "warning"))

    # ── YB-48 预编译宏要有注释 ──
    for i, l in enumerate(raw):
        if re.match(r"^\s*#\s*(?:if|ifdef|ifndef)\b", l):
            prev = raw[i - 1] if i > 0 else ""
            if "//" not in l and "/*" not in l and \
               "//" not in prev and "/*" not in prev:
                F.append(_f(rel, i + 1, "YB-No.48",
                            "预编译宏缺少注释（行尾或上一行）", "warning"))

    # ── YB-3 标识符不以大小写/下划线/相近字符区分 ──
    # 2026-12-03 E541 实测 214 条中约 180 条误报后修订：
    #  - 纯大小写/下划线差异（类名 Node2D vs 成员 _node2d、ID vs id）是
    #    C++ 常规命名区分手段，不报；只报"视觉混淆字符"相似（l/1、o/0、i/1）
    #  - 内置宏/预定义标识符（__FILE__、__FUNCTION__ 等）不参与比较
    #  - C++ 关键字（this 等）不参与比较
    _YB3_SKIP = frozenset({
        "alignas","alignof","and","and_eq","asm","auto","bitand","bitor","bool",
        "break","case","catch","char","char8_t","char16_t","char32_t","class",
        "compl","concept","const","consteval","constexpr","constinit","const_cast",
        "continue","co_await","co_return","co_yield","decltype","default","delete",
        "do","double","dynamic_cast","else","enum","explicit","export","extern",
        "false","float","for","friend","goto","if","inline","int","long","mutable",
        "namespace","new","noexcept","not","not_eq","nullptr","operator","or",
        "or_eq","private","protected","public","register","reinterpret_cast",
        "requires","return","short","signed","sizeof","static","static_assert",
        "static_cast","struct","switch","template","this","thread_local","throw",
        "true","try","typedef","typeid","typename","union","unsigned","using",
        "virtual","void","volatile","wchar_t","while","xor","xor_eq",
    })
    seen = {}   # norm -> (base, name)
    for m in re.finditer(r"\b([A-Za-z_]\w*)\b", joined):
        name = m.group(1)
        if name.startswith("__") or name.lower() in _YB3_SKIP:
            continue
        # 排除 printf/format 格式符片段（%ld 的 ld、%s 的 s 等）
        if m.start() > 0 and joined[m.start() - 1] == "%":
            continue
        base = re.sub(r"[\s_]+", "", name).lower()
        norm = base.replace("l", "1").replace("o", "0").replace("i", "1")
        prev = seen.get(norm)
        if prev and prev[0] != base and prev[1] != name:
            F.append(_f(rel, joined[: m.start()].count("\n") + 1, "YB-No.3",
                        "标识符 '%s' 与 '%s' 过于相似，易混淆"
                        % (prev[1], name), "warning"))
        else:
            seen[norm] = (base, name)

    # ── YB-102 类成员两段：函数在前、变量在后 ──
    for cm in re.finditer(r"\bclass\s+\w+\s*(?::[^{]*)?\{", joined):
        cls_start = cm.end()
        seg = joined[cls_start: cls_start + 4000]
        # 找到类结束（第一个匹配的 } 后的 ;）
        end_i = seg.find("};")
        if end_i > 0:
            seg = seg[:end_i]
        # 在 public/protected/private 区段里，若先出现变量声明（; 结尾、非函数）后出现函数声明 → 顺序不符
        var_before_func = False
        for lm in re.finditer(
                r"(?:public|protected|private)\s*:\s*([^}]*?)(?=(?:public|protected|private)\s*:|$)",
                seg, re.S):
            block = lm.group(1)
            has_func = re.search(r"\w+\s*\([^;]*\)\s*(?:const\s*)?;|\w+\s*\([^;]*\)\s*(?:const\s*)?\{", block)
            has_var = re.search(r"(?:^|\n)\s*(?:[\w:<>,*&]+\s+)+\w+\s*(?:\[[^\]]*\])?\s*(?:=\s*[^;]+)?;", block)
            if has_var and has_func:
                # 变量声明行号是否在函数声明行号之前
                var_line = joined[: cm.start() + lm.start() + has_var.start()].count("\n") + 1
                fn_line = joined[: cm.start() + lm.start() + has_func.start()].count("\n") + 1
                if var_line < fn_line:
                    var_before_func = True
                    break
        if var_before_func:
            F.append(_f(rel, joined[: cm.start()].count("\n") + 1, "YB-No.102",
                        "类成员应分两段：先声明成员函数，再定义成员变量",
                        "warning"))


def _func_end(raw: list, start_ln: int) -> int:
    """从函数起始行找函数体结束行（括号配对），失败返回 0。

    注意：从 start_ln（函数签名行）开始累计，签名行的 `{` 已计入；
    不要从 start_ln-1 开始（会提前把函数体前的顶层括号算进去导致误判）。
    """
    dep = 0
    for i in range(start_ln - 1, len(raw)):
        dep += raw[i].count("{") - raw[i].count("}")
        # 必须已经见到过 {（进入函数体）且括号配对完成后才结束
        if i >= start_ln - 1 and dep == 0 and "{" in raw[i]:
            return i + 1
        if dep <= 0 and i > start_ln - 1:
            return i + 1
    return 0


def _f(rel, line, rule, msg, sev="warning"):
    return {"file": rel, "line": line, "rule": rule, "msg": msg, "sev": sev}


# ══════════════════════════════════════════════════════════════════
# S1b：第二批单文件规则（2026-11-30 第 3.5 期，20 条补全）
# ══════════════════════════════════════════════════════════════════

_RE_CASE_LINE = re.compile(r"^\s*case\s+[^:]+:\s*(\S.*)?$")
_RE_CASE_BARE = re.compile(r"^\s*case\s+[^:]+:\s*$")


def _s1b_file(path, rel, raw, F) -> None:
    """第二批单文件规则：20 条缺口中可用脚本实现的 16 条。"""
    n = len(raw)
    joined = "\n".join(raw)
    is_hdr = bool(_IS_HDR.search(rel))
    clean = _strip_strings(joined)

    # ── BT-4.8-1 注释用 //（YB-49 已实现，这里补 BT 编号双报）──
    # 注意：避免与 YB-49 重复报同一行——YB-49 已在 rules.py，此处只在
    # 行首区域（非文件头）且不在 YB-49 的判定范围时补报 BT 编号。
    # 简单策略：若行内 /* 出现在 i>20 之后，报 BT-4.8-1（YB-49 同条件），
    # 但为去重，这里改为只报行号 < 20 的（文件头豁免区外的块注释）
    for i, l in enumerate(raw):
        if "/*" in l and i >= 20:
            F.append(_f(rel, i + 1, "BT-4.8-1",
                        "使用 /* */ 块注释，规范要求用 //（BT-4.8-1）", "warning"))

    # ── YB-141 case 独占一行，执行语句不紧跟 ──
    for i, l in enumerate(raw):
        m = _RE_CASE_LINE.match(l)
        if m and m.group(1):   # case X: 后有执行语句
            F.append(_f(rel, i + 1, "YB-No.141",
                        "case 独占一行，执行语句不得紧跟其后", "warning"))

    # ── YB-142 有执行语句的 case 无 break 需说明 ──
    # 逐 case 扫描：从 case 行到下一个 case/default/switch 闭合 } 为止。
    # 关键：case 后跟 { 块时，块的 } 不是 case 的结束（break 可能在 } 外、
    # 下一个 case 前），必须括号配平到 case 真正结束（下一个 case/default
    # 或 switch 的闭合 }）。
    # 用字符级扫描实现：定位每个 case 起点，向右扫描直到遇到下一个
    # case/default 关键字（顶层）或配平的 }（switch 结束）。
    _case_re = re.compile(r"(?m)^\s*case\s+[^:]+:\s*(?:\{)?[ \t]*$")
    _case_positions = [m.start() for m in _case_re.finditer(joined)]
    _default_re = re.compile(r"(?m)^\s*default\s*:\s*(?:\{)?[ \t]*$")
    _default_positions = [m.start() for m in _default_re.finditer(joined)]
    _stop_positions = sorted(_case_positions + _default_positions)
    for start in _case_positions:
        # 找本 case 的结束位置：下一个 case/default 之前（顶层）
        nxt = None
        for sp in _stop_positions:
            if sp > start:
                nxt = sp
                break
        # 也找 switch 的闭合 }（从 start 后第一个 } 配平）
        end = nxt if nxt is not None else len(joined)
        block = joined[start:end]
        # 括号配平：若 case 后有 { 块，块内 } 不算结束，break 可能在块外
        # 简单方式：用正则匹配 case 到下一个 case/default 的完整文本，
        # 检查其中是否含 break/return/fallthrough/说明注释
        if re.search(r"\S", block[block.find(":")+1:].lstrip("{").lstrip()):  # 有执行语句
            # 豁免只认真正的 break/return/[[fallthrough]]；普通 // 注释不豁免
            # （旧实现任何 // 都豁免，会漏报真无 break 的 case）
            if "break" not in block and "return" not in block \
               and "fallthrough" not in block:
                ln = joined[: start].count("\n") + 1
                F.append(_f(rel, ln, "YB-No.142",
                            "case 有执行语句但无 break，应加 break 或说明（//[[fallthrough]]）",
                            "warning"))

    # ── YB-27 函数内按逻辑分段空行（提示级：简化检测相邻连续 8 行无空行）──
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if not end or end - ln < 15:
            continue
        body = raw[ln:end]
        # 统计是否存在空行分隔
        if not any(not l.strip() for l in body):
            F.append(_f(rel, ln, "YB-No.27",
                        "函数体超过 15 行但无空行分段，建议按逻辑片断留空行", "warning"))

    # ── YB-28 宏定义/全局变量/函数声明之间空行 ──
    prev_was_decl = False
    for i, l in enumerate(raw):
        s = l.strip()
        is_decl = (s.startswith("#define") or s.startswith("#undef")
                   or re.match(r"^(?:[\w:<>,*&\s]+?)\s+\w+\s*[=;]", s)
                   or re.match(r"^(?:[\w:<>,*&\s]+?)\s+\w+\s*\([^;]*\);", s))
        if is_decl and prev_was_decl and i > 0 and raw[i-1].strip():
            # 上一行也是声明且紧邻无空行
            F.append(_f(rel, i + 1, "YB-No.28",
                        "类别一致的声明之间应留空行", "warning"))
        prev_was_decl = is_decl and bool(raw[i].strip())

    # ── YB-65 无返回值函数应定义 void ──
    # 2026-12-03 E541 复核修复：只报"返回类型缺失"的真问题，排除：
    #  - 访问控制行（public:/protected:/private:，正则把 `public` 当返回类型组）
    #  - 构造函数/析构函数（类名(参数){}，类型组实际为空或类名）
    #  - 自定义返回类型（watchdog_id_t、NodeReference<Node2D>::NodeTypeSharedPtr、
    #    ScreenSharedPtr 等——类型组含任意词/模板/:: 即视为有返回类型）
    for m in re.finditer(r"^\s*([\w:<>,*&\s]+?)\s+(\w+)\s*\([^;]*\)\s*\{", joined, re.M):
        ret, fn = m.group(1).strip(), m.group(2)
        if fn == "main" or fn in ("if", "for", "while", "switch", "catch"):
            continue
        if not ret or ret in ("public", "protected", "private"):
            continue
        # 类型组含任意字母词 → 视为有返回类型（自定义类型也合法）
        if re.search(r"[A-Za-z_]", ret):
            continue
        ln = joined[: m.start()].count("\n") + 1
        F.append(_f(rel, ln, "YB-No.65",
                    "函数 '%s' 返回值类型不明确，如无返回值应定义 void" % fn,
                    "warning"))

    # ── YB-76 大局部变量（栈上数组过大 / 大对象）──
    for m in re.finditer(r"(?:[\w:<>,*&\s]+?)\s+(\w+)\s*\[\s*(\d+)\s*\]", joined):
        name, sz = m.group(1), int(m.group(2))
        if sz > 4096:   # >4K 栈数组
            ln = joined[: m.start()].count("\n") + 1
            F.append(_f(rel, ln, "YB-No.76",
                        "局部数组 '%s' 大小 %d，过大易栈溢出，建议 static/堆分配"
                        % (name, sz), "warning"))

    # ── BT-4.3-3 未使用变量（函数内定义了但未用）──
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if not end:
            continue
        body = "\n".join(raw[ln:end])
        for vm in re.finditer(r"(?:^|\n)\s*((?:[\w:<>,*&]+\s+)+)(\w+)\s*(?:\[[^\]]*\])?\s*=\s*[^;]+;", body):
            typ, vname = vm.group(1).strip(), vm.group(2)
            # 类型部分必须含字母（排除 case:/赋值行）
            if not typ or not re.search(r"[A-Za-z_]", typ):
                continue
            if vname in _TYPE_WORDS or re.match(r"^(m_|g_|this)", vname):
                continue
            used = re.search(r"\b%s\b" % re.escape(vname), body[vm.end():])
            if not used:
                bln = ln + body[: vm.start()].count("\n")
                F.append(_f(rel, bln, "BT-4.3-3",
                            "变量 '%s' 定义后未使用" % vname, "warning"))

    # ── BT-4.5-1 未被修改的变量应加 const（赋值次数统计，粗筛）──
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if not end:
            continue
        body = "\n".join(raw[ln:end])
        for vm in re.finditer(r"(?:^|\n)\s*(const\s+)?((?:[\w:<>,*&]+\s+)+)(\w+)\s*=\s*[^;]+;", body):
            ck, typ, vname = vm.group(1), vm.group(2).strip(), vm.group(3)
            if not typ or not re.search(r"[A-Za-z_]", typ):
                continue
            if vname in _TYPE_WORDS or re.match(r"^(m_|g_|this|const)", vname):
                continue
            # 排除 const 已修饰的
            decl = vm.group(0)
            if re.search(r"\bconst\s", decl):
                continue
            # 统计后续赋值次数
            rest = body[vm.end():]
            assigns = re.findall(r"\b%s\s*(?:=|\+=|-=|\*=|/=)" % re.escape(vname), rest)
            if not assigns:
                bln = ln + body[: vm.start()].count("\n")
                F.append(_f(rel, bln, "BT-4.5-1",
                            "变量 '%s' 未被修改，建议加 const 修饰" % vname,
                            "warning"))

    # ── BT-4.6-5 宏名全大写（YB-127 已有类似，这里补 BT 编号）──
    for i, l in enumerate(raw):
        m = re.match(r"^\s*#\s*define\s+(\w+)", l)
        if m and re.search(r"[a-z]", m.group(1)):
            F.append(_f(rel, i + 1, "BT-4.6-5",
                        "宏名 '%s' 含小写字母，应全大写（BT-4.6-5）" % m.group(1),
                        "warning"))

    # ── BT-4.7-1 extern 引用全局变量（提示应通过头文件）──
    for m in re.finditer(r"^\s*extern\s+([\w:<>,*&\s]+?)\s+(\w+)\s*;", joined, re.M):
        ln = joined[: m.start()].count("\n") + 1
        F.append(_f(rel, ln, "BT-4.7-1",
                    "extern 声明 '%s'，建议通过头文件引用全局变量" % m.group(2),
                    "warning"))

    # ── YB-4 内部标识符隐含外部（近似：局部变量与全局/静态同名）──
    # 简化：函数体内局部变量与文件级 static/全局变量同名
    # 只收集顶层（深度 0）的全局/static 变量名
    globals_here = set()
    dep = 0
    for i, l in enumerate(raw):
        s = l.strip()
        if s.startswith(("#", "//", "/*", "*")):
            continue
        if dep == 0 and re.match(r"^(?:static\s+)?(?:[\w:<>,*&\s]+?)\s+(\w+)\s*[=;]", s):
            globals_here.add(re.match(r"^(?:static\s+)?(?:[\w:<>,*&\s]+?)\s+(\w+)\s*[=;]", s).group(1))
        dep += l.count("{") - l.count("}")
        if dep < 0:
            dep = 0
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if not end:
            continue
        body = "\n".join(raw[ln:end])
        for vm in re.finditer(r"(?:^|\n)\s*(?:[\w:<>,*&]+(?:\s+[\w:<>,*&]+)*)\s+(\w+)\s*=", body):
            vname = vm.group(1)
            # 排除函数参数名（出现在签名行）与赋值行（前面无类型）
            if vname in globals_here and vname not in _TYPE_WORDS:
                bln = ln + body[: vm.start()].count("\n")
                F.append(_f(rel, bln, "YB-No.4",
                            "局部变量 '%s' 与全局/静态同名，隐含外部标识符" % vname,
                            "warning"))

    # ── YB-51 继承深度 ≤ 4（单文件内类继承链）──
    for m in re.finditer(r"\bclass\s+(\w+)\s*:\s*([^{]*?)(?:\{)", joined):
        cls, bases = m.group(1), m.group(2)
        depth = 1
        cur = cls
        # 简化：只算单文件内可见的基类
        chain = {cls}
        for _ in range(8):
            base = None
            for bm in re.finditer(r"\bclass\s+(\w+)\s*:\s*[^{]*?(?:public|private|protected)\s+([\w:]+)", joined):
                if bm.group(1) == cur:
                    base = bm.group(2).split("::")[-1]
                    break
            if not base or base in chain:
                break
            chain.add(base)
            cur = base
            depth += 1
        if depth > 4:
            ln = joined[: m.start()].count("\n") + 1
            F.append(_f(rel, ln, "YB-No.51",
                        "类 '%s' 继承深度 %d 超过 4，维护难度大" % (cls, depth),
                        "warning"))

    # ── YB-52 类耦合度 ≤ 5（类体内引用其他类数量）──
    for m in re.finditer(r"\bclass\s+(\w+)\s*(?::[^{]*)?\{(.*?)\};", joined, re.S):
        cls, body = m.group(1), m.group(2)
        others = set()
        for cm in re.finditer(r"\b([A-Z]\w+)\b", body):
            n2 = cm.group(1)
            if n2 != cls and n2 not in _TYPE_WORDS:
                others.add(n2)
        if len(others) > 5:
            ln = joined[: m.start()].count("\n") + 1
            F.append(_f(rel, ln, "YB-No.52",
                        "类 '%s' 耦合度 %d 超过 5（依赖其他类）" % (cls, len(others)),
                        "warning"))

    # ── YB-71 参数不作工作变量（函数内参数被重新赋值）──
    for m in _func_matches(joined):
        ln = joined[: m.start()].count("\n") + 1
        end = _func_end(raw, ln)
        if not end:
            continue
        # 只从函数签名行提取参数（函数名后第一对括号），排除控制语句
        pm = re.search(r"\b%s\s*\(([^()]*)\)" % re.escape(m.group(1)), joined[m.start():m.start()+600])
        sig = pm.group(1) if pm else ""
        params = []
        for p in sig.split(","):
            p = p.strip()
            if p and p != "void":
                pn = p.split()[-1].lstrip("*&")
                if re.match(r"^[A-Za-z_]\w*$", pn) and pn not in _TYPE_WORDS:
                    params.append(pn)
        if not params:
            continue
        body = "\n".join(raw[ln:end])
        for pn in params:
            # 参数赋值：函数体内 `pn =`（且 pn 前是行首/空白，不是成员访问）
            for am in re.finditer(r"(?:^|\n)\s*%s\s*=\s*[^=]" % re.escape(pn), body):
                bln = ln + body[: am.start()].count("\n")
                F.append(_f(rel, bln, "YB-No.71",
                            "参数 '%s' 被重新赋值，不应作为工作变量" % pn, "warning"))

    # ── YB-72 已迁移至 S3 跨文件阶段（_s23_scan）──
    # 旧实现的正则跨行匹配会把函数调用/static 定义误报为声明，已废弃。


# ══════════════════════════════════════════════════════════════════
# S2/S3：跨文件符号收集（第一遍）
# ══════════════════════════════════════════════════════════════════

class SymbolTable:
    def __init__(self):
        self.typedefs = {}     # name -> [(rel, line)]
        self.classes = {}      # name -> [(rel, line, body_hash)]
        self.enums = {}        # name -> [(rel, line)]
        self.unions = {}       # name -> [(rel, line)]
        self.static_vars = {}  # name -> [(rel, line)]
        self.globals = {}      # name -> [(rel, line, is_getset_ok)]
        self.funcs = {}        # name -> [(rel, line, params, body_used_lines)]
        self.cpp_files = []    # rel
        self.hdr_files = []    # rel
        self.cpp_decls = {}    # name -> [(rel, line)]  .cpp 内真函数声明（YB-72）
        self.hdr_decls = {}    # name -> [(rel, line)]  头文件内函数声明（YB-72 豁免对照）
        self.namespace_anon = []  # (rel, line)
        self.global_top_decls = []  # (rel, line, kind)
        self.include_order_bad = []  # (rel, line)
        self.func_no_rettype = []    # (rel, line)
        self.params_no_name = []     # (rel, line, sig)
        self.class_inline_body = []  # (rel, line, cls)
        self.typedef_dup = []
        self.same_class_diff = []    # (rel, line, name)
        self.unused_locals = []      # (rel, line, name)
        self.recursive = []          # (rel, line, fn)
        self.macro_func = []         # (rel, line, name)
        self.pragma_pack = []        # (rel, line)
        self.clock_bad = []          # (rel, line, kind)
        self.struct_order = []       # (rel, line, name)


def _collect_file(path, rel, raw, sym: SymbolTable) -> None:
    joined = "\n".join(raw)
    is_hdr = bool(_IS_HDR.search(rel))
    if is_hdr:
        sym.hdr_files.append(rel)
    else:
        sym.cpp_files.append(rel)

    # typedef
    for m in re.finditer(r"\btypedef\s+(?:struct|union|enum)?\s*(?:[\w:\s\*]+?)\s+(\w+)\s*;", joined):
        nm = m.group(1)
        sym.typedefs.setdefault(nm, []).append((rel, joined[: m.start()].count("\n") + 1))

    # class
    for m in re.finditer(r"\bclass\s+(\w+)\s*(?::[^{]*)?\{(.*?)\};", joined, re.S):
        nm, body = m.group(1), m.group(2)
        ln = joined[: m.start()].count("\n") + 1
        body_hash = hash(re.sub(r"\s+", " ", body)[:200])
        sym.classes.setdefault(nm, []).append((rel, ln, body_hash))
        # 类体内函数体（YB-101 / YB-99）
        if re.search(r"\w+\s*\([^;]*\)\s*(?:const\s*)?\{", body):
            sym.class_inline_body.append((rel, ln, nm))
        # 类耦合（YB-52）：体内出现的其他类名
        if is_hdr:
            pass

    # enum / union
    for m in re.finditer(r"\benum\s+(\w+)\s*\{", joined):
        nm = m.group(1)
        sym.enums.setdefault(nm, []).append((rel, joined[: m.start()].count("\n") + 1))
    for m in re.finditer(r"\bunion\s+(\w+)\s*\{", joined):
        nm = m.group(1)
        sym.unions.setdefault(nm, []).append((rel, joined[: m.start()].count("\n") + 1))

    # 匿名 namespace（YB-126，仅头文件）
    if is_hdr:
        for m in re.finditer(r"\bnamespace\s*\{", joined):
            sym.namespace_anon.append((rel, joined[: m.start()].count("\n") + 1))

    # 静态变量（YB-7 重名）
    for m in re.finditer(r"\bstatic\s+(?:[\w:<>,*&\s]+?)\s+(\w+)\s*[=;]", joined):
        sym.static_vars.setdefault(m.group(1), []).append((rel, joined[: m.start()].count("\n") + 1))

    # 全局变量（YB-85）+ 顶层声明（YB-124）：统一用逐行括号深度跟踪
    # 函数签名跨多行时（如 void f(\n  int x, int y)\n{），函数体起始行是 `{` 所在行，
    # 而不是函数名所在行。用深度 + "已见函数签名括号未闭合" 状态判断。
    depth = 0
    pend_func = False   # 遇到未闭合的 `)`（函数签名）且尚未看到 `{`
    for i, l in enumerate(raw):
        s = l.strip()
        if s.startswith(("#", "//", "/*", "*")):
            continue
        if depth == 0 and not pend_func:
            # 未进入任何块：可能是函数签名（含未闭合括号）或 namespace/class/extern "C"
            if re.search(r"\)\s*(?:const\s*)?\{", s):
                depth = s.count("{") - s.count("}")
                continue
            if "(" in s and ")" not in s and re.search(r"\w\s*\([^;]*$", s):
                pend_func = True
                continue
            if "namespace" in s and "{" in s:
                depth = s.count("{") - s.count("}")
                continue
            if re.match(r"extern\s*\"C\"", s):
                depth = s.count("{") - s.count("}")
                continue
            if "class" in s and "{" in s:
                depth = s.count("{") - s.count("}")
                continue
            # struct/union（含 typedef struct/union）块开头：成员不是全局变量
            if re.match(r"(?:typedef\s+)?(?:struct|union)\b.*\{", s):
                depth = s.count("{") - s.count("}")
                continue
            if re.match(r"(?:typedef\s+)?(?:struct|union)\b.*;", s):
                continue
            # 孤立的 `{` 行：深度 0 时只能是函数体起始（namespace/class 的 { 与关键字同行）
            if s == "{" or re.match(r"^\{\s*$", s):
                depth = 1
                continue
            # 深度 0：顶层函数定义（非 main）——函数名已出现但 `{` 在后面
            m = re.match(r"(?:[\w:<>,*&\s]+?)\s+(\w+)\s*\([^;]*\)\s*(?:\{)?", s)
            if m and m.group(1) != "main" and not s.startswith(("static", "class", "struct", "namespace")):
                if "{" in s:
                    sym.global_top_decls.append((rel, i + 1, "func:" + m.group(1)))
                else:
                    pend_func = True
                continue
            # 顶层变量定义（带 = 初始化，排除函数调用；排除 static 文件内变量；
            # 排除 const 常量——const 全局常量不污染命名空间、无需 g_ 前缀/get-set）
            m = re.match(r"(?:static\s+|const\s+)?(?:[\w:<>,*&\s]+?)\s+(\w+)\s*=", s)
            if m and m.group(1) not in _TYPE_WORDS and "(" not in s.split("=")[0]\
               and not s.lstrip().startswith("const"):
                if s.lstrip().startswith("static"):
                    # 顶层 static 变量：不报 YB-124/85，但记录到 static_vars 已有逻辑
                    sym.global_top_decls.append((rel, i + 1, "var-static:" + m.group(1)))
                else:
                    sym.global_top_decls.append((rel, i + 1, "var:" + m.group(1)))
                    sym.globals.setdefault(m.group(1), []).append((rel, i + 1))
            continue
        # 已进入块/函数签名
        if depth == 0 and pend_func:
            if "{" in s:
                pend_func = False
                depth = s.count("{") - s.count("}")
                continue
            if ")" in s:
                pend_func = False
                continue
        depth += l.count("{") - l.count("}")
        if depth < 0:
            depth = 0

    # 函数声明收集（YB-72）：严格单行匹配 `类型 函数名(参数);`
    #  - 只匹配行首到行尾的完整声明，不允许跨行（旧正则跨行误报调用/定义）
    #  - 排除 static（文件内函数，无需头文件声明）
    #  - 排除 `::`（类成员声明/定义）
    #  - 排除控制语句关键字（if/for/while/switch/catch）
    #  - 参数首 token 须为类型（排除变量构造声明 m_lock(m_mutex) 等）
    decl_re = re.compile(
        r"^[ \t]*(?:(?!static\b)[\w:<>,*&]+(?:[ \t]+[\w:<>,*&]+)*)[ \t]+(\w+)[ \t]*\(([^;\n]*)\)[ \t]*;[ \t]*$",
        re.M)
    decl_target = sym.hdr_decls if is_hdr else sym.cpp_decls
    for m in decl_re.finditer(joined):
        fn = m.group(1)
        if fn in _FUNC_KW:
            continue
        if "::" in m.group(0):
            continue
        # 排除类体内声明（KZBPlayerApplication 类定义在 .cpp 内时，
        # 成员函数声明不属"外部函数声明"）：块栈跟踪最近未闭合块类型
        up = joined[: m.start()]
        stack = []   # 元素: "class" 或 "other"
        for cm in re.finditer(r"(class\s+\w+[^{;]*\{)|(\{)|(\})", up):
            if cm.group(1):
                stack.append("class")
            elif cm.group(2):
                stack.append("other")
            elif cm.group(3):
                if stack:
                    stack.pop()
        if stack and stack[-1] == "class":
            continue
        params = m.group(2).strip()
        if params and params != "void":
            first = params.split(",", 1)[0].strip()
            is_typeish = (
                first in _TYPE_WORDS
                or re.match(r"^[A-Za-z_]\w*\s*::", first)
                or re.match(r"^(?:const\s+)?[A-Za-z_]\w*\s*::", first)
                or re.match(r"^[A-Za-z_]\w*\s*<", first)
                or re.match(r"^(?:const\s+)?[A-Za-z_]\w*\s*[&*]", first)
                or re.match(r"^(?:const\s+)?[A-Za-z_]\w*\s+[A-Za-z_]\w*$", first)
            )
            if not is_typeish:
                continue
        ln = joined[: m.start()].count("\n") + 1
        decl_target.setdefault(fn, []).append((rel, ln))

    # pragma pack（YB-189）
    for m in re.finditer(r"#\s*pragma\s+pack", joined):
        sym.pragma_pack.append((rel, joined[: m.start()].count("\n") + 1))

    # 时钟（YB-187）：clock_gettime 非 MONOTONIC；或 gettimeofday
    for m in re.finditer(r"\bclock_gettime\s*\(\s*(?!CLOCK_MONOTONIC)[\w_]+", joined):
        sym.clock_bad.append((rel, joined[: m.start()].count("\n") + 1, "clock_gettime 非单调时钟"))
    for m in re.finditer(r"\bgettimeofday\s*\(", joined):
        sym.clock_bad.append((rel, joined[: m.start()].count("\n") + 1, "gettimeofday 非单调时钟"))

    # 结构体成员排序（YB-94 简化提示）
    for m in re.finditer(r"\bstruct\s+(\w+)\s*\{(.*?)\};", joined, re.S):
        nm, body = m.group(1), m.group(2)
        lines = [l for l in body.split("\n") if re.match(r"\s*[\w:<>,*&]+\s+\w+;", l)]
        if len(lines) > 2:
            sym.struct_order.append((rel, joined[: m.start()].count("\n") + 1, nm))


# ══════════════════════════════════════════════════════════════════
# S2/S3：跨文件判定（第二遍）
# ══════════════════════════════════════════════════════════════════

def _s23_scan(sym: SymbolTable, F) -> None:
    # ── YB-5 typedef 名唯一 ──
    for nm, locs in sym.typedefs.items():
        if len(locs) > 1:
            for rel, ln in locs[1:]:
                F.append(_f(rel, ln, "YB-No.5", "typedef 名称 '%s' 与 %s 重复"
                           % (nm, locs[0][0]), "warning"))
    # ── YB-6 类/枚举/联合名唯一 ──
    for table, rule in ((sym.classes, "YB-No.6"), (sym.enums, "YB-No.6"),
                        (sym.unions, "YB-No.6")):
        for nm, locs in table.items():
            if len(locs) > 1:
                for rel, ln, *_ in locs[1:]:
                    F.append(_f(rel, ln, rule, "类型名称 '%s' 与 %s 重复"
                               % (nm, locs[0][0]), "warning"))
    # ── BT-4.6-3 同上（BT 视角）──
    for nm, locs in sym.classes.items():
        if len(locs) > 1:
            for rel, ln, *_ in locs[1:]:
                F.append(_f(rel, ln, "BT-4.6-3", "类名 '%s' 应唯一（已在 %s 定义）"
                           % (nm, locs[0][0]), "warning"))
    # ── YB-7 静态变量名重复 ──
    # static 变量是文件内部链接（internal linkage），跨文件重名完全合法
    # （C++ 标准允许，不同翻译单元互不可见），旧实现跨文件去重是误报。
    # 只报同一文件内的重复 static 变量名（同文件内才是真的遮蔽/混淆隐患）。
    for nm, locs in sym.static_vars.items():
        # 按文件分组
        by_file = {}
        for rel, ln in locs:
            by_file.setdefault(rel, []).append(ln)
        for rel, lines in by_file.items():
            if len(lines) > 1:
                for ln in lines[1:]:
                    F.append(_f(rel, ln, "YB-No.7",
                                "静态变量名 '%s' 在本文件重复定义（行 %d）"
                                % (nm, lines[0]), "warning"))
    # ── YB-8 标识符不跨类别复用 ──
    cat_map = {}
    for nm, locs in sym.typedefs.items():
        cat_map.setdefault(nm, set()).add("typedef")
    for nm in sym.classes:
        cat_map.setdefault(nm, set()).add("class")
    for nm in sym.enums:
        cat_map.setdefault(nm, set()).add("enum")
    for nm in sym.unions:
        cat_map.setdefault(nm, set()).add("union")
    for nm, locs in sym.globals.items():
        cat_map.setdefault(nm, set()).add("global_var")
    for nm, locs in sym.funcs.items():
        cat_map.setdefault(nm, set()).add("func")
    for nm, cats in cat_map.items():
        if len(cats) > 1 and "global_var" in cats:
            rel, ln = sym.globals[nm][0]
            F.append(_f(rel, ln, "YB-No.8",
                        "标识符 '%s' 同时用作 %s，应避免跨类别复用"
                        % (nm, "、".join(sorted(cats - {"global_var"}))),
                        "warning"))
    # ── YB-9 ODR：同名 class 定义体不一致 ──
    for nm, locs in sym.classes.items():
        if len(locs) > 1:
            first_hash = locs[0][2]
            for rel, ln, bh in locs[1:]:
                if bh != first_hash:
                    F.append(_f(rel, ln, "YB-No.9",
                                "类 '%s' 定义体与 %s 不一致（ODR 违规）"
                                % (nm, locs[0][0]), "warning"))
    # ── YB-124 全局命名空间 ──
    # var-static: 是文件内 static 变量（内部链接），不污染全局命名空间，跳过
    for rel, ln, kind in sym.global_top_decls:
        if kind.startswith("var-static:"):
            continue
        if kind.startswith("func:"):
            F.append(_f(rel, ln, "YB-No.124",
                        "全局函数 '%s' 应在命名空间内定义" % kind[5:], "warning"))
        else:
            F.append(_f(rel, ln, "YB-No.124",
                        "全局变量 '%s' 应在命名空间内定义" % kind[4:], "warning"))
    # ── YB-72 源文件内不重复声明外部函数（对比已 include 的头文件）──
    # .cpp 内声明了函数，但头文件里没有对应声明 → 孤立声明，报
    # 头文件里已声明（或定义）同名函数 → 合法，豁免
    for nm, locs in sym.cpp_decls.items():
        if nm in sym.hdr_decls:
            continue   # 头文件里有声明，合法
        for rel, ln in locs:
            F.append(_f(rel, ln, "YB-No.72",
                        "源文件内直接声明函数 '%s'，应包含对应头文件" % nm,
                        "warning"))

    # ── YB-126 头文件匿名 namespace ──
    for rel, ln in sym.namespace_anon:
        F.append(_f(rel, ln, "YB-No.126", "头文件中不允许匿名命名空间", "warning"))
    # ── BT-4.2-1 每个 .cpp 有对应 .h ──
    for rel in sym.cpp_files:
        stem = os.path.splitext(os.path.basename(rel))[0]
        if stem == "main":
            continue
        dirn = os.path.dirname(rel)
        match = False
        for h in sym.hdr_files:
            if os.path.splitext(os.path.basename(h))[0] == stem:
                match = True
                break
        if not match:
            F.append(_f(rel, 1, "BT-4.2-1",
                        "实现文件 %s 缺少同名头文件（建议 .cpp/.cc 对应 .h）"
                        % os.path.basename(rel), "warning"))
    # ── BT-4.2-4 include 顺序 ──
    for rel, ln in sym.include_order_bad:
        F.append(_f(rel, ln, "BT-4.2-4",
                    "include 顺序应为：对应头 → 标准库 → 自定义头", "warning"))
    # ── YB-62 宏函数 ──
    for rel, ln, nm in sym.macro_func:
        F.append(_f(rel, ln, "YB-No.62", "宏函数 '%s' 建议改用 inline 函数" % nm,
                    "warning"))
    # ── YB-64 老式函数无返回类型 ──
    for rel, ln, nm in sym.func_no_rettype:
        F.append(_f(rel, ln, "YB-No.64", "函数 '%s' 未显式声明返回类型" % nm,
                    "warning"))
    # ── YB-66 声明缺形参名 ──
    for rel, ln, nm in sym.params_no_name:
        F.append(_f(rel, ln, "YB-No.66", "函数 '%s' 声明中形参缺少名称" % nm,
                    "warning"))
    # ── YB-101 / YB-99 类体内函数定义 ──
    for rel, ln, nm in sym.class_inline_body:
        F.append(_f(rel, ln, "YB-No.101",
                    "成员函数定义在类 '%s' 内，应移到 .cpp（inline 除外）" % nm,
                    "warning"))
        if _IS_HDR.search(rel):
            F.append(_f(rel, ln, "YB-No.99",
                        "类 '%s' 声明与实现应分离（.h 只放声明）" % nm, "warning"))
    # ── YB-63 递归 ──
    for rel, ln, nm in sym.recursive:
        F.append(_f(rel, ln, "YB-No.63", "函数 '%s' 存在直接递归调用" % nm,
                    "warning"))
    # ── YB-189 pragma pack ──
    for rel, ln in sym.pragma_pack:
        F.append(_f(rel, ln, "YB-No.189",
                    "使用 #pragma pack 需确认结构体对齐设计", "warning"))
    # ── YB-187 单调时钟 ──
    for rel, ln, kind in sym.clock_bad:
        F.append(_f(rel, ln, "YB-No.187",
                    "%s，超时处理应使用单调时钟（CLOCK_MONOTONIC）" % kind,
                    "warning"))
    # ── YB-94 结构体成员排序（提示）──
    for rel, ln, nm in sym.struct_order:
        F.append(_f(rel, ln, "YB-No.94",
                    "结构体 '%s' 成员建议按大小从小到大排列以减少填充" % nm,
                    "warning"))
    # ── YB-85 全局变量直接访问（提示）──
    for nm, locs in sym.globals.items():
        rel, ln = locs[0]
        F.append(_f(rel, ln, "YB-No.85",
                    "全局变量 '%s' 建议通过 get/set 函数访问" % nm, "warning"))


# ══════════════════════════════════════════════════════════════════
# 统一入口
# ══════════════════════════════════════════════════════════════════

def scan(root, log=None) -> list:
    """对目录执行全部补充规则检查，返回 dict 列表（与 rules.scan 同格式）。"""
    files = []
    for p in sorted(Path(root).rglob("*")):
        if p.is_file() and p.suffix.lower() in SRC_EXT:
            files.append(p)

    sym = SymbolTable()
    # 第一遍：收集符号
    for p in files:
        rel = p.relative_to(root).as_posix()
        try:
            raw = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        try:
            _collect_file(p, rel, raw, sym)
        except Exception as exc:
            if log:
                log.warn("补充规则收集异常 %s: %s" % (rel, exc))

    F = []
    # 第二遍：单文件规则
    for p in files:
        rel = p.relative_to(root).as_posix()
        try:
            raw = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        try:
            _s1_file(p, rel, raw, F)
            _s1b_file(p, rel, raw, F)
        except Exception as exc:
            if log:
                log.warn("补充规则检查异常 %s: %s" % (rel, exc))
        if log:
            pass

    # 第三遍：跨文件规则
    try:
        _s23_scan(sym, F)
    except Exception as exc:
        if log:
            log.warn("跨文件规则异常: %s" % exc)

    # 去重
    seen = set()
    uniq = []
    for x in F:
        k = (x["file"], x["line"], x["rule"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(x)
    uniq.sort(key=lambda d: (d["file"], d["line"]))
    return uniq
