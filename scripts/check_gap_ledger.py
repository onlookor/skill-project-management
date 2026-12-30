#!/usr/bin/env python3
"""核查 GAP_LEDGER.md 的结构、覆盖、到期与 TODO 交叉引用。

RG 表与缺口主表（G 表）的关系：**两套编号不同源**——RG 来自 D6 第 8 节的需求缺口，
G 来自“规则正文 ↔ 判定列”的缺口。仅当某条 RG 行显式引用 `G-NNN` 时，检查器才核对
被引用的 G 条目状态；未显式引用时不构成对应关系，不得据此推断映射或补齐编号。

用法：python3 scripts/check_gap_ledger.py [--staged] [--root DIR]
退出码：0 = 通过；1 = 存在错误（含到期未裁定）；2 = 结构无法解析。
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

LEDGER = "GAP_LEDGER.md"
METHOD = "spec/methods/deterministic-checker.md"
TODO = "TODO.md"
CONFIG_SCHEMA = "contracts/schema/runtime-config.schema.json"
RG_SECTION = "## 需求缺口（RG）与配置改判"

LEVEL_MAX = {"L1": 1, "L2": 2, "L3": 2}
CAUSES = {
    "undefined-object",
    "rule-stricter",
    "severity-mismatch",
    "representation-defect",
    "implementation-defect",
}
STATUSES = {"open", "closed"}
RESOLUTIONS = {"rule-change", "check-change", "doc-only", "accepted"}
CLOSURE_PREFIXES = ("外部复核：",)
EXTERNAL_RE = re.compile(r"^外部复核：([^；\s]+)；sha256：([0-9a-f]{64})(?:；|$)")
SAME_SOURCE_MARKERS = (
    "同源自查",
    "同源运行",
    "自家原型",
    "自家脚本",
    "样例与实现同源",
    "自查通过",
    "退出 0 即",
    "原型通过即",
)

MILESTONE_RE = re.compile(r"^M([0-7])$")
GAP_ID_RE = re.compile(r"^G-\d{3}$")
RG_ID_RE = re.compile(r"^(RG-\d{2})(?:\s|（|$)")
RG_SUSPECT_RE = re.compile(r"^\**\s*RG[-_]?\d+")
CFG_ID_RE = re.compile(r"CFG-\d{2}")
TODO_ID_RE = re.compile(r"^T-\d{3}$")
RG_FIELDS = (
    "status",
    "level",
    "ruling",
    "absorbed",
    "remaining",
    "exit",
    "related",
)
RG_LABELS = {
    "status": "状态",
    "level": "等级",
    "ruling": "原判（第 2 节）",
    "absorbed": "被配置吸收的部分",
    "remaining": "仍是缺口的部分",
    "exit": "剩余关闭出口",
    "related": "关联",
}


def repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if result.returncode != 0:
        print("[错误] 当前目录不在 git 仓库中，无法核查缺口台账。")
        sys.exit(2)
    return Path(result.stdout.strip())


def external_closure_errors(root: Path, closure: str) -> list[str]:
    """核对关闭依据的外部产物：路径存在且 sha256 一致。

    这是对“路径 + 哈希”的机械核对，不验证复核者身份，也不验证报告内容；
    哈希由复核方下一轮复核。
    """
    match = EXTERNAL_RE.match(closure.strip())
    if match is None:
        return ["关闭依据必须写成 `外部复核：<路径>；sha256：<64位小写十六进制>`"]
    path_text, expected = match.groups()
    path = Path(path_text)
    if not path.is_absolute():
        path = root / path
    if not path.exists():
        return [f"外部复核路径不存在：{path_text}"]
    if not path.is_file():
        return [f"外部复核路径不是文件：{path_text}"]
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        return [
            f"外部复核 sha256 不符：登记 {expected[:12]}…，实际 {actual[:12]}…"
        ]
    return []


def split_row(line: str):
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    return [cell.strip() for cell in stripped.strip("|").split("|")]


def read(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def parse_ledger(text: str):
    match = re.search(r"\*\*当前里程碑\*\*：\s*(M[0-7])", text)
    current = match.group(1) if match else None

    audit = {}
    gaps = {}
    for line in text.splitlines():
        cells = split_row(line)
        if not cells:
            continue
        first = cells[0].strip("`")
        if first in ("编号", "check_id"):
            continue
        if len(cells) == 13 and cells[-1] == "":
            cells = cells[:12]
        if len(cells) == 12 and GAP_ID_RE.match(first):
            gaps[first] = {
                "status": cells[1],
                "cause": cells[2],
                "level": cells[3],
                "impact": cells[4],
                "blocking": cells[5],
                "owner": cells[6],
                "registered": cells[7],
                "resolution": cells[8],
                "todo": cells[9],
                "description": cells[10],
                "closure": cells[11],
            }
        elif len(cells) == 4 and re.fullmatch(r"[A-Z_]+", first):
            audit[first] = {"conclusion": cells[2], "reviewed": cells[3]}
    return current, audit, gaps


def parse_rg(text: str):
    """解析“需求缺口（RG）与配置改判”节：固定 8 列，返回 (行, 是否有节, 表头合规, 结构错误)。

    首列形如 `RG-NN` 的行必须恰为 8 列，且同一编号只能出现一次：
    列数不符（如漏写“关联”列后的 7 列）与重复编号都会使后者静默覆盖前者，
    因此一律报结构错误，不得 `continue` 跳过。首列疑似 RG 编号却不符合规范
    （如 `RG-1`、`**RG-01**`、`RG_01`）同样报结构错误。未显式引用 `G-NNN` 时
    仍不校验与缺口主表的对应关系（两套编号不同源）。
    """
    rows = {}
    errors: list[str] = []
    found = False
    header = False
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = line.startswith(RG_SECTION)
            found = found or in_section
            continue
        if not in_section:
            continue
        cells = split_row(line)
        if not cells:
            continue
        first = cells[0].strip("`")
        if first == "编号":
            header = len(cells) == len(RG_FIELDS) + 1 and cells[1:] == list(RG_LABELS.values())
            continue
        match = RG_ID_RE.match(first)
        if match is None:
            if RG_SUSPECT_RE.match(first):
                errors.append(
                    f"[错误] 疑似 RG 编号但格式非法：{first}；"
                    "规范格式为 RG-NN（两位数字，首列单独成格），不得跳过"
                )
            continue
        if len(cells) == 9 and cells[-1] == "":
            cells = cells[:8]
        rg_id = match.group(1)
        if len(cells) != 8:
            errors.append(
                f"[错误] {rg_id} 行有 {len(cells)} 列，RG 表固定 8 列；"
                "列数不符不得跳过，须补齐或删除该行"
            )
            continue
        if rg_id in rows:
            errors.append(f"[错误] RG 编号重复：{rg_id}（后者不得覆盖前者）")
            continue
        rows[rg_id] = {
            field: value.strip("`")
            for field, value in zip(RG_FIELDS, cells[1:])
        }
    return rows, found, header, errors


def rg_errors(rg_rows: dict, gaps: dict, config_keys: set[str]) -> list[str]:
    """RG 表结构：改判列非空、状态词合法且不得 closed、CFG 引用真实存在。

    状态与缺口主表的一致性只在 RG 行显式引用 `G-NNN` 时可比对：RG 编号来自
    D6 第 8 节的需求缺口，G 编号来自“规则正文 ↔ 判定列”缺口，两套编号不同源；
    引用存在即要求目标存在且状态相同，未引用则不据此报错（不凭空造映射）。
    """
    errors: list[str] = []
    for rg_id, row in rg_rows.items():
        if row["status"] not in STATUSES:
            errors.append(f"[错误] {rg_id} 的状态 `{row['status']}` 非法")
        if row["status"] == "closed":
            errors.append(
                f"[错误] {rg_id} 的改判不得以 closed 收尾；"
                "关闭必须走缺口主表的常规关闭依据（AGENTS.md 3.6.6）"
            )
        if row["level"] not in LEVEL_MAX:
            errors.append(f"[错误] {rg_id} 的等级 `{row['level']}` 非法")
        for field in ("ruling", "absorbed", "remaining", "exit"):
            if not row[field]:
                errors.append(f"[错误] {rg_id} 的「{RG_LABELS[field]}」为空")
        for gap_id in re.findall(r"G-\d{3}", row["related"]):
            if gap_id not in gaps:
                errors.append(f"[错误] {rg_id} 关联了不存在的缺口 {gap_id}")
            elif gaps[gap_id]["status"] != row["status"]:
                errors.append(
                    f"[错误] {rg_id} 的状态 `{row['status']}` 与缺口主表 "
                    f"{gap_id} 的 `{gaps[gap_id]['status']}` 不一致"
                )
        if config_keys:
            for ref in sorted(set(CFG_ID_RE.findall(" ".join(row.values())))):
                if ref not in config_keys:
                    errors.append(
                        f"[错误] {rg_id} 引用了配置 schema 中不存在的键 {ref}"
                    )
    return errors


def parse_checks(text: str):
    checks = {}
    for line in text.splitlines():
        cells = split_row(line)
        if cells and len(cells) >= 5 and cells[0].startswith("`"):
            check_id = cells[0].strip("`")
            if re.fullmatch(r"[A-Z_]+", check_id) and re.fullmatch(r"G-[A-G]\d", cells[1]):
                checks[check_id] = cells[1]
    return checks


def parse_todo_gap_items(text: str):
    items = set()
    for line in text.splitlines():
        cells = split_row(line)
        if cells and len(cells) >= 3 and TODO_ID_RE.match(cells[0]):
            if cells[2] == "判定口径裁定":
                items.add(cells[0])
    return items


def milestone_number(value: str):
    match = MILESTONE_RE.match(value)
    return int(match.group(1)) if match else None


def self_test() -> int:
    """关闭依据字段的正负例：路径存在 + 哈希一致才通过。"""
    import tempfile

    with tempfile.TemporaryDirectory(prefix="pm-closure-") as tmp:
        root = Path(tmp)
        report = root / "report.md"
        report.write_text("external review report\n", encoding="utf-8")
        digest = hashlib.sha256(report.read_bytes()).hexdigest()
        cases = [
            (
                "E01",
                "路径存在、哈希一致",
                f"外部复核：{report}；sha256：{digest}",
                None,
            ),
            (
                "E02",
                "路径不存在",
                f"外部复核：{root / 'missing.md'}；sha256：{digest}",
                "路径不存在",
            ),
            (
                "E03",
                "哈希不符",
                f"外部复核：{report}；sha256：{'0' * 64}",
                "sha256 不符",
            ),
            (
                "E04",
                "伪造路径（不是文件）",
                f"外部复核：{root}；sha256：{digest}",
                "不是文件",
            ),
            (
                "E05",
                "缺少 sha256 字段",
                f"外部复核：{report}",
                "必须写成",
            ),
        ]
        print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
        print("|---|---|---|---|---|")
        failures = 0
        for case_id, label, closure, expected in cases:
            errors = external_closure_errors(root, closure)
            if expected is None:
                ok = not errors
                actual = "通过" if ok else "报错"
                evidence = "无问题" if ok else errors[0]
            else:
                ok = any(expected in error for error in errors)
                actual = "报错" if errors else "未报错"
                evidence = next(
                    (error for error in errors if expected in error), "未命中预期"
                )
            failures += 0 if ok else 1
            print(
                f"| {case_id} | {label} | {'通过' if expected is None else '报错'} | "
                f"{actual} | {evidence} |"
            )
    print()
    print(f"关闭依据字段测试 {len(cases)} 条，符合预期 {len(cases) - failures} 条。")
    failures += rg_self_test()
    failures += rg_parse_self_test()
    return 0 if not failures else 1


def rg_self_test() -> int:
    """RG 表结构正负例：字段非空、状态一致、CFG 引用真实、改判不得 closed。"""
    gaps = {"G-001": {"status": "open"}, "G-002": {"status": "closed"}}
    config_keys = {"CFG-01", "CFG-02"}
    base = {
        "status": "open",
        "level": "L2",
        "ruling": "原判",
        "absorbed": "改判至 CFG-01",
        "remaining": "判据仍缺",
        "exit": "非同源复核",
        "related": "G-001",
    }

    def rows(**overrides) -> dict:
        row = dict(base)
        row.update(overrides)
        return {"RG-01": row}

    cases = [
        ("R01", "字段齐全、状态一致", rows(), None),
        ("R02", "被配置吸收的部分为空", rows(absorbed=""), "为空"),
        ("R03", "改判导致 closed", rows(status="closed"), "不得以 closed"),
        ("R04", "RG→CFG 指向不存在的键", rows(absorbed="改判至 CFG-99"), "不存在的键"),
        ("R05", "状态与主表不一致", rows(related="G-002"), "不一致"),
    ]
    print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
    print("|---|---|---|---|---|")
    failures = 0
    for case_id, label, rg_rows, expected in cases:
        errors = rg_errors(rg_rows, gaps, config_keys)
        if expected is None:
            ok = not errors
            actual = "通过" if ok else "报错"
            evidence = "无问题" if ok else errors[0]
            want = "通过"
        else:
            ok = any(expected in error for error in errors)
            actual = "报错" if errors else "未报错"
            evidence = next((error for error in errors if expected in error), "未命中预期")
            want = "报错"
        failures += 0 if ok else 1
        print(f"| {case_id} | {label} | {want} | {actual} | {evidence} |")
    print()
    print(f"RG 表结构测试 {len(cases)} 条，符合预期 {len(cases) - failures} 条。")
    return failures


def rg_parse_self_test() -> int:
    """RG 表解析正负例：列数不符与重复编号不得静默跳过。"""
    header = (
        "| 编号 | 状态 | 等级 | 原判（第 2 节） | 被配置吸收的部分 | "
        "仍是缺口的部分 | 剩余关闭出口 | 关联 |"
    )
    rule = "|---|---|---|---|---|---|---|---|"
    row = "| RG-01 | open | L2 | 原判 | 吸收 | 剩余 | 出口 | G-001 |"
    short = "| RG-02 | open | L2 | 原判 | 吸收 | 剩余 | 出口 |"

    def ledger(*rows: str) -> str:
        return "\n".join([RG_SECTION, "", header, rule, *rows, ""])

    cases = [
        ("R06", "列数不足（7 列）", ledger(row, short), "固定 8 列"),
        ("R07", "RG 编号重复", ledger(row, row), "编号重复"),
        ("R08", "单行完整", ledger(row), None),
        ("R09", "未显式引用 G 编号", ledger(short.replace("| 出口 |", "| 出口 | 无 |")), None),
        ("R10", "格式非法：RG-1（少一位）", ledger("| RG-1 | open | L2 | 原判 | 吸收 | 剩余 | 出口 | G-001 |"), "疑似 RG 编号但格式非法"),
        ("R11", "格式非法：**RG-01**（加粗）", ledger("| **RG-01** | open | L2 | 原判 | 吸收 | 剩余 | 出口 | G-001 |"), "疑似 RG 编号但格式非法"),
        ("R12", "格式非法：RG_01（下划线）", ledger("| RG_01 | open | L2 | 原判 | 吸收 | 剩余 | 出口 | G-001 |"), "疑似 RG 编号但格式非法"),
    ]
    print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
    print("|---|---|---|---|---|")
    failures = 0
    for case_id, label, text, expected in cases:
        rows, found, header_ok, errors = parse_rg(text)
        if expected is None:
            ok = found and header_ok and bool(rows) and not errors
            actual = "通过" if ok else "报错"
            evidence = "无问题" if ok else (errors[0] if errors else "解析未产出数据行")
            want = "通过"
        else:
            ok = any(expected in error for error in errors)
            actual = "报错" if errors else "未报错"
            evidence = next((error for error in errors if expected in error), "未命中预期")
            want = "报错"
        failures += 0 if ok else 1
        print(f"| {case_id} | {label} | {want} | {actual} | {evidence} |")
    print()
    print(f"RG 表解析测试 {len(cases)} 条，符合预期 {len(cases) - failures} 条。")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staged", action="store_true", help="检查暂存区是否同步更新台账")
    parser.add_argument("--root", help="仓库根目录；默认由 git 推断")
    parser.add_argument("--self-test", action="store_true", help="关闭依据与 RG 表结构正负例")
    args = parser.parse_args()

    if args.self_test:
        return self_test()

    root = Path(args.root).resolve() if args.root else repo_root()
    ledger_text = read(root / LEDGER)
    method_text = read(root / METHOD)
    todo_text = read(root / TODO)
    if not ledger_text or not method_text:
        print("[错误] 无法读取 GAP_LEDGER.md 或方法注册表，结构无法解析。")
        return 2

    current, audit, gaps = parse_ledger(ledger_text)
    checks = parse_checks(method_text)
    todo_items = parse_todo_gap_items(todo_text)

    errors: list[str] = []
    if current is None:
        errors.append("[错误] GAP_LEDGER.md 缺少 `**当前里程碑**：M#` 头部")
    if not checks:
        errors.append("[错误] 未能从方法注册表解析出任何 check_id")

    # 覆盖矩阵：A 表 check_id 与核查矩阵必须一一对应。
    if set(audit) != set(checks):
        missing = sorted(set(checks) - set(audit))
        extra = sorted(set(audit) - set(checks))
        if missing:
            errors.append(f"[错误] 核查矩阵缺少 check_id：{', '.join(missing)}")
        if extra:
            errors.append(f"[错误] 核查矩阵含注册表外的 check_id：{', '.join(extra)}")
    for check_id, rule in checks.items():
        row = audit.get(check_id)
        if row and row["conclusion"] not in ("`consistent`", "consistent"):
            for token in re.findall(r"G-\d{3}", row["conclusion"]):
                if token not in gaps:
                    errors.append(f"[错误] {check_id} 引用了不存在的缺口 {token}")

    # 缺口字段与状态机。
    referenced = set()
    for row in audit.values():
        referenced.update(re.findall(r"G-\d{3}", row["conclusion"]))
    for gap_id, gap in gaps.items():
        if gap["cause"] not in CAUSES:
            errors.append(f"[错误] {gap_id} 的成因 `{gap['cause']}` 非法")
        if gap["level"] not in LEVEL_MAX:
            errors.append(f"[错误] {gap_id} 的等级 `{gap['level']}` 非法")
        if gap["status"] not in STATUSES:
            errors.append(f"[错误] {gap_id} 的状态 `{gap['status']}` 非法")
        if milestone_number(gap["registered"]) is None:
            errors.append(f"[错误] {gap_id} 的登记里程碑 `{gap['registered']}` 非法")
        for field in ("impact", "blocking", "owner", "description"):
            if not gap[field]:
                errors.append(f"[错误] {gap_id} 的 `{field}` 为空")
        if gap["status"] == "closed":
            if gap["resolution"] not in RESOLUTIONS:
                errors.append(f"[错误] {gap_id} 已关闭但处置出口 `{gap['resolution']}` 非法")
            if gap["resolution"] == "accepted" and "理由" not in gap["description"]:
                errors.append(f"[错误] {gap_id} 选择 accepted 但说明未写“理由：”")
            if gap["resolution"] == "doc-only" and "不检查" not in gap["description"]:
                errors.append(f"[错误] {gap_id} 选择 doc-only 但说明未注明“不检查”")
            # 关闭依据必须是外部产物路径 + sha256；转录件与同源自证一律拒绝。
            closure = gap["closure"]
            if not closure:
                errors.append(
                    f"[错误] {gap_id} 已关闭但“关闭依据”为空；"
                    "必须有 `外部复核：<路径>；sha256：<64hex>`（AGENTS.md 3.6.6）"
                )
            elif not closure.startswith(CLOSURE_PREFIXES):
                errors.append(
                    f"[错误] {gap_id} 的关闭依据 `{closure}` 不是外部复核记录；"
                    "转录件、同源运行结果均不得关闭缺口"
                )
            else:
                errors.extend(
                    f"[错误] {gap_id} {problem}"
                    for problem in external_closure_errors(root, closure)
                )
            for marker in SAME_SOURCE_MARKERS:
                if marker in closure or marker in gap["description"]:
                    errors.append(
                        f"[错误] {gap_id} 的关闭依据或说明出现同源自证措辞 `{marker}`；"
                        "同源运行结果不得关闭缺口"
                    )
        elif gap["resolution"]:
            errors.append(f"[错误] {gap_id} 仍为 open，但已填写处置出口")
        elif gap["closure"]:
            errors.append(f"[错误] {gap_id} 仍为 open，但已填写关闭依据")

        for token in re.findall(r"T-\d{3}", gap["todo"]):
            if not re.search(rf"\|\s*{token}\s*\|", todo_text):
                errors.append(f"[错误] {gap_id} 关联的 {token} 不存在于 TODO.md")

    for gap_id, gap in gaps.items():
        # 只有 open 缺口必须被核查矩阵锚定；closed 缺口已记录处置出口，
        # 再强制锚定会使其永远无法让矩阵达到 17/17 consistent（撤除条件）。
        if gap["status"] == "open" and gap_id not in referenced:
            errors.append(f"[错误] {gap_id} 未被任何影响面或核查矩阵引用")

    tracked_todo = set()
    for gap in gaps.values():
        tracked_todo.update(re.findall(r"T-\d{3}", gap["todo"]))
    for item in sorted(todo_items - tracked_todo):
        errors.append(f"[错误] TODO.md 的判定口径裁定项 {item} 未进入缺口台账")

    # 需求缺口（RG）与配置改判：结构与引用校验。
    rg_rows, rg_found, rg_header, rg_parse_errors = parse_rg(ledger_text)
    errors.extend(rg_parse_errors)
    if not rg_found:
        errors.append(f"[错误] GAP_LEDGER.md 缺少 `{RG_SECTION}` 节")
    elif not rg_header or not rg_rows:
        errors.append(f"[错误] {RG_SECTION} 的表头或数据行无法解析（固定 8 列）")
    config_keys: set[str] = set()
    try:
        schema = json.loads((root / CONFIG_SCHEMA).read_text(encoding="utf-8"))
        config_keys = set(schema["properties"]["config"]["properties"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        errors.append(f"[错误] 无法从 {CONFIG_SCHEMA} 读取配置键：{exc}")
    errors.extend(rg_errors(rg_rows, gaps, config_keys))

    # 到期计算。
    overdue = []
    if current is not None:
        current_num = milestone_number(current)
        for gap_id, gap in gaps.items():
            if gap["status"] != "open" or gap["level"] not in LEVEL_MAX:
                continue
            registered = milestone_number(gap["registered"])
            if registered is None:
                continue
            due = min(registered + LEVEL_MAX[gap["level"]], 7)
            if current_num >= due:
                overdue.append(gap_id)
                errors.append(
                    f"[错误] {gap_id} 已到期未裁定（登记 {gap['registered']}，"
                    f"{gap['level']} 上限 {LEVEL_MAX[gap['level']]}，到期 M{due}，当前 {current}）"
                )

    # 暂存同步：规则或判定列变更必须同批更新台账。
    if args.staged:
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=root,
            capture_output=True,
            text=True,
        )
        names = set(staged.stdout.split())
        if ("GRAMMAR.md" in names or METHOD in names) and LEDGER not in names:
            errors.append(
                "[错误] GRAMMAR.md 或方法判定列已暂存，但 GAP_LEDGER.md 未同批更新；"
                "规则/判定变更必须先过缺口复核（AGENTS.md 3.6）"
            )

    levels = {level: 0 for level in LEVEL_MAX}
    for gap in gaps.values():
        if gap["level"] in levels:
            levels[gap["level"]] += 1
    open_count = sum(1 for gap in gaps.values() if gap["status"] == "open")
    closed_count = len(gaps) - open_count
    consistent = sum(
        1 for row in audit.values() if row["conclusion"] in ("`consistent`", "consistent")
    )
    print(
        f"缺口台账核查：{len(gaps)} 条（open {open_count} / closed {closed_count}）；"
        f"L1 {levels['L1']} / L2 {levels['L2']} / L3 {levels['L3']}；"
        f"到期 {len(overdue)}；核查矩阵 {consistent}/{len(checks)} consistent。"
    )

    if errors:
        for error in errors:
            print(error)
        print(f"[失败] {len(errors)} 项错误。")
        return 1
    print("[通过] 缺口台账结构完整，无到期未裁定条目。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
