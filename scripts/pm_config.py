#!/usr/bin/env python3
"""配置解释器：按 CFG-01～CFG-19 求值，不设默认、不关闭检查（批次 0095）。

职责边界（`spec/D6_REBASELINE_PROPOSAL.md` 9.1–9.4）：

- 只消费配置，不发明配置。判定性项缺失即 `cannot_evaluate`（退出码 3），
  不回落为通过；只有 CFG-10/CFG-11 允许取 schema 里的默认值，并在
  `config_used.defaulted` 中登记。
- 结构性错误（类型、越界、未注册键、未注册摘要）→ `config_invalid`（2）；
  项间矛盾（采样口径与采样集不匹配、分档不连续等）→ `config_incomplete`（2）；
  与 `config.lock.json` 摘要不一致 → `config_drift`（1）。
- 配置只能调严或调宽：本模块不提供任何关闭检查的入口，遇到 `disable`
  类字段由 schema 拒绝。
- 采样口径（CFG-04/05/06/07/08）是“使用技能时约定”的配置项：本模块只
  按已给出的口径计算采样点，不内置任何默认周期或默认采样集。

零第三方依赖：只用标准库（`datetime`、`zoneinfo`、`fractions`）。

用法：
  python3 scripts/pm_config.py --check <config.json> [--lock <config.lock.json>]
  python3 scripts/pm_config.py --digest <config.json>
  python3 scripts/pm_config.py --sample <config.json> --start 2026-01-01 --end 2026-01-15
  python3 scripts/pm_config.py --self-check
退出码：与解释器一致（0/1/2/3/4）。
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import config_codes
from pm_schema import SchemaError, validate

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "contracts/schema/runtime-config.schema.json"
LOCK_SCHEMA_PATH = ROOT / "contracts/schema/runtime-config-lock.schema.json"

CFG_IDS = tuple(f"CFG-{index:02d}" for index in range(1, 20))
NON_JUDGMENTAL = ("CFG-10", "CFG-11")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

EXIT_OK = 0
EXIT_VIOLATION = 1
EXIT_INVALID = 2
EXIT_CANNOT = 3


class ConfigUnavailable(Exception):
    """解释器自身不可用（schema 缺失、schema 非法）：退出码 4。"""


@dataclass
class ConfigState:
    path: str
    raw: dict
    config: dict
    schema: dict
    snapshot: dict
    findings: list[dict] = field(default_factory=list)
    defaulted: tuple[str, ...] = ()
    unavailable: bool = False

    @property
    def exit_code(self) -> int:
        return exit_for_findings(self.findings)

    def has(self, *keys: str) -> bool:
        return all(key in self.config for key in keys)

    def require(self, keys: tuple[str, ...], purpose: str) -> list[dict]:
        """能力求值前的配置门槛：缺项一律 cannot_evaluate，不取默认。"""
        missing = [key for key in keys if key not in self.config]
        if not missing:
            return []
        return [
            {
                "check": "config.required",
                "status": "cannot_evaluate",
                "detail": f"{purpose} 需要 {missing}，配置未给出",
                "exit_code": EXIT_CANNOT,
            }
        ]


def _finding(code: str, detail: str) -> dict:
    return {"code": code, "detail": detail, "exit_code": config_codes.classify(code)}


def exit_for_findings(findings: list[dict]) -> int:
    """求值优先级：结构非法(2) > 不可判定(3) > 漂移/矛盾(1) > 通过(0)。

    `config_incomplete` 的退出码是 2（见 9.3），因此与结构非法同档。
    判定性项缺失（`cannot_evaluate`）高于漂移：漂移是与既有快照的比对结论，
    不可判定表示本轮结论没有机械依据，不能靠“漂移了”代替“判不了”。
    """
    codes = {item.get("code") for item in findings if item.get("code")}
    if codes & {"config_invalid", "config_incomplete"}:
        return EXIT_INVALID
    if "cannot_evaluate" in codes:
        return EXIT_CANNOT
    if "config_drift" in codes:
        return EXIT_VIOLATION
    return EXIT_OK


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigUnavailable(f"{path}：不可读取：{exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigUnavailable(f"{path}：不可解析：{exc}") from exc
    except UnicodeDecodeError as exc:
        raise ConfigUnavailable(f"{path}：不可解析：{exc}") from exc


def load_schema(path: Path) -> dict:
    return load_json(path)


def _apply_defaults(value: object, schema: dict) -> tuple[object, bool]:
    """按 schema 的 `default` 递归补足缺失子字段；返回 (值, 是否使用了默认)。"""
    used = False
    if isinstance(value, dict) and isinstance(schema.get("properties"), dict):
        result = dict(value)
        for name, child in schema["properties"].items():
            if name in result:
                filled, child_used = _apply_defaults(result[name], child)
                result[name] = filled
                used = used or child_used
            elif isinstance(child, dict) and "default" in child:
                result[name] = child["default"]
                used = True
        return result, used
    return value, used


def effective_config(raw: dict, schema: dict) -> tuple[dict, tuple[str, ...]]:
    """产出实际参与判定的配置：只有非判定性项会被补默认值。"""
    config = raw.get("config", raw)
    config = dict(config) if isinstance(config, dict) else {}
    properties = (
        schema.get("properties", {}).get("config", {}).get("properties", {})
    )
    defaulted: list[str] = []
    for key in NON_JUDGMENTAL:
        child = properties.get(key)
        if not isinstance(child, dict):
            continue
        if key not in config:
            filled, _ = _apply_defaults({}, child)
            if filled:
                config[key] = filled
                defaulted.append(key)
        else:
            filled, used = _apply_defaults(config[key], child)
            config[key] = filled
            if used:
                defaulted.append(key)
    return config, tuple(sorted(defaulted))


def _interpreter_findings(config: dict) -> list[dict]:
    """schema 覆盖不到的“项间关系”：分档连续性、采样集、刻度、科目表。"""
    findings: list[dict] = []

    # CFG-03：分档边界必须按 order 升序、无重叠、连续覆盖、标签不降级。
    bands = config.get("CFG-03", {})
    if isinstance(bands, dict) and isinstance(bands.get("boundaries"), list):
        rows = bands["boundaries"]
        ordered = sorted(rows, key=lambda row: row.get("order", 0))
        if [row.get("order") for row in ordered] != list(range(1, len(rows) + 1)):
            findings.append(_finding("config_invalid", "CFG-03.order 必须是 1..n 的排列"))
        previous_upper = None
        labels = [row.get("label") for row in ordered]
        if len(set(labels)) != len(labels):
            findings.append(_finding("config_invalid", "CFG-03 档位标签重复"))
        for index, row in enumerate(ordered):
            lower, upper = row.get("lower"), row.get("upper")
            if not isinstance(lower, (int, float)) or not isinstance(upper, (int, float)):
                continue
            if lower >= upper:
                findings.append(
                    _finding("config_invalid", f"CFG-03 第 {index + 1} 档 lower 不小于 upper")
                )
            if previous_upper is not None and abs(lower - previous_upper) > 1e-9:
                findings.append(
                    _finding(
                        "config_incomplete",
                        f"CFG-03 第 {index + 1} 档从 {lower} 开始，与上一档上界 {previous_upper} 不连续",
                    )
                )
            previous_upper = upper
        levels = config.get("CFG-02", {}).get("levels")
        if isinstance(levels, int) and levels != len(rows):
            findings.append(
                _finding(
                    "config_incomplete",
                    f"CFG-02.levels={levels} 与 CFG-03 边界数 {len(rows)} 不等",
                )
            )
        labels = config.get("CFG-02", {}).get("labels")
        if isinstance(labels, list) and [row.get("label") for row in ordered] != labels:
            findings.append(
                _finding("config_incomplete", "CFG-02.labels 与 CFG-03 逐档标签不一致")
            )

    # CFG-05：分数 ∈ (0,1]、分母 ≤10、去重升序、必含 1。
    fractions = config.get("CFG-05")
    if isinstance(fractions, list):
        if any(not (0 < value <= 1) for value in fractions):
            findings.append(_finding("config_invalid", "CFG-05 分数必须落在 (0,1]"))
        if fractions != sorted(set(fractions)):
            findings.append(_finding("config_invalid", "CFG-05 必须去重且升序"))
        if not any(abs(value - 1.0) < 1e-12 for value in fractions):
            findings.append(_finding("config_incomplete", "CFG-05 必须含 1（周期末必采）"))
        for value in fractions:
            denominator = round(1 / value) if value else 0
            if denominator < 1 or denominator > 10 or abs(value - 1 / denominator) > 1e-9:
                findings.append(
                    _finding("config_invalid", f"CFG-05 分数 {value} 的分母超过 10")
                )

    # CFG-14：刻度尺寸、标签数一致、分档连续覆盖 1..scale²。
    risk = config.get("CFG-14")
    if isinstance(risk, dict):
        size = {"3x3": 3, "5x5": 5}.get(risk.get("scale"))
        if size is not None:
            if len(risk.get("probability_labels", [])) != size:
                findings.append(_finding("config_incomplete", "CFG-14 概率标签数与刻度不符"))
            if len(risk.get("impact_labels", [])) != size:
                findings.append(_finding("config_incomplete", "CFG-14 影响标签数与刻度不符"))
            bands = risk.get("bands", [])
            ordered = sorted(bands, key=lambda row: row.get("order", 0))
            if [row.get("order") for row in ordered] != list(range(1, len(bands) + 1)):
                findings.append(_finding("config_invalid", "CFG-14.bands.order 必须是 1..n"))
            previous = 0
            for row in ordered:
                lower, upper = row.get("lower"), row.get("upper")
                if isinstance(lower, int) and lower != previous + 1:
                    findings.append(
                        _finding("config_incomplete", "CFG-14 分档未连续覆盖评分区间")
                    )
                if isinstance(upper, int):
                    previous = upper
            if previous != size * size:
                findings.append(
                    _finding(
                        "config_incomplete",
                        f"CFG-14 分档上界 {previous} 未覆盖 {size * size}",
                    )
                )

    # CFG-15：编码唯一、父科目存在、无环。
    ledger = config.get("CFG-15")
    if isinstance(ledger, dict) and isinstance(ledger.get("accounts"), list):
        accounts = ledger["accounts"]
        codes = [item.get("code") for item in accounts if isinstance(item, dict)]
        duplicates = sorted({code for code in codes if codes.count(code) > 1})
        if duplicates:
            findings.append(_finding("config_invalid", f"CFG-15 科目编码重复：{duplicates}"))
        parents = {
            item.get("code"): item.get("parent_code")
            for item in accounts
            if isinstance(item, dict)
        }
        for code, parent in parents.items():
            if parent is not None and parent not in parents:
                findings.append(
                    _finding("config_invalid", f"CFG-15 上级科目不存在：{code} → {parent}")
                )
        for code in parents:
            seen = {code}
            cursor = parents.get(code)
            while cursor is not None:
                if cursor in seen:
                    findings.append(_finding("config_invalid", f"CFG-15 科目表成环：{code}"))
                    break
                seen.add(cursor)
                cursor = parents.get(cursor)

    # CFG-08：节假日区间合法、时区存在。
    calendar = config.get("CFG-08")
    if isinstance(calendar, dict):
        for item in calendar.get("holidays", []):
            if isinstance(item, dict) and item.get("from", "") > item.get("to", ""):
                findings.append(_finding("config_invalid", "CFG-08 节假日 from 晚于 to"))
        try:
            ZoneInfo(calendar.get("timezone", ""))
        except (ZoneInfoNotFoundError, ValueError):
            findings.append(
                _finding("config_invalid", f"CFG-08 时区不可用：{calendar.get('timezone')}")
            )
    return findings


def _lock_item_findings(lock: object, config: dict) -> list[dict]:
    """逐项摘要重算：整体 `config_digest` 覆盖不到 `item_digests` 自身。

    依据：`spec/D6_REBASELINE_PROPOSAL.md` 9.4——`item_digests` 是可比较性的
    诊断凭据；单条被篡改时仅比对整体摘要发现不了，必须逐项重算。
    """
    if not isinstance(lock, dict):
        return []
    digests = lock.get("item_digests")
    if not isinstance(digests, dict):
        return []
    findings: list[dict] = []
    tampered = sorted(
        key
        for key in digests
        if key in config and digests[key] != config_codes.item_digest(config[key])
    )
    if tampered:
        findings.append(
            _finding("config_drift", f"config.lock 的逐项摘要与配置不符：{tampered}")
        )
    missing = sorted(
        key for key in config if key in config_codes.CFG_IDS and key not in digests
    )
    if missing:
        findings.append(
            _finding("config_drift", f"config.lock 缺少逐项摘要：{missing}")
        )
    # 反向差集：锁里有、配置里没有的项同样是漂移（配置删项或锁加塞），
    # 只做单向校验会让“锁多一项”静默通过（第八批复核 §2.2）。
    extra = sorted(key for key in digests if key not in config)
    if extra:
        findings.append(
            _finding("config_drift", f"config.lock 逐项摘要含配置没有的项：{extra}")
        )
    return findings


def evaluate(
    config_path: Path,
    lock_path: Path | None = None,
    schema_path: Path = SCHEMA_PATH,
) -> ConfigState:
    """加载并求值配置；结构性失败也返回状态，由调用方按退出码分流。

    三档通则（PREDICATION_RULINGS §11）：配置路径不可读＝缺失（3）；
    配置/锁自身不可解析＝配置越出合法 JSON 形状（config_invalid 2）；
    只有程序自带的 schema 不可用才上抛 ConfigUnavailable（4，与输入无关）。
    """
    schema = load_schema(schema_path)
    try:
        raw = load_json(config_path)
    except ConfigUnavailable as exc:
        if isinstance(exc.__cause__, OSError):
            # 配置路径不可读：本轮没有可求值的输入，判 cannot_evaluate（3）。
            return ConfigState(
                path=str(config_path),
                raw={},
                config={},
                schema=schema,
                snapshot=config_codes.build_snapshot({}, ()),
                findings=[
                    _finding("cannot_evaluate", f"配置路径不可读取，本轮无法判定：{exc}")
                ],
                unavailable=True,
            )
        # 配置自身不可解析：配置是输入而非被判定对象，越出合法 JSON 形状
        # 归 config_invalid（2），不再上抛成程序不可用（4）（D-5）。
        return ConfigState(
            path=str(config_path),
            raw={},
            config={},
            schema=schema,
            snapshot=config_codes.build_snapshot({}, ()),
            findings=[_finding("config_invalid", f"配置不可解析：{exc}")],
            unavailable=True,
        )
    # 去重键＝(类别, 归一化路径, 约束关键字)（D-6）：kind 取 JSON Schema
    # 约束关键字名，机器稳定、与文案无关；同路径不同约束各算一错。
    # 无 kind 的单源 finding（跨项关系/锁/缺失汇总）保留 (类别, 说明) 旧键。
    entries: list[tuple[tuple, dict]] = []

    def add(code: str, detail: str, path: str = "", kind: str = "") -> None:
        # 未知键例外（RULINGS §11）：additionalProperties/pattern（patternProperties）/
        # unknown_key 三种约束对同一顶层未注册键表达的是同一个事实，
        # 按 (code, 归一化路径) 折叠、不按 kind 分——这不是「不同 kind 两个
        # 缺陷」的情形。仅限 config.X 一层且 X 未注册；嵌套未注册字段不折叠。
        name = path[len("config."):] if path.startswith("config.") else ""
        # patternProperties 的路径形如 config.<key:CFG-99>，归一化为 config.CFG-99。
        if name.startswith("<key:") and name.endswith(">"):
            name = name[len("<key:"):-1]
        if (
            kind in ("additionalProperties", "pattern", "unknown_key")
            and name
            and name not in CFG_IDS
            and "." not in name
            and "[" not in name
        ):
            key = (code, f"config.{name}")
        else:
            key = (code, path, kind) if kind else (code, detail)
        entries.append((key, _finding(code, detail)))

    lock = None
    if lock_path is not None:
        try:
            lock = load_json(lock_path)
        except ConfigUnavailable as exc:
            if isinstance(exc.__cause__, OSError):
                # 锁不可读：摘要比对缺依据，判 3 后按无锁继续（D-5）。
                add("cannot_evaluate", f"锁路径不可读取，摘要比对无法进行：{exc}")
            else:
                add("config_invalid", f"锁不可解析：{exc}")
        else:
            if not isinstance(lock, dict):
                # 锁存在但形状无效（null/数组/标量）：不是“没有锁”，
                # 不得静默当作无锁退 0（批次 0138）。
                add(
                    "config_invalid",
                    f"锁存在但顶层不是对象：{type(lock).__name__}",
                )
                lock = None

    try:
        structural = validate(raw, schema)
    except (TypeError, AttributeError) as exc:
        # 程序自带 schema 形状坏（如 config.type=123、properties=[]）：
        # 内核无法完成校验，与输入无关，归 4（批次 0138，与 SchemaError 同口径）。
        raise ConfigUnavailable(f"schema 形状非法，内核无法校验：{exc}") from exc

    for error in structural:
        path = str(error.get("path", ""))
        kind = str(error.get("kind", ""))
        # 必填缺失统一交给值循环出具（在场对象必填子字段缺失＝配置不合法 2；
        # 判定性顶层缺失由 config_findings 汇总为 3），结构路不再对
        # $.config 下的缺失另报一条，避免同一缺失双路各记。
        if kind == "required" and path.startswith("$.config"):
            continue
        norm = path[2:] if path.startswith("$.") else path
        add("config_invalid", f"{path}：{error['message']}", norm, kind)

    if any(str(error.get("kind", "")) == "type" for error in structural):
        # 结构短路（批次 0138）：检出类型错误后不得再用 raw.get/config.get
        # 消费非对象输入——顶层 []/null、config 非对象、CFG-02 为字符串
        # 此前都在下游崩成 TypeError/AttributeError 混码 1。形状违约即 2，
        # 后续值解释失去机械依据，不再出具。
        config, defaulted = {}, ()
    else:
        try:
            config, defaulted = effective_config(raw, schema)
            value_items = config_codes.value_findings(config, schema)
        except (TypeError, AttributeError) as exc:
            # 短路之后此处异常只能来自 schema 自身形状（如 properties=[]
            # 漏过内核自检）：程序自带件不可用，归 4（批次 0138）。
            raise ConfigUnavailable(f"schema 形状非法，内核无法校验：{exc}") from exc
        for item in value_items:
            add(item["code"], item["detail"], item["path"], item["kind"])
        for item in config_codes.config_findings(config, lock, None):
            if item.get("code"):
                add(
                    item["code"],
                    str(item.get("detail", "")),
                    str(item.get("path", "")),
                    str(item.get("kind", "")),
                )
        for item in _lock_item_findings(lock, config):
            add(item["code"], str(item.get("detail", "")))
        for item in _interpreter_findings(config):
            add(item["code"], str(item.get("detail", "")))

    unique: list[dict] = []
    seen: set[tuple] = set()
    for key, item in entries:
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)

    snapshot = config_codes.build_snapshot(config, defaulted)
    return ConfigState(
        path=str(config_path),
        raw=raw if isinstance(raw, dict) else {},
        config=config,
        schema=schema,
        snapshot=snapshot,
        findings=unique,
        defaulted=defaulted,
    )


def comparability(left: dict, right: dict) -> dict:
    """按 9.4 比较两份配置快照：摘要不同即 `incomparable`。"""
    left_items = left.get("item_digests", {})
    right_items = right.get("item_digests", {})
    differing = sorted(
        key
        for key in set(left_items) | set(right_items)
        if left_items.get(key) != right_items.get(key)
    )
    return {
        "comparable": not differing,
        "differing": differing,
        "defaulted": sorted(set(left.get("defaulted", [])) | set(right.get("defaulted", []))),
        "config_digest_left": left.get("config_digest"),
        "config_digest_right": right.get("config_digest"),
    }


def _parse_moment(text: str, tz: ZoneInfo) -> datetime:
    try:
        if len(text) == 10:
            return datetime.combine(date.fromisoformat(text), datetime.min.time(), tz)
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return moment if moment.tzinfo else moment.replace(tzinfo=tz)
    except ValueError as exc:
        raise ValueError(f"不可解析的时间：{text}") from exc


def _calendar(calendar: dict, start: date, end: date) -> tuple[list[date], set[str]]:
    holidays: set[str] = set()
    for item in calendar.get("holidays", []):
        cursor = date.fromisoformat(item["from"])
        last = date.fromisoformat(item["to"])
        while cursor <= last:
            holidays.add(cursor.isoformat())
            cursor += timedelta(days=1)
    days = []
    cursor = start
    while cursor <= end:
        days.append(cursor)
        cursor += timedelta(days=1)
    return days, holidays


def sample_points(start: str, end: str, config: dict) -> dict:
    """按 CFG-04/05/06/07/08 计算采样点；缺配置即抛 `RuntimeError`（映射为 3）。"""
    required = ("CFG-04", "CFG-08")
    missing = [key for key in required if key not in config]
    if missing:
        raise RuntimeError(f"采样需要 {missing}，配置未给出")
    calendar = config["CFG-08"]
    tz = ZoneInfo(calendar["timezone"])
    first = _parse_moment(start, tz)
    last = _parse_moment(end, tz)
    if last < first:
        raise ValueError("采样区间的终点早于起点")
    workdays = calendar.get("workdays")
    if not isinstance(workdays, list) or not workdays:
        raise RuntimeError("采样需要 CFG-08.workdays（项目工作周），配置未给出")
    workdays = set(workdays)
    days, holidays = _calendar(calendar, first.date(), last.date())
    eligible = [
        day for day in days if WEEKDAYS[day.weekday()] in workdays and day.isoformat() not in holidays
    ]
    if not eligible:
        raise RuntimeError("采样区间内没有符合项目日历的采样日")
    mode = config["CFG-04"]
    # 两种采样模式共用同一日历口径：basis 只认配置，不内置“按工作日”。
    basis = config.get("CFG-06")
    if basis not in ("workday", "calendar"):
        raise RuntimeError("采样需要 CFG-06（workday/calendar），配置未给出")

    def stamp(day: date) -> str:
        return datetime.combine(day, first.time(), tz).isoformat()

    points: list[dict] = []
    if mode == "milestone_fraction":
        domain = eligible if basis == "workday" else days
        total = len(domain)
        for fraction in config.get("CFG-05", []):
            index = max(1, math.ceil(fraction * total))
            points.append(
                {"label": f"{round(fraction * 100)}%", "at": stamp(domain[index - 1])}
            )
    else:
        step = config.get("CFG-07")
        if not isinstance(step, dict):
            raise RuntimeError("固定间隔采样需要 CFG-07")
        allowed = set(eligible if basis == "workday" else days)
        unit, size = step["unit"], step["n"]
        cursor = first
        while cursor <= last:
            if cursor.date() in allowed:
                points.append({"label": f"{size}{unit}", "at": cursor.isoformat()})
            if unit == "hour":
                cursor += timedelta(hours=size)
            elif unit == "day":
                cursor += timedelta(days=size)
            elif unit == "week":
                cursor += timedelta(weeks=size)
            else:
                month_index = cursor.month - 1 + size
                year = cursor.year + month_index // 12
                month = month_index % 12 + 1
                day = min(cursor.day, 28)
                cursor = cursor.replace(year=year, month=month, day=day)
    return {"mode": mode, "points": points}


def band_for(value: float, config: dict) -> dict:
    """按 CFG-03 把偏差点映射为状态标签；不在覆盖区间即 `cannot_evaluate`。"""
    bands = config.get("CFG-03", {}).get("boundaries", [])
    for row in sorted(bands, key=lambda item: item.get("order", 0)):
        if row["lower"] <= value <= row["upper"]:
            return {"status": "pass", "label": row["label"], "band": row["order"]}
    return {
        "status": "cannot_evaluate",
        "detail": f"偏差点 {value} 不在 CFG-03 覆盖区间内",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行期配置解释器")
    parser.add_argument("--check", metavar="CONFIG", help="对配置实例求值")
    parser.add_argument("--lock", metavar="LOCK", help="config.lock.json 路径")
    parser.add_argument("--digest", metavar="CONFIG", help="输出配置快照")
    parser.add_argument("--sample", metavar="CONFIG", help="计算采样点")
    parser.add_argument("--start", help="采样区间起点（YYYY-MM-DD 或 ISO 时间）")
    parser.add_argument("--end", help="采样区间终点")
    parser.add_argument("--self-check", action="store_true", help="核验配置 schema 设计约束")
    args = parser.parse_args(argv)

    if args.self_check:
        return config_codes.main(["--self-check"])
    try:
        if args.digest:
            state = evaluate(Path(args.digest), Path(args.lock) if args.lock else None)
            print(json.dumps(state.snapshot, ensure_ascii=False, indent=2, sort_keys=True))
            return state.exit_code
        if args.check:
            state = evaluate(Path(args.check), Path(args.lock) if args.lock else None)
            print(json.dumps(state.findings, ensure_ascii=False, indent=2, sort_keys=True))
            return state.exit_code
        if args.sample:
            if not args.start or not args.end:
                print("[错误] --sample 需要 --start 与 --end")
                return EXIT_INVALID
            state = evaluate(Path(args.sample))
            if state.exit_code in (EXIT_INVALID, EXIT_VIOLATION):
                print(json.dumps(state.findings, ensure_ascii=False, indent=2))
                return state.exit_code
            print(json.dumps(sample_points(args.start, args.end, state.config), ensure_ascii=False, indent=2))
            return EXIT_OK
    except ConfigUnavailable as exc:
        # 配置不可用已在 evaluate 内分流（不可读 3 / 不可解析 2）；
        # 能走到这里的只有程序自身 schema 不可用，与输入无关，归 4（D-5）。
        print(f"[错误] 配置解释器不可用：{exc}")
        return 4
    except SchemaError as exc:
        # 程序自带 schema 结构损坏（内核自检失败）：与输入无关，归 4，
        # 与 pm_check 的同类出口一致（批次 0137）。此前落入通用异常混码 1。
        print(f"[错误] 配置解释器不可用：schema 内核：{exc}")
        return 4
    except (RuntimeError, ValueError) as exc:
        print(f"[不可判定] {exc}")
        return EXIT_CANNOT
    parser.print_help()
    return EXIT_INVALID


if __name__ == "__main__":
    sys.exit(main())
