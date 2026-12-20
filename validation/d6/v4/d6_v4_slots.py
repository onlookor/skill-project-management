#!/usr/bin/env python3
"""D6-v4 骨架/槽位工具（批次 0257；第 144 轮执行单 round144-d6v4-skeleton-slots.md）。

子命令：
  generate [--out-dir DIR]   确定性生成 skeletons.json / slot-manifests.json / model-inputs.json
  merge --task-id ID --output 模型输出.json --out 工件.json   骨架填槽合并
  selftest                   确定性/结构/泄漏守卫/依据绑定/参照回填/输出契约自测（不改仓库）

仅 stdlib；python3 -B 运行。generate 只读任务集白名单字段与顶层 sources、
7 个工件 schema、主配置+lock 与 V-CFG09-GBP 配置+lock；不读参照输入。
本文件属「已实施未复核」，不构成 D6 验收结论。
"""
import argparse
import copy
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
V4_DIR = pathlib.Path(__file__).resolve().parent
TOOL_VERSION = "d6v4-slots/1"

TASK_SET_REL = "validation/d6/tasks/task-set.json"
MAIN_CONFIG_REL = "validation/d6/acceptance-config.json"
MAIN_LOCK_REL = "validation/d6/acceptance-config.lock.json"
ARTIFACT_TYPES = (
    "dependency-graph",
    "cost-budget",
    "risk-register",
    "status-snapshot",
    "evm-record",
    "audit-trail",
    "deviation-report",
)
SCHEMA_RELS = tuple(f"runtime/artifacts/{t}.schema.json" for t in ARTIFACT_TYPES)
GENERATED_FROM_RELS = (TASK_SET_REL, MAIN_CONFIG_REL, MAIN_LOCK_REL,
                       "validation/d6/configs/V-CFG09-GBP.json",
                       "validation/d6/configs/V-CFG09-GBP.lock.json") + SCHEMA_RELS

TASK_FIELDS = ("id", "title", "origin", "domain", "capability", "artifact_type",
               "case_id", "source_ref", "transformation", "config_variant")
CURRENCY_TYPES = ("cost-budget", "status-snapshot", "evm-record")
CONFIG_WHITELIST = {
    "dependency-graph": ("CFG-17",),
    "cost-budget": ("CFG-10", "CFG-15"),
    "risk-register": ("CFG-14", "CFG-18"),
    "status-snapshot": ("CFG-04", "CFG-06", "CFG-08", "CFG-15"),
    "evm-record": ("CFG-10", "CFG-13"),
    "audit-trail": (),
    "deviation-report": ("CFG-01", "CFG-02", "CFG-03", "CFG-10", "CFG-15"),
}
EXPECTED_TYPE_COUNTS = {
    "dependency-graph": 9, "cost-budget": 7, "risk-register": 6,
    "status-snapshot": 5, "evm-record": 3, "audit-trail": 3, "deviation-report": 1,
}
EXPECTED_SLOT_KEYS = {
    "dependency-graph": ("activities", "dependencies", "wbs_node_ids"),
    "cost-budget": ("work_packages",),
    "risk-register": ("roles", "risks"),
    "status-snapshot": ("period", "dictionary", "samples"),
    "evm-record": ("bac", "eac_method", "measurements", "work_packages"),
    "audit-trail": ("records",),
    "deviation-report": ("points", "work_packages"),
}
EXPECTED_TASKS = 34
EXPECTED_SLOTS = 78

RESERVED_KEYS = {
    "_limitations": "可选保留键：字符串数组，≤40 项、每项 1–200 字符；合并写入工件顶层 limitations，用于披露数据与素材局限（不参与机械判定）",
    "_unsupported": "可选保留键：字符串数组，≤40 项、每项 1–200 字符；合并写入工件顶层 unsupported，用于自报无法机械判定的项",
}
OUTPUT_CONTRACT = {
    "format": "单一 JSON 对象；键=本题全部槽位 id，另可含保留键 _limitations、_unsupported",
    "slot_values": "每个槽位 id 必须出现一次；值可为 null（合并时省略该键，仅对非必填槽位有意义）",
    "output_invalid": "缺槽位、出现未登记键、保留键形态不合法或整体非单一 JSON 对象 → 输出无效（计失败）",
    "reserved": dict(RESERVED_KEYS),
}

FORBIDDEN_KEY_NAMES = {"expected", "checks", "run_ref", "must_pass", "must_flag",
                       "input_status", "run_batch", "outcome"}
# 泄漏守卫字符串：34 题 checks/must_pass/must_flag 并集（35 个）+ 10 个 run_ref 取值。
# 以常量登记（generate 不得读取任务集判分字段）；selftest 会与任务集现值核对漂移。
FORBIDDEN_CHECK_IDS = (
    "artifact.strict_required",
    "audit.chain_digest", "audit.evidence_present", "audit.exit_code_valid",
    "audit.required_fields", "audit.sequence_strict",
    "budget.accounts_registered", "budget.currency_match", "budget.package_unique",
    "budget.time_phased_sum", "budget.total_conserved",
    "dep.acyclic", "dep.endpoints_exist", "dep.ids_unique", "dep.types_valid", "dep.wbs_mapping",
    "deviation.band_consistent", "deviation.custom_metric", "deviation.dimensions",
    "deviation.thresholds_configured",
    "evm.budget_consistent", "evm.eac_method", "evm.ev_measurement", "evm.formulas", "evm.term_aliases",
    "risk.band_consistent", "risk.owner_registered", "risk.required_fields",
    "risk.residual_le_initial", "risk.scale_in_range",
    "schedule.critical_path",
    "status.account_registered", "status.dictionary_fields", "status.no_implicit_zero", "status.sample_grid",
)
FORBIDDEN_RUN_REFS = tuple(
    f"validation/d6/results/phase1-synthetic/run.json#D6-SYN-{i:02d}" for i in range(1, 11)
)
# 参照输入目录前缀（拼接构造，避免本源文本出现该连续字串）
CASES_PREFIX = "validation/" + "cases/"
FORBIDDEN_STRINGS = FORBIDDEN_CHECK_IDS + FORBIDDEN_RUN_REFS + (CASES_PREFIX,)


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def sha256_file(rel):
    return "sha256:" + hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def load_json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def effective_config(task):
    variant = task.get("config_variant")
    if variant is None:
        return MAIN_CONFIG_REL, MAIN_LOCK_REL
    return f"validation/d6/configs/{variant}.json", f"validation/d6/configs/{variant}.lock.json"


def build_objects():
    ts = load_json(TASK_SET_REL)
    sources = ts["sources"]
    schemas = {t: load_json(f"runtime/artifacts/{t}.schema.json") for t in ARTIFACT_TYPES}
    config_cache = {}
    meta = {"tool_version": TOOL_VERSION,
            "generated_from": {rel: sha256_file(rel) for rel in GENERATED_FROM_RELS}}
    skeletons, manifests, inputs = {}, {}, {}
    type_counts, slot_total = {}, 0
    for task in ts["tasks"]:
        t = {k: task[k] for k in TASK_FIELDS if k in task}
        tid, atype, origin = t["id"], t["artifact_type"], t["origin"]
        if atype not in schemas or origin not in ("public_case", "synthetic"):
            raise SystemExit(f"S1: 题字段不符白名单: {tid}")
        cfg_rel, lock_rel = effective_config(t)
        if cfg_rel not in config_cache:
            config_cache[cfg_rel] = (load_json(cfg_rel)["config"], load_json(lock_rel))
        cfg, lock = config_cache[cfg_rel]
        schema = schemas[atype]
        data_schema = schema["properties"]["data"]
        props = data_schema["properties"]
        required = set(data_schema.get("required", []))
        # 骨架预填（机械字段）
        prefilled = {}
        if atype in CURRENCY_TYPES:
            currency = cfg.get("CFG-09")
            if currency is None or currency not in cfg.get("CFG-16", {}).get("currencies", []):
                raise SystemExit(f"S1: CFG-09 缺失或不在 CFG-16.currencies: {tid}")
            prefilled["currency"] = currency
        if atype == "deviation-report":
            metric = cfg.get("CFG-03", {}).get("metric")
            if metric not in props["metric"].get("enum", []):
                raise SystemExit(f"S1: CFG-03.metric 不在 schema enum: {tid}")
            prefilled["metric"] = metric
        prov_keys = schema["x-provenance"]["requires"]
        provenance = {}
        for key in prov_keys:
            if origin == "public_case":
                provenance[key] = f"case:{t['case_id']}#{tid}/{key}"
            else:
                provenance[key] = f"input:{atype}.json#{key}"
        project_id = tid if origin == "public_case" else "D6-" + t["case_id"]
        config_ref = copy.deepcopy({k: lock[k] for k in
                                    ("schema_version", "config_digest", "item_digests", "defaulted")})
        skeleton = {
            "artifact_type": atype,
            "artifact_version": "1.0.0",
            "project_id": project_id,
            "config_ref": config_ref,
            "provenance": provenance,
            "data": copy.deepcopy(prefilled),
        }
        # 槽位 = data.properties 全部键 − 预填键，按 schema 声明序
        slot_keys = [k for k in props if k not in prefilled]
        if tuple(slot_keys) != EXPECTED_SLOT_KEYS[atype]:
            raise SystemExit(f"S1: 槽位划分与执行单不一致: {tid} {slot_keys}")
        slots = [{"id": f"data.{k}", "path": f"/data/{k}",
                  "required": k in required, "schema": copy.deepcopy(props[k])}
                 for k in slot_keys]
        constraints = {}
        for cfg_key in CONFIG_WHITELIST[atype]:
            if cfg_key in cfg:
                constraints[cfg_key] = copy.deepcopy(cfg[cfg_key])
        if atype == "risk-register":
            constraints["core_categories"] = copy.deepcopy(schema["x-core-categories"])
        manifest = {"artifact_type": atype, "slots": slots,
                    "config_constraints": constraints, "reserved_keys": dict(RESERVED_KEYS)}
        if "config_variant" in t:
            manifest["config_variant"] = t["config_variant"]
        facts = {"task_id": tid, "title": t["title"], "artifact_type": atype,
                 "domain": t["domain"], "capability": t["capability"]}
        if "transformation" in t:
            facts["transformation"] = t["transformation"]
        if origin == "public_case" and t.get("source_ref") in sources:
            facts["source"] = copy.deepcopy(sources[t["source_ref"]])
        skeletons[tid] = skeleton
        manifests[tid] = manifest
        inputs[tid] = {"scenario_facts": facts, "skeleton": copy.deepcopy(skeleton),
                       "slots": copy.deepcopy(slots), "config_constraints": copy.deepcopy(constraints),
                       "reserved_keys": dict(RESERVED_KEYS)}
        type_counts[atype] = type_counts.get(atype, 0) + 1
        slot_total += len(slots)
    if len(skeletons) != EXPECTED_TASKS or slot_total != EXPECTED_SLOTS or type_counts != EXPECTED_TYPE_COUNTS:
        raise SystemExit(f"S1: 计数不符 tasks={len(skeletons)} slots={slot_total} dist={type_counts}")
    objs = {
        "skeletons.json": {"meta": meta, "skeletons": skeletons},
        "slot-manifests.json": {"meta": copy.deepcopy(meta), "tasks": manifests},
        "model-inputs.json": {"meta": copy.deepcopy(meta), "output_contract": copy.deepcopy(OUTPUT_CONTRACT),
                              "inputs": inputs},
    }
    leak_guard(objs)
    return objs


def walk_keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_KEY_NAMES:
                raise SystemExit(f"S2: 泄漏守卫命中键名 {k}")
            walk_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            walk_keys(v)


def leak_guard(objs):
    for name, obj in objs.items():
        text = canonical(obj)
        for s in FORBIDDEN_STRINGS:
            if s in text:
                raise SystemExit(f"S2: 泄漏守卫命中 {name}: {s}")
        walk_keys(obj)
    source = pathlib.Path(__file__).read_text(encoding="utf-8")
    if "validation/" + "cases" in source:
        raise SystemExit("S2: 生成器源码含参照输入目录字串")


def cmd_generate(args):
    objs = build_objects()
    out_dir = pathlib.Path(args.out_dir) if args.out_dir else V4_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, obj in objs.items():
        (out_dir / name).write_text(canonical(obj), encoding="utf-8")
    print(json.dumps({"ok": True, "tasks": EXPECTED_TASKS, "slots": EXPECTED_SLOTS,
                      "files": sorted(objs)}, ensure_ascii=False))
    return 0


def merge_artifact(skeleton, manifest, output):
    """返回 (artifact, summary) 或抛 ValueError(details)。"""
    slots = manifest["slots"]
    slot_ids = [s["id"] for s in slots]
    details = []
    if not isinstance(output, dict):
        raise ValueError(["not_single_json_object"])
    for sid in slot_ids:
        if sid not in output:
            details.append(f"missing_slot:{sid}")
    for key in output:
        if key not in slot_ids and key not in RESERVED_KEYS:
            details.append(f"unknown_key:{key}")
    for rk in RESERVED_KEYS:
        if rk in output:
            v = output[rk]
            if (not isinstance(v, list) or len(v) > 40
                    or any(not isinstance(x, str) or not (1 <= len(x) <= 200) for x in v)):
                details.append(f"invalid_reserved:{rk}")
    if details:
        raise ValueError(details)
    artifact = copy.deepcopy(skeleton)
    omitted, written = [], 0
    for slot in slots:
        key = slot["id"].split(".", 1)[1]
        value = output[slot["id"]]
        if value is None:
            omitted.append(slot["id"])
        else:
            artifact["data"][key] = copy.deepcopy(value)
            written += 1
    if "_limitations" in output:
        artifact["limitations"] = copy.deepcopy(output["_limitations"])
    if "_unsupported" in output:
        artifact["unsupported"] = copy.deepcopy(output["_unsupported"])
    summary = {"slots_total": len(slots), "slots_written": written, "omitted": omitted,
               "limitations_written": "_limitations" in output,
               "unsupported_written": "_unsupported" in output}
    return artifact, summary


def cmd_merge(args):
    skeletons = load_json("validation/d6/v4/skeletons.json")["skeletons"]
    manifests = load_json("validation/d6/v4/slot-manifests.json")["tasks"]
    tid = args.task_id
    if tid not in skeletons:
        print(json.dumps({"ok": False, "error": "unknown_task", "task_id": tid, "details": []},
                         ensure_ascii=False))
        return 2
    try:
        output = json.loads(pathlib.Path(args.output).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        output = None
    try:
        artifact, summary = merge_artifact(skeletons[tid], manifests[tid], output)
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": "output_invalid", "task_id": tid,
                          "details": list(exc.args[0])}, ensure_ascii=False))
        return 2
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(canonical(artifact), encoding="utf-8")
    print(json.dumps({"ok": True, "task_id": tid, "artifact": str(out_path), **summary},
                     ensure_ascii=False))
    return 0


def run_merge_cli(task_id, output_path, out_path):
    return subprocess.run(
        [sys.executable, "-B", str(V4_DIR / "d6_v4_slots.py"), "merge",
         "--task-id", task_id, "--output", str(output_path), "--out", str(out_path)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=120)


def cmd_selftest(_args):
    failures = []

    def check(name, cond, detail=""):
        if not cond:
            failures.append(f"{name}: {detail}")
        return cond

    repo_texts = {}
    for name in ("skeletons.json", "slot-manifests.json", "model-inputs.json"):
        p = V4_DIR / name
        if not p.exists():
            failures.append(f"T1: 仓库缺 {name}")
            print(f"selftest: FAIL {failures[0]}")
            return 1
        repo_texts[name] = p.read_bytes()
    # T1 确定性
    with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
        for td in (td1, td2):
            try:
                objs = build_objects()
            except SystemExit as exc:
                failures.append(f"T1: {exc}")
                print(f"selftest: FAIL {failures[0]}")
                return 1
            for name, obj in objs.items():
                (pathlib.Path(td) / name).write_text(canonical(obj), encoding="utf-8")
        for name in repo_texts:
            b1 = (pathlib.Path(td1) / name).read_bytes()
            b2 = (pathlib.Path(td2) / name).read_bytes()
            check("T1", b1 == b2 == repo_texts[name], f"{name} 字节漂移")
    sk = json.loads(repo_texts["skeletons.json"])
    sm = json.loads(repo_texts["slot-manifests.json"])
    mi = json.loads(repo_texts["model-inputs.json"])
    # T2 计数与结构
    check("T2", len(sk["skeletons"]) == 34, "骨架数")
    total = sum(len(m["slots"]) for m in sm["tasks"].values())
    check("T2", total == 78, f"槽位数 {total}")
    dist = {}
    for m in sm["tasks"].values():
        dist[m["artifact_type"]] = dist.get(m["artifact_type"], 0) + 1
    check("T2", dist == EXPECTED_TYPE_COUNTS, f"题型分布 {dist}")
    schemas = {t: load_json(f"runtime/artifacts/{t}.schema.json") for t in ARTIFACT_TYPES}
    for tid, skeleton in sk["skeletons"].items():
        atype = skeleton["artifact_type"]
        pre = set(skeleton["data"].keys())
        expect_pre = ({"currency"} if atype in CURRENCY_TYPES else set()) | (
            {"metric"} if atype == "deviation-report" else set())
        check("T2", pre == expect_pre, f"{tid} 预填键 {pre}")
        check("T2", set(skeleton["provenance"].keys()) == set(schemas[atype]["x-provenance"]["requires"]),
              f"{tid} provenance 键集")
    check("T2", set(mi.keys()) == {"meta", "output_contract", "inputs"}, "model-inputs 顶层键")
    for tid, pkg in mi["inputs"].items():
        check("T2", set(pkg.keys()) == {"scenario_facts", "skeleton", "slots", "config_constraints", "reserved_keys"},
              f"{tid} 题包键集")
        check("T2", pkg["skeleton"] == sk["skeletons"][tid], f"{tid} skeleton 全等")
        check("T2", pkg["slots"] == sm["tasks"][tid]["slots"], f"{tid} slots 全等")
        check("T2", pkg["config_constraints"] == sm["tasks"][tid]["config_constraints"], f"{tid} constraints 全等")
        check("T2", pkg["reserved_keys"] == sm["tasks"][tid]["reserved_keys"], f"{tid} reserved 全等")
    # T3 泄漏守卫（含常量与任务集现值的漂移核对）
    try:
        leak_guard({"skeletons.json": sk, "slot-manifests.json": sm, "model-inputs.json": mi})
    except SystemExit as exc:
        failures.append(f"T3: {exc}")
    ts = load_json(TASK_SET_REL)
    live_ids = set()
    live_refs = set()
    for t in ts["tasks"]:
        live_ids.update(t.get("checks", []))
        live_ids.update(t["expected"].get("must_pass", []))
        live_ids.update(t["expected"].get("must_flag", []))
        if "run_ref" in t:
            live_refs.add(t["run_ref"])
    check("T3", live_ids == set(FORBIDDEN_CHECK_IDS), "检查 id 常量漂移")
    check("T3", live_refs == set(FORBIDDEN_RUN_REFS), "run_ref 常量漂移")
    # T4 依据绑定
    for rel, digest in sk["meta"]["generated_from"].items():
        check("T4", sha256_file(rel) == digest, f"{rel} 哈希失配")
    # T5 参照回填 34/34（仅 selftest 读参照输入与判分期望）
    roundtrip = 0
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        for t in ts["tasks"]:
            tid = t["id"]
            ref = load_json(t["input"])
            manifest = sm["tasks"][tid]
            output = {}
            for slot in manifest["slots"]:
                key = slot["id"].split(".", 1)[1]
                output[slot["id"]] = ref["data"].get(key)
            for rk, top in (("_limitations", "limitations"), ("_unsupported", "unsupported")):
                if ref.get(top):
                    output[rk] = ref[top]
            op, ap = td / f"{tid}.output.json", td / f"{tid}.artifact.json"
            op.write_text(canonical(output), encoding="utf-8")
            proc = run_merge_cli(tid, op, ap)
            if not check("T5", proc.returncode == 0, f"{tid} merge rc={proc.returncode} {proc.stdout.strip()}"):
                continue
            merged = json.loads(ap.read_text(encoding="utf-8"))
            check("T5", merged["data"] == ref["data"], f"{tid} data 不全等")
            for field in ("artifact_type", "artifact_version", "project_id", "config_ref"):
                check("T5", merged[field] == ref[field], f"{tid} {field} 不一致")
            requires = schemas[t["artifact_type"]]["x-provenance"]["requires"]
            check("T5", set(merged["provenance"].keys()) == set(requires), f"{tid} provenance 键集")
            check("T5", all(isinstance(v, str) and v for v in merged["provenance"].values()),
                  f"{tid} provenance 空值")
            cfg_rel, lock_rel = effective_config(t)
            pc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/pm_check.py"),
                 "--config", str(ROOT / cfg_rel), "--lock", str(ROOT / lock_rel),
                 "--artifact", str(ap)],
                capture_output=True, text=True, cwd=str(ROOT), timeout=120)
            try:
                verdict = json.loads(pc.stdout)
            except json.JSONDecodeError:
                check("T5", False, f"{tid} pm_check 输出不可解析")
                continue
            exp = t["expected"]
            ok = verdict["exit_code"] == exp["exit_code"]
            findings = {f["check"]: f["status"] for f in verdict["findings"]}
            ok = ok and all(findings.get(c) == "pass" for c in exp.get("must_pass", []))
            ok = ok and all(findings.get(c, "pass") != "pass" for c in exp.get("must_flag", []))
            if check("T5", ok, f"{tid} pm_check exit={verdict['exit_code']} expected={exp['exit_code']}"):
                roundtrip += 1
        # T6 输出契约负例/正例
        tid = "D6-SYN-01"
        manifest = sm["tasks"][tid]
        base = {s["id"]: None for s in manifest["slots"]}
        ref = load_json(next(t for t in ts["tasks"] if t["id"] == tid)["input"])
        for slot in manifest["slots"]:
            base[slot["id"]] = ref["data"].get(slot["id"].split(".", 1)[1])
        neg_cases = []
        missing = dict(base)
        missing.pop(manifest["slots"][0]["id"])
        neg_cases.append(("missing_slot", missing))
        unknown = dict(base)
        unknown["extra_key"] = 1
        neg_cases.append(("unknown_key", unknown))
        bad_reserved = dict(base)
        bad_reserved["_limitations"] = "非数组"
        neg_cases.append(("invalid_reserved", bad_reserved))
        for label, payload in neg_cases:
            op, ap = td / f"neg-{label}.json", td / f"neg-{label}.artifact.json"
            op.write_text(canonical(payload), encoding="utf-8")
            proc = run_merge_cli(tid, op, ap)
            check("T6", proc.returncode == 2 and not ap.exists(), f"{label} rc={proc.returncode}")
        tid = "D6-SYN-03"
        ref3 = load_json(next(t for t in ts["tasks"] if t["id"] == tid)["input"])
        out3 = {}
        for slot in sm["tasks"][tid]["slots"]:
            key = slot["id"].split(".", 1)[1]
            out3[slot["id"]] = None if key == "wbs_node_ids" else ref3["data"].get(key)
        op, ap = td / "syn03.output.json", td / "syn03.artifact.json"
        op.write_text(canonical(out3), encoding="utf-8")
        proc = run_merge_cli(tid, op, ap)
        check("T6", proc.returncode == 0, f"SYN-03 rc={proc.returncode}")
        if ap.exists():
            merged3 = json.loads(ap.read_text(encoding="utf-8"))
            check("T6", "wbs_node_ids" not in merged3["data"], "SYN-03 null 未省略")
            check("T6", merged3["data"] == ref3["data"], "SYN-03 data 不全等")
    if failures:
        print(f"selftest: FAIL {failures[0]}（共 {len(failures)} 条）")
        return 1
    print(f"selftest: PASS tasks=34 slots=78 roundtrip={roundtrip}/34")
    return 0


def main():
    parser = argparse.ArgumentParser(description="D6-v4 骨架/槽位工具")
    sub = parser.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--out-dir")
    m = sub.add_parser("merge")
    m.add_argument("--task-id", required=True)
    m.add_argument("--output", required=True)
    m.add_argument("--out", required=True)
    sub.add_parser("selftest")
    args = parser.parse_args()
    if args.cmd == "generate":
        return cmd_generate(args)
    if args.cmd == "merge":
        return cmd_merge(args)
    return cmd_selftest(args)


if __name__ == "__main__":
    sys.exit(main())
