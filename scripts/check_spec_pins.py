#!/usr/bin/env python3
"""规格区段绑定：GRAMMAR.md 全文、A.2、A.1、CHECKER_INPUT_SCHEMA.md **整文件**、
全部数据 schema、coverage.json 与 ACCESS_ZONES.md。

规则：
  1. 任一区段当前指纹与 scripts/spec-pins.json 不一致 → 阻断（先 --write）；
  2. `contracts/schema/` 下任何文件未登记为区段 → 阻断（自动发现，取代人工清单）；
  3. 区段相对 HEAD 有改动时，同一提交必须附合格的非同源复核记录，否则阻断；
  4. basis 只有两种合法形态：(a) 合格的非同源复核记录——指向**仓库外**存在的产物、
     `sha256：` 与之一致、`复核基线：` 是 HEAD 的祖先提交、唯一且等值的 `区段：`、
     **行尾**结论词（后面不得跟括号补充），并且**该基线处的同一区段内容必须与当前
     内容一致**——区段在基线之后被改过即 basis 失效，必须重新取证；(b) 固定字面量
     `无复核声明（不构成认可，不放行）`——它记录事实但**永不放行**，登记项会持续
     报错，只能 `git commit --no-verify` 并在 `scripts/no-review-declarations.json`
     与 `TODO.md` 到期项中留痕（AGENTS.md 3.5.3）。不存在“待复核/初始登记”通行证。

  5. A.2 的内容比较沿用 `check_three_table.a2_block_fingerprint` 的既有口径：
     复核签收行是“复核记录”本身，不是被签收的内容，不参与比较（除此行外，
     A.2 的其余文本仍逐字比较）。若签收行参与比较，写入复核记录这一动作就会让
     被签收对象失效，合格在结构上不可达。
     **排除范围仅限“那一条固定模板的签收行”**：须整行匹配
     `> 复核签收：外部复核基线 `<7–40 位十六进制>`；<YYYY-MM-DD>；A.2 指纹 `<12 位十六进制>``，
     行内不得含任何自由文本（批次 0088 甲方案：原括号叙述已移入
     `validation/reviews/2026-11-15-a2-signoff-record.md`）。A.2 内至多一行，且必须是
     区段最后一条非空行。任何不符合模板的行一律不排除、参与比较，从而该死判 basis 失效。
     理由与范围见 `validation/reviews/2026-11-15-a2-comparison-scope.md`。
     `--write` 只登记区段指纹，不生成也不改写签收行；签收行只能按上述固定模板人工写入，
     因而不存在“由工具重写签收行”的路径。
     另核验签收行事实（批次 0090；0092 收紧）：所载基线必须与登记 basis 的 `复核基线：`
     解析为同一提交且在仓库存在；日期须为合法日历日期，并与登记项同级字段
     `review_date`（`{"value": "YYYY-MM-DD", "origin": "executor"}`）一致。日期证据
     **只能**来自 `复核产物：` 所指文件自身：该文件须含**恰好一个**独占一行的专用记号
     `<!-- 复核日期：YYYY-MM-DD -->`，且该记号不得位于围栏代码块内；缺记号即报
     “日期未核验”。批次 0091 的独立 `日期记录：` 文件与任意位置的同日子串一律不再算
     佐证——执行方可以自建这类文件，等于自证。日期证据只在 `evaluate()` 中检查，
     不进入 `--write` 的结构门，否则“日期未核验”会让指纹刷新结构性不可达。
  6. 已判失效的对象可在登记项上带 `invalidated`（字符串原因）作为**显示层**标记：
     它不改变 basis 原文，也不改变判定（`valid_basis()` 仍是唯一依据）；检查器报错时
     附出该标记，且 basis 又变得可验证通过时会要求人工核实并移除标记。`--write` 原样
     保留该字段，不自动清除。
  7. `--write` 新增或变更的区段必须附 `--basis`（合格复核记录，或无复核字面量）。
     内容未变时也允许用合格复核记录替换无复核声明或已失效的 basis：只换 `basis`，
     不追加 `history`、不改指纹，使“声明 → 复核”在不改内容的前提下可达（T-213）。
  8. 每个登记项都持有内容锚 `anchor`（首次登记时的区段指纹）。内容变动时 `--write`
     不得静默重冻：变更项一律追加一条 `history` 记录（`from`、`to`、`reason`、`at`、
     `commit`），旧指纹永不丢弃；若本次写回的 basis 是无复核字面量，还必须显式给出
     `--change-reason`，否则 rc=2。`history` 只追加不覆盖，`evaluate()` 核对
     `anchor → history[].to` 的链与登记指纹首尾相接；无复核声明下的变更会作为**持续
     报错**保留（“已变更 N 次”），使“改动后重冻”与“未改动”可被区分。
  9. 按条钉扎（`mode: "entries"`，批次 0134/T-191，现仅 GLOSSARY 接口契约术语区段）：
     词条以标题行 `**T-F-0xx …**` 识别，每条指纹取“标题起至下一个词条标题前”
     （尾空行剥离，条间空行不参与指纹）；去掉全部词条后的剩余文字（组标题、
     前言、说明）单独登记为 `__residual__`，否则非词条文字成为钉扎盲区。
     登记形状为 `{mode, path, basis, entries: {id: {sha256, anchor, history?}}}`，
     不带区段级 sha256；旧区段形状一律明确报错、须显式迁移，不得静默当作空。
     id 重复报错；id 词法与编号连续性属内容检查，不在钉扎强制。basis 为区段级
     （继承原区段登记），基线比对逐条进行：基线处无此词条或内容不一致 → 该条
     basis 失效。`--write` 落盘单位为条目：内容未变的条目原样保留旧登记；
     已登记条目在区段中缺失时拒写（删除须显式重迁移）；`--write` 不做形状迁移；
     首败即弃、一次全量落盘保持不变。

记录文件放在 validation/reviews/ 下并在同一提交暂存；也可用 --review 指定。
这不是“签收人身份验证”：机器只能核对记录的存在与字段，不能验证复核者是谁。

用法：
  python3 scripts/check_spec_pins.py
  python3 scripts/check_spec_pins.py --write --basis "非同源复核：... 复核产物：/abs/report.md sha256：<64hex> 复核基线：3664b64"
  python3 scripts/check_spec_pins.py --write --basis "无复核声明（不构成认可，不放行）" --change-reason "收口 §3.5.3 计数"
  python3 scripts/check_spec_pins.py --review validation/reviews/20261114-xxx.md
退出码：0 = 一致；1 = 指纹未更新或缺少复核记录；2 = 解析/登记缺失、basis 不合格或变更未显式承担。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

PINS = Path("scripts/spec-pins.json")
REGISTRY = Path("scripts/no-review-declarations.json")
METHOD = "spec/methods/deterministic-checker.md"
SCHEMA = "spec/CHECKER_INPUT_SCHEMA.md"
AGENTS = "AGENTS.md"
SCHEMA_DIR = "contracts/schema"
CONCLUSIONS = ("实质收敛", "认可", "通过")
# 唯一允许的“无复核”字面量：它记录事实，但不构成认可、也不放行。
DECLARATION = "无复核声明（不构成认可，不放行）"
REGISTRY_FIELDS = ("reason", "missing_review", "due", "owner", "todo")


def load_registry(root: Path) -> dict:
    path = root / REGISTRY
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("spec", {}) if isinstance(data, dict) else {}


SECTIONS = (
    {"key": "GRAMMAR.md", "path": "GRAMMAR.md", "start": None, "end": None},
    {"key": f"{METHOD}#A.2", "path": METHOD, "start": "### A.2 ", "end": "### A.1 "},
    {"key": f"{METHOD}#A.1", "path": METHOD, "start": "### A.1 ", "end": None},
    {"key": SCHEMA, "path": SCHEMA, "start": None, "end": None},
    {"key": f"{AGENTS}#3.5", "path": AGENTS, "start": "#### 3.5 ", "end": "#### 3.6 "},
    {
        "key": "validation/checker-prototype/coverage.json",
        "path": "validation/checker-prototype/coverage.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/knowledge-entry.schema.json",
        "path": "contracts/schema/knowledge-entry.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/pilot-conflict.schema.json",
        "path": "contracts/schema/pilot-conflict.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/pm-slot-contract.schema.json",
        "path": "contracts/schema/pm-slot-contract.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/package-manifest.schema.json",
        "path": "contracts/schema/package-manifest.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/ontology-fixtures-manifest.schema.json",
        "path": "contracts/schema/ontology-fixtures-manifest.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/pilot-artifact.schema.json",
        "path": "contracts/schema/pilot-artifact.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/pilot-id-map.schema.json",
        "path": "contracts/schema/pilot-id-map.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/runtime-config.schema.json",
        "path": "contracts/schema/runtime-config.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "contracts/schema/runtime-config-lock.schema.json",
        "path": "contracts/schema/runtime-config-lock.schema.json",
        "start": None,
        "end": None,
    },
    {
        "key": "spec/ACCESS_ZONES.md",
        "path": "spec/ACCESS_ZONES.md",
        "start": None,
        "end": None,
    },
    {
        "key": "spec/D6_REBASELINE_PROPOSAL.md",
        "path": "spec/D6_REBASELINE_PROPOSAL.md",
        "start": None,
        "end": None,
    },
    {
        "key": f"{AGENTS}#1bis",
        "path": AGENTS,
        "start": "### 1bis ",
        "end": "### 2. ",
    },
    {
        # 按条钉扎（批次 0134/T-191）：key 保留原区段名以匹配既有 basis 的 `区段：`；
        # 起点扩至组标题，使前言/组标题落入残余段而非盲区。
        "key": "GLOSSARY.md#T-F-015",
        "path": "GLOSSARY.md",
        "start": "#### F. 接口契约术语",
        "end": "### 4. ",
        "mode": "entries",
    },
    {
        "key": "spec/clause-registry.json",
        "path": "spec/clause-registry.json",
        "start": None,
        "end": None,
    },
    {
        "key": "runtime/artifacts/deviation-report.schema.json",
        "path": "runtime/artifacts/deviation-report.schema.json",
        "start": None,
        "end": None,
    },
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SECTION_BY_KEY = {spec["key"]: spec for spec in SECTIONS}

A2_KEY = f"{METHOD}#A.2"
# A.2 的复核签收行记录“谁在何时核对了什么”，属于复核记录本身；
# `check_three_table.a2_block_fingerprint` 的既有口径也不含该行。
#
# 排除口径只认**固定模板的该一条签收行**（批次 0088 甲方案）：
#   > 复核签收：外部复核基线 `<7–40 位十六进制>`；<YYYY-MM-DD>；A.2 指纹 `<12 位十六进制>`
# 行内不得含任何自由文本；必须整行 `fullmatch`，行尾不得有任何额外文字。
# 任何只带 `复核签收：` 前缀、或格式不完整的行**一律参与比较**，不得剔除——否则
# 该前缀就成了可夹带正文的通道（插入一行 `复核签收：……把判定改成恒真` 即可绕过）。
# A.2 内至多一条，且必须位于区段尾部（最后一条非空行）。
A2_SIGNOFF_RE = re.compile(
    r"> 复核签收：外部复核基线 `(?P<baseline>[0-9a-f]{7,40})`；"
    r"(?P<date>\d{4}-\d{2}-\d{2})；A\.2 指纹 `(?P<fingerprint>[0-9a-f]{12})`"
)
# 日期证据的唯一形态（批次 0092）：复核产物中**恰好一个**独占一行的专用记号
#   <!-- 复核日期：YYYY-MM-DD -->
# 且不在围栏代码块内。执行方可以自建任何旁路文件（批次 0091 的 `日期记录：` 通道、
# 在 `/tmp` 造一份带行首记号的记录再改写 basis 与签收日期，全链 rc=0），因此除产物
# 自身记号外的佐证一律不认。
A2_MARKER_RE = re.compile(
    r"^[ \t]*<!--\s*复核日期：\s*(\d{4}-\d{2}-\d{2})\s*-->[ \t]*$"
)
FENCE_OPEN_RE = re.compile(r"^(```+|~~~+)")
# 按条钉扎（批次 0134/T-191）：词条以标题行识别；残余段承载非词条文字。
ENTRY_TITLE_RE = re.compile(r"^\*\*(T-F-[0-9]+)\b")
RESIDUAL = "__residual__"


def a2_marker_dates(text: str) -> list[str]:
    """复核产物中围栏代码块之外的专用记号日期（逐行扫描，围栏内不计）。"""
    stamps: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if fence is None:
            opened = FENCE_OPEN_RE.match(stripped)
            if opened:
                fence = opened.group(1)
                continue
            found = A2_MARKER_RE.fullmatch(line)
            if found:
                stamps.append(found.group(1))
        elif len(stripped) >= len(fence) and set(stripped) == {fence[0]}:
            fence = None
    return stamps


def resolve_commit(root: Path, ref: str) -> str | None:
    """把提交号（含缩写）解析为完整对象 id；不可解析返回 None。"""
    result = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() or None if result.returncode == 0 else None


def a2_date_evidence_errors(
    root: Path, key: str, basis: str | None, stamp: str
) -> list[str]:
    """登记日期须由 `复核产物：` 文件自身**恰好一个**专用记号佐证；否则“日期未核验”。"""
    artifact = re.search(r"复核产物：`?([^`\s；，、]+)`?", basis or "")
    if artifact is None:
        return [f"{key}：日期未核验：basis 无 `复核产物：`，无法核对日期 `{stamp}`"]
    path = Path(artifact.group(1))
    if not path.is_file():
        return [f"{key}：日期未核验：复核产物不存在，无法核对日期：{path}"]
    stamps = a2_marker_dates(path.read_text(encoding="utf-8", errors="replace"))
    if not stamps:
        return [
            f"{key}：日期未核验：复核产物 {path.name} 中缺少专用记号"
            f" `<!-- 复核日期：{stamp} -->`（须独占一行且不在围栏代码块内）"
        ]
    if len(stamps) > 1:
        return [
            f"{key}：日期未核验：复核产物 {path.name} 中出现 {len(stamps)} 个专用记号"
            "（只认恰好一个）"
        ]
    if stamps[0] != stamp:
        return [
            f"{key}：日期未核验：复核产物 {path.name} 的记号为 `{stamps[0]}`，"
            f"与登记日期 `{stamp}` 不一致"
        ]
    return []


def a2_signoff_fact_errors(
    root: Path, key: str, match: re.Match, basis: str | None
) -> list[str]:
    """签收行的结构核验：基线与 basis 一致且存在；日期为合法日历日期。

    日期是否有凭据属于证据核验，放在 `a2_signoff_date_errors()`，只在 `evaluate()`
    调用：若并入门内，“日期未核验”会让 A.2 的指纹刷新结构性不可达。
    """
    errors: list[str] = []
    text = basis or ""
    signed_baseline = match.group("baseline")
    signed_at = match.group("date")
    recorded = re.search(r"复核基线：`?([0-9a-f]{7,40})`?", text)
    if recorded is None:
        errors.append(
            f"{key}：basis 无可比对的 `复核基线：`，签收行基线 `{signed_baseline}`"
            f"与日期 `{signed_at}` 无法核验"
        )
        return errors
    if signed_baseline != recorded.group(1):
        signed_id = resolve_commit(root, signed_baseline)
        recorded_id = resolve_commit(root, recorded.group(1))
        if signed_id != recorded_id:
            errors.append(
                f"{key}：签收行基线 `{signed_baseline}` 与 basis "
                f"`复核基线：{recorded.group(1)}` 不一致"
            )
    if resolve_commit(root, signed_baseline) is None:
        errors.append(f"{key}：签收行基线不存在于仓库：{signed_baseline}")
    try:
        date.fromisoformat(signed_at)
    except ValueError:
        errors.append(f"{key}：签收行日期不是合法日历日期：{signed_at}")
    return errors


def a2_signoff_date_errors(
    root: Path, spec: dict, text: str, entry: dict | None
) -> list[str]:
    """日期核验（仅 evaluate）：登记日期、签收日期、产物记号三者一致。"""
    if spec["key"] != A2_KEY or not isinstance(entry, dict):
        return []
    body = section_text(text, spec["start"], spec["end"])
    match = next(
        (found for line in body.splitlines() if (found := A2_SIGNOFF_RE.fullmatch(line))),
        None,
    )
    if match is None:
        return []
    key = spec["key"]
    signed_at = match.group("date")
    registered = entry.get("review_date")
    value = registered.get("value") if isinstance(registered, dict) else None
    origin = registered.get("origin") if isinstance(registered, dict) else None
    if not value or not origin:
        return [
            f"{key}：日期未核验：登记项缺少 `review_date`"
            "（`{\"value\": \"YYYY-MM-DD\", \"origin\": \"executor\"}`）"
        ]
    errors: list[str] = []
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        errors.append(f"{key}：日期未核验：登记的 `review_date.value` 不是合法日历日期：{value}")
    if value != signed_at:
        errors.append(
            f"{key}：日期未核验：签收行日期 `{signed_at}` 与登记日期 `{value}` 不一致"
        )
    errors.extend(
        a2_date_evidence_errors(root, key, entry.get("basis"), value)
    )
    return errors


def a2_signoff_errors(
    root: Path, spec: dict, text: str, basis: str | None = None
) -> list[str]:
    """A.2 只允许一条固定模板签收行，必须在区段尾部，且事实可核验。"""
    if spec["key"] != A2_KEY:
        return []
    body = section_text(text, spec["start"], spec["end"])
    content = [line for line in body.splitlines() if line.strip()]
    matches = [
        (index, A2_SIGNOFF_RE.fullmatch(line))
        for index, line in enumerate(content)
        if A2_SIGNOFF_RE.fullmatch(line)
    ]
    if len(matches) > 1:
        return [
            f"{spec['key']}：复核签收行至多一行（实得 {len(matches)} 行模板签收行）；"
            "多行签收不得被当作复核记录剔除，须保留唯一一条"
        ]
    if not matches:
        return []
    index, match = matches[0]
    errors: list[str] = []
    if index != len(content) - 1:
        errors.append(
            f"{spec['key']}：复核签收行必须是区段最后一条非空行"
            f"（当前位于倒数第 {len(content) - index} 行）"
        )
    errors.extend(a2_signoff_fact_errors(root, spec["key"], match, basis))
    return errors


def comparable_text(spec: dict, text: str) -> str:
    """按区段定位取文本；A.2 只去掉那一条固定模板签收行，其余逐字比较。"""
    body = section_text(text, spec["start"], spec["end"])
    if spec["key"] != A2_KEY:
        return body
    return "\n".join(
        line for line in body.splitlines() if not A2_SIGNOFF_RE.fullmatch(line)
    ).rstrip("\n")


def baseline_section(root: Path, sha: str, spec: dict) -> str | None:
    """按区段定位规则，从 `git show <sha>:<path>` 中取出同一区段文本。"""
    shown = subprocess.run(
        ["git", "show", f"{sha}:{spec['path']}"], cwd=root, capture_output=True
    )
    if shown.returncode != 0:
        return None
    try:
        return comparable_text(spec, shown.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None


def discover_schema_files(root: Path) -> list[str]:
    """`contracts/schema/` 下全部文件（含子目录）；未登记为区段即视为漏钉。"""
    directory = root / SCHEMA_DIR
    if not directory.is_dir():
        return []
    return sorted(
        path.relative_to(root).as_posix()
        for path in directory.rglob("*")
        if path.is_file()
    )


def valid_basis(root: Path, text: str, key: str) -> tuple[bool, str]:
    """basis 只接受合格的非同源复核记录；“无复核声明”记录事实但永不通过。"""
    text = text.strip()
    if text == DECLARATION:
        return False, (
            "无复核声明：不构成认可，也不放行（例外只能 --no-verify 提交，并须在 "
            "scripts/no-review-declarations.json 与 TODO.md 到期项中留痕）"
        )
    if "非同源复核：" not in text:
        return False, "缺少 `非同源复核：` 前缀"
    artifact = re.search(r"复核产物：`?([^`\s；，、]+)`?", text)
    if artifact is None:
        return False, "缺少 `复核产物：<路径>`"
    artifact_path = Path(artifact.group(1))
    if not artifact_path.exists():
        return False, f"复核产物不存在：{artifact_path}"
    try:
        artifact_path.resolve().relative_to(root.resolve())
    except ValueError:
        pass
    else:
        return False, "复核产物位于本仓库内；转录件只作索引，不能作为 basis"
    baseline = re.search(r"复核基线：`?([0-9a-f]{7,40})`?", text)
    if baseline is None:
        return False, "缺少 `复核基线：<提交号>`"
    sha = baseline.group(1)
    exists = subprocess.run(
        ["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=root, capture_output=True
    )
    if exists.returncode != 0:
        return False, f"复核基线不存在：{sha}"
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", sha, "HEAD"],
        cwd=root,
        capture_output=True,
    )
    if ancestor.returncode != 0:
        return False, f"复核基线不是 HEAD 的祖先提交（无关提交）：{sha}"
    recorded = re.search(r"sha256：`?([0-9a-f]{64})`?", text)
    if recorded is None:
        return False, "缺少 `sha256：<64 位十六进制>`"
    if digest(artifact_path) != recorded.group(1):
        return False, "`sha256` 与复核产物不一致"
    segments = re.findall(r"区段：\s*`?([^`\s；，、]+)`?", text)
    if segments != [key]:
        return False, f"`区段：` 必须精确等于 {key} 且只出现一次"
    if re.search(r"结论：\s*(?:不|未|无法)", text) is not None:
        return False, "结论词被否定（`不予`/`未`/`无法` 前缀）"
    if re.search(
        rf"结论：\s*(?:{'|'.join(CONCLUSIONS)})(?=[ \t]*(?:$|[；;。]))", text, re.M
    ) is None:
        return False, (
            f"缺少结论词或其后紧跟补充说明（{'/'.join(CONCLUSIONS)}）；"
            "结论词后只允许行尾或 `；`/`。` 分隔，不得跟括号"
        )
    spec = SECTION_BY_KEY.get(key)
    if spec is None:
        return False, f"未登记的区段：{key}"
    if spec.get("mode") == "entries":
        # 按条钉扎：内容比对逐条进行（evaluate_entries），区段整体不再比对。
        return True, ""
    base_text = baseline_section(root, sha, spec)
    if base_text is None:
        return False, f"复核基线 {sha} 中不存在区段 {key} 的源文件或起点"
    try:
        current_text = comparable_text(
            spec, (root / spec["path"]).read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as exc:
        return False, f"无法定位当前区段 {key}：{exc}"
    if base_text != current_text:
        return False, (
            f"basis 失效：复核基线 {sha} 处的区段 {key} 内容与当前内容不一致，"
            "需重新取证（复核只对基线处的内容负责）"
        )
    return True, ""


def writable(root: Path, text: str, key: str) -> tuple[bool, str]:
    """`--write` 放行口径：合格复核记录，或无复核字面量（后者写入后仍会报错）。"""
    if text.strip() == DECLARATION:
        return True, ""
    return valid_basis(root, text, key)


def upgrade_basis(
    root: Path, key: str, old: dict | str | None, bases: list[str]
) -> str | None:
    """内容未变时的 basis 升级：无复核声明或已失效的旧 basis 可换成合格复核记录。

    只换 basis：不追加 history、不改指纹。旧 basis 已合格或多候选均不合格时返回 None。
    """
    if not bases:
        return None
    stored = old.get("basis") if isinstance(old, dict) else None
    if (
        isinstance(stored, str)
        and stored != DECLARATION
        and valid_basis(root, stored, key)[0]
    ):
        return None
    for text in bases:
        candidate = text.strip()
        if candidate == DECLARATION:
            continue
        if valid_basis(root, candidate, key)[0]:
            return candidate
    return None


HISTORY_FIELDS = ("section", "path", "from", "to", "reason", "at", "commit", "summary")


def history_summary(section: str, path: str, old: str, new: str, reason: str,
                    at: str, commit: str) -> str:
    """供人直接阅读的变更说明，避免只留一对十六进制。"""
    return (
        f"{at}（HEAD {commit[:7] or '未知'} 之后的工作区改动）："
        f"区段 {section}（{path}）指纹自 {old[:12]} 变为 {new[:12]}；"
        f"理由：{reason}"
    )


def head_commit(root: Path) -> str:
    """写入时的 HEAD；变更记录里的“提交”指本次变更将要跟进的提交。"""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def history_errors(
    key: str, registered: str | None, entry: dict, basis: str | None = None
) -> list[str]:
    """内容锚与变更历史：`anchor → history[].to` 必须与登记指纹首尾相接。

    这一项解决“改动后 --write 重冻”与“未改动”错误集合逐字相同的问题：无复核
    声明下的任何变更都会在历史里留下旧指纹，并作为持续报错保留。
    """
    anchor = entry.get("anchor")
    if not isinstance(anchor, str) or re.fullmatch(r"[0-9a-f]{64}", anchor) is None:
        return [f"{key}：登记项缺少内容锚 `anchor`（须运行一次 --write 迁移）"]
    history = entry.get("history")
    if history is None:
        history = []
    if not isinstance(history, list):
        return [f"{key}：`history` 必须是数组（只追加，不覆盖）"]
    errors: list[str] = []
    if registered is not None and anchor != registered and not history:
        errors.append(
            f"{key}：内容锚与登记指纹不一致（锚 {anchor[:12]}，登记 {registered[:12]}）"
            "且无变更历史；不得静默重冻，须由 --write 追加记录"
        )
    expected = anchor
    for index, record in enumerate(history, 1):
        if not isinstance(record, dict):
            errors.append(f"{key}：第 {index} 条变更记录不是对象")
            return errors
        missing = [field for field in HISTORY_FIELDS if not record.get(field)]
        if missing:
            errors.append(f"{key}：第 {index} 条变更记录缺少字段 {', '.join(missing)}")
            return errors
        if record["from"] != expected:
            errors.append(
                f"{key}：变更历史链在第 {index} 条断裂（上一条到 {expected[:12]}，"
                f"本条从 {str(record['from'])[:12]} 起）；旧指纹不得删除或改写"
            )
            return errors
        expected = record["to"]
    if history and registered is not None and expected != registered:
        errors.append(
            f"{key}：变更历史末条到 {expected[:12]}，与登记指纹 "
            f"{registered[:12]} 不一致（历史被改写或指纹被单独重冻）"
        )
    effective_basis = basis if basis is not None else entry.get("basis")
    if history and effective_basis == DECLARATION:
        errors.append(
            f"{key}：无复核声明下区段内容已变更 {len(history)} 次"
            f"（锚 {anchor[:12]} → 当前 {str(registered)[:12]}；"
            f"最近理由：{history[-1].get('reason')}）；旧内容未经复核，须重新取证"
        )
    return errors


def write_entries_section(
    root: Path,
    spec: dict,
    text: str,
    old: dict | str | None,
    bases: list[str],
    reason: str,
    stamp: str,
    commit: str,
) -> tuple[dict | None, list[str], int, str | None]:
    """按条落盘：未变条目原样保留旧登记；新增/变更须 writable basis；缺失拒写。

    `--write` 不做形状迁移：旧区段形状（含未登记）一律 rc=2，须显式迁移。
    已登记条目在区段中缺失同样拒写：登记不得被静默丢弃，删除须显式重迁移。
    返回（新登记项, 问题列表, 新增或变更条目数, 首个无复核变更条目的旧指纹）。
    """
    key = spec["key"]
    try:
        actual_entries, split_errors = split_entries(text, spec["start"], spec["end"])
    except ValueError as exc:
        return None, [f"区段 {key}：{exc}"], 0, None
    if split_errors:
        return None, [f"区段 {key}：{problem}" for problem in split_errors], 0, None
    if (
        not isinstance(old, dict)
        or old.get("mode") != "entries"
        or not isinstance(old.get("entries"), dict)
        or "sha256" in old
    ):
        return None, [
            f"区段 {key}：登记仍是旧区段形状（或未登记）；--write 不做形状迁移，"
            "须先显式迁移为 entries 形状"
        ], 0, None
    old_entries = old["entries"]
    missing = [eid for eid in old_entries if eid not in actual_entries]
    if missing:
        return None, [
            f"区段 {key}：已登记条目在区段中缺失（{', '.join(missing)}）；"
            "--write 不静默丢弃登记，删除须显式重迁移"
        ], 0, None
    new_entries: dict[str, dict] = {}
    changed_count = 0
    decl_old_sha: str | None = None
    chosen: str | None = None
    for eid, body in actual_entries.items():
        actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
        item = old_entries.get(eid)
        if isinstance(item, dict) and item.get("sha256") == actual:
            # 内容未变：原样保留旧登记（含 anchor/history/invalidated 等字段）。
            new_entries[eid] = item
            continue
        if chosen is None:
            match = next((t for t in bases if writable(root, t, key)[0]), None)
            if match is None:
                why = writable(root, bases[0], key)[1] if bases else "缺少 --basis"
                verb = (
                    "新增"
                    if not isinstance(item, dict) or item.get("sha256") is None
                    else "有变更"
                )
                return None, [
                    f"区段 {key} 词条 {eid} {verb}，但 --basis 不合格：{why}"
                ], 0, None
            chosen = match.strip()
        changed_count += 1
        old_sha = item.get("sha256") if isinstance(item, dict) else None
        if old_sha is None:
            # 首次登记该条目：建立内容锚，不产生变更记录。
            new_entries[eid] = {"sha256": actual, "anchor": actual}
            continue
        old_anchor = item.get("anchor")
        history = list(item.get("history") or [])
        if chosen == DECLARATION:
            if decl_old_sha is None:
                decl_old_sha = old_sha
            record_reason = reason
        else:
            baseline = re.search(r"复核基线：`?([0-9a-f]{7,40})`?", chosen)
            record_reason = (
                f"合格复核记录：{baseline.group(1)}" if baseline else "合格复核记录"
            )
        item_key = f"{key}#{eid}"
        history.append(
            {
                "section": item_key,
                "path": spec["path"],
                "from": old_sha,
                "to": actual,
                "reason": record_reason,
                "at": stamp,
                "commit": commit,
                "summary": history_summary(
                    item_key, spec["path"], old_sha, actual, record_reason, stamp, commit
                ),
            }
        )
        updated = {
            "sha256": actual,
            "anchor": old_anchor if isinstance(old_anchor, str) else old_sha,
            "history": history,
        }
        if item.get("invalidated"):
            updated["invalidated"] = item["invalidated"]
        if item.get("review_date"):
            updated["review_date"] = item["review_date"]
        new_entries[eid] = updated
    result = {
        "mode": "entries",
        "path": spec["path"],
        "basis": (
            chosen
            or upgrade_basis(root, key, old, bases)
            or old.get("basis")
            or DECLARATION
        ),
        "entries": new_entries,
    }
    if old.get("migrated_from"):
        result["migrated_from"] = old["migrated_from"]
    if old.get("invalidated"):
        result["invalidated"] = old["invalidated"]
    if old.get("review_date"):
        result["review_date"] = old["review_date"]
    return result, [], changed_count, decl_old_sha


def write_sections(
    root: Path,
    pins_path: Path,
    current: dict[str, str],
    previous: dict,
    bases: list[str],
    change_reason: str,
) -> tuple[int, list[str]]:
    """登记区段指纹。内容变动必须显式承担：追加历史；无复核声明还须变更理由。"""
    structural: list[str] = []
    for spec in SECTIONS:
        old = previous.get(spec["key"])
        if isinstance(old, str):
            old = {"sha256": old}
        structural.extend(
            a2_signoff_errors(
                root,
                spec,
                current[spec["key"]],
                old.get("basis") if isinstance(old, dict) else None,
            )
        )
    if structural:
        return 2, [f"区段 {problem}" for problem in structural]

    sections: dict[str, dict] = {}
    changed: list[str] = []
    upgraded: list[str] = []
    chosen: dict[str, str] = {}
    declaration_changes: list[str] = []
    reason = change_reason.strip()
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    commit = head_commit(root)
    old_sha_by_key: dict[str, str] = {}
    for spec in SECTIONS:
        key = spec["key"]
        if spec.get("mode") == "entries":
            built, problems, entry_changed, decl_sha = write_entries_section(
                root, spec, current[key], previous.get(key), bases, reason, stamp, commit
            )
            if problems:
                return 2, problems
            sections[key] = built
            if entry_changed:
                changed.append(key)
            if decl_sha is not None:
                declaration_changes.append(key)
                old_sha_by_key[key] = decl_sha
            continue
        actual = fingerprint(current[key], spec["start"], spec["end"])
        old = previous.get(key)
        if isinstance(old, str):
            old = {"sha256": old}
        old_sha = old.get("sha256") if isinstance(old, dict) else None
        old_anchor = old.get("anchor") if isinstance(old, dict) else None
        old_history = old.get("history") if isinstance(old, dict) else None
        history = list(old_history) if isinstance(old_history, list) else []
        if old_sha is None or old_sha != actual:
            match = next(
                (text for text in bases if writable(root, text, key)[0]), None
            )
            if match is None:
                why = (
                    writable(root, bases[0], key)[1]
                    if bases
                    else "缺少 --basis"
                )
                verb = "新增" if old_sha is None else "有新增或变更"
                return 2, [f"区段 {key} {verb}，但 --basis 不合格：{why}"]
            chosen[key] = match.strip()
        if old_sha is None:
            # 首次登记：建立内容锚，不产生变更记录。
            anchor = actual
        elif old_sha != actual:
            changed.append(key)
            old_sha_by_key[key] = old_sha
            anchor = old_anchor if isinstance(old_anchor, str) else old_sha
            if chosen[key] == DECLARATION:
                declaration_changes.append(key)
                record_reason = reason
            else:
                baseline = re.search(
                    r"复核基线：`?([0-9a-f]{7,40})`?", chosen[key]
                )
                record_reason = (
                    f"合格复核记录：{baseline.group(1)}" if baseline else "合格复核记录"
                )
            history.append(
                {
                    "section": key,
                    "path": spec["path"],
                    "from": old_sha,
                    "to": actual,
                    "reason": record_reason,
                    "at": stamp,
                    "commit": commit,
                    "summary": history_summary(
                        key, spec["path"], old_sha, actual, record_reason, stamp, commit
                    ),
                }
            )
        else:
            anchor = old_anchor if isinstance(old_anchor, str) else actual
            replacement = upgrade_basis(root, key, old, bases)
            if replacement is not None:
                chosen[key] = replacement
                upgraded.append(key)
        entry = {
            "sha256": actual,
            "path": spec["path"],
            "anchor": anchor,
            "basis": chosen.get(key)
            or (old or {}).get("basis")
            or DECLARATION,
        }
        if history:
            entry["history"] = history
        # 显式失效标记与日期只能人工增删；--write 原样保留。
        if isinstance(old, dict) and old.get("invalidated"):
            entry["invalidated"] = old["invalidated"]
        if isinstance(old, dict) and old.get("review_date"):
            entry["review_date"] = old["review_date"]
        sections[key] = entry

    if declaration_changes and not reason:
        return 2, [
            f"区段 {key} 内容已变更且 basis 为无复核声明，"
            f"必须用 --change-reason 说明理由（旧指纹 {old_sha_by_key[key][:12]} "
            "不得被重冻抹平）"
            for key in declaration_changes
        ]

    pins = {
        "version": 1,
        "note": (
            "规格区段指纹。区段新增或改动必须 --write --basis；basis 只接受合格的非同源"
            "复核记录，或无复核字面量（后者不放行，须 --no-verify 并在 "
            "scripts/no-review-declarations.json 与 TODO.md 到期项留痕）。"
            "每个登记项带内容锚 anchor；变更只追加 history（旧指纹永不丢弃），"
            "无复核声明下的变更还须 --change-reason。"
            "指纹只证明内容一致，不证明签收人身份。"
        ),
        "sections": sections,
    }
    pins_path.write_text(
        json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return 0, [
        f"[完成] 已登记 {len(sections)} 个规格区段指纹"
        f"（本次新增或变更 {len(changed)} 个，basis 升级 {len(upgraded)} 个）。"
    ]



def section_text(text: str, start: str | None, end: str | None) -> str:
    lines = text.splitlines()
    if start is None:
        return "\n".join(line.rstrip() for line in lines).strip("\n")
    begin = next((i for i, line in enumerate(lines) if line.startswith(start)), None)
    if begin is None:
        raise ValueError(f"找不到区段起点 {start!r}")
    finish = len(lines)
    for index in range(begin + 1, len(lines)):
        if end is not None and lines[index].startswith(end):
            finish = index
            break
    chunk = [line.rstrip() for line in lines[begin:finish]]
    while chunk and not chunk[-1]:
        chunk.pop()
    return "\n".join(chunk)


def fingerprint(text: str, start: str | None, end: str | None) -> str:
    return hashlib.sha256(section_text(text, start, end).encode("utf-8")).hexdigest()


def split_entries(
    text: str, start: str | None, end: str | None
) -> tuple[dict[str, str], list[str]]:
    """按条切分：词条=标题行至下一词条标题前；残余段=其余文字（均去尾空行）。

    条间空行归属前一条但被尾空行剥离，不参与指纹——在末尾新增词条不会改动
    前一条的指纹。id 重复报错（保留首条）；id 词法（`T-F-\\d{3}`）与编号连续性
    属内容检查，不在钉扎强制。
    """
    body = section_text(text, start, end)
    lines = body.splitlines()
    titles: list[tuple[int, str]] = []
    errors: list[str] = []
    seen: set[str] = set()
    for index, line in enumerate(lines):
        match = ENTRY_TITLE_RE.match(line)
        if match is None:
            continue
        eid = match.group(1)
        if eid in seen:
            errors.append(f"词条 id 重复：{eid}（同一区段内 id 必须唯一）")
            continue
        seen.add(eid)
        titles.append((index, eid))
    entries: dict[str, str] = {}
    covered: set[int] = set()
    for position, (begin, eid) in enumerate(titles):
        finish = titles[position + 1][0] if position + 1 < len(titles) else len(lines)
        covered.update(range(begin, finish))
        chunk = lines[begin:finish]
        while chunk and not chunk[-1]:
            chunk.pop()
        entries[eid] = "\n".join(chunk)
    residual = [line for index, line in enumerate(lines) if index not in covered]
    while residual and not residual[-1]:
        residual.pop()
    return {RESIDUAL: "\n".join(residual), **entries}, errors


def baseline_entries(root: Path, sha: str, spec: dict) -> dict[str, str] | None:
    """复核基线处的同一区段按同一切分规则取词条；不可取或切分报错返回 None。"""
    shown = subprocess.run(
        ["git", "show", f"{sha}:{spec['path']}"], cwd=root, capture_output=True
    )
    if shown.returncode != 0:
        return None
    try:
        entries, errors = split_entries(
            shown.stdout.decode("utf-8"), spec["start"], spec["end"]
        )
    except (UnicodeDecodeError, ValueError):
        return None
    return None if errors else entries


def load_pins(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "sections": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def valid_review(root: Path, reviews: list[str], key: str) -> bool:
    pattern = re.compile(rf"区段：`?{re.escape(key)}`?")
    for text in reviews:
        if pattern.search(text) is None:
            continue
        if not any(word in text for word in CONCLUSIONS):
            continue
        ok, _ = valid_basis(root, text, key)
        if ok:
            return True
    return False


def evaluate_entries(
    root: Path,
    spec: dict,
    text: str,
    head_text: str | None,
    entry: dict | str | None,
    reviews: list[str],
) -> list[str]:
    """按条判定：逐条指纹、残余段、逐条基线比对、按条的 HEAD 改动检查。

    切分失败或 id 重复只报该类错；旧区段形状明确报错，不静默当作空。
    basis 为区段级：合格时对指纹相符的条目逐条做基线比对（基线处无此词条
    或内容不一致 → 该条 basis 失效）；无复核声明永不放行。
    """
    key = spec["key"]
    try:
        actual_entries, split_errors = split_entries(text, spec["start"], spec["end"])
    except ValueError as exc:
        return [f"{key}：{exc}"]
    if split_errors:
        return [f"{key}：{problem}" for problem in split_errors]
    if (
        not isinstance(entry, dict)
        or entry.get("mode") != "entries"
        or not isinstance(entry.get("entries"), dict)
        or "sha256" in entry
    ):
        return [
            f"{key}：登记仍是旧区段形状（或缺少 entries 映射）；按条钉扎须显式迁移，"
            "不得静默当作空（--write 不做形状迁移）"
        ]
    errors: list[str] = []
    basis = entry.get("basis")
    basis_ok = False
    if not basis:
        errors.append(f"{key}：登记项缺少 basis 裁定依据")
    else:
        ok, why = valid_basis(root, basis, key)
        if not ok:
            marked = entry.get("invalidated")
            suffix = f"；存储层已显式标记失效：{marked}" if marked else ""
            errors.append(f"{key}：basis 不合格：{why}{suffix}")
        elif entry.get("invalidated"):
            errors.append(
                f"{key}：存储层标记 basis 失效（{entry['invalidated']}），"
                "但当前 basis 可验证通过；须人工核实后移除该标记（--write 不自动清除）"
            )
        else:
            basis_ok = True
    baseline_map: dict[str, str] | None = None
    if basis_ok:
        recorded = re.search(r"复核基线：`?([0-9a-f]{7,40})`?", basis)
        if recorded is not None:
            baseline_map = baseline_entries(root, recorded.group(1), spec)
    registered_entries = entry["entries"]
    for eid, body in actual_entries.items():
        item_key = f"{key}#{eid}"
        actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
        item = registered_entries.get(eid)
        if not isinstance(item, dict) or item.get("sha256") is None:
            label = "残余段尚未登记" if eid == RESIDUAL else "词条未登记"
            errors.append(f"{item_key}：{label}（运行 --write 登记）")
            continue
        registered = item["sha256"]
        if registered != actual:
            label = "残余段指纹未更新" if eid == RESIDUAL else "词条指纹未更新"
            errors.append(
                f"{item_key}：{label}（当前 {actual[:12]}，登记 {registered[:12]}）"
            )
            continue
        errors.extend(history_errors(item_key, registered, item, basis=basis))
        if basis_ok:
            if baseline_map is None:
                errors.append(f"{item_key}：basis 失效：无法取复核基线处的区段内容")
            elif eid not in baseline_map:
                errors.append(
                    f"{item_key}：basis 失效：复核基线处无此词条（新增内容未经复核）"
                )
            elif baseline_map[eid] != body:
                errors.append(
                    f"{item_key}：basis 失效：基线处内容与当前不一致，需重新取证"
                )
    for eid in registered_entries:
        if eid not in actual_entries:
            errors.append(f"{key}#{eid}：已登记但区段中缺失")
    head_entries: dict[str, str] = {}
    head_comparable = False
    if head_text is not None:
        try:
            head_entries, head_split_errors = split_entries(
                head_text, spec["start"], spec["end"]
            )
            head_comparable = not head_split_errors
        except ValueError:
            head_comparable = False
    if head_comparable:
        changed_ids = [
            eid
            for eid in dict.fromkeys([*actual_entries, *head_entries])
            if actual_entries.get(eid) != head_entries.get(eid)
        ]
    else:
        changed_ids = list(actual_entries)
    if changed_ids and not valid_review(root, reviews, key):
        errors.append(
            f"{key}：词条已改动（{', '.join(changed_ids)}）但同一提交缺少合格的"
            f"非同源复核记录（需含且仅含一条 `区段：{key}`、结论词 "
            f"{'/'.join(CONCLUSIONS)}，且 `复核产物：` 指向仓库外文件、`sha256：` "
            "与之一致、`复核基线：` 指向仓库内存在的提交；区段改动后须重新取证）"
        )
    return errors


def evaluate(
    root: Path,
    current: dict[str, str],
    head: dict[str, str | None],
    pins: dict[str, dict],
    reviews: list[str],
    registry: dict | None = None,
) -> list[str]:
    errors: list[str] = []
    for spec in SECTIONS:
        key = spec["key"]
        if key not in current:
            errors.append(f"{key}：当前文件缺失")
            continue
        if spec.get("mode") == "entries":
            errors.extend(
                evaluate_entries(
                    root, spec, current[key], head.get(key), pins.get(key), reviews
                )
            )
            continue
        actual = fingerprint(current[key], spec["start"], spec["end"])
        entry = pins.get(key)
        if isinstance(entry, str):
            entry = {"sha256": entry}
        registered = entry.get("sha256") if isinstance(entry, dict) else None
        if registered is None:
            errors.append(f"{key}：指纹未登记（运行 --write）")
        elif registered != actual:
            errors.append(
                f"{key}：指纹未更新（当前 {actual[:12]}，登记 {registered[:12]}）"
            )
        errors.extend(
            a2_signoff_errors(
                root,
                spec,
                current[key],
                entry.get("basis") if isinstance(entry, dict) else None,
            )
        )
        # 日期证据只在 evaluate 中核验，不进 --write 的结构门（批次 0092）。
        errors.extend(
            a2_signoff_date_errors(root, spec, current[key], entry)
        )
        if isinstance(entry, dict):
            basis = entry.get("basis")
            if not basis:
                errors.append(f"{key}：登记项缺少 basis 裁定依据")
            else:
                ok, why = valid_basis(root, basis, key)
                if not ok:
                    marked = entry.get("invalidated")
                    suffix = f"；存储层已显式标记失效：{marked}" if marked else ""
                    errors.append(f"{key}：basis 不合格：{why}{suffix}")
                elif entry.get("invalidated"):
                    errors.append(
                        f"{key}：存储层标记 basis 失效（{entry['invalidated']}），"
                        "但当前 basis 可验证通过；须人工核实后移除该标记"
                        "（--write 不自动清除）"
                    )
            errors.extend(history_errors(key, registered, entry))
        head_text = head.get(key)
        changed = head_text is None or fingerprint(head_text, spec["start"], spec["end"]) != actual
        if changed and not valid_review(root, reviews, key):
            errors.append(
                f"{key}：区段已改动但同一提交缺少合格的非同源复核记录"
                f"（需含且仅含一条 `区段：{key}`、结论词 {'/'.join(CONCLUSIONS)}，"
                "且 `复核产物：` 指向仓库外文件、`sha256：` 与之一致、"
                "`复核基线：` 指向仓库内存在的提交，复核基线处的区段内容与当前一致；"
                "区段改动后须重新取证）"
            )
    if registry is None:
        try:
            registry = load_registry(root)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{REGISTRY}：无法解析（{exc}）")
            registry = {}
    for key, entry in sorted(pins.items()):
        if isinstance(entry, dict) and entry.get("basis") == DECLARATION:
            if key not in registry:
                errors.append(
                    f"{key}：无复核声明未在 {REGISTRY} 登记"
                    "（须含缺哪份复核、到期里程碑、责任人）"
                )
    for key, info in sorted(registry.items()):
        entry = pins.get(key)
        if not isinstance(entry, dict):
            errors.append(f"{REGISTRY}：登记项 {key} 不是已登记区段")
            continue
        if entry.get("basis") != DECLARATION:
            errors.append(f"{REGISTRY}：{key} 已有复核记录，应删除该例外登记")
        if not isinstance(info, dict):
            errors.append(f"{REGISTRY}：{key} 的登记项必须是对象")
            continue
        missing = [field for field in REGISTRY_FIELDS if not info.get(field)]
        if missing:
            errors.append(f"{REGISTRY}：{key} 缺少字段 {', '.join(missing)}")
    declared = {spec["path"] for spec in SECTIONS}
    for path in discover_schema_files(root):
        if path not in declared:
            errors.append(
                f"{path}：`{SCHEMA_DIR}/` 下的文件未登记为规格区段（自动发现；"
                "新增 schema 必须同批登记）"
            )
    for key in sorted(set(pins) - {spec["key"] for spec in SECTIONS}):
        errors.append(f"{key}：登记项指向未定义的区段")
    return errors


def read_head(root: Path, path: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"HEAD:{path}"], cwd=root, capture_output=True, text=True
    )
    return result.stdout if result.returncode == 0 else None


def staged_reviews(root: Path) -> list[str]:
    listed = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=AM"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    texts = []
    for name in listed.stdout.split():
        if name.startswith("validation/reviews/") and name.endswith(".md"):
            path = root / name
            if path.exists():
                texts.append(path.read_text(encoding="utf-8"))
    return texts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由脚本位置推断")
    parser.add_argument("--pins", help="登记文件；默认 scripts/spec-pins.json")
    parser.add_argument("--review", action="append", default=[], help="复核记录文件，可重复")
    parser.add_argument("--write", action="store_true", help="按当前内容重写区段指纹")
    parser.add_argument(
        "--basis",
        action="append",
        default=[],
        help="非同源复核记录（新增或变更区段时必填；可重复，按 `区段：` 匹配对应区段）",
    )
    parser.add_argument(
        "--change-reason",
        default="",
        help="内容变更理由；basis 为无复核字面量时必填（写入 history，旧指纹保留）",
    )
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    pins_path = Path(args.pins) if args.pins else root / PINS

    try:
        current = {
            spec["key"]: (root / spec["path"]).read_text(encoding="utf-8")
            for spec in SECTIONS
        }
        pins = load_pins(pins_path)
        previous = pins.get("sections", {})
        if args.write:
            code, messages = write_sections(
                root, pins_path, current, previous, args.basis, args.change_reason
            )
            for message in messages:
                print(message if code == 0 else f"[错误] {message}")
            return code
        head = {spec["key"]: read_head(root, spec["path"]) for spec in SECTIONS}
        reviews = [
            Path(path).read_text(encoding="utf-8") for path in args.review
        ] or staged_reviews(root)
        errors = evaluate(root, current, head, previous, reviews)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"[错误] 解析失败：{exc}")
        return 2

    for error in errors:
        print(f"[错误] {error}")
    registered = len(pins.get("sections", {}))
    print(
        f"规格区段绑定：区段 {len(SECTIONS)}，已登记 {registered}，"
        f"复核记录 {len(reviews)}，问题 {len(errors)}"
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
