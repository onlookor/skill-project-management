#!/usr/bin/env python3
"""台账不变量：登记键集合 == 两个 pins 中仍无复核声明的对象集合（ADR-0026）。

`scripts/no-review-declarations.json` 是复核状态的派生文件——派生物钉状态，
不钉内容。本检查器不读台账内容哈希、不要求复核产物，只比对集合：

  - checker 组：台账 `checker` 键集合 == `scripts/checker-pins.json` `scripts`
    中 basis 为固定字面量 `无复核声明（不构成认可，不放行）` 的对象集合；
  - spec 组：台账 `spec` 键集合 == `scripts/spec-pins.json` `sections` 中
    同一字面量的区段集合。

多一条、少一条、组别错位都报，输出差集（具体键名与方向），不报「总数不等」。

退出码：0 = 一致；1 = 不一致；4 = 程序自身不可用（pins 或台账缺失、不可解析、
台账条目缺必需字段）。

用法：
  python3 scripts/check_ledger_invariant.py
  python3 scripts/check_ledger_invariant.py --self-test   # 内置正负例，不另建 test 文件
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

DECLARATION = "无复核声明（不构成认可，不放行）"
LEDGER = Path("scripts/no-review-declarations.json")
CHECKER_PINS = Path("scripts/checker-pins.json")
SPEC_PINS = Path("scripts/spec-pins.json")
REQUIRED_FIELDS = ("reason", "missing_review", "due", "owner", "todo")
GROUPS = ("checker", "spec")


class Unusable(Exception):
    """输入件缺失或形状坏：无法评估，不得视为通过。"""


def load_json(path: Path) -> dict:
    if not path.is_file():
        raise Unusable(f"缺少输入件：{path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise Unusable(f"输入件不可解析：{path}（{exc}）") from exc
    if not isinstance(data, dict):
        raise Unusable(f"输入件顶层不是对象：{path}")
    return data


def declaration_keys(pins: dict, group_key: str, path: Path) -> set[str]:
    entries = pins.get(group_key)
    if not isinstance(entries, dict):
        raise Unusable(f"{path} 缺少 `{group_key}` 对象或其形状坏")
    keys: set[str] = set()
    for name, entry in entries.items():
        if not isinstance(entry, dict):
            raise Unusable(f"{path} 登记项 {name} 不是对象")
        if entry.get("basis") == DECLARATION:
            keys.add(name)
    return keys


def ledger_groups(root: Path) -> dict[str, set[str]]:
    data = load_json(root / LEDGER)
    groups: dict[str, set[str]] = {}
    for group in GROUPS:
        entries = data.get(group)
        if not isinstance(entries, dict):
            raise Unusable(f"台账缺少 `{group}` 组或其形状坏")
        for name, entry in entries.items():
            if not isinstance(entry, dict):
                raise Unusable(f"台账 {group}/{name} 不是对象")
            missing = [f for f in REQUIRED_FIELDS if f not in entry]
            if missing:
                raise Unusable(f"台账 {group}/{name} 缺必需字段：{'、'.join(missing)}")
        groups[group] = set(entries)
    return groups


def check(root: Path) -> tuple[int, list[str]]:
    try:
        expected = {
            "checker": declaration_keys(
                load_json(root / CHECKER_PINS), "scripts", CHECKER_PINS
            ),
            "spec": declaration_keys(
                load_json(root / SPEC_PINS), "sections", SPEC_PINS
            ),
        }
        actual = ledger_groups(root)
    except Unusable as exc:
        return 4, [str(exc)]

    errors: list[str] = []
    for group in GROUPS:
        other = "spec" if group == "checker" else "checker"
        for name in sorted(actual[group] & actual[other]):
            errors.append(f"组别重复：{name} 同时登记在 checker 与 spec 两组")
    expected_group: dict[str, str] = {}
    for group in GROUPS:
        for name in expected[group]:
            expected_group[name] = group
    actual_group: dict[str, str] = {}
    for group in GROUPS:
        for name in actual[group]:
            actual_group.setdefault(name, group)
    for name in sorted(set(expected_group) | set(actual_group)):
        want = expected_group.get(name)
        have = actual_group.get(name)
        if want is not None and have is not None and want != have:
            errors.append(
                f"组别错位：{name} 登记在台账 {have} 组，但其无复核声明在 {want} pins"
            )
        elif want is None:
            errors.append(
                f"台账多一条（{have}）：{name} —— 该对象在 pins 中已不处无复核声明状态，应删除登记"
            )
        elif have is None:
            errors.append(
                f"台账少一条（{want}）：{name} —— pins 中为无复核声明但台账未登记"
            )
    return (1 if errors else 0), errors


def _fields(reason: str = "自测") -> dict:
    return {
        "reason": reason,
        "missing_review": "自测占位",
        "due": "自测",
        "owner": "自测",
        "todo": "T-000",
    }


def _fixture(root: Path) -> None:
    """最小一致场景：checker 侧 a.py、spec 侧 S#1 各一条 DECLARATION。"""
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    (root / CHECKER_PINS).write_text(
        json.dumps(
            {
                "version": 1,
                "scripts": {
                    "a.py": {"sha256": "0" * 64, "basis": DECLARATION},
                    "b.py": {"sha256": "1" * 64, "basis": "非同源复核：略"},
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / SPEC_PINS).write_text(
        json.dumps(
            {
                "version": 2,
                "sections": {
                    "S#1": {"sha256": "2" * 64, "basis": DECLARATION},
                    "S#2": {"sha256": "3" * 64, "basis": "非同源复核：略"},
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (root / LEDGER).write_text(
        json.dumps(
            {
                "version": 1,
                "checker": {"a.py": _fields()},
                "spec": {"S#1": _fields()},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _ledger(root: Path) -> dict:
    return json.loads((root / LEDGER).read_text(encoding="utf-8"))


def _save_ledger(root: Path, data: dict) -> None:
    (root / LEDGER).write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf-8"
    )


def self_test() -> int:
    cases: list[tuple[str, int, str]] = []

    def record(label: str, rc: int, want_rc: int, out: list[str], want: str) -> None:
        ok = rc == want_rc and (want == "" or any(want in line for line in out))
        cases.append((label, rc, "" if ok else f"期望 rc={want_rc} 且含「{want}」，实际 {out}"))

    with tempfile.TemporaryDirectory(prefix="ledger-invariant-") as tmp:
        root = Path(tmp)

        _fixture(root)
        rc, out = check(root)
        record("一致 → 0", rc, 0, out, "")

        data = _ledger(root)
        data["checker"]["ghost.py"] = _fields()
        _save_ledger(root, data)
        rc, out = check(root)
        record("台账多一条 → 1（差集含键名）", rc, 1, out, "台账多一条（checker）：ghost.py")

        _fixture(root)
        data = _ledger(root)
        del data["checker"]["a.py"]
        _save_ledger(root, data)
        rc, out = check(root)
        record("台账少一条 → 1（差集含键名）", rc, 1, out, "台账少一条（checker）：a.py")

        _fixture(root)
        data = _ledger(root)
        data["spec"]["a.py"] = data["checker"].pop("a.py")
        _save_ledger(root, data)
        rc, out = check(root)
        record("组别错位 → 1（只报错位，不重复报多/少）", rc, 1, out, "组别错位：a.py")
        if rc == 1 and any(("多一条" in l or "少一条" in l) for l in out):
            cases.append(("组别错位不连带多/少误报", rc, f"连带误报：{out}"))

        _fixture(root)
        data = _ledger(root)
        del data["checker"]["a.py"]["due"]
        _save_ledger(root, data)
        rc, out = check(root)
        record("台账缺字段 → 4", rc, 4, out, "缺必需字段：due")

        _fixture(root)
        (root / LEDGER).unlink()
        rc, out = check(root)
        record("台账缺失 → 4", rc, 4, out, "缺少输入件")

        _fixture(root)
        (root / CHECKER_PINS).unlink()
        rc, out = check(root)
        record("pins 缺失 → 4", rc, 4, out, "缺少输入件")

        _fixture(root)
        (root / LEDGER).write_text("{broken", encoding="utf-8")
        rc, out = check(root)
        record("台账不可解析 → 4", rc, 4, out, "不可解析")

    failed = 0
    for label, rc, why in cases:
        if why:
            failed += 1
            print(f"[FAIL] {label}：rc={rc} {why}")
        else:
            print(f"[PASS] {label}（rc={rc}）")
    print(f"self-test：{len(cases) - failed}/{len(cases)} 通过")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    parser.add_argument("--self-test", action="store_true", help="运行内置正负例")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    rc, errors = check(root)
    if rc == 0:
        print("[一致] 台账键集合与两个 pins 的无复核声明对象集合恰好相等（checker/spec 两组）。")
        return 0
    tag = "[不可用]" if rc == 4 else "[不一致]"
    for line in errors:
        print(f"{tag} {line}")
    return rc


if __name__ == "__main__":
    sys.exit(main())