#!/usr/bin/env python3
"""运行期解释器与七项能力的正反例自测（批次 0095）。

覆盖：
- 配置求值：0（齐备）、2（结构非法）、3（判定性项缺失）、1（摘要漂移）、
  CFG-10/11 缺省时登记 defaulted；
- 六份工件契约：各 1 例通过 + 1 例可机械判定的违规或结构违规；
- 五条工序：无模型跑通；缺签字 → 3；拒绝签字 → 1；未知算子/跳步 → 2；
- 解释器不可用 → 4（运行契约目录缺失时为 4，不降级为“通过”）。

用法：python3 scripts/test_pm_runtime.py
退出码：0 全部通过；1 有用例失败。
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import config_codes
import pm_caps
import pm_check
import pm_config
import pm_schema

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "runtime/demo"
INPUTS = DEMO / "inputs"
CONFIG = DEMO / "config.json"
LOCK = DEMO / "config.lock.json"

# ADR-0030：工件契约 x-checks 绑定拓扑基线（8 契约 / 43 条）
EXPECTED_BINDINGS = {
    "audit-trail": ["audit.chain_digest", "audit.evidence_present", "audit.exit_code_valid",
                    "audit.required_fields", "audit.sequence_strict"],
    "cost-budget": ["budget.accounts_registered", "budget.currency_match", "budget.package_unique",
                    "budget.time_phased_sum", "budget.total_conserved",
                    "budget.wbs_reconciliation"],
    "dependency-graph": ["dep.acyclic", "dep.endpoints_exist", "dep.ids_unique", "dep.types_valid",
                         "dep.wbs_mapping", "schedule.critical_path", "schedule.duration_limit"],
    "deviation-report": ["deviation.band_consistent", "deviation.custom_metric",
                         "deviation.dimensions", "deviation.thresholds_configured"],
    "evm-record": ["evm.budget_consistent", "evm.currency_match", "evm.eac_method",
                   "evm.ev_measurement", "evm.formulas", "evm.term_aliases"],
    "risk-register": ["risk.band_consistent", "risk.category_registered", "risk.owner_registered",
                      "risk.required_fields", "risk.residual_le_initial", "risk.residual_response",
                      "risk.scale_in_range"],
    "status-snapshot": ["status.account_registered", "status.currency_match", "status.dictionary_fields",
                        "status.no_implicit_zero", "status.sample_grid"],
    "wbs": ["wbs.account_mapping", "wbs.children_conserved", "wbs.structure"],
}

PASSED = 0
FAILED: list[str] = []


def check(label: str, actual: object, expected: object) -> None:
    global PASSED
    if actual == expected:
        PASSED += 1
        print(f"  ok   {label}")
    else:
        FAILED.append(label)
        print(f"  FAIL {label}：期望 {expected!r}，实得 {actual!r}")


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, body: dict) -> None:
    path.write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mutate(source: Path, target: Path, change) -> Path:
    body = copy.deepcopy(read(source))
    change(body)
    write(target, body)
    return target


def main() -> int:
    schemas = pm_check._schema_cache()
    check("工件契约集合与基线一致", sorted(schemas), sorted(EXPECTED_BINDINGS))
    for name in sorted(EXPECTED_BINDINGS):
        check(f"契约绑定表一致：{name}",
              sorted(schemas[name]["x-checks"]), sorted(EXPECTED_BINDINGS[name]))
    union = sorted({c for s in schemas.values() for c in s["x-checks"]})
    check("绑定并集 == CHECK_REGISTRY", union, sorted(pm_caps.CHECK_REGISTRY))

    temp = Path(tempfile.mkdtemp(prefix="pm-runtime-test-"))
    try:
        print("[配置求值]")
        state = pm_config.evaluate(CONFIG, LOCK)
        # 依据：条款：T-F-015-EXIT（五值退出码，齐备配置退 0）
        check("齐备配置退出码", state.exit_code, 0)
        check("未取默认值", state.defaulted, ())
        # 依据：条款：D6-9.2-DEFAULT、CFG-10-DEFAULT（默认值只允许落在非判定性项且须登记）
        check(
            "默认值登记",
            pm_config.effective_config(
                {"config": {key: value for key, value in state.raw["config"].items() if key not in ("CFG-10", "CFG-11")}},
                state.schema,
            )[1],
            ("CFG-10", "CFG-11"),
        )

        missing = mutate(
            CONFIG,
            temp / "config-missing.json",
            lambda body: body["config"].pop("CFG-01"),
        )
        # 依据：条款：D6-9.3-CANNOT、CFG-01-JUDGE（判定性配置缺失即 cannot_evaluate）
        check("判定性项缺失 → 3", pm_config.evaluate(missing, None).exit_code, 3)

        broken = mutate(
            CONFIG,
            temp / "config-broken.json",
            lambda body: body["config"].__setitem__("CFG-04", "fortnightly"),
        )
        # 依据：条款：D6-9.3-INVALID（配置值越界/类型错/分档不覆盖退 2）
        check("非法枚举 → 2", pm_config.evaluate(broken, None).exit_code, 2)

        drifted = mutate(
            CONFIG,
            temp / "config-drift.json",
            lambda body: body["config"].__setitem__("CFG-09", "USD"),
        )
        # 依据：条款：D6-9.3-DRIFT、CFG-09-JUDGE（配置被改但锁未更新退 1）
        check("摘要漂移 → 1", pm_config.evaluate(drifted, LOCK).exit_code, 1)

        gap = mutate(
            CONFIG,
            temp / "config-gap.json",
            lambda body: body["config"]["CFG-03"]["boundaries"][1].__setitem__("lower", 0.85),
        )
        # 依据：条款：D6-9.3-INVALID（分档不覆盖退 2）
        check("分档不连续 → 2", pm_config.evaluate(gap, None).exit_code, 2)

        unregistered = mutate(
            CONFIG,
            temp / "config-unregistered.json",
            lambda body: body["config"].__setitem__("CFG-99", {"x": 1}),
        )
        # 依据：条款：D6-9.3-UNREGISTERED、CFG-REGISTRY（未注册配置项不得被当成新参数）
        check("未注册配置项 → 2", pm_config.evaluate(unregistered, None).exit_code, 2)

        def make_contradictory(body: dict) -> None:
            body["config"]["CFG-04"] = "milestone_fraction"
            body["config"].pop("CFG-05")

        contradictory = mutate(CONFIG, temp / "config-contradictory.json", make_contradictory)
        # 依据：条款：D6-9.3-INCOMPLETE（配置项相互矛盾退 2）
        check("配置项相互矛盾 → 2", pm_config.evaluate(contradictory, None).exit_code, 2)

        print("[工件契约：正例]")
        for name in ("schedule", "budget", "risk", "status", "evm", "audit"):
            result = pm_check.validate_artifact(read(INPUTS / f"{name}.json"), state)
            check(f"{name} 通过", result["exit_code"], 0)

        print("[工件契约：反例]")
        cyclic = mutate(
            INPUTS / "schedule.json",
            temp / "schedule-cycle.json",
            lambda body: body["data"]["dependencies"].append(
                {"from": "D", "to": "A", "type": "FS", "lag": 0}
            ),
        )
        # 依据：条款：D6-8.3-RG06（依赖图 CAP-13）、T-F-015-EXIT（聚合优先级 4 > 2 > 3 > 1 > 0，不可判定优先于显式违规）。
        check("依赖成环（违规+不可判定）→ 3", pm_check.validate_artifact(read(cyclic), state)["exit_code"], 3)

        residual = mutate(
            INPUTS / "risk.json",
            temp / "risk-residual.json",
            lambda body: body["data"]["risks"][0].__setitem__("residual_score", 9),
        )
        # 依据：条款：D6-8.3-RG08（风险登记册 CAP-25 的字段与残余口径）
        check("残余高于初始 → 1", pm_check.validate_artifact(read(residual), state)["exit_code"], 1)

        implicit = mutate(
            INPUTS / "status.json",
            temp / "status-implicit.json",
            lambda body: body["data"]["samples"][1]["measurements"][0].pop("value"),
        )
        # 依据：条款：D6-8.3-RG09（状态采集 CAP-35：缺数不得默认通过）
        check("隐式缺数 → 1", pm_check.validate_artifact(read(implicit), state)["exit_code"], 1)

        wrong_ev = mutate(
            INPUTS / "evm.json",
            temp / "evm-wrong.json",
            lambda body: body["data"]["measurements"][0].__setitem__("ev", 4000),
        )
        # 依据：条款：D6-8.3-RG11、CFG-13-JUDGE（挣值 CAP-20 与计量规则）
        check("EV 与 CFG-13 不符 → 1", pm_check.validate_artifact(read(wrong_ev), state)["exit_code"], 1)

        chain = mutate(
            INPUTS / "audit.json",
            temp / "audit-chain.json",
            lambda body: body["data"]["records"][1].__setitem__("prev_digest", "sha256:" + "3" * 64),
        )
        # 依据：条款：D6-8.3-RG12（审计留痕 CAP-42 的 prev_digest 链）
        check("摘要链断 → 1", pm_check.validate_artifact(read(chain), state)["exit_code"], 1)

        provenance = mutate(
            INPUTS / "schedule.json",
            temp / "schedule-no-provenance.json",
            lambda body: body["provenance"].pop("schedule.dependencies"),
        )
        # 依据：条款：D6-4.3-XCHECKS（工件契约强制 x-checks 与 x-provenance）
        check("缺来源引用 → 2", pm_check.validate_artifact(read(provenance), state)["exit_code"], 2)

        wrong_type = mutate(
            INPUTS / "schedule.json",
            temp / "schedule-wrong-type.json",
            lambda body: body.__setitem__("artifact_type", "unknown-artifact"),
        )
        # 依据：条款：D6-4.3-XCHECKS（未注册工件类型不得进入运行期）
        check("未注册工件类型 → 2", pm_check.main(["--artifact", str(wrong_type)]), 2)

        print("[工序：正例]")
        # 依据：条款：D6-4.3-OPS、PROC-STATUS-STEP1（工序卡首步 fill_schema 与六算子闭集）
        for name in ("schedule_baseline", "cost_baseline", "risk_review", "status_review", "audit_review"):
            out = temp / f"out-{name}"
            code = pm_check.main(
                [
                    "--procedure",
                    str(ROOT / "runtime/procedures" / f"{name}.json"),
                    "--inputs",
                    str(INPUTS),
                    "--config",
                    str(CONFIG),
                    "--lock",
                    str(LOCK),
                    "--out-dir",
                    str(out),
                ]
            )
            check(f"{name} 跑通", code, 0)
        check("任务目录通过", pm_check.main(["--catalog", "--config", str(CONFIG), "--lock", str(LOCK)]), 0)

        print("[工序：反例]")
        no_approval = temp / "inputs-no-approval"
        shutil.copytree(INPUTS, no_approval)
        (no_approval / "approval.json").unlink()
        # 依据：条款：D6-4.3-MUSTSEE、PROC-STATUS-GATE（签字前必须看到的证据是固定清单）
        check(
            "缺人类签字 → 3",
            pm_check.main(
                ["--procedure", str(ROOT / "runtime/procedures/schedule_baseline.json"), "--inputs", str(no_approval), "--config", str(CONFIG), "--lock", str(LOCK), "--out-dir", str(temp / "out-na")]
            ),
            3,
        )

        rejected = temp / "inputs-rejected"
        shutil.copytree(INPUTS, rejected)
        records = json.loads((rejected / "approval.json").read_text(encoding="utf-8"))
        records[0]["decision"] = "reject"
        (rejected / "approval.json").write_text(
            json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        # 依据：条款：D6-4.3-MUSTSEE（人类拒绝即违规）
        check(
            "签字拒绝 → 1",
            pm_check.main(
                ["--procedure", str(ROOT / "runtime/procedures/schedule_baseline.json"), "--inputs", str(rejected), "--config", str(CONFIG), "--lock", str(LOCK), "--out-dir", str(temp / "out-rj")]
            ),
            1,
        )

        unknown_op = mutate(
            ROOT / "runtime/procedures/schedule_baseline.json",
            temp / "procedure-unknown-op.json",
            lambda body: body["steps"][1].__setitem__("op", "summon"),
        )
        # 依据：条款：D6-4.3-OPS（闭集之外的算子即 procedure_invalid）
        check(
            "算子越界 → 2",
            pm_check.main(["--procedure", str(unknown_op), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        skipped = mutate(
            ROOT / "runtime/procedures/schedule_baseline.json",
            temp / "procedure-skip.json",
            lambda body: body["steps"][2].__setitem__("needs", ["S9"]),
        )
        # 依据：条款：D6-4.3-OPS（工序步骤顺序与依赖）
        check(
            "跳步/乱序 → 2",
            pm_check.main(["--procedure", str(skipped), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        print("[契约派生回归：外复核 10 条]")
        # 依据：条款：D6-8.3-RG07（预算汇总 CAP-19）；批次 0096 外复核阻断 1：上卷后每个父节点都必须拿到完整子树，总数相等不够。
        cfg3 = copy.deepcopy(state.config)
        cfg3["CFG-15"] = {
            "accounts": [
                {"code": "A"},
                {"code": "B", "parent_code": "A"},
                {"code": "C", "parent_code": "B"},
            ]
        }
        budget_data = {
            "currency": "CNY",
            "work_packages": [
                {
                    "id": "W1",
                    "wbs_ref": "N1",
                    "account_code": "C",
                    "amount": 100,
                    "periods": [{"period": "2026-01", "amount": 100}],
                }
            ],
        }
        rollup3 = pm_caps.compute_budget(budget_data, cfg3)
        check(
            "三级科目逐节点上卷",
            rollup3["by_account"],
            {"A": 100.0, "B": 100.0, "C": 100.0},
        )
        check(
            "三级科目逐节点核验",
            [item["status"] for item in pm_caps._check_budget_total(budget_data, {"config": cfg3, "artifacts": {}})],
            ["pass"],
        )

        # 依据：条款：T-F-015-EXIT（输入/配置/工序不合法 = 2；
        # 无法机械判定 = 3）与 `GLOSSARY.md` T-F-015。
        def procedure(name: str, steps: list[dict]) -> Path:
            path = temp / name
            write(path, {"procedure": name, "version": 1, "steps": steps})
            return path

        missing_slot = procedure(
            "procedure-missing-slot.json",
            [{"id": "S1", "op": "compute", "method": "audit.append", "inputs": ["nope"], "slot": "x", "record": {}}],
        )
        check(
            "缺槽位 → 2",
            pm_check.main(["--procedure", str(missing_slot), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        wrong_decl = procedure(
            "procedure-wrong-schema.json",
            [{"id": "S1", "op": "fill_schema", "schema": "audit-trail", "input": "schedule.json", "slot": "a", "fails": "block"}],
        )
        check(
            "工件类型与声明不符 → 2",
            pm_check.main(["--procedure", str(wrong_decl), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        render_only = procedure(
            "procedure-render.json",
            [
                {"id": "S1", "op": "fill_schema", "schema": "audit-trail", "input": "audit.json", "slot": "a", "fails": "block"},
                {"id": "S2", "op": "render", "template": "audit_review.md", "input": "a", "out": "x.md", "needs": ["S1"]},
            ],
        )
        check(
            "render 缺 --out-dir → 2",
            pm_check.main(["--procedure", str(render_only), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        array_artifact = temp / "artifact-array.json"
        array_artifact.write_text('[{"gate": "GATE-AUDIT"}]', encoding="utf-8")
        check(
            "非对象工件 → 2",
            pm_check.main(["--artifact", str(array_artifact), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        deep_artifact = temp / "artifact-deep.json"
        deep_artifact.write_text("[" * 4000 + "]" * 4000, encoding="utf-8")
        check(
            "深嵌套 JSON → 2",
            pm_check.main(["--artifact", str(deep_artifact), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        gate_only = procedure(
            "procedure-gate.json",
            [{"id": "S1", "op": "human_approve", "gate": "GATE-AUDIT", "must_see": ["S1"]}],
        )
        check(
            "无 --config 的人审关口 → 3",
            pm_check.main(["--procedure", str(gate_only), "--inputs", str(INPUTS)]),
            3,
        )

        # 依据：条款：D6-9.3-DRIFT、D6-9.3-CANNOT（配置 finding 随判定出具；
        # 9.3 第二列“阻断”）与批次 0096 外复核严重 3。
        drift_artifact = mutate(
            INPUTS / "schedule.json",
            temp / "schedule-drift.json",
            lambda body: body["config_ref"].__setitem__("config_digest", "sha256:" + "0" * 64),
        )
        drift_result = pm_check.validate_artifact(read(drift_artifact), state)
        check("配置摘要漂移 → 1", drift_result["exit_code"], 1)
        check(
            "退 1 时 findings 含 config.*",
            any(item["check"].startswith("config.") for item in drift_result["findings"]),
            True,
        )

        # 依据：条款：D6-9.1-NO-DEFAULT、AG-1BIS-NOCONFIG（缺配置不得默认通过；未配置即 cannot_evaluate），
        # 以及 `AGENTS.md` 1bis“未配置即 cannot_evaluate，不得回落为通过”。
        check(
            "缺 --config 的工件 → 3",
            pm_check.main(["--artifact", str(INPUTS / "schedule.json")]),
            3,
        )

        # 依据：条款：D6-9.4-ITEM、D6-9.4-DIGEST（item_digests 用于诊断可比性）
        # 与 `AGENTS.md` 1bis“跨配置不得比较”。
        lock_body = copy.deepcopy(read(LOCK))
        first_key = sorted(lock_body["item_digests"])[0]
        lock_body["item_digests"][first_key] = "0" * 64
        tampered_lock = temp / "config-lock-tampered.json"
        write(tampered_lock, lock_body)
        tampered_state = pm_config.evaluate(CONFIG, tampered_lock)
        check("item_digests 篡改 → 1", tampered_state.exit_code, 1)
        check(
            "item_digests 篡改登记 config_drift",
            any(item.get("code") == "config_drift" for item in tampered_state.findings),
            True,
        )

        # 依据：条款：CFG-12-GATE（`runtime-config.schema.json` CFG-12 的 description）
        # “角色未解析则 blocked”与 `spec/D6_REBASELINE_PROPOSAL.md` 9.2 CFG-12 行。
        empty_gate = copy.deepcopy(state.config)
        empty_gate["CFG-12"] = {}
        empty_gate_path = temp / "config-empty-gate.json"
        write(empty_gate_path, {"schema_version": "config.schema/1", "config": empty_gate})
        check(
            "CFG-12 为空 → 3",
            pm_check.main(["--procedure", str(gate_only), "--inputs", str(INPUTS), "--config", str(empty_gate_path)]),
            3,
        )

        # 依据：条款：D6-4.3-XCHECKS（工件契约强制 x-checks）；render 越界的出处是 GAP_LEDGER.md 外复核派生条（批次 0096 严重 7），提案无此规定；render 的
        # `out` 必须相对 `--out-dir` 解析，不得写出输出目录。
        escape_proc = procedure(
            "procedure-render-escape.json",
            [
                {"id": "S1", "op": "fill_schema", "schema": "audit-trail", "input": "audit.json", "slot": "a", "fails": "block"},
                {"id": "S2", "op": "render", "template": "audit_review.md", "input": "a", "out": "/tmp/escape-test.md", "needs": ["S1"]},
            ],
        )
        check(
            "render.out 越出 out-dir → 2",
            pm_check.main(
                [
                    "--procedure",
                    str(escape_proc),
                    "--inputs",
                    str(INPUTS),
                    "--config",
                    str(CONFIG),
                    "--lock",
                    str(LOCK),
                    "--out-dir",
                    str(temp / "out-escape"),
                ]
            ),
            2,
        )

        # 依据：条款：D6-9.1-NO-DEFAULT、D6-9.2-DEFAULT（判定性项无默认）与 9.2 的
        # 依据：条款：CFG-03-JUDGE、CFG-13-JUDGE、D6-9.3-CANNOT、AG-1BIS-NOCONFIG（不设默认值）。
        no_metric = copy.deepcopy(state.config)
        no_metric["CFG-03"].pop("metric")
        check(
            "CFG-03.metric 缺失 → cannot_evaluate",
            pm_caps.compute_deviation(
                {"measurements": [{"period": "P1", "pv": 100, "ev": 80, "ac": 90}]}, no_metric
            )["status"],
            "cannot_evaluate",
        )
        percent_cfg = copy.deepcopy(state.config)
        percent_cfg["CFG-13"] = {"rule": "percent_complete"}
        check(
            "percent_complete 缺失 → cannot_evaluate",
            [
                item["status"]
                for item in pm_caps.run_checks(
                    ["evm.ev_measurement"],
                    {
                        "work_packages": [{"id": "W1", "budget": 100, "status": "in_progress"}],
                        "measurements": [{"period": "P1", "pv": 100, "ev": 0, "ac": 0}],
                    },
                    {"config": percent_cfg, "artifacts": {}},
                )
            ],
            ["cannot_evaluate"],
        )
        no_workdays = copy.deepcopy(state.config)
        no_workdays["CFG-08"].pop("workdays")
        workdays_error = ""
        try:
            pm_config.sample_points("2026-01-05", "2026-01-07", no_workdays)
        except RuntimeError as exc:
            workdays_error = str(exc)
        check("CFG-08.workdays 缺失即拒绝", "workdays" in workdays_error, True)

        # 依据：条款：CFG-04-JUDGE、CFG-06-EXPLICIT（采样口径与基准必须显式，不能由实现猜）
        # 与 9.3；两种采样模式共用同一配置口径。
        sample_cfg = copy.deepcopy(state.config)
        sample_cfg["CFG-04"] = "calendar_day"
        sample_cfg["CFG-07"] = {"unit": "day", "n": 1}
        sample_cfg["CFG-06"] = "workday"
        workday_points = [point["at"][:10] for point in pm_config.sample_points("2026-01-05", "2026-01-11", sample_cfg)["points"]]
        sample_cfg["CFG-06"] = "calendar"
        calendar_points = [point["at"][:10] for point in pm_config.sample_points("2026-01-05", "2026-01-11", sample_cfg)["points"]]
        check(
            "固定间隔按 workday 排除周末",
            workday_points,
            ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09"],
        )
        check(
            "固定间隔按 calendar 不排除",
            calendar_points,
            ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09", "2026-01-10", "2026-01-11"],
        )
        sample_cfg.pop("CFG-06")
        basis_error = ""
        try:
            pm_config.sample_points("2026-01-05", "2026-01-07", sample_cfg)
        except RuntimeError as exc:
            basis_error = str(exc)
        check("固定间隔缺 CFG-06 即拒绝", "CFG-06" in basis_error, True)

        # 依据：条款：D6-4.3-XCHECKS（工件契约强制 x-checks）与 `pm_schema.py`
        # 文件头“关键字闭集”：未实现关键字出现在任何分支都必须拒绝。
        keyword_errors = []
        for schema in (
            {"type": "object", "properties": {"x": {"type": "string", "format": "email"}}},
            {"type": "array", "items": {"type": "string", "format": "email"}},
        ):
            try:
                pm_schema.validate({}, schema)
            except pm_schema.SchemaError:
                keyword_errors.append(True)
            else:
                keyword_errors.append(False)
        check("未实现关键字在任意分支均拒绝", keyword_errors, [True, True])

        # 批次 0158（T-206）：关键字容器形状在预扫描阶段拒绝，不依赖实例是否触达该分支。
        object_containers = (
            "properties", "definitions", "$defs", "propertyNames", "items", "if", "then", "else",
        )
        list_containers = ("allOf", "anyOf", "oneOf", "required", "enum")
        rejected = []
        for key in object_containers:
            try:
                pm_schema.validate({}, {"type": "object", key: []})
            except pm_schema.SchemaError:
                rejected.append(key)
        check("容器关键字非对象 → SchemaError（8 键）", rejected, list(object_containers))
        rejected = []
        for key in list_containers:
            try:
                pm_schema.validate({}, {"type": "object", key: {}})
            except pm_schema.SchemaError:
                rejected.append(key)
        check("容器关键字非数组 → SchemaError（5 键）", rejected, list(list_containers))
        bad_ap = False
        try:
            pm_schema.validate({}, {"type": "object", "additionalProperties": []})
        except pm_schema.SchemaError:
            bad_ap = True
        check("additionalProperties 非布尔/对象 → SchemaError", bad_ap, True)
        nested = False
        try:
            pm_schema.validate(
                {}, {"type": "object", "$defs": {"x": {"type": "object", "properties": []}}}
            )
        except pm_schema.SchemaError:
            nested = True
        check("嵌套子 schema 的容器形状同样拒绝", nested, True)
        legal = {
            "type": "object",
            "additionalProperties": True,
            "properties": {"a": {"type": "string"}},
            "$defs": {"s": {"type": "string"}},
            "required": ["a"],
            "enum": [{"a": "x"}],
        }
        check("合法容器形状不报错", pm_schema.validate({"a": "x"}, legal), [])

        # 批次 0137：$ref 与同级关键字合取生效（JSON Schema 2020-12）。
        # 旧实现 $ref 分支直接 return，同级 maxLength/enum/required 被静默丢弃。
        ref_schema = {
            "$defs": {
                "s": {"type": "string"},
                "o": {"type": "object", "properties": {"x": {"type": "integer"}}},
            },
            "type": "object",
            "properties": {
                "a": {"$ref": "#/$defs/s", "maxLength": 1},
                "b": {"$ref": "#/$defs/s", "enum": ["ok"]},
                "c": {"$ref": "#/$defs/o", "required": ["x"]},
                "d": {"$ref": "#/$defs/s", "maxLength": 8},
            },
        }
        check(
            "$ref 同级 maxLength 违反 → 报错",
            [e["kind"] for e in pm_schema.validate({"a": "xxxx"}, ref_schema)],
            ["maxLength"],
        )
        check(
            "$ref 同级 enum 违反 → 报错",
            [e["kind"] for e in pm_schema.validate({"b": "no"}, ref_schema)],
            ["enum"],
        )
        check(
            "$ref 同级 required 违反 → 报错",
            [e["kind"] for e in pm_schema.validate({"c": {}}, ref_schema)],
            ["required"],
        )
        check("$ref 与同级都通过 → 不报", pm_schema.validate({"d": "ok"}, ref_schema), [])

        # 依据：条款：D6-9.4-DIGEST、D6-9.4-ITEM（逐项摘要用于可比性）与
        # 批次 0097 外复核一：整体摘要之外，逐项摘要的单条/缺项/加塞/换序都必须拦。
        base_items = read(INPUTS / "schedule.json")["config_ref"]["item_digests"]
        items_cases = {
            "单条篡改": dict(
                base_items,
                **{sorted(base_items)[0]: "0" * 64},
            ),
            "删除一条": {key: base_items[key] for key in sorted(base_items)[1:]},
            "新增一条": dict(base_items, **{"CFG-99": "0" * 64}),
            "调换顺序": dict(reversed(list(base_items.items()))),
        }
        expected_items_codes = {
            "单条篡改": 1,
            "删除一条": 1,
            "新增一条": 2,
            # 键序不计入合规：JSON 对象无序，纯调换顺序仍是同一快照。
            "调换顺序": 0,
        }
        for label, items in items_cases.items():
            artifact = mutate(
                INPUTS / "schedule.json",
                temp / f"schedule-items-{label}.json",
                lambda body, value=items: body["config_ref"].__setitem__("item_digests", value),
            )
            check(
                f"工件逐项摘要{label} → {expected_items_codes[label]}",
                pm_check.validate_artifact(read(artifact), state)["exit_code"],
                expected_items_codes[label],
            )

        # 依据：条款：D6-9.4-ITEM、D6-9.3-CANNOT（配置层不可判定不得被工件违规掩盖）
        degraded_cfg = mutate(
            CONFIG,
            temp / "config-degraded.json",
            lambda body: body["config"].pop("CFG-01"),
        )
        degraded_state = pm_config.evaluate(degraded_cfg, None)
        merged_items = {
            key: value
            for key, value in read(INPUTS / "schedule.json")["config_ref"]["item_digests"].items()
            if key != "CFG-01"
        }
        merged_items["CFG-04"] = "0" * 64
        merged_artifact = mutate(
            INPUTS / "schedule.json",
            temp / "schedule-merged.json",
            lambda body: body["config_ref"].__setitem__("item_digests", merged_items),
        )
        check(
            "逐项摘要违规与配置不可判定合并 → 3",
            pm_check.validate_artifact(read(merged_artifact), degraded_state)["exit_code"],
            3,
        )

        # 依据：条款：D6-4.3-OPS（render 属闭集算子）；模板不可读属解释器资源问题（4），路径越界属输入不合法（2），出处为 GAP_LEDGER.md 外复核派生条；
        # 模板路径越出模板目录属输入不合法（2）。
        template_root = temp / "templates"
        template_root.mkdir()
        (template_root / "bad.md").write_bytes(b"\xff\xfe\x00")
        (template_root / "ok.md").write_text("{{payload}}", encoding="utf-8")
        original_template_dir = pm_check.TEMPLATE_DIR
        pm_check.TEMPLATE_DIR = template_root
        try:
            render_proc = procedure(
                "procedure-template.json",
                [{"id": "S1", "op": "render", "template": "bad.md", "input": "audit.json", "out": "x.md"}],
            )
            check(
                "非 UTF-8 模板 → 4",
                pm_check.main(
                    [
                        "--procedure",
                        str(render_proc),
                        "--inputs",
                        str(INPUTS),
                        "--config",
                        str(CONFIG),
                        "--lock",
                        str(LOCK),
                        "--out-dir",
                        str(temp / "out-template"),
                    ]
                ),
                4,
            )
            for label, name in (
                ("绝对路径", str(template_root / "ok.md")),
                ("上跳目录", "../ok.md"),
            ):
                render_proc.write_text(
                    json.dumps(
                        {
                            "procedure": "procedure-template",
                            "version": 1,
                            "steps": [
                                {
                                    "id": "S1",
                                    "op": "render",
                                    "template": name,
                                    "input": "audit.json",
                                    "out": "x.md",
                                }
                            ],
                        }
                    ),
                    encoding="utf-8",
                )
                check(
                    f"模板{label} → 2",
                    pm_check.main(
                        [
                            "--procedure",
                            str(render_proc),
                            "--inputs",
                            str(INPUTS),
                            "--config",
                            str(CONFIG),
                            "--lock",
                            str(LOCK),
                            "--out-dir",
                            str(temp / "out-template"),
                        ]
                    ),
                    2,
                )
            # 硬链接与模板目录内的普通文件同 inode：仅靠路径前缀拦不住（批次 0099 四）。
            outside = temp / "outside.md"
            outside.write_text("外部内容", encoding="utf-8")
            os.link(outside, template_root / "linked.md")
            render_proc.write_text(
                json.dumps(
                    {
                        "procedure": "procedure-template",
                        "version": 1,
                        "steps": [
                            {
                                "id": "S1",
                                "op": "render",
                                "template": "linked.md",
                                "input": "audit.json",
                                "out": "x.md",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            check(
                "模板为硬链接 → 2",
                pm_check.main(
                    [
                        "--procedure",
                        str(render_proc),
                        "--inputs",
                        str(INPUTS),
                        "--config",
                        str(CONFIG),
                        "--lock",
                        str(LOCK),
                        "--out-dir",
                        str(temp / "out-template"),
                    ]
                ),
                2,
            )
            check("硬链接内容未被写出", not (temp / "out-template" / "x.md").exists(), True)
        finally:
            pm_check.TEMPLATE_DIR = original_template_dir

        # 依据：条款：D6-9.1-NO-DEFAULT、D6-9.2-DEFAULT、D6-8.3-RG10（判定性项无默认；偏差阈值 CAP-16）与 9.2
        # CFG-01/CFG-03/CFG-13 行；批次 0097 外复核三。
        lagless = read(INPUTS / "schedule.json")
        for dep in lagless["data"]["dependencies"]:
            dep.pop("lag", None)
        check(
            "依赖缺 lag → cannot_evaluate",
            pm_caps.compute_cpm(lagless["data"])["status"],
            "cannot_evaluate",
        )
        no_dimension_cfg = {key: value for key, value in state.config.items() if key != "CFG-01"}
        check(
            "缺 CFG-01 的 deviation.dimensions → cannot_evaluate",
            [
                item["status"]
                for item in pm_caps.run_checks(
                    ["deviation.dimensions"],
                    {"work_packages": []},
                    {"config": no_dimension_cfg, "artifacts": {}},
                )
            ],
            ["cannot_evaluate"],
        )
        no_metric_cfg = {key: value for key, value in state.config.items() if key != "CFG-03"}
        check(
            "缺 CFG-03 的 deviation.custom_metric → cannot_evaluate",
            [
                item["status"]
                for item in pm_caps.run_checks(
                    ["deviation.custom_metric"],
                    {"work_packages": []},
                    {"config": no_metric_cfg, "artifacts": {}},
                )
            ],
            ["cannot_evaluate"],
        )
        empty_rule, empty_reason = pm_caps._ev_rule({"CFG-13": {}})
        check("CFG-13 缺 rule → 无规则且有理由", (empty_rule, bool(empty_reason)), (None, True))

        # 依据：条款：D6-9.3-CANNOT（缺配置即不可判定，不得按乘积评分或抛异常）
        no_band_cfg = {key: value for key, value in state.config.items() if key != "CFG-14"}
        check(
            "缺 CFG-14 的风险排序 → cannot_evaluate",
            pm_caps.compute_risk(read(INPUTS / "risk.json")["data"], no_band_cfg)["status"],
            "cannot_evaluate",
        )
        no_status_cfg = {
            key: value
            for key, value in state.config.items()
            if key not in ("CFG-04", "CFG-06", "CFG-08")
        }
        check(
            "缺 CFG-04/06/08 的状态采集 → cannot_evaluate",
            pm_caps.compute_status(read(INPUTS / "status.json")["data"], no_status_cfg)["status"],
            "cannot_evaluate",
        )

        print("[解释器不可用]")
        original = pm_check.ARTIFACT_DIR
        pm_check.ARTIFACT_DIR = Path("/nonexistent/artifacts")
        try:
            code = pm_check.main(["--artifact", str(INPUTS / "schedule.json")])
        finally:
            pm_check.ARTIFACT_DIR = original
        check("契约目录缺失 → 4", code, 4)

        print("[可复现性]")
        digest_a = pm_caps.compute_cpm(read(INPUTS / "schedule.json")["data"])
        digest_b = pm_caps.compute_cpm(read(INPUTS / "schedule.json")["data"])
        check("CPM 两次结果一致", digest_a, digest_b)
        check(
            "EAC 三法显式",
            pm_caps.compute_evm({**read(INPUTS / "evm.json")["data"], "eac_method": "cpi_spi"}, state.config)["status"],
            "pass",
        )

        # ---- 批次 0273：O3 回归（compute_evm EV=0 除零保护）----
        print("[批次 0273：O3 EV=0 除零保护]")
        o3_data = {"bac": 100, "measurements": [{"period": "P1", "pv": 50, "ev": 0, "ac": 40}]}
        o3_cpi = pm_caps.compute_evm({**o3_data, "eac_method": "cpi"}, state.config)
        check(
            "O3① cpi 法 EV=0 → cannot_evaluate（不抛异常）",
            (o3_cpi.get("status"), o3_cpi.get("detail")),
            ("cannot_evaluate", "P1 的 CPI 为 0，EAC（cpi 法）无法计算"),
        )
        o3_cpi_spi = pm_caps.compute_evm({**o3_data, "eac_method": "cpi_spi"}, state.config)
        check(
            "O3② cpi_spi 法 EV=0 → cannot_evaluate（不抛异常）",
            (o3_cpi_spi.get("status"), o3_cpi_spi.get("detail")),
            ("cannot_evaluate", "P1 的 CPI 或 SPI 为 0，EAC（cpi_spi 法）无法计算"),
        )
        o3_atypical = pm_caps.compute_evm({**o3_data, "eac_method": "atypical"}, state.config)
        check(
            "O3③ atypical 法 EV=0 仍 pass 且 eac=140.0",
            (o3_atypical["status"], o3_atypical["rows"][0]["eac"]),
            ("pass", 140.0),
        )
        check(
            "O3④ evm.formulas EV=0 cpi → cannot_evaluate 条目（detail 一致）",
            [
                (f["status"], f["detail"])
                for f in pm_caps.run_checks(
                    ["evm.formulas"],
                    {**o3_data, "eac_method": "cpi"},
                    {"config": state.config, "artifacts": {}},
                )
            ],
            [("cannot_evaluate", "P1 的 CPI 为 0，EAC（cpi 法）无法计算")],
        )

        # ---- 第八批复核修复（§2.2/2.3/2.4/2.5/2.7/3.1/3.2）----
        print("[第八批：锁的反向差集]")
        lock_extra = mutate(
            LOCK,
            temp / "lock-extra.json",
            lambda b: b["item_digests"].update({"CFG-07": b["item_digests"]["CFG-05"]}),
        )
        check("锁多 CFG-07 → 1", pm_config.evaluate(CONFIG, lock_extra).exit_code, 1)
        cfg_missing = mutate(
            CONFIG, temp / "cfg-missing.json", lambda b: b["config"].pop("CFG-13")
        )
        st_missing = pm_config.evaluate(cfg_missing, LOCK)
        check("配置删 CFG-13（锁不动）→ 1", st_missing.exit_code, 1)
        check(
            "反向差集 finding 点名多余项",
            any(
                "含配置没有的项" in f["detail"] and "CFG-13" in f["detail"]
                for f in st_missing.findings
            ),
            True,
        )

        print("[第八批：币种类别判据；第九批 D-1 更正：越界=1 / 缺失=3]")
        risk_alien = copy.deepcopy(read(INPUTS / "risk.json"))
        risk_alien["data"]["risks"][0]["category"] = "alien"
        check(
            "未登记风险类别 → violation（三档通则：越界=1）",
            [
                f["status"]
                for f in pm_caps.run_checks(
                    ["risk.category_registered"],
                    risk_alien["data"],
                    {"config": state.config, "artifacts": {}},
                )
            ],
            ["violation"],
        )
        risk_nocat = copy.deepcopy(read(INPUTS / "risk.json"))
        risk_nocat["data"]["risks"][0].pop("category")
        check(
            "category 缺失 → cannot_evaluate（三档通则：缺失=3）",
            [
                f["status"]
                for f in pm_caps.run_checks(
                    ["risk.category_registered"],
                    risk_nocat["data"],
                    {"config": state.config, "artifacts": {}},
                )
            ],
            ["cannot_evaluate"],
        )
        risk_ext = copy.deepcopy(read(INPUTS / "risk.json"))
        risk_ext["data"]["risks"][0]["category"] = "alien"
        cfg_ext = {
            **state.config,
            "CFG-18": {
                "extensions": [
                    {"category": "alien", "maps_to": "technical", "reason": "项目参数，取值域归配置"}
                ]
            },
        }
        check(
            "CFG-18 已映射类别 → pass（越界以登记集合为准）",
            [
                f["status"]
                for f in pm_caps.run_checks(
                    ["risk.category_registered"],
                    risk_ext["data"],
                    {"config": cfg_ext, "artifacts": {}},
                )
            ],
            ["pass"],
        )
        budget_data = read(INPUTS / "budget.json")["data"]
        ctx_budget = {"config": state.config, "artifacts": {}}
        check(
            "budget.currency_match 委托唯一实现",
            pm_caps._check_budget_currency(budget_data, ctx_budget),
            pm_caps._check_currency("budget.currency_match", budget_data, ctx_budget),
        )
        budget_nocur = copy.deepcopy(budget_data)
        budget_nocur.pop("currency", None)
        check(
            "币种缺失 → cannot_evaluate（缺失=3，与类别同档）",
            [f["status"] for f in pm_caps._check_budget_currency(budget_nocur, ctx_budget)],
            ["cannot_evaluate"],
        )
        budget_badcur = copy.deepcopy(budget_data)
        budget_badcur["currency"] = "ZZZ"
        check(
            "币种越界 → violation（越界=1，与类别同档）",
            [f["status"] for f in pm_caps._check_budget_currency(budget_badcur, ctx_budget)],
            ["violation"],
        )

        print("[批次 0343：T-157 RG-07/RG-08 机械判据]")

        def wbs_conflict(body: dict) -> None:
            body["data"]["work_packages"][1]["wbs_ref"] = "WP1"

        wbs_case = mutate(INPUTS / "budget.json", temp / "budget-wbs.json", wbs_conflict)
        check(
            "RG-07 同一 WBS 跨两个科目 → 1",
            pm_check.validate_artifact(read(wbs_case), state)["exit_code"],
            1,
        )

        def wbs_single(body: dict) -> None:
            body["data"]["work_packages"][1]["wbs_ref"] = "WP1"
            body["data"]["work_packages"][1]["account_code"] = "1100"

        wbs_ok = mutate(INPUTS / "budget.json", temp / "budget-wbs-ok.json", wbs_single)
        check(
            "RG-07 同一 WBS 归同一科目 → 0",
            pm_check.validate_artifact(read(wbs_ok), state)["exit_code"],
            0,
        )

        print("[批次 0352：RG-07 WBS 工件与成本交叉判据]")

        def wbs_instance() -> dict:
            body = copy.deepcopy(read(INPUTS / "budget.json"))
            body["artifact_type"] = "wbs"
            body["provenance"] = {"wbs.nodes": "input:wbs-input.json#/nodes"}
            body["data"] = {
                "nodes": [
                    {"id": "W0", "parent_ref": None, "budget": 10000},
                    {"id": "WP1", "parent_ref": "W0", "budget": 5000, "account_code": "1100"},
                    {"id": "WP2", "parent_ref": "W0", "budget": 3000, "account_code": "2100"},
                    {"id": "WP3", "parent_ref": "W0", "budget": 2000, "account_code": "1100"},
                ]
            }
            return body

        wbs_checks = [
            "wbs.structure",
            "wbs.account_mapping",
            "wbs.children_conserved",
        ]
        ctx_wbs = {"config": state.config, "artifacts": {"cost_budget": budget_data}}

        def wbs_statuses(body: dict, ctx: dict | None = None) -> list[str]:
            active = ctx or ctx_wbs
            return [
                f["status"]
                for f in pm_caps.run_checks(wbs_checks, body["data"], active)
            ]

        def wbs_cross(body: dict, budget: dict | None = None, ctx: dict | None = None):
            active = ctx or {
                "config": state.config,
                "artifacts": {"cost_budget": budget or budget_data, "wbs": body["data"]},
            }
            return pm_caps.run_checks(
                ["budget.wbs_reconciliation"], budget or budget_data, active
            )

        wbs_body = wbs_instance()
        check(
            "WBS 正例三项检查全 pass",
            wbs_statuses(wbs_body),
            ["pass", "pass", "pass"],
        )
        check(
            "WBS 单工件正例 → 0",
            pm_check.validate_artifact(wbs_body, state)["exit_code"],
            0,
        )
        check(
            "WBS 预算—成本交叉正例 → pass",
            [f["status"] for f in wbs_cross(wbs_body)],
            ["pass"],
        )
        check(
            "预算无 WBS 工件时保持原判 → pass",
            [
                f["status"]
                for f in pm_caps.run_checks(
                    ["budget.wbs_reconciliation"], budget_data, ctx_budget
                )
            ],
            ["pass"],
        )
        wbs_bad_shape = copy.deepcopy(wbs_body)
        wbs_bad_shape["data"]["nodes"][1].pop("parent_ref")
        check(
            "WBS 缺 parent_ref → 2（契约结构违规）",
            pm_check.validate_artifact(wbs_bad_shape, state)["exit_code"],
            2,
        )
        wbs_dup = copy.deepcopy(wbs_body)
        wbs_dup["data"]["nodes"][2]["id"] = "WP1"
        check(
            "WBS 节点 id 重复 → structure violation",
            wbs_statuses(wbs_dup)[0],
            "violation",
        )
        check(
            "WBS 结构违规单验 → 1",
            pm_check.validate_artifact(wbs_dup, state)["exit_code"],
            1,
        )
        wbs_missing_parent = copy.deepcopy(wbs_body)
        wbs_missing_parent["data"]["nodes"][3]["parent_ref"] = "W9"
        check(
            "WBS 父节点未定义 → structure violation",
            wbs_statuses(wbs_missing_parent)[0],
            "violation",
        )
        wbs_no_root = copy.deepcopy(wbs_body)
        wbs_no_root["data"]["nodes"][0]["parent_ref"] = "WP3"
        check(
            "WBS 无根节点 → structure violation",
            wbs_statuses(wbs_no_root)[0],
            "violation",
        )
        wbs_missing_leaf_account = copy.deepcopy(wbs_body)
        wbs_missing_leaf_account["data"]["nodes"][2].pop("account_code")
        missing_account_findings = pm_caps.run_checks(
            wbs_checks, wbs_missing_leaf_account["data"], ctx_wbs
        )
        check(
            "WBS 叶子缺 account_code → account_mapping violation（其余两项 pass）",
            [
                (f["status"], "未声明 account_code" in f["detail"])
                for f in missing_account_findings
            ],
            [("pass", False), ("violation", True), ("pass", False)],
        )
        wbs_unreachable = copy.deepcopy(wbs_body)
        wbs_unreachable["data"]["nodes"][1]["parent_ref"] = "WP2"
        wbs_unreachable["data"]["nodes"][2]["parent_ref"] = "WP1"
        unreachable_findings = pm_caps.run_checks(
            ["wbs.structure"], wbs_unreachable["data"], ctx_wbs
        )
        check(
            "WBS 从根不可达/成环 → structure violation（命中不可达分支）",
            [
                (f["status"], "从根不可达" in f["detail"])
                for f in unreachable_findings
            ],
            [("violation", True)],
        )
        wbs_unreg = copy.deepcopy(wbs_body)
        wbs_unreg["data"]["nodes"][2]["account_code"] = "9999"
        check(
            "WBS 叶子科目未登记 CFG-15 → account_mapping violation",
            wbs_statuses(wbs_unreg)[1],
            "violation",
        )
        wbs_internal_account = copy.deepcopy(wbs_body)
        wbs_internal_account["data"]["nodes"][0]["account_code"] = "1000"
        check(
            "WBS 非叶子声明科目 → account_mapping violation",
            wbs_statuses(wbs_internal_account)[1],
            "violation",
        )
        wbs_root_bad = copy.deepcopy(wbs_body)
        wbs_root_bad["data"]["nodes"][0]["budget"] = 11000
        check(
            "WBS 父预算≠子节点之和 → children_conserved violation",
            wbs_statuses(wbs_root_bad)[2],
            "violation",
        )
        wbs_leaf_bad = copy.deepcopy(wbs_body)
        wbs_leaf_bad["data"]["nodes"][0]["budget"] = 11000
        wbs_leaf_bad["data"]["nodes"][1]["budget"] = 6000
        check(
            "WBS 叶子预算≠工作包合计 → 预算交叉 violation",
            [f["status"] for f in wbs_cross(wbs_leaf_bad)],
            ["violation"],
        )
        wbs_leaf_budget_bad = copy.deepcopy(wbs_body)
        wbs_leaf_budget_bad["data"]["nodes"][1]["budget"] = 6000
        wbs_leaf_budget_bad["data"]["nodes"][3]["budget"] = 1000
        check(
            "WBS 叶子声明预算≠工作包合计（单因子隔离）→ 预算交叉 violation",
            (
                wbs_statuses(wbs_leaf_budget_bad),
                [f["status"] for f in wbs_cross(wbs_leaf_budget_bad)],
            ),
            (["pass", "pass", "pass"], ["violation"]),
        )
        budget_root_bad = copy.deepcopy(budget_data)
        budget_root_bad["work_packages"].append(
            {
                "id": "WP4",
                "wbs_ref": "WP1",
                "account_code": "1100",
                "amount": 500,
                "periods": [],
            }
        )
        # 新增工作包并同步叶预算，叶子预算与科目上卷均平，仅根预算未更新；
        # 本用例只调用 budget.wbs_reconciliation，不调用 wbs.children_conserved。
        wbs_root_budget_bad = copy.deepcopy(wbs_body)
        wbs_root_budget_bad["data"]["nodes"][1]["budget"] = 5500
        check(
            "WBS 根预算≠工作包总额（单因子隔离）→ 预算交叉 violation",
            [
                (f["status"], "根预算" in f["detail"])
                for f in wbs_cross(wbs_root_budget_bad, budget_root_bad)
            ],
            [("violation", True)],
        )
        wbs_code_bad = copy.deepcopy(wbs_body)
        wbs_code_bad["data"]["nodes"][2]["account_code"] = "1100"
        check(
            "WBS 叶子科目≠工作包科目 → 预算交叉 violation",
            [f["status"] for f in wbs_cross(wbs_code_bad)],
            ["violation"],
        )
        budget_extra = copy.deepcopy(budget_data)
        budget_extra["work_packages"].append(
            {
                "id": "WP4",
                "wbs_ref": "W9",
                "account_code": "1100",
                "amount": 100,
                "periods": [],
            }
        )
        check(
            "预算工作包引用未定义 WBS 节点 → 预算交叉 violation",
            [f["status"] for f in wbs_cross(wbs_body, budget_extra)],
            ["violation"],
        )
        wbs_no_config = {
            "config": {k: v for k, v in state.config.items() if k != "CFG-15"},
            "artifacts": {"cost_budget": budget_data, "wbs": wbs_body["data"]},
        }
        check(
            "WBS 预算交叉缺 CFG-15 → cannot_evaluate",
            [f["status"] for f in wbs_cross(wbs_body, ctx=wbs_no_config)],
            ["cannot_evaluate"],
        )

        def response_flat(body: dict) -> None:
            body["data"]["risks"][0]["residual_score"] = 6

        resp_case = mutate(INPUTS / "risk.json", temp / "risk-response.json", response_flat)
        check(
            "RG-08 已声明应对但残余未低于初始 → 1",
            pm_check.validate_artifact(read(resp_case), state)["exit_code"],
            1,
        )

        matrix_cfg = copy.deepcopy(read(CONFIG))
        matrix_cfg["config"]["CFG-14"]["score_rule"] = "matrix"
        matrix_cfg["config"]["CFG-14"]["matrix"] = [[1, 2, 3], [2, 4, 6], [3, 6, 9]]
        matrix_path = temp / "config-matrix.json"
        write(matrix_path, matrix_cfg)
        matrix_state = pm_config.evaluate(matrix_path, None)
        check("CFG-14 matrix 表结构合法 → 0", matrix_state.exit_code, 0)

        def with_config_ref(body: dict) -> None:
            body["config_ref"]["config_digest"] = matrix_state.snapshot["config_digest"]
            body["config_ref"]["item_digests"] = matrix_state.snapshot["item_digests"]

        matrix_risk = mutate(INPUTS / "risk.json", temp / "risk-matrix.json", with_config_ref)
        check(
            "矩阵评分下风险登记册通过（R-001 6→4、R-003 9→6）",
            pm_check.validate_artifact(read(matrix_risk), matrix_state)["exit_code"],
            0,
        )

        def matrix_flat(body: dict) -> None:
            with_config_ref(body)
            body["data"]["risks"][0]["residual_score"] = 6

        matrix_bad = mutate(INPUTS / "risk.json", temp / "risk-matrix-flat.json", matrix_flat)
        check(
            "矩阵评分下残余未低于初始 → 1",
            pm_check.validate_artifact(read(matrix_bad), matrix_state)["exit_code"],
            1,
        )

        no_matrix_cfg = copy.deepcopy(matrix_cfg)
        no_matrix_cfg["config"]["CFG-14"].pop("matrix")
        no_matrix_path = temp / "config-matrix-absent.json"
        write(no_matrix_path, no_matrix_cfg)
        no_matrix_state = pm_config.evaluate(no_matrix_path, None)

        def with_no_matrix_ref(body: dict) -> None:
            body["config_ref"]["config_digest"] = no_matrix_state.snapshot["config_digest"]
            body["config_ref"]["item_digests"] = no_matrix_state.snapshot["item_digests"]

        no_matrix_risk = mutate(
            INPUTS / "risk.json", temp / "risk-matrix-absent.json", with_no_matrix_ref
        )
        check(
            "score_rule=matrix 缺矩阵表 → 3（无法判定，不猜）",
            pm_check.validate_artifact(read(no_matrix_risk), no_matrix_state)["exit_code"],
            3,
        )

        bad_matrix_cfg = copy.deepcopy(matrix_cfg)
        bad_matrix_cfg["config"]["CFG-14"]["matrix"] = [[1, 2, 3], [2, 4, 6]]
        bad_matrix_path = temp / "config-matrix-shape.json"
        write(bad_matrix_path, bad_matrix_cfg)
        check(
            "CFG-14 matrix 行数不符刻度 → 2",
            pm_config.evaluate(bad_matrix_path, None).exit_code,
            2,
        )

        print("[第八批：配置不可用]")
        check(
            "配置路径不存在 → 3",
            pm_config.evaluate(temp / "no-such-config.json", LOCK).exit_code,
            3,
        )
        check("配置路径为目录 → 3", pm_config.evaluate(temp, LOCK).exit_code, 3)
        check(
            "pm_check 配置路径不存在 → 3（不抛栈）",
            pm_check.main(
                [
                    "--artifact",
                    str(INPUTS / "budget.json"),
                    "--config",
                    str(temp / "no-such-config.json"),
                    "--lock",
                    str(LOCK),
                ]
            ),
            3,
        )
        check(
            "pm_check 配置路径为目录 → 3",
            pm_check.main(
                [
                    "--artifact",
                    str(INPUTS / "budget.json"),
                    "--config",
                    str(temp),
                    "--lock",
                    str(LOCK),
                ]
            ),
            3,
        )
        check(
            "pm_check 锁路径不存在 → 3（兜底，不抛栈）",
            pm_check.main(
                [
                    "--artifact",
                    str(INPUTS / "budget.json"),
                    "--config",
                    str(CONFIG),
                    "--lock",
                    str(temp / "no-such-lock.json"),
                ]
            ),
            3,
        )

        print("[第八批：x-core-categories 注解]")
        original_artifact_dir = pm_check.ARTIFACT_DIR
        variant_dir = temp / "artifact-variants"
        shutil.copytree(original_artifact_dir, variant_dir)
        risk_schema_path = variant_dir / "risk-register.schema.json"
        try:
            pm_check.ARTIFACT_DIR = variant_dir
            check(
                "合法 x-core-categories 不误报",
                isinstance(pm_check._schema_cache(), dict),
                True,
            )
            variant = read(risk_schema_path)
            variant["x-core-categories"] = list(config_codes.CORE_RISK_CATEGORIES) + ["alien"]
            write(risk_schema_path, variant)
            try:
                pm_check._schema_cache()
                drifted = False
            except pm_check.RuntimeBroken:
                drifted = True
            check("x-core-categories 漂移 → RuntimeBroken", drifted, True)
            variant = read(risk_schema_path)
            variant.pop("x-core-categories")
            variant["x-unknown-annotation"] = True
            write(risk_schema_path, variant)
            try:
                pm_schema.validate({}, variant)
                unknown_rejected = False
            except pm_schema.SchemaError:
                unknown_rejected = True
            check("未知 x-* → SchemaError", unknown_rejected, True)
        finally:
            pm_check.ARTIFACT_DIR = original_artifact_dir

        # 上限经用户裁定恢复为「项目参数＋推导」（PREDICATION_RULINGS §1），
        # 边界正反例证明上限生效；pattern 已移除，非旧 pattern 形状但非空≤20 的类别合法。
        print("[第八批：项目参数上限边界]")

        def cfg18(category):
            return {
                "CFG-18": {
                    "extensions": [
                        {"category": category, "maps_to": "technical", "reason": "项目参数，取值域归配置"}
                    ]
                }
            }

        big = mutate(
            CONFIG, temp / "cfg-big.json", lambda b: b["config"].update({"CFG-17": 365000})
        )
        check("CFG-17=365000 合法（上限边界）", pm_config.evaluate(big, None).exit_code, 0)
        over = mutate(
            CONFIG, temp / "cfg-over.json", lambda b: b["config"].update({"CFG-17": 365001})
        )
        check("CFG-17=365001 → 2（上限生效）", pm_config.evaluate(over, None).exit_code, 2)
        many = mutate(
            CONFIG,
            temp / "cfg-many.json",
            lambda b: b["config"]["CFG-16"].update(
                {"currencies": ["CNY"] + [f"X{c}{d}" for c in "AB" for d in "ABCDEFGHIJ"]}
            ),
        )
        check("CFG-16 21 个币种 → 2（上限生效）", pm_config.evaluate(many, None).exit_code, 2)
        ext20 = mutate(
            CONFIG, temp / "cfg-ext20.json", lambda b: b["config"].update(cfg18("cat_twenty_chars_abc"))
        )
        check("CFG-18 类别 20 字符合法（上限边界）", pm_config.evaluate(ext20, None).exit_code, 0)
        ext21 = mutate(
            CONFIG, temp / "cfg-ext21.json", lambda b: b["config"].update(cfg18("cat_twenty_chars_abcd"))
        )
        check("CFG-18 类别 21 字符 → 2（上限生效）", pm_config.evaluate(ext21, None).exit_code, 2)
        extpat = mutate(
            CONFIG, temp / "cfg-extpat.json", lambda b: b["config"].update(cfg18("Bad-Name!"))
        )
        check("CFG-18 类别 pattern 已移除（非旧形状合法）", pm_config.evaluate(extpat, None).exit_code, 0)

        print("[第八批：单工件别名与去重]")
        evm_bad = copy.deepcopy(read(INPUTS / "evm.json"))
        evm_bad["data"]["bac"] = evm_bad["data"]["bac"] + 1000
        captured: dict = {}
        original_run_checks = pm_caps.run_checks

        def capture(checks, data, ctx):
            captured.update(ctx)
            return original_run_checks(checks, data, ctx)

        pm_caps.run_checks = capture
        try:
            pm_check.validate_artifact(evm_bad, state)
        finally:
            pm_caps.run_checks = original_run_checks
        check(
            "单工件 ctx 建立下划线别名",
            "evm_record" in captured.get("artifacts", {}),
            True,
        )
        bac_findings = original_run_checks(
            ["budget.total_conserved"], budget_data, captured
        )
        check(
            "单工件 ctx 跑到 EVM bac 对照分支",
            any(
                f["status"] == "violation" and "BAC" in f["detail"] for f in bac_findings
            ),
            True,
        )
        bad17 = mutate(
            CONFIG, temp / "cfg-bad17.json", lambda b: b["config"].update({"CFG-17": "abc"})
        )
        st17 = pm_config.evaluate(bad17, LOCK)
        check(
            "CFG-17='abc' 类型错误只报一条",
            sum(1 for f in st17.findings if "应为 integer" in f["detail"]),
            1,
        )

        # ── 第五十七轮：G-023 P1 跨工件对照的币种前置（批次 0184）──
        print("[第五十七轮：G-023 币种前置]")

        def budget_vs_evm(evm_data: dict) -> list[str]:
            return [
                item["status"]
                for item in pm_caps.run_checks(
                    ["budget.total_conserved"],
                    budget_data,
                    {"config": state.config, "artifacts": {"evm_record": evm_data}},
                )
            ]

        evm_usd = copy.deepcopy(read(INPUTS / "evm.json")["data"])
        evm_usd["currency"] = "USD"
        check(
            "N1 跨币种等额 → cannot_evaluate（等额也不得 pass）",
            budget_vs_evm(evm_usd),
            ["cannot_evaluate"],
        )
        evm_nocur = copy.deepcopy(read(INPUTS / "evm.json")["data"])
        evm_nocur.pop("currency", None)
        check(
            "N2 挣值工件缺 currency → cannot_evaluate",
            budget_vs_evm(evm_nocur),
            ["cannot_evaluate"],
        )
        evm_zzz = copy.deepcopy(read(INPUTS / "evm.json")["data"])
        evm_zzz["currency"] = "ZZZ"
        check(
            "N3 挣值工件币种不在 CFG-16.currencies → violation",
            budget_vs_evm(evm_zzz),
            ["violation"],
        )
        check(
            "N4 同币种不等额仍 violation（数值比较未被前置跳过）",
            budget_vs_evm(evm_bad["data"]),
            ["violation"],
        )

        # ── 第九批 D-5：配置不可用同错同码（缺失 3 / 不可解析 2 / 程序自身 4）──
        print("[第九批：D-5 配置不可用同错同码]")
        missing_cfg = temp / "no-such-config.json"
        check(
            "pm_config 缺失配置 → 3",
            pm_config.main(["--check", str(missing_cfg)]),
            3,
        )
        check(
            "pm_check 同一缺失配置 → 3",
            pm_check.main(
                ["--artifact", str(INPUTS / "budget.json"), "--config", str(missing_cfg)]
            ),
            3,
        )
        bad_cfg = temp / "bad-config.json"
        bad_cfg.write_text("{ 这不是 JSON", encoding="utf-8")
        check("pm_config 配置不可解析 → 2", pm_config.main(["--check", str(bad_cfg)]), 2)
        check(
            "pm_check 同一不可解析配置 → 2",
            pm_check.main(
                ["--artifact", str(INPUTS / "budget.json"), "--config", str(bad_cfg)]
            ),
            2,
        )
        bad_lock = temp / "bad-lock.json"
        bad_lock.write_text("{ 坏锁", encoding="utf-8")
        check(
            "pm_config 锁不可解析 → 2",
            pm_config.main(["--check", str(CONFIG), "--lock", str(bad_lock)]),
            2,
        )
        # 程序自身 schema 不可用 → 4（证明 4 没被清空，且与输入无关）
        orig_load_schema = pm_config.load_schema

        def _broken_schema(path):
            raise pm_config.ConfigUnavailable("schema 自身漂移（模拟）")

        pm_config.load_schema = _broken_schema
        try:
            check(
                "pm_config 程序自身 schema 不可用 → 4",
                pm_config.main(["--check", str(CONFIG)]),
                4,
            )
            check(
                "pm_check 程序自身 schema 不可用 → 4",
                pm_check.main(
                    ["--artifact", str(INPUTS / "budget.json"), "--config", str(CONFIG)]
                ),
                4,
            )
        finally:
            pm_config.load_schema = orig_load_schema

        # 批次 0137：内核 SchemaError（程序自带 schema 结构坏）→ 4，
        # 不得落入通用异常混码 1。坏 schema 放临时目录，经 load_schema 注入。
        bad_schema = temp / "bad-schema.json"
        write(
            bad_schema,
            {"type": "object", "properties": {"config": {"type": "object", "format": "email"}}},
        )
        orig_load_schema_bad = pm_config.load_schema
        pm_config.load_schema = lambda path: read(bad_schema)
        try:
            try:
                rc_schema_error = pm_config.main(["--check", str(CONFIG)])
            except pm_schema.SchemaError:
                rc_schema_error = "SchemaError 未捕获"
            check("pm_config 坏 schema（SchemaError）→ 4", rc_schema_error, 4)
        finally:
            pm_config.load_schema = orig_load_schema_bad

        # ── 批次 0138：非对象输入短路与形状分档（CLI 级，直接断言退出码）──
        # 口径：输入形状错（顶层/config 非对象、锁存在但非对象）→ 2；
        # 程序自带 schema 形状坏（config.type=123、config.properties=[]）→ 4，
        # 与 SchemaError 同口径。执行单 §1.5 的「config.type=123→2」按字面
        # 另补实例级用例：config 对象含未注册键 "type": 123 → 2。
        print("[批次 0138：非对象输入短路与形状分档]")

        def cli_rc(fn):
            # 摘除自证要求对应用例「变红」而不是让测试脚本崩溃。
            try:
                return fn()
            except Exception as exc:  # noqa: BLE001
                return f"未捕获异常 {type(exc).__name__}"

        top_list = temp / "config-top-list.json"
        write(top_list, [])
        check(
            "配置顶层 [] → 2",
            cli_rc(lambda: pm_config.main(["--check", str(top_list)])),
            2,
        )
        top_null = temp / "config-top-null.json"
        top_null.write_text("null", encoding="utf-8")
        check(
            "配置顶层 null → 2",
            cli_rc(lambda: pm_config.main(["--check", str(top_null)])),
            2,
        )
        cfg02_str = mutate(
            CONFIG, temp / "cfg-02-str.json", lambda b: b["config"].__setitem__("CFG-02", "三档")
        )
        check(
            "CFG-02 为字符串 → 2",
            cli_rc(lambda: pm_config.main(["--check", str(cfg02_str)])),
            2,
        )
        inst_type = mutate(
            CONFIG, temp / "cfg-inst-type.json", lambda b: b["config"].__setitem__("type", 123)
        )
        check(
            "实例 config 含未注册键 type=123 → 2",
            cli_rc(lambda: pm_config.main(["--check", str(inst_type)])),
            2,
        )
        lock_null = temp / "lock-null.json"
        lock_null.write_text("null", encoding="utf-8")
        check(
            "锁存在但为 null → 2（不得当作无锁退 0）",
            cli_rc(lambda: pm_config.main(["--check", str(CONFIG), "--lock", str(lock_null)])),
            2,
        )
        real_schema = read(pm_config.SCHEMA_PATH)
        schema_type123 = copy.deepcopy(real_schema)
        schema_type123["properties"]["config"]["type"] = 123
        schema_props_list = copy.deepcopy(real_schema)
        schema_props_list["properties"]["config"]["properties"] = []
        orig_load_schema_138 = pm_config.load_schema
        try:
            pm_config.load_schema = lambda path: copy.deepcopy(schema_type123)
            check(
                "schema config.type=123 → 4",
                cli_rc(lambda: pm_config.main(["--check", str(CONFIG)])),
                4,
            )
            pm_config.load_schema = lambda path: copy.deepcopy(schema_props_list)
            check(
                "schema config.properties=[] → 4",
                cli_rc(lambda: pm_config.main(["--check", str(CONFIG)])),
                4,
            )
        finally:
            pm_config.load_schema = orig_load_schema_138

        # 批次 0137 的 $ref 同级合取只测过内核返回值；此处证明 CLI 把
        # 同级 maxLength 违规映射为 config_invalid → 2（内核语义对 ≠ 出口对）。
        ref_schema = {
            "type": "object",
            "properties": {
                "config": {
                    "type": "object",
                    "properties": {"CFG-01": {"$ref": "#/$defs/x", "maxLength": 1}},
                }
            },
            "$defs": {"x": {"type": "string"}},
        }
        ref_cfg_bad = temp / "cfg-ref-bad.json"
        write(ref_cfg_bad, {"config": {"CFG-01": "xxxx"}})
        ref_cfg_ok = temp / "cfg-ref-ok.json"
        write(ref_cfg_ok, {"config": {"CFG-01": "x"}})
        orig_load_schema_ref = pm_config.load_schema
        pm_config.load_schema = lambda path: copy.deepcopy(ref_schema)
        try:
            check(
                "$ref 同级 maxLength 违规（CLI）→ 2",
                cli_rc(lambda: pm_config.main(["--check", str(ref_cfg_bad)])),
                2,
            )
            # 对照：同一 schema 下合规值不触发 2（缺判定性项 → 3），
            # 证明上面的 2 来自同级约束而非其它路径。
            check(
                "$ref 同级都合规（CLI）不因该约束报 2",
                cli_rc(lambda: pm_config.main(["--check", str(ref_cfg_ok)])),
                3,
            )
        finally:
            pm_config.load_schema = orig_load_schema_ref

        # pm_check 同类出口：工件契约自身形状坏（type: 123）→ 4，不是混码 1。
        bad_art_dir = temp / "artifacts-type123"
        shutil.copytree(ROOT / "runtime/artifacts", bad_art_dir)
        mutate(
            bad_art_dir / "dependency-graph.schema.json",
            bad_art_dir / "dependency-graph.schema.json",
            lambda b: b.__setitem__("type", 123),
        )
        orig_artifact_dir = pm_check.ARTIFACT_DIR
        pm_check.ARTIFACT_DIR = bad_art_dir
        try:
            check(
                "pm_check 工件 schema type:123 → 4",
                cli_rc(
                    lambda: pm_check.main(
                        ["--artifact", str(INPUTS / "schedule.json"), "--config", str(CONFIG), "--lock", str(LOCK)]
                    )
                ),
                4,
            )
        finally:
            pm_check.ARTIFACT_DIR = orig_artifact_dir

        # ── 批次 0140：工件契约关键字容器形状预检（CLI 级，直接断言退出码）──
        # 内核对非对象的 properties/$defs/definitions 静默当空表：properties:[]
        # 滑到 2（全部字段成"未注册字段"），$defs/definitions:[] 甚至假绿 0。
        # validate_artifact 调内核前预检，统一归 4；输入形状坏仍 2，不误伤。
        print("[批次 0140：契约关键字容器形状预检]")
        for container_key in ("properties", "$defs", "definitions"):
            bad_dir = temp / f"artifacts-{container_key.lstrip('$')}-list"
            shutil.copytree(ROOT / "runtime/artifacts", bad_dir)
            mutate(
                bad_dir / "dependency-graph.schema.json",
                bad_dir / "dependency-graph.schema.json",
                lambda b, k=container_key: b.__setitem__(k, []),
            )
            orig_dir_140 = pm_check.ARTIFACT_DIR
            pm_check.ARTIFACT_DIR = bad_dir
            try:
                # 依据：条款：T-F-015-EXIT（契约自身不可用 → 4，不得滑到 2 或假绿 0）
                check(
                    f"工件契约 {container_key}:[] → 4",
                    cli_rc(
                        lambda: pm_check.main(
                            ["--artifact", str(INPUTS / "schedule.json"), "--config", str(CONFIG), "--lock", str(LOCK)]
                        )
                    ),
                    4,
                )
            finally:
                pm_check.ARTIFACT_DIR = orig_dir_140
        # 负对照：契约容器坏时，工件顶层非对象仍 → 2（输入错先于契约预检，不被吞成 4）。
        bad_dir_ctrl = temp / "artifacts-props-list-ctrl"
        shutil.copytree(ROOT / "runtime/artifacts", bad_dir_ctrl)
        mutate(
            bad_dir_ctrl / "dependency-graph.schema.json",
            bad_dir_ctrl / "dependency-graph.schema.json",
            lambda b: b.__setitem__("properties", []),
        )
        orig_dir_140 = pm_check.ARTIFACT_DIR
        pm_check.ARTIFACT_DIR = bad_dir_ctrl
        try:
            check(
                "契约容器坏时工件顶层非对象仍 → 2",
                cli_rc(
                    lambda: pm_check.main(
                        ["--artifact", str(array_artifact), "--config", str(CONFIG), "--lock", str(LOCK)]
                    )
                ),
                2,
            )
        finally:
            pm_check.ARTIFACT_DIR = orig_dir_140

        # 批次 0158（T-206）：形状校验下沉到内核后，嵌套子 schema 的容器形状同样归 4；
        # 顶层的三条 0140 用例仍应保持 4（由内核而非局部预检兜住）。
        for container_key in ("properties", "$defs", "definitions"):
            bad_dir = temp / f"artifacts-nested-{container_key.lstrip('$')}"
            shutil.copytree(ROOT / "runtime/artifacts", bad_dir)
            mutate(
                bad_dir / "dependency-graph.schema.json",
                bad_dir / "dependency-graph.schema.json",
                lambda b, k=container_key: b["properties"]["config_ref"].__setitem__(k, []),
            )
            orig_dir_158 = pm_check.ARTIFACT_DIR
            pm_check.ARTIFACT_DIR = bad_dir
            try:
                check(
                    f"嵌套子 schema {container_key}:[] → 4",
                    cli_rc(
                        lambda: pm_check.main(
                            ["--artifact", str(INPUTS / "schedule.json"), "--config", str(CONFIG), "--lock", str(LOCK)]
                        )
                    ),
                    4,
                )
            finally:
                pm_check.ARTIFACT_DIR = orig_dir_158
        # 负对照：嵌套容器坏时，工件顶层非对象仍 → 2（输入错先于内核扫描）。
        bad_dir_ctrl_158 = temp / "artifacts-nested-props-ctrl"
        shutil.copytree(ROOT / "runtime/artifacts", bad_dir_ctrl_158)
        mutate(
            bad_dir_ctrl_158 / "dependency-graph.schema.json",
            bad_dir_ctrl_158 / "dependency-graph.schema.json",
            lambda b: b["properties"]["config_ref"].__setitem__("properties", []),
        )
        orig_dir_158 = pm_check.ARTIFACT_DIR
        pm_check.ARTIFACT_DIR = bad_dir_ctrl_158
        try:
            check(
                "嵌套容器坏时工件顶层非对象仍 → 2",
                cli_rc(
                    lambda: pm_check.main(
                        ["--artifact", str(array_artifact), "--config", str(CONFIG), "--lock", str(LOCK)]
                    )
                ),
                2,
            )
        finally:
            pm_check.ARTIFACT_DIR = orig_dir_158

        # ── 第九批 D-6：一个错误一条 finding（键=(code, path, kind)）──
        print("[第九批：D-6 一错一条 finding]")
        enum_cfg = mutate(
            CONFIG, temp / "cfg-enum.json", lambda b: b["config"].update({"CFG-04": "alien"})
        )
        st_enum = pm_config.evaluate(enum_cfg, LOCK)
        enum_hits = [
            f
            for f in st_enum.findings
            if f["code"] == "config_invalid"
            and "CFG-04" in f["detail"]
            and ("取值不在" in f["detail"] or "不在允许取值" in f["detail"])
        ]
        check("enum 越界只报一条", len(enum_hits), 1)
        check("enum 越界退出码 2", st_enum.exit_code, 2)
        min_cfg = mutate(
            CONFIG, temp / "cfg-min.json", lambda b: b["config"].update({"CFG-01": []})
        )
        st_min = pm_config.evaluate(min_cfg, LOCK)
        min_hits = [
            f
            for f in st_min.findings
            if f["code"] == "config_invalid" and "CFG-01" in f["detail"] and "至少" in f["detail"]
        ]
        check("minItems 不足只报一条", len(min_hits), 1)
        both_cfg = mutate(
            CONFIG,
            temp / "cfg-both.json",
            lambda b: b["config"].update({"CFG-04": "alien", "CFG-01": []}),
        )
        st_both = pm_config.evaluate(both_cfg, LOCK)
        both_enum = [
            f
            for f in st_both.findings
            if f["code"] == "config_invalid"
            and "CFG-04" in f["detail"]
            and ("取值不在" in f["detail"] or "不在允许取值" in f["detail"])
        ]
        both_min = [
            f
            for f in st_both.findings
            if f["code"] == "config_invalid" and "CFG-01" in f["detail"] and "至少" in f["detail"]
        ]
        # 规则：不同约束关键字（enum vs minItems）＝不同错误，各 1 条，叠加共 2 条。
        check("enum+minItems 叠加：enum 仍 1 条", len(both_enum), 1)
        check("enum+minItems 叠加：minItems 仍 1 条", len(both_min), 1)
        check("enum+minItems 叠加共 2 条", len(both_enum) + len(both_min), 2)

        # ── 第十一批（T-185）：0133 两处回归修复 + 不可解释值统一 3 ──
        print("[第十一批：回归修复与不可解释值档位]")
        # 必修一：值路只遍历在场键，missing＝在场对象必填子字段缺失＝配置不合法 2；
        # 顶层判定性项缺失仍由 config_findings 汇总为 3（RULINGS §11 分界）。
        ext_no_reason = mutate(
            CONFIG,
            temp / "cfg-ext-no-reason.json",
            lambda b: b["config"]["CFG-18"].__setitem__(
                "extensions", [{"category": "vendor", "maps_to": "external"}]
            ),
        )
        check(
            "CFG-18.extensions[0] 缺 reason → 2",
            pm_config.main(["--check", str(ext_no_reason)]),
            2,
        )
        empty16 = mutate(
            CONFIG, temp / "cfg-16-empty.json", lambda b: b["config"].__setitem__("CFG-16", {})
        )
        check("CFG-16 为空对象 → 2", pm_config.main(["--check", str(empty16)]), 2)
        no09 = mutate(
            CONFIG, temp / "cfg-no-09.json", lambda b: b["config"].pop("CFG-09")
        )
        check("顶层缺 CFG-09 → 3", pm_config.main(["--check", str(no09)]), 3)
        alien09 = mutate(
            CONFIG, temp / "cfg-09-alien.json", lambda b: b["config"].__setitem__("CFG-09", "XXX")
        )
        check("CFG-09 不在 CFG-16 集合内 → 2", pm_config.main(["--check", str(alien09)]), 2)

        # T-192：CFG-16/CFG-17 收入判定性必填；缺任一：pm_config --check 与运行时同码 3
        no16 = mutate(
            CONFIG, temp / "cfg-no-16.json", lambda b: b["config"].pop("CFG-16")
        )
        check(
            "顶层缺 CFG-16 → 3（pm_config --check）",
            pm_config.main(["--check", str(no16)]),
            3,
        )
        st_no16 = pm_config.evaluate(no16, None)
        check("顶层缺 CFG-16 → 3（运行时同码）", st_no16.exit_code, 3)
        check(
            "缺 CFG-16 归因 cannot_evaluate",
            any(
                f.get("code") == "cannot_evaluate" and "CFG-16" in f.get("detail", "")
                for f in st_no16.findings
            ),
            True,
        )
        no17 = mutate(
            CONFIG, temp / "cfg-no-17.json", lambda b: b["config"].pop("CFG-17")
        )
        check(
            "顶层缺 CFG-17 → 3（pm_config --check）",
            pm_config.main(["--check", str(no17)]),
            3,
        )
        st_no17 = pm_config.evaluate(no17, None)
        check("顶层缺 CFG-17 → 3（运行时同码）", st_no17.exit_code, 3)
        check(
            "缺 CFG-17 归因 cannot_evaluate",
            any(
                f.get("code") == "cannot_evaluate" and "CFG-17" in f.get("detail", "")
                for f in st_no17.findings
            ),
            True,
        )

        # 必修二：名称来自 --procedure（输入）→ 2，与 --artifact 路同码；
        # 程序自带模板文件不可读（名称合法）→ 4。
        bad_schema = mutate(
            ROOT / "runtime/procedures/schedule_baseline.json",
            temp / "procedure-bad-schema.json",
            lambda b: b["steps"][0].__setitem__("schema", "no-such-contract"),
        )
        check(
            "工序引用未注册契约名 → 2",
            pm_check.main(["--procedure", str(bad_schema), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )
        bad_check = mutate(
            ROOT / "runtime/procedures/schedule_baseline.json",
            temp / "procedure-bad-check.json",
            lambda b: b["steps"][2].__setitem__("checks", ["no.such_check"]),
        )
        check(
            "工序引用未注册检查名 → 2",
            pm_check.main(["--procedure", str(bad_check), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )
        bad_template = mutate(
            ROOT / "runtime/procedures/schedule_baseline.json",
            temp / "procedure-bad-template.json",
            lambda b: b["steps"][4].__setitem__("template", "no-such-template.md"),
        )
        check(
            "模板名未注册（输入坏名字）→ 2",
            pm_check.main(["--procedure", str(bad_template), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK), "--out-dir", str(temp / "out-bt")]),
            2,
        )
        tpl_missing = temp / "templates-missing"
        tpl_missing.mkdir()
        for item in pm_check.TEMPLATE_DIR.iterdir():
            if item.name != "schedule_baseline.md":
                shutil.copy2(item, tpl_missing / item.name)
        orig_tpl = pm_check.TEMPLATE_DIR
        pm_check.TEMPLATE_DIR = tpl_missing
        try:
            check(
                "程序自带模板被移走（名称合法）→ 4",
                pm_check.main(["--procedure", str(ROOT / "runtime/procedures/schedule_baseline.json"), "--inputs", str(INPUTS), "--config", str(CONFIG), "--lock", str(LOCK), "--out-dir", str(temp / "out-tm")]),
                4,
            )
        finally:
            pm_check.TEMPLATE_DIR = orig_tpl

        # 不可解释值统一 3：null/数字/对象/数组/空串不得抛异常，不得判 1。
        def cap_status(check_name: str, data: dict) -> str:
            try:
                findings = pm_caps.run_checks(
                    [check_name], data, {"config": state.config, "artifacts": {}}
                )
                return findings[0]["status"]
            except Exception as exc:  # 异常逃逸本身就是失败，转成可见值
                return f"EXC:{type(exc).__name__}"

        check(
            "category null/123/{}/[] 全部 cannot_evaluate",
            [
                cap_status("risk.category_registered", {"risks": [{"id": "R1", "category": value}]})
                for value in (None, 123, {}, [])
            ],
            ["cannot_evaluate"] * 4,
        )
        check(
            "currency null/空串/123 全部 cannot_evaluate",
            [
                cap_status("budget.currency_match", {"currency": value})
                for value in (None, "", 123)
            ],
            ["cannot_evaluate"] * 3,
        )
        # 端到端以工件 schema 的 2 为准（category 在 required 内且 type=string）：
        # 能力层 3、端到端 2 不是矛盾——schema 先挡下不可解释值（RULINGS §11）。
        null_category = mutate(
            INPUTS / "risk.json",
            temp / "risk-null-category.json",
            lambda b: b["data"]["risks"][0].__setitem__("category", None),
        )
        check(
            "端到端 category=null 以 schema 判 2",
            pm_check.main(["--artifact", str(null_category), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )

        # 既有不一致收口：非 UTF-8 输入＝不可解析 2；程序自带任务目录缺失＝4。
        bad_encoding = temp / "bad-encoding.json"
        bad_encoding.write_bytes(b"\xff\xfe\x00not-utf8")
        check(
            "非 UTF-8 工件 → 2",
            pm_check.main(["--artifact", str(bad_encoding), "--config", str(CONFIG), "--lock", str(LOCK)]),
            2,
        )
        orig_catalog = pm_check.CATALOG
        pm_check.CATALOG = temp / "no-such-catalog.json"
        try:
            check(
                "程序自带任务目录缺失 → 4",
                pm_check.main(["--catalog", "--config", str(CONFIG), "--lock", str(LOCK)]),
                4,
            )
        finally:
            pm_check.CATALOG = orig_catalog

        # 未知键折叠例外：additionalProperties/patternProperties/unknown_key
        # 对同一顶层未注册键是同一事实，按 (code, 归一化路径) 折叠为一条。
        cfg99 = mutate(
            CONFIG, temp / "cfg-99.json", lambda b: b["config"].__setitem__("CFG-99", {"x": 1})
        )
        st99 = pm_config.evaluate(cfg99, None)
        hits99 = [f for f in st99.findings if "CFG-99" in f["detail"]]
        check("未知键 CFG-99 只报一条 finding", len(hits99), 1)
        check("未知键 CFG-99 退出码 2", pm_config.main(["--check", str(cfg99)]), 2)

        print("[D6-v4 运行期语义（批次 0255，执行单 §2.3）]")
        # 依据：D6-v4 裁定 r143（round143-artifacts/pm-ruling-d6v4.md）H1。

        def d6v4_violation_unsupported(body: dict) -> None:
            body["data"]["risks"][0]["residual_score"] = 9
            body["unsupported"] = ["对残余分判定的质疑"]

        d6v4_case1 = mutate(INPUTS / "risk.json", temp / "d6v4-1.json", d6v4_violation_unsupported)
        d6v4_case1_result = pm_check.validate_artifact(read(d6v4_case1), state)
        check(
            "D6-v4① violation + unsupported → 1 且保留 excluded 标记",
            (
                d6v4_case1_result["exit_code"],
                [f.get("aggregation") for f in d6v4_case1_result["findings"]
                 if f["check"] == "artifact.unsupported"],
            ),
            (1, ["excluded_violation_present"]),
        )

        d6v4_case2 = mutate(
            INPUTS / "schedule.json",
            temp / "d6v4-2.json",
            lambda b: b.__setitem__("unsupported", ["技能能力未覆盖的项"]),
        )
        check(
            "D6-v4② 全部 pass + unsupported → 3",
            pm_check.validate_artifact(read(d6v4_case2), state)["exit_code"],
            3,
        )

        d6v4_state3 = pm_config.evaluate(missing, None)

        def d6v4_case3_body(body: dict) -> None:
            body["data"]["risks"][0]["residual_score"] = 9
            body["unsupported"] = ["对残余分判定的质疑"]
            body["config_ref"]["config_digest"] = d6v4_state3.snapshot["config_digest"]
            body["config_ref"]["item_digests"] = d6v4_state3.snapshot["item_digests"]

        d6v4_case3 = mutate(INPUTS / "risk.json", temp / "d6v4-3.json", d6v4_case3_body)
        check(
            "D6-v4③ violation + config.* cannot_evaluate + unsupported → 3",
            pm_check.validate_artifact(read(d6v4_case3), d6v4_state3)["exit_code"],
            3,
        )

        def d6v4_invalid_unsupported(body: dict) -> None:
            body["provenance"].pop("schedule.dependencies")
            body["unsupported"] = ["技能能力未覆盖的项"]

        d6v4_case4 = mutate(INPUTS / "schedule.json", temp / "d6v4-4.json", d6v4_invalid_unsupported)
        check(
            "D6-v4④ unsupported + schema 非法 → 2",
            pm_check.validate_artifact(read(d6v4_case4), state)["exit_code"],
            2,
        )

        d6v4_case5 = mutate(
            INPUTS / "schedule.json",
            temp / "d6v4-5.json",
            lambda b: b.__setitem__("limitations", ["数据局限：工期为估算值"]),
        )
        d6v4_case5_result = pm_check.validate_artifact(read(d6v4_case5), state)
        check(
            "D6-v4⑤ 仅 limitations → rc 与不含该字段相同且无 limitations finding",
            (
                d6v4_case5_result["exit_code"],
                any("limitations" in f["check"] for f in d6v4_case5_result["findings"]),
            ),
            (pm_check.validate_artifact(read(INPUTS / "schedule.json"), state)["exit_code"], False),
        )

        d6v4_case6 = mutate(
            INPUTS / "schedule.json",
            temp / "d6v4-6.json",
            lambda b: b.__setitem__("limitations", "数据局限：工期为估算值"),
        )
        check(
            "D6-v4⑥ limitations 为字符串 → 2",
            pm_check.validate_artifact(read(d6v4_case6), state)["exit_code"],
            2,
        )

        d6v4_case7 = mutate(
            INPUTS / "schedule.json",
            temp / "d6v4-7.json",
            lambda b: b.__setitem__("unsupported", ["项"] * 41),
        )
        check(
            "D6-v4⑦ unsupported 41 项 → 2",
            pm_check.validate_artifact(read(d6v4_case7), state)["exit_code"],
            2,
        )
    finally:
        shutil.rmtree(temp, ignore_errors=True)

    print(f"\n通过 {PASSED} 项；失败 {len(FAILED)} 项")
    if FAILED:
        for item in FAILED:
            print(f" - {item}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
