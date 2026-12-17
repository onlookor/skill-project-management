#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C1 检索通道（T-040，批次 0218；分档报告 T-245，批次 0219；降级匹配 T-252，批次 0236）。

只读两个数据源，不读取其他任何数据：
  knowledge/methods/registry-skeleton.md  方法条目（8 条）
  knowledge/anchored-entries.jsonl        本体条目（16 行）

纯标准库、确定性、无外部索引、不调用模型；精确/子串均无命中时使用确定性词面重叠（字符二元组覆盖率）降级匹配取前 3 候选（非语义模型匹配）。
测试集三档：exact（链路可用性）/ derived（归一化健壮性，自证类）/ paraphrase（C1 主口径）。
impasse 行（status="impasse"）计入报告、不计入分母。
退出码：0 = 运行成功（召回率不作门禁）；2 = 数据错误或用法错误。
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METHODS_PATH = ROOT / "knowledge" / "methods" / "registry-skeleton.md"
ONTOLOGY_PATH = ROOT / "knowledge" / "anchored-entries.jsonl"
BRIDGES_PATH = ROOT / "knowledge" / "concept-bridges.jsonl"

KEYS = ("term", "method_name", "scenario")
KEY_FIELD = {"term": "term", "method_name": "method_name", "scenario": "when_to_use"}
TRACKS = ("exact", "derived", "paraphrase")
MAIN_TRACK = "paraphrase"
RANK_RULE_SUBSTR = "子串匹配；按 entry_id 升序"
RANK_RULE_EXACT_FIRST = "精确优先，其次子串；组内按 entry_id 升序"
FALLBACK_TOP_K = 3
RANK_RULE_FALLBACK = "无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）"
# 桥接模式（T-254，批次 0245，ADR-0042 冻结；默认关闭，--concept-bridges 开启）
EXACT_WEIGHT = 100
SUBSTR_WEIGHT = 60
BRIDGE_WEIGHT = 40
BRIDGE_TOP_K = 3
RANK_RULE_BRIDGE = ("桥接模式：精确100/子串60/桥接40 加和降序，同分按 entry_id 升序取前 3；"
                    "无命中时沿用词面重叠降级")
REPORT_NOTE = ("本数值仅为 C1 召回率的实测候选值；C1 主口径 = paraphrase 档；"
               "阈值由 T-050 的 ADR 裁定，本通道不宣称 C1 达标。")


class DataError(Exception):
    pass


def normalize(text):
    """NFKC → 去首尾空白 → 连续空白折叠 → 大小写折叠（中文不受影响）。"""
    text = unicodedata.normalize("NFKC", text)
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text.casefold()


def _strip_cell_backticks(value):
    if value.startswith("`") and value.endswith("`") and value.count("`") == 2:
        return value[1:-1]
    return value


def _parse_method_section(header_id, lines):
    fields = {}
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if not re.fullmatch(r"`[a-z_]+`", cells[0]):
            continue
        fields[cells[0][1:-1]] = _strip_cell_backticks(cells[1])
    for required in ("method_id", "method_name", "when_to_use"):
        if not fields.get(required):
            raise DataError(f"方法节 {header_id} 缺少字段 {required}")
    if fields["method_id"] != header_id:
        raise DataError(f"方法节标题 {header_id} 与 method_id {fields['method_id']} 不一致")
    return {
        "entry_id": fields["method_id"],
        "fields": fields,
        "text": "\n".join(lines),
    }


def load_methods(path):
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DataError(f"无法读取方法数据源 {path}: {exc}")
    entries = []
    current_id = None
    current_lines = []
    for line in text.splitlines():
        m = re.match(r"^####\s+(M-[A-Z]+-\d+)\b", line)
        if m:
            if current_id is not None:
                entries.append(_parse_method_section(current_id, current_lines))
            current_id, current_lines = m.group(1), [line]
        elif current_id is not None:
            if line.startswith("#"):
                entries.append(_parse_method_section(current_id, current_lines))
                current_id, current_lines = None, []
            else:
                current_lines.append(line)
    if current_id is not None:
        entries.append(_parse_method_section(current_id, current_lines))
    if not entries:
        raise DataError(f"方法数据源 {path} 未解析到任何方法条目")
    return entries


def load_ontology(path):
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取本体数据源 {path}: {exc}")
    entries = []
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"本体数据源 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        term = obj.get("term")
        if not isinstance(term, str) or not term.strip():
            raise DataError(f"本体数据源 {path} 第 {lineno} 行缺少 term 字段")
        entries.append({
            "entry_id": term,
            "fields": {"term": term, "definition": obj.get("definition", "")},
            "text": raw,
        })
    if not entries:
        raise DataError(f"本体数据源 {path} 未解析到任何本体条目")
    return entries


def check_unique(entries, source):
    seen = set()
    for e in entries:
        if e["entry_id"] in seen:
            raise DataError(f"{source} 存在重复 entry_id: {e['entry_id']}")
        seen.add(e["entry_id"])


def _bigrams(text):
    """归一化后去空白/标点/符号/下划线，取相邻字符二元组集合（空→空集，单字→{s}）。"""
    s = re.sub(r"[\W_]+", "", normalize(text))
    if not s:
        return set()
    if len(s) == 1:
        return {s}
    return {s[i:i + 2] for i in range(len(s) - 1)}


def _fallback_text_bigrams(key, entry):
    """条目文本二元组集合：逐字段取二元组后求并集，避免跨字段拼接产生伪二元组。"""
    if key == "term":
        names = ("term", "definition")
    else:
        names = ("method_name", "when_to_use", "steps")
    bigrams = set()
    for name in names:
        bigrams |= _bigrams(entry["fields"].get(name, ""))
    return bigrams


def _fallback_search(key, value, entries):
    """确定性词面重叠降级：覆盖率 |Q∩T|/|Q|（同查询等价交集数降序），同分 entry_id 升序取前 3。"""
    q = _bigrams(value)
    if not q:
        return [], RANK_RULE_FALLBACK
    scored = []
    for e in entries:
        overlap = len(q & _fallback_text_bigrams(key, e))
        if overlap > 0:
            scored.append((-overlap, e["entry_id"]))
    scored.sort()
    return [eid for _, eid in scored[:FALLBACK_TOP_K]], RANK_RULE_FALLBACK


def search(key, value, methods, ontology):
    v = normalize(value)
    if not v:
        raise DataError(f"查询值为空（归一化后）: key={key}")
    if key == "term":
        entries = ontology
    else:
        entries = methods
    field = KEY_FIELD[key]
    exact, substr = [], []
    for e in entries:
        f = normalize(e["fields"][field])
        if f == v:
            exact.append(e["entry_id"])
        elif v in f:
            substr.append(e["entry_id"])
    if not exact and not substr:
        return _fallback_search(key, value, entries)
    if key == "scenario":
        return sorted(exact + substr), RANK_RULE_SUBSTR
    return sorted(exact) + sorted(substr), RANK_RULE_EXACT_FIRST


def load_bridges(path):
    """加载冻结桥接表（仅桥接模式调用；默认模式不读取该文件）。"""
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取桥接表 {path}: {exc}")
    rows = []
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"桥接表 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        for field in ("surface", "entry_id", "source", "evidence"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise DataError(f"桥接表第 {lineno} 行缺少非空字段 {field}")
        rows.append(row)
    if not rows:
        raise DataError(f"桥接表 {path} 为空")
    return rows


def bridge_hit_surfaces(v, bridges):
    """最长表面匹配（ADR-0042 冻结）：取归一化查询中全部 surface 出现区间，
    按（长度降序, 起点升序, surface 升序）扫描；被更长已保留区间严格包含的区间丢弃，
    同长并列与部分重叠均保留。返回命中 surface 集合。"""
    spans = []
    for row in bridges:
        s = row["surface"]
        start = v.find(s)
        while start != -1:
            spans.append((start, start + len(s), s))
            start = v.find(s, start + 1)
    spans.sort(key=lambda x: (-(x[1] - x[0]), x[0], x[2]))
    kept = []
    for a, b, s in spans:
        if any(ka <= a and b <= kb and (kb - ka) > (b - a) for ka, kb, _ in kept):
            continue
        kept.append((a, b, s))
    return {s for _, _, s in kept}


def search_bridged(key, value, methods, ontology, bridges):
    """桥接模式检索：精确 100 / 子串 60 / 桥接 40（每条目计一次）加和，
    降序、同分按 entry_id 升序取前 3；无任何命中时沿用现有词面重叠降级。
    返回 (matched, rank_rule, trace)；trace 为命中桥接行（可解释输出）。"""
    v = normalize(value)
    if not v:
        raise DataError(f"查询值为空（归一化后）: key={key}")
    entries = ontology if key == "term" else methods
    field = KEY_FIELD[key]
    scores = {}
    for e in entries:
        f = normalize(e["fields"][field])
        if f == v:
            scores[e["entry_id"]] = EXACT_WEIGHT
        elif v in f:
            scores[e["entry_id"]] = SUBSTR_WEIGHT
    hit_surfaces = bridge_hit_surfaces(v, bridges)
    trace = []
    bridged_entries = set()
    for row in sorted(bridges, key=lambda r: (r["surface"], r["entry_id"])):
        if row["surface"] in hit_surfaces:
            trace.append({"surface": row["surface"], "entry_id": row["entry_id"],
                          "source": row["source"], "evidence": row["evidence"]})
            if row["entry_id"] not in bridged_entries:
                bridged_entries.add(row["entry_id"])
                scores[row["entry_id"]] = scores.get(row["entry_id"], 0) + BRIDGE_WEIGHT
    if not scores:
        matched, rank_rule = _fallback_search(key, value, entries)
        return matched, rank_rule, []
    ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
    return ranked[:BRIDGE_TOP_K], RANK_RULE_BRIDGE, trace


def load_testset(path):
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取测试集 {path}: {exc}")
    rows = []
    seen_ids = set()
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"测试集 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        if row.get("status") == "impasse":
            for field in ("query_id", "reason"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise DataError(f"测试集第 {lineno} 行 impasse 缺少非空字段 {field}")
        else:
            for field in ("query_id", "key", "value", "expected", "derivation", "track"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise DataError(f"测试集第 {lineno} 行缺少非空字段 {field}")
            if row["key"] not in KEYS:
                raise DataError(f"测试集第 {lineno} 行键名非法: {row['key']}（仅限 term/method_name/scenario）")
            if row["track"] not in TRACKS:
                raise DataError(f"测试集第 {lineno} 行 track 非法: {row['track']}（仅限 exact/derived/paraphrase）")
        if row["query_id"] in seen_ids:
            raise DataError(f"测试集 query_id 重复: {row['query_id']}")
        seen_ids.add(row["query_id"])
        rows.append(row)
    if not rows:
        raise DataError(f"测试集 {path} 为空")
    return rows


def classify_failure(row, methods_by_id, ontology_by_id):
    entry = methods_by_id.get(row["expected"]) or ontology_by_id.get(row["expected"])
    raw_field = entry["fields"][KEY_FIELD[row["key"]]]
    v = normalize(row["value"])
    if row["value"] in raw_field and v not in normalize(raw_field):
        return "归一化问题"
    if v in normalize(entry["text"]) and v not in normalize(raw_field):
        return "匹配语义"
    if v not in normalize(entry["text"]):
        return "条目文本不含该表述"
    return "其他"


def build_report(rows, results, methods, ontology):
    methods_by_id = {e["entry_id"]: e for e in methods}
    ontology_by_id = {e["entry_id"]: e for e in ontology}
    known_ids = set(methods_by_id) | set(ontology_by_id)
    per_key = {k: {"total": 0, "hit": 0} for k in KEYS}
    per_track = {t: {"total": 0, "hit": 0} for t in TRACKS}
    per_entry = {eid: {"total": 0, "hit": 0} for eid in
                 [e["entry_id"] for e in methods] + [e["entry_id"] for e in ontology]}
    failures = []
    impasse = []
    total = hit = 0
    scored = [row for row in rows if row.get("status") != "impasse"]
    for row in rows:
        if row.get("status") == "impasse":
            impasse.append({"query_id": row["query_id"], "reason": row["reason"]})
    for row, res in zip(scored, results):
        if row["expected"] not in known_ids:
            raise DataError(f"测试集 {row['query_id']} 的 expected 不是已知 entry_id: {row['expected']}")
        is_hit = row["expected"] in res["matched"]
        total += 1
        hit += int(is_hit)
        per_key[row["key"]]["total"] += 1
        per_key[row["key"]]["hit"] += int(is_hit)
        per_track[row["track"]]["total"] += 1
        per_track[row["track"]]["hit"] += int(is_hit)
        per_entry[row["expected"]]["total"] += 1
        per_entry[row["expected"]]["hit"] += int(is_hit)
        if not is_hit:
            failures.append({
                "query_id": row["query_id"],
                "track": row["track"],
                "value": row["value"],
                "expected": row["expected"],
                "matched": res["matched"],
                "reason": classify_failure(row, methods_by_id, ontology_by_id),
            })
    main = per_track[MAIN_TRACK]
    return {
        "note": REPORT_NOTE,
        "main_track": MAIN_TRACK,
        "main_track_status": ("main_track_unavailable" if main["total"] == 0
                              else main["hit"] / main["total"]),
        "per_track": {
            t: {"total": v["total"], "hit": v["hit"],
                "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for t, v in per_track.items()
        },
        "impasse_count": len(impasse),
        "impasse": impasse,
        "total_queries": total,
        "hit_queries": hit,
        "recall": (hit / total) if total else None,
        "per_key": {
            k: {"total": v["total"], "hit": v["hit"],
                "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for k, v in per_key.items()
        },
        "per_entry": [
            {"entry_id": eid, "total": v["total"], "hit": v["hit"],
             "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for eid, v in per_entry.items()
        ],
        "failures": failures,
    }


def format_recall(hit, total):
    return f"{hit}/{total} = {hit / total:.4f}" if total else f"{hit}/{total} = N/A"


def print_report_human(report):
    print("召回率汇总（分档）")
    print(f"  C1 主口径 = {report['main_track']}")
    print("  分档召回率:")
    for t in TRACKS:
        v = report["per_track"][t]
        label = f"    {t}: {format_recall(v['hit'], v['total'])}"
        if t == report["main_track"]:
            label += "（C1 主口径）"
        print(label)
    if report["impasse_count"]:
        print(f"  impasse: {report['impasse_count']} 条（计入报告，不计入分母）")
        for item in report["impasse"]:
            print(f"    {item['query_id']}: {item['reason']}")
    if report["main_track_status"] == "main_track_unavailable":
        print("  主口径: main_track_unavailable（paraphrase 档无有效查询）")
    print(f"  总口径（三档合计，不作 C1 结论）: "
          f"{format_recall(report['hit_queries'], report['total_queries'])}")
    print("  三分键:")
    for k in KEYS:
        v = report["per_key"][k]
        print(f"    {k}: {format_recall(v['hit'], v['total'])}")
    print("  逐条目命中表:")
    for item in report["per_entry"]:
        print(f"    {item['entry_id']}: {format_recall(item['hit'], item['total'])}")
    if report["failures"]:
        print(f"  失败清单（{len(report['failures'])} 条）:")
        for f in report["failures"]:
            print(f"    {f['query_id']} [{f['track']}] value={f['value']!r} expected={f['expected']} "
                  f"matched={f['matched']} 原因={f['reason']}")
    else:
        print("  失败清单: 无")
    print(f"  声明: {report['note']}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="retrieve_knowledge.py",
        description="C1 检索通道：按 term / method_name / scenario 三键检索方法条目与本体条目（只读、确定性、纯标准库）。",
        epilog=(
            "查询键（与 CHARTER.md C1 逐字对应）:\n"
            "  term         对本体条目（anchored-entries.jsonl）的 term 字段\n"
            "  method_name  对方法条目（registry-skeleton.md）的 method_name 字段\n"
            "  scenario     对方法条目的 when_to_use 字段（适用场景）\n"
            "\n"
            "匹配语义:\n"
            "  归一化: Unicode NFKC → 去首尾空白 → 连续空白折叠 → 大小写折叠（中文不受影响）\n"
            "  term / method_name: 先精确匹配，再子串匹配；两类都命中时精确优先排序，组内按 entry_id 升序\n"
            "  scenario: 子串匹配（查询词出现在 when_to_use 内即命中），按 entry_id 升序\n"
            "  降级匹配: 精确与子串均无命中时，按字段集（term: term/definition；method_name/scenario: method_name/when_to_use/steps）\n"
            "    的字符二元组覆盖率降序取前 3 候选，同分按 entry_id 升序；rank_rule 记为「无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）」\n"
            "\n"
            "输出: 每查询一行 {query_id, key, value, matched, rank_rule}；--json 供机读（JSON 行），默认人读。\n"
            "  --report 与 --json 联用时输出单个 JSON 对象 {results, report}。\n"
            "测试集三档（track 键）: exact = 链路可用性；derived = 归一化健壮性（自证类）；paraphrase = C1 主口径。\n"
            "  impasse 行（status=\"impasse\"）计入报告、不计入分母；paraphrase 全为 impasse 时输出 main_track_unavailable。\n"
            "召回率 = 命中查询数（expected ∈ matched）/ 有效查询数；总口径为三档合计，不作 C1 结论。\n"
            "召回率不作门禁，运行成功 rc=0，数据/用法错误 rc=2。\n"
            "数据源仅限 knowledge/methods/registry-skeleton.md 与 knowledge/anchored-entries.jsonl，不引外部索引、不调用模型；降级匹配为确定性字符二元组词面重叠（非语义模型匹配）。\n"
            "\n"
            "桥接模式（--concept-bridges，默认关闭；T-254，ADR-0042 冻结）:\n"
            "  开启后额外读取冻结桥接表 knowledge/concept-bridges.jsonl（中文表面 → 条目映射，含证据回指）。\n"
            "  匹配: 归一化查询含桥接 surface 即命中；最长表面匹配（被更长命中区间严格包含的短区间丢弃，同长并列保留）。\n"
            "  计分: 精确 100 / 子串 60 / 桥接 40（每条目计一次）加和降序，同分按 entry_id 升序取前 3；无命中时沿用词面重叠降级。\n"
            "  输出: 每结果附 bridges 追溯行（surface/entry_id/source/evidence）；默认模式行为与输出不变。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--query", action="append", default=[], metavar="KEY=VALUE",
                        help="单查询，可重复（如 --query term=Project）；query_id 自动编号 ADHOC-NNN")
    parser.add_argument("--testset", metavar="PATH", help="批量测试集（JSONL，含 expected/derivation/track；允许 impasse 行）")
    parser.add_argument("--report", action="store_true", help="输出分档召回率汇总（需与 --testset 联用；C1 主口径 = paraphrase）")
    parser.add_argument("--json", action="store_true", help="机读输出（JSON 行；与 --report 联用时为单个 JSON 对象）")
    parser.add_argument("--concept-bridges", action="store_true",
                        help="开启概念桥接模式（默认关闭；读取冻结桥接表，计分与追溯见 epilog；ADR-0042）")
    args = parser.parse_args(argv)

    if not args.query and not args.testset:
        parser.error("需要 --query 或 --testset 之一")
    if args.report and not args.testset:
        parser.error("--report 需与 --testset 联用")

    try:
        methods = load_methods(METHODS_PATH)
        ontology = load_ontology(ONTOLOGY_PATH)
        check_unique(methods, "方法数据源")
        check_unique(ontology, "本体数据源")
        bridges = load_bridges(BRIDGES_PATH) if args.concept_bridges else None

        if args.testset:
            rows = load_testset(Path(args.testset))
        else:
            rows = []
            for i, item in enumerate(args.query, 1):
                if "=" not in item:
                    raise DataError(f"--query 需要 KEY=VALUE 形态: {item!r}")
                key, value = item.split("=", 1)
                if key not in KEYS:
                    raise DataError(f"键名非法: {key!r}（仅限 term/method_name/scenario）")
                rows.append({"query_id": f"ADHOC-{i:03d}", "key": key, "value": value})

        results = []
        for row in rows:
            if row.get("status") == "impasse":
                continue
            if bridges is None:
                matched, rank_rule = search(row["key"], row["value"], methods, ontology)
                res = {
                    "query_id": row["query_id"],
                    "key": row["key"],
                    "value": row["value"],
                    "matched": matched,
                    "rank_rule": rank_rule,
                }
            else:
                matched, rank_rule, trace = search_bridged(
                    row["key"], row["value"], methods, ontology, bridges)
                res = {
                    "query_id": row["query_id"],
                    "key": row["key"],
                    "value": row["value"],
                    "matched": matched,
                    "rank_rule": rank_rule,
                    "bridges": trace,
                }
            results.append(res)

        report = build_report(rows, results, methods, ontology) if args.report else None
    except DataError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2

    if args.json:
        if report is not None:
            print(json.dumps({"results": results, "report": report}, ensure_ascii=False))
        else:
            for res in results:
                print(json.dumps(res, ensure_ascii=False))
    else:
        for res in results:
            matched = ", ".join(res["matched"]) if res["matched"] else "（无命中）"
            print(f"{res['query_id']} [{res['key']}] {res['value']!r} -> {matched} | {res['rank_rule']}")
            for b in res.get("bridges", []):
                print(f"  桥接: {b['surface']} -> {b['entry_id']}（{b['source']}；{b['evidence']}）")
        if report is not None:
            print_report_human(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
