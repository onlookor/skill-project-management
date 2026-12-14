#!/usr/bin/env python3
"""T-072 负例测试（批次 0221，第九十三轮）：check_method_p6.py 的变异阻断验证。

在临时副本上执行 4 个变异，每个变异后检查器须 rc=1（阻断）；未变异副本须 rc=0。
变异清单（对象 skill-card.md）：
  1. 缺 P4 标识（§5 内全部 P4 token 替换为 Px）；
  2. 缺 P1b（§3 内全部 P1b token 替换为 Px）；
  3. P6 仅标识无论证（§7 正文清空，只留「**P6**」）；
  4. 删一个节标题（删除「## 5. 证据保全（P4）」行）。
用法：python3 scripts/test_method_p6.py
退出码：0 全部符合预期；1 有不符合。仅标准库；维护期按需运行，非门禁、不进 pins。
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check_method_p6.py"


def make_copy(tmp):
    (tmp / "spec" / "methods").mkdir(parents=True)
    shutil.copy2(ROOT / "spec" / "COMPILATION_META.md", tmp / "spec" / "COMPILATION_META.md")
    for md in (ROOT / "spec" / "methods").glob("*.md"):
        shutil.copy2(md, tmp / "spec" / "methods" / md.name)


def run_checker(root):
    proc = subprocess.run([sys.executable, str(CHECKER), "--root", str(root)],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def section_text(path, num):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    start = next(i for i, ln in enumerate(lines) if ln.startswith(f"## {num}. "))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines, start, end


def replace_in_section(path, num, old, new):
    lines, start, end = section_text(path, num)
    seg = "".join(lines[start:end])
    if old not in seg:
        raise AssertionError(f"变异锚点未命中：§{num} 缺「{old}」")
    lines[start:end] = [seg.replace(old, new)]
    path.write_text("".join(lines), encoding="utf-8")


def strip_section_body(path, num, replacement):
    lines, start, end = section_text(path, num)
    lines[start + 1:end] = ["\n", replacement + "\n", "\n"]
    path.write_text("".join(lines), encoding="utf-8")


def main():
    failures = []
    with tempfile.TemporaryDirectory(prefix="t072-") as td:
        tmp = Path(td)

        make_copy(tmp)
        rc, out = run_checker(tmp)
        print(f"基线副本 rc={rc}（期望 0）")
        if rc != 0:
            failures.append("基线副本未通过")
            print(out)

        cases = [
            ("变异1 缺 P4 标识",
             lambda t: replace_in_section(t / "spec/methods/skill-card.md", 5, "P4", "Px")),
            ("变异2 缺 P1b",
             lambda t: replace_in_section(t / "spec/methods/skill-card.md", 3, "P1b", "Px")),
            ("变异3 P6 仅标识无论证",
             lambda t: strip_section_body(t / "spec/methods/skill-card.md", 7, "**P6**")),
            ("变异4 删节标题 ## 5",
             lambda t: replace_in_section(t / "spec/methods/skill-card.md", 5,
                                          "## 5. 证据保全（P4）\n", "")),
        ]
        for label, mutate in cases:
            shutil.rmtree(tmp / "spec")
            make_copy(tmp)
            mutate(tmp)
            rc, out = run_checker(tmp)
            ok = rc == 1
            print(f"{label} rc={rc}（期望 1）{'阻断' if ok else '未阻断'}")
            if not ok:
                failures.append(label)
                print(out)

    if failures:
        print(f"FAIL：{len(failures)} 项不符合预期：{failures}")
        return 1
    print("PASS：基线 rc=0，4 个变异全部 rc=1 阻断")
    return 0


if __name__ == "__main__":
    sys.exit(main())
