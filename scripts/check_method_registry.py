#!/usr/bin/env python3
"""T-071 检查项：方法注册表与声明文件一致性（批次 0221，第九十三轮）。

对象：spec/COMPILATION_METHODS.md 方法列表的每个 `#### {method_id}（{方法名}）` 块
及其字段表，与 spec/methods/{method-id}.md 声明文件逐项对照。

逐方法判定（每条输出 PASS/FAIL + 定位）：
  1. spec 路径：字段中解析出的 spec/methods/*.md 路径若存在，继续 2–5；
     若不存在，该行须含「尚未创建」（CM-PACT、CM-NEURO-SYMB），判 PASS 并标注跳过。
  2. 名称与标识：声明文件首行 `# {name}（{method_id}）` 与注册表 name、method_id 逐字一致。
  3. 状态：声明文件 §1 含 `当前状态 \\`{status}\\`` 且与注册表 status 一致。
  4. 适用范围：注册表 scope 的规则组字母集合与声明文件 §1 覆盖声明的规则组字母集合一致。
  5. 启用字段：status=enabled 时 enabled_by 非「未启用」且 enabled_date 非「—」；
     candidate 时 enabled_by 为「未启用」。

规则组字母集合的解析规则（第 4 项判据，机械展开，不做语义推断）：
  - 显式字母列举：取文本中「独立出现」的大写字母 A–G——前后均不得紧邻其他英文字母
    （正则 (?<![A-Za-z])([A-G])(?![A-Za-z])）。由此 `CM-DET-CHECKER`、`ADR`、`active`
    等词内字母不计入；「A、B、C、D、E + F、G」形态直接得 {A,B,C,D,E,F,G}。
  - 区间展开：`X–Y`/`X—Y`/`X-Y`（X、Y 为 A–G 且 X<=Y）展开为区间内全部字母，
    如 `A–E` 得 {A,B,C,D,E}。区间与列举取并集。
  - 注册表侧取 scope 字段全文；声明侧取 §1 中含「**覆盖声明**」的行。

声明文件格式分支（第 3、4 项的取证位置）：
  - 新格式（批次 0217 按 META 第 4 条重写，§1 含「**覆盖声明**」段）：
    第 3 项在 §1 内查 `当前状态 \\`{status}\\``；第 4 项取覆盖声明行的字母集合。
  - 旧格式（deterministic-checker.md，签收基线 c7b1de1，不得改动；§1 无覆盖声明段）：
    第 3 项判 PASS 并标注「跳过：旧格式无状态句，状态以注册表为权威（该文件第 11 节）」；
    第 4 项改取 §1.1「覆盖的规则组」表首列行首字母（`| A（…）` 形态），集合判据不变。
  该分支是取证位置适配，不放宽集合相等与逐字一致的判据；新格式文件缺状态句仍判 FAIL。

退出码：0 全 PASS；1 有 FAIL 或注册表/声明文件无法解析（fail-closed）。
用法：python3 scripts/check_method_registry.py [--root <仓库根>]
仅标准库；维护期按需运行，非门禁、不进 pins。负例见 scripts/test_method_consistency.py。
"""

import argparse
import re
import sys
from pathlib import Path

FIELD_ROW = re.compile(r"^\|\s*`([a-z_]+)`\s*\|\s*(.*?)\s*\|\s*$")
METHOD_HEAD = re.compile(r"^####\s+(CM-[A-Z-]+)（(.+?)）\s*$")
SPEC_PATH = re.compile(r"spec/methods/[A-Za-z0-9._-]+\.md")
LETTER = re.compile(r"(?<![A-Za-z])([A-G])(?![A-Za-z])")
RANGE = re.compile(r"(?<![A-Za-z])([A-G])[–—-]([A-G])(?![A-Za-z])")
TABLE_GROUP_ROW = re.compile(r"^\|\s*([A-G])（")


def expand_letters(text):
    letters = set(LETTER.findall(text))
    for lo, hi in RANGE.findall(text):
        if lo <= hi:
            letters.update(chr(c) for c in range(ord(lo), ord(hi) + 1))
    return letters


def strip_ticks(value):
    return value.strip().strip("`").strip()


def parse_registry(path):
    """返回 [(method_id, name, fields, head_line_no)]；解析失败抛 ValueError。"""
    lines = path.read_text(encoding="utf-8").splitlines()
    methods = []
    i = 0
    while i < len(lines):
        m = METHOD_HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        method_id, name = m.group(1), m.group(2)
        fields = {}
        j = i + 1
        while j < len(lines) and not lines[j].startswith("#### "):
            row = FIELD_ROW.match(lines[j])
            if row:
                fields[row.group(1)] = row.group(2)
            j += 1
        required = ("method_id", "name", "status", "spec", "scope", "enabled_by", "enabled_date")
        missing = [k for k in required if k not in fields]
        if missing:
            raise ValueError(f"{path.name}:{i + 1} {method_id} 字段表缺字段 {missing}")
        if strip_ticks(fields["method_id"]) != method_id:
            raise ValueError(f"{path.name}:{i + 1} 标题标识与 method_id 字段不一致")
        methods.append((method_id, name, fields, i + 1))
        i = j
    if not methods:
        raise ValueError(f"{path.name} 未解析出任何方法块")
    return methods


def section_one(lines):
    """返回 §1 的行列表（## 1. 适用范围 至下一个 ## 标题前）。"""
    start = None
    for idx, line in enumerate(lines):
        if line.startswith("## 1. "):
            start = idx
        elif start is not None and line.startswith("## "):
            return lines[start:idx]
    return lines[start:] if start is not None else []


def check_method(root, method_id, name, fields, head_no, report):
    reg = "spec/COMPILATION_METHODS.md"
    status = strip_ticks(fields["status"])
    spec_line = fields["spec"]
    path_m = SPEC_PATH.search(spec_line)
    if not path_m:
        report(False, f"{reg}:{head_no} {method_id} 第1项 spec 路径：字段中未解析出 spec/methods/*.md 路径")
        return
    rel = path_m.group(0)
    decl = root / rel
    if not decl.exists():
        if "尚未创建" in spec_line:
            report(True, f"{reg}:{head_no} {method_id} 第1项 spec 路径：PASS（跳过：声明文件尚未创建，2–5 项不适用）")
        else:
            report(False, f"{reg}:{head_no} {method_id} 第1项 spec 路径：{rel} 不存在且无「尚未创建」标注")
        return
    report(True, f"{reg}:{head_no} {method_id} 第1项 spec 路径：{rel} 存在")

    decl_lines = decl.read_text(encoding="utf-8").splitlines()
    expect_head = f"# {name}（{method_id}）"
    if decl_lines and decl_lines[0] == expect_head:
        report(True, f"{rel}:1 {method_id} 第2项 名称与标识：首行逐字一致")
    else:
        actual = decl_lines[0] if decl_lines else "（空文件）"
        report(False, f"{rel}:1 {method_id} 第2项 名称与标识：期望「{expect_head}」，实际「{actual}」")

    s1 = section_one(decl_lines)
    coverage_lines = [ln for ln in s1 if "**覆盖声明**" in ln]
    if coverage_lines:
        status_pat = f"当前状态 `{status}`"
        hit = next((k for k, ln in enumerate(s1) if status_pat in ln), None)
        if hit is not None:
            report(True, f"{rel} §1 {method_id} 第3项 状态：含「{status_pat}」，与注册表一致")
        else:
            report(False, f"{rel} §1 {method_id} 第3项 状态：未找到「{status_pat}」（注册表 status={status}）")
        decl_letters = expand_letters(" ".join(coverage_lines))
        src_desc = "§1 覆盖声明行"
    else:
        report(True, f"{rel} §1 {method_id} 第3项 状态：PASS（跳过：旧格式无状态句，状态以注册表为权威，见该文件第 11 节）")
        decl_letters = set()
        in_table = False
        for ln in s1:
            if ln.startswith("### 1.1 "):
                in_table = True
                continue
            if in_table and ln.startswith("### "):
                break
            if in_table:
                row = TABLE_GROUP_ROW.match(ln)
                if row:
                    decl_letters.add(row.group(1))
        if not decl_letters:
            report(False, f"{rel} §1 {method_id} 第4项 适用范围：旧格式 §1.1 表未解析出规则组字母")
            return
        src_desc = "§1.1 覆盖的规则组表"

    reg_letters = expand_letters(fields["scope"])
    if reg_letters == decl_letters:
        fmt = lambda s: "".join(sorted(s)) or "∅"
        report(True, f"{reg}:{head_no} {method_id} 第4项 适用范围：字母集合一致 {{{fmt(reg_letters)}}}（注册表 scope ↔ {rel} {src_desc}）")
    else:
        fmt = lambda s: "".join(sorted(s)) or "∅"
        report(False, f"{reg}:{head_no} {method_id} 第4项 适用范围：注册表 {{{fmt(reg_letters)}}} ≠ 声明 {{{fmt(decl_letters)}}}（{rel} {src_desc}）")

    enabled_by = strip_ticks(fields["enabled_by"])
    enabled_date = strip_ticks(fields["enabled_date"])
    if status == "enabled":
        if enabled_by != "未启用" and enabled_date != "—":
            report(True, f"{reg}:{head_no} {method_id} 第5项 启用字段：enabled_by={enabled_by}，enabled_date={enabled_date}")
        else:
            report(False, f"{reg}:{head_no} {method_id} 第5项 启用字段：enabled 须 enabled_by 非「未启用」且 enabled_date 非「—」（实际 {enabled_by} / {enabled_date}）")
    elif status == "candidate":
        if enabled_by == "未启用":
            report(True, f"{reg}:{head_no} {method_id} 第5项 启用字段：candidate，enabled_by=未启用")
        else:
            report(False, f"{reg}:{head_no} {method_id} 第5项 启用字段：candidate 须 enabled_by=未启用（实际 {enabled_by}）")
    else:
        report(False, f"{reg}:{head_no} {method_id} 第5项 启用字段：未登记的 status 取值 {status}")


def main():
    parser = argparse.ArgumentParser(description="T-071 方法登记与声明一致性检查")
    parser.add_argument("--root", default=None, help="仓库根（默认：脚本所在目录的上一级）")
    args = parser.parse_args()
    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent
    reg_path = root / "spec" / "COMPILATION_METHODS.md"

    results = []

    def report(ok, msg):
        results.append(ok)
        print(("PASS " if ok else "FAIL ") + msg)

    try:
        methods = parse_registry(reg_path)
    except (OSError, ValueError) as exc:
        print(f"FAIL 注册表无法解析：{exc}")
        return 1
    for method_id, name, fields, head_no in methods:
        check_method(root, method_id, name, fields, head_no, report)
    failed = results.count(False)
    print(f"汇总：{len(methods)} 个方法，{len(results)} 条判定，PASS {results.count(True)} / FAIL {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
