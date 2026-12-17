#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""维护期检查：unusable_at_small_scale 标记集合与 C1 阈值判定一致性（批次 0238 建立，ADR-0040；
批次 0242 改为双测试集并集口径，ADR-0041，见 adr/0041-c1-holdout-union-marking.md）。

并集规则：任一口径甲测试集低于阈值即标记。对主测试集
（knowledge/retrieval-testset.jsonl）与留出集（knowledge/holdout-testset.jsonl）
分别按 C1 口径甲（paraphrase 档、每查询取 top-3 候选、条目级召回）与阈值 0.9
实算低于阈值条目集合，并集 flagged = 主测试集低于阈值集合 ∪ 留出集低于阈值集合；
核对「知识条目中 unusable_at_small_scale 标记集合」恰等于该并集，并核对
CHARTER.md C1 当前状态与判定一致（须含阈值、标记、并集各条目 ID 与两套实测合计）。

检索结果复用 scripts/retrieve_knowledge.py（每个测试集分别子进程 --testset --json，
按 query_id 与测试集连接取 track/expected；命中判定 expected in matched 与其报告
一致），不另写匹配逻辑、不硬编码判定集合、不做条目特判。

纯标准库、确定性、只读、无网络/模型/第三方依赖、不写文件。
非门禁、不进 pins、不接入 .githooks；维护期手工运行。
退出码：0 = 通过；1 = 标记/判定/CHARTER 不一致；2 = 解析或调用失败。
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTSETS = (
    ("主测试集", ROOT / "knowledge" / "retrieval-testset.jsonl"),
    ("留出集", ROOT / "knowledge" / "holdout-testset.jsonl"),
)
ONTOLOGY_PATH = ROOT / "knowledge" / "anchored-entries.jsonl"
METHODS_PATH = ROOT / "knowledge" / "methods" / "registry-skeleton.md"
CHARTER_PATH = ROOT / "CHARTER.md"
RETRIEVE_PATH = ROOT / "scripts" / "retrieve_knowledge.py"

THRESHOLD = 0.9
MAIN_TRACK = "paraphrase"
MARKER = "unusable_at_small_scale"


def fail_parse(msg):
    print(f"[解析/调用失败] {msg}")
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


def retrieval_results(testset_path):
    """子进程调用既有检索通道，返回 query_id -> matched。"""
    proc = subprocess.run(
        [sys.executable, str(RETRIEVE_PATH), "--testset", str(testset_path), "--json"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        fail_parse(f"retrieve_knowledge.py 返回码 {proc.returncode}: {proc.stderr.strip()}")
    results = {}
    for lineno, raw in enumerate(proc.stdout.splitlines(), 1):
        if not raw.strip():
            continue
        try:
            res = json.loads(raw)
        except json.JSONDecodeError as exc:
            fail_parse(f"检索输出第 {lineno} 行 JSON 解析失败: {exc}")
        if not isinstance(res.get("query_id"), str) or not isinstance(res.get("matched"), list):
            fail_parse(f"检索输出第 {lineno} 行缺少 query_id/matched 字段")
        results[res["query_id"]] = res["matched"]
    return results


def compute_flagged(label, testset_path):
    """按口径甲与阈值实算单个测试集低于阈值条目集合（不硬编码）。"""
    rows = load_jsonl(testset_path)
    results = retrieval_results(testset_path)
    per_entry = {}
    track_hit = track_total = 0
    for lineno, _raw, row in rows:
        if row.get("status") == "impasse" or row.get("track") != MAIN_TRACK:
            continue
        qid, expected = row.get("query_id"), row.get("expected")
        if not isinstance(qid, str) or not isinstance(expected, str):
            fail_parse(f"{label}第 {lineno} 行缺少 query_id/expected")
        if qid not in results:
            fail_parse(f"{label}查询 {qid} 无对应检索结果")
        is_hit = expected in results[qid]
        agg = per_entry.setdefault(expected, {"hit": 0, "total": 0})
        agg["hit"] += int(is_hit)
        agg["total"] += 1
        track_hit += int(is_hit)
        track_total += 1
    if track_total == 0:
        fail_parse(f"{label}无 {MAIN_TRACK} 档有效查询，无法判定")
    flagged = sorted(
        eid for eid, v in per_entry.items()
        if v["total"] > 0 and v["hit"] / v["total"] < THRESHOLD
    )
    return per_entry, track_hit, track_total, flagged


def scan_marked():
    """扫描两条知识数据源的标记，返回 (本体标记集合, 方法标记集合)。"""
    marked_onto = set()
    for lineno, raw, obj in load_jsonl(ONTOLOGY_PATH):
        term = obj.get("term")
        if not isinstance(term, str) or not term.strip():
            fail_parse(f"本体第 {lineno} 行缺少 term 字段")
        if obj.get("status") == MARKER:
            marked_onto.add(term)
        elif MARKER in raw:
            fail_inconsistent(f"本体第 {lineno} 行（{term}）文本含 {MARKER} 但 status 键不是该标记")

    try:
        text = METHODS_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        fail_parse(f"无法读取 {METHODS_PATH}: {exc}")
    marked_methods = set()
    blocks = re.split(r"^(####\s+(M-[A-Z]+-\d+)\b[^\n]*)$", text, flags=re.MULTILINE)
    # re.split 带捕获组：[前导文本, 标题行, 方法ID, 块体, 标题行, 方法ID, 块体, ...]
    for i in range(1, len(blocks) - 2, 3):
        mid, body = blocks[i + 1], blocks[i + 2]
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
    return marked_onto, marked_methods


def check_charter(flagged, totals):
    """C1 块当前状态行须含阈值 0.9、标记、并集各条目 ID 与两套实测合计字面量。"""
    try:
        lines = CHARTER_PATH.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail_parse(f"无法读取 {CHARTER_PATH}: {exc}")
    in_c1 = False
    for line in lines:
        m = re.match(r"^\*\*(C\d)", line)
        if m:
            in_c1 = m.group(1) == "C1"
            continue
        if in_c1 and line.startswith("**当前状态**："):
            tokens = ["0.9", MARKER, *flagged, *(f"{hit}/{total}" for hit, total in totals)]
            missing = [token for token in tokens if token not in line]
            if missing:
                fail_inconsistent(f"CHARTER C1 当前状态行缺少要素: {missing}")
            return line
    fail_inconsistent("CHARTER.md 未找到 C1 块的当前状态行")


def main():
    argparse.ArgumentParser(
        prog="check_unusable_at_small_scale.py",
        description="维护期检查：unusable_at_small_scale 标记集合 = 主测试集与留出集按 C1 阈值 0.9/口径甲判定的低于阈值条目集合并集（任一口径甲测试集低于阈值即标记，adr/0041-c1-holdout-union-marking.md，批次 0242），且 CHARTER C1 当前状态一致（只读，非门禁、不进 pins）。",
    ).parse_args()

    print(f"阈值: {THRESHOLD}")
    print(f"主口径: {MAIN_TRACK}（每查询取 top-3 候选，条目级召回，命中 = expected in matched）")
    print("并集规则: 任一口径甲测试集低于阈值即标记（adr/0041-c1-holdout-union-marking.md，批次 0242）")
    union_flagged = set()
    totals = []
    for label, testset_path in TESTSETS:
        per_entry, track_hit, track_total, flagged = compute_flagged(label, testset_path)
        totals.append((track_hit, track_total))
        union_flagged |= set(flagged)
        print(f"[{label}] {testset_path.relative_to(ROOT)}")
        print(f"{MAIN_TRACK} 档合计: {track_hit}/{track_total} = {track_hit / track_total:.4f}")
        print("逐条目命中（仅计入判定分母的条目）:")
        for eid in sorted(per_entry):
            v = per_entry[eid]
            recall = v["hit"] / v["total"]
            verdict = "低于阈值" if recall < THRESHOLD else "不低于阈值"
            print(f"  {eid}: {v['hit']}/{v['total']} = {recall:.4f}（{verdict}）")
        print(f"低于阈值集合（{label}）: {flagged}")
    flagged = sorted(union_flagged)
    marked_onto, marked_methods = scan_marked()
    marked = marked_onto | marked_methods
    missing = sorted(set(flagged) - marked)
    extra = sorted(marked - set(flagged))

    print(f"并集 flagged（两测试集低于阈值集合并集）: {flagged}")
    print(f"marked（本体）: {sorted(marked_onto)}")
    print(f"marked（方法）: {sorted(marked_methods)}")
    print(f"missing（应标未标）: {missing}")
    print(f"extra（多标）: {extra}")
    if missing or extra:
        fail_inconsistent(f"标记集合与并集判定集合不一致: missing={missing} extra={extra}")
    charter_line = check_charter(flagged, totals)
    print(f"CHARTER C1 当前状态一致性: 一致（{charter_line[:60]}…）")
    print("通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())