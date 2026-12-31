#!/usr/bin/env python3
"""检查器绑定的负例/正例测试（可重复执行，只读工作区）。

钉扎面自 ADR-0029 甲一起以 `checker-pins.json` 的 `scripts` 键为唯一作用域：
`--write` 不再自动登记新对象，未登记的维护期脚本只报数不阻断。测试因此先把
受保护对象的空条目骨架写进临时登记表（PROTECTED_KEYS），再由 `--write` 填哈希
与 basis；下列用例凡涉及“登记键”，都指这组骨架键。

CP01 改普通检查器但不更新登记 → 阻断；
CP02 更新登记但不给 basis → 拒绝（退出 2）；
CP03 `--write --basis "测试"`（自由文本）→ 拒绝（退出 2）；
CP04 更新登记并给出合格的非同源复核记录（复核基线含当前内容）→ 通过；
CP05 把根检查器（验收原型）换成空壳 → 阻断；
CP06 删除 pre-commit 里的一条检查行 → 阻断；
CP07 验收检查器与快照不一致 → 阻断（漂移检测）；
CP08 仅把 basis 改成“结论：认可” → 阻断（默认模式校验 basis）；
CP09 basis 的 sha256 改一个字符 → 阻断；
CP10 basis 的复核产物改成仓库内文件 → 阻断；
CP11 basis 的区段写错 → 阻断；
CP12 结论词写成“不予认可” → 阻断（否定前缀）；
CP13 区段重复/带后缀 → 阻断（必须精确等值且只一条）；
CP14 复核基线写成不存在的 `deadbeef` → 阻断；
CP15 对非白名单对象用“初始登记：任意未复核改动” → 阻断（禁止前缀放行）；
CP16 对**白名单内**对象（check_state.py）用同一前缀 --write → 拒绝（退出 2，只有冻结基文或结构化待复核可放行）；
CP17 用冻结历史基文“初始登记”覆盖白名单对象的新改动 → 拒绝（旧状态不是新授权）；
CP21 对象在复核基线之后被改过（基线内容 ≠ 当前内容）→ 拒绝（basis 失效，须重新取证）。
CP22 哈希未变、旧 basis 为无复核声明、提供合格复核记录 → basis 升级，指纹不变；
CP23 旧 basis 已合格时，提供另一份合格记录也不无谓改写；
CP24 仅给无复核字面量时不误升级（声明不是升级候选）。
CP25 `check_ledger_invariant.py` 是登记键：改动不更新登记 → 阻断（T-205 之后该对象名不再豁免于钉扎面）。
CP26 `git replace` 把基线提交替换成当前内容所在提交 → 仍阻断（basis 失效，T-163）；
CP27 纯十六进制命名的标签（`deadbeef`→当前提交）冒充基线 → 阻断（复核基线不存在，T-163）。

用法：python3 scripts/test_checker_pins.py [--root DIR]
退出码：0 = 全部符合预期；1 = 至少一例不符。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# 钩子环境下 Git 会导出 GIT_DIR/GIT_WORK_TREE 等变量，覆盖 cwd；
# 测试必须剥掉这些变量，否则临时仓里的提交会落进真实仓库。
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

CHECKER = Path("scripts/check_checker_pins.py")

# 临时登记表的骨架键：钉扎面以 checker-pins.json 的 scripts 键为唯一作用域，
# --write 不自动新增键，所以测试要自己把受保护对象登记进来。
PROTECTED_KEYS = (
    "scripts/check_sample.py",
    ".githooks/pre-commit",
    "validation/checker-prototype/checker.py",
    "validation/pinned/checker.py",
    "scripts/check_state.py",
    "scripts/check_ledger_invariant.py",
)


def run(root: Path, base: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            str(root / CHECKER),
            "--root",
            str(base),
            "--pins",
            str(base / "scripts" / "checker-pins.json"),
            "--source",
            str(base / "validation" / "checker-prototype" / "checker.py"),
            "--snapshot",
            str(base / "validation" / "pinned" / "checker.py"),
            *extra,
        ],
        capture_output=True,
        text=True,
        env=GIT_ENV,
    )


def evidence(output: str, expected: str) -> str:
    hits = [line.strip() for line in output.splitlines() if expected in line]
    return "；".join(hits[:2]) if hits else f"（未命中：{expected}）"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]

    rows: list[tuple[str, str, str, str, str]] = []
    failures = 0
    with tempfile.TemporaryDirectory(prefix="pm-checker-pins-") as tmp:
        outer = Path(tmp)
        base = outer / "repo"
        base.mkdir()
        (base / "scripts").mkdir()
        (base / ".githooks").mkdir()
        (base / "validation" / "checker-prototype").mkdir(parents=True)
        (base / "validation" / "pinned").mkdir(parents=True)
        (base / "validation" / "reviews").mkdir(parents=True)
        registry = base / "scripts" / "no-review-declarations.json"
        registry.write_text(
            json.dumps({"version": 1, "checker": {}, "spec": {}}, ensure_ascii=False),
            encoding="utf-8",
        )
        sample = base / "scripts" / "check_sample.py"
        sample.write_text("print('checker v1')\n", encoding="utf-8")
        guarded = base / "scripts" / "check_state.py"
        guarded.write_text("print('state v1')\n", encoding="utf-8")
        ledger = base / "scripts" / "check_ledger_invariant.py"
        ledger.write_text("print('ledger invariant v1')\n", encoding="utf-8")
        (base / "scripts" / "checker-pins.json").write_text(
            json.dumps(
                {"version": 1, "scripts": {key: {} for key in PROTECTED_KEYS}},
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        precommit = base / ".githooks" / "pre-commit"
        precommit.write_text(
            "#!/bin/sh\npython3 scripts/check_state.py\npython3 scripts/check_anchors.py\n",
            encoding="utf-8",
        )
        source = base / "validation" / "checker-prototype" / "checker.py"
        snapshot = base / "validation" / "pinned" / "checker.py"
        source.write_text("# acceptance checker v1\n", encoding="utf-8")
        snapshot.write_bytes(source.read_bytes())
        subprocess.run(["git", "init", "-q"], cwd=base, check=True, env=GIT_ENV)
        subprocess.run(["git", "add", "-A"], cwd=base, check=True, env=GIT_ENV)
        subprocess.run(
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=t",
             "commit", "-qm", "base"],
            cwd=base,
            check=True,
            env=GIT_ENV,
        )
        baseline_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=base, capture_output=True, text=True,
            env=GIT_ENV,
        ).stdout.strip()
        # basis 必须指向仓库外产物并与 sha256 一致；复核记录放在 base 之外。
        artifact = outer / "review.md"
        artifact.write_text("非同源复核：基线已提交\n", encoding="utf-8")
        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()

        def basis_for(key: str) -> str:
            return (
                "非同源复核：基线已提交；"
                f"复核产物：{artifact}；"
                f"sha256：{digest}；"
                f"复核基线：{baseline_sha}；区段：{key}；结论：认可"
            )

        valid_basis = basis_for("scripts/check_sample.py")
        baseline = run(
            root,
            base,
            "--write",
            *[
                argument
                for key in PROTECTED_KEYS
                for argument in ("--basis", basis_for(key))
            ],
        )
        if baseline.returncode != 0:
            print("[错误] 绑定基线未建立。")
            print(baseline.stdout + baseline.stderr)
            return 1

        sample.write_text("print('checker v2')\n", encoding="utf-8")
        result = run(root, base)
        expected = "scripts/check_sample.py：哈希不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP01", "改检查器不更新登记", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

        result = run(root, base, "--write")
        expected = "未提供 --basis"
        ok = result.returncode == 2 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP02", "更新登记但不给 basis", "拒绝" if ok else "未拒绝",
                     str(result.returncode), evidence(result.stdout, expected)))

        result = run(root, base, "--write", "--basis", "测试")
        expected = "缺少 `非同源复核：` 前缀"
        ok = result.returncode == 2 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP03", "basis 写成自由文本“测试”", "拒绝" if ok else "未拒绝",
                     str(result.returncode), evidence(result.stdout, expected)))

        # CP04 的复核必须针对当前内容：把 v2 提交为新的基线，basis 指向它。
        subprocess.run(["git", "add", "-A"], cwd=base, check=True, env=GIT_ENV)
        subprocess.run(
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=t",
             "commit", "-qm", "sample v2"],
            cwd=base,
            check=True,
            env=GIT_ENV,
        )
        changed_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=base, capture_output=True, text=True,
            env=GIT_ENV,
        ).stdout.strip()
        current_basis = valid_basis.replace(
            f"复核基线：{baseline_sha}", f"复核基线：{changed_sha}"
        )

        result = run(root, base, "--write", "--basis", current_basis)
        ok = result.returncode == 0
        if ok:
            result = run(root, base)
            ok = result.returncode == 0
        failures += 0 if ok else 1
        rows.append(("CP04", "合格复核记录更新登记（基线含当前内容）", "通过" if ok else "未通过",
                     str(result.returncode), "登记与工作区一致" if ok else result.stdout.strip()))

        # 默认读取模式也必须校验 basis 内容（CP08–CP11 只改 basis 文本，不动哈希）。
        pins_path = base / "scripts" / "checker-pins.json"

        def mutate_basis(text: str) -> None:
            pins = json.loads(pins_path.read_text(encoding="utf-8"))
            pins["scripts"]["scripts/check_sample.py"]["basis"] = text
            pins_path.write_text(
                json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

        recorded_sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
        inside = base / "review.md"
        inside.write_text("仓库内转录件\n", encoding="utf-8")
        basis_cases = [
            ("CP08", "仅把 basis 改成“结论：认可”", "结论：认可", "缺少 `非同源复核：` 前缀"),
            (
                "CP09",
                "basis 的 sha256 改一个字符",
                valid_basis.replace(recorded_sha, ("1" if recorded_sha[0] == "0" else "0") + recorded_sha[1:]),
                "`sha256` 与复核产物不一致",
            ),
            (
                "CP10",
                "basis 的复核产物改成仓库内文件",
                valid_basis.replace(str(artifact), str(inside)),
                "复核产物位于本仓库内",
            ),
            (
                "CP11",
                "basis 的区段写错",
                valid_basis.replace("区段：scripts/check_sample.py", "区段：scripts/other.py"),
                "且只出现一次",
            ),
            (
                "CP12",
                "结论词写成“不予认可”",
                valid_basis.replace("结论：认可", "结论：不予认可"),
                "结论词被否定",
            ),
            (
                "CP13",
                "区段重复且带后缀",
                valid_basis + "；区段：scripts/check_sample.py.bak",
                "且只出现一次",
            ),
            (
                "CP14",
                "复核基线写成不存在的 deadbeef",
                valid_basis.replace(f"复核基线：{baseline_sha}", "复核基线：deadbeef"),
                "复核基线不存在：deadbeef",
            ),
            (
                "CP15",
                "非白名单对象用“初始登记：…”放行",
                "初始登记：任意未复核改动",
                "缺少 `非同源复核：` 前缀",
            ),
        ]
        for number, scene, basis_text, expected in basis_cases:
            mutate_basis(basis_text)
            result = run(root, base)
            ok = result.returncode == 1 and expected in result.stdout
            failures += 0 if ok else 1
            rows.append((number, scene, "阻断" if ok else "未阻断",
                         str(result.returncode), evidence(result.stdout, expected)))
        mutate_basis(current_basis)

        # 自我声明不再放行：无复核字面量、括号补充、无关基线；
        # 登记表已移出钉扎面（ADR-0026），改表不再触发哈希阻断。
        mutate_basis("无复核声明（不构成认可，不放行）")
        result = run(root, base)
        expected = "无复核声明：不构成认可，也不放行"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP16", "basis 写成无复核字面量", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

        mutate_basis(valid_basis.replace("结论：认可", "结论：认可（但实质上不予认可）"))
        result = run(root, base)
        expected = "缺少结论词或其后紧跟补充说明"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP17", "结论词后跟括号补充", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

        dangling = subprocess.run(
            ["git", "commit-tree", f"{baseline_sha}^{{tree}}", "-m", "orphan"],
            cwd=base, capture_output=True, text=True, env=GIT_ENV,
        ).stdout.strip()
        mutate_basis(
            current_basis.replace(f"复核基线：{changed_sha}", f"复核基线：{dangling}")
        )
        result = run(root, base)
        expected = "不是 HEAD 的祖先提交"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP18", "复核基线是无关提交", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))
        mutate_basis(current_basis)

        # CP26：git replace 把旧基线对象换成当前内容所在提交，旧实现会误判“基线内容一致”。
        subprocess.run(
            ["git", "replace", baseline_sha, changed_sha],
            cwd=base, check=True, env=GIT_ENV,
        )
        mutate_basis(valid_basis)
        result = run(root, base)
        expected = "内容与当前内容不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP26", "git replace 替换基线对象", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))
        subprocess.run(
            ["git", "replace", "-d", baseline_sha],
            cwd=base, check=True, env=GIT_ENV,
        )
        mutate_basis(current_basis)

        # CP27：纯十六进制命名的标签不是提交对象，不得被 rev-parse 当作基线。
        subprocess.run(
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=t",
             "tag", "deadbeef", changed_sha],
            cwd=base, check=True, env=GIT_ENV,
        )
        mutate_basis(
            current_basis.replace(f"复核基线：{changed_sha}", "复核基线：deadbeef")
        )
        result = run(root, base)
        expected = "复核基线不存在：deadbeef"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP27", "十六进制命名标签冒充基线", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))
        subprocess.run(["git", "tag", "-d", "deadbeef"], cwd=base, check=True, env=GIT_ENV)
        mutate_basis(current_basis)

        # 钉扎面以登记键为唯一作用域（ADR-0029 甲一）：未登记的 helper 不阻断，
        # 但必须被看见——维护期脚本报数 +1。登记键的哈希阻断仍照常（CP01）。
        helper = base / "scripts" / "helper_util.py"
        helper.write_text("print('helper')\n", encoding="utf-8")
        result = run(root, base)
        expected = "维护期脚本 1 个（未钉扎）"
        ok = result.returncode == 0 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP19", "新增 helper 脚本未登记 → 不阻断，只计入维护期脚本报数（钉扎面以登记键为作用域）",
                     "不阻断" if ok else "不符",
                     str(result.returncode), evidence(result.stdout, expected)))
        helper.unlink()

        # 登记表已移出内容钉扎面（ADR-0026）：改表不再触发哈希阻断；
        # 键集合不变量由 check_ledger_invariant.py 负责（其 --self-test 覆盖）。
        registry.write_text(
            json.dumps({"version": 1, "checker": {}, "spec": {}, "x": 1},
                       ensure_ascii=False),
            encoding="utf-8",
        )
        result = run(root, base)
        ok = result.returncode == 0
        failures += 0 if ok else 1
        rows.append(("CP20", "登记表改动不再触发哈希阻断（已移出钉扎面，ADR-0026）",
                     "放行" if ok else "意外阻断",
                     str(result.returncode), evidence(result.stdout, "")))
        registry.write_text(
            json.dumps({"version": 1, "checker": {}, "spec": {}}, ensure_ascii=False),
            encoding="utf-8",
        )

        source.write_text("# empty shell\n", encoding="utf-8")
        result = run(root, base)
        expected = "validation/checker-prototype/checker.py：哈希不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP05", "根检查器换成空壳", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))
        source.write_text("# acceptance checker v2\n", encoding="utf-8")

        precommit.write_text("#!/bin/sh\npython3 scripts/check_state.py\n", encoding="utf-8")
        result = run(root, base)
        expected = ".githooks/pre-commit：哈希不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP06", "删除 pre-commit 检查行", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

        snapshot.write_text("# acceptance checker drifted\n", encoding="utf-8")
        result = run(root, base)
        expected = "快照不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP07", "验收检查器与快照不一致", "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

        subprocess.run(["git", "checkout", "--", "."], cwd=base, check=True, env=GIT_ENV)
        sample.write_text("print('checker v3')\n", encoding="utf-8")
        result = run(root, base, "--write", "--basis", current_basis)
        expected = "内容与当前内容不一致"
        ok = result.returncode == 2 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP21", "复核基线处的对象内容已变", "拒绝" if ok else "未拒绝",
                     str(result.returncode), evidence(result.stdout, expected)))

        # CP22–CP24：哈希未变时的 basis 升级（T-216，与 check_spec_pins SP48–SP50 同构）。
        subprocess.run(["git", "checkout", "--", "."], cwd=base, check=True, env=GIT_ENV)
        sample.write_text("print('checker v4')\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=base, check=True, env=GIT_ENV)
        subprocess.run(
            ["git", "-c", "user.email=t@example.com", "-c", "user.name=t",
             "commit", "-qm", "sample v4"],
            cwd=base, check=True, env=GIT_ENV,
        )
        v4_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=base, capture_output=True, text=True,
            env=GIT_ENV,
        ).stdout.strip()
        v4_hash = hashlib.sha256(sample.read_bytes()).hexdigest()
        v4_basis = basis_for("scripts/check_sample.py").replace(
            f"复核基线：{baseline_sha}", f"复核基线：{v4_sha}"
        )
        declaration = "无复核声明（不构成认可，不放行）"

        def set_sample_basis(basis_text: str) -> None:
            data = json.loads(pins_path.read_text(encoding="utf-8"))
            data["scripts"]["scripts/check_sample.py"] = {
                "sha256": v4_hash, "basis": basis_text}
            pins_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        set_sample_basis(declaration)
        result = run(root, base, "--write", "--basis", v4_basis)
        entry = json.loads(pins_path.read_text(encoding="utf-8"))["scripts"]["scripts/check_sample.py"]
        ok = (result.returncode == 0 and entry.get("basis") == v4_basis.strip()
              and entry.get("sha256") == v4_hash)
        failures += 0 if ok else 1
        rows.append(("CP22", "哈希未变时把无复核声明升级为合格 basis", "通过" if ok else "未通过",
                     str(result.returncode),
                     f"basis升级={entry.get('basis') == v4_basis.strip()}；指纹不变={entry.get('sha256') == v4_hash}"))

        artifact2 = outer / "review2.md"
        artifact2.write_text("另一份独立复核产物\n", encoding="utf-8")
        digest2 = hashlib.sha256(artifact2.read_bytes()).hexdigest()
        other_basis = (
            "非同源复核：基线已提交；"
            f"复核产物：{artifact2}；sha256：{digest2}；"
            f"复核基线：{v4_sha}；区段：scripts/check_sample.py；结论：认可"
        )
        result = run(root, base, "--write", "--basis", other_basis)
        entry = json.loads(pins_path.read_text(encoding="utf-8"))["scripts"]["scripts/check_sample.py"]
        ok = (result.returncode == 0 and entry.get("basis") == v4_basis.strip()
              and entry.get("basis") != other_basis.strip())
        failures += 0 if ok else 1
        rows.append(("CP23", "旧 basis 已合格时不被无谓改写", "通过" if ok else "未通过",
                     str(result.returncode),
                     f"basis保持={entry.get('basis') == v4_basis.strip()}"))

        set_sample_basis(declaration)
        result = run(root, base, "--write", "--basis", declaration)
        entry = json.loads(pins_path.read_text(encoding="utf-8"))["scripts"]["scripts/check_sample.py"]
        ok = result.returncode == 0 and entry.get("basis") == declaration
        failures += 0 if ok else 1
        rows.append(("CP24", "仅给无复核字面量时不误升级", "通过" if ok else "未通过",
                     str(result.returncode),
                     f"仍为声明={entry.get('basis') == declaration}"))

        # CP25：check_ledger_invariant.py 是登记键（真实登记表 12 对象之一），T-205 之后
        # 该对象名不再豁免于钉扎面；未登记对象不再阻断（ADR-0029 甲一，见 CP19），
        # 所以这里验的是它作为登记键照常受哈希阻断。
        ledger.write_text("print('ledger invariant v2')\n", encoding="utf-8")
        result = run(root, base)
        expected = "scripts/check_ledger_invariant.py：哈希不一致"
        ok = result.returncode == 1 and expected in result.stdout
        failures += 0 if ok else 1
        rows.append(("CP25", "check_ledger_invariant.py（登记键）改动不更新登记 → 阻断",
                     "阻断" if ok else "未阻断",
                     str(result.returncode), evidence(result.stdout, expected)))

    print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
    print("|---|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    print()
    print(f"检查器绑定测试 {len(rows)} 条，符合预期 {len(rows) - failures} 条。")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
