#!/usr/bin/env python3
"""检查 GLOSSARY.md B 类机制术语在 GRAMMAR.md 与 spec/ 中的全局首次出现处是否带内联定义或指向。

批次 0334／T-093 建立。口径：从 GLOSSARY.md 按行序抽取 `**T-B-NNN 标题**` 条目，
在目标文件顺序（先 GRAMMAR.md，再 spec/**/*.md 按 POSIX 相对路径升序）中查找每个术语各变体的
全局首个出现（ASCII 变体加词边界，含中文或非 ASCII 变体按字面匹配）；被检行若包含精确文本
`GLOSSARY.md#<term_id>` 指向，或术语匹配文本之后同一行以 `**` 收尾后紧接全角/半角括号给出
不少于 4 个字符的说明，即判通过；无任何出现记「缺席」且不判失败。

本标准为维护期非门禁检查：不进 pins、不接钩子；不修改检索算法/阈值/测试集。
"""

import argparse
import re
import sys
import tempfile
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

TERM_LINE_RE = re.compile(r"^\*\*(T-B-\d{3}) (.+?)\*\*$")
TITLE_VARIANT_RE = re.compile(r"^(.+?)（(.+?)）$")
INLINE_DEF_RE = re.compile(r"^\*{0,2}\s*[（(]([^）)\n]{4,})[）)]")


def load_terms(glossary_path):
    try:
        text = glossary_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError("无法读取 GLOSSARY.md：%s" % exc)
    terms = []
    for line in text.splitlines():
        match = TERM_LINE_RE.match(line.strip())
        if not match:
            continue
        term_id, title = match.group(1), match.group(2)
        variant_match = TITLE_VARIANT_RE.match(title)
        if variant_match:
            variants = [variant_match.group(1), variant_match.group(2)]
        else:
            variants = [title]
        terms.append((term_id, variants))
    if not terms:
        raise ValueError("GLOSSARY.md 中未找到 B 类术语条目")
    return terms


def variant_pattern(variant):
    if variant.isascii():
        return re.compile(
            r"(?<![A-Za-z0-9_-])" + re.escape(variant) + r"(?![A-Za-z0-9_-])"
        )
    return re.compile(re.escape(variant))


def load_targets(root):
    grammar = root / "GRAMMAR.md"
    spec_dir = root / "spec"
    if not grammar.is_file():
        raise ValueError("目标文件缺失：GRAMMAR.md")
    if not spec_dir.is_dir():
        raise ValueError("目标目录缺失：spec/")
    spec_files = sorted(
        (p for p in spec_dir.rglob("*.md") if p.is_file()),
        key=lambda p: p.relative_to(root).as_posix(),
    )
    targets = [("GRAMMAR.md", grammar)]
    targets.extend((p.relative_to(root).as_posix(), p) for p in spec_files)
    loaded = []
    for rel, path in targets:
        try:
            loaded.append((rel, path.read_text(encoding="utf-8")))
        except OSError as exc:
            raise ValueError("无法读取目标文件 %s：%s" % (rel, exc))
    return loaded


def find_first_occurrence(term_variants, files):
    patterns = [variant_pattern(v) for v in term_variants]
    for rel, text in files:
        best = None
        for idx, pattern in enumerate(patterns):
            match = pattern.search(text)
            if match is None:
                continue
            key = (match.start(), idx)
            if best is None or key < best[0]:
                best = (key, match.end(), rel, text)
        if best is not None:
            return best
    return None


def evaluate(root):
    terms = load_terms(root / "GLOSSARY.md")
    files = load_targets(root)
    results = []
    for term_id, variants in terms:
        found = find_first_occurrence(variants, files)
        if found is None:
            results.append(
                {"term_id": term_id, "status": "absent", "path": None, "line": None}
            )
            continue
        (start, _idx), end, rel, text = found
        line_no = text.count("\n", 0, start) + 1
        line_start = text.rfind("\n", 0, start) + 1
        line_end = text.find("\n", end)
        if line_end == -1:
            line_end = len(text)
        line = text[line_start:line_end]
        remainder = text[end:line_end]
        has_pointer = ("GLOSSARY.md#%s" % term_id) in line
        has_inline = INLINE_DEF_RE.match(remainder) is not None
        if has_pointer or has_inline:
            results.append(
                {
                    "term_id": term_id,
                    "status": "pass",
                    "path": rel,
                    "line": line_no,
                }
            )
        else:
            results.append(
                {
                    "term_id": term_id,
                    "status": "fail",
                    "path": rel,
                    "line": line_no,
                    "reason": "首次出现处缺少内联定义或 GLOSSARY.md#%s 指向" % term_id,
                }
            )
    passed = [r for r in results if r["status"] == "pass"]
    absent = [r for r in results if r["status"] == "absent"]
    failed = [r for r in results if r["status"] == "fail"]
    has_fail = bool(failed)
    return results, passed, absent, failed, has_fail


def report(root, results, passed, absent, failed):
    for item in results:
        if item["status"] == "pass":
            print("[通过] %s %s:%d" % (item["term_id"], item["path"], item["line"]))
        elif item["status"] == "absent":
            print("[缺席] %s" % item["term_id"])
        else:
            print(
                "[失败] %s %s:%d %s"
                % (item["term_id"], item["path"], item["line"], item["reason"])
            )
    absent_ids = "、".join(item["term_id"] for item in absent) if absent else "无"
    print(
        "内联术语检查：%d 条 B 类术语；通过 %d；缺席 %d（%s）；失败 %d"
        % (len(results), len(passed), len(absent), absent_ids, len(failed))
    )


def run_check(root):
    try:
        results, passed, absent, failed, has_fail = evaluate(root)
    except ValueError as exc:
        print("[错误] %s" % exc)
        return 2
    report(root, results, passed, absent, failed)
    return 1 if has_fail else 0


def self_test():
    cases = []

    def add_case(name, glossary, grammar, spec_files, expect_rc, predicate):
        cases.append((name, glossary, grammar, spec_files, expect_rc, predicate))

    add_case(
        "显式指向通过",
        "**T-B-001 grounded**\n定义正文。\n",
        "说明：grounded 的定义见 GLOSSARY.md#T-B-001。\n",
        {"basic.md": "无关内容。\n"},
        0,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-001"] == ["pass"],
    )
    add_case(
        "内联定义通过",
        "**T-B-002 三值逻辑**\n定义正文。\n",
        "采用**三值逻辑**（true/false/unknown 三值）判断。\n",
        {"basic.md": "无关内容。\n"},
        0,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-002"] == ["pass"],
    )
    add_case(
        "缺指向且缺定义失败",
        "**T-B-003 assumption**\n定义正文。\n",
        "它必须被降级为 assumption，然后继续。\n",
        {"basic.md": "无关内容。\n"},
        1,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-003"] == ["fail"],
    )
    add_case(
        "无出现缺席不失败",
        "**T-B-004 出处门槛**\n定义正文。\n",
        "无关文本。\n",
        {"basic.md": "仍无关。\n"},
        0,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-004"] == ["absent"],
    )
    add_case(
        "ASCII 词边界不误匹配",
        "**T-B-005 grounded**\n定义正文。\n",
        "这里只有 ungrounded 一词，没有目标词。\n",
        {"basic.md": "仍无关。\n"},
        0,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-005"] == ["absent"],
    )
    add_case(
        "仅检查全局首次出现",
        "**T-B-006 assumption**\n定义正文。\n",
        "第一处 assumption 无说明。\n第二处 assumption 见 GLOSSARY.md#T-B-006。\n",
        {"basic.md": "无关内容。\n"},
        1,
        lambda r: [x["status"] for x in r if x["term_id"] == "T-B-006"] == ["fail"],
    )

    passed = 0
    total = len(cases)
    for name, glossary, grammar, spec_files, expect_rc, predicate in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "GLOSSARY.md").write_text(glossary, encoding="utf-8")
            (root / "GRAMMAR.md").write_text(grammar, encoding="utf-8")
            spec = root / "spec"
            spec.mkdir()
            for rel, content in spec_files.items():
                path = spec / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            try:
                results, _passed, _absent, _failed, has_fail = evaluate(root)
                rc = 1 if has_fail else 0
                ok = rc == expect_rc and predicate(results)
            except Exception as exc:  # 自测内捕获，转为失败项
                ok = False
                print("  [异常] %s：%s" % (name, exc))
        print(("  [通过] " if ok else "  [失败] ") + name)
        if ok:
            passed += 1
    print("自测结论：%d/%d 通过" % (passed, total))
    return 0 if passed == total else 1


def main():
    parser = argparse.ArgumentParser(
        description="GLOSSARY.md B 类机制术语全局首次使用处内联定义/指向检查"
    )
    parser.add_argument("--root", help="对指定目录按同口径检查（默认仓库根）")
    parser.add_argument("--self-test", action="store_true", help="运行内置自测")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    root = Path(args.root).resolve() if args.root else DEFAULT_ROOT
    if not root.is_dir():
        print("[错误] 根目录不存在：%s" % args.root)
        return 2
    return run_check(root)


if __name__ == "__main__":
    sys.exit(main())
