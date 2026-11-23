#!/usr/bin/env python3
"""检查器绑定：受保护对象的哈希必须与 registry 登记一致。

受保护对象以 `scripts/checker-pins.json` 的 `scripts` 键为**唯一作用域**（ADR-0029 甲一）：
当前登记 12 个运行期相关对象（含本脚本自身）与 `.githooks/pre-commit`（钩子本身就是
验证链的一环）。不再 `git ls-files` 全仓枚举强制登记；未登记的维护期脚本只以信息行
报数（`维护期脚本 N 个（未钉扎）`），不计入错误，`--write` 也不自动新增键。

`scripts/no-review-declarations.json`（例外登记表）**不在内容钉扎面内**（ADR-0026：
派生物钉状态，不钉内容）——它改由 `scripts/check_ledger_invariant.py` 校验不变量
（登记键集合 == 两个 pins 中仍无复核声明的对象集合）；本脚本仍交叉校验其登记项
与 basis 的一致性（见下）。

basis 只有两种合法形态：
  1. 合格的非同源复核记录：含 `非同源复核：`、`复核产物：<仓库外存在的文件>`、
     `sha256：<64 位>`（与产物实算一致）、`复核基线：<HEAD 的祖先提交>`、
     唯一一条精确等值的 `区段：`，以及**行尾**结论词（`实质收敛`/`认可`/`通过`，
     后面不得跟括号补充）；并且**该基线处的对象内容必须与当前工作区字节一致**——
     复核只对内容负责，对象在基线之后被改过即 basis 失效，必须重新取证；
  2. 固定字面量 `无复核声明（不构成认可，不放行）`——它**不构成认可、也不放行**，
     登记项会持续报错，只能以 `git commit --no-verify` 提交，并须在
     `scripts/no-review-declarations.json` 与 `TODO.md` 到期项中留痕（AGENTS.md 3.5.3）。
不存在“待复核”之类的自我声明通行证：任何自我声明都不会让检查器返回 0。

`--write` 在对象哈希未变时也允许用合格复核记录替换无复核声明或已失效的 basis：
只换 `basis`，不改 `sha256`、不动 `invalidated` 标记（显式失效只能人工增删），
使“声明 → 复核”在不改内容的前提下可达（T-216，与 check_spec_pins.py 的 T-213 同构）。

附带漂移检测：validation/pinned/checker.py 是验收原型的只读快照，默认模式校验字节一致。
注意：这只是**漂移检测**，不是权限分离——文件都在同一工作区，同一方可以同改；
真正的分离需要 CI/受保护分支（见 ADR-0014）。

用法：
  python3 scripts/check_checker_pins.py
  python3 scripts/check_checker_pins.py --write --basis "非同源复核：... 复核产物：validation/reviews/x.md 复核基线：d8bf413"
退出码：0 = 一致；1 = 哈希不一致/对象缺失/basis 不合格；2 = 登记缺失或 basis 不合格。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PINS = Path("scripts/checker-pins.json")
REGISTRY = Path("scripts/no-review-declarations.json")
# 台账自身不再内容钉扎（ADR-0026），不在附加对象内。
EXTRA_PATHS = (".githooks/pre-commit",)
SNAPSHOT = Path("validation/pinned/checker.py")
SOURCE = Path("validation/checker-prototype/checker.py")
CONCLUSIONS = ("实质收敛", "认可", "通过")
# 唯一允许的“无复核”字面量：它记录事实，但不构成认可、也不放行。
DECLARATION = "无复核声明（不构成认可，不放行）"
REGISTRY_FIELDS = ("reason", "missing_review", "due", "owner", "todo")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_registry(root: Path) -> dict:
    path = root / REGISTRY
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("checker", {}) if isinstance(data, dict) else {}


def discover(root: Path) -> list[str]:
    """全仓 `.py`（含未跟踪但未被忽略者）+ 显式附加对象；仅用于统计维护期脚本数。"""
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.py"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if listed.returncode == 0:
        candidates = listed.stdout.split()
    else:
        candidates = [
            path.relative_to(root).as_posix()
            for path in root.rglob("*.py")
            if ".git" not in path.parts
        ]
    names = set(candidates)
    for name in EXTRA_PATHS:
        if (root / name).is_file():
            names.add(name)
    return sorted(names)


def load_pins(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "scripts": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def write_pins(path: Path, pins: dict) -> None:
    path.write_text(
        json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def valid_basis(root: Path, text: str, key: str) -> tuple[bool, str]:
    """basis 只接受合格的非同源复核记录；“无复核声明”记录事实但永不通过。

    五要素：`非同源复核：`、仓库外 `复核产物：`、与产物一致的 `sha256：`、
    `复核基线：`（HEAD 的祖先提交）、唯一且等值的 `区段：`、行尾结论词。
    另加内容一致性：`git show <复核基线>:<对象>` 必须与当前工作区字节一致，
    否则 basis 失效（复核只对当时的内容负责），须重新取证。
    """
    text = text.strip()
    if text == DECLARATION:
        return False, (
            "无复核声明：不构成认可，也不放行（例外只能 --no-verify 提交，并须在 "
            "scripts/no-review-declarations.json 与 TODO.md 到期项中留痕）"
        )
    if "非同源复核：" not in text:
        return False, "缺少 `非同源复核：` 前缀"
    artifact = re.search(r"复核产物：`?([^`\s；，、]+)`?", text)
    if artifact is None:
        return False, "缺少 `复核产物：<路径>`"
    artifact_path = Path(artifact.group(1))
    if not artifact_path.exists():
        return False, f"复核产物不存在：{artifact_path}"
    try:
        artifact_path.resolve().relative_to(root.resolve())
    except ValueError:
        pass
    else:
        return False, "复核产物位于本仓库内；转录件只作索引，不能作为 basis"
    baseline = re.search(r"复核基线：`?([0-9a-f]{7,40})`?", text)
    if baseline is None:
        return False, "缺少 `复核基线：<提交号>`"
    sha = baseline.group(1)
    exists = subprocess.run(
        ["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=root, capture_output=True
    )
    if exists.returncode != 0:
        return False, f"复核基线不存在：{sha}"
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", sha, "HEAD"],
        cwd=root,
        capture_output=True,
    )
    if ancestor.returncode != 0:
        return False, f"复核基线不是 HEAD 的祖先提交（无关提交）：{sha}"
    recorded = re.search(r"sha256：`?([0-9a-f]{64})`?", text)
    if recorded is None:
        return False, "缺少 `sha256：<64 位十六进制>`"
    if digest(artifact_path) != recorded.group(1):
        return False, "`sha256` 与复核产物不一致"
    segments = re.findall(r"区段：\s*`?([^`\s；，、]+)`?", text)
    if segments != [key]:
        return False, f"`区段：` 必须精确等于 {key} 且只出现一次"
    if re.search(r"结论：\s*(?:不|未|无法)", text) is not None:
        return False, "结论词被否定（`不予`/`未`/`无法` 前缀）"
    if re.search(
        rf"结论：\s*(?:{'|'.join(CONCLUSIONS)})(?=[ \t]*(?:$|[；;。]))", text, re.M
    ) is None:
        return False, (
            f"缺少结论词或其后紧跟补充说明（{'/'.join(CONCLUSIONS)}）；"
            "结论词后只允许行尾或 `；`/`。` 分隔，不得跟括号"
        )
    target = root / key
    if not target.is_file():
        return False, f"受保护对象不存在：{key}"
    shown = subprocess.run(
        ["git", "show", f"{sha}:{key}"], cwd=root, capture_output=True
    )
    if shown.returncode != 0:
        return False, f"复核基线 {sha} 中不存在对象 {key}"
    if shown.stdout != target.read_bytes():
        return False, (
            f"basis 失效：复核基线 {sha} 处的 {key} 内容与当前内容不一致，需重新取证"
            "（复核只对基线处的内容负责）"
        )
    return True, ""


def writable(root: Path, text: str, key: str) -> tuple[bool, str]:
    """`--write` 放行口径：合格复核记录，或无复核字面量（后者写入后仍会报错）。"""
    if text.strip() == DECLARATION:
        return True, ""
    return valid_basis(root, text, key)


def upgrade_basis(root: Path, key: str, entry: dict, bases: list[str]) -> str | None:
    """哈希未变时的 basis 升级：无复核声明或已失效的旧 basis 可换成合格复核记录。

    只换 basis：不改 sha256、不动 invalidated 标记（显式失效只能人工增删）。
    旧 basis 已合格或多候选均不合格时返回 None。
    """
    if not bases:
        return None
    stored = entry.get("basis")
    if (
        isinstance(stored, str)
        and stored != DECLARATION
        and valid_basis(root, stored, key)[0]
    ):
        return None
    for text in bases:
        candidate = text.strip()
        if candidate == DECLARATION:
            continue
        if valid_basis(root, candidate, key)[0]:
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    parser.add_argument("--pins", help="登记文件；默认 <root>/scripts/checker-pins.json")
    parser.add_argument("--snapshot", help="验收检查器快照；默认 validation/pinned/checker.py")
    parser.add_argument("--source", help="工作区验收检查器；默认 validation/checker-prototype/checker.py")
    parser.add_argument("--write", action="store_true", help="按当前哈希重写登记")
    parser.add_argument(
        "--basis",
        action="append",
        default=[],
        help="非同源复核记录（--write 且哈希有变化时必填；可重复，按 `区段：` 匹配对应对象）",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    pins_path = Path(args.pins) if args.pins else root / PINS
    snapshot = Path(args.snapshot) if args.snapshot else root / SNAPSHOT
    source = Path(args.source) if args.source else root / SOURCE

    pins = load_pins(pins_path)
    entries = pins.setdefault("scripts", {})
    # 受保护面以 registry 键为唯一作用域（ADR-0029 甲一）；全仓枚举只用于统计维护期脚本。
    names = sorted(entries)
    maintenance = sorted(set(discover(root)) - set(names))
    changed: list[str] = []
    changed_keys: list[str] = []
    for name in names:
        target = root / name
        if not target.is_file():
            changed.append(f"{name}：受保护对象不存在")
            changed_keys.append(name)
            continue
        actual = digest(target)
        if entries[name].get("sha256") != actual:
            changed.append(
                f"{name}：哈希不一致（登记 {entries[name].get('sha256', '')[:12]}，工作区 {actual[:12]}）"
            )
            changed_keys.append(name)

    if args.write:
        if changed and not args.basis:
            print("[错误] 检查器有改动，但未提供 --basis")
            for item in changed:
                print(f"  - {item}")
            return 2
        chosen: dict[str, str] = {}
        upgraded: list[str] = []
        for key in changed_keys:
            match = next(
                (text for text in args.basis if writable(root, text, key)[0]), None
            )
            if match is None:
                why = writable(root, args.basis[0], key)[1] if args.basis else "缺少 --basis"
                print(f"[错误] {key} 的 --basis 不合格：{why}")
                return 2
            chosen[key] = match.strip()
        for name in names:
            target = root / name
            if not target.is_file():
                print(f"[错误] {name}：受保护对象不存在，无法重冻")
                return 2
            actual = digest(target)
            entry = entries[name]
            if entry.get("sha256") != actual:
                entry["sha256"] = actual
                entry["basis"] = chosen[name]
                # 显式失效标记只能人工增删；--write 原样保留，不自动抹掉。
            else:
                entry.setdefault("sha256", actual)
                entry.setdefault("basis", DECLARATION)
                replacement = upgrade_basis(root, name, entry, args.basis)
                if replacement is not None:
                    entry["basis"] = replacement
                    upgraded.append(name)
        # registry 作用域：--write 不自动新增键，也不删除登记键。
        pins["version"] = 1
        pins["note"] = (
            "受保护对象的哈希登记：以本文件 scripts 键为唯一作用域（ADR-0029 甲一），"
            "当前 12 个运行期相关对象（含本脚本）与 .githooks/pre-commit；维护期脚本未钉扎。"
            "例外登记表 scripts/no-review-declarations.json 不在内容钉扎面内"
            "（ADR-0026：派生物钉状态不钉内容，由 check_ledger_invariant.py 校验不变量）。"
            "改动必须 --write --basis 并附非同源复核记录；无复核时只能写固定声明并以 "
            "--no-verify 提交。本文件与快照检测都不提供权限分离。"
        )
        write_pins(pins_path, pins)
        if source.exists() and snapshot != source:
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_bytes(source.read_bytes())
        print(
            f"[完成] 已登记 {len(entries)} 个对象（含本脚本），"
            f"维护期脚本 {len(maintenance)} 个未钉扎"
            f"（basis 升级 {len(upgraded)} 个）；快照已同步。"
        )
        return 0

    errors = list(changed)
    for name, entry in sorted(entries.items()):
        basis = entry.get("basis")
        if not basis:
            errors.append(f"{name}：登记项缺少 basis 裁定依据")
            continue
        ok, why = valid_basis(root, basis, name)
        if not ok:
            marked = entry.get("invalidated")
            suffix = f"；存储层已显式标记失效：{marked}" if marked else ""
            errors.append(f"{name}：basis 不合格：{why}{suffix}")
        elif entry.get("invalidated"):
            errors.append(
                f"{name}：存储层标记 basis 失效（{entry['invalidated']}），"
                "但当前 basis 可验证通过；须人工核实后移除该标记"
                "（--write 不自动清除）"
            )

    try:
        registry = load_registry(root)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[错误] 无法解析 {REGISTRY}：{exc}")
        return 2
    for name, entry in sorted(entries.items()):
        if entry.get("basis") == DECLARATION and name not in registry:
            errors.append(
                f"{name}：无复核声明未在 {REGISTRY} 登记"
                "（须含缺哪份复核、到期里程碑、责任人）"
            )
    for name, info in sorted(registry.items()):
        if name not in entries:
            errors.append(f"{REGISTRY}：登记项 {name} 不是受保护对象")
            continue
        if entries[name].get("basis") != DECLARATION:
            errors.append(f"{REGISTRY}：{name} 已有复核记录，应删除该例外登记")
        if not isinstance(info, dict):
            errors.append(f"{REGISTRY}：{name} 的登记项必须是对象")
            continue
        missing = [field for field in REGISTRY_FIELDS if not info.get(field)]
        if missing:
            errors.append(f"{REGISTRY}：{name} 缺少字段 {', '.join(missing)}")

    if source.exists() and snapshot.exists():
        if digest(source) != digest(snapshot):
            errors.append(
                "验收检查器与 validation/pinned/checker.py 快照不一致；"
                "请先复核快照再运行 --write（漂移检测，不等于权限分离）"
            )
    elif source.exists() != snapshot.exists():
        errors.append("验收检查器与快照只存在其一")

    for error in errors:
        print(f"[错误] {error}")
    print(f"维护期脚本 {len(maintenance)} 个（未钉扎）")
    print(
        f"检查器绑定：登记 {len(entries)} 个对象（含本脚本），"
        f"维护期脚本 {len(maintenance)} 个未钉扎，"
        f"快照 {'一致' if source.exists() and snapshot.exists() and digest(source) == digest(snapshot) else '不一致'}，"
        f"问题 {len(errors)}"
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
