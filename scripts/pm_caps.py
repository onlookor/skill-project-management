#!/usr/bin/env python3
"""七项机械能力的实现与检查注册表（批次 0095）。

能力与来源缺口编号（`spec/D6_REBASELINE_PROPOSAL.md` 8.3）：

| 能力 | CAP | RG | 本模块落点 |
|---|---|---|---|
| 依赖图 | CAP-13 / CAP-15 | RG-06 | `CHECK_REGISTRY` 的 `dep.*`、`schedule.critical_path`；`COMPUTE_REGISTRY["schedule.cpm"]` |
| 预算汇总 | CAP-19 | RG-07 | `budget.*`、`wbs.*`；`COMPUTE_REGISTRY["budget.rollup"]` |
| 风险登记册 | CAP-25 / CAP-23 | RG-08 | `risk.*`；`COMPUTE_REGISTRY["risk.ranking"]` |
| 状态采集 | CAP-35 | RG-09 | `status.*`；`COMPUTE_REGISTRY["status.collect"]` |
| 偏差阈值 | CAP-16 | RG-10 | `deviation.*`；`COMPUTE_REGISTRY["deviation.map"]` |
| 挣值 | CAP-20 | RG-11 | `evm.*`；`COMPUTE_REGISTRY["evm.metrics"]` |
| 审计留痕 | CAP-42 | RG-12 | `audit.*`；`COMPUTE_REGISTRY["audit.append"]` |

边界（与提案一致）：

- 阈值、采样口径、刻度、成本科目一律从配置读取，本模块不内置默认值；
  配置缺项时对应检查返回 `cannot_evaluate`，不回落到“通过”。
- 只能机械判定的部分在此实现；语义好坏（拆法是否合理、风险识别是否穷尽）
  不在本模块，由人类签字或外复核承接。
- 每个检查返回 `{check, status, detail, path}`；`status` 取
  `pass` / `violation` / `cannot_evaluate`。

零第三方依赖：只用标准库。
"""

from __future__ import annotations

import hashlib
import json
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal

from config_codes import CORE_RISK_CATEGORIES
from pm_config import band_for, sample_points
from pm_schema import canonical_bytes

PASS = "pass"
VIOLATION = "violation"
CANNOT = "cannot_evaluate"


def _finding(check: str, status: str, detail: str, path: str = "") -> dict:
    return {"check": check, "status": status, "detail": detail, "path": path}


def _ok(check: str, detail: str = "通过", path: str = "") -> dict:
    return _finding(check, PASS, detail, path)


def _bad(check: str, detail: str, path: str = "") -> dict:
    return _finding(check, VIOLATION, detail, path)


def _unknown(check: str, detail: str, path: str = "") -> dict:
    return _finding(check, CANNOT, detail, path)


def _require_config(check: str, config: dict, keys: tuple[str, ...], purpose: str):
    missing = [key for key in keys if key not in config]
    if missing:
        return _unknown(check, f"{purpose} 需要 {missing}，配置未给出")
    return None


def _round(value: float, config: dict) -> float:
    """按 CFG-10 舍入；缺项时判定层已返回 cannot_evaluate，这里不会走到。"""
    settings = config.get("CFG-10") or {}
    decimals = settings.get("decimals", 2)
    rounding = ROUND_HALF_UP if settings.get("rounding") == "half_up" else ROUND_HALF_EVEN
    quantum = Decimal(1).scaleb(-int(decimals))
    return float(Decimal(repr(float(value))).quantize(quantum, rounding=rounding))


# ---------------------------------------------------------------- 依赖图


def _topological(data: dict) -> tuple[list[str], set[str]]:
    """Kahn 拓扑排序；返回 (顺序, 参与环的节点)。"""
    ids = [item["id"] for item in data.get("activities", [])]
    indegree = {key: 0 for key in ids}
    outgoing: dict[str, list[str]] = {key: [] for key in ids}
    for dep in data.get("dependencies", []):
        if dep["from"] in indegree and dep["to"] in indegree:
            outgoing[dep["from"]].append(dep["to"])
            indegree[dep["to"]] += 1
    ready = sorted(key for key, count in indegree.items() if count == 0)
    order: list[str] = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for child in outgoing[node]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
        ready.sort()
    cyclic = {key for key, count in indegree.items() if count > 0}
    return order, cyclic


def compute_cpm(data: dict) -> dict:
    """四类逻辑关系的前推/后推；返回关键路径与总浮时。

    只按活动间逻辑关系计算，不引入日历单位换算（`duration_days` 为口径单位）。
    存在环时返回 `{"status": "cannot_evaluate"}`，由调用方转成结论。
    """
    for dep in data.get("dependencies", []):
        if "lag" not in dep:
            return {
                "status": CANNOT,
                "detail": (
                    f"依赖 {dep.get('from')}→{dep.get('to')} 未给出 lag，"
                    "无法区分“无滞后”与“滞后期为 0”"
                ),
            }
    order, cyclic = _topological(data)
    if cyclic:
        return {"status": CANNOT, "detail": f"依赖图成环：{sorted(cyclic)}"}
    activities = {item["id"]: item for item in data["activities"]}
    incoming: dict[str, list[dict]] = {key: [] for key in activities}
    outgoing: dict[str, list[dict]] = {key: [] for key in activities}
    for dep in data.get("dependencies", []):
        if dep["from"] in activities and dep["to"] in activities:
            incoming[dep["to"]].append(dep)
            outgoing[dep["from"]].append(dep)

    es = {key: 0.0 for key in activities}
    ef = {key: float(activities[key]["duration_days"]) for key in activities}
    for node in order:
        duration = float(activities[node]["duration_days"])
        for dep in incoming[node]:
            lag = float(dep["lag"])
            kind = dep["type"]
            if kind == "FS":
                es[node] = max(es[node], ef[dep["from"]] + lag)
            elif kind == "SS":
                es[node] = max(es[node], es[dep["from"]] + lag)
            elif kind == "FF":
                es[node] = max(es[node], ef[dep["from"]] + lag - duration)
            else:  # SF
                es[node] = max(es[node], es[dep["from"]] + lag - duration)
        ef[node] = es[node] + duration

    finish = max(ef.values()) if ef else 0.0
    ls = {key: finish for key in activities}
    lf = {key: finish for key in activities}
    for node in reversed(order):
        duration = float(activities[node]["duration_days"])
        for dep in outgoing[node]:
            lag = float(dep["lag"])
            kind = dep["type"]
            child = dep["to"]
            if kind == "FS":
                lf[node] = min(lf[node], ls[child] - lag)
            elif kind == "SS":
                ls[node] = min(ls[node], ls[child] - lag)
            elif kind == "FF":
                lf[node] = min(lf[node], lf[child] - lag)
            else:  # SF
                ls[node] = min(ls[node], lf[child] - lag)
        ls[node] = min(ls[node], lf[node] - duration)

    rows = {}
    for node in order:
        total_float = round(ls[node] - es[node], 6)
        rows[node] = {
            "es": round(es[node], 6),
            "ef": round(ef[node], 6),
            "ls": round(ls[node], 6),
            "lf": round(lf[node], 6),
            "total_float": total_float,
            "critical": abs(total_float) < 1e-9,
        }
    critical_path = [node for node in order if rows[node]["critical"]]
    return {
        "status": PASS,
        "project_duration": round(finish, 6),
        "activities": rows,
        "critical_path": critical_path,
        "topological_order": order,
    }


def _check_dep_ids_unique(data: dict, ctx: dict) -> list[dict]:
    ids = [item["id"] for item in data.get("activities", [])]
    duplicates = sorted({key for key in ids if ids.count(key) > 1})
    if duplicates:
        return [_bad("dep.ids_unique", f"活动 id 重复：{duplicates}")]
    return [_ok("dep.ids_unique", f"{len(ids)} 个活动 id 唯一")]


def _check_dep_endpoints(data: dict, ctx: dict) -> list[dict]:
    ids = {item["id"] for item in data.get("activities", [])}
    dangling = [
        f"{dep['from']}→{dep['to']}"
        for dep in data.get("dependencies", [])
        if dep["from"] not in ids or dep["to"] not in ids
    ]
    if dangling:
        return [_bad("dep.endpoints_exist", f"悬挂依赖：{dangling}")]
    return [_ok("dep.endpoints_exist", f"{len(data.get('dependencies', []))} 条依赖端点闭合")]


def _check_dep_acyclic(data: dict, ctx: dict) -> list[dict]:
    _, cyclic = _topological(data)
    if cyclic:
        return [_bad("dep.acyclic", f"存在环：{sorted(cyclic)}")]
    return [_ok("dep.acyclic", "DAG 无环")]


def _check_dep_types(data: dict, ctx: dict) -> list[dict]:
    wrong = [
        f"{dep['from']}→{dep['to']}:{dep.get('type')}"
        for dep in data.get("dependencies", [])
        if dep.get("type") not in ("FS", "SS", "FF", "SF")
    ]
    if wrong:
        return [_bad("dep.types_valid", f"非法逻辑关系：{wrong}")]
    return [_ok("dep.types_valid", "依赖类型均在 FS/SS/FF/SF 内")]


def _check_dep_wbs(data: dict, ctx: dict) -> list[dict]:
    nodes = data.get("wbs_node_ids")
    if not nodes:
        return [_unknown("dep.wbs_mapping", "未注入 WBS 节点清单，活动↔工作包映射无法判定")]
    missing = sorted(
        {item["wbs_ref"] for item in data.get("activities", []) if item["wbs_ref"] not in nodes}
    )
    if missing:
        return [_bad("dep.wbs_mapping", f"活动引用不存在的 WBS 节点：{missing}")]
    return [_ok("dep.wbs_mapping", "活动↔工作包映射完整")]


def _check_duration_limit(data: dict, ctx: dict) -> list[dict]:
    """工期与期限上限核对（G-024 裁定，批次 0129 契约 / 0130 运行时）。

    契约只定“整数天”的形状；上限由 CFG-17 定为本项目阈值。缺失即
    `cannot_evaluate`，超限判违规并报实际值与阈值，不静默截断。
    """
    name = "schedule.duration_limit"
    blocked = _require_config(name, ctx["config"], ("CFG-17",), "工期与期限上限核对")
    if blocked:
        return [blocked]
    limit = ctx["config"]["CFG-17"]
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        return [_unknown(name, "CFG-17 未给出正整数上限")]
    over: list[str] = []
    for activity in data.get("activities", []):
        for field in ("duration_days", "due_day"):
            value = activity.get(field)
            if (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and value > limit
            ):
                over.append(f"{activity.get('id', '?')}.{field}={value}")
    if over:
        return [
            _bad(
                name,
                f"超过 CFG-17={limit} 天：{over}",
                "activities",
            )
        ]
    return [_ok(name, f"工期与期限均不超过 CFG-17={limit} 天", "activities")]


def _check_schedule_critical(data: dict, ctx: dict) -> list[dict]:
    result = compute_cpm(data)
    if result["status"] != PASS:
        return [_unknown("schedule.critical_path", result["detail"])]
    findings = [
        _ok(
            "schedule.critical_path",
            f"总工期 {result['project_duration']}；关键活动 {result['critical_path']}",
        )
    ]
    rows = result["activities"]
    for activity in data.get("activities", []):
        due = activity.get("due_day")
        if due is not None and rows[activity["id"]]["ef"] > float(due) + 1e-9:
            findings.append(
                _bad(
                    "schedule.critical_path",
                    f"里程碑 {activity['id']} 最早完成 {rows[activity['id']]['ef']} 晚于期限 {due}",
                    f"activities.{activity['id']}.due_day",
                )
            )
    return findings


# ---------------------------------------------------------------- 预算汇总


def _account_map(config: dict) -> dict[str, str | None]:
    ledger = config.get("CFG-15") or {}
    return {
        item["code"]: item.get("parent_code")
        for item in ledger.get("accounts", [])
        if isinstance(item, dict) and "code" in item
    }


def _account_depths(accounts: dict[str, str | None]) -> dict[str, int]:
    """按 parent 链计算每个科目的深度；成环时停在已见节点（配置层已判非法）。"""
    depths: dict[str, int] = {}
    for code in accounts:
        depth, seen, cursor = 0, {code}, accounts.get(code)
        while cursor is not None and cursor not in seen:
            seen.add(cursor)
            depth += 1
            cursor = accounts.get(cursor)
        depths[code] = depth
    return depths


def compute_budget(data: dict, config: dict) -> dict:
    """按成本科目树与 WBS 双向汇总；科目树来自 CFG-15。"""
    accounts = _account_map(config)
    by_wbs: dict[str, float] = {}
    by_period: dict[str, float] = {}
    direct: dict[str, float] = {code: 0.0 for code in accounts}
    for package in data.get("work_packages", []):
        amount = float(package["amount"])
        by_wbs[package["wbs_ref"]] = by_wbs.get(package["wbs_ref"], 0.0) + amount
        code = package.get("account_code")
        if code in direct:
            direct[code] += amount
        for period in package.get("periods", []):
            by_period[period["period"]] = by_period.get(period["period"], 0.0) + float(
                period["amount"]
            )
    rolled = dict(direct)
    # 深度降序上卷：叶子先于父节点处理，父节点被累加时其子树已完整。
    # 单趟按“(是否根, code)”排序不够——A←B←C 时 B 可能排在 C 之前。
    depths = _account_depths(accounts)
    for code in sorted(accounts, key=lambda item: (-depths[item], item)):
        parent = accounts[code]
        if parent in rolled:
            rolled[parent] += rolled[code]
    return {
        "total": round(sum(by_wbs.values()), 6),
        "by_account": {key: round(value, 6) for key, value in sorted(rolled.items())},
        "by_account_direct": {key: round(value, 6) for key, value in sorted(direct.items())},
        "by_wbs": {key: round(value, 6) for key, value in sorted(by_wbs.items())},
        "by_period": {key: round(value, 6) for key, value in sorted(by_period.items())},
        "period_total": round(sum(by_period.values()), 6),
    }


def _check_budget_accounts(data: dict, ctx: dict) -> list[dict]:
    blocked = _require_config("budget.accounts_registered", ctx["config"], ("CFG-15",), "科目表核对")
    if blocked:
        return [blocked]
    accounts = _account_map(ctx["config"])
    missing = sorted(
        {
            package["account_code"]
            for package in data.get("work_packages", [])
            if package.get("account_code") not in accounts
        }
    )
    if missing:
        return [_bad("budget.accounts_registered", f"未登记成本科目：{missing}")]
    return [_ok("budget.accounts_registered", "全部工作包科目均在 CFG-15 内")]


def _check_budget_unique(data: dict, ctx: dict) -> list[dict]:
    ids = [item["id"] for item in data.get("work_packages", [])]
    duplicates = sorted({key for key in ids if ids.count(key) > 1})
    if duplicates:
        return [_bad("budget.package_unique", f"工作包 id 重复：{duplicates}")]
    return [_ok("budget.package_unique", f"{len(ids)} 个工作包 id 唯一")]


def _subtree_expected(
    accounts: dict[str, str | None], direct: dict[str, float]
) -> dict[str, float]:
    """按子树递归求每个科目的应有金额（与上卷实现独立，用于交叉核验）。"""
    children: dict[str | None, list[str]] = {}
    for code, parent in accounts.items():
        children.setdefault(parent, []).append(code)
    memo: dict[str, float] = {}

    def total(code: str) -> float:
        if code not in memo:
            memo[code] = direct.get(code, 0.0) + sum(
                total(child) for child in children.get(code, [])
            )
        return memo[code]

    return {code: total(code) for code in accounts}


def _check_budget_total(data: dict, ctx: dict) -> list[dict]:
    rollup = compute_budget(data, ctx["config"])
    findings: list[dict] = []
    # 每个节点单独核对：总数相等不代表父节点正确（A←B←C 曾出现 A=0）。
    accounts = _account_map(ctx["config"])
    if accounts:
        expected = _subtree_expected(accounts, rollup["by_account_direct"])
        wrong = [
            code
            for code in accounts
            if abs(rollup["by_account"].get(code, 0.0) - expected[code]) > 1e-6
        ]
        if wrong:
            findings.append(
                _bad(
                    "budget.total_conserved",
                    f"科目汇总与子树合计不等：{sorted(wrong)}（总数相等不覆盖单节点）",
                )
            )
    if rollup["period_total"] == 0:
        findings.append(
            _unknown("budget.total_conserved", "未提供分时段预算，总额守恒无法判定")
        )
    elif abs(rollup["period_total"] - rollup["total"]) > 1e-6:
        findings.append(
            _bad(
                "budget.total_conserved",
                f"分时段合计 {rollup['period_total']} 与工作包合计 {rollup['total']} 不等",
            )
        )
    evm = ctx["artifacts"].get("evm_record")
    if isinstance(evm, dict) and "bac" in evm:
        # 与挣值基线做数值比较前先做币种前置（批次 0184，G-023 P1）：自上而下短路，
        # 命中即记录并跳过数值比较；跨币种一律 cannot_evaluate，不引入汇率来源。
        config = ctx["config"]
        blocked = _require_config(
            "budget.total_conserved",
            config,
            ("CFG-09", "CFG-16"),
            "预算与挣值基线的币种对照",
        )
        if blocked is None:
            settings = config["CFG-16"]
            allowed = settings.get("currencies") if isinstance(settings, dict) else None
            budget_currency = data.get("currency")
            evm_currency = evm.get("currency")
            project_currency = config["CFG-09"]
            if not isinstance(allowed, list) or not allowed:
                blocked = _unknown(
                    "budget.total_conserved", "CFG-16.currencies 未给出有效币种集合"
                )
            elif not isinstance(budget_currency, str) or not budget_currency:
                blocked = _unknown(
                    "budget.total_conserved",
                    "预算工件未给出 currency，无法与挣值基线对照",
                    "data.currency",
                )
            elif not isinstance(evm_currency, str) or not evm_currency:
                blocked = _unknown(
                    "budget.total_conserved",
                    "挣值工件未给出 currency，无法与预算合计对照",
                    "artifacts.evm_record.currency",
                )
            elif budget_currency not in allowed:
                blocked = _bad(
                    "budget.total_conserved",
                    f"工件货币 {budget_currency} 不在 CFG-16.currencies {allowed} 内",
                    "data.currency",
                )
            elif evm_currency not in allowed:
                blocked = _bad(
                    "budget.total_conserved",
                    f"工件货币 {evm_currency} 不在 CFG-16.currencies {allowed} 内",
                    "artifacts.evm_record.currency",
                )
            elif budget_currency != evm_currency:
                blocked = _unknown(
                    "budget.total_conserved",
                    f"预算货币 {budget_currency} 与挣值货币 {evm_currency} 不同："
                    "跨币种不比较（不引入汇率来源）",
                )
            elif budget_currency != project_currency:
                # 上一条已保证两工件币种相等，任一不等于 CFG-09 即同一情形。
                blocked = _unknown(
                    "budget.total_conserved",
                    f"工件货币 {budget_currency} 与 CFG-09={project_currency} 不同："
                    "跨币种不比较、不汇总（不引入汇率来源）",
                )
        if blocked is not None:
            findings.append(blocked)
        elif abs(float(evm["bac"]) - rollup["total"]) > 1e-6:
            findings.append(
                _bad(
                    "budget.total_conserved",
                    f"预算合计 {rollup['total']} 与挣值基线 BAC {evm['bac']} 不等",
                )
            )
    if findings:
        return findings
    return [_ok("budget.total_conserved", f"每个科目与总额均守恒，合计 {rollup['total']}")]


def _check_budget_periods(data: dict, ctx: dict) -> list[dict]:
    mismatched = []
    for package in data.get("work_packages", []):
        periods = package.get("periods")
        if not periods:
            mismatched.append(package["id"])
            continue
        if abs(sum(float(item["amount"]) for item in periods) - float(package["amount"])) > 1e-6:
            mismatched.append(package["id"])
    if mismatched:
        return [
            _bad(
                "budget.time_phased_sum",
                f"分时段金额与工作包金额不一致或缺分时段：{mismatched}",
            )
        ]
    return [_ok("budget.time_phased_sum", "每个工作包的分时段金额之和等于总额")]


def _check_budget_wbs(data: dict, ctx: dict) -> list[dict]:
    """RG-07：同一 WBS 节点单一科目；提供 `wbs` 工件时做 WBS—成本交叉对账。"""
    mapping: dict[str, set[str]] = {}
    for package in data.get("work_packages", []):
        mapping.setdefault(str(package.get("wbs_ref", "")), set()).add(
            str(package.get("account_code", ""))
        )
    conflicts = sorted(ref for ref, accounts in mapping.items() if len(accounts) > 1)
    if conflicts:
        detail = "；".join(f"{ref} → {sorted(mapping[ref])}" for ref in conflicts)
        return [
            _bad(
                "budget.wbs_reconciliation",
                f"同一 WBS 节点跨多个成本科目：{detail}",
                "data.work_packages",
            )
        ]
    wbs = ctx["artifacts"].get("wbs")
    if not isinstance(wbs, dict):
        return [
            _ok(
                "budget.wbs_reconciliation",
                f"{len(mapping)} 个 WBS 节点均为单一科目归属",
                "data.work_packages",
            )
        ]
    blocked = _require_config(
        "budget.wbs_reconciliation", ctx["config"], ("CFG-15",), "WBS—成本交叉核对"
    )
    if blocked:
        return [blocked]
    packages = data.get("work_packages")
    if not isinstance(packages, list) or not packages:
        return [
            _unknown(
                "budget.wbs_reconciliation",
                "cost_budget 工件未给出工作包：WBS—成本交叉一致不可机械判",
            )
        ]
    accounts = _account_map(ctx["config"])
    children = _wbs_children(wbs)
    leaves = _wbs_leaves(children)
    nodes = {
        str(node.get("id", "")): node
        for node in wbs.get("nodes", [])
        if isinstance(node, dict)
    }
    issues: list[str] = []
    unknown_refs = sorted(ref for ref in mapping if ref not in nodes)
    if unknown_refs:
        issues.append(f"工作包引用未定义节点 {unknown_refs}")
    non_leaf_refs = sorted(
        ref for ref in mapping if ref in nodes and ref not in leaves
    )
    if non_leaf_refs:
        issues.append(f"工作包挂在非叶子节点 {non_leaf_refs}")
    by_ref: dict[str, list[dict]] = {}
    for package in packages:
        if isinstance(package, dict):
            by_ref.setdefault(str(package.get("wbs_ref", "")), []).append(package)
    # 叶子声明预算须等于该节点下工作包合计；叶子科目须与工作包科目一致。
    wbs_direct: dict[str, float] = {code: 0.0 for code in accounts}
    for leaf in sorted(leaves):
        node = nodes.get(leaf, {})
        own = by_ref.get(leaf, [])
        try:
            own_total = sum(float(pkg.get("amount", 0.0)) for pkg in own)
            declared = float(node.get("budget", 0.0))
        except (TypeError, ValueError):
            issues.append(f"叶子 {leaf} 预算或工作包金额不可求")
            continue
        if abs(declared - own_total) > 1e-6:
            issues.append(f"叶子 {leaf} 声明预算 {declared} ≠ 工作包合计 {own_total}")
        code = node.get("account_code")
        package_codes = sorted({str(pkg.get("account_code", "")) for pkg in own})
        if package_codes and package_codes != [code]:
            issues.append(
                f"叶子 {leaf} 声明科目 {code} 与工作包科目 {package_codes} 不一致"
            )
        if isinstance(code, str) and code in wbs_direct:
            wbs_direct[code] += declared
    roots = [node for node in nodes.values() if node.get("parent_ref") is None]
    total = sum(
        float(pkg.get("amount", 0.0)) for pkg in packages if isinstance(pkg, dict)
    )
    if len(roots) == 1:
        root_budget = float(roots[0].get("budget", 0.0))
        if abs(root_budget - total) > 1e-6:
            issues.append(f"根预算 {root_budget} ≠ 工作包总额 {total}")
    # 科目汇总与 WBS 交叉一致：两路独立上卷后逐科目比对。
    direct: dict[str, float] = {code: 0.0 for code in accounts}
    for package in packages:
        if not isinstance(package, dict):
            continue
        code = package.get("account_code")
        if code in direct:
            direct[code] += float(package.get("amount", 0.0))
    expected = _subtree_expected(accounts, direct)
    wbs_expected = _subtree_expected(accounts, wbs_direct)
    mismatched = sorted(
        code
        for code in accounts
        if abs(expected.get(code, 0.0) - wbs_expected.get(code, 0.0)) > 1e-6
    )
    if mismatched:
        issues.append(f"科目汇总与 WBS 叶子预算上卷不一致：{mismatched}")
    if issues:
        return [
            _bad("budget.wbs_reconciliation", "；".join(issues), "data.work_packages")
        ]
    return [
        _ok(
            "budget.wbs_reconciliation",
            f"{len(mapping)} 个工作包节点单一科目归属；WBS—成本交叉一致，合计 {total}",
            "data.work_packages",
        )
    ]


# ---------------------------------------------------------------- WBS（RG-07）


def _wbs_children(data: dict) -> dict[str, list[str]]:
    """按 parent_ref 建立直接子节点表；无效父引用不建边，留给 wbs.structure 判。"""
    ids = {
        str(node.get("id", ""))
        for node in data.get("nodes", [])
        if isinstance(node, dict)
    }
    children: dict[str, list[str]] = {key: [] for key in ids}
    for node in data.get("nodes", []):
        if not isinstance(node, dict):
            continue
        parent = node.get("parent_ref")
        if isinstance(parent, str) and parent in children:
            children[parent].append(str(node.get("id", "")))
    return children


def _wbs_leaves(children: dict[str, list[str]]) -> set[str]:
    return {key for key, kids in children.items() if not kids}


def _check_wbs_structure(data: dict, ctx: dict) -> list[dict]:
    nodes = [node for node in data.get("nodes", []) if isinstance(node, dict)]
    ids = [str(node.get("id", "")) for node in nodes]
    seen: set[str] = set()
    duplicates_seen: list[str] = []
    for key in ids:
        if key in seen:
            duplicates_seen.append(key)
        seen.add(key)
    duplicates = sorted(set(duplicates_seen))
    if duplicates:
        return [_bad("wbs.structure", f"WBS 节点 id 重复：{duplicates}", "data.nodes")]
    known = set(ids)
    missing_parent = sorted(
        {
            str(node.get("parent_ref"))
            for node in nodes
            if node.get("parent_ref") is not None
            and node.get("parent_ref") not in known
        }
    )
    if missing_parent:
        return [
            _bad("wbs.structure", f"父节点未定义：{missing_parent}", "data.nodes")
        ]
    roots = sorted(
        str(node.get("id", "")) for node in nodes if node.get("parent_ref") is None
    )
    if len(roots) != 1:
        return [
            _bad(
                "wbs.structure",
                f"必须恰有一个根节点（parent_ref=null），实得 {len(roots)}：{roots}",
                "data.nodes",
            )
        ]
    children = _wbs_children(data)
    reached: set[str] = set()
    stack = [roots[0]]
    while stack:
        cursor = stack.pop()
        if cursor in reached:
            continue
        reached.add(cursor)
        stack.extend(children.get(cursor, []))
    unreached = sorted(known - reached)
    if unreached:
        return [
            _bad(
                "wbs.structure",
                f"存在从根不可达的节点（含环）：{unreached}",
                "data.nodes",
            )
        ]
    return [
        _ok(
            "wbs.structure",
            f"{len(ids)} 个节点单根且无环，全部从根可达（根 {roots[0]}）",
        )
    ]


def _check_wbs_accounts(data: dict, ctx: dict) -> list[dict]:
    blocked = _require_config(
        "wbs.account_mapping", ctx["config"], ("CFG-15",), "WBS 科目映射核对"
    )
    if blocked:
        return [blocked]
    accounts = _account_map(ctx["config"])
    children = _wbs_children(data)
    leaves = _wbs_leaves(children)
    missing: list[str] = []
    unregistered: set[str] = set()
    internal_declared: list[str] = []
    for node in data.get("nodes", []):
        if not isinstance(node, dict):
            continue
        node_id = str(node.get("id", ""))
        code = node.get("account_code")
        if node_id in leaves:
            if not isinstance(code, str) or not code:
                missing.append(node_id)
            elif code not in accounts:
                unregistered.add(code)
        elif code is not None:
            internal_declared.append(node_id)
    if missing:
        return [
            _bad(
                "wbs.account_mapping",
                f"叶子节点未声明 account_code：{sorted(missing)}",
                "data.nodes",
            )
        ]
    if unregistered:
        return [
            _bad(
                "wbs.account_mapping",
                f"叶子节点科目未登记于 CFG-15：{sorted(unregistered)}",
                "data.nodes",
            )
        ]
    if internal_declared:
        return [
            _bad(
                "wbs.account_mapping",
                f"非叶子节点不得声明 account_code：{sorted(internal_declared)}",
                "data.nodes",
            )
        ]
    return [
        _ok(
            "wbs.account_mapping",
            f"{len(leaves)} 个叶子节点均声明单一且已登记的科目",
        )
    ]


def _check_wbs_children(data: dict, ctx: dict) -> list[dict]:
    children = _wbs_children(data)
    nodes = {
        str(node.get("id", "")): node
        for node in data.get("nodes", [])
        if isinstance(node, dict)
    }
    wrong: list[str] = []
    for node_id, kids in children.items():
        if not kids or node_id not in nodes:
            continue
        try:
            declared = float(nodes[node_id]["budget"])
            expected = sum(float(nodes[kid]["budget"]) for kid in kids if kid in nodes)
        except (KeyError, TypeError, ValueError):
            wrong.append(f"{node_id}（预算不可求）")
            continue
        if abs(declared - expected) > 1e-6:
            wrong.append(f"{node_id}（声明 {declared} ≠ 子节点合计 {expected}）")
    if wrong:
        return [
            _bad(
                "wbs.children_conserved",
                f"父节点预算不等于直接子节点之和：{sorted(wrong)}",
                "data.nodes",
            )
        ]
    return [
        _ok(
            "wbs.children_conserved",
            "每个非叶子节点预算均等于直接子节点预算之和",
        )
    ]


def _check_budget_currency(data: dict, ctx: dict) -> list[dict]:
    return _check_currency("budget.currency_match", data, ctx)


def _check_currency(name: str, data: dict, ctx: dict) -> list[dict]:
    """金额类工件的币种核对（G-023 裁定，批次 0121）。

    三层口径：`currency` 由契约定形状；允许集合由 CFG-16 定取值域；
    运行时按“不在集合=违规、跨币种=不可判定”退化，不引入汇率来源。
    """
    blocked = _require_config(name, ctx["config"], ("CFG-09", "CFG-16"), "货币核对")
    if blocked:
        return [blocked]
    settings = ctx["config"]["CFG-16"]
    allowed = settings.get("currencies") if isinstance(settings, dict) else None
    if not isinstance(allowed, list) or not allowed:
        return [_unknown(name, "CFG-16.currencies 未给出有效币种集合")]
    code = data.get("currency")
    if not isinstance(code, str) or not code:
        return [_unknown(name, "工件未给出 currency，无法核对币种", "data.currency")]
    if code not in allowed:
        return [
            _bad(
                name,
                f"工件货币 {code} 不在 CFG-16.currencies {allowed} 内",
                "data.currency",
            )
        ]
    project_currency = ctx["config"]["CFG-09"]
    if code != project_currency:
        return [
            _unknown(
                name,
                f"工件货币 {code} 与 CFG-09={project_currency} 不同："
                "跨币种不汇总、不比较（不引入汇率来源）",
                "data.currency",
            )
        ]
    return [_ok(name, f"货币 {code} 属于 CFG-16 且与 CFG-09 一致", "data.currency")]


def _check_evm_currency(data: dict, ctx: dict) -> list[dict]:
    return _check_currency("evm.currency_match", data, ctx)


def _check_status_currency(data: dict, ctx: dict) -> list[dict]:
    return _check_currency("status.currency_match", data, ctx)


# ---------------------------------------------------------------- 风险登记册


def _risk_scale(config: dict) -> tuple[int | None, str]:
    risk = config.get("CFG-14")
    if not isinstance(risk, dict):
        return None, "CFG-14 缺失"
    size = {"3x3": 3, "5x5": 5}.get(risk.get("scale"))
    if size is None:
        return None, "CFG-14.scale 未登记"
    return size, ""


def _risk_matrix(config: dict) -> tuple[list[list[int]] | None, int | None, str]:
    """CFG-14.matrix 取值表：须为刻度尺寸见方的整数表（批次 0343）。"""
    size, why = _risk_scale(config)
    if size is None:
        return None, None, why
    settings = config.get("CFG-14") or {}
    matrix = settings.get("matrix")
    if (
        not isinstance(matrix, list)
        or len(matrix) != size
        or any(not isinstance(row, list) or len(row) != size for row in matrix)
    ):
        return None, size, f"CFG-14.score_rule=matrix，但配置未提供 {size}×{size} 矩阵取值，初始评分无法计算"
    return matrix, size, ""


def _risk_initial_score(risk: dict, config: dict) -> tuple[int | None, str]:
    settings = config.get("CFG-14") or {}
    if settings.get("score_rule") == "matrix":
        matrix, size, why = _risk_matrix(config)
        if matrix is None:
            return None, why
        probability, impact = int(risk["probability"]), int(risk["impact"])
        if not (1 <= probability <= size and 1 <= impact <= size):
            return None, f"概率/影响超出 {size}×{size} 刻度，矩阵无对应取值"
        return int(matrix[probability - 1][impact - 1]), ""
    return int(risk["probability"]) * int(risk["impact"]), ""


def _check_risk_required(data: dict, ctx: dict) -> list[dict]:
    required = (
        "id",
        "category",
        "probability",
        "impact",
        "trigger",
        "response_strategy",
        "owner_role",
        "status",
        "residual_score",
        "objective_refs",
    )
    missing = [
        f"{risk.get('id', '?')}.{field}"
        for risk in data.get("risks", [])
        for field in required
        if field not in risk
    ]
    if missing:
        return [_bad("risk.required_fields", f"必填字段缺失：{sorted(set(missing))}")]
    return [_ok("risk.required_fields", f"{len(data.get('risks', []))} 条风险字段齐备")]


def _check_risk_scale(data: dict, ctx: dict) -> list[dict]:
    size, why = _risk_scale(ctx["config"])
    if size is None:
        return [_unknown("risk.scale_in_range", why)]
    bad = [
        risk["id"]
        for risk in data.get("risks", [])
        if not (1 <= int(risk["probability"]) <= size and 1 <= int(risk["impact"]) <= size)
    ]
    if bad:
        return [_bad("risk.scale_in_range", f"概率/影响超出 {size}×{size} 刻度：{bad}")]
    return [_ok("risk.scale_in_range", f"概率与影响均在 {size}×{size} 内")]


def _check_risk_residual(data: dict, ctx: dict) -> list[dict]:
    bad = []
    unknown = []
    for risk in data.get("risks", []):
        score, why = _risk_initial_score(risk, ctx["config"])
        if score is None:
            unknown.append(why)
            continue
        if int(risk["residual_score"]) > score:
            bad.append(risk["id"])
    findings = []
    if bad:
        findings.append(_bad("risk.residual_le_initial", f"残余评分高于初始评分：{bad}"))
    if unknown:
        findings.append(_unknown("risk.residual_le_initial", sorted(set(unknown))[0]))
    if not findings:
        findings.append(_ok("risk.residual_le_initial", "残余评分均不高于初始评分"))
    return findings


def _check_risk_response(data: dict, ctx: dict) -> list[dict]:
    """RG-08（批次 0343）：声明了应对（avoid/transfer/mitigate）的风险，残余评分须低于初始评分。"""
    bad = []
    unknown = []
    for risk in data.get("risks", []):
        if risk.get("response_strategy") not in ("avoid", "transfer", "mitigate"):
            continue
        score, why = _risk_initial_score(risk, ctx["config"])
        if score is None:
            unknown.append(why)
            continue
        if int(risk["residual_score"]) >= score:
            bad.append(risk["id"])
    findings = []
    if bad:
        findings.append(
            _bad("risk.residual_response", f"已声明应对但残余评分未低于初始评分：{bad}")
        )
    if unknown:
        findings.append(_unknown("risk.residual_response", sorted(set(unknown))[0]))
    if not findings:
        findings.append(_ok("risk.residual_response", "已声明应对的风险残余评分均低于初始评分"))
    return findings


def _check_risk_owner(data: dict, ctx: dict) -> list[dict]:
    roles = set(data.get("roles", []))
    missing = sorted({risk["owner_role"] for risk in data.get("risks", []) if risk["owner_role"] not in roles})
    if missing:
        return [_bad("risk.owner_registered", f"责任人角色未登记：{missing}")]
    return [_ok("risk.owner_registered", "风险责任人角色均已登记")]


def _risk_extensions(config: dict) -> dict[str, str]:
    """CFG-18 扩展名 → 核心类别；缺失等价于空表（R3 裁定）。"""
    settings = config.get("CFG-18")
    rows = settings.get("extensions") if isinstance(settings, dict) else None
    if not isinstance(rows, list):
        return {}
    return {
        row["category"]: row.get("maps_to", "")
        for row in rows
        if isinstance(row, dict) and isinstance(row.get("category"), str)
    }


def _check_risk_category(data: dict, ctx: dict) -> list[dict]:
    """风险类别必须在“核心六类 ∪ CFG-18 扩展”内（G-025 裁定，批次 0123）。

    三档通则（`spec/PREDICATION_RULINGS.md` §11，2026-11-21 裁定，批次 0133；
    不可解释值档位统一为 3，批次 0135）：
    值可解释但越出登记集合 → violation（1，越界是已判出的事实）；
    缺 category 字段，或值不可解释（null/数字/空串/对象/数组误填）→
    cannot_evaluate（3，不知道该值代表什么，未形成判断），与币种类检查同档。
    批次 0132 曾按旧 R3 表述把越界判 3，批次 0133 按上层裁定更正回 1。
    """
    name = "risk.category_registered"
    extensions = _risk_extensions(ctx["config"])
    allowed = set(CORE_RISK_CATEGORIES) | set(extensions)
    unknown = []
    missing = []
    uninterpretable = []
    for risk in data.get("risks", []):
        if "category" not in risk:
            missing.append(risk.get("id", "?"))
        elif not isinstance(risk["category"], str) or not risk["category"]:
            # 先判型再查集合：dict/list 直接 `not in allowed` 会抛 TypeError。
            uninterpretable.append(f"{risk.get('id', '?')}.category={risk['category']!r}")
        elif risk["category"] not in allowed:
            unknown.append(f"{risk.get('id', '?')}.category={risk['category']}")
    findings = []
    if uninterpretable:
        findings.append(
            _unknown(
                name,
                f"category 值不可解释（类型不符/空值），无从判定：{uninterpretable}",
                "risks",
            )
        )
    if unknown:
        findings.append(
            _bad(
                name,
                f"风险类别越出登记集合（核心六类 ∪ CFG-18 扩展），判违规：{unknown}",
                "risks",
            )
        )
    if missing:
        findings.append(
            _unknown(
                name,
                f"缺 category 字段，无从判定：{missing}",
                "risks",
            )
        )
    if findings:
        return findings
    return [
        _ok(
            name,
            f"{len(data.get('risks', []))} 条风险类别均已登记（扩展 {sorted(extensions)}）",
            "risks",
        )
    ]


def _check_risk_band(data: dict, ctx: dict) -> list[dict]:
    settings = ctx["config"].get("CFG-14")
    if not isinstance(settings, dict) or not settings.get("bands"):
        return [_unknown("risk.band_consistent", "CFG-14.bands 缺失，风险分档无法判定")]
    out_of_range = []
    for risk in data.get("risks", []):
        score, why = _risk_initial_score(risk, ctx["config"])
        if score is None:
            return [_unknown("risk.band_consistent", why)]
        if band_for(float(score), {"CFG-03": {"boundaries": settings["bands"]}})["status"] != PASS:
            out_of_range.append(risk["id"])
    if out_of_range:
        return [_bad("risk.band_consistent", f"初始评分无对应分档：{out_of_range}")]
    return [_ok("risk.band_consistent", "初始评分均落在 CFG-14 分档内")]


def compute_risk(data: dict, config: dict) -> dict:
    settings = config.get("CFG-14")
    if not isinstance(settings, dict) or not settings.get("bands"):
        return {"status": CANNOT, "detail": "风险分档需要 CFG-14.bands，配置未给出"}
    rows = []
    for risk in data.get("risks", []):
        score, why = _risk_initial_score(risk, config)
        if score is None:
            return {"status": CANNOT, "detail": why}
        band = band_for(float(score), {"CFG-03": {"boundaries": (config.get("CFG-14") or {}).get("bands", [])}})
        rows.append(
            {
                "id": risk["id"],
                "score": score,
                "residual_score": int(risk["residual_score"]),
                "band": band.get("label"),
                "band_status": band["status"],
            }
        )
    rows.sort(key=lambda row: (-row["score"], row["id"]))
    return {"status": PASS, "ranking": rows}


# ---------------------------------------------------------------- 状态采集


def _point_key(at: str, mode: str) -> str:
    """采样时点比对粒度：小时口径比到小时，其余口径比到自然日。"""
    return at[:13] if mode == "hour" else at[:10]


def compute_status(data: dict, config: dict) -> dict:
    """按采样口径核对时点，并把每个科目/指标的最后一个有效值汇总。"""
    missing_cfg = [key for key in ("CFG-04", "CFG-06", "CFG-08") if key not in config]
    if missing_cfg:
        return {"status": CANNOT, "detail": f"状态采样需要 {missing_cfg}，配置未给出"}
    try:
        grid = sample_points(data["period"]["start"], data["period"]["end"], config)
    except RuntimeError as exc:
        return {"status": CANNOT, "detail": f"采样网格无法建立：{exc}"}
    allowed = {_point_key(point["at"], grid["mode"]) for point in grid["points"]}
    latest: dict[tuple[str, str], float] = {}
    missing: list[str] = []
    for sample in data.get("samples", []):
        for item in sample.get("measurements", []):
            key = (item["account_code"], item["metric"])
            if item.get("value") is None:
                missing.append(f"{sample['id']}:{key[0]}:{key[1]}")
                continue
            latest[key] = float(item["value"])
    return {
        "status": PASS,
        "mode": grid["mode"],
        "grid": grid["points"],
        "allowed_prefixes": sorted(allowed),
        "latest": {f"{account}:{metric}": value for (account, metric), value in sorted(latest.items())},
        "missing": missing,
    }


def _check_status_dictionary(data: dict, ctx: dict) -> list[dict]:
    entries = data.get("dictionary", [])
    metrics = [entry["metric"] for entry in entries]
    duplicates = sorted({key for key in metrics if metrics.count(key) > 1})
    used = {
        item["metric"]
        for sample in data.get("samples", [])
        for item in sample.get("measurements", [])
    }
    undeclared = sorted(used - set(metrics))
    if duplicates or undeclared:
        return [
            _bad(
                "status.dictionary_fields",
                f"字典重复 {duplicates}；测量使用未登记指标 {undeclared}",
            )
        ]
    return [_ok("status.dictionary_fields", "数据字典齐备且测量指标均已登记")]


def _check_status_no_zero(data: dict, ctx: dict) -> list[dict]:
    silent = []
    for sample in data.get("samples", []):
        for item in sample.get("measurements", []):
            if "value" not in item:
                silent.append(f"{sample['id']}:{item['account_code']}:{item['metric']}")
            elif item.get("value") is None and not item.get("unavailable_reason"):
                silent.append(f"{sample['id']}:{item['account_code']}:{item['metric']}")
    if silent:
        return [
            _bad(
                "status.no_implicit_zero",
                f"缺数未显式说明（不得以空值代替）：{silent}",
            )
        ]
    return [_ok("status.no_implicit_zero", "缺数均显式登记了 unavailable_reason")]


def _check_status_grid(data: dict, ctx: dict) -> list[dict]:
    needed = ("CFG-04", "CFG-08")
    blocked = _require_config("status.sample_grid", ctx["config"], needed, "采样时点核对")
    if blocked:
        return [blocked]
    try:
        grid = sample_points(data["period"]["start"], data["period"]["end"], ctx["config"])
    except (RuntimeError, ValueError) as exc:
        return [_unknown("status.sample_grid", f"采样口径不可求值：{exc}")]
    allowed = {_point_key(point["at"], grid["mode"]) for point in grid["points"]}
    deviating = sorted(
        {
            sample["at"]
            for sample in data.get("samples", [])
            if _point_key(sample["at"], grid["mode"]) not in allowed
        }
    )
    if deviating:
        return [_bad("status.sample_grid", f"采样时点不在 CFG-04 计算的网格上：{deviating}")]
    return [_ok("status.sample_grid", f"{len(allowed)} 个采样点均与配置口径一致")]


def _check_status_account(data: dict, ctx: dict) -> list[dict]:
    blocked = _require_config("status.account_registered", ctx["config"], ("CFG-15",), "科目核对")
    if blocked:
        return [blocked]
    accounts = _account_map(ctx["config"])
    missing = sorted(
        {
            item["account_code"]
            for sample in data.get("samples", [])
            for item in sample.get("measurements", [])
            if item["account_code"] not in accounts
        }
    )
    if missing:
        return [_bad("status.account_registered", f"测量引用未登记科目：{missing}")]
    return [_ok("status.account_registered", "测量科目均在 CFG-15 内")]


# ---------------------------------------------------------------- 偏差阈值


def _deviation_values(evm: dict, config: dict) -> tuple[list[dict], str]:
    # metric 是判定性项：不回落 SPI，未给出即无法判定。
    metric = (config.get("CFG-03") or {}).get("metric")
    if metric not in ("SPI", "CPI", "custom"):
        return [], "CFG-03.metric 未给出，偏差点算法无法判定"
    rows = []
    for point in evm.get("measurements", []):
        pv, ev, ac = float(point["pv"]), float(point["ev"]), float(point["ac"])
        if metric == "CPI":
            if ac == 0:
                return [], f"{point['period']} 的 AC 为 0，CPI 无法计算"
            value = ev / ac
        elif metric == "SPI":
            if pv == 0:
                return [], f"{point['period']} 的 PV 为 0，SPI 无法计算"
            value = ev / pv
        else:
            return [], "CFG-03.metric=custom 但未登记自定义偏差点算法"
        rows.append({"period": point["period"], "value": _round(value, config)})
    return rows, ""


def compute_deviation(evm: dict, config: dict) -> dict:
    """把每个测量期的偏差点映射为 CFG-03 的分档标签；不内置任何阈值。"""
    needed = ("CFG-01", "CFG-02", "CFG-03")
    missing = [key for key in needed if key not in config]
    if missing:
        return {"status": CANNOT, "detail": f"偏差分档需要 {missing}，配置未给出"}
    values, why = _deviation_values(evm, config)
    if why:
        return {"status": CANNOT, "detail": why}
    rows = []
    for row in values:
        band = band_for(row["value"], config)
        if band["status"] != PASS:
            return {"status": CANNOT, "detail": band["detail"]}
        rows.append({**row, "band": band["label"], "band_order": band["band"]})
    return {"status": PASS, "metric": config["CFG-03"]["metric"], "bands": rows}


def _check_deviation_config(data: dict, ctx: dict) -> list[dict]:
    blocked = _require_config(
        "deviation.thresholds_configured",
        ctx["config"],
        ("CFG-01", "CFG-02", "CFG-03"),
        "偏差分档",
    )
    if blocked:
        return [blocked]
    dimensions = ctx["config"]["CFG-01"]
    unavailable = []
    if "cost_account" in dimensions and "CFG-15" not in ctx["config"]:
        unavailable.append("CFG-15")
    if unavailable:
        return [
            _unknown(
                "deviation.thresholds_configured",
                f"CFG-01 含 {dimensions}，但缺少 {unavailable}",
            )
        ]
    return [_ok("deviation.thresholds_configured", f"分档维度 {dimensions} 的配置齐备")]


def _check_deviation_dimensions(data: dict, ctx: dict) -> list[dict]:
    if "CFG-01" not in ctx["config"]:
        return [_unknown("deviation.dimensions", "CFG-01 缺失，分档维度无法判定")]
    dimensions = ctx["config"]["CFG-01"]
    missing = []
    if "cost_account" in dimensions and not data.get("work_packages"):
        missing.append("cost_account")
    if "wbs_node" in dimensions and not any(
        item.get("wbs_ref") for item in data.get("work_packages", [])
    ):
        missing.append("wbs_node")
    if missing:
        return [
            _bad(
                "deviation.dimensions",
                f"CFG-01 要求按 {missing} 分档，但工件没有对应字段",
            )
        ]
    return [_ok("deviation.dimensions", "工件含配置要求的分档维度字段")]


def _check_deviation_unsupported(data: dict, ctx: dict) -> list[dict]:
    settings = ctx["config"].get("CFG-03")
    if not isinstance(settings, dict) or "metric" not in settings:
        return [
            _unknown(
                "deviation.custom_metric",
                "CFG-03.metric 缺失，偏差点算法无法判定",
            )
        ]
    if settings["metric"] == "custom":
        return [_unknown("deviation.custom_metric", "CFG-03.metric=custom 无机械算法")]
    return [_ok("deviation.custom_metric", "偏差点使用 SPI/CPI，可机械计算")]


def _check_deviation_bands(data: dict, ctx: dict) -> list[dict]:
    """核对工件声明的偏差档位与 CFG-03 边界、CFG-02 标签集一致。

    这是 CFG-03.boundaries 与 CFG-02.labels 在工件面的实际消费点：值由
    工件给出的 PV/EV/AC 复算，标签必须等于 `band_for()` 的结果，且必须
    落在 CFG-02 声明的标签集内；自定义算法不在此处猜测。
    """
    settings = ctx["config"].get("CFG-03")
    if not isinstance(settings, dict) or "metric" not in settings:
        return [
            _unknown("deviation.band_consistent", "CFG-03.metric 缺失，偏差分档无法判定")
        ]
    metric = settings["metric"]
    if metric not in ("SPI", "CPI"):
        return [
            _unknown(
                "deviation.band_consistent",
                f"CFG-03.metric={metric} 无机械分档算法",
            )
        ]
    palette = ctx["config"].get("CFG-02")
    labels = palette.get("labels") if isinstance(palette, dict) else None
    if not labels:
        return [
            _unknown(
                "deviation.band_consistent",
                "CFG-02.labels 缺失，档位标签集无法判定",
            )
        ]
    declared_metric = data.get("metric")
    if declared_metric != metric:
        return [
            _bad(
                "deviation.band_consistent",
                f"工件声明 metric={declared_metric}，与 CFG-03.metric={metric} 不一致",
            )
        ]
    points = data.get("points") or []
    if not points:
        return [_bad("deviation.band_consistent", "工件没有偏差点，分档无法核对")]
    mismatches = []
    for point in points:
        pv, ev, ac = float(point["pv"]), float(point["ev"]), float(point["ac"])
        if metric == "SPI":
            if pv == 0:
                return [
                    _unknown(
                        "deviation.band_consistent",
                        f"{point.get('period')} 的 PV 为 0，SPI 无法计算",
                    )
                ]
            value = _round(ev / pv, ctx["config"])
        else:
            if ac == 0:
                return [
                    _unknown(
                        "deviation.band_consistent",
                        f"{point.get('period')} 的 AC 为 0，CPI 无法计算",
                    )
                ]
            value = _round(ev / ac, ctx["config"])
        band = band_for(value, ctx["config"])
        if band["status"] != PASS:
            return [_unknown("deviation.band_consistent", band["detail"])]
        declared = point.get("band")
        if declared not in labels:
            mismatches.append(f"{point.get('period')}:{declared} 不在 CFG-02.labels")
        elif declared != band["label"]:
            mismatches.append(f"{point.get('period')}:{declared}≠{band['label']}")
    if mismatches:
        return [
            _bad(
                "deviation.band_consistent",
                f"偏差档位与 CFG-03/CFG-02 不一致：{mismatches}",
            )
        ]
    return [_ok("deviation.band_consistent", "偏差点档位均与 CFG-03 边界、CFG-02 标签一致")]


# ---------------------------------------------------------------- 挣值


def _ev_rule(config: dict) -> tuple[str | None, str]:
    settings = config.get("CFG-13")
    if not isinstance(settings, dict):
        return None, "CFG-13 缺失，挣值计量规则无法确定"
    rule = settings.get("rule")
    if rule not in ("0/100", "50/50", "percent_complete", "weighted_milestone"):
        return None, "CFG-13 未给出可识别的 rule，挣值计量规则无法确定"
    return rule, ""


def _earned_value(data: dict, config: dict) -> tuple[float | None, str]:
    rule, why = _ev_rule(config)
    if rule is None:
        return None, why
    if rule == "weighted_milestone":
        return None, "CFG-13=weighted_milestone，但工件未提供里程碑权重，EV 无法复算"
    total = 0.0
    for package in data.get("work_packages", []):
        budget = float(package["budget"])
        status = package["status"]
        if rule == "0/100":
            total += budget if status == "complete" else 0.0
        elif rule == "50/50":
            total += budget * (1.0 if status == "complete" else 0.5 if status == "in_progress" else 0.0)
        else:
            # percent_complete 是判定性输入：缺省 0 会把“没填”算成“没干”，
            # 不取默认，缺失即无法判定。
            if package.get("percent_complete") is None:
                return None, f"{package.get('id')} 缺少 percent_complete，EV 无法复算"
            percent = float(package["percent_complete"])
            total += budget * max(0.0, min(100.0, percent)) / 100.0
    return total, ""


def compute_evm(data: dict, config: dict) -> dict:
    """PV/EV/AC 派生指标与 EAC 三法；EAC 方法必须由工件显式给出。"""
    bac = float(data["bac"])
    method = data.get("eac_method")
    if method not in ("cpi", "cpi_spi", "atypical"):
        return {"status": CANNOT, "detail": "未显式给出 EAC 方法（cpi / cpi_spi / atypical）"}
    rows = []
    for point in data.get("measurements", []):
        pv, ev, ac = float(point["pv"]), float(point["ev"]), float(point["ac"])
        row = {
            "period": point["period"],
            "pv": pv,
            "ev": ev,
            "ac": ac,
            "sv": _round(ev - pv, config),
            "cv": _round(ev - ac, config),
            "spi": None,
            "cpi": None,
            "eac": None,
        }
        if pv == 0:
            return {"status": CANNOT, "detail": f"{point['period']} 的 PV 为 0，SPI 无法计算"}
        if ac == 0:
            return {"status": CANNOT, "detail": f"{point['period']} 的 AC 为 0，CPI 无法计算"}
        spi = ev / pv
        cpi = ev / ac
        row["spi"] = _round(spi, config)
        row["cpi"] = _round(cpi, config)
        if method == "cpi" and cpi == 0:
            return {"status": CANNOT, "detail": f"{point['period']} 的 CPI 为 0，EAC（cpi 法）无法计算"}
        if method == "cpi_spi" and (cpi == 0 or spi == 0):
            return {"status": CANNOT, "detail": f"{point['period']} 的 CPI 或 SPI 为 0，EAC（cpi_spi 法）无法计算"}
        if method == "cpi":
            row["eac"] = _round(bac / cpi, config)
        elif method == "cpi_spi":
            row["eac"] = _round(ac + (bac - ev) / (cpi * spi), config)
        else:
            row["eac"] = _round(ac + (bac - ev), config)
        rows.append(row)
    return {"status": PASS, "method": method, "rows": rows}


def _check_evm_formulas(data: dict, ctx: dict) -> list[dict]:
    result = compute_evm(data, ctx["config"])
    if result["status"] != PASS:
        return [_unknown("evm.formulas", result["detail"])]
    bad = [
        row["period"]
        for row in result["rows"]
        if row["spi"] is None or row["cpi"] is None or row["eac"] is None
    ]
    if bad:
        return [_bad("evm.formulas", f"派生指标缺失：{bad}")]
    return [
        _ok(
            "evm.formulas",
            f"逐期复算完成；EAC 方法 {result['method']}，共 {len(result['rows'])} 期",
        )
    ]


def _check_evm_measurement(data: dict, ctx: dict) -> list[dict]:
    computed, why = _earned_value(data, ctx["config"])
    if computed is None:
        return [_unknown("evm.ev_measurement", why)]
    if not data.get("measurements"):
        return [_unknown("evm.ev_measurement", "未提供 PV/EV/AC 测量值")]
    reported = float(data["measurements"][-1]["ev"])
    if abs(_round(computed, ctx["config"]) - _round(reported, ctx["config"])) > 1e-6:
        return [
            _bad(
                "evm.ev_measurement",
                f"按 CFG-13 复算的 EV={_round(computed, ctx['config'])} 与自报 EV={reported} 不符",
            )
        ]
    return [_ok("evm.ev_measurement", f"EV 按 CFG-13 复算一致（{ctx['config']['CFG-13']['rule']}）")]


def _check_evm_eac(data: dict, ctx: dict) -> list[dict]:
    needed = ("CFG-13",)
    blocked = _require_config("evm.eac_method", ctx["config"], needed, "挣值计量规则")
    if blocked:
        return [blocked]
    if data.get("eac_method") not in ("cpi", "cpi_spi", "atypical"):
        return [_bad("evm.eac_method", "EAC 方法未显式登记")]
    return [_ok("evm.eac_method", f"EAC 方法显式登记为 {data['eac_method']}")]


def _check_evm_budget(data: dict, ctx: dict) -> list[dict]:
    total = sum(float(package["budget"]) for package in data.get("work_packages", []))
    if abs(total - float(data["bac"])) > 1e-6:
        return [
            _bad(
                "evm.budget_consistent",
                f"BAC={data['bac']} 与工作包预算合计 {round(total, 6)} 不等",
            )
        ]
    return [_ok("evm.budget_consistent", "BAC 与工作包预算合计一致")]


def _check_evm_aliases(data: dict, ctx: dict) -> list[dict]:
    legacy = {"bcwp", "bcws", "acwp"} & {key.lower() for key in data}
    if legacy:
        return [_bad("evm.term_aliases", f"混用旧称：{sorted(legacy)}")]
    return [_ok("evm.term_aliases", "只使用 EV/PV/AC 一套主名")]


# ---------------------------------------------------------------- 审计留痕

AUDIT_FIELDS = (
    "seq",
    "run_id",
    "ts",
    "actor",
    "artifact_type",
    "artifact_digest",
    "config_digest",
    "rule_version",
    "checks_run",
    "exit_code",
    "evidence_paths",
    "prev_digest",
)


def _record_digest(record: dict) -> str:
    body = {key: value for key, value in record.items() if key != "prev_digest"}
    return "sha256:" + hashlib.sha256(canonical_bytes(body)).hexdigest()


def compute_audit_append(records: list[dict], record: dict) -> dict:
    """追加一条记录：序号递增、prev_digest 取上一条的摘要。"""
    if not records:
        base = {**record, "seq": 1, "prev_digest": "genesis"}
        return {"status": PASS, "record": base, "digest": _record_digest(base)}
    last = records[-1]
    base = {**record, "seq": int(last["seq"]) + 1, "prev_digest": _record_digest(last)}
    return {"status": PASS, "record": base, "digest": _record_digest(base)}


def _check_audit_fields(data: dict, ctx: dict) -> list[dict]:
    missing = [
        f"{record.get('run_id', '?')}.{field}"
        for record in data.get("records", [])
        for field in AUDIT_FIELDS
        if field not in record
    ]
    if missing:
        return [_bad("audit.required_fields", f"留痕字段缺失：{sorted(set(missing))}")]
    return [_ok("audit.required_fields", f"{len(data.get('records', []))} 条记录字段齐备")]


def _check_audit_chain(data: dict, ctx: dict) -> list[dict]:
    records = data.get("records", [])
    expected = "genesis"
    for index, record in enumerate(records):
        if record["prev_digest"] != expected:
            return [
                _bad(
                    "audit.chain_digest",
                    f"第 {index + 1} 条记录的 prev_digest 与上一条摘要不符",
                    f"records[{index}].prev_digest",
                )
            ]
        expected = _record_digest(record)
    return [_ok("audit.chain_digest", f"{len(records)} 条记录首尾相接")]


def _check_audit_sequence(data: dict, ctx: dict) -> list[dict]:
    seqs = [record["seq"] for record in data.get("records", [])]
    if seqs != list(range(1, len(seqs) + 1)):
        return [_bad("audit.sequence_strict", f"序号不是从 1 起的连续整数：{seqs}")]
    return [_ok("audit.sequence_strict", "序号严格递增且连续")]


def _check_audit_exit_code(data: dict, ctx: dict) -> list[dict]:
    bad = [
        record["run_id"]
        for record in data.get("records", [])
        if int(record["exit_code"]) not in (0, 1, 2, 3, 4)
    ]
    if bad:
        return [_bad("audit.exit_code_valid", f"退出码不在五值语义内：{bad}")]
    return [_ok("audit.exit_code_valid", "退出码均在 0–4 内")]


def _check_audit_evidence(data: dict, ctx: dict) -> list[dict]:
    missing = [
        record["run_id"]
        for record in data.get("records", [])
        if int(record["exit_code"]) != 0 and not record.get("evidence_paths")
    ]
    if missing:
        return [_bad("audit.evidence_present", f"非零结论缺少证据路径：{missing}")]
    return [_ok("audit.evidence_present", "非零结论均附证据路径")]


CHECK_REGISTRY = {
    "dep.ids_unique": _check_dep_ids_unique,
    "dep.endpoints_exist": _check_dep_endpoints,
    "dep.acyclic": _check_dep_acyclic,
    "dep.types_valid": _check_dep_types,
    "dep.wbs_mapping": _check_dep_wbs,
    "schedule.duration_limit": _check_duration_limit,
    "schedule.critical_path": _check_schedule_critical,
    "budget.accounts_registered": _check_budget_accounts,
    "budget.package_unique": _check_budget_unique,
    "budget.total_conserved": _check_budget_total,
    "budget.time_phased_sum": _check_budget_periods,
    "budget.currency_match": _check_budget_currency,
    "budget.wbs_reconciliation": _check_budget_wbs,
    "wbs.structure": _check_wbs_structure,
    "wbs.account_mapping": _check_wbs_accounts,
    "wbs.children_conserved": _check_wbs_children,
    "risk.required_fields": _check_risk_required,
    "risk.scale_in_range": _check_risk_scale,
    "risk.residual_le_initial": _check_risk_residual,
    "risk.residual_response": _check_risk_response,
    "risk.owner_registered": _check_risk_owner,
    "risk.category_registered": _check_risk_category,
    "risk.band_consistent": _check_risk_band,
    "status.dictionary_fields": _check_status_dictionary,
    "status.no_implicit_zero": _check_status_no_zero,
    "status.sample_grid": _check_status_grid,
    "status.account_registered": _check_status_account,
    "status.currency_match": _check_status_currency,
    "deviation.thresholds_configured": _check_deviation_config,
    "deviation.dimensions": _check_deviation_dimensions,
    "deviation.custom_metric": _check_deviation_unsupported,
    "deviation.band_consistent": _check_deviation_bands,
    "evm.formulas": _check_evm_formulas,
    "evm.ev_measurement": _check_evm_measurement,
    "evm.eac_method": _check_evm_eac,
    "evm.budget_consistent": _check_evm_budget,
    "evm.term_aliases": _check_evm_aliases,
    "evm.currency_match": _check_evm_currency,
    "audit.required_fields": _check_audit_fields,
    "audit.chain_digest": _check_audit_chain,
    "audit.sequence_strict": _check_audit_sequence,
    "audit.exit_code_valid": _check_audit_exit_code,
    "audit.evidence_present": _check_audit_evidence,
}

COMPUTE_REGISTRY = {
    "schedule.cpm": lambda inputs, config: compute_cpm(inputs["graph"]),
    "budget.rollup": lambda inputs, config: {
        "status": PASS,
        **compute_budget(inputs["budget"], config),
    },
    "risk.ranking": lambda inputs, config: compute_risk(inputs["risk"], config),
    "status.collect": lambda inputs, config: compute_status(inputs["status"], config),
    "deviation.map": lambda inputs, config: compute_deviation(inputs["evm"], config),
    "evm.metrics": lambda inputs, config: compute_evm(inputs["evm"], config),
    "audit.append": lambda inputs, config: compute_audit_append(
        inputs["audit"].get("records", []), inputs["record"]
    ),
}


# 检查项 → 其结论所依据的配置项。凡下沉到配置的判定，finding 必须携带
# `config_ref`（配置摘要 + 所依据项的逐项摘要），否则同一工件在两套配置下
# 会得出不同结论且事后不可分辨（`spec/PREDICATION_RULINGS.md` §0）。
CHECK_CONFIG_KEYS = {
    "budget.currency_match": ("CFG-09", "CFG-16"),
    "budget.total_conserved": ("CFG-09", "CFG-16"),
    "evm.currency_match": ("CFG-09", "CFG-16"),
    "status.currency_match": ("CFG-09", "CFG-16"),
    "schedule.duration_limit": ("CFG-17",),
    "budget.wbs_reconciliation": ("CFG-15",),
    "wbs.account_mapping": ("CFG-15",),
    "risk.category_registered": ("CFG-18",),
}


def _attach_config_ref(finding: dict, ctx: dict, keys: tuple[str, ...]) -> dict:
    ref = ctx.get("config_ref")
    if not keys or not isinstance(ref, dict):
        return finding
    items = ref.get("item_digests", {})
    enriched = dict(finding)
    enriched["config_ref"] = {
        "config_digest": ref.get("config_digest"),
        "item_digests": {key: items[key] for key in keys if key in items},
    }
    return enriched


def run_checks(names: list[str], data: dict, ctx: dict) -> list[dict]:
    """按契约声明的 `x-checks` 顺序执行检查；未注册名称由调用方先行拒绝。"""
    findings: list[dict] = []
    for name in names:
        handler = CHECK_REGISTRY.get(name)
        if handler is None:
            findings.append(_unknown(name, "检查未注册"))
            continue
        keys = CHECK_CONFIG_KEYS.get(name, ())
        findings.extend(
            _attach_config_ref(item, ctx, keys) for item in handler(data, ctx)
        )
    return findings
