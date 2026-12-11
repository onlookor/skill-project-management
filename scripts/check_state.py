#!/usr/bin/env python3
"""以 git ls-files 为准核对 STATE.md，核对 manifest.json 与最新 annotated tag 的一致性，
并识别提交信息中的 `Release-Target` 待发布声明（批次 0186，T-129）。

用法：python3 scripts/check_state.py
      python3 scripts/check_state.py --declaration-file <提交信息文件>
退出码：0 = 通过；1 = 存在错误；2 = STATE.md 或 manifest.json 结构无法解析。
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

STATE_FILE = "STATE.md"
MANIFEST_FILE = "manifest.json"

STATE_ENTRY_RE = re.compile(r"^-\s+`([a-z_]+)`：")
TABLE_ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*`([^`]+)`")


def repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if result.returncode != 0:
        print("[错误] 当前目录不在 git 仓库中，无法对账。")
        sys.exit(2)
    return Path(result.stdout.strip())


def tracked_files(root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True
    )
    if result.returncode != 0:
        print("[错误] git ls-files 执行失败。")
        sys.exit(2)
    return [p for p in result.stdout.split("\0") if p]


def parse_state(text: str):
    allowed: list[str] = []
    defaults: list[tuple[str, str]] = []
    exceptions: list[tuple[str, str]] = []
    section = None

    for line in text.splitlines():
        if line.startswith("**状态取值**"):
            section = "allowed"
            continue
        if line.startswith("## 目录默认值"):
            section = "defaults"
            continue
        if line.startswith("## 例外"):
            section = "exceptions"
            continue
        if line.startswith("## "):
            section = None
            continue

        if section == "allowed":
            match = STATE_ENTRY_RE.match(line)
            if match:
                allowed.append(match.group(1))
        elif section in ("defaults", "exceptions"):
            match = TABLE_ROW_RE.match(line)
            if match:
                target = (defaults if section == "defaults" else exceptions)
                target.append((match.group(1), match.group(2)))
    return allowed, defaults, exceptions


def resolve(path: str, defaults: list[tuple[str, str]]):
    matches = []
    for prefix, status in defaults:
        if prefix == "./":
            if "/" not in path:
                matches.append((0, status))
        elif path.startswith(prefix):
            matches.append((len(prefix), status))
    if not matches:
        return None
    return max(matches, key=lambda item: item[0])[1]


RELEASE_STATES = {"development", "released"}

RELEASE_TARGET_PREFIX = "Release-Target:"
# 发布引导通道已于批次 0186（T-129）撤除：这两个 trailer 一律拒绝。
RETIRED_TRAILER_PREFIXES = ("Hook-Bypass: release-bootstrap", "Hook-Bypass-Verified:")


def parse_tag_version(tag: str):
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", tag)
    return tuple(int(part) for part in match.groups()) if match else None


def git_output(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def head_message(root: Path) -> str:
    result = git_output(root, "log", "-1", "--format=%B")
    return result.stdout if result.returncode == 0 else ""


def tag_exists(root: Path, tag: str) -> bool:
    result = git_output(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}")
    return result.returncode == 0


def read_declaration(message: str) -> tuple[str | None, list[str]]:
    """取出提交信息中的 `Release-Target` 声明；值须匹配 `v<major>.<minor>.<patch>`。"""
    values = [
        line[len(RELEASE_TARGET_PREFIX):].strip()
        for line in message.splitlines()
        if line.startswith(RELEASE_TARGET_PREFIX)
    ]
    if not values:
        return None, []
    if len(set(values)) > 1:
        return None, [
            f"[错误] 提交信息含多个不一致的 `{RELEASE_TARGET_PREFIX}` 声明："
            + "、".join(values)
        ]
    value = values[0]
    if parse_tag_version(value) is None:
        return None, [
            f"[错误] `{RELEASE_TARGET_PREFIX}` 的值 `{value}` 不符合 `v<major>.<minor>.<patch>`"
        ]
    return value, []


def retired_trailer_errors(message: str) -> list[str]:
    """发布引导通道已撤除（批次 0186，T-129）：残留 trailer 一律拒绝。"""
    for line in message.splitlines():
        if line.startswith(RETIRED_TRAILER_PREFIXES):
            return [
                "[错误] 发布引导通道已撤除（批次 0186，T-129），发布改用 `Release-Target` + `pre-push`；"
                f"`{line.split(':', 1)[0]}` 不再被接受"
            ]
    return []


def load_manifest(root: Path) -> tuple[str, str, str]:
    """返回 (package_version, release_tag, release_state)；结构问题以 2 退出。"""
    manifest_path = root / MANIFEST_FILE
    if not manifest_path.is_file():
        print(f"[错误] 未找到 {MANIFEST_FILE}，无法核对发布点。")
        sys.exit(2)
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"[错误] {MANIFEST_FILE} 不是合法 JSON，无法核对发布点。")
        sys.exit(2)

    version = manifest.get("package_version")
    release_tag = manifest.get("release_tag")
    if not version or not release_tag:
        print(f"[错误] {MANIFEST_FILE} 缺少 package_version 或 release_tag。")
        sys.exit(2)

    release_state = manifest.get("release_state", "released")
    if release_state not in RELEASE_STATES:
        print(
            f"[错误] {MANIFEST_FILE} 的 release_state 非法：`{release_state}`"
            "（只允许 development / released）。"
        )
        sys.exit(2)
    return version, release_tag, release_state


def check_declaration(
    root: Path,
    declared: str,
    version: str,
    release_tag: str,
    release_state: str,
    *,
    commit_stage: bool,
) -> tuple[list[str], list[str], bool]:
    """核对 `Release-Target` 声明与 manifest、目标 tag 的关系。

    返回 (错误, 警告, 是否待发布)。`commit_stage=True` 表示提交阶段：目标 tag 只要已存在即报错
    （发布 tag 不可复用）；否则（读 HEAD 提交信息）只有「已存在却不指向 HEAD」才报错。
    """
    if release_state != "released":
        return (
            [
                f"[错误] 提交信息声明 `Release-Target: {declared}`，但 manifest 的 "
                f"release_state 为 `{release_state}`；待发布声明只适用于 released"
            ],
            [],
            False,
        )
    if release_tag != declared or version != declared[1:]:
        return (
            [
                f"[错误] 待发布声明 `Release-Target: {declared}` 与 manifest 不一致"
                f"（release_tag `{release_tag}`、package_version `{version}`）"
            ],
            [],
            False,
        )
    if not tag_exists(root, declared):
        if commit_stage:
            return [], [], False
        return (
            [],
            [
                f"[警告] 待发布声明已登记（`Release-Target: {declared}`），目标 tag 尚未创建；"
                "创建 annotated tag 后须复跑本检查"
            ],
            True,
        )
    if commit_stage:
        return (
            [
                f"[错误] 待发布声明的 tag `{declared}` 已存在；发布 tag 不可复用，"
                "提交阶段的声明要求目标 tag 尚未创建"
            ],
            [],
            False,
        )
    declared_commit = git_output(root, "rev-parse", f"{declared}^{{commit}}")
    head = git_output(root, "rev-parse", "HEAD")
    if declared_commit.returncode != 0 or head.returncode != 0:
        return ([f"[错误] 无法解析 HEAD 或 tag `{declared}` 的提交，无法确认发布点"], [], False)
    if declared_commit.stdout.strip() != head.stdout.strip():
        return (
            [
                f"[错误] 待发布声明的 tag `{declared}` 已存在却不指向 HEAD"
                f"（当前 {head.stdout.strip()[:12]}）；待发布声明不能豁免已存在的 tag"
            ],
            [],
            False,
        )
    return [], [], False


def check_declaration_file(root: Path, path: Path) -> tuple[list[str], list[str]]:
    """提交阶段入口：只核对给定提交信息文件中的 `Release-Target` 声明。"""
    try:
        message = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [f"[错误] 无法读取提交信息文件 {path}：{exc}"], []

    errors = retired_trailer_errors(message)
    declared, decl_errors = read_declaration(message)
    errors.extend(decl_errors)
    if declared is None:
        return errors, []

    version, release_tag, release_state = load_manifest(root)
    decl_errors, _, _ = check_declaration(
        root, declared, version, release_tag, release_state, commit_stage=True
    )
    errors.extend(decl_errors)
    return errors, []


def check_release(root: Path) -> tuple[list[str], list[str], str]:
    """核对 manifest.json 与最新 annotated tag，并识别待发布声明。结构无法解析时以 2 退出。

    release_state 必须显式声明：development 或 released；缺失按 released 严格处理。
    development 只把“HEAD 领先于 tag”降为警告，tag 名/版本号/annotated/祖先关系仍严格校验。
    HEAD 提交信息含 `Release-Target: <tag>` 且与 manifest 一致、目标 tag 尚未创建时只输出警告
    （待发布）；目标 tag 已存在却不指向 HEAD 仍报错；HEAD 就是 tag 提交时不因声明放宽任何校验。
    """
    version, release_tag, release_state = load_manifest(root)

    errors: list[str] = []
    warnings: list[str] = []

    declared, decl_errors = read_declaration(head_message(root))
    errors.extend(decl_errors)
    if declared is not None and not decl_errors:
        decl_errors, decl_warnings, pending = check_declaration(
            root, declared, version, release_tag, release_state, commit_stage=False
        )
        errors.extend(decl_errors)
        warnings.extend(decl_warnings)
        if pending:
            return errors, warnings, f"{version} ↔ {release_tag}（{release_state}，待发布）"

    result = git_output(root, "describe", "--abbrev=0")
    if result.returncode != 0:
        errors.append("[错误] 仓库中没有可用的 annotated tag，无法核对发布点。")
        return errors, warnings, ""

    tag = result.stdout.strip()
    tag_type = git_output(root, "cat-file", "-t", f"refs/tags/{tag}")
    if tag_type.returncode != 0 or tag_type.stdout.strip() != "tag":
        errors.append(f"[错误] tag `{tag}` 不是 annotated tag，不能作为发布点")
    if tag != release_tag:
        errors.append(
            f"[错误] manifest release_tag `{release_tag}` 与最新 annotated tag `{tag}` 不一致"
        )
    expected = tag[1:] if tag.startswith("v") else tag
    if version != expected:
        errors.append(
            f"[错误] manifest package_version `{version}` 与 tag `{tag}` 推得的版本 `{expected}` 不一致"
        )

    head = git_output(root, "rev-parse", "HEAD")
    tag_commit = git_output(root, "rev-parse", f"{tag}^{{commit}}")
    if head.returncode != 0 or tag_commit.returncode != 0:
        errors.append(f"[错误] 无法解析 HEAD 或 tag `{tag}` 的提交，无法确认发布点")
    elif head.stdout.strip() != tag_commit.stdout.strip():
        ancestor = subprocess.run(
            ["git", "merge-base", "--is-ancestor", tag_commit.stdout.strip(), "HEAD"],
            cwd=root,
        )
        if release_state == "development" and ancestor.returncode == 0:
            ahead = git_output(root, "rev-list", "--count", f"{tag}..HEAD")
            count = ahead.stdout.strip() if ahead.returncode == 0 else "未知数量"
            warnings.append(
                f"[警告] 开发态（release_state=development）：HEAD 领先 `{tag}` {count} 个提交；"
                "发布点未重定，发布时须更新 release_state 与 tag"
            )
        elif release_state == "development":
            errors.append(
                f"[错误] HEAD 与 tag `{tag}` 分叉（tag 不是 HEAD 的祖先），"
                "开发态豁免不适用"
            )
        else:
            errors.append(
                f"[错误] annotated tag `{tag}` 未指向 HEAD（当前 {head.stdout.strip()[:12]}），"
                "发布点与工作区不一致；开发中须显式声明 release_state=development"
            )
    return errors, warnings, f"{version} ↔ {tag}（{release_state}）"


def main() -> int:
    parser = argparse.ArgumentParser(description="STATE.md 对账与发布一致性核对")
    parser.add_argument(
        "--declaration-file",
        metavar="PATH",
        help="提交阶段入口：只核对给定提交信息文件中的 Release-Target 声明",
    )
    args = parser.parse_args()

    root = repo_root()

    if args.declaration_file:
        decl_errors, _ = check_declaration_file(root, Path(args.declaration_file))
        if decl_errors:
            for item in decl_errors:
                print(item)
            print(f"[失败] {len(decl_errors)} 项错误。")
            return 1
        return 0

    state_path = root / STATE_FILE
    if not state_path.is_file():
        print(f"[错误] 未找到 {STATE_FILE}。")
        return 2

    allowed, defaults, exceptions = parse_state(state_path.read_text(encoding="utf-8"))
    if not allowed or not defaults:
        print(f"[错误] {STATE_FILE} 缺少“状态取值”或“目录默认值”，无法解析。")
        return 2

    errors: list[str] = []
    files = tracked_files(root)
    exception_map: dict[str, str] = {}

    for path, status in exceptions:
        if path in exception_map:
            errors.append(f"[错误] 例外表重复登记：{path}")
        exception_map[path] = status
        if status not in allowed:
            errors.append(f"[错误] 状态值非法：例外 {path} -> `{status}`")
        if path not in files:
            errors.append(f"[错误] 登了不存在的文件：{path}（未被 git 跟踪）")

    for prefix, status in defaults:
        if status not in allowed:
            errors.append(f"[错误] 状态值非法：默认值 `{prefix}` -> `{status}`")

    unresolved = []
    for path in files:
        status = exception_map.get(path) or resolve(path, defaults)
        if status is None:
            unresolved.append(path)
        elif status not in allowed:
            errors.append(f"[错误] 状态值非法：{path} -> `{status}`")

    for path in unresolved:
        errors.append(f"[错误] 漏登：{path}（无匹配的目录默认值，且不在例外表）")

    release_errors, release_warnings, release_summary = check_release(root)
    errors.extend(release_errors)

    print(
        f"STATE 对账：{len(files)} 个跟踪文件，"
        f"{len(defaults)} 条目录默认值，{len(exceptions)} 条例外，"
        f"状态取值 {len(allowed)} 个"
    )
    if release_summary:
        print(f"发布一致性：manifest {release_summary}")
    for item in release_warnings:
        print(item)
    if errors:
        for item in errors:
            print(item)
        print(f"[失败] {len(errors)} 项错误。")
        return 1

    print("[通过] 全部跟踪文件均有合法状态，例外表无悬空条目；发布点一致。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
