#!/usr/bin/env python3
"""CHANGELOG 滚动归档的字节守恒核对。
归档按卷序拼接核对：卷1 CHANGELOG-archive.md 在前，续卷 CHANGELOG-archive-NNN.md 按序号升序拼接。

用法：python3 scripts/check_changelog_archive.py <归档批的父提交> <截止批次（不含）>
示例：python3 scripts/check_changelog_archive.py 281f402 150
退出码：0 全部通过；1 任一项失败；2 参数错误或文件不可读。
"""
import glob
import re
import subprocess
import sys

ENTRY = re.compile("^#{2,3} 批次 ([0-9]{4})".encode("utf-8"), re.M)
POINTER = "CHANGELOG-archive.md".encode("utf-8")


def batch_numbers(data: bytes) -> list[int]:
    return [int(m.group(1)) for m in ENTRY.finditer(data)]


def main() -> int:
    if len(sys.argv) != 3 or not sys.argv[2].isdigit():
        print("用法：check_changelog_archive.py <归档批的父提交> <截止批次（不含）>")
        return 2
    base_commit, cutoff = sys.argv[1], int(sys.argv[2])
    shown = subprocess.run(
        ["git", "show", f"{base_commit}:CHANGELOG.md"], capture_output=True
    )
    if shown.returncode != 0:
        print(f"[失败] 取不到基准：{base_commit}:CHANGELOG.md")
        return 2
    base = shown.stdout
    try:
        arch = open("CHANGELOG-archive.md", "rb").read()
        for vol in sorted(glob.glob("CHANGELOG-archive-[0-9][0-9][0-9].md")):
            arch += open(vol, "rb").read()
        cur = open("CHANGELOG.md", "rb").read()
    except OSError as exc:
        print(f"[失败] 文件不可读：{exc}")
        return 2
    marks = [m.start() for m in ENTRY.finditer(base)]
    nums = batch_numbers(base)
    if len(marks) < 2 or not any(n >= cutoff for n in nums):
        print("[失败] 基准中批次条目不足，或没有截止批次之后的条目")
        return 1
    cut = next(i for i, n in enumerate(nums) if n >= cutoff)
    head, old, kept = base[: marks[0]], base[marks[0] : marks[cut]], base[marks[cut] :]
    first_cur = ENTRY.search(cur)
    if first_cur is None:
        print("[失败] 现文件没有批次条目")
        return 1
    cur_head = cur[: first_cur.start()]
    # 文件头允许且仅允许多出指向归档的指针行；基线与现文件两侧对称剔除指针行；
    # 依据 r143-b 更正函（round143-artifacts/pm-erratum-r143b.md）
    stripped = b"".join(
        line for line in cur_head.splitlines(keepends=True) if POINTER not in line
    )
    head_stripped = b"".join(
        line for line in head.splitlines(keepends=True) if POINTER not in line
    )
    checks = {
        "文件头（标题与登记规则）留在现文件，除指针行外未改": stripped in (head_stripped, head_stripped + b"\n"),
        "旧段（截止批次之前）逐字在归档内": old in arch,
        "保留段是现文件条目区的前缀": cur[first_cur.start() :].startswith(kept),
        "归档不含截止批次及之后的条目": not any(n >= cutoff for n in batch_numbers(arch)),
        "现文件不含截止批次之前的条目": int(first_cur.group(1)) >= cutoff,
    }
    for name, ok in checks.items():
        print(("[通过]" if ok else "[失败]"), name)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())