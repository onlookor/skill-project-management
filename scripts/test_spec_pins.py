#!/usr/bin/env python3
"""规格区段绑定的负例/正例测试（可重复执行，只读仓库工作区）。

钉扎面自批次 0170 起只剩 3 个整文件区段（`check_spec_pins.py` 的 `SECTIONS` 硬编码：
`contracts/schema/runtime-config.schema.json`、`contracts/schema/runtime-config-lock.schema.json`、
`runtime/artifacts/deviation-report.schema.json`），没有带 `start/end` 的行区间段，也没有
`mode: entries` 的按条区段。TARGET 取 `EXPECTED_KEYS` 首项，三个区段由 SP51/SP52 逐个覆盖。
作用域以 `EXPECTED_KEYS`（本文件硬编码的 3 个键）为独立口径，不从 `SECTIONS` 反推：
两者不一致时直接报错退出，钉扎面被缩减不会被测试跟着放过。
A.2 复核签收与日期核验已随 A.2 登记项退出本检查器的作用范围，由
`check_three_table.py` 规则 8 承接，用例在 `test_check_table_mutations.py`（S 系列）。

SP01 改区段但不更新区段指纹 → 必须阻断；
SP02 更新指纹但不附非同源复核记录 → 必须阻断；
SP03 更新指纹并附合格复核记录（依据指向仓库外产物 + sha256 + 基线）→ 必须通过；
SP04 复核记录的结论词不合格 → 必须阻断；
SP06 复核记录把仓库内转录件当依据 → 必须阻断（与 checker-pins 同一标准）；
SP09 仅把 basis 改成“结论：认可” → 必须阻断（默认模式校验 basis）；
SP10 basis 的 sha256 改一个字符 → 必须阻断；
SP11 basis 的复核产物改成仓库内文件 → 必须阻断；
SP12 basis 的区段写错 → 必须阻断；
SP13 结论词写成“不予认可” → 必须阻断（否定前缀）；
SP14 区段重复/带后缀 → 必须阻断（精确等值且只一条）；
SP15 复核基线写成不存在的 `deadbeef` → 必须阻断；
SP16 对非白名单区段用“初始登记：…” → 必须阻断（禁止前缀放行）；
SP17 对**白名单**区段用“初始登记：任意…” → 必须阻断（只有逐字冻结基文与结构化待复核可放行）。
SP18 结论词后跟括号补充 → 必须阻断；
SP19 basis 写成无复核字面量 → 必须阻断；
SP20 复核基线是无关提交 → 必须阻断；
SP21 schema 文件末尾追加一行 → 必须阻断（整文件区段的尾部在指纹内）；
SP22 登记表把已复核区段列为无复核 → 必须阻断；
SP23 复核基线处的区段内容已变 → 必须阻断；
SP37 内容未变时 `--write` 仍可正常刷新；
SP38 内容已变、basis 为无复核声明且无 `--change-reason` → 必须拒绝（rc=2），不落盘；
SP39 内容已变且给出理由 → 放行，history 追加一条，旧指纹保留；
SP40 第二次变更继续追加，链首仍是原锚，无复核声明下的变更持续报错。
SP48 内容未变、旧 basis 为无复核声明、提供合格复核记录 → basis 升级，指纹与 history 不变；
SP49 旧 basis 已合格时，提供另一份合格记录也不无谓改写；
SP51 三个保留区段各改一处、都不更新指纹 → 三个区段各报一条「指纹未更新」；
SP52 三个保留区段同时改动并更新指纹、各附一条合格复核记录 → 必须通过。

已退役（对象随批次 0170 退出钉扎面，编号不再使用）：
SP05（coverage.json 自定义区段）、SP07/SP08（schema 自动发现，规则已删除）、
SP24–SP36（A.2 签收行与日期证据，保障迁至 `test_check_table_mutations.py` S 系列）、
SP41–SP47/SP50（GLOSSARY 按条钉扎，已无 `mode: entries` 区段）。

外部复核产物在系统临时目录中生成，不写入仓库。用法：
  python3 scripts/test_spec_pins.py [--root DIR]
退出码：0 = 全部符合预期；1 = 至少一例不符。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_spec_pins import (  # noqa: E402
    DECLARATION,
    SECTIONS,
    evaluate,
    fingerprint,
    valid_basis,
    write_sections,
)

# 钉扎面的独立口径：测试不从 SECTIONS 反推作用域，否则 SECTIONS 一旦被缩减，测试会跟着
# 缩而不报错。批次 0170 的缩减正是靠旧用例里硬编码的目标才暴露出来（StopIteration）。
EXPECTED_KEYS = (
    "contracts/schema/runtime-config.schema.json",
    "contracts/schema/runtime-config-lock.schema.json",
    "runtime/artifacts/deviation-report.schema.json",
)

TARGET = EXPECTED_KEYS[0]
# SP12 用：另一个真实登记区段的键（写成别的区段 → `区段：` 不精确等于本区段）。
OTHER_KEY = EXPECTED_KEYS[1]

RECORD = """非同源复核：独立复核者（测试）
区段：{key}
复核产物：{artifact}
sha256：{sha}
复核基线：{baseline}
结论：实质收敛
"""


def shift_colon(text: str, occurrence: int = 1) -> str:
    """把第 occurrence 处 `": "` 改成 `" : "`：仍是合法 JSON，区段指纹必变。

    改过的地方不再含 `": "`，所以对已改文本再调一次即落到下一处（SP40 的第二次变更）。
    """
    index = -1
    for _ in range(occurrence):
        index = text.index('": ', index + 1)
    return text[:index] + '" : ' + text[index + 3:]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]

    defined = sorted(item["key"] for item in SECTIONS)
    if defined != sorted(EXPECTED_KEYS):
        print(
            "[错误] SECTIONS 与测试预期不一致，测试无意义："
            f"检查器 {defined}；预期 {sorted(EXPECTED_KEYS)}。"
            "钉扎面若有意变更，须同步修订 EXPECTED_KEYS。"
        )
        return 1
    section_of = {item["key"]: item for item in SECTIONS}
    current = {key: (root / key).read_text(encoding="utf-8") for key in EXPECTED_KEYS}
    spec = section_of[TARGET]

    mutated = dict(current)
    try:
        mutated[TARGET] = shift_colon(current[TARGET])
    except ValueError:
        print("[错误] 变异锚点未命中，测试无意义。")
        return 1
    if mutated[TARGET] == current[TARGET]:
        print("[错误] 变异锚点未命中，测试无意义。")
        return 1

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

    with tempfile.TemporaryDirectory() as tmp:
        artifact = Path(tmp) / "REPORT.md"
        artifact.write_text("外部复核产物（测试用，不写入仓库）。\n", encoding="utf-8")
        sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
        baseline = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True
        ).stdout.strip()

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
            }

        pins = {
            key: reviewed_pin(
                key, fingerprint(current[key], section_of[key]["start"], section_of[key]["end"])
            )
            for key in EXPECTED_KEYS
        }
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

        run("SP01", "改区段不更新指纹", mutated, current, pins, [], "指纹未更新")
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
            record.replace(f"区段：{TARGET}", f"区段：{OTHER_KEY}"),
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
        # SP23：基线取 TARGET 路径的上一次提交（是 HEAD 祖先、文件存在、内容不同）。
        logged = subprocess.run(
            ["git", "log", "--format=%H", "-n", "2", "--", spec["path"]],
            cwd=root, capture_output=True, text=True,
        )
        touched_by = logged.stdout.split()
        if logged.returncode != 0 or len(touched_by) < 2:
            print(
                f"[错误] 取不到 `{spec['path']}` 的上一次提交（git log 返回 {len(touched_by)} 个"
                f"提交，rc={logged.returncode}），SP23 无法构造，测试无意义。"
                f"{logged.stderr.strip()}"
            )
            return 1
        stale = touched_by[1]
        bad_basis(
            "SP23",
            "复核基线处的区段内容已变",
            record.replace(f"复核基线：{baseline}", f"复核基线：{stale}"),
            "内容与当前内容不一致",
        )

        # SP21：整文件区段，文件尾部（最后一个键之后）同样在指纹内。
        extra = dict(current)
        extra[TARGET] = current[TARGET] + "\n// tail injection\n"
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
                TARGET: {
                    "reason": "x", "missing_review": "x", "due": "x",
                    "owner": "x", "todo": "T-000",
                }
            },
        )

        # SP37–SP40：内容锚与变更历史（批次 0102）——`--write` 不得把改动重冻抹平。
        now = fingerprint(current[TARGET], spec["start"], spec["end"])
        decl_pins = dict(pins)
        decl_pins[TARGET] = {
            "sha256": now,
            "path": spec["path"],
            "anchor": now,
            "basis": DECLARATION,
        }
        changed = dict(current)
        changed[TARGET] = mutated[TARGET]
        changed2 = dict(changed)
        changed2[TARGET] = shift_colon(changed[TARGET])

        # SP37：内容未变，`--write` 仍可正常刷新。
        sp37_pins = Path(tmp) / "pins-sp37.json"
        code37, msg37 = write_sections(root, sp37_pins, current, decl_pins, [], "")
        written37 = (
            json.loads(sp37_pins.read_text(encoding="utf-8"))["sections"]
            if sp37_pins.exists()
            else {}
        )
        entry37 = written37.get(TARGET, {})
        ok37 = (
            code37 == 0
            and entry37.get("anchor") == now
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
            root, sp38_pins, changed, decl_pins, [DECLARATION], ""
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
            root, sp39_pins, changed, decl_pins, [DECLARATION], "测试：改写一处键值分隔"
        )
        written39 = (
            json.loads(sp39_pins.read_text(encoding="utf-8"))["sections"]
            if sp39_pins.exists()
            else {}
        )
        entry39 = written39.get(TARGET, {})
        history39 = entry39.get("history") or []
        new_fingerprint = fingerprint(changed[TARGET], spec["start"], spec["end"])
        first = history39[0] if history39 else {}
        ok39 = (
            code39 == 0
            and entry39.get("anchor") == now
            and len(history39) == 1
            and first.get("from") == now
            and first.get("to") == new_fingerprint
            and first.get("reason") == "测试：改写一处键值分隔"
            and bool(first.get("at"))
            and "commit" in first
            and first.get("section") == TARGET
            and "指纹自" in str(first.get("summary"))
            and "测试：改写一处键值分隔" in str(first.get("summary"))
        )
        total += 1
        failures += 0 if ok39 else 1
        print(
            f"| SP39 | 内容已变、已给理由 | 通过 | {'通过' if ok39 else '阻断'} | "
            f"rc={code39}；history={len(history39)}；旧指纹保留="
            f"{first.get('from') == now}；理由={first.get('reason')} |"
        )

        # SP40：第二次变更继续追加，链首仍是原锚，旧指纹不丢。
        code40, msg40 = write_sections(
            root, sp39_pins, changed2, written39, [DECLARATION], "测试：第二次改写"
        )
        written40 = json.loads(sp39_pins.read_text(encoding="utf-8"))["sections"]
        entry40 = written40.get(TARGET, {})
        history40 = entry40.get("history") or []
        new_fingerprint2 = fingerprint(changed2[TARGET], spec["start"], spec["end"])
        chain_ok = (
            len(history40) == 2
            and history40[0].get("from") == now
            and history40[1].get("from") == history40[0].get("to")
            and history40[-1].get("to") == new_fingerprint2
        )
        errors40 = evaluate(
            root, changed2, current, written40, [record], {}
        )
        trace = next(
            (item for item in errors40 if "无复核声明下区段内容已变更" in item), ""
        )
        ok40 = code40 == 0 and chain_ok and bool(trace) and "已变更 2 次" in trace
        total += 1
        failures += 0 if ok40 else 1
        print(
            f"| SP40 | 第二次变更与历史链 | 通过 | {'通过' if ok40 else '阻断'} | "
            f"rc={code40}；history={len(history40)}；链首保留={history40[0].get('from') == now if history40 else False}；"
            f"{trace[:80] if trace else '未报持续变更'} |"
        )

        # SP48：内容未变时的 basis 升级（T-213）——只换 basis，不动指纹与 history。
        sp48_path = Path(tmp) / "pins-sp48.json"
        code48, msg48 = write_sections(
            root, sp48_path, current, decl_pins, [record], ""
        )
        entry48 = (
            json.loads(sp48_path.read_text(encoding="utf-8"))["sections"][TARGET]
            if sp48_path.exists()
            else {}
        )
        ok48 = (
            code48 == 0
            and entry48.get("basis") == record.strip()
            and entry48.get("sha256") == now
            and "history" not in entry48
        )
        total += 1
        failures += 0 if ok48 else 1
        print(
            f"| SP48 | 内容未变时把无复核声明升级为合格 basis | 通过 | "
            f"{'通过' if ok48 else '不符'} | rc={code48}；指纹不变="
            f"{entry48.get('sha256') == now}；无新增 history="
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

        # SP51/SP52：三个保留区段逐个覆盖——规则 1 与规则 3 对每个区段都生效，不止 TARGET。
        touched = dict(current)
        touched_pins = dict(pins)
        touched_records = []
        try:
            for key in EXPECTED_KEYS:
                item = section_of[key]
                touched[key] = shift_colon(current[key])
                touched_pins[key] = reviewed_pin(
                    key, fingerprint(touched[key], item["start"], item["end"])
                )
                touched_records.append(
                    RECORD.format(key=key, artifact=artifact, sha=sha, baseline=baseline)
                )
        except ValueError:
            print("[错误] SP51 变异锚点未命中，测试无意义。")
            return 1
        errors51 = evaluate(root, touched, current, pins, [], {})
        missed51 = [
            key
            for key in EXPECTED_KEYS
            if not any(f"{key}：指纹未更新" in error for error in errors51)
        ]
        total += 1
        failures += 0 if not missed51 else 1
        print(
            f"| SP51 | 三个保留区段各改一处、都不更新指纹 | 阻断 | "
            f"{'阻断' if not missed51 else '未阻断'} | 指纹未更新 "
            f"{len(EXPECTED_KEYS) - len(missed51)}/{len(EXPECTED_KEYS)} 个区段"
            f"{'' if not missed51 else '；漏报：' + '，'.join(missed51)} |"
        )
        run(
            "SP52",
            "三个保留区段同时改动并更新指纹、各附合格复核记录",
            touched,
            current,
            touched_pins,
            touched_records,
            None,
        )

    print()
    print(f"规格区段绑定测试 {total} 条，符合预期 {total - failures} 条。")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
