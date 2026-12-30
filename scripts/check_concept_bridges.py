#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""概念桥接表维护期检查器（T-254，批次 0245，ADR-0042）。

非门禁：不接入 .githooks、不进 checker-pins.json。只读、纯标准库、确定性、无网络。
检查 knowledge/concept-bridges.jsonl 的 schema/排序/唯一性/来源白名单/证据回指/
表 sha256 冻结锁/语义源锁（anchored-entries.jsonl 的 term+definition+label_zh 与
registry-skeleton.md 方法块六字段）。批次 0333（ADR-0060）：方法条目 8→22 后按原算法
重冻语义源锁一次；表锁/桥接表/逻辑不变。
退出码：0 = 通过；1 = 检查失败；2 = 解析/用法错误。
"""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 冻结锁（ADR-0042，批次 0245）：表文件 sha256 与语义源锁哈希。
TABLE_SHA256 = "16425ffc64d085479ad8a0dfacef9df4e28ed8d60bd7f86672b4c0050542b32d"
SOURCE_LOCK_SHA256 = "48210c952ae1cc4507b12565c2039d75cae239482c9fe77e95a645a4f782e3ec"

FIELDS = ("surface", "concept", "entry_id", "source", "evidence", "lang", "note")
SOURCES = ("derived:def-phrase", "derived:variant", "derived:term-split",
           "derived:label-zh", "manual:curated-alias")
MANUAL_MAX = 30
SURFACE_MIN, SURFACE_MAX = 2, 20
LOCK_METHOD_FIELDS = ("method_name", "when_to_use", "steps", "inputs", "outputs")
FRAGMENT_RE = re.compile(r"「([^」]+)」")


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text.casefold()


def parse_methods(text):
    methods = []
    cur_id, cur_lines = None, []

    def flush():
        if cur_id is None:
            return
        fields = {}
        for ln in cur_lines:
            if not ln.startswith("|"):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) < 2 or not re.fullmatch(r"`[a-z_]+`", cells[0]):
                continue
            v = cells[1]
            if v.startswith("`") and v.endswith("`") and v.count("`") == 2:
                v = v[1:-1]
            fields[cells[0][1:-1]] = v
        methods.append({"entry_id": cur_id, "fields": fields})

    for ln in text.splitlines():
        m = re.match(r"^####\s+(M-[A-Z]+-\d+)\b", ln)
        if m:
            flush()
            cur_id, cur_lines = m.group(1), [ln]
        elif cur_id is not None:
            if ln.startswith("#"):
                flush()
                cur_id, cur_lines = None, []
            else:
                cur_lines.append(ln)
    flush()
    return methods


def source_lock(ontology, methods):
    parts = []
    for obj in ontology:
        parts.append("\x1f".join([obj["term"], obj.get("definition", ""),
                                  obj.get("label_zh", "")]))
    for me in methods:
        f = me["fields"]
        parts.append("\x1f".join([me["entry_id"]] +
                                 [f.get(k, "") for k in LOCK_METHOD_FIELDS]))
    return hashlib.sha256("\x1e".join(parts).encode("utf-8")).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="check_concept_bridges.py",
        description="概念桥接表维护期检查（非门禁、只读；ADR-0042 冻结锁）。",
    )
    parser.add_argument("--root", metavar="DIR", default=str(ROOT),
                        help="仓库根目录（默认脚本所在仓库；负例自测用 /tmp 复制品）")
    args = parser.parse_args(argv)
    root = Path(args.root)

    table_path = root / "knowledge/concept-bridges.jsonl"
    onto_path = root / "knowledge/anchored-entries.jsonl"
    reg_path = root / "knowledge/methods/registry-skeleton.md"
    gloss_path = root / "GLOSSARY.md"
    try:
        table_bytes = table_path.read_bytes()
        onto_text = onto_path.read_text(encoding="utf-8")
        reg_text = reg_path.read_text(encoding="utf-8")
        gloss_text = gloss_path.read_text(encoding="utf-8")
        ontology = [json.loads(l) for l in onto_text.splitlines() if l.strip()]
        rows = [json.loads(l) for l in table_bytes.decode("utf-8").splitlines() if l.strip()]
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"解析失败: {exc}", file=sys.stderr)
        return 2
    methods = parse_methods(reg_text)
    valid_ids = {o["term"] for o in ontology} | {m["entry_id"] for m in methods}
    texts = {"anchored-entries.jsonl": onto_text, "registry-skeleton.md": reg_text,
             "GLOSSARY.md": gloss_text}
    norm_texts = {k: normalize(v) for k, v in texts.items()}

    errors = []

    def err(msg):
        errors.append(msg)

    # 表 sha256 冻结锁
    actual_sha = hashlib.sha256(table_bytes).hexdigest()
    if actual_sha != TABLE_SHA256:
        err(f"表 sha256 与冻结常量不一致: {actual_sha}")
    # 语义源锁
    actual_lock = source_lock(ontology, methods)
    if actual_lock != SOURCE_LOCK_SHA256:
        err(f"语义源锁与冻结常量不一致: {actual_lock}")

    label_zh_by_term = {o["term"]: o["label_zh"] for o in ontology if o.get("label_zh")}
    label_rows = {}
    seen_pairs = set()
    by_surface = {}
    manual_count = 0
    prev_key = None
    for i, r in enumerate(rows, 1):
        if not isinstance(r, dict):
            err(f"第 {i} 行不是 JSON 对象")
            continue
        if "query_id" in r:
            err(f"第 {i} 行含禁止字段 query_id")
        if set(r) != set(FIELDS):
            err(f"第 {i} 行字段集不是恰 7 字段: {sorted(r)}")
            continue
        if not all(isinstance(r[k], str) for k in FIELDS):
            err(f"第 {i} 行存在非字符串字段")
            continue
        if r["lang"] != "zh":
            err(f"第 {i} 行 lang 非 zh: {r['lang']!r}")
        s = r["surface"]
        if not (SURFACE_MIN <= len(s) <= SURFACE_MAX):
            err(f"第 {i} 行 surface 长度越界（{SURFACE_MIN}–{SURFACE_MAX}）: {s!r}")
        if s != normalize(s):
            err(f"第 {i} 行 surface 未按归一化形态存储: {s!r}")
        if r["source"] not in SOURCES:
            err(f"第 {i} 行 source 不在白名单: {r['source']!r}")
        if r["entry_id"] not in valid_ids:
            err(f"第 {i} 行 entry_id 不属 24 检索条目: {r['entry_id']!r}")
        if not r["evidence"].strip():
            err(f"第 {i} 行 evidence 为空")
        pair = (s, r["entry_id"])
        if pair in seen_pairs:
            err(f"第 {i} 行 (surface,entry_id) 重复: {pair}")
        seen_pairs.add(pair)
        by_surface.setdefault(s, set()).add(r["entry_id"])
        key = (r["entry_id"], s, r["concept"])
        if prev_key is not None and key < prev_key:
            err(f"第 {i} 行未按 (entry_id,surface,concept) 升序: {key} < {prev_key}")
        prev_key = key
        if r["source"] == "manual:curated-alias":
            manual_count += 1
            if not r["note"].strip():
                err(f"第 {i} 行 manual 行 note 为空（须写依据）")
        # evidence 逐字回指：每个「片段」须能在证据所指源文件找到（原文或归一化子串）
        head = r["evidence"].split(" ", 1)[0]
        frags = FRAGMENT_RE.findall(r["evidence"])
        if head not in texts:
            err(f"第 {i} 行 evidence 未指明已知源文件: {head!r}")
        elif not frags:
            err(f"第 {i} 行 evidence 无「」逐字片段")
        else:
            for frag in frags:
                if frag not in texts[head] and normalize(frag) not in norm_texts[head]:
                    err(f"第 {i} 行 evidence 片段无法在 {head} 回指: 「{frag}」")
        if r["source"] == "derived:label-zh":
            eid = r["entry_id"]
            if eid not in label_zh_by_term:
                err(f"第 {i} 行 label-zh 行对应条目未注册 label_zh: {eid}")
            else:
                if s != normalize(label_zh_by_term[eid]):
                    err(f"第 {i} 行 label-zh surface 与注册值不一致: {s!r}")
                if r["concept"] != eid:
                    err(f"第 {i} 行 label-zh concept 应为条目 term: {r['concept']!r}")
                label_rows.setdefault(eid, 0)
                label_rows[eid] += 1

    if manual_count > MANUAL_MAX:
        err(f"manual:curated-alias 行数超限: {manual_count} > {MANUAL_MAX}")
    for s, eids in sorted(by_surface.items()):
        if len(eids) > 1:
            err(f"跨条目同 surface 冲突（v1 须剔除）: {s!r} -> {sorted(eids)}")
    for term in sorted(label_zh_by_term):
        if label_rows.get(term, 0) != 1:
            err(f"label_zh 一一对应破坏: {term} 的 label-zh 行数 = {label_rows.get(term, 0)}")
    for term in sorted(set(label_rows) - set(label_zh_by_term)):
        err(f"label-zh 行对应未注册条目: {term}")

    if errors:
        print(f"check_concept_bridges: FAIL（{len(errors)} 项）")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"check_concept_bridges: PASS（{len(rows)} 行；表 sha256 与语义源锁一致；"
          f"manual {manual_count} 行；冲突 0）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
