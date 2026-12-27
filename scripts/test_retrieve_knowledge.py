#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批次 0301 回归测试：retrieve_knowledge.py classify_failure 缺字段修复（人类裁定 A）。

被测对象：scripts/retrieve_knowledge.py（批次 0301 第 468 行 1 行修复：
  entry["fields"][...] -> entry["fields"].get(..., "")）。
覆盖：
  T01 四组合未命中行调用 classify_failure 不抛异常且返回既有词表之一；
  T02 既有行为不变：scenario→方法（when_to_use 存在）手工用例固化基线期望
      （父版本 05259e9e 实测，见 fix0301-baseline-classify.txt）；
  T03 端到端：合成测试集跑 --report --json（默认、--c1-v2）→ rc=0、合法 JSON、
      failures[].reason 属既有词表、results 行数正确；
  T04 report 不改判定：--json 与 --report --json 的 results 逐项相等。

只读仓库；临时文件只写 tempfile 目录；不联网；不使用 knowledge/fresh-testset.jsonl。
用法：python3 scripts/test_retrieve_knowledge.py
退出码：0 = 全部通过；1 = 存在失败。
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RETRIEVE_SCRIPT = ROOT / "scripts" / "retrieve_knowledge.py"
REASON_VOCAB = ("归一化问题", "匹配语义", "条目文本不含该表述", "其他")

# 合成测试集：结构同四套六键（query_id/key/value/expected/derivation/track），
# query_id 用 SYN- 前缀，value 为中性合成文本，expected 为既有本体术语/既有方法编号。
SYNTHETIC_ROWS = (
    {
        "query_id": "SYN-001",
        "key": "scenario",
        "value": "合成场景查询甲龘靐齉爩",
        "expected": "Deliverable",
        "derivation": "批次 0301 回归测试合成行（scenario→本体，未命中）",
        "track": "paraphrase",
    },
    {
        "query_id": "SYN-002",
        "key": "scenario",
        "value": "合成场景查询乙龘靐齉爩",
        "expected": "M-EST-01",
        "derivation": "批次 0301 回归测试合成行（scenario→方法，未命中）",
        "track": "paraphrase",
    },
)

# 基线期望值：父版本 classify_failure 对 scenario→方法（when_to_use 存在）用例实测。
BASELINE_SCENARIO_METHOD_CASES = (
    ("scn_method_substr_in_raw", "不确定性", "M-EST-01", "其他"),
    ("scn_method_match_semantics", "风险值", "M-RISK-01", "匹配语义"),
    ("scn_method_not_in_text", "合成无关表述甲乙丙", "M-DEC-01", "条目文本不含该表述"),
    ("scn_method_exact_raw", "项目需要外部采购商品或服务时", "M-PROC-01", "其他"),
    ("scn_method_casefold", "pert", "M-EST-01", "匹配语义"),
)

# 最小同形 dict：覆盖「归一化问题」分支（组合字符被拆分，归一化后不再包含）。
MINIMAL_NORM_METHODS = {
    "M-SYN-01": {
        "entry_id": "M-SYN-01",
        "fields": {
            "method_id": "M-SYN-01",
            "method_name": "合成方法",
            "when_to_use": "cafe\u0301 场景",
            "steps": "合成步骤",
        },
        "text": "合成方法\ncafe\u0301 场景\n合成步骤",
    }
}


def load_retrieve_module():
    spec = importlib.util.spec_from_file_location(
        "retrieve_knowledge_under_test", RETRIEVE_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_retrieve(args):
    return subprocess.run(
        [sys.executable, str(RETRIEVE_SCRIPT)] + list(args),
        capture_output=True,
        text=True,
    )


def write_synthetic_testset(directory):
    path = Path(directory) / "synthetic-testset.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for row in SYNTHETIC_ROWS:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


def test_four_combinations(module):
    methods = module.load_methods(module.METHODS_PATH)
    ontology = module.load_ontology(module.ONTOLOGY_PATH)
    methods_by_id = {e["entry_id"]: e for e in methods}
    ontology_by_id = {e["entry_id"]: e for e in ontology}
    rows = (
        ("term→本体", {"query_id": "SYN-T01", "key": "term",
                       "value": "合成查询甲", "expected": "Deliverable"}),
        ("method_name→方法", {"query_id": "SYN-T02", "key": "method_name",
                              "value": "合成查询乙", "expected": "M-EST-01"}),
        ("scenario→方法", {"query_id": "SYN-T03", "key": "scenario",
                           "value": "合成查询丙", "expected": "M-DEC-01"}),
        ("scenario→本体", {"query_id": "SYN-T04", "key": "scenario",
                           "value": "合成查询丁", "expected": "Deliverable"}),
    )
    failures = []
    for label, row in rows:
        try:
            reason = module.classify_failure(row, methods_by_id, ontology_by_id)
        except Exception as exc:  # 修复前 scenario→本体 在此抛 KeyError
            failures.append(f"{label}: 抛异常 {type(exc).__name__}: {exc}")
            continue
        if reason not in REASON_VOCAB:
            failures.append(f"{label}: 返回非既有词表值 {reason!r}")
    return failures


def test_baseline_unchanged(module):
    failures = []
    methods = module.load_methods(module.METHODS_PATH)
    ontology = module.load_ontology(module.ONTOLOGY_PATH)
    methods_by_id = {e["entry_id"]: e for e in methods}
    ontology_by_id = {e["entry_id"]: e for e in ontology}
    for name, value, expected, want in BASELINE_SCENARIO_METHOD_CASES:
        row = {"query_id": "SYN-B", "key": "scenario",
               "value": value, "expected": expected}
        got = module.classify_failure(row, methods_by_id, ontology_by_id)
        if got != want:
            failures.append(f"{name}: 期望 {want!r} 实际 {got!r}")
    got = module.classify_failure(
        {"query_id": "SYN-B06", "key": "scenario",
         "value": "cafe", "expected": "M-SYN-01"},
        MINIMAL_NORM_METHODS, {})
    if got != "归一化问题":
        failures.append(f"minimal_norm_split: 期望 '归一化问题' 实际 {got!r}")
    return failures


def test_end_to_end(tmpdir):
    failures = []
    testset = write_synthetic_testset(tmpdir)
    for cfg_name, extra in (("default", []), ("c1-v2", ["--c1-v2"])):
        proc = run_retrieve(["--testset", str(testset), "--report", "--json"] + extra)
        if proc.returncode != 0:
            failures.append(
                f"{cfg_name}: rc={proc.returncode}, stderr={proc.stderr.strip()[:200]}")
            continue
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            failures.append(f"{cfg_name}: 输出非单个 JSON 对象: {exc}")
            continue
        if not isinstance(payload, dict) or set(payload) != {"results", "report"}:
            failures.append(f"{cfg_name}: 顶层键不符")
            continue
        results = payload["results"]
        report = payload["report"]
        if len(results) != len(SYNTHETIC_ROWS):
            failures.append(
                f"{cfg_name}: results 行数 {len(results)} != {len(SYNTHETIC_ROWS)}")
        report_failures = report.get("failures", [])
        if len(report_failures) != len(SYNTHETIC_ROWS):
            failures.append(
                f"{cfg_name}: failures 数 {len(report_failures)} != {len(SYNTHETIC_ROWS)}")
        for item in report_failures:
            reason = item.get("reason")
            if not isinstance(reason, str) or reason not in REASON_VOCAB:
                failures.append(f"{cfg_name}: reason 非既有词表字符串: {reason!r}")
        if report.get("total_queries") != len(SYNTHETIC_ROWS):
            failures.append(f"{cfg_name}: total_queries 不符")
    return failures


def test_report_does_not_change_results(tmpdir):
    failures = []
    testset = write_synthetic_testset(tmpdir)
    for cfg_name, extra in (("default", []), ("c1-v2", ["--c1-v2"])):
        plain = run_retrieve(["--testset", str(testset), "--json"] + extra)
        with_report = run_retrieve(
            ["--testset", str(testset), "--report", "--json"] + extra)
        if plain.returncode != 0 or with_report.returncode != 0:
            failures.append(
                f"{cfg_name}: rc plain={plain.returncode} report={with_report.returncode}")
            continue
        plain_results = [json.loads(line) for line in plain.stdout.splitlines()
                         if line.strip()]
        payload = json.loads(with_report.stdout)
        if plain_results != payload["results"]:
            failures.append(f"{cfg_name}: --json 与 --report --json 的 results 不一致")
    return failures


def main():
    module = load_retrieve_module()
    with tempfile.TemporaryDirectory() as tmpdir:
        checks = (
            ("T01 四组合 classify_failure 不抛异常且返回既有词表",
             test_four_combinations(module)),
            ("T02 既有行为不变（固化基线期望）", test_baseline_unchanged(module)),
            ("T03 端到端 --report --json", test_end_to_end(tmpdir)),
            ("T04 report 不改判定", test_report_does_not_change_results(tmpdir)),
        )
    passed = failed = 0
    for name, failures in checks:
        if failures:
            failed += 1
            print(f"[FAIL] {name}")
            for item in failures:
                print(f"       - {item}")
        else:
            passed += 1
            print(f"[PASS] {name}")
    print(f"通过 {passed} 项 / 失败 {failed} 项")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
