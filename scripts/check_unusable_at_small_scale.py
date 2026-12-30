#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""维护期检查：unusable_at_small_scale 标记集合与 C1 阈值判定一致性（批次 0238 建立，ADR-0040；
批次 0242 改为双测试集并集口径，ADR-0041；批次 0331 改为分层口径＋第 10 套一次性冻结基准，
ADR-0057，见 adr/0057-c1-marker-reeval-and-checker-stratified-switch.md；批次 0333（ADR-0060）：
方法库可扩充，冻结基准 24 条目不变；新增方法不得带标记）。

分层口径：定义改写型档按阈值 0.9（口径甲 top-3、条目级召回）驱动标记；情境口语型档只披露、
不设阈值、不作标记触发依据。判定基准＝第 10 套 C1 验收集主配置 --c1-v3 一次性实测的
24 条目逐条目命中/总数冻结表（FROZEN_ENTRY_HITS，来源 0330 一次性主配置原始输出
validate0330-primary.json，仓库外证据；sha256 见 ADR-0057）。第 10 套一次性已消耗、
永久退出：本检查器不调用检索、不导入检索脚本、不起子进程、不重跑第 10 套，
只读 knowledge/fresh10-testset.jsonl（核 sha256/行数/键序/ID 连续/track/判定档分布，
不打印任何题面）、两条知识数据源与 CHARTER.md。

冻结基准及其来源 sha 的变更须另立 ADR、另批实现并走同号 L1；本脚本不得自行回写基准或绕过。
纯标准库、确定性、只读、无网络/模型/第三方依赖、不写文件。
非门禁、不进 pins、不接入 .githooks；维护期手工运行。
退出码：0 = 通过；1 = 读数/标记/CHARTER 不一致；2 = 解析或读取失败。
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRESH10_PATH = ROOT / "knowledge" / "fresh10-testset.jsonl"
ONTOLOGY_PATH = ROOT / "knowledge" / "anchored-entries.jsonl"
METHODS_PATH = ROOT / "knowledge" / "methods" / "registry-skeleton.md"
CHARTER_PATH = ROOT / "CHARTER.md"

THRESHOLD = 0.9
MARKER = "unusable_at_small_scale"
PRIMARY_CONFIG = "--c1-v3"
FRESH10_SHA256 = "7089db576fe2ffbeea5e4ef97e1ee4cf76dad59e18cfe2bc15d7b1ef6df514ea"
FRESH10_ROWS = 72
DEF_ROWS = 48
PER_ENTRY = 2
ROW_KEYS = ["query_id", "key", "value", "expected", "derivation", "track"]

# 第 10 套主配置 --c1-v3 定义改写型档冻结基准（0330 一次性实测，24 条目各 2/2）。
FROZEN_ENTRY_HITS = {
    "Project": (2, 2),
    "Actor": (2, 2),
    "Commitment": (2, 2),
    "Deliverable": (2, 2),
    "Constraint": (2, 2),
    "Outcome": (2, 2),
    "Assertion": (2, 2),
    "Accountable": (2, 2),
    "Responsible": (2, 2),
    "Subject": (2, 2),
    "HumanActor": (2, 2),
    "LegalEntity": (2, 2),
    "AIActor": (2, 2),
    "Contract": (2, 2),
    "ProjectCharter": (2, 2),
    "TailoringRecord": (2, 2),
    "M-EST-01": (2, 2),
    "M-DEC-01": (2, 2),
    "M-RISK-01": (2, 2),
    "M-EV-01": (2, 2),
    "M-PROC-01": (2, 2),
    "M-CHAR-01": (2, 2),
    "M-QUAL-01": (2, 2),
    "M-STATUS-01": (2, 2),
}

CHARTER_REQUIRED = [
    "阈值定为 0.9",
    "分层口径",
    "第 10 套",
    "48/48",
    "24 条目均 2/2",
    "低于阈值条目 0 条",
    "C1 达标（限定口径，见 `adr/0058-c1-conformance-claim.md`）",
    "adr/0057-c1-marker-reeval-and-checker-stratified-switch.md",
    "不重跑第 10 套",
]
CHARTER_FORBIDDEN = [
    "待第 5 套验收集后统一复评",
    "4 条已标记",
    "维持不动",
    "不构成 C1 达标宣称",
    "达标宣称待人类另行裁定",
]


def fail_parse(msg):
    print(f"[解析/读取失败] {msg}")
    print("失败")
    sys.exit(2)


def fail_inconsistent(msg):
    print(f"[不一致] {msg}")
    print("失败")
    sys.exit(1)


def load_jsonl(path):
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail_parse(f"无法读取 {path}: {exc}")
    rows = []
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            rows.append((lineno, raw, json.loads(raw)))
        except json.JSONDecodeError as exc:
            fail_parse(f"{path} 第 {lineno} 行 JSON 解析失败: {exc}")
    return rows


def check_fresh10():
    """核第 10 套测试集结构（不打印任何题面 value）。"""
    try:
        blob = FRESH10_PATH.read_bytes()
    except OSError as exc:
        fail_parse(f"无法读取 {FRESH10_PATH}: {exc}")
    sha = hashlib.sha256(blob).hexdigest()
    if sha != FRESH10_SHA256:
        fail_inconsistent(f"fresh10 sha256 不符: {sha}")
    rows = load_jsonl(FRESH10_PATH)
    if len(rows) != FRESH10_ROWS:
        fail_inconsistent(f"fresh10 行数 {len(rows)} != {FRESH10_ROWS}")
    def_counts = {}
    disclosure = 0
    for idx, (lineno, _raw, row) in enumerate(rows, 1):
        if list(row.keys()) != ROW_KEYS:
            fail_parse(f"fresh10 第 {lineno} 行键集/键序不符（须恰 6 字段固定序）")
        qid = row.get("query_id")
        if qid != f"K-{idx:03d}":
            fail_inconsistent(f"fresh10 第 {lineno} 行 query_id 不连续: {qid}")
        if row.get("track") != "paraphrase":
            fail_inconsistent(f"fresh10 {qid} track 不是 paraphrase")
        expected = row.get("expected")
        if not isinstance(expected, str) or not expected:
            fail_parse(f"fresh10 {qid} 缺少 expected")
        if idx <= DEF_ROWS:
            def_counts[expected] = def_counts.get(expected, 0) + 1
        else:
            disclosure += 1
    if set(def_counts) != set(FROZEN_ENTRY_HITS):
        fail_inconsistent("判定档条目集合与冻结基准键集不一致")
    bad = sorted(e for e, n in def_counts.items() if n != PER_ENTRY)
    if bad:
        fail_inconsistent(f"判定档 K-001–K-048 每条目须恰 {PER_ENTRY} 条，不符: {bad}")
    print(f"fresh10 结构核对: sha256 一致、{FRESH10_ROWS} 行、K-001–K-072 连续无重、"
          f"6 字段键序一致、track 全 paraphrase、判定档 {DEF_ROWS} 条每 24 条目各 {PER_ENTRY} 条、"
          f"披露档 {disclosure} 条（不打印题面）")


def knowledge_sources():
    """读两条知识数据源，返回 (16 术语行序, 全部方法块序, 本体标记集合, 方法标记集合)。"""
    terms = []
    marked_onto = set()
    for lineno, raw, obj in load_jsonl(ONTOLOGY_PATH):
        term = obj.get("term")
        if not isinstance(term, str) or not term.strip():
            fail_parse(f"本体第 {lineno} 行缺少 term 字段")
        terms.append(term)
        if obj.get("status") == MARKER:
            marked_onto.add(term)
        elif MARKER in raw:
            fail_inconsistent(f"本体第 {lineno} 行（{term}）文本含 {MARKER} 但 status 键不是该标记")
    if len(terms) != 16:
        fail_inconsistent(f"本体术语数 {len(terms)} != 16")

    try:
        text = METHODS_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        fail_parse(f"无法读取 {METHODS_PATH}: {exc}")
    methods = []
    marked_methods = set()
    blocks = re.split(r"^(####\s+(M-[A-Z]+-\d+)\b[^\n]*)$", text, flags=re.MULTILINE)
    # re.split 带捕获组：[前导文本, 标题行, 方法ID, 块体, 标题行, 方法ID, 块体, ...]
    for i in range(1, len(blocks) - 2, 3):
        mid, body = blocks[i + 1], blocks[i + 2]
        methods.append(mid)
        status_values = []
        for line in body.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] == "status":
                status_values.append(cells[1])
        if len(status_values) > 1:
            fail_inconsistent(f"方法块 {mid} 存在重复 status 行（{len(status_values)} 行）")
        if status_values and status_values[0] == MARKER:
            marked_methods.add(mid)
        elif MARKER in body:
            fail_inconsistent(f"方法块 {mid} 文本含 {MARKER} 但未解析到对应 status 标记行")
    if len(set(methods)) != len(methods):
        fail_inconsistent(f"方法块 ID 存在重复: {methods}")
    return terms, methods, marked_onto, marked_methods


def check_frozen(terms, methods):
    """核冻结表：16 术语行序＝前 16 键；8 冻结方法均存在且相对顺序不变；复算 flagged。"""
    frozen_keys = list(FROZEN_ENTRY_HITS)
    frozen_terms = frozen_keys[:16]
    frozen_methods = frozen_keys[16:]
    if terms != frozen_terms:
        fail_inconsistent("FROZEN_ENTRY_HITS 前 16 键与本体术语行序不一致")
    if [m for m in methods if m in set(frozen_methods)] != frozen_methods:
        fail_inconsistent("FROZEN_ENTRY_HITS 的 8 个冻结方法须全部存在且相对顺序不变")
    sum_hit = sum_total = 0
    print(f"冻结基准（第 10 套主配置 {PRIMARY_CONFIG} 定义改写型档，0330 一次性实测，不重跑）:")
    for eid, (hit, total) in FROZEN_ENTRY_HITS.items():
        if total != PER_ENTRY:
            fail_inconsistent(f"冻结基准 {eid} total={total} != {PER_ENTRY}")
        sum_hit += hit
        sum_total += total
        recall = hit / total
        verdict = "低于阈值" if recall < THRESHOLD else "不低于阈值"
        print(f"  {eid}: {hit}/{total} = {recall:.4f}（{verdict}）")
    if sum_hit != DEF_ROWS or sum_total != DEF_ROWS:
        fail_inconsistent(f"冻结基准合计 {sum_hit}/{sum_total} != {DEF_ROWS}/{DEF_ROWS}")
    print(f"冻结基准合计: {sum_hit}/{sum_total} = {sum_hit / sum_total:.4f}")
    flagged = sorted(
        eid for eid, (hit, total) in FROZEN_ENTRY_HITS.items()
        if total > 0 and hit / total < THRESHOLD
    )
    if flagged:
        fail_inconsistent(f"冻结基准复算 flagged 须为 ∅，实际: {flagged}")
    return flagged


def check_charter():
    """C1 检查行与当前状态行须含必需要素且不含旧过渡语。"""
    try:
        lines = CHARTER_PATH.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail_parse(f"无法读取 {CHARTER_PATH}: {exc}")
    in_c1 = False
    check_line = status_line = None
    for line in lines:
        m = re.match(r"^\*\*(C\d)", line)
        if m:
            in_c1 = m.group(1) == "C1"
            continue
        if in_c1 and line.startswith("**检查**："):
            check_line = line
        if in_c1 and line.startswith("**当前状态**："):
            status_line = line
    if check_line is None or status_line is None:
        fail_inconsistent("CHARTER.md 未找到 C1 块的检查行/当前状态行")
    combined = check_line + "\n" + status_line
    missing = [token for token in CHARTER_REQUIRED if token not in combined]
    if missing:
        fail_inconsistent(f"CHARTER C1 检查/当前状态行缺少要素: {missing}")
    present = [token for token in CHARTER_FORBIDDEN if token in combined]
    if present:
        fail_inconsistent(f"CHARTER C1 检查/当前状态行仍含旧过渡语: {present}")


def main():
    argparse.ArgumentParser(
        prog="check_unusable_at_small_scale.py",
        description="维护期检查：unusable_at_small_scale 标记集合 = 第 10 套主配置 --c1-v3 定义改写型档冻结基准复算的低于阈值条目集合（分层口径，adr/0057-c1-marker-reeval-and-checker-stratified-switch.md，批次 0331），且 CHARTER C1 检查/当前状态一致（只读、不调用检索、不重跑第 10 套，非门禁、不进 pins）。",
    ).parse_args()

    print(f"阈值: {THRESHOLD}")
    print("口径: 浅层/分层口径（定义改写型档驱动标记，口径甲 top-3、条目级召回；情境口语型档只披露、不设阈值）")
    print(f"判定基准: 第 10 套一次性冻结基准（主配置 {PRIMARY_CONFIG}，ADR-0057；不调用检索、不重跑第 10 套）")
    check_fresh10()
    terms, methods, marked_onto, marked_methods = knowledge_sources()
    flagged = check_frozen(terms, methods)
    marked = marked_onto | marked_methods
    missing = sorted(set(flagged) - marked)
    extra = sorted(marked - set(flagged))
    print(f"低于阈值 {len(flagged)} 条（flagged={flagged}）")
    print(f"marked（本体）: {sorted(marked_onto)}")
    print(f"marked（方法）: {sorted(marked_methods)}")
    print(f"标记集合 {len(marked)} 条")
    if missing or extra:
        fail_inconsistent(f"标记集合与冻结基准判定集合不一致: missing={missing} extra={extra}")
    check_charter()
    print("CHARTER C1 一致（检查/当前状态行要素齐全、无旧过渡语）")
    print("通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())