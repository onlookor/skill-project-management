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
批次 0306 改写（--c1-v3 冻结形态，ADR-0048；T08 沿批次 0305 固化不变）：
  T05 冻结 CLI 校验 5 场景：--c1-v3 --c1-v2 rc=2；--c1-v3-variant COMB3 rc=2
      （未识别）；--c1-v3 --query rc=0；--c1-v3 --concept-bridges rc=0；
      --help 含 ADR-0048 与 --c1-v3 且不含 --c1-v3-variant 字样；
  T06 冻结 v3 端到端与确定性：合成查询 rc=0、--json 合法、matched≤3、
      rank_rule 逐字等于冻结 RANK_RULE_V3_FALLBACK、两次运行逐字节一致；
  T07 冻结 COMB3 手工验算（小同形 dict，idf=ln(1+N/df)）：①双集并集＋单字 0.25
      （含 v2 对照）②排序（期望按补单 01 更正 B=1.5ln2+1.25ln3）③exact/substr
      命中不变＋c1_v2/c1_v3 同真抛 DataError ④score>0 过滤；
  T08 search() 兼容：不传新参数时结果与改前基线一致（最小合成 dict 固化，
      期望值于批次 0305 改前代码实测固化）；
  T09 冻结桥接组合验算：100/60/40 加和＋v3 词面得分、排序取前 3、rank_rule
      逐字等于冻结 RANK_RULE_V3_BRIDGE、跨池桥接行记入 trace 不计分不入候选。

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


def test_v3_cli_usage():
    """T05（批次 0306 改写）：冻结 CLI 校验 5 场景（2 个 rc=2、2 个 rc=0、--help）。"""
    failures = []
    base = ["--query", "term=合成查询甲"]
    rc2_cases = (
        ("--c1-v3 --c1-v2 互斥", base + ["--c1-v3", "--c1-v2"]),
        ("--c1-v3-variant 已移除（未识别）", base + ["--c1-v3-variant", "COMB3"]),
    )
    for name, args in rc2_cases:
        proc = run_retrieve(args)
        if proc.returncode != 2:
            failures.append(f"{name}: 期望 rc=2 实际 rc={proc.returncode}")
        if not proc.stderr.strip():
            failures.append(f"{name}: stderr 无说明")
    rc0_cases = (
        ("--c1-v3 单开", base + ["--c1-v3"]),
        ("--c1-v3 --concept-bridges 合法", base + ["--c1-v3", "--concept-bridges"]),
    )
    for name, args in rc0_cases:
        proc = run_retrieve(args)
        if proc.returncode != 0:
            failures.append(f"{name}: 期望 rc=0 实际 rc={proc.returncode}, "
                            f"stderr={proc.stderr.strip()[:200]}")
    proc = run_retrieve(["--help"])
    if proc.returncode != 0:
        failures.append(f"--help: rc={proc.returncode}")
    if "ADR-0048" not in proc.stdout or "--c1-v3" not in proc.stdout:
        failures.append("--help: 缺 ADR-0048 或 --c1-v3 字样")
    if "--c1-v3-variant" in proc.stdout:
        failures.append("--help: 残留 --c1-v3-variant 字样")
    return failures


def test_v3_frozen_end_to_end(module):
    """T06（批次 0306 改写）：冻结 v3 合成查询 rc=0、JSON 合法、matched≤3、
    rank_rule 逐字等于冻结 RANK_RULE_V3_FALLBACK、两次运行逐字节一致（确定性）。"""
    failures = []
    args = ["--query", "term=合成场景查询甲龘靐齉爩", "--json", "--c1-v3"]
    first = run_retrieve(args)
    second = run_retrieve(args)
    if first.returncode != 0:
        failures.append(f"rc={first.returncode}, stderr={first.stderr.strip()[:200]}")
        return failures
    if first.stdout != second.stdout:
        failures.append("两次运行输出不一致")
    try:
        res = json.loads(first.stdout.strip())
    except json.JSONDecodeError as exc:
        failures.append(f"输出非合法 JSON: {exc}")
        return failures
    if len(res.get("matched", [])) > 3:
        failures.append("matched 超过 3")
    if res.get("rank_rule") != module.RANK_RULE_V3_FALLBACK:
        failures.append(f"rank_rule 非冻结文本: {res.get('rank_rule')!r}")
    return failures


def _syn_entry(eid, **fields):
    return {"entry_id": eid, "fields": fields, "text": ""}


def test_v3_manual_scores(module):
    """T07（批次 0306 改写）：冻结 COMB3 小同形 dict 手工验算（idf=ln(1+N/df)，
    N=2；df=2→ln2、df=1→ln3）；②期望按补单 01 更正（B=1.5ln2+1.25ln3）。"""
    failures = []
    ln2, ln3 = math.log(2), math.log(3)

    def close(name, got, want):
        if not math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12):
            failures.append(f"{name}: 期望 {want!r} 实际 {got!r}")

    def order(name, got, want):
        if got != want:
            failures.append(f"{name}: 期望排序 {want!r} 实际 {got!r}")

    # ① 池 {SYN-A term=甲乙、SYN-D term=的了}、查询「甲的了乙」：
    #    双集并集 q＝{甲,乙,甲乙}∪{甲,的,了,乙,甲的,的了,了乙}；全部 df=1→ln3。
    #    A 命中 {甲,乙,甲乙}＝1.5ln3，D 命中 {的,了,的了}＝1.5ln3，同分按 entry_id。
    pool1 = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
             _syn_entry("SYN-D", term="的了", definition="", label_zh="", relations={})]
    s = module._v3_lexical_scores("term", "甲的了乙", pool1)
    close("① A", s["SYN-A"], 1.5 * ln3)
    close("① D", s["SYN-D"], 1.5 * ln3)
    order("① 同分按 entry_id", sorted(s, key=lambda e: (-s[e], e)), ["SYN-A", "SYN-D"])
    # v2 对照：剥离的/了 → q={甲,乙,甲乙}，单字 0.5 → A=2ln3、D 不得入候选。
    v2 = module._v2_lexical_scores("term", "甲的了乙", pool1)
    close("① v2 对照 A", v2["SYN-A"], 2 * ln3)
    if "SYN-D" in v2:
        failures.append("① v2 对照: SYN-D 不应入候选")
    # ② 池 {SYN-A term=甲乙、SYN-B term=甲乙丙丁戊己庚辛}、查询「甲乙丙」：
    #    q={甲,乙,丙,甲乙,乙丙}；甲/乙/甲乙 df=2→ln2，丙/乙丙 df=1→ln3。
    #    A=1.5ln2；B=1.5ln2+1.25ln3（丙 单字 0.25ln3＋乙丙 二元 1.0ln3；补单 01 更正）。
    pool2 = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
             _syn_entry("SYN-B", term="甲乙丙丁戊己庚辛", definition="", label_zh="",
                        relations={})]
    s = module._v3_lexical_scores("term", "甲乙丙", pool2)
    close("② A", s["SYN-A"], 1.5 * ln2)
    close("② B（补单 01 更正）", s["SYN-B"], 1.5 * ln2 + 1.25 * ln3)
    order("② 排序", sorted(s, key=lambda e: (-s[e], e)), ["SYN-B", "SYN-A"])
    # search 端到端（池 1 查询「甲的了乙」非任何条目子串 → 走冻结降级路径）。
    matched, rule = module.search("term", "甲的了乙", [], pool1, c1_v3=True)
    order("① search 端到端", matched, ["SYN-A", "SYN-D"])
    if rule != module.RANK_RULE_V3_FALLBACK:
        failures.append(f"① search rank_rule 非冻结文本: {rule!r}")
    # ③ exact/substr 命中时 c1_v3 不改变结果（rank_rule 仍精确/子串规则）。
    onto = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
            _syn_entry("SYN-B", term="甲乙丙", definition="", label_zh="", relations={})]
    for value in ("甲乙", "乙"):
        base = module.search("term", value, [], onto)
        got = module.search("term", value, [], onto, c1_v3=True)
        if got != base:
            failures.append(f"③ term={value}: c1_v3 改变了 exact/substr 结果 {got!r} != {base!r}")
        if got[1] != module.RANK_RULE_EXACT_FIRST:
            failures.append(f"③ term={value}: rank_rule 非精确/子串规则: {got[1]!r}")
    try:
        module.search("term", "甲乙", [], onto, c1_v2=True, c1_v3=True)
        failures.append("③ c1_v2 与 c1_v3 同真未抛 DataError")
    except module.DataError:
        pass
    # ④ score>0 过滤：查询「丙丁」与池 1 无任何 n-gram 交集 → 不入候选。
    s = module._v3_lexical_scores("term", "丙丁", pool1)
    order("④ 无交集不入候选", sorted(s, key=lambda e: (-s[e], e)), [])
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


def test_v3_bridged_manual(module):
    """T09（批次 0306 新增）：冻结桥接组合验算——精确/子串/词面/桥接同例，
    100/60/40 加和＋v3 词面得分、排序取前 3、rank_rule 逐字等于冻结
    RANK_RULE_V3_BRIDGE；跨池桥接行记入 trace 但不计分不入候选。"""
    failures = []
    ln94, ln72 = math.log(1 + 5 / 4), math.log(1 + 5 / 2)

    def close(name, got, want):
        if not math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12):
            failures.append(f"{name}: 期望 {want!r} 实际 {got!r}")

    # 本体池 N=5：A 精确、B 子串、C 仅词面、D 桥接（词面 0）、E 桥接＋词面。
    onto = [_syn_entry("SYN-A", term="甲乙", definition="", label_zh="", relations={}),
            _syn_entry("SYN-B", term="甲乙丙", definition="", label_zh="", relations={}),
            _syn_entry("SYN-C", term="乙甲", definition="", label_zh="", relations={}),
            _syn_entry("SYN-D", term="丙丁", definition="", label_zh="", relations={}),
            _syn_entry("SYN-E", term="乙甲丁", definition="", label_zh="", relations={})]
    methods = [_syn_entry("M-SYN-01", method_id="M-SYN-01", method_name="合成方法",
                          when_to_use="甲乙场景", steps="")]
    bridges = [
        {"surface": "甲乙", "entry_id": "SYN-D", "source": "syn", "evidence": "合成证据 D"},
        {"surface": "甲乙", "entry_id": "SYN-E", "source": "syn", "evidence": "合成证据 E"},
        {"surface": "甲乙", "entry_id": "M-SYN-01", "source": "syn", "evidence": "合成跨池行"},
    ]
    # 查询「甲乙」：q={甲,乙,甲乙}；df(甲)=df(乙)=4（A/B/C/E）→ln(9/4)，
    # df(甲乙)=2（A/B）→ln(7/2)。词面：A=B=0.5ln(9/4)+ln(7/2)，C=E=0.5ln(9/4)，D=0。
    lex = module._v3_lexical_scores("term", "甲乙", onto)
    close("T09 词面 A", lex["SYN-A"], 0.5 * ln94 + ln72)
    close("T09 词面 B", lex["SYN-B"], 0.5 * ln94 + ln72)
    close("T09 词面 C", lex["SYN-C"], 0.5 * ln94)
    close("T09 词面 E", lex["SYN-E"], 0.5 * ln94)
    if "SYN-D" in lex:
        failures.append("T09 词面: SYN-D 无交集不应有词面得分")
    # 合并：A=100+词面、B=60+词面、E=40+0.5ln(9/4)、D=40、C=0.5ln(9/4)。
    # E>D 证明桥接命中仍加词面得分（否则 D/E 同 40 按 entry_id D 先）。
    matched, rule, trace = module.search_bridged_v3("term", "甲乙", methods, onto, bridges)
    if matched != ["SYN-A", "SYN-B", "SYN-E"]:
        failures.append(f"T09 排序取前 3: 期望 ['SYN-A','SYN-B','SYN-E'] 实际 {matched!r}")
    if rule != module.RANK_RULE_V3_BRIDGE:
        failures.append(f"T09 rank_rule 非冻结文本: {rule!r}")
    want_trace = ["M-SYN-01", "SYN-D", "SYN-E"]
    got_trace = [row["entry_id"] for row in trace]
    if got_trace != want_trace:
        failures.append(f"T09 trace: 期望 {want_trace!r} 实际 {got_trace!r}")
    if "M-SYN-01" in matched:
        failures.append("T09 跨池行 M-SYN-01 不得入候选")
    if "SYN-D" in matched:
        failures.append("T09 SYN-D（40）应被 E（40+词面）挤出前 3")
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
            ("T05 v3 冻结 CLI 校验（5 场景）", test_v3_cli_usage()),
            ("T06 v3 冻结端到端与确定性", test_v3_frozen_end_to_end(module)),
            ("T07 v3 冻结 COMB3 手工验算（②按补单 01 更正）",
             test_v3_manual_scores(module)),
            ("T08 search() 兼容（固化基线期望）", test_search_compat(module)),
            ("T09 v3 冻结桥接组合验算", test_v3_bridged_manual(module)),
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
