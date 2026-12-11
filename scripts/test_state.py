#!/usr/bin/env python3
"""`check_state.py` 发布一致性、待发布声明与 `pin-review-debt` 留痕判定的正例/负例测试
（批次 0186，T-129；TS11–TS16 为批次 0187 恢复核查后新增；
TS18–TS20 为批次 0188 前置单次调用后新增，覆盖待发布声明路径）。

TS01 development、tag 为祖先、HEAD 领先 → rc=0，输出含「开发态」警告；
TS02 released、annotated tag 指向 HEAD、名称/版本一致 → rc=0；
TS03 released、HEAD 领先、无 `Release-Target` → rc=1，含「未指向 HEAD」；
TS04 released、HEAD 领先、声明与 manifest 一致、目标 tag 不存在 → rc=0，仅「待发布声明」警告；
TS05 同 TS04 但 `release_tag` 与声明不一致 → rc=1；
TS06 同 TS04 但目标 tag 已存在且不指向 HEAD → rc=1；
TS07 `--declaration-file`：无声明 → rc=0；
TS08 `--declaration-file`：声明正确但 manifest 为 development → rc=1；
TS09 `--declaration-file`：带 `Hook-Bypass: release-bootstrap` → rc=1（通道已撤除）；
TS10 `--declaration-file`：带 `Hook-Bypass: pin-review-debt` → rc=0（3.5.3 未撤除）；
TS11 HEAD 带 `pin-review-debt`、Items 引用 HEAD 快照中已 `done` 的 T-129 → rc=1；
TS12 同上但 Items 引用不存在的 T-9999 → rc=1（编号格式非法分支）；
TS13 同上但缺 `Hook-Bypass-Items:` → rc=1；
TS14 HEAD 带 `release-bootstrap` + `Hook-Bypass-Verified:` → rc=1（通道已撤除）；
TS15 HEAD 带 `pin-review-debt`、Items 引用 HEAD 快照中 `open` 的 T-235 → rc=0；
TS16 T-207 回归：HEAD 快照中 T-235 为 `open`、工作区改成 `done` → rc=0（只认 HEAD 快照）；
TS17 同 TS12 但编号合法（`T-998`）且不在 TODO.md → rc=1（不在台账分支）；
TS18 待发布声明（目标 tag 不存在）+ `release-bootstrap` + `Hook-Bypass-Verified:` → rc=1，含「已撤除」；
TS19 待发布声明 + `pin-review-debt` + Items=`T-129`（HEAD 快照 `done`）→ rc=1；
TS20 待发布声明 + `pin-review-debt` + Items=`T-235`（HEAD 快照 `open`）→ rc=0，含「待发布声明」警告。

每例独立临时 git 仓，剥离 `GIT_*` 环境变量，不污染真实仓库。
调用方式：子进程（`python3 scripts/check_state.py [参数]`，cwd 指向临时仓）。

用法：python3 scripts/test_state.py
退出码：0 = 全部符合预期；1 = 至少一例不符。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# 钩子环境下 Git 会导出 GIT_DIR/GIT_WORK_TREE 等变量，覆盖 cwd；
# 测试必须剥掉这些变量，否则临时仓里的提交会落进真实仓库（T-214 做法）。
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
CHECK_STATE = Path(__file__).resolve().parent / "check_state.py"
IDENT = ("-c", "user.email=t@example.com", "-c", "user.name=t")

STATE_TEXT = """## 状态台账

**状态取值**：

- `active`：当前有效。

## 目录默认值

| 范围 | 默认状态 |
|---|---|
| `./` | `active` |
"""

# T-129 在 HEAD 快照中已关闭、T-235 仍未关闭；T-9999 不存在。
TODO_TEXT = """## 单点工作项台账

| 编号 | 里程碑 | 性质 | 治理路径 | 前置依赖 | 状态 |
|---|---|---|---|---|---|
| T-129 | M7 | 治理 | ADR | — | `done` |
| T-235 | M7 | 治理 | ADR | — | `open` |
"""


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, env=GIT_ENV
    )


def manifest_text(state: str, tag: str, version: str) -> str:
    return (
        json.dumps(
            {
                "package": "test",
                "package_version": version,
                "release_tag": tag,
                "release_state": state,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )


def make_repo(
    base: Path, *, state: str, tag: str, version: str, todo: bool = False
) -> Path:
    """建临时仓并落基线提交；临时仓不启用任何钩子。"""
    repo = base / "repo"
    repo.mkdir(parents=True)
    (repo / "STATE.md").write_text(STATE_TEXT, encoding="utf-8")
    (repo / "manifest.json").write_text(
        manifest_text(state, tag, version), encoding="utf-8"
    )
    (repo / "note.txt").write_text("基线\n", encoding="utf-8")
    if todo:
        (repo / "TODO.md").write_text(TODO_TEXT, encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "config", "core.hooksPath", ".no-hooks")
    git(repo, "add", "-A")
    git(repo, *IDENT, "commit", "-qm", "基线提交")
    return repo


def tag_annotated(repo: Path, name: str) -> None:
    git(repo, *IDENT, "tag", "-a", name, "-m", f"发布 {name}")


def add_commit(repo: Path, message: str) -> None:
    (repo / "note.txt").write_text(
        (repo / "note.txt").read_text(encoding="utf-8") + "追加\n", encoding="utf-8"
    )
    git(repo, "add", "-A")
    git(repo, *IDENT, "commit", "-qm", message)


def commit_trailer(repo: Path, message: str) -> None:
    """写入文件后提交；多行 trailer 用 `-F` 传入，消息文件落在仓外以免入树。"""
    path = repo.parent / f"{repo.name}-commit-msg.txt"
    path.write_text(message, encoding="utf-8")
    (repo / "note.txt").write_text(
        (repo / "note.txt").read_text(encoding="utf-8") + "追加\n", encoding="utf-8"
    )
    git(repo, "add", "-A")
    git(repo, *IDENT, "commit", "-q", "-F", str(path))


def run_check(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECK_STATE), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        env=GIT_ENV,
    )


def declaration_file(repo: Path, message: str) -> Path:
    path = repo / "COMMIT_MSG"
    path.write_text(message, encoding="utf-8")
    return path


def main() -> int:
    rows: list[tuple[str, str, str, str]] = []
    failures = 0

    def record(number: str, scene: str, ok: bool, detail: str) -> None:
        nonlocal failures
        failures += 0 if ok else 1
        rows.append((number, scene, "通过" if ok else "未通过", detail))

    with tempfile.TemporaryDirectory(prefix="pm-state-") as tmp:
        outer = Path(tmp)

        repo = make_repo(outer / "ts01", state="development", tag="v0.5.1", version="0.5.1")
        tag_annotated(repo, "v0.5.1")
        add_commit(repo, "开发提交")
        result = run_check(repo)
        ok = result.returncode == 0 and "开发态" in result.stdout
        record("TS01", "development、HEAD 领先 tag", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts02", state="released", tag="v0.5.1", version="0.5.1")
        tag_annotated(repo, "v0.5.1")
        result = run_check(repo)
        ok = result.returncode == 0
        record("TS02", "released、annotated tag 指向 HEAD", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts03", state="released", tag="v0.5.1", version="0.5.1")
        tag_annotated(repo, "v0.5.1")
        add_commit(repo, "发布后提交")
        result = run_check(repo)
        ok = result.returncode == 1 and "未指向 HEAD" in result.stdout
        record("TS03", "released、HEAD 领先、无声明", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts04", state="released", tag="v0.9.0", version="0.9.0")
        tag_annotated(repo, "v0.5.1")
        add_commit(repo, "发布提交\n\nRelease-Target: v0.9.0\n")
        result = run_check(repo)
        ok = (
            result.returncode == 0
            and "待发布声明" in result.stdout
            and "[错误]" not in result.stdout
        )
        record(
            "TS04",
            "released、声明一致、目标 tag 不存在",
            ok,
            f"rc={result.returncode}",
        )

        repo = make_repo(outer / "ts05", state="released", tag="v0.9.1", version="0.9.1")
        tag_annotated(repo, "v0.5.1")
        add_commit(repo, "发布提交\n\nRelease-Target: v0.9.0\n")
        result = run_check(repo)
        ok = result.returncode == 1 and "不一致" in result.stdout
        record("TS05", "声明与 manifest 不一致", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts06", state="released", tag="v0.9.0", version="0.9.0")
        tag_annotated(repo, "v0.5.1")
        tag_annotated(repo, "v0.9.0")
        add_commit(repo, "发布提交\n\nRelease-Target: v0.9.0\n")
        result = run_check(repo)
        ok = result.returncode == 1 and "已存在" in result.stdout
        record("TS06", "目标 tag 已存在且不指向 HEAD", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts07", state="released", tag="v0.5.1", version="0.5.1")
        tag_annotated(repo, "v0.5.1")
        result = run_check(repo, "--declaration-file", str(declaration_file(repo, "普通提交\n")))
        ok = result.returncode == 0
        record("TS07", "提交阶段：无声明", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts08", state="development", tag="v0.9.0", version="0.9.0")
        result = run_check(
            repo,
            "--declaration-file",
            str(declaration_file(repo, "发布提交\n\nRelease-Target: v0.9.0\n")),
        )
        ok = result.returncode == 1 and "release_state" in result.stdout
        record("TS08", "提交阶段：声明但 manifest 为 development", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts09", state="released", tag="v0.9.0", version="0.9.0")
        result = run_check(
            repo,
            "--declaration-file",
            str(
                declaration_file(
                    repo,
                    "发布提交\n\nRelease-Target: v0.9.0\n\n"
                    "Hook-Bypass: release-bootstrap\nHook-Bypass-Verified: v0.9.0\n",
                )
            ),
        )
        ok = result.returncode == 1 and "已撤除" in result.stdout
        record("TS09", "提交阶段：带 release-bootstrap trailer", ok, f"rc={result.returncode}")

        repo = make_repo(outer / "ts10", state="released", tag="v0.9.0", version="0.9.0")
        result = run_check(
            repo,
            "--declaration-file",
            str(
                declaration_file(
                    repo,
                    "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
                    "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-900\n",
                )
            ),
        )
        ok = result.returncode == 0
        record("TS10", "提交阶段：带 pin-review-debt trailer", ok, f"rc={result.returncode}")

        def debt_repo(name: str) -> Path:
            repo = make_repo(
                outer / name, state="development", tag="v0.5.1", version="0.5.1", todo=True
            )
            tag_annotated(repo, "v0.5.1")
            return repo

        repo = debt_repo("ts11")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-129\n",
        )
        result = run_check(repo)
        ok = result.returncode == 1 and "已关闭" in result.stdout
        record("TS11", "pin-review-debt 引用 HEAD 快照中已关闭的 T-129", ok, f"rc={result.returncode}")

        repo = debt_repo("ts12")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-9999\n",
        )
        result = run_check(repo)
        ok = (
            result.returncode == 1
            and "含非法编号" in result.stdout
            and "T-9999" in result.stdout
        )
        record(
            "TS12",
            "pin-review-debt 引用不存在的 T-9999（非法编号分支）",
            ok,
            f"rc={result.returncode}",
        )

        repo = debt_repo("ts13")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\nHook-Bypass-Reason: 测试\n",
        )
        result = run_check(repo)
        ok = result.returncode == 1 and "Hook-Bypass-Items" in result.stdout
        record("TS13", "pin-review-debt 缺 Hook-Bypass-Items", ok, f"rc={result.returncode}")

        repo = debt_repo("ts14")
        commit_trailer(
            repo,
            "发布引导残留\n\nHook-Bypass: release-bootstrap\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Verified: v0.5.1\n",
        )
        result = run_check(repo)
        ok = result.returncode == 1 and "已撤除" in result.stdout
        record("TS14", "HEAD 带 release-bootstrap + Verified", ok, f"rc={result.returncode}")

        repo = debt_repo("ts15")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-235\n",
        )
        result = run_check(repo)
        ok = result.returncode == 0 and "[错误]" not in result.stdout
        record("TS15", "pin-review-debt 引用 HEAD 快照中 open 的 T-235", ok, f"rc={result.returncode}")

        repo = debt_repo("ts16")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-235\n",
        )
        (repo / "TODO.md").write_text(
            TODO_TEXT.replace(
                "| T-235 | M7 | 治理 | ADR | — | `open` |",
                "| T-235 | M7 | 治理 | ADR | — | `done` |",
            ),
            encoding="utf-8",
        )
        result = run_check(repo)
        ok = result.returncode == 0 and "已关闭" not in result.stdout
        record("TS16", "T-207：工作区已关闭、HEAD 快照仍 open", ok, f"rc={result.returncode}")

        repo = debt_repo("ts17")
        commit_trailer(
            repo,
            "钉扎面例外\n\nHook-Bypass: pin-review-debt\n"
            "Hook-Bypass-Reason: 测试\nHook-Bypass-Items: T-998\n",
        )
        result = run_check(repo)
        ok = result.returncode == 1 and "不在 TODO.md 中" in result.stdout
        record("TS17", "pin-review-debt 引用编号合法但不存在的 T-998", ok, f"rc={result.returncode}")

        def pending_repo(name: str) -> Path:
            """待发布声明仓：manifest 为 released/v9.9.9，目标 tag 不创建（批次 0188）。"""
            repo = make_repo(
                outer / name, state="released", tag="v9.9.9", version="9.9.9", todo=True
            )
            tag_annotated(repo, "v0.5.1")
            return repo

        repo = pending_repo("ts18")
        commit_trailer(
            repo,
            "发布提交\n\nRelease-Target: v9.9.9\n\n"
            "Hook-Bypass: release-bootstrap\nHook-Bypass-Reason: 测试\n"
            "Hook-Bypass-Verified: v9.9.9\n",
        )
        result = run_check(repo)
        ok = (
            result.returncode == 1
            and "已撤除" in result.stdout
            and "待发布声明" in result.stdout
        )
        record("TS18", "待发布声明 + release-bootstrap（前置核查）", ok, f"rc={result.returncode}")

        repo = pending_repo("ts19")
        commit_trailer(
            repo,
            "发布提交\n\nRelease-Target: v9.9.9\n\n"
            "Hook-Bypass: pin-review-debt\nHook-Bypass-Reason: 测试\n"
            "Hook-Bypass-Items: T-129\n",
        )
        result = run_check(repo)
        ok = result.returncode == 1 and "已关闭" in result.stdout
        record("TS19", "待发布声明 + pin-review-debt 引用已关闭 T-129", ok, f"rc={result.returncode}")

        repo = pending_repo("ts20")
        commit_trailer(
            repo,
            "发布提交\n\nRelease-Target: v9.9.9\n\n"
            "Hook-Bypass: pin-review-debt\nHook-Bypass-Reason: 测试\n"
            "Hook-Bypass-Items: T-235\n",
        )
        result = run_check(repo)
        ok = (
            result.returncode == 0
            and "待发布声明" in result.stdout
            and "[错误]" not in result.stdout
        )
        record("TS20", "待发布声明 + pin-review-debt 引用 open 的 T-235", ok, f"rc={result.returncode}")

    print("| 编号 | 场景 | 结果 | 证据 |")
    print("|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    print()
    print(f"状态核对测试 {len(rows)} 条，符合预期 {len(rows) - failures} 条。")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
