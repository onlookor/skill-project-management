#!/usr/bin/env python3
"""核对 SOURCE_LEDGER.md 的编译落点。

检查每个 active 来源条目是否声明了 `compilation_landing`，以及落点是否真实存在：
  rule:<规则号>       -> GRAMMAR.md 的规则标题
  knowledge:<术语>    -> knowledge/anchored-entries.jsonl 的 term
  method:<方法号>     -> knowledge/methods/registry-skeleton.md 的 method_id
  check:<check_id>    -> validation/CHECKLIST.md 或 spec/methods/deterministic-checker.md
  pending:<TODO 编号> -> 记为待落点（警告，不构成错误）

另按 adr/0037（accepted）校验 `review` 复审记录（R1–R8）：
  R1 verdict 闭集 {satisfied, still_pending, withdrawn}（错误）
  R2 signer_role 只允许 人类责任方（错误）
  R3 date 为可解析的 ISO 8601 YYYY-MM-DD（错误）
  R4 still_pending 的 note 非空且含「解锁条件」（错误）
  R5 satisfied 与 pending 落点矛盾（错误）
  R6 withdrawn 与条目 status 不一致（警告）
  R7 pending 落点且无 review：下一发布点前须复审签署（警告）
  R8 非 pending 条目缺 review：静默

退出码：0 通过（可有警告）；1 存在错误；2 无法解析登记表。
"""

import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "SOURCE_LEDGER.md"
GRAMMAR = ROOT / "GRAMMAR.md"
JSONL = ROOT / "knowledge" / "anchored-entries.jsonl"
METHODS = ROOT / "knowledge" / "methods" / "registry-skeleton.md"
CHECK_SOURCES = [
    ROOT / "validation" / "CHECKLIST.md",
    ROOT / "spec" / "methods" / "deterministic-checker.md",
]

LANDING_RE = re.compile(r"(rule|knowledge|method|check|pending):([A-Za-z0-9_.-]+)")


def fail_parse(message):
    print(f"[无法解析] {message}")
    sys.exit(2)


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def parse_entries(text):
    if "### 条目表" not in text:
        fail_parse("未找到“### 条目表”小节")
    body = text.split("### 条目表", 1)[1]
    body = body.split("### 废止", 1)[0]
    entries = []
    for block in re.split(r"^#### ", body, flags=re.M)[1:]:
        lines = block.splitlines()
        ident = lines[0].strip()
        fields = {}
        for line in lines:
            match = re.match(r"\|\s*`?([A-Za-z_]+)`?\s*\|\s*(.*?)\s*\|\s*$", line)
            if match:
                fields[match.group(1)] = match.group(2)
        entries.append({"id": ident, "fields": fields})
    if not entries:
        fail_parse("条目表为空")
    return entries


REVIEW_VERDICTS = {"satisfied", "still_pending", "withdrawn"}


def parse_review(raw):
    """解析伪字典形态的 review 单元格：{date: …, verdict: …, signer_role: …, note: …}。"""
    values = {}
    for key in ("date", "verdict", "signer_role"):
        match = re.search(rf"\b{key}:\s*([^,}}]*)", raw)
        values[key] = match.group(1).strip().strip("`") if match else ""
    match = re.search(r"\bnote:\s*(.*)$", raw, re.S)
    note = match.group(1).strip() if match else ""
    if note.endswith("}"):
        note = note[:-1].strip()
    values["note"] = note.strip("`")
    return values


def review_findings(entry):
    """R1–R8：返回 (errors, warnings)，消息带规则编号。R8 静默。"""
    errors, warnings = [], []
    ident = entry["id"]
    fields = entry["fields"]
    landing = fields.get("compilation_landing", "")
    has_pending = any(kind == "pending" for kind, _ in LANDING_RE.findall(landing))
    raw_review = fields.get("review", "")
    if not raw_review:
        if has_pending:
            warnings.append(f"{ident}：R7 落点含 pending 但无 review 记录，该 pending 在下一发布点前须复审签署")
        return errors, warnings
    review = parse_review(raw_review)
    verdict = review["verdict"]
    if verdict not in REVIEW_VERDICTS:
        errors.append(f"{ident}：R1 review.verdict「{verdict}」不在闭集 satisfied/still_pending/withdrawn")
    if review["signer_role"] != "人类责任方":
        errors.append(f"{ident}：R2 review.signer_role「{review['signer_role']}」不是唯一合法值 人类责任方")
    date = review["date"]
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            raise ValueError(date)
        datetime.date.fromisoformat(date)
    except ValueError:
        errors.append(f"{ident}：R3 review.date「{date}」不是可解析的 ISO 8601 YYYY-MM-DD")
    if verdict == "still_pending" and ("解锁条件" not in review["note"] or not review["note"]):
        errors.append(f"{ident}：R4 still_pending 的 note 为空或不含「解锁条件」")
    if verdict == "satisfied" and has_pending:
        errors.append(f"{ident}：R5 verdict 为 satisfied 但 compilation_landing 仍含 pending 落点")
    if verdict == "withdrawn" and "withdrawn" not in fields.get("status", ""):
        warnings.append(f"{ident}：R6 verdict 为 withdrawn 但条目 status 不是 withdrawn")
    return errors, warnings


def load_terms():
    terms = set()
    for line in read(JSONL).splitlines():
        if not line.strip():
            continue
        try:
            terms.add(json.loads(line)["term"])
        except (json.JSONDecodeError, KeyError):
            fail_parse("anchored-entries.jsonl 无法解析")
    return terms


def target_exists(kind, value, grammar, terms, methods, checks):
    if kind == "rule":
        return re.search(r"^\*\*" + re.escape(value) + r"（", grammar, re.M) is not None
    if kind == "knowledge":
        return value in terms
    if kind == "method":
        return value in methods
    if kind == "check":
        return any(value in text for text in checks)
    if kind == "pending":
        return bool(re.fullmatch(r"T-\d+", value))
    return False


def main():
    text = read(LEDGER)
    if not text:
        fail_parse("SOURCE_LEDGER.md 不存在或为空")
    entries = parse_entries(text)

    grammar = read(GRAMMAR)
    terms = load_terms()
    methods_text = read(METHODS)
    methods = set(re.findall(r"`(M-[A-Z]+-\d+)`", methods_text))
    checks = [read(path) for path in CHECK_SOURCES]

    errors = []
    warnings = []
    active_count = 0

    for entry in entries:
        ident = entry["id"]
        fields = entry["fields"]
        review_errors, review_warnings = review_findings(entry)
        errors.extend(review_errors)
        warnings.extend(review_warnings)
        status = fields.get("status", "")
        if not status.startswith("`active`") and "active" not in status:
            continue
        active_count += 1
        landing = fields.get("compilation_landing", "")
        if not landing:
            errors.append(f"{ident}：active 条目缺少 compilation_landing")
            continue
        tokens = LANDING_RE.findall(landing)
        if not tokens:
            errors.append(f"{ident}：compilation_landing 中没有可识别的落点记号")
            continue
        for kind, value in tokens:
            if kind == "pending":
                if not target_exists(kind, value, grammar, terms, methods, checks):
                    errors.append(f"{ident}：pending 记号 {value} 不是 TODO 编号")
                else:
                    warnings.append(f"{ident}：落点待定（{value}），正文取得前不得被 grounding_ref 引用")
            elif not target_exists(kind, value, grammar, terms, methods, checks):
                errors.append(f"{ident}：落点 {kind}:{value} 不存在")

    for message in warnings:
        print(f"[警告] {message}")
    for message in errors:
        print(f"[错误] {message}")
    print(
        f"编译落点核对：{len(entries)} 个条目，{active_count} 个 active，"
        f"{len(errors)} 个错误，{len(warnings)} 个警告"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
