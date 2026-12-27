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
批次 0305 增补（--c1-v3 开发候选，ADR-0047 阶段一）：
  T05 CLI 用法校验：5 种 rc=2 场景（单 --c1-v3、孤立 variant、--c1-v3 --c1-v2、
      --c1-v3 --concept-bridges、未知 variant）；
  T06 10 个候选各跑一条合成查询：rc=0、--json 合法、matched≤3、rank_rule 含
      variant ID、同命令两次输出逐字节一致；
  T07 6 个候选（H1A/H1B/H2A/H2B/H3A/H3B）小同形 dict 手工验算得分/排序
      （含 H2B 长度归一改变排序、H3B 仅二元用例）；
  T08 search() 兼容：不传新参数时结果与改前基线一致（最小合成 dict 固化，
      期望值于批次 0305 改前代码实测固化）。

只读仓库；临时文件只写 tempfile 目录；不联网；不使用 knowledge/fresh-testset.jsonl。
用法：python3 scripts/test_retrieve_knowledge.py
退出码：0 = 全部通过；1 = 存在失败。
"""

import importlib.util
import json
import math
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


V3_VARIANT_IDS = ("H1A", "H1B", "H2A", "H2B", "H3A", "H3B",
                  "COMB1", "COMB2", "COMB3", "COMB4")


def test_v3_cli_usage():
    """T05（批次 0305 增补）：5 种 v3 用法错误场景均 rc=2 且 stderr 有说明。"""
    failures = []
    base = ["--query", "term=合成查询甲"]
    cases = (
        ("单 --c1-v3 无 variant", base + ["--c1-v3"]),
        ("孤立 variant", base + ["--c1-v3-variant", "H1A"]),
        ("--c1-v3 --c1-v2 互斥", base + ["--c1-v3", "--c1-v3-variant", "H1A", "--c1-v2"]),
        ("--c1-v3 --concept-bridges 互斥",
         base + ["--c1-v3", "--c1-v3-variant", "H1A", "--concept-bridges"]),
        ("未知 variant", base + ["--c1-v3", "--c1-v3-variant", "NOPE"]),
    )
    for name, args in cases:
        proc = run_retrieve(args)
        if proc.returncode != 2:
            failures.append(f"{name}: 期望 rc=2 实际 rc={proc.returncode}")
        if not proc.stderr.strip():
            failures.append(f"{name}: stderr 无说明")
    return failures


def test_v3_variants_end_to_end():
    """T06（批次 0305 增补）：10 候选合成查询 rc=0、JSON 合法、matched≤3、
    rank_rule 含 variant ID、两次运行输出逐字节一致（确定性）。"""
    failures = []
    for variant in V3_VARIANT_IDS:
        args = ["--query", "term=合成场景查询甲龘靐齉爩", "--json",
                "--c1-v3", "--c1-v3-variant", variant]
        first = run_retrieve(args)
        second = run_retrieve(args)
        if first.returncode != 0:
            failures.append(f"{variant}: rc={first.returncode}, "
                            f"stderr={first.stderr.strip()[:200]}")
            continue
        if first.stdout != second.stdout:
            failures.append(f"{variant}: 两次运行输出不一致")
        try:
            res = json.loads(first.stdout.strip())
        except json.JSONDecodeError as exc:
            failures.append(f"{variant}: 输出非合法 JSON: {exc}")
            continue
        if len(res.get("matched", [])) > 3:
            failures.append(f"{variant}: matched 超过 3")
        if variant not in res.get("rank_rule", ""):
            failures.append(f"{variant}: rank_rule 不含 variant ID")
    return failures


def _syn_entry(eid, **fields):
    return {"entry_id": eid, "fields": fields, "text": ""}


def _v3_ranked(module, key, value, entries, variant):
    scores = module._v3_lexical_scores(key, value, entries, variant)
    ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
    return scores, ranked


def test_v3_manual_scores(module):
    """T07（批次 0305 增补）：6 候选小同形 dict 手工验算（idf=ln(1+N/df)，
    N=2；df=2→ln2、df=1→ln3）；含 H2B 长度归一改变排序与 H3B 仅二元用例。"""
    failures = []
    ln2, ln3 = math.log(2), math.log(3)

    def close(name, got, want):
        if not math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12):
            failures.append(f"{name}: 期望 {want!r} 实际 {got!r}")

    def order(name, got, want):
        if got != want:
            failures.append(f"{name}: 期望排序 {want!r} 实际 {got!r}")

    # 池 1：SYN-A term=甲乙（len 2）、SYN-B term=甲乙丙丁戊己庚辛（len 8）。
    pool1 = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
             _syn_entry("SYN-B", term="甲乙丙丁戊己庚辛", definition="", label_zh="",
                        relations={})]
    # 查询「甲乙丙」：q={甲,乙,丙,甲乙,乙丙}；甲/乙/甲乙 df=2，丙/乙丙 df=1。
    v2 = module._v2_lexical_scores("term", "甲乙丙", pool1)
    close("池1 v2 A", v2["SYN-A"], 2 * ln2)
    close("池1 v2 B", v2["SYN-B"], 2 * ln2 + 1.5 * ln3)
    order("池1 v2 排序", sorted(v2, key=lambda e: (-v2[e], e)), ["SYN-B", "SYN-A"])
    # H2B：avg_len=5；A 除以 0.55、B 除以 1.45 → 排序翻转为 A 先。
    s, r = _v3_ranked(module, "term", "甲乙丙", pool1, "H2B")
    close("H2B A", s["SYN-A"], 2 * ln2 / 0.55)
    close("H2B B", s["SYN-B"], (2 * ln2 + 1.5 * ln3) / 1.45)
    order("H2B 长度归一改变排序", r, ["SYN-A", "SYN-B"])
    # H3A：w1=0.25 → A=1.5ln2、B=1.5ln2+1.25ln3。
    s, r = _v3_ranked(module, "term", "甲乙丙", pool1, "H3A")
    close("H3A A", s["SYN-A"], 1.5 * ln2)
    close("H3A B", s["SYN-B"], 1.5 * ln2 + 1.25 * ln3)
    order("H3A 排序", r, ["SYN-B", "SYN-A"])
    # 池 2：SYN-A term=甲乙、SYN-C term=丙甲。查询「丙甲」：丙甲 bigram 仅 C 有。
    pool2 = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
             _syn_entry("SYN-C", term="丙甲", definition="", label_zh="", relations={})]
    s, r = _v3_ranked(module, "term", "丙甲", pool2, "H3B")
    if "SYN-A" in s:
        failures.append("H3B 仅二元: SYN-A 仅单字命中却入候选")
    close("H3B C", s["SYN-C"], ln3)
    order("H3B 仅二元排序", r, ["SYN-C"])
    # 查询「甲丙」：无任何二元命中 → H3B 全员 0 分不入候选。
    s, r = _v3_ranked(module, "term", "甲丙", pool2, "H3B")
    order("H3B 无二元命中为空", r, [])
    # 池 3：SYN-A term=甲乙、SYN-D term=的了。查询「甲的了乙」。
    pool3 = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
             _syn_entry("SYN-D", term="的了", definition="", label_zh="", relations={})]
    # v2 剥离单字虚词的/了 → q={甲,乙,甲乙}：D 无命中。
    v2 = module._v2_lexical_scores("term", "甲的了乙", pool3)
    close("池3 v2 A", v2["SYN-A"], 2 * ln3)
    if "SYN-D" in v2:
        failures.append("池3 v2: SYN-D 不应入候选")
    # H1A 双集并集：D 命中 {的,了,的了} → 2ln3 与 A 同分，按 entry_id A 先。
    s, r = _v3_ranked(module, "term", "甲的了乙", pool3, "H1A")
    close("H1A A", s["SYN-A"], 2 * ln3)
    close("H1A D", s["SYN-D"], 2 * ln3)
    order("H1A 双集并集同分排序", r, ["SYN-A", "SYN-D"])
    # H1B 仅剥多字虚词（单字的/了保留）：q 无「甲乙」bigram → A=1.0ln3、D=2ln3，D 先。
    s, r = _v3_ranked(module, "term", "甲的了乙", pool3, "H1B")
    close("H1B A", s["SYN-A"], ln3)
    close("H1B D", s["SYN-D"], 2 * ln3)
    order("H1B 仅剥多字虚词排序", r, ["SYN-D", "SYN-A"])
    # 池 4：SYN-E term=甲/definition=乙丙、SYN-F term=乙丙/definition=甲。
    pool4 = [_syn_entry("SYN-E", term="甲", definition="乙丙", label_zh="", relations={}),
             _syn_entry("SYN-F", term="乙丙", definition="甲", label_zh="", relations={})]
    # 查询「甲乙丙」：甲/乙/丙/乙丙 df=2（ln2），甲乙 df=1（ln3）。
    v2 = module._v2_lexical_scores("term", "甲乙丙", pool4)
    close("池4 v2 E", v2["SYN-E"], 2.5 * ln2 + ln3)
    close("池4 v2 F", v2["SYN-F"], 2.5 * ln2)
    order("池4 v2 排序", sorted(v2, key=lambda e: (-v2[e], e)), ["SYN-E", "SYN-F"])
    # H2A 字段加权：E=3·0.5ln2＋2·2ln2=5.5ln2；F=3·2ln2＋2·0.5ln2=7ln2 → F 先。
    s, r = _v3_ranked(module, "term", "甲乙丙", pool4, "H2A")
    close("H2A E", s["SYN-E"], 5.5 * ln2)
    close("H2A F", s["SYN-F"], 7 * ln2)
    order("H2A 字段加权改变排序", r, ["SYN-F", "SYN-E"])
    return failures


# T08 固化期望：批次 0305 改前代码（sha cee86226…）对下列最小合成 dict 实测。
T08_METHODS = [_syn_entry("M-SYN-01", method_id="M-SYN-01", method_name="合成方法",
                          when_to_use="甲乙场景", steps="")]
T08_ONTOLOGY = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
                _syn_entry("SYN-B", term="甲乙丙", definition="", label_zh="", relations={})]
T08_CASES = (
    ("term", "甲乙", False, ["SYN-A", "SYN-B"], "精确优先，其次子串；组内按 entry_id 升序"),
    ("term", "乙", False, ["SYN-A", "SYN-B"], "精确优先，其次子串；组内按 entry_id 升序"),
    ("term", "乙丙丁", False, ["SYN-B"],
     "无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）"),
    ("term", "乙丙丁", True, ["SYN-B", "SYN-A"],
     "v2 降级：FS1 字段 IDF 加权字符 n-gram（二元1.0/单字0.5，idf=ln(1+N/df)）得分降序，同分按 entry_id 升序取前 3"),
    ("scenario", "甲乙", False, ["M-SYN-01"], "子串匹配；按 entry_id 升序"),
)


def test_search_compat(module):
    """T08（批次 0305 增补）：search() 不传新参数时与改前基线一致（固化期望）。"""
    failures = []
    for key, value, c1_v2, want_matched, want_rule in T08_CASES:
        matched, rank_rule = module.search(key, value, T08_METHODS, T08_ONTOLOGY,
                                           c1_v2=c1_v2)
        if matched != want_matched or rank_rule != want_rule:
            failures.append(f"{key}={value} c1_v2={c1_v2}: "
                            f"期望 ({want_matched!r}, {want_rule!r}) "
                            f"实际 ({matched!r}, {rank_rule!r})")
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
            ("T05 v3 CLI 用法校验（5 场景 rc=2）", test_v3_cli_usage()),
            ("T06 v3 10 候选端到端与确定性", test_v3_variants_end_to_end()),
            ("T07 v3 候选手工验算（含 H2B 翻转/H3B 仅二元）",
             test_v3_manual_scores(module)),
            ("T08 search() 兼容（固化基线期望）", test_search_compat(module)),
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
