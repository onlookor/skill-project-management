#!/usr/bin/env python3
"""T-071 负例测试（批次 0221，第九十三轮）：check_method_registry.py 的变异阻断验证。

在临时副本上执行 5 个变异，每个变异后检查器须 rc=1（阻断）；未变异副本须 rc=0。
变异清单：
  1. name 不一致（skill-card.md 首行方法名改动）；
  2. 状态不一致（skill-card.md §1 当前状态 candidate→enabled）；
  3. scope 字母不一致（注册表 CM-SKILL-CARD scope 删去 E）；
  4. 声明文件缺失且注册表无「尚未创建」（删除 skill-card.md）；
  5. enabled 缺 enabled_by（注册表 CM-DET-CHECKER enabled_by→未启用）。
用法：python3 scripts/test_method_consistency.py
退出码：0 全部符合预期；1 有不符合。仅标准库；维护期按需运行，非门禁、不进 pins。
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check_method_registry.py"


def make_copy(tmp):
    (tmp / "spec" / "methods").mkdir(parents=True)
    shutil.copy2(ROOT / "spec" / "COMPILATION_METHODS.md", tmp / "spec" / "COMPILATION_METHODS.md")
    for md in (ROOT / "spec" / "methods").glob("*.md"):
        shutil.copy2(md, tmp / "spec" / "methods" / md.name)


def run_checker(root):
    proc = subprocess.run([sys.executable, str(CHECKER), "--root", str(root)],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise AssertionError(f"变异锚点未命中：{path.name} 缺「{old[:40]}…」")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def main():
    failures = []
    with tempfile.TemporaryDirectory(prefix="t071-") as td:
        tmp = Path(td)

        make_copy(tmp)
        rc, out = run_checker(tmp)
        print(f"基线副本 rc={rc}（期望 0）")
        if rc != 0:
            failures.append("基线副本未通过")
            print(out)

        cases = [
            ("变异1 name 不一致",
             lambda t: edit(t / "spec/methods/skill-card.md",
                            "# 技能卡片方法（CM-SKILL-CARD）", "# 技能卡片方法X（CM-SKILL-CARD）")),
            ("变异2 状态不一致",
             lambda t: edit(t / "spec/methods/skill-card.md",
                            "本方法当前状态 `candidate`", "本方法当前状态 `enabled`")),
            ("变异3 scope 字母不一致",
             lambda t: edit(t / "spec/COMPILATION_METHODS.md",
                            "规则组 A、C、D、E 的“活动规程”形态", "规则组 A、C、D 的“活动规程”形态")),
            ("变异4 声明文件缺失且无尚未创建",
             lambda t: (t / "spec/methods/skill-card.md").unlink()),
            ("变异5 enabled 缺 enabled_by",
             lambda t: edit(t / "spec/COMPILATION_METHODS.md",
                            "| `enabled_by` | ADR-0002（本次拆分决策同时确认本方法为 v0.1 的默认启用方法） |",
                            "| `enabled_by` | 未启用 |")),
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
    print("PASS：基线 rc=0，5 个变异全部 rc=1 阻断")
    return 0


if __name__ == "__main__":
    sys.exit(main())
