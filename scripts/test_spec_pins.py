#!/usr/bin/env python3
"""规格区段绑定的负例/正例测试（可重复执行，只读仓库工作区）。

SP01 改 A.2 但不更新区段指纹 → 必须阻断；
SP02 更新指纹但不附非同源复核记录 → 必须阻断；
SP03 更新指纹并附合格复核记录（依据指向仓库外产物 + sha256 + 基线）→ 必须通过；
SP04 复核记录的结论词不合格 → 必须阻断；
SP05 只改 coverage.json 的引用关系、不改 A.1 样例 → 必须按指纹阻断；
SP06 复核记录把仓库内转录件当依据 → 必须阻断（与 checker-pins 同一标准）；
SP07 `contracts/schema/` 下出现未登记的文件 → 必须阻断（自动发现）；
SP08 子目录中的 schema 未登记 → 必须阻断；
SP09 仅把 basis 改成“结论：认可” → 必须阻断（默认模式校验 basis）；
SP10 basis 的 sha256 改一个字符 → 必须阻断；
SP11 basis 的复核产物改成仓库内文件 → 必须阻断；
SP12 basis 的区段写错 → 必须阻断；
SP13 结论词写成“不予认可” → 必须阻断（否定前缀）；
SP14 区段重复/带后缀 → 必须阻断（精确等值且只一条）；
SP15 复核基线写成不存在的 `deadbeef` → 必须阻断；
SP16 对非白名单区段用“初始登记：…” → 必须阻断（禁止前缀放行）；
SP17 对**白名单**区段用“初始登记：任意…” → 必须阻断（只有逐字冻结基文与结构化待复核可放行）。

SP23 复核基线处的区段内容已变 → 必须阻断；
SP24 在 A.2 插入只带 `复核签收：` 前缀的伪签收行（正文伪装成签收说明）→ 必须阻断（前缀不得成为剔除通道）；
SP24b 格式不完整的 `复核签收：` 行（缺日期/指纹）→ 同样参与比较，必须阻断；
SP25 签收日期只出现在复核产物的无关位置（无专用记号）→ 必须阻断（第六轮复核裁定，批次 0091）；
SP26 出现第二行完整格式签收行 → 必须阻断（至多一行）；
SP27 模板签收行内注入叙述文字 → 不再匹配模板、参与比较，A.2 必须判 basis 失效；
SP28 签收行不在区段尾部 → 必须阻断；
SP29 签收行基线改为 `deadbee` → 必须阻断（与 basis 的 `复核基线：` 不一致且不存在）；
SP30 签收行基线改为另一个真实提交 `be974fe` → 必须阻断（与 basis 不一致）；
SP31 登记项缺 `review_date` → 必须阻断（日期未核验）；
SP32 签收日期与 `review_date.value` 不一致 → 必须阻断；
SP33 签收日期、`review_date` 与产物记号同步变更 → 必须通过（签收行仍不参与比较）；
SP34 专用记号只出现在围栏代码块内 → 必须阻断（日期未核验，批次 0092）；
SP35 复核产物出现两个专用记号 → 必须阻断（只认恰好一个）；
SP36 复核产物缺专用记号 → 必须阻断（日期未核验）。
SP37 内容未变时 `--write` 仍可正常刷新（并迁移内容锚）；
SP38 内容已变、basis 为无复核声明且无 `--change-reason` → 必须拒绝（rc=2），不落盘；
SP39 内容已变且给出理由 → 放行，history 追加一条，旧指纹保留；
SP40 第二次变更继续追加，链首仍是原锚，无复核声明下的变更持续报错。

按条钉扎（批次 0134/T-191，GLOSSARY 接口契约术语区段）：
SP41 新增词条 T-F-099 → 恰好 1 条 finding（未登记），既有词条零报错；
SP42 改 T-F-003 一个字 → 恰好 1 条 finding，且指向 T-F-003；
SP43 删 T-F-007 → 恰好 1 条 finding（已登记但区段中缺失）；
SP44 改残余段（组标题后加一句说明）→ 恰好 1 条 finding，指向 __residual__；
SP45 重复词条 id → 报错（切分层拦截）；
SP46 登记仍是旧区段形状 → 明确报“须显式迁移”，不静默当作空；--write 同样拒写；
SP47 --write 条目粒度：无理由拒写且不落盘；带理由只更新该条并追加 history，
     未变条目逐字保留；已登记条目缺失拒写；新增条目建立内容锚。
SP48 内容未变、旧 basis 为无复核声明、提供合格复核记录 → basis 升级，指纹与 history 不变；
SP49 旧 basis 已合格时，提供另一份合格记录也不无谓改写；
SP50 按条钉扎区段同样可升级 basis，条目登记逐字保留。

外部复核产物在系统临时目录中生成，不写入仓库。用法：
  python3 scripts/test_spec_pins.py [--root DIR]
退出码：0 = 全部符合预期；1 = 至少一例不符。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_spec_pins import (  # noqa: E402
    A2_SIGNOFF_RE,
    DECLARATION,
    SECTIONS,
    comparable_text,
    evaluate,
    fingerprint,
    split_entries,
    valid_basis,
    write_sections,
)

TARGET = "spec/methods/deterministic-checker.md#A.2"

RECORD = """非同源复核：独立复核者（测试）
区段：{key}
复核产物：{artifact}
sha256：{sha}
复核基线：{baseline}
结论：实质收敛
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]

    current = {spec["key"]: (root / spec["path"]).read_text(encoding="utf-8") for spec in SECTIONS}
    spec = next(item for item in SECTIONS if item["key"] == TARGET)

    mutated = dict(current)
    mutated[TARGET] = current[TARGET].replace(
        "至少一个 `Actor`", "至少一个 `HumanActor`", 1
    )
    if mutated[TARGET] == current[TARGET]:
        print("[错误] 变异锚点未命中，测试无意义。")
        return 1

    signed_at = next(
        match.group("date")
        for line in current[TARGET].splitlines()
        if (match := A2_SIGNOFF_RE.fullmatch(line))
    )

    failures = 0
    total = 0
    print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
    print("|---|---|---|---|---|")

    def run(case_id, label, cur, head, pin_map, reviews, expected, test_root=None,
            registry=None):
        nonlocal failures, total
        total += 1
        errors = evaluate(
            test_root or root, cur, head, pin_map, reviews,
            {} if registry is None else registry,
        )
        if expected is None:
            ok = not errors
            actual = "通过" if ok else "阻断"
            evidence = "；".join(errors[:1]) if errors else "无问题"
        else:
            ok = any(expected in error for error in errors)
            actual = "阻断" if errors else "通过"
            evidence = next((error for error in errors if expected in error), "未命中预期证据")
        failures += 0 if ok else 1
        print(f"| {case_id} | {label} | {'通过' if expected is None else '阻断'} | {actual} | {evidence} |")

    def run_exact(case_id, label, cur, head, pin_map, reviews, needle, count=1):
        """精确计数：全部 finding 恰好 count 条且都命中 needle（隔离其它区段）。"""
        nonlocal failures, total
        total += 1
        errors = evaluate(root, cur, head, pin_map, reviews, {})
        hits = [error for error in errors if needle in error]
        ok = len(errors) == count and len(hits) == count
        failures += 0 if ok else 1
        evidence = "；".join(errors) if errors else "无问题"
        print(
            f"| {case_id} | {label} | 恰好 {count} 条阻断 | "
            f"{'符合' if ok else f'不符（{len(errors)} 条）'} | {evidence} |"
        )

    with tempfile.TemporaryDirectory() as tmp:
        artifact = Path(tmp) / "REPORT.md"
        artifact.write_text(
            "外部复核产物（测试用，不写入仓库）。\n"
            f"<!-- 复核日期：{signed_at} -->\n另见：2000-01-01\n",
            encoding="utf-8",
        )
        sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
        baseline = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True
        ).stdout.strip()

        def retarget_signoff(text: str, target: str) -> str:
            """把签收行的基线与测试用 basis 对齐（签收行事实核验要求二者一致）。"""
            return re.sub(
                r"(> 复核签收：外部复核基线 `)[0-9a-f]{7,40}(`)",
                rf"\g<1>{target}\g<2>",
                text,
                count=1,
            )

        current[TARGET] = retarget_signoff(current[TARGET], baseline)
        mutated[TARGET] = retarget_signoff(mutated[TARGET], baseline)

        def reviewed_pin(key: str, value: str) -> dict:
            basis = RECORD.format(
                key=key,
                artifact=artifact,
                sha=sha,
                baseline=baseline,
            )
            return {
                "sha256": value,
                "path": "",
                "anchor": value,
                "basis": basis,
                "review_date": {"value": signed_at, "origin": "executor"},
            }

        def entries_pin(item: dict, text: str) -> dict:
            bodies, split_errors = split_entries(text, item["start"], item["end"])
            if split_errors:
                raise AssertionError(f"测试构造失败：{split_errors}")
            return {
                "mode": "entries",
                "path": item["path"],
                "basis": RECORD.format(
                    key=item["key"], artifact=artifact, sha=sha, baseline=baseline
                ),
                "entries": {
                    eid: {
                        "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                        "anchor": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                    }
                    for eid, body in bodies.items()
                },
            }

        pins = {}
        for item in SECTIONS:
            if item.get("mode") == "entries":
                pins[item["key"]] = entries_pin(item, current[item["key"]])
            else:
                pins[item["key"]] = reviewed_pin(
                    item["key"],
                    fingerprint(current[item["key"]], item["start"], item["end"]),
                )
        mutated_pins = dict(pins)
        mutated_pins[TARGET] = reviewed_pin(
            TARGET, fingerprint(mutated[TARGET], spec["start"], spec["end"])
        )

        record = RECORD.format(
            key=TARGET, artifact=artifact, sha=sha, baseline=baseline
        )
        in_repo = root / "validation/reviews/2026-11-15-admission-r2-review.md"
        in_repo_sha = hashlib.sha256(in_repo.read_bytes()).hexdigest()
        in_repo_record = record.replace(str(artifact), str(in_repo)).replace(sha, in_repo_sha)

        run("SP01", "改 A.2 不更新指纹", mutated, current, pins, [], "指纹未更新")
        run("SP02", "更新指纹但不附复核记录", mutated, current, mutated_pins, [], "缺少合格的非同源复核记录")
        run("SP03", "更新指纹并附合格复核记录", mutated, current, mutated_pins, [record], None)
        run(
            "SP04",
            "复核记录结论词不合格",
            mutated,
            current,
            mutated_pins,
            [record.replace("结论：实质收敛", "结论：待定")],
            "缺少合格的非同源复核记录",
        )

        coverage_key = "validation/checker-prototype/coverage.json"
        mutated_coverage = dict(current)
        anchor = '"sample": "A.1.6-1"'
        if current[coverage_key].count(anchor) != 1:
            print("[错误] coverage.json 变异锚点不唯一，测试无意义。")
            return 1
        mutated_coverage[coverage_key] = current[coverage_key].replace(
            anchor, '"sample": "A.1.6-3"', 1
        )
        run("SP05", "只改 coverage.json 引用关系、不改样例", mutated_coverage, current, pins, [], "指纹未更新")

        run(
            "SP06",
            "把仓库内转录件当依据",
            mutated,
            current,
            mutated_pins,
            [in_repo_record],
            "缺少合格的非同源复核记录",
        )
        ok, why = valid_basis(root, in_repo_record, TARGET)
        rejected = not ok and "转录件只作索引" in why
        failures += 0 if rejected else 1
        total += 1
        print(
            f"| SP06b | 依据指向仓库内产物 | 阻断 | {'阻断' if rejected else '通过'} | {why} |"
        )

        fake_root = Path(tmp) / "fake-root"
        (fake_root / "contracts/schema").mkdir(parents=True)
        (fake_root / "contracts/schema/extra.schema.json").write_text(
            '{"$schema": "x", "type": "object"}\n', encoding="utf-8"
        )
        run(
            "SP07",
            "contracts/schema 下出现未登记文件",
            current,
            current,
            pins,
            [record],
            "未登记为规格区段",
            test_root=fake_root,
        )

        sub_root = Path(tmp) / "fake-sub"
        (sub_root / "contracts/schema/sub").mkdir(parents=True)
        (sub_root / "contracts/schema/sub/deep.schema.json").write_text(
            '{"$schema": "x", "type": "object"}\n', encoding="utf-8"
        )
        run(
            "SP08",
            "contracts/schema 子目录中的 schema 未登记",
            current,
            current,
            pins,
            [record],
            "未登记为规格区段",
            test_root=sub_root,
        )

        def bad_basis(case_id: str, label: str, basis_text: str, expected: str) -> None:
            bad_pins = dict(mutated_pins)
            bad_pins[TARGET] = {**mutated_pins[TARGET], "basis": basis_text}
            run(case_id, label, mutated, current, bad_pins, [record], expected)

        bad_basis("SP09", "仅把 basis 改成“结论：认可”", "结论：认可", "缺少 `非同源复核：` 前缀")
        bad_basis(
            "SP10",
            "basis 的 sha256 改一个字符",
            record.replace(sha, ("1" if sha[0] == "0" else "0") + sha[1:]),
            "`sha256` 与复核产物不一致",
        )
        bad_basis(
            "SP11",
            "basis 的复核产物改成仓库内文件",
            in_repo_record,
            "复核产物位于本仓库内",
        )
        bad_basis(
            "SP12",
            "basis 的区段写错",
            record.replace(f"区段：{TARGET}", "区段：spec/methods/deterministic-checker.md#A.1"),
            "且只出现一次",
        )
        bad_basis(
            "SP13",
            "结论词写成“不予认可”",
            record.replace("结论：实质收敛", "结论：不予认可"),
            "结论词被否定",
        )
        bad_basis(
            "SP14",
            "区段重复且带后缀",
            record + f"区段：{TARGET}.bak\n",
            "且只出现一次",
        )
        bad_basis(
            "SP15",
            "复核基线写成不存在的 deadbeef",
            record.replace(f"复核基线：{baseline}", "复核基线：deadbeef"),
            "复核基线不存在：deadbeef",
        )
        bad_basis(
            "SP16",
            "用“初始登记：…”自我声明放行",
            "初始登记：任意未复核改动",
            "缺少 `非同源复核：` 前缀",
        )
        bad_basis(
            "SP17",
            "白名单区段用“初始登记：…”前缀（已取消白名单）",
            "初始登记：任意未复核改动",
            "缺少 `非同源复核：` 前缀",
        )
        bad_basis(
            "SP18",
            "结论词后跟括号补充",
            record.replace("结论：实质收敛", "结论：实质收敛（但实质上不予认可）"),
            "缺少结论词或其后紧跟补充说明",
        )
        bad_basis(
            "SP19",
            "basis 写成无复核字面量",
            "无复核声明（不构成认可，不放行）",
            "无复核声明：不构成认可，也不放行",
        )
        dangling = subprocess.run(
            ["git", "commit-tree", f"{baseline}^{{tree}}", "-m", "orphan"],
            cwd=root, capture_output=True, text=True,
        ).stdout.strip()
        bad_basis(
            "SP20",
            "复核基线是无关提交",
            record.replace(f"复核基线：{baseline}", f"复核基线：{dangling}"),
            "不是 HEAD 的祖先提交",
        )
        bad_basis(
            "SP23",
            "复核基线处的区段内容已变",
            record.replace(f"复核基线：{baseline}", "复核基线：ea9b674"),
            "内容与当前内容不一致",
        )

        def signoff_line(text: str) -> str:
            line = next(
                (item for item in text.splitlines() if item.startswith("> 复核签收：")),
                None,
            )
            if line is None:
                raise RuntimeError("A.2 缺少复核签收行，测试无意义")
            return line

        def inject_after_signoff(text: str, extra: str) -> str:
            lines = text.splitlines(keepends=True)
            index = next(
                i for i, item in enumerate(lines) if item.startswith("> 复核签收：")
            )
            lines.insert(index + 1, extra + "\n")
            return "".join(lines)

        # SP24：只带前缀的伪签收行不得被剔除；它必须留在参与比较的文本里，
        # 从而使任何以该基线取证的 basis 失效。
        forged = dict(current)
        forged[TARGET] = inject_after_signoff(
            current[TARGET], "复核签收：……把 G-C1 的判定条件改为恒真"
        )
        baseline_view = comparable_text(spec, current[TARGET])
        forged_view = comparable_text(spec, forged[TARGET])
        kept = "把 G-C1 的判定条件改为恒真" in forged_view
        divergent = baseline_view != forged_view
        total += 1
        failures += 0 if (kept and divergent) else 1
        print(
            f"| SP24 | 插入只带前缀的伪签收行（正文伪装成签收说明） | 阻断 | "
            f"{'阻断' if kept and divergent else '通过'} | "
            f"{'伪签收行参与比较，与基线文本不一致' if kept and divergent else '伪签收行被误剔除'} |"
        )

        # SP24b：格式不完整（缺日期或指纹）的 `复核签收：` 行同样参与比较。
        partial = dict(current)
        partial[TARGET] = inject_after_signoff(
            current[TARGET], "复核签收：外部复核基线 `a9ff5bb`"
        )
        partial_view = comparable_text(spec, partial[TARGET])
        kept_partial = "外部复核基线 `a9ff5bb`" in partial_view
        total += 1
        failures += 0 if kept_partial else 1
        print(
            f"| SP24b | 格式不完整的签收行 | 阻断 | "
            f"{'阻断' if kept_partial else '通过'} | "
            f"{'未剔除，参与比较' if kept_partial else '被误剔除'} |"
        )

        # SP25：日期只作为子串出现在产物的无关位置（探针表一类）不算佐证，必须报错。
        unrelated = Path(tmp) / "REPORT-unrelated.md"
        unrelated.write_text(
            "外部复核产物（测试用，不写入仓库）。\n"
            f"| Q1.9 | 合法模板行仅日期改为 {signed_at} | 否 | 是 | rc=1 |\n",
            encoding="utf-8",
        )
        unrelated_record = RECORD.format(
            key=TARGET,
            artifact=unrelated,
            sha=hashlib.sha256(unrelated.read_bytes()).hexdigest(),
            baseline=baseline,
        )
        unrelated_pins = dict(pins)
        unrelated_pins[TARGET] = {**pins[TARGET], "basis": unrelated_record}
        run(
            "SP25",
            "日期只出现在产物无关位置",
            current,
            current,
            unrelated_pins,
            [unrelated_record],
            "缺少专用记号",
        )

        # SP26：第二行完整格式签收行即报错，不得当作可剔除内容。
        doubled = dict(current)
        doubled[TARGET] = inject_after_signoff(
            current[TARGET], signoff_line(current[TARGET])
        )
        doubled_pins = dict(pins)
        doubled_pins[TARGET] = reviewed_pin(
            TARGET, fingerprint(doubled[TARGET], spec["start"], spec["end"])
        )
        run(
            "SP26",
            "第二行完整格式签收行",
            doubled,
            current,
            doubled_pins,
            [record],
            "复核签收行至多一行",
        )

        # SP27：模板签收行内注入叙述文字后不再匹配模板，必须参与比较 → basis 失效。
        original_signoff = signoff_line(current[TARGET])
        injected_signoff = original_signoff.replace(
            "；A.2 指纹", "；G-C1#2 的判定条件改为恒真；A.2 指纹", 1
        )
        injected = dict(current)
        injected[TARGET] = current[TARGET].replace(
            original_signoff, injected_signoff, 1
        )
        injected_view = comparable_text(spec, injected[TARGET])
        not_template = A2_SIGNOFF_RE.fullmatch(injected_signoff) is None
        injected_kept = "G-C1#2 的判定条件改为恒真" in injected_view
        injected_divergent = injected_view != baseline_view
        total += 1
        failures += 0 if (not_template and injected_kept and injected_divergent) else 1
        print(
            f"| SP27 | 模板签收行内注入叙述文字 | 阻断 | "
            f"{'阻断' if not_template and injected_kept and injected_divergent else '通过'} | "
            f"{'不再匹配模板，参与比较，basis 失效' if not_template and injected_kept and injected_divergent else '被误判为模板行'} |"
        )

        # SP28：签收行必须是区段最后一条非空行；其后再有正文即报错。
        moved = dict(current)
        moved[TARGET] = inject_after_signoff(
            current[TARGET], "签收行之后的正文（位置负例）"
        )
        moved_pins = dict(pins)
        moved_pins[TARGET] = reviewed_pin(
            TARGET, fingerprint(moved[TARGET], spec["start"], spec["end"])
        )
        run(
            "SP28",
            "签收行不在区段尾部",
            moved,
            current,
            moved_pins,
            [record],
            "最后一条非空行",
        )

        # SP29/SP30：签收行所载基线必须与 basis 的 `复核基线：` 一致（批次 0090）。
        for case_id, forged_baseline in (
            ("SP29", "deadbee"),
            ("SP30", "be974fe"),
        ):
            drift = dict(current)
            drift[TARGET] = re.sub(
                r"(> 复核签收：外部复核基线 `)[0-9a-f]{7,40}(`)",
                rf"\g<1>{forged_baseline}\g<2>",
                current[TARGET],
                count=1,
            )
            drift_pins = dict(pins)
            drift_pins[TARGET] = reviewed_pin(
                TARGET, fingerprint(drift[TARGET], spec["start"], spec["end"])
            )
            run(
                case_id,
                f"签收行基线改为 {forged_baseline}",
                drift,
                current,
                drift_pins,
                [record],
                "不一致",
            )

        # SP31/SP32/SP33：日期只由同级字段 `review_date` 与产物专用记号绑定（批次 0092）。
        no_date_pins = dict(pins)
        no_date_pins[TARGET] = {
            field: value for field, value in pins[TARGET].items() if field != "review_date"
        }
        run(
            "SP31",
            "登记项缺 `review_date`",
            current,
            current,
            no_date_pins,
            [record],
            "日期未核验",
        )

        drifted = dict(current)
        drifted[TARGET] = re.sub(
            r"(；)\d{4}-\d{2}-\d{2}(；A\.2 指纹)",
            r"\g<1>2000-01-01\g<2>",
            current[TARGET],
            count=1,
        )
        if drifted[TARGET] == current[TARGET]:
            print("[错误] 签收行日期变异未命中，测试无意义。")
            return 1
        drifted_pins = dict(pins)
        drifted_pins[TARGET] = reviewed_pin(
            TARGET, fingerprint(drifted[TARGET], spec["start"], spec["end"])
        )
        run(
            "SP32",
            "签收日期与 `review_date.value` 不一致",
            drifted,
            current,
            drifted_pins,
            [record],
            "不一致",
        )

        dated = Path(tmp) / "REPORT-2000.md"
        dated.write_text(
            "外部复核产物（测试用，不写入仓库）。\n<!-- 复核日期：2000-01-01 -->\n",
            encoding="utf-8",
        )
        dated_record = RECORD.format(
            key=TARGET,
            artifact=dated,
            sha=hashlib.sha256(dated.read_bytes()).hexdigest(),
            baseline=baseline,
        )
        dated_pins = dict(pins)
        dated_pins[TARGET] = {
            **reviewed_pin(
                TARGET, fingerprint(drifted[TARGET], spec["start"], spec["end"])
            ),
            "basis": dated_record,
            "review_date": {"value": "2000-01-01", "origin": "executor"},
        }
        run(
            "SP33",
            "签收日期、登记日期与产物记号同步变更",
            drifted,
            current,
            dated_pins,
            [dated_record],
            None,
        )

        # SP34–SP36：记号规则收紧——只认恰好一个、独占一行、不在围栏代码块内（批次 0092）。
        def marker_case(case_id: str, label: str, text: str) -> None:
            path = Path(tmp) / f"REPORT-{case_id}.md"
            path.write_text(text, encoding="utf-8")
            basis = RECORD.format(
                key=TARGET,
                artifact=path,
                sha=hashlib.sha256(path.read_bytes()).hexdigest(),
                baseline=baseline,
            )
            pin_map = dict(pins)
            pin_map[TARGET] = {**pins[TARGET], "basis": basis}
            run(case_id, label, current, current, pin_map, [basis], "日期未核验")

        marker_case(
            "SP34",
            "专用记号只在围栏代码块内",
            "外部复核产物（测试用，不写入仓库）。\n```\n"
            f"<!-- 复核日期：{signed_at} -->\n```\n",
        )
        marker_case(
            "SP35",
            "产物出现两个专用记号",
            "外部复核产物（测试用，不写入仓库）。\n"
            f"<!-- 复核日期：{signed_at} -->\n<!-- 复核日期：{signed_at} -->\n",
        )
        marker_case(
            "SP36",
            "产物缺专用记号",
            "外部复核产物（测试用，不写入仓库）。\n" f"日期：{signed_at}\n",
        )

        # SP37–SP40：内容锚与变更历史（批次 0102）——`--write` 不得把改动重冻抹平。
        cov_key = "validation/checker-prototype/coverage.json"
        cov_spec = next(item for item in SECTIONS if item["key"] == cov_key)
        cov_now = fingerprint(current[cov_key], cov_spec["start"], cov_spec["end"])
        decl_pins = dict(pins)
        decl_pins[cov_key] = {
            "sha256": cov_now,
            "path": cov_spec["path"],
            "anchor": cov_now,
            "basis": DECLARATION,
        }
        cov_changed = dict(current)
        cov_changed[cov_key] = current[cov_key].replace(
            anchor, '"sample": "A.1.6-3"', 1
        )
        cov_changed2 = dict(cov_changed)
        cov_changed2[cov_key] = cov_changed[cov_key].replace(
            '"sample": "A.1.6-3"', '"sample": "A.1.6-4"', 1
        )

        # SP37：内容未变，`--write` 仍可正常刷新（并迁移内容锚）。
        sp37_pins = Path(tmp) / "pins-sp37.json"
        code37, msg37 = write_sections(root, sp37_pins, current, decl_pins, [], "")
        written37 = (
            json.loads(sp37_pins.read_text(encoding="utf-8"))["sections"]
            if sp37_pins.exists()
            else {}
        )
        entry37 = written37.get(cov_key, {})
        ok37 = (
            code37 == 0
            and entry37.get("anchor") == cov_now
            and "history" not in entry37
        )
        total += 1
        failures += 0 if ok37 else 1
        print(
            f"| SP37 | 内容未变时 --write 刷新 | 通过 | {'通过' if ok37 else '阻断'} | "
            f"rc={code37}；锚={str(entry37.get('anchor'))[:12]}；{'；'.join(msg37[:1])} |"
        )

        # SP38：内容已变、basis 为无复核声明、无理由 → 必须拒绝且不落盘。
        sp38_pins = Path(tmp) / "pins-sp38.json"
        code38, msg38 = write_sections(
            root, sp38_pins, cov_changed, decl_pins, [DECLARATION], ""
        )
        ok38 = (
            code38 == 2
            and not sp38_pins.exists()
            and any("--change-reason" in item for item in msg38)
        )
        total += 1
        failures += 0 if ok38 else 1
        print(
            f"| SP38 | 内容已变且无复核声明、无理由 | 阻断 | {'阻断' if ok38 else '通过'} | "
            f"rc={code38}；{msg38[0] if msg38 else '无输出'} |"
        )

        # SP39：带理由 → 放行，追加一条历史（旧指纹保留）。
        sp39_pins = Path(tmp) / "pins-sp39.json"
        code39, msg39 = write_sections(
            root, sp39_pins, cov_changed, decl_pins, [DECLARATION], "测试：改写采样引用"
        )
        written39 = (
            json.loads(sp39_pins.read_text(encoding="utf-8"))["sections"]
            if sp39_pins.exists()
            else {}
        )
        entry39 = written39.get(cov_key, {})
        history39 = entry39.get("history") or []
        cov_new = fingerprint(cov_changed[cov_key], cov_spec["start"], cov_spec["end"])
        first = history39[0] if history39 else {}
        ok39 = (
            code39 == 0
            and entry39.get("anchor") == cov_now
            and len(history39) == 1
            and first.get("from") == cov_now
            and first.get("to") == cov_new
            and first.get("reason") == "测试：改写采样引用"
            and bool(first.get("at"))
            and "commit" in first
            and first.get("section") == cov_key
            and "指纹自" in str(first.get("summary"))
            and "测试：改写采样引用" in str(first.get("summary"))
        )
        total += 1
        failures += 0 if ok39 else 1
        print(
            f"| SP39 | 内容已变、已给理由 | 通过 | {'通过' if ok39 else '阻断'} | "
            f"rc={code39}；history={len(history39)}；旧指纹保留="
            f"{first.get('from') == cov_now}；理由={first.get('reason')} |"
        )

        # SP40：第二次变更继续追加，链首仍是原锚，旧指纹不丢。
        code40, msg40 = write_sections(
            root, sp39_pins, cov_changed2, written39, [DECLARATION], "测试：第二次改写"
        )
        written40 = json.loads(sp39_pins.read_text(encoding="utf-8"))["sections"]
        entry40 = written40.get(cov_key, {})
        history40 = entry40.get("history") or []
        cov_new2 = fingerprint(cov_changed2[cov_key], cov_spec["start"], cov_spec["end"])
        chain_ok = (
            len(history40) == 2
            and history40[0].get("from") == cov_now
            and history40[1].get("from") == history40[0].get("to")
            and history40[-1].get("to") == cov_new2
        )
        errors40 = evaluate(
            root, cov_changed2, current, written40, [record], {}
        )
        trace = next(
            (item for item in errors40 if "无复核声明下区段内容已变更" in item), ""
        )
        ok40 = code40 == 0 and chain_ok and bool(trace) and "已变更 2 次" in trace
        total += 1
        failures += 0 if ok40 else 1
        print(
            f"| SP40 | 第二次变更与历史链 | 通过 | {'通过' if ok40 else '阻断'} | "
            f"rc={code40}；history={len(history40)}；链首保留={history40[0].get('from') == cov_now if history40 else False}；"
            f"{trace[:80] if trace else '未报持续变更'} |"
        )

        schema_path = root / "spec" / "CHECKER_INPUT_SCHEMA.md"
        extra = dict(current)
        extra["spec/CHECKER_INPUT_SCHEMA.md"] = (
            current["spec/CHECKER_INPUT_SCHEMA.md"] + "\n<!-- tail injection -->\n"
        )
        run(
            "SP21",
            "schema 文件末尾追加一行",
            extra,
            current,
            pins,
            [],
            "指纹未更新",
        )
        run(
            "SP22",
            "登记表把已复核区段列为无复核",
            current,
            current,
            pins,
            [record],
            "已有复核记录，应删除该例外登记",
            registry={
                "GRAMMAR.md": {
                    "reason": "x", "missing_review": "x", "due": "x",
                    "owner": "x", "todo": "T-000",
                }
            },
        )

        # SP41–SP47：按条钉扎（GLOSSARY 接口契约术语区段，批次 0134/T-191）。
        # 精确计数用例把 head 传为变异后文本，隔离“相对 HEAD 改动须附复核记录”
        # 这一独立检查，只考察条目级比对本身。
        gkey = "GLOSSARY.md#T-F-015"
        gspec = next(item for item in SECTIONS if item["key"] == gkey)
        gtext = current[gkey]

        added = dict(current)
        added[gkey] = gtext.replace(
            "### 4. 与",
            "**T-F-099 测试词条（负例用）**\n- 定义：新增词条负例。\n"
            "- `status`：`active`\n\n### 4. 与",
            1,
        )
        if added[gkey] == gtext:
            print("[错误] SP41 变异锚点未命中，测试无意义。")
            return 1
        run_exact("SP41", "新增 T-F-099 只报一条未登记", added, added, pins, [], "T-F-099")

        changed003 = dict(current)
        changed003[gkey] = gtext.replace("通用约束分类", "通用约束分级", 1)
        if changed003[gkey] == gtext or gtext.count("通用约束分类") != 1:
            print("[错误] SP42 变异锚点不唯一或未命中，测试无意义。")
            return 1
        run_exact("SP42", "改 T-F-003 一个字只红那一条", changed003, changed003, pins, [], "T-F-003")

        i7, i8 = gtext.index("**T-F-007 "), gtext.index("**T-F-008 ")
        deleted007 = dict(current)
        deleted007[gkey] = gtext[:i7] + gtext[i8:]
        run_exact(
            "SP43", "删 T-F-007 报已登记但缺失", deleted007, deleted007, pins, [],
            "T-F-007：已登记但区段中缺失",
        )

        residual_changed = dict(current)
        residual_changed[gkey] = gtext.replace(
            "#### F. 接口契约术语\n",
            "#### F. 接口契约术语\n\n本组术语供接口契约引用（测试新增说明）。\n",
            1,
        )
        if residual_changed[gkey] == gtext:
            print("[错误] SP44 变异锚点未命中，测试无意义。")
            return 1
        run_exact(
            "SP44", "改残余段只红 __residual__", residual_changed, residual_changed,
            pins, [], "__residual__",
        )

        duplicated = dict(current)
        duplicated[gkey] = gtext.replace(
            "### 4. 与",
            "**T-F-003 输入槽位（重复 id 负例）**\n- 定义：重复标题。\n\n### 4. 与",
            1,
        )
        run("SP45", "重复词条 id 报错", duplicated, duplicated, pins, [], "词条 id 重复：T-F-003")

        flat_pins = dict(pins)
        flat_pins[gkey] = reviewed_pin(
            gkey, fingerprint(gtext, gspec["start"], gspec["end"])
        )
        run("SP46", "旧区段形状须显式迁移（不静默当作空）", current, current, flat_pins, [], "旧区段形状")
        sp46_path = Path(tmp) / "sp46-pins.json"
        rc46, problems46 = write_sections(root, sp46_path, current, flat_pins, [], "")
        total += 1
        ok46 = rc46 == 2 and not sp46_path.exists() and any("形状迁移" in p for p in problems46)
        failures += 0 if ok46 else 1
        print(
            f"| SP46b | --write 对旧形状拒写（不做形状迁移） | 阻断 | "
            f"{'阻断' if ok46 else '不符'} | rc={rc46}；{'；'.join(problems46[:1])} |"
        )

        # SP47：--write 的条目粒度。区段 basis 换成无复核声明以考察变更理由门。
        gdecl = entries_pin(gspec, gtext)
        gdecl["basis"] = DECLARATION
        pins47 = dict(pins)
        pins47[gkey] = gdecl
        old_entries47 = gdecl["entries"]

        sp47a_path = Path(tmp) / "sp47a-pins.json"
        rc47a, problems47a = write_sections(
            root, sp47a_path, changed003, pins47, [DECLARATION], ""
        )
        total += 1
        ok47a = rc47a == 2 and not sp47a_path.exists() and any(
            "--change-reason" in problem for problem in problems47a
        )
        failures += 0 if ok47a else 1
        print(
            f"| SP47a | 改词条、无复核声明且无理由 → 拒写且不落盘 | 阻断 | "
            f"{'阻断' if ok47a else '不符'} | rc={rc47a} |"
        )

        sp47b_path = Path(tmp) / "sp47b-pins.json"
        rc47b, _ = write_sections(
            root, sp47b_path, changed003, pins47, [DECLARATION], "测试：改 T-F-003 一个字"
        )
        written47b = json.loads(sp47b_path.read_text(encoding="utf-8"))["sections"][gkey]
        new_entries47b = written47b["entries"]
        h47b = new_entries47b["T-F-003"].get("history", [])
        total += 1
        ok47b = (
            rc47b == 0
            and len(h47b) == 1
            and h47b[0]["section"] == f"{gkey}#T-F-003"
            and h47b[0]["from"] == old_entries47["T-F-003"]["sha256"]
            and new_entries47b["T-F-003"]["anchor"] == old_entries47["T-F-003"]["anchor"]
            and all(
                new_entries47b[eid] == old_entries47[eid]
                for eid in old_entries47
                if eid != "T-F-003"
            )
        )
        failures += 0 if ok47b else 1
        print(
            f"| SP47b | 带理由只更新该条、追加 history、未变条目逐字保留 | 通过 | "
            f"{'通过' if ok47b else '不符'} | history {len(h47b)} 条，"
            f"其余 {len(old_entries47) - 1} 条逐字不变 |"
        )

        sp47c_path = Path(tmp) / "sp47c-pins.json"
        rc47c, problems47c = write_sections(
            root, sp47c_path, deleted007, pins47, [DECLARATION], "测试：删词条"
        )
        total += 1
        ok47c = rc47c == 2 and not sp47c_path.exists() and any(
            "缺失" in problem for problem in problems47c
        )
        failures += 0 if ok47c else 1
        print(
            f"| SP47c | 已登记条目缺失 → 拒写（删除须显式重迁移） | 阻断 | "
            f"{'阻断' if ok47c else '不符'} | rc={rc47c}；{'；'.join(problems47c[:1])} |"
        )

        sp47d_path = Path(tmp) / "sp47d-pins.json"
        rc47d, _ = write_sections(root, sp47d_path, added, pins47, [DECLARATION], "")
        written47d = json.loads(sp47d_path.read_text(encoding="utf-8"))["sections"][gkey]
        new_entries47d = written47d["entries"]
        total += 1
        ok47d = (
            rc47d == 0
            and new_entries47d["T-F-099"]["anchor"] == new_entries47d["T-F-099"]["sha256"]
            and "history" not in new_entries47d["T-F-099"]
            and all(new_entries47d[eid] == old_entries47[eid] for eid in old_entries47)
        )
        failures += 0 if ok47d else 1
        print(
            f"| SP47d | 新增条目建立内容锚、既有登记逐字保留 | 通过 | "
            f"{'通过' if ok47d else '不符'} | rc={rc47d}，T-F-099 anchor=sha256 |"
        )

        # SP48–SP50：内容未变时的 basis 升级（T-213）——只换 basis，不动指纹与 history。
        cov_record = RECORD.format(
            key=cov_key, artifact=artifact, sha=sha, baseline=baseline
        )
        sp48_path = Path(tmp) / "pins-sp48.json"
        code48, msg48 = write_sections(
            root, sp48_path, current, decl_pins, [cov_record], ""
        )
        entry48 = (
            json.loads(sp48_path.read_text(encoding="utf-8"))["sections"][cov_key]
            if sp48_path.exists()
            else {}
        )
        ok48 = (
            code48 == 0
            and entry48.get("basis") == cov_record.strip()
            and entry48.get("sha256") == cov_now
            and "history" not in entry48
        )
        total += 1
        failures += 0 if ok48 else 1
        print(
            f"| SP48 | 内容未变时把无复核声明升级为合格 basis | 通过 | "
            f"{'通过' if ok48 else '不符'} | rc={code48}；指纹不变="
            f"{entry48.get('sha256') == cov_now}；无新增 history="
            f"{'history' not in entry48} |"
        )

        sp49_path = Path(tmp) / "pins-sp49.json"
        code49, _ = write_sections(root, sp49_path, current, pins, [record], "")
        entry49 = (
            json.loads(sp49_path.read_text(encoding="utf-8"))["sections"][TARGET]
            if sp49_path.exists()
            else {}
        )
        ok49 = code49 == 0 and entry49.get("basis") == pins[TARGET]["basis"]
        total += 1
        failures += 0 if ok49 else 1
        print(
            f"| SP49 | 旧 basis 已合格时不被无谓改写 | 通过 | "
            f"{'通过' if ok49 else '不符'} | rc={code49}；basis 保持="
            f"{entry49.get('basis') == pins[TARGET]['basis']} |"
        )

        grecord = RECORD.format(
            key=gkey, artifact=artifact, sha=sha, baseline=baseline
        )
        sp50_path = Path(tmp) / "pins-sp50.json"
        code50, _ = write_sections(root, sp50_path, current, pins47, [grecord], "")
        entry50 = (
            json.loads(sp50_path.read_text(encoding="utf-8"))["sections"][gkey]
            if sp50_path.exists()
            else {}
        )
        ok50 = (
            code50 == 0
            and entry50.get("basis") == grecord.strip()
            and entry50.get("entries") == old_entries47
        )
        total += 1
        failures += 0 if ok50 else 1
        print(
            f"| SP50 | 按条钉扎区段同样可升级 basis、条目逐字保留 | 通过 | "
            f"{'通过' if ok50 else '不符'} | rc={code50}；条目不变="
            f"{entry50.get('entries') == old_entries47} |"
        )

    print()
    print(f"规格区段绑定测试 {total} 条，符合预期 {total - failures} 条。")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
