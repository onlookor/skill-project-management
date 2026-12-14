#!/usr/bin/env python3
"""T-072 检查项：方法声明文件的 META 第 4 条格式与 P1–P6 覆盖（批次 0221，第九十三轮）。

对象：spec/methods/ 下全部声明文件（当前三份：skill-card、human-checklist、
deterministic-checker；CM-PACT、CM-NEURO-SYMB 声明文件尚未创建，不在目录中，不报缺）。

判定（每文件每项输出 PASS/FAIL + 定位）：
  1. 11 节标题：从 spec/COMPILATION_META.md「### 第 4 条」后的 ```markdown 围栏中
     逐字提取 11 个 `## N.` 标题（解析结果不等于 11 个即 FAIL，fail-closed）；
     声明文件的 `## ` 标题序列须按同序包含这 11 个标题（逐字一致；允许其后或其间的
     附加节，如 deterministic-checker.md 的「## 11.」与「## 附：」）。
  2. P 覆盖：§3 含 P1a、P1b、P1c；§4 含 P2 与 P3；§5 含 P4；§6 含 P5；§7 含 P6。
     标识匹配带边界（P2 不误配 P20 等）。

论证阈值（防「只有标识没有论证」，阈值与块定义为本脚本自定口径，批次 0221）：
  - 论证块：标识出现在 ### 子标题时，块 = 该子标题至下一个同级或更高级标题前的
    全部内容；出现在 ## 节标题时，块 = 整节（META 格式把 P 标识写进节标题，
    节正文即该 P 的论证）；出现在正文时，块 = 所在段落（连续非空行）。
  - 判据：每个标识至少有一个论证块，剔除全部 P 标识 token（P1a/P1b/P1c/P2–P6）
    后非空白字符数 ≥ 40。仅列标识的段落/空节达不到阈值，判 FAIL。
  - 已知口径边界：段落级计数不区分「来源」段与论证段（两 candidate 文件的 P3/P5/P6
    标识落在来源段，其论证由所在节整体承载）；阈值拦「无正文」，不拦「来源段凑字数」。

退出码：0 全 PASS；1 有 FAIL 或 META 标题无法解析（fail-closed）。
用法：python3 scripts/check_method_p6.py [--root <仓库根>]
仅标准库；维护期按需运行，非门禁、不进 pins。负例见 scripts/test_method_p6.py。
"""

import argparse
import re
import sys
from pathlib import Path

MIN_CHARS = 40
P_TOKEN = re.compile(r"P(?:1a|1b|1c|[2-6])(?![0-9A-Za-z])")
SECTION_P = {3: ("P1a", "P1b", "P1c"), 4: ("P2", "P3"), 5: ("P4",), 6: ("P5",), 7: ("P6",)}


def meta_headings(meta_path):
    lines = meta_path.read_text(encoding="utf-8").splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith("### 第 4 条")), None)
    if start is None:
        raise ValueError("COMPILATION_META.md 未找到「### 第 4 条」")
    fence_start = next((i for i in range(start + 1, len(lines)) if lines[i].strip() == "```markdown"), None)
    if fence_start is None:
        raise ValueError("第 4 条后未找到 ```markdown 围栏")
    heads = []
    for i in range(fence_start + 1, len(lines)):
        if lines[i].strip() == "```":
            break
        if lines[i].startswith("## "):
            heads.append(lines[i])
    else:
        raise ValueError("第 4 条围栏未闭合")
    if len(heads) != 11:
        raise ValueError(f"META 第 4 条解析出 {len(heads)} 个标题（应为 11）")
    return heads


def h2_positions(lines):
    return [(i, ln) for i, ln in enumerate(lines) if ln.startswith("## ")]


def ordered_subseq_positions(file_heads, meta_heads):
    """返回 meta 标题在文件标题序列中的同序匹配位置；失败返回 None。"""
    positions = []
    cursor = 0
    for mh in meta_heads:
        found = None
        for k in range(cursor, len(file_heads)):
            if file_heads[k][1] == mh:
                found = k
                break
        if found is None:
            return None
        positions.append(file_heads[found][0])
        cursor = found + 1
    return positions


def section_bounds(lines, num):
    """第 num 节（标题以 `## {num}. ` 开头）的行区间 [start, end)。"""
    start = next((i for i, ln in enumerate(lines) if ln.startswith(f"## {num}. ")), None)
    if start is None:
        return None
    end = next((i for i, ln in h2_positions(lines) if i > start), len(lines))
    return start, end


def nonblank_count(text):
    return len(re.sub(r"\s", "", P_TOKEN.sub("", text)))


def argument_blocks(lines, start, end, ident):
    """标识在 [start,end) 内各出现位置对应的论证块文本列表。"""
    pat = re.compile(re.escape(ident) + r"(?![0-9A-Za-z])")
    blocks = []
    for i in range(start, end):
        if not pat.search(lines[i]):
            continue
        ln = lines[i]
        if ln.startswith("### "):
            j = i + 1
            while j < end and not lines[j].startswith("## ") and not lines[j].startswith("### "):
                j += 1
            blocks.append("\n".join(lines[i:j]))
        elif ln.startswith("## "):
            blocks.append("\n".join(lines[i:end]))
        else:
            a, b = i, i
            while a > start and lines[a - 1].strip():
                a -= 1
            while b + 1 < end and lines[b + 1].strip():
                b += 1
            blocks.append("\n".join(lines[a:b + 1]))
    return blocks


def check_file(path, meta_heads, report):
    rel = path.relative_to(path.parent.parent.parent).as_posix()
    lines = path.read_text(encoding="utf-8").splitlines()
    file_heads = h2_positions(lines)
    positions = ordered_subseq_positions(file_heads, meta_heads)
    if positions is None:
        actual = [ln for _, ln in file_heads]
        missing = [mh for mh in meta_heads if mh not in actual]
        report(False, f"{rel} 标题判定：11 节标题未逐字同序齐备（缺/异：{missing or '顺序不符'}）")
        return
    report(True, f"{rel}:{positions[0] + 1} 标题判定：META 第 4 条 11 节标题逐字同序齐备（行 {positions[0] + 1}–{positions[-1] + 1}）")

    for num, idents in SECTION_P.items():
        bounds = section_bounds(lines, num)
        if bounds is None:
            for ident in idents:
                report(False, f"{rel} {ident}：未找到 ## {num}. 节")
            continue
        start, end = bounds
        for ident in idents:
            blocks = argument_blocks(lines, start, end, ident)
            if not blocks:
                report(False, f"{rel}:{start + 1} {ident}：§{num} 内未出现标识")
                continue
            best = max(nonblank_count(b) for b in blocks)
            if best >= MIN_CHARS:
                report(True, f"{rel}:{start + 1} {ident}：§{num} 含标识且论证块 {best} 非空白字符 ≥ {MIN_CHARS}")
            else:
                report(False, f"{rel}:{start + 1} {ident}：§{num} 仅标识无论证（最大论证块 {best} 非空白字符 < {MIN_CHARS}）")


def main():
    parser = argparse.ArgumentParser(description="T-072 META 第 4 条格式与 P1–P6 覆盖检查")
    parser.add_argument("--root", default=None, help="仓库根（默认：脚本所在目录的上一级）")
    args = parser.parse_args()
    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent

    results = []

    def report(ok, msg):
        results.append(ok)
        print(("PASS " if ok else "FAIL ") + msg)

    try:
        heads = meta_headings(root / "spec" / "COMPILATION_META.md")
    except (OSError, ValueError) as exc:
        print(f"FAIL META 标题无法解析：{exc}")
        return 1
    files = sorted((root / "spec" / "methods").glob("*.md"))
    if not files:
        print("FAIL spec/methods/ 下无声明文件")
        return 1
    for path in files:
        check_file(path, heads, report)
    failed = results.count(False)
    print(f"汇总：{len(files)} 份声明文件，{len(results)} 条判定，PASS {results.count(True)} / FAIL {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
