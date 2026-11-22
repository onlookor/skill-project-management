#!/usr/bin/env python3
"""`check_state.check_debt_items()` 的负例/正例测试（T-207，只测该单元）。

TS01 HEAD 的 TODO.md 中 T-900 为 open，提交后工作区改为 done → 返回 []（死锁解除）；
TS02 HEAD 的 TODO.md 中 T-900 已为 done → 恰 1 条，含「已关闭」；
TS03 HEAD 的 TODO.md 无 T-900 行 → 恰 1 条，含「不在」；
TS04 trailer 写 T-90（两位）→ 恰 1 条，含「非法编号」；
TS05 HEAD 提交不含 TODO.md → 恰 1 条，含「无法读取 HEAD 提交中的 TODO.md」，且不抛异常；
TS06 HEAD 快照 T-900 为 open，工作区删掉该行 → 返回 []（只看 HEAD 快照）。

每例独立临时 git 仓；T-900 为测试专用编号，不与真实 TODO 冲突。

用法：python3 scripts/test_state.py
退出码：0 = 全部符合预期；1 = 至少一例不符。
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

# 钩子环境下 Git 会导出 GIT_DIR/GIT_WORK_TREE 等变量，覆盖 cwd；
# 测试必须剥掉这些变量，否则临时仓里的提交会落进真实仓库（T-214 做法）。
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_state  # noqa: E402


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, env=GIT_ENV
    )


def todo_text(row_status: str = "open", item: str = "T-900") -> str:
    return (
        "# TODO\n\n"
        "| 编号 | 里程碑 | 性质 | 工作项 | 治理路径 | 前置依赖 | 状态 |\n"
        "|---|---|---|---|---|---|---|\n"
        f"| {item} | M7 | 测试 | 测试专用项 | 结果登记 | 无 | `{row_status}` |\n"
    )


def make_repo(tmp: Path, todo: str | None, items: str = "T-900") -> Path:
    """建临时仓并以携带 `Hook-Bypass-Items` 的信息提交；todo=None 时提交里没有 TODO.md。"""
    repo = tmp / "repo"
    repo.mkdir(parents=True)
    if todo is not None:
        (repo / "TODO.md").write_text(todo, encoding="utf-8")
    else:
        (repo / "anchor.txt").write_text("无台账快照\n", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(
        repo,
        "-c",
        "user.email=t@example.com",
        "-c",
        "user.name=t",
        "commit",
        "-qm",
        f"test\n\nHook-Bypass: pin-review-debt\nHook-Bypass-Items: {items}\n",
    )
    return repo


def call_check(repo: Path, items: str) -> list[str]:
    """调用被测函数；临时剥掉 GIT_* 变量，避免钩子环境把它重定向到真实仓库。"""
    saved = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("GIT_")}
    try:
        return check_state.check_debt_items(repo, items)
    finally:
        os.environ.update(saved)


def main() -> int:
    rows: list[tuple[str, str, str, str]] = []
    failures = 0

    def record(number: str, scene: str, ok: bool, detail: str) -> None:
        nonlocal failures
        failures += 0 if ok else 1
        rows.append((number, scene, "通过" if ok else "未通过", detail))

    with tempfile.TemporaryDirectory(prefix="pm-state-") as tmp:
        outer = Path(tmp)

        repo = make_repo(outer / "ts01", todo_text("open"))
        (repo / "TODO.md").write_text(todo_text("done"), encoding="utf-8")
        result = call_check(repo, "T-900")
        record("TS01", "HEAD open、工作区改 done", result == [], f"返回 {result}")

        repo = make_repo(outer / "ts02", todo_text("done"))
        result = call_check(repo, "T-900")
        ok = len(result) == 1 and "已关闭" in result[0]
        record("TS02", "HEAD 中已 done", ok, f"{len(result)} 条：{result}")

        repo = make_repo(outer / "ts03", todo_text("open", item="T-901"))
        result = call_check(repo, "T-900")
        ok = len(result) == 1 and "不在" in result[0]
        record("TS03", "HEAD 中无 T-900 行", ok, f"{len(result)} 条：{result}")

        repo = make_repo(outer / "ts04", todo_text("open"), items="T-90")
        result = call_check(repo, "T-90")
        ok = len(result) == 1 and "非法编号" in result[0]
        record("TS04", "trailer 写两位编号 T-90", ok, f"{len(result)} 条：{result}")

        repo = make_repo(outer / "ts05", None)
        try:
            result = call_check(repo, "T-900")
        except Exception as exc:  # 抛异常即不符预期
            record("TS05", "HEAD 提交不含 TODO.md", False, f"抛出异常：{exc!r}")
        else:
            ok = len(result) == 1 and "无法读取 HEAD 提交中的 TODO.md" in result[0]
            record("TS05", "HEAD 提交不含 TODO.md", ok, f"{len(result)} 条：{result}")

        repo = make_repo(outer / "ts06", todo_text("open"))
        (repo / "TODO.md").write_text("# TODO\n", encoding="utf-8")
        result = call_check(repo, "T-900")
        record("TS06", "HEAD open、工作区删行", result == [], f"返回 {result}")

    print("| 编号 | 场景 | 结果 | 证据 |")
    print("|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    print()
    print(f"状态核对测试 {len(rows)} 条，符合预期 {len(rows) - failures} 条。")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
