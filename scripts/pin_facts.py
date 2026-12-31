#!/usr/bin/env python3
"""钉扎检查器共用的 git 取证函数（T-163/T-164，批次 0339）。

`check_checker_pins.py`、`check_spec_pins.py`、`check_three_table.py` 的基线取证
统一走本模块，消除重复实现并收紧绕过面：

  - 所有取证一律带 `--no-replace-objects`：`git replace` 不得替换基线内容、
    对象类型或祖先关系；
  - `resolve_commit()` 只认对象名（7–40 位十六进制前缀），经 `rev-parse
    --disambiguate=<前缀>` 只枚举对象库候选，不解析 ref 名；唯一且类型为 commit
    的候选才返回完整对象 id（纯十六进制命名的 ref 如标签 `deadbeef` 不被接受）；
  - `baseline_blob()` / `is_head_ancestor()` 是基线内容与祖先关系的唯一实现，
    调用方须传入 `resolve_commit()` 已解析出的完整对象 id。
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

HEX_RE = re.compile(r"[0-9a-f]{7,40}")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "--no-replace-objects", *args], cwd=root, capture_output=True
    )


def resolve_commit(root: Path, ref: str) -> str | None:
    """把提交号（含缩写）解析为完整对象 id；只认对象名，不认 ref 名。"""
    if HEX_RE.fullmatch(ref) is None:
        return None
    found = subprocess.run(
        ["git", "--no-replace-objects", "rev-parse", f"--disambiguate={ref}"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if found.returncode != 0:
        return None
    commits: list[str] = []
    for oid in found.stdout.split():
        kind = _git(root, "cat-file", "-t", oid)
        if kind.returncode == 0 and kind.stdout.decode("ascii", "replace").strip() == "commit":
            commits.append(oid)
    return commits[0] if len(commits) == 1 else None


def baseline_blob(root: Path, sha: str, path: str) -> bytes | None:
    """`git --no-replace-objects show <sha>:<path>` 的原始字节；取不到返回 None。"""
    shown = _git(root, "show", f"{sha}:{path}")
    return shown.stdout if shown.returncode == 0 else None


def is_head_ancestor(root: Path, ref: str) -> bool:
    """`ref` 是否为 HEAD 的祖先提交。"""
    return _git(root, "merge-base", "--is-ancestor", ref, "HEAD").returncode == 0
