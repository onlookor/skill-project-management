#!/usr/bin/env python3
"""阻断式检查：按目录分区执行 CONSTITUTION.md 第 13.3 条的准入条件。

依据：`CONSTITUTION.md` 第 13 条、`spec/ACCESS_ZONES.md`、ADR-0018。
只扫描已被 git 跟踪的文件——未跟踪文件由 .gitignore 拦截，已跟踪文件才是
“会进入公开仓库”的内容（覆盖范围缺口见 GAP_LEDGER G-020）。

判定轴（任一命中即非零退出）：
  分区
    RM-ZONE     路径未在 `spec/ACCESS_ZONES.md` 登记，或区的扩展名与文件不符；
                未归类默认 fail-closed
  全区分硬约束
    RM-MAGIC    文件头是 PDF/ZIP/GZIP/PNG/JPEG/TIFF/RAR/7Z/PostScript/OLE/DjVu
    RM-EXT      文档/电子书/扫描件/压缩包等扩展名
    RM-BINARY   出现 NUL 字节或无法按 UTF-8 解码
    RM-SIZE     单文件超过 512 KiB
    RM-CONTROL  出现除制表符/换行以外的 C0 控制字符
    RM-MOJIBAKE 出现 U+FFFD 替换字符
    RM-BASE64   256 字符以上的 base64 长串，或 64 字符以上且解码后是二进制魔数
  数据区（D）
    RM-SCHEMA-LINT schema 自身不完整：数组缺 maxItems/items（items 不接受 true/false
                或元组）、字符串缺 maxLength（enum/const 不豁免）、对象缺
                additionalProperties:false（或受 maxProperties+propertyNames
                约束的映射）、关键字不在支持白名单、使用未纳入支持面的关键字、
                `$ref` 与同级断言关键字并用、x-prose-fields 路径在 schema 中
                解析不到、未通过官方元 schema
    RM-SCHEMA   未在准入登记表、解析失败、未知键、必填/类型/枚举不通过；
                缺少 jsonschema 依赖时按“无法评估”阻断，不降级为跳过
    RM-FIELD    字段超长或模式不符、按路径的散文字段合计超上限、单条总和超预算、
                单文件散文字段合计超配额
  本体区（O）
    RM-ONTO-HEADER     缺少 self-authored / source_id / source_pages 头注释（覆盖全部本体
                       扩展名）；声明 source_pages: n/a 时缺少 source_pages_basis
    RM-ONTO-LITERAL    定义类谓词字面量超过 2000 字符，其他字面量超过 400 字符
    RM-ONTO-COMMENT    单行注释超过 800 字符
    RM-ONTO-PAGESEQ    出现 12 个以上连续页码数字（页码序列转储）
    RM-ONTO-PROVENANCE 带 skos:definition 的文件缺少 dcterms:source / pm:sourcePage；
                       source_pages: n/a 的依据为空串、占位符或指向不存在的 ADR
  散文区（P）与代码区（C）
    RM-LONGLINE  单行超过 8192 字符
    RM-QUOTE     P 区单条引用超过 400 字符，或连续引用块超过 800 字符
    RM-DOTLEADER P/O 区单行出现 30 个以上连续点

已退役：RM-PROSEBLOCK、RM-PAGEDUMP、RM-PAGESEQ。它们用行长、行数、句末标点与
空格比例推断“是否原文”，实测漏杀与误杀并存（见 `spec/RAW_MATERIAL_ADMISSION.md`
第 1 节）；替代保护是数据区 schema + 配额、散文区硬约束、外部指纹与人工评审。
**未命中不等于合规。** 本检查器只证明已登记的结构条件成立。

用法：
  python3 scripts/check_no_raw_material.py
  python3 scripts/check_no_raw_material.py --self-test
退出码：0 = 通过；1 = 命中或自测失败；2 = 无法评估（归区表/准入登记缺失或
本身不可解析，此时不得视为通过）。
"""

import argparse
import base64
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:  # ADR-0019：校验语义交给成熟实现，依赖缺失即无法评估。
    import jsonschema as _jsonschema
    from jsonschema import validators as _js_validators
except ImportError as _exc:  # pragma: no cover - 环境缺失时走 fail-closed 分支
    _jsonschema = None
    _js_validators = None
    JSONSCHEMA_ERROR = _exc
    _WRAPPED_REF = None
else:
    JSONSCHEMA_ERROR = None
    _WRAPPED_REF = getattr(
        _jsonschema.exceptions, "_WrappedReferencingError", None
    )

JSONSCHEMA_HINT = (
    "python3 -m pip install --user jsonschema==4.26.0"
)
PROBE_SCHEMA = {"type": "string", "maxLength": 3}
_RUNTIME_OK = None


class SchemaDependencyError(RuntimeError):
    """缺少 JSON Schema 实现：必须按“无法评估”处理，不得跳过校验。"""


def _runtime_probe(validator_cls=None):
    """行为探测：校验器被 sitecustomize/影子包换成空实现时立即失败。

    ADR-0019 的威胁模型不把“有权写本机 Python 环境者”当对手；这道探测只负责
    非针对性的运行时替换，不能替代依赖指纹的逐文件核对。
    """
    global _RUNTIME_OK
    if _RUNTIME_OK is not None:
        return _RUNTIME_OK
    cls = validator_cls or _js_validators.Draft202012Validator
    try:
        bad = list(cls(PROBE_SCHEMA).iter_errors("abcd"))
        good = list(cls(PROBE_SCHEMA).iter_errors("ab"))
    except Exception as exc:  # 运行探测本身不可用同样属于无法评估
        raise SchemaDependencyError(
            f"校验器运行探测失败（{exc}）；无法评估，不得跳过校验"
        ) from exc
    if not any(error.validator == "maxLength" for error in bad) or good:
        raise SchemaDependencyError(
            "jsonschema 运行时行为与被钉实现不符（可能被 sitecustomize 或影子包替换）；"
            "无法评估，不得跳过校验"
        )
    _RUNTIME_OK = True
    return _RUNTIME_OK


def _validator_for(schema):
    if _jsonschema is None:
        raise SchemaDependencyError(
            f"缺少 jsonschema（{JSONSCHEMA_ERROR}）；安装：{JSONSCHEMA_HINT}；"
            "依赖缺失不得跳过校验"
        )
    _runtime_probe()
    cls = _js_validators.validator_for(
        schema, default=_js_validators.Draft202012Validator
    )
    try:
        cls.check_schema(schema)
    except RecursionError:
        raise SchemaDependencyError(
            "schema 嵌套过深，官方元 schema 无法评估；不得跳过校验"
        )
    return cls


ZONES_FILE = "spec/ACCESS_ZONES.md"

BANNED_EXTS = {
    ".pdf", ".epub", ".mobi", ".azw3", ".djvu", ".chm", ".ps",
    ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx",
    ".tif", ".tiff", ".png", ".jpg", ".jpeg", ".bmp", ".webp",
    ".zip", ".tar", ".gz", ".tgz", ".7z", ".rar",
}

ONTOLOGY_EXTS = {".ttl", ".nt", ".n3", ".owl", ".rdf", ".jsonld"}
TURTLE_EXTS = {".ttl"}
PROSE_EXTS = {".md", ".txt", ".rst", ".html", ".htm", ".tex", ".svg", ""}
CODE_EXTS = {".py", ".sh", ".json", ".toml", ".cfg", ".ini", ".yaml", ".yml", ""}

MAX_FILE_BYTES = 512 * 1024
MAX_LINE_CHARS = 8192
MAX_QUOTE_LINE_CHARS = 400
MAX_QUOTE_BLOCK_CHARS = 800
MAX_LITERAL_CHARS = 400
MAX_DEFINITION_LITERAL_CHARS = 2000
MAX_ONTO_COMMENT_CHARS = 800
MAX_RECORD_PROSE_CHARS = 2800
MAX_FILE_PROSE_CHARS = 32 * 1024
MAX_SCHEMA_DEPTH = 64
MAX_PATTERN_CHARS = 512
BASE64_RUN_CHARS = 256
BASE64_PROBE_CHARS = 64

DEFINITION_PREDICATES = {
    "skos:definition", "rdfs:comment", "dcterms:description",
}

PAGESEQ_RE = re.compile(r"(?:\b\d{1,4}\b[\s,;]{0,2}){12,}")
PAGE_LIST_RE = re.compile(r"(?:\b\d{1,4}\b\s*,\s*){12,}")
PAGE_PREDICATES = ("pm:page", "pm:sourcePage", "dcterms:sourcePage", "foaf:page")
PAGE_TRIPLE_RE = re.compile(
    r"^\s*(?:<[^>\n]+>|[A-Za-z][\w.-]*:[\w.-]+)\s+(?:"
    + "|".join(re.escape(pred) for pred in PAGE_PREDICATES)
    + r")\s+\d{1,4}\s*[.;]\s*$"
)
PAGE_RUN_MIN = 12
PAGE_VALUE_RE = re.compile(
    r"(?:" + "|".join(re.escape(pred) for pred in PAGE_PREDICATES) + r")\s+\d{1,4}\b"
)
SOURCE_PAGES_HEADER_RE = re.compile(r"^#\s*source_pages:\s*(\S.*)$", re.M)
SOURCE_PAGES_BASIS_RE = re.compile(r"^#\s*source_pages_basis:\s*(.*)$", re.M)
ADR_REF_RE = re.compile(r"adr/\d{4}-[a-z0-9-]+\.md")
BASIS_PLACEHOLDERS = {
    "n/a", "na", "n.a.", "none", "nil", "null", "todo", "tbd", "fixme",
    "placeholder", "占位", "占位符", "待补", "待定", "无", "-", "—", "……", "...",
}
BASIS_MIN_CHARS = 8

DOTLEADER_RE = re.compile(r"\.{30,}")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
B64_STD_RE = re.compile(r"[A-Za-z0-9+/]{%d,}={0,2}" % BASE64_RUN_CHARS)
B64_URL_RE = re.compile(r"[A-Za-z0-9_-]{%d,}" % BASE64_RUN_CHARS)
B64_PROBE_RE = re.compile(r"[A-Za-z0-9+/]{%d,}={0,2}" % BASE64_PROBE_CHARS)
LITERAL_RE = re.compile(
    r'("""(?:.|\n)*?"""|\'\'\'(?:.|\n)*?\'\'\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\')'
)
PREDICATE_RE = re.compile(r"([A-Za-z][\w.-]*:[A-Za-z][\w.-]*)\s*$", re.S)

MAGIC_SIGNATURES = [
    (b"%PDF-", "PDF"),
    (b"PK\x03\x04", "ZIP/DOCX/EPUB"),
    (b"PK\x05\x06", "ZIP（空）"),
    (b"\x1f\x8b", "GZIP"),
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"\xff\xd8\xff", "JPEG"),
    (b"GIF87a", "GIF"),
    (b"GIF89a", "GIF"),
    (b"II*\x00", "TIFF"),
    (b"MM\x00*", "TIFF"),
    (b"Rar!\x1a\x07", "RAR"),
    (b"7z\xbc\xaf\x27\x1c", "7Z"),
    (b"%!PS", "PostScript"),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "OLE"),
    (b"AT&TFORM", "DjVu"),
]

FIELD_KEYWORDS = {
    "maxLength", "minLength", "pattern", "minItems", "maxItems",
    "maximum", "minimum", "maxProperties",
}

# 支持的关键字白名单：不在这里的关键字一律报错，不在运行时静默忽略。
ANNOTATIONS = {
    "$schema", "$id", "$comment", "title", "description",
    "default", "examples", "deprecated", "readOnly", "writeOnly",
    "x-prose-fields", "x-prose-budget",
}
SUPPORTED_KEYWORDS = ANNOTATIONS | {
    "$defs", "$ref", "type", "required", "properties", "additionalProperties",
    "propertyNames", "items", "enum", "const", "not",
    "anyOf", "oneOf", "allOf", "if", "then", "else",
    "minLength", "maxLength", "pattern", "minItems", "maxItems",
    "minimum", "maximum", "maxProperties",
}
# 明确“本校验器不实现”的标准关键字：出现在 schema 里即报错，不许假装支持。
UNSUPPORTED_KEYWORDS = {
    "$anchor", "$dynamicRef", "$dynamicAnchor", "$vocabulary",
    "$recursiveRef", "contains", "minContains", "maxContains",
    "prefixItems", "unevaluatedItems", "unevaluatedProperties",
    "patternProperties", "dependentRequired", "dependentSchemas",
    "dependencies", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
    "minProperties", "uniqueItems", "format", "contentEncoding",
    "contentMediaType", "contentSchema", "elseIf",
}
COMBINATORS = ("anyOf", "oneOf", "allOf")
CONDITIONALS = ("if", "then", "else", "not")
JSON_TYPES = {"object", "array", "string", "integer", "number", "boolean", "null"}


class Finding:
    def __init__(self, code, path, line, message):
        self.code = code
        self.path = path
        self.line = line
        self.message = message

    def render(self):
        loc = self.path if self.line is None else f"{self.path}:{self.line}"
        return f"[错误] {self.code} {loc}：{self.message}"


def detect_magic(prefix):
    for signature, name in MAGIC_SIGNATURES:
        if prefix.startswith(signature):
            return name
    return None


def tracked_files(root):
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True
    ).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def _strip_cell(cell):
    return cell.strip().strip("`").strip()


def _parse_table(lines, heading_prefix):
    """解析指定小节下的 Markdown 表格，返回单元格列表（不含表头与分隔行）。"""
    rows = []
    active = False
    for line in lines:
        if line.startswith("## "):
            active = line.startswith(heading_prefix)
            continue
        if not active or not line.lstrip().startswith("|"):
            continue
        cells = [_strip_cell(c) for c in line.strip().strip("|").split("|")]
        if not cells or set(cells[0]) <= set("-: "):
            continue
        if cells[0] in ("路径",):
            continue
        rows.append(cells)
    return rows


def load_zone_table(root):
    path = root / ZONES_FILE
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    entries = []
    for cells in _parse_table(lines, "## 1."):
        if len(cells) < 3:
            continue
        entries.append({"path": cells[0], "zone": cells[1], "level": cells[2]})
    return entries


def load_data_table(root):
    path = root / ZONES_FILE
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    entries = []
    for cells in _parse_table(lines, "## 2."):
        if len(cells) < 3:
            continue
        entries.append({"path": cells[0], "kind": cells[1], "target": cells[2]})
    return entries


def _match(rel, table):
    best = None
    for entry in table:
        prefix = entry["path"]
        if prefix == "./":
            matched = "/" not in rel
        elif prefix.endswith("/"):
            matched = rel.startswith(prefix)
        else:
            matched = rel == prefix
        if matched and (best is None or len(prefix) > len(best["path"])):
            best = entry
    return best


def _schema_path(root, target):
    target = target.strip().strip("`").strip()
    return root / target


def _load_schema(root, rel, findings):
    path = _schema_path(root, rel)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        findings.append(
            Finding("RM-SCHEMA", rel, None, f"schema 不可读取或不可解析：{exc}")
        )
        return None


def _pointer(path):
    out = "$"
    for part in path:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def validate(value, schema, pointer="$", root=None):
    """用 jsonschema 校验，返回 [(keyword, pointer, message)]。

    输出契约与自写实现一致：reason code 由调用方按 keyword 分派，消息带 JSON
    指针。`pointer`/`root` 仅为兼容既有调用保留；引用解析由实现负责。
    """
    try:
        validator_cls = _validator_for(schema)
    except SchemaDependencyError:
        raise
    except _jsonschema.exceptions.SchemaError as exc:
        return [("schema", pointer, f"schema 未通过官方元 schema：{exc.message}")]

    errors = []
    try:
        raw_errors = list(validator_cls(schema).iter_errors(value))
    except RecursionError:
        return [("schema", pointer, "schema 或数据嵌套过深，超出可评估深度")]
    except Exception as exc:  # 缺失的本地 $ref 等引用错误
        if _WRAPPED_REF is not None and isinstance(exc, _WRAPPED_REF):
            return [("schema", pointer, f"引用无法解析：{exc}")]
        if type(exc).__module__.startswith("referencing"):
            return [("schema", pointer, f"引用无法解析：{exc}")]
        raise
    for error in raw_errors:
        keyword = error.validator or "schema"
        location = _pointer(error.absolute_path)
        message = error.message
        if keyword == "required":
            missing = message.split("'")[1] if "'" in message else "?"
            location = f"{location}.{missing}"
        elif keyword == "additionalProperties":
            # 库把对象路径报在父节点；恢复契约要求的 `$.x` / `$.a.x`。
            keys = re.findall(r"'([^']*)'", message)
            for key in keys:
                errors.append((keyword, f"{location}.{key}", message))
            if not keys:
                errors.append((keyword, location, message))
            continue
        elif "propertyNames" in [str(step) for step in error.schema_path]:
            # propertyNames 的失败报在对象路径；恢复到具体键 `$.m.<键>`。
            keys = re.findall(r"'([^']*)'", message)
            if keys:
                location = f"{location}.{keys[0]}"
        if keyword == "oneOf":
            message = f"oneOf 必须恰好命中 1 个分支：{message}"
        errors.append((keyword, location, message))
    return errors


def _lint_node(node, pointer, strict, errors, depth=0):
    """schema 完整性 lint：数组/字符串/对象必须有上限，不支持的关键字必须报错。

    strict=True 表示“值位置”（根、properties、items、$defs、组合分支），
    此位置必须能独立定出类型与边界；strict=False 用于 `if`/`then`/`else`/`not`
    这类与其他约束叠加的部分断言。depth 超过上限即报错，避免深嵌套把
    lint 或元 schema 校验拖进 RecursionError。
    """
    if depth > MAX_SCHEMA_DEPTH:
        errors.append(
            f"{pointer}：schema 嵌套超过 {MAX_SCHEMA_DEPTH} 层，无法评估；"
            "拒绝继续递归"
        )
        return
    if not isinstance(node, dict):
        errors.append(f"{pointer}：schema 节点必须是 JSON 对象")
        return

    for key in node:
        if key in UNSUPPORTED_KEYWORDS:
            errors.append(
                f"{pointer}：关键字 `{key}` 未纳入本仓库支持面，schema 不得使用"
                "（不支持就必须显式禁用，不能静默降级）"
            )
        elif key not in SUPPORTED_KEYWORDS:
            errors.append(f"{pointer}：关键字 `{key}` 不在支持白名单（拼写错误或未登记扩展）")

    raw_types = node.get("type")
    if raw_types is None:
        types = []
    elif isinstance(raw_types, str):
        types = [raw_types]
    elif isinstance(raw_types, list):
        types = raw_types
    else:
        errors.append(f"{pointer}：`type` 必须是字符串或字符串数组")
        types = ["<非法>"]
    for name in types:
        if name not in JSON_TYPES:
            errors.append(f"{pointer}：`type` 取值 {name!r} 不是合法 JSON 类型")

    if "$ref" in node:
        siblings = sorted(set(node) - ANNOTATIONS - {"$ref"})
        if siblings:
            errors.append(
                f"{pointer}：`$ref` 与同级断言关键字并用（{', '.join(siblings)}）；"
                "本仓库不做隐式合并，请把约束并入 $defs"
            )
        ref = node["$ref"]
        if not (isinstance(ref, str) and ref.startswith("#/$defs/")):
            errors.append(f"{pointer}：`$ref` 只支持 `#/$defs/<名>` 本地引用，实际 {ref!r}")
    else:
        finite = "enum" in node or "const" in node
        if strict and not types and not finite and not any(
            k in node for k in COMBINATORS + CONDITIONALS
        ):
            errors.append(
                f"{pointer}：缺少 `type`，无法证明该值受上限约束"
                "（object/array/string 各有强制上限）"
            )
        if "array" in types:
            if "maxItems" not in node:
                errors.append(f"{pointer}：数组缺少 `maxItems`")
            if "items" not in node:
                errors.append(f"{pointer}：数组缺少 `items`（元素值不受约束）")
        if "string" in types and "maxLength" not in node:
            errors.append(
                f"{pointer}：字符串缺少 `maxLength`"
                + ("（`enum`/`const` 不豁免：同级断言必须同时成立）" if finite else "")
            )
        if "object" in types:
            additional = node.get("additionalProperties")
            bounded_map = (
                isinstance(additional, dict)
                and "maxProperties" in node
                and isinstance(node.get("propertyNames"), dict)
            )
            if additional is not False and not bounded_map:
                errors.append(
                    f"{pointer}：对象必须是 `additionalProperties: false`，"
                    "或受 `maxProperties` + `propertyNames` 约束的映射"
                )

    if "pattern" in node:
        pattern = node["pattern"]
        if not isinstance(pattern, str) or not pattern:
            errors.append(f"{pointer}：`pattern` 必须是非空字符串")
        elif len(pattern) > MAX_PATTERN_CHARS:
            errors.append(
                f"{pointer}：`pattern` 长度 {len(pattern)} 超过 {MAX_PATTERN_CHARS}，"
                "拒绝评估（复核成本不可控）"
            )
        else:
            try:
                re.compile(pattern)
            except re.error as exc:
                errors.append(f"{pointer}：`pattern` 不是合法正则：{exc}")

    if "items" in node and not isinstance(node["items"], dict):
        errors.append(
            f"{pointer}：`items` 必须是单个 schema 对象；"
            "不接受 `true`/`false` 或元组形式（元素约束不得为空或按位置失效）"
        )

    for name, sub in (node.get("properties") or {}).items():
        _lint_node(sub, f"{pointer}.properties.{name}", True, errors, depth + 1)
    for name, sub in (node.get("$defs") or {}).items():
        _lint_node(sub, f"{pointer}.$defs.{name}", True, errors, depth + 1)
    if isinstance(node.get("additionalProperties"), dict):
        _lint_node(
            node["additionalProperties"],
            f"{pointer}.additionalProperties", True, errors, depth + 1,
        )
    if isinstance(node.get("items"), dict):
        _lint_node(node["items"], f"{pointer}.items", True, errors, depth + 1)
    if isinstance(node.get("propertyNames"), dict):
        _lint_node(
            node["propertyNames"], f"{pointer}.propertyNames", True, errors, depth + 1
        )
    for key in COMBINATORS:
        for index, sub in enumerate(node.get(key) or []):
            _lint_node(sub, f"{pointer}.{key}[{index}]", True, errors, depth + 1)
    for key in CONDITIONALS:
        if key in node:
            _lint_node(node[key], f"{pointer}.{key}", False, errors, depth + 1)


def _check_local_refs(node, root, pointer, errors, depth=0):
    """`$ref` 必须指向真实存在的 `$defs` 名；缺失引用在校验时不得变成崩溃。"""
    if depth > MAX_SCHEMA_DEPTH:
        errors.append(f"{pointer}：引用检查嵌套超过 {MAX_SCHEMA_DEPTH} 层，无法评估")
        return
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/$defs/"):
            name = ref[len("#/$defs/"):]
            if not isinstance((root.get("$defs") or {}).get(name), dict):
                errors.append(
                    f"{pointer}：`$ref` 指向不存在的 `$defs/{name}`，"
                    "引用会在校验时失败"
                )
        for key, value in node.items():
            if key in ("properties", "$defs") and isinstance(value, dict):
                for name, sub in value.items():
                    _check_local_refs(
                        sub, root, f"{pointer}.{key}.{name}", errors, depth + 1
                    )
            elif key in (
                "additionalProperties", "items", "propertyNames",
                "not", "if", "then", "else",
            ) and isinstance(value, dict):
                _check_local_refs(value, root, f"{pointer}.{key}", errors, depth + 1)
            elif key in COMBINATORS and isinstance(value, list):
                for index, sub in enumerate(value):
                    _check_local_refs(
                        sub, root, f"{pointer}.{key}[{index}]", errors, depth + 1
                    )
    elif isinstance(node, list):
        for index, sub in enumerate(node):
            _check_local_refs(sub, root, f"{pointer}[{index}]", errors, depth + 1)


def _resolve_prose_path(schema, path):
    """按 schema 结构解析散文路径；解析不到返回 None。

    支持 `field`、`a.b`、`list[].field`、`map.*.field`。每一步都必须命中
    `properties`（或映射的 `additionalProperties`）；`[]` 只接受 `items` 为对象的
    数组。拼错即返回 None，由调用方报错，不允许静默失效。
    """
    nodes = [schema]
    for part in str(path).split("."):
        if not part:
            return None
        list_step = part.endswith("[]")
        key = part[:-2] if list_step else part
        nxt = []
        for node in nodes:
            if not isinstance(node, dict):
                return None
            if key == "*":
                sub = node.get("additionalProperties")
            else:
                sub = (node.get("properties") or {}).get(key)
            if not isinstance(sub, dict):
                return None
            if list_step:
                if sub.get("type") != "array" or not isinstance(sub.get("items"), dict):
                    return None
                sub = sub["items"]
            nxt.append(sub)
        nodes = nxt
    return nodes


def _prose_terminal_ok(node):
    if node.get("type") == "string":
        return True
    return (
        node.get("type") == "array"
        and isinstance(node.get("items"), dict)
        and node["items"].get("type") == "string"
    )


def lint_schema_doc(rel, schema):
    """返回 (错误列表, 散文路径表)。散文路径表供配额检查使用。"""
    errors = []
    try:
        _lint_node(schema, "$", True, errors)
        _check_local_refs(schema, schema, "$", errors)
    except RecursionError:
        errors.append("$：schema 嵌套过深，lint 无法评估（拒绝继续递归）")

    specs = schema.get("x-prose-fields")
    prose = []
    if specs is not None:
        if not isinstance(specs, list):
            errors.append("$：`x-prose-fields` 必须是数组")
        else:
            for index, item in enumerate(specs):
                pointer = f"$.x-prose-fields[{index}]"
                if not isinstance(item, dict):
                    errors.append(f"{pointer}：必须是 `{{\"path\": ..., \"maxChars\": ...}}`")
                    continue
                path = item.get("path")
                limit = item.get("maxChars")
                if not isinstance(path, str) or not path:
                    errors.append(f"{pointer}：缺少字符串 `path`")
                if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
                    errors.append(f"{pointer}：`maxChars` 必须是正整数")
                if isinstance(path, str) and path and isinstance(limit, int) and limit > 0:
                    terminals = _resolve_prose_path(schema, path)
                    if terminals is None:
                        errors.append(
                            f"{pointer}：路径 `{path}` 在 schema 结构中解析不到"
                            "（拼写错误或节点未声明），配额会静默失效"
                        )
                    elif not all(_prose_terminal_ok(node) for node in terminals):
                        errors.append(
                            f"{pointer}：路径 `{path}` 的终点必须是字符串或字符串数组"
                        )
                    else:
                        prose.append((path, limit))
        budget = schema.get("x-prose-budget")
        if not isinstance(budget, int) or isinstance(budget, bool) or budget <= 0:
            errors.append("$：声明 `x-prose-fields` 时必须给出正整数 `x-prose-budget`（单条总和兜底）")
        elif prose and budget < max(limit for _, limit in prose):
            errors.append(
                f"$：`x-prose-budget` {budget} 小于单路径最大上限 "
                f"{max(limit for _, limit in prose)}，条目会自相矛盾"
            )
    elif "x-prose-budget" in schema:
        errors.append("$：`x-prose-budget` 只与 `x-prose-fields` 同时使用")
    return errors, prose


def lint_schema_files(root, schema_root=None):
    """对 `contracts/schema/` 下全部文件（递归）做完整性 lint 与元 schema 校验。"""
    base = Path(schema_root) if schema_root else root
    findings = []
    directory = base / "contracts/schema"
    if not directory.is_dir():
        findings.append(
            Finding("RM-SCHEMA-LINT", "contracts/schema", None, "schema 目录缺失，无法评估")
        )
        return findings
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base).as_posix()
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            findings.append(Finding("RM-SCHEMA-LINT", rel, None, f"不可解析：{exc}"))
            continue
        if not isinstance(schema, dict):
            findings.append(Finding("RM-SCHEMA-LINT", rel, None, "顶层必须是对象"))
            continue
        errors, _ = lint_schema_doc(rel, schema)
        for message in errors:
            findings.append(Finding("RM-SCHEMA-LINT", rel, None, message))
        try:
            _validator_for(schema)
        except SchemaDependencyError as exc:
            findings.append(Finding("RM-SCHEMA-LINT", rel, None, f"无法评估：{exc}"))
        except _jsonschema.exceptions.SchemaError as exc:
            findings.append(
                Finding("RM-SCHEMA-LINT", rel, None, f"未通过官方元 schema：{exc.message}")
            )
    return findings


def _base64_suspicious(line):
    if B64_STD_RE.search(line) or B64_URL_RE.search(line):
        return True
    for match in B64_PROBE_RE.finditer(line):
        chunk = match.group(0)
        chunk += "=" * (-len(chunk) % 4)
        try:
            decoded = base64.b64decode(chunk, validate=False)
        except (ValueError, TypeError):
            continue
        if detect_magic(decoded[:16]):
            return True
    return False


def _parse_records(text, kind):
    stripped = text.lstrip("\ufeff")
    if kind == "jsonl":
        records, lines = [], []
        for lineno, line in enumerate(stripped.splitlines(), 1):
            if not line.strip():
                continue
            records.append(json.loads(line))
            lines.append(lineno)
        return records, lines
    if kind == "yaml-object":
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - 环境缺失时 fail-closed
            raise ValueError(f"PyYAML 不可用，无法评估：{exc}")
        value = yaml.safe_load(stripped)
    else:
        value = json.loads(stripped)

    if kind == "json-array":
        if not isinstance(value, list):
            raise ValueError("顶层必须是数组")
        return value, [None] * len(value)
    if kind in ("json-object", "yaml-object", "schema-doc"):
        if not isinstance(value, dict):
            raise ValueError("顶层必须是对象")
        return [value], [None]
    raise ValueError(f"未登记的形态 {kind}")


def _prose_values(value, spec):
    """按 `field`、`field.sub`、`list[].field`、`map.*.field` 取值。"""
    parts = spec.split(".")
    current = [value]
    for part in parts:
        nxt = []
        for item in current:
            if part.endswith("[]"):
                key = part[:-2]
                if isinstance(item, dict):
                    seq = item.get(key)
                    if isinstance(seq, list):
                        nxt.extend(seq)
            elif part == "*":
                if isinstance(item, dict):
                    for found in item.values():
                        if isinstance(found, list):
                            nxt.extend([x for x in found if isinstance(x, str)])
                        else:
                            nxt.append(found)
            elif isinstance(item, dict) and part in item:
                found = item[part]
                if isinstance(found, list):
                    nxt.extend([x for x in found if isinstance(x, str)])
                else:
                    nxt.append(found)
        current = nxt
    return [v for v in current if isinstance(v, str)]


def _prose_total(record, specs):
    return sum(
        len(v) for path, _ in specs for v in _prose_values(record, path)
    )


def check_data(rel, text, suffix, entry, schema_root, findings):
    kind = entry["kind"]
    target = entry["target"]
    try:
        records, lines = _parse_records(text, kind)
    except (ValueError, json.JSONDecodeError, TypeError) as exc:
        findings.append(
            Finding("RM-SCHEMA", rel, None, f"{kind} 解析失败：{exc}")
        )
        return

    if kind == "schema-doc":
        for index, record in enumerate(records):
            if "$schema" not in record or "type" not in record:
                findings.append(
                    Finding(
                        "RM-SCHEMA", rel, lines[index],
                        "schema 文件缺少 $schema 或 type",
                    )
                )
            try:
                _validator_for(record)
            except SchemaDependencyError as exc:
                findings.append(
                    Finding("RM-SCHEMA", rel, None, f"无法评估：{exc}（不得跳过校验）")
                )
                return
            except _jsonschema.exceptions.SchemaError as exc:
                findings.append(
                    Finding(
                        "RM-SCHEMA", rel, lines[index],
                        f"未通过官方元 schema：{exc.message}",
                    )
                )
        return

    if target.startswith("contracts/schema/"):
        schema = _load_schema(schema_root, target, findings)
        if schema is None:
            return
        try:
            _validator_for(schema)
        except SchemaDependencyError as exc:
            findings.append(
                Finding("RM-SCHEMA", rel, None, f"无法评估：{exc}（不得跳过校验）")
            )
            return
        except _jsonschema.exceptions.SchemaError as exc:
            findings.append(
                Finding("RM-SCHEMA", rel, None, f"schema 未通过官方元 schema：{exc.message}")
            )
            return
        lint_errors, prose_fields = lint_schema_doc(rel, schema)
        if lint_errors:
            # schema 自身不完整或散文声明不合法时 fail-closed，不按未声明的配额评估。
            findings.append(
                Finding(
                    "RM-SCHEMA", rel, None,
                    f"schema 未通过完整性 lint（{len(lint_errors)} 项），拒绝评估",
                )
            )
            return
        budget = schema.get("x-prose-budget")
        file_prose = 0
        for index, record in enumerate(records):
            reported = 0
            for keyword, pointer, message in validate(record, schema):
                code = "RM-FIELD" if keyword in FIELD_KEYWORDS else "RM-SCHEMA"
                findings.append(
                    Finding(code, rel, lines[index], f"{pointer}：{message}")
                )
                reported += 1
                if reported >= 12:
                    break
            if prose_fields:
                for path, limit in prose_fields:
                    # 路径上限按“每个出现值”计；数组元素不再合并成一个额度。
                    for value in _prose_values(record, path):
                        if len(value) > limit:
                            findings.append(
                                Finding(
                                    "RM-FIELD", rel, lines[index],
                                    f"路径 {path} 的散文字段 {len(value)} 字符，超过 {limit}",
                                )
                            )
                total = _prose_total(record, prose_fields)
                file_prose += total
                if isinstance(budget, int) and total > budget:
                    findings.append(
                        Finding(
                            "RM-FIELD", rel, lines[index],
                            f"单条记录散文字段合计 {total} 字符，超过 {budget}",
                        )
                    )
        if file_prose > MAX_FILE_PROSE_CHARS:
            findings.append(
                Finding(
                    "RM-FIELD", rel, None,
                    f"单文件散文字段合计 {file_prose} 字符，超过 {MAX_FILE_PROSE_CHARS}",
                )
            )
        return

    if target.startswith("生成器 ") or target.startswith("结构化登记"):
        return

    findings.append(
        Finding("RM-SCHEMA", rel, None, f"准入登记未给出 schema 或生成器：{target}")
    )


def _page_dump_run(lines):
    """返回连续页码三元组（`ex:pN pm:page N .`）达到阈值的起始行号。"""
    run = 0
    start = 0
    for index, line in enumerate(lines):
        if PAGE_TRIPLE_RE.match(line):
            if run == 0:
                start = index
            run += 1
            if run >= PAGE_RUN_MIN:
                return start
        else:
            run = 0
    return None


def _definition_blocks(text):
    """按空行切块，返回带定义谓词或页码定位的块（这两类都负有来源义务）。"""
    blocks = [block for block in re.split(r"\n\s*\n", text) if block.strip()]
    return [
        block for block in blocks
        if any(pred in block for pred in DEFINITION_PREDICATES)
        or any(pred in block for pred in PAGE_PREDICATES)
        or "dcterms:source" in block
    ]


def n_a_basis_state(root, lines):
    """`source_pages: n/a` 的依据状态：None=未写、True=可核验、False=不可核验。

    可核验 = 非空、非占位符、含仓库内真实存在的 ADR 引用，且 ADR 之外还有
    至少 BASIS_MIN_CHARS 个字符的自写理由。`n/a` 本身不构成依据。
    """
    match = SOURCE_PAGES_BASIS_RE.search("\n".join(lines[:40]))
    if match is None:
        return None
    raw = match.group(1).strip()
    norm = raw.strip("`").strip().lower()
    if not norm:
        return False
    if norm.strip(" .。;；,，:：-—*_`\"'") in BASIS_PLACEHOLDERS:
        return False
    refs = ADR_REF_RE.findall(norm)
    if not refs or not any((root / ref).is_file() for ref in refs):
        return False
    residue = ADR_REF_RE.sub("", norm).strip(" .。;；,，:：-—*_`\"'")
    return len(residue) >= BASIS_MIN_CHARS


def check_ontology(root, rel, text, suffix, findings):
    lines = text.splitlines()
    head = "\n".join(lines[:40])
    head_lower = head.lower()
    declared = SOURCE_PAGES_HEADER_RE.search(head)
    declared_pages = declared.group(1).strip().lower() if declared else None
    basis_state = n_a_basis_state(root, lines) if declared_pages == "n/a" else None
    if suffix in ONTOLOGY_EXTS:
        missing = [
            name for name in ("self-authored", "source_id:", "source_pages:")
            if name not in head_lower
        ]
        if basis_state is None and declared_pages == "n/a":
            missing.append("source_pages_basis:")
        if missing:
            findings.append(
                Finding(
                    "RM-ONTO-HEADER", rel, 1,
                    f"头注释缺少 {' / '.join(missing)}（CONSTITUTION 13.6 第 5 项要求三项齐全；"
                    "声明 `source_pages: n/a` 时还须给出可机械核验的 `source_pages_basis:`）",
                )
            )

    # 页码序列转储：真实形态是连续的三元组（`ex:pN pm:page N .`）或逗号数字表；
    # 裸数字串只作兜底。三者任一命中即可。
    run_start = _page_dump_run(lines)
    if run_start is not None:
        findings.append(
            Finding(
                "RM-ONTO-PAGESEQ", rel, run_start + 1,
                f"连续 {PAGE_RUN_MIN} 行以上页码三元组，疑似页码序列转储（CONSTITUTION 13.6 第 3 项）",
            )
        )
    list_match = PAGE_LIST_RE.search(text)
    if list_match is not None:
        findings.append(
            Finding(
                "RM-ONTO-PAGESEQ", rel, text[:list_match.start()].count("\n") + 1,
                "出现 12 个以上逗号分隔页码，疑似页码序列转储（CONSTITUTION 13.6 第 3 项）",
            )
        )
    bare_match = PAGESEQ_RE.search(text)
    if bare_match is not None:
        findings.append(
            Finding(
                "RM-ONTO-PAGESEQ", rel, text[:bare_match.start()].count("\n") + 1,
                "出现 12 个以上连续页码数字，疑似页码序列转储（CONSTITUTION 13.6 第 3 项）",
            )
        )

    # 来源与页码：术语级两项齐全，或由文件头 source_id / source_pages 统一声明。
    has_page_values = PAGE_VALUE_RE.search(text) is not None
    if declared_pages == "n/a" and has_page_values:
        findings.append(
            Finding(
                "RM-ONTO-PROVENANCE", rel, 1,
                "文件头声明 `source_pages: n/a`，但正文含页码三元组，声明与实际矛盾"
                "（CONSTITUTION 13.6 第 5 项）",
            )
        )
    if declared_pages == "n/a" and basis_state is not True:
        reason = "未写" if basis_state is None else "为空串、占位符，或缺少仓库内真实存在的 ADR 引用与自写理由"
        findings.append(
            Finding(
                "RM-ONTO-PROVENANCE", rel, 1,
                f"文件头声明 `source_pages: n/a` 但依据{reason}；`n/a` 不是无痕豁免，"
                "须以 `source_pages_basis:` 给出可机械核验的依据（CONSTITUTION 13.6 第 5 项）",
            )
        )
    # `n/a` 只有在依据可核验时才视为“本文件不含页码定位”，否则不解除页码义务。
    page_declared = declared_pages is not None and (
        declared_pages != "n/a" or basis_state is True
    )
    source_declared = "source_id:" in head_lower
    missing_source = []
    missing_page = []
    for block in _definition_blocks(text):
        subject = block.strip().splitlines()[0].strip()
        if not (source_declared or "dcterms:source" in block):
            missing_source.append(subject)
        if not (page_declared or any(pred in block for pred in PAGE_PREDICATES)):
            missing_page.append(subject)
    for label, subjects in (("来源", missing_source), ("页码", missing_page)):
        if not subjects:
            continue
        preview = "、".join(subjects[:3])
        findings.append(
            Finding(
                "RM-ONTO-PROVENANCE", rel, None,
                f"{len(subjects)} 个定义术语既无术语级{label}，也无文件头声明"
                f"（如 {preview}；CONSTITUTION 13.6 第 5 项）",
            )
        )

    literal_spans = []
    for match in LITERAL_RE.finditer(text):
        literal_spans.append((match.start(), match.end()))
        body = match.group(0)
        if body.startswith('"""') or body.startswith("'''"):
            body = body[3:-3]
        else:
            body = body[1:-1]
        prefix = text[max(0, match.start() - 240):match.start()]
        predicate = PREDICATE_RE.search(prefix)
        name = predicate.group(1) if predicate else ""
        limit = (
            MAX_DEFINITION_LITERAL_CHARS
            if name in DEFINITION_PREDICATES
            else MAX_LITERAL_CHARS
        )
        if len(body) > limit:
            lineno = text[: match.start()].count("\n") + 1
            findings.append(
                Finding(
                    "RM-ONTO-LITERAL", rel, lineno,
                    f"{name or '字面量'} 长度 {len(body)} 超过阈值 {limit}",
                )
            )

    def in_literal(position):
        return any(start <= position < end for start, end in literal_spans)

    offset = 0
    for lineno, line in enumerate(lines, 1):
        if DOTLEADER_RE.search(line):
            findings.append(
                Finding("RM-DOTLEADER", rel, lineno, "出现 30 个以上连续点，疑似 PDF 目录转储")
            )
        stripped = line.strip()
        if stripped.startswith("#") and not in_literal(offset):
            body = stripped.lstrip("#").strip()
            if len(body) > MAX_ONTO_COMMENT_CHARS:
                findings.append(
                    Finding(
                        "RM-ONTO-COMMENT", rel, lineno,
                        f"注释行 {len(body)} 字符，超过阈值 {MAX_ONTO_COMMENT_CHARS}",
                    )
                )
        offset += len(line) + 1


def check_prose_or_code(rel, text, zone, findings):
    lines = text.splitlines()
    quote_block = 0
    quote_block_start = None
    for lineno, line in enumerate(lines, 1):
        if len(line) > MAX_LINE_CHARS:
            findings.append(
                Finding(
                    "RM-LONGLINE", rel, lineno,
                    f"单行 {len(line)} 字符，超过阈值 {MAX_LINE_CHARS}",
                )
            )
        if zone != "P":
            continue
        if DOTLEADER_RE.search(line):
            findings.append(
                Finding("RM-DOTLEADER", rel, lineno, "出现 30 个以上连续点，疑似 PDF 目录转储")
            )
        stripped = line.strip()
        if stripped.startswith(">"):
            if quote_block == 0:
                quote_block_start = lineno
            quoted = stripped.lstrip(">").strip()
            quote_block += len(quoted)
            if len(quoted) > MAX_QUOTE_LINE_CHARS:
                findings.append(
                    Finding(
                        "RM-QUOTE", rel, lineno,
                        f"单条引用 {len(quoted)} 字符，超过阈值 {MAX_QUOTE_LINE_CHARS}",
                    )
                )
            if quote_block > MAX_QUOTE_BLOCK_CHARS:
                findings.append(
                    Finding(
                        "RM-QUOTE", rel, quote_block_start,
                        f"连续引用块 {quote_block} 字符，超过阈值 {MAX_QUOTE_BLOCK_CHARS}",
                    )
                )
                quote_block = 0
        else:
            quote_block = 0


def check_file(root, rel, zones, data_table, schema_root=None):
    findings = []
    path = root / rel
    if not path.is_file():
        return findings
    schema_root = schema_root or root
    suffix = path.suffix.lower()
    raw = path.read_bytes()

    magic = detect_magic(raw[:16])
    if magic:
        findings.append(
            Finding("RM-MAGIC", rel, None, f"文件头为 {magic}，扩展名 {suffix or '（无）'} 不可信")
        )
        return findings

    if suffix in BANNED_EXTS:
        findings.append(Finding("RM-EXT", rel, None, f"禁止入库的文件类型 {suffix}"))
        return findings

    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        findings.append(
            Finding("RM-SIZE", rel, None, f"{size} 字节，超过阈值 {MAX_FILE_BYTES} 字节")
        )

    if b"\x00" in raw[:8192]:
        findings.append(Finding("RM-BINARY", rel, None, "文本扩展名下出现 NUL 字节"))
        return findings

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(Finding("RM-BINARY", rel, None, "无法按 UTF-8 解码"))
        return findings
    text = text.lstrip("\ufeff")

    if "\ufffd" in text:
        line = text[: text.index("\ufffd")].count("\n") + 1
        findings.append(
            Finding("RM-MOJIBAKE", rel, line, "出现 U+FFFD 替换字符，疑似提取文本直接粘贴")
        )

    for lineno, line in enumerate(text.splitlines(), 1):
        if CONTROL_RE.search(line):
            findings.append(
                Finding("RM-CONTROL", rel, lineno, "出现 C0 控制字符，疑似二进制/OCR 输出")
            )
        if _base64_suspicious(line):
            findings.append(
                Finding(
                    "RM-BASE64", rel, lineno,
                    "出现 base64 形态长串或解码后命中二进制魔数",
                )
            )

    zone_entry = _match(rel, zones or [])
    if zone_entry is None:
        findings.append(
            Finding(
                "RM-ZONE", rel, None,
                "路径未在 spec/ACCESS_ZONES.md 登记；未归类默认阻断（D-1）",
            )
        )
        return findings

    zone = zone_entry["zone"]
    if zone == "D":
        entry = _match(rel, data_table or [])
        if entry is None:
            findings.append(
                Finding(
                    "RM-SCHEMA", rel, None,
                    "数据区文件未在准入登记表登记；不降级为按文本扫描（D-1）",
                )
            )
            return findings
        check_data(rel, text, suffix, entry, schema_root, findings)
        return findings

    if zone == "O":
        if suffix not in ONTOLOGY_EXTS:
            findings.append(
                Finding(
                    "RM-ZONE", rel, None,
                    f"O 区只允许本体序列化扩展名 {sorted(ONTOLOGY_EXTS)}，实际 {suffix or '（无）'}",
                )
            )
            return findings
        check_ontology(root, rel, text, suffix, findings)
        return findings

    if zone == "P":
        if suffix not in PROSE_EXTS:
            findings.append(
                Finding(
                    "RM-ZONE", rel, None,
                    f"P 区只允许散文扩展名，实际 {suffix or '（无）'}；数据文件请登记为 D 区",
                )
            )
            return findings
        check_prose_or_code(rel, text, zone, findings)
        return findings

    if zone == "C":
        if suffix not in CODE_EXTS:
            findings.append(
                Finding(
                    "RM-ZONE", rel, None,
                    f"C 区只允许代码与配置扩展名，实际 {suffix or '（无）'}",
                )
            )
            return findings
        check_prose_or_code(rel, text, zone, findings)
        return findings

    findings.append(
        Finding("RM-ZONE", rel, None, f"区取值非法：{zone}（只允许 D/O/P/C）")
    )
    return findings


# ---------------------------------------------------------------------------
# 自测：按新轴重建，不保留已退役启发式的样例；全部用例为合成数据，
# 不依赖本地 PDF 资源，因此不存在“无法评估但返回 0”的路径。
# ---------------------------------------------------------------------------

def _write(root, rel, content):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    return path


def _codes(root, rel, zones, data_table, schema_root):
    return {f.code for f in check_file(root, rel, zones, data_table, schema_root)}


def run_self_test():
    print("[自测] 分区准入判据双向覆盖")
    failures = 0
    executed = 0

    def report(case, ok, detail):
        nonlocal failures, executed
        executed += 1
        failures += 0 if ok else 1
        print(f"[{'通过' if ok else '失败'}] {case} {detail}")

    schema_root = Path(__file__).resolve().parent.parent
    zones = [
        {"path": "./", "zone": "P", "level": "P0"},
        {"path": "manifest.json", "zone": "D", "level": "—"},
        {"path": "contracts/examples/", "zone": "D", "level": "—"},
        {"path": "contracts/schema/", "zone": "D", "level": "—"},
        {"path": "knowledge/", "zone": "D", "level": "—"},
        {"path": "ontology/fixtures/manifest.json", "zone": "D", "level": "—"},
        {"path": "ontology/", "zone": "O", "level": "—"},
        {"path": "scripts/", "zone": "C", "level": "—"},
        {"path": "spec/pilot/pilot-artifact.json", "zone": "D", "level": "—"},
        {"path": "spec/pilot/pilot-conflicts.jsonl", "zone": "D", "level": "—"},
        {"path": "spec/pilot/pilot-id-map.json", "zone": "D", "level": "—"},
        {"path": "spec/pilot/pilot-contract.yaml", "zone": "D", "level": "—"},
        {"path": "spec/", "zone": "P", "level": "P1"},
    ]
    data_table = [
        {"path": "knowledge/anchored.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/bom.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/legal-long.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/obj-text.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/obj-content.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/obj-chunk.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/huge.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/quota.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/file-quota.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/missing.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/sets.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "knowledge/long-def.jsonl", "kind": "jsonl",
         "target": "contracts/schema/knowledge-entry.schema.json"},
        {"path": "manifest.json", "kind": "json-object",
         "target": "contracts/schema/package-manifest.schema.json"},
        {"path": "ontology/fixtures/manifest.json", "kind": "json-object",
         "target": "contracts/schema/ontology-fixtures-manifest.schema.json"},
        {"path": "spec/pilot/pilot-artifact.json", "kind": "json-object",
         "target": "contracts/schema/pilot-artifact.schema.json"},
        {"path": "spec/pilot/pilot-id-map.json", "kind": "json-object",
         "target": "contracts/schema/pilot-id-map.schema.json"},
        {"path": "spec/pilot/pilot-conflicts.jsonl", "kind": "jsonl",
         "target": "contracts/schema/pilot-conflict.schema.json"},
        {"path": "spec/pilot/pilot-contract.yaml", "kind": "yaml-object",
         "target": "contracts/schema/pm-slot-contract.schema.json"},
        {"path": "contracts/examples/", "kind": "yaml-object",
         "target": "contracts/schema/pm-slot-contract.schema.json"},
    ]

    filler = "自写结构化探针条目用于验证数据区准入。"
    base_records = []
    for i in range(1, 16):
        base_records.append({
            "term": f"Probe{i}",
            "definition": f"{filler}第 {i} 条，长度足以超过旧判据的行长阈值但仍属合法记录。" * 2,
            "provenance_note": f"探针来源说明 {i}。",
            "relations": {"has_actor": "Actor", "has_outcome": "Outcome"},
            "evidence": [{
                "source_id": "PMBOK8-2025", "locator": "Glossary",
                "page": 100 + i, "precision": "term-level",
                "verification": "local_copy_check",
            }],
        })
    legal = "\n".join(json.dumps(r, ensure_ascii=False) for r in base_records) + "\n"

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # T-NRM-01：合法结构化 JSONL（15 条）与 BOM 变体均放行
        _write(root, "knowledge/anchored.jsonl", legal)
        codes = _codes(root, "knowledge/anchored.jsonl", zones, data_table, schema_root)
        report("T-NRM-01", not codes, f"15 条合法 JSONL 无命中（实际 {sorted(codes) or '无'}）")
        _write(root, "knowledge/bom.jsonl", b"\xef\xbb\xbf" + legal.encode("utf-8"))
        codes = _codes(root, "knowledge/bom.jsonl", zones, data_table, schema_root)
        report("T-NRM-01b", not codes, f"BOM JSONL 无命中（实际 {sorted(codes) or '无'}）")

        # T-NRM-02：退役启发式不再误杀散文与长定义
        prose = "\n".join("自写说明行" * 24 for _ in range(15)) + "\n"
        _write(root, "spec/prose.md", prose)
        codes = _codes(root, "spec/prose.md", zones, data_table, schema_root)
        report("T-NRM-02a", not codes, f"15 行长散文不再报形态判据（实际 {sorted(codes) or '无'}）")
        wrapped = "\n".join("自写说明" * 20 for _ in range(41)) + "\n"
        _write(root, "spec/wrapped.md", wrapped)
        codes = _codes(root, "spec/wrapped.md", zones, data_table, schema_root)
        report("T-NRM-02b", not codes, f"80 列硬换行文档不再报正文页（实际 {sorted(codes) or '无'}）")
        zh = "\n".join("这是自写的中文说明行" * 9 for _ in range(25)) + "\n"
        _write(root, "spec/zh.md", zh)
        codes = _codes(root, "spec/zh.md", zones, data_table, schema_root)
        report("T-NRM-02c", not codes, f"中文正文页不再漏判为通过（无形态判据，实际 {sorted(codes) or '无'}）")
        long_def = [{
            "term": "ProbeLong",
            "definition": "自写定义" * 150,
            "provenance_note": "自写来源说明。",
        }]
        _write(root, "knowledge/legal-long.jsonl",
               "\n".join(json.dumps(r, ensure_ascii=False) for r in long_def) + "\n")
        codes = _codes(root, "knowledge/legal-long.jsonl", zones, data_table, schema_root)
        report("T-NRM-02d", not codes, f"450–1500 字符自写定义放行（实际 {sorted(codes) or '无'}）")

        # T-NRM-03：对象包裹散文由 schema 的未知键拦下
        long_text = (
            "This paragraph is deliberately long enough to exceed one hundred characters "
            "and it continues without a sentence ending so that it looks like a line of text "
            "lifted from a PDF page and wrapped into a JSON field."
        )
        for name, key in (("obj-text.jsonl", "text"), ("obj-content.jsonl", "content")):
            lines = [json.dumps({key: long_text}, ensure_ascii=False) for _ in range(15)]
            _write(root, f"knowledge/{name}", "\n".join(lines) + "\n")
            codes = _codes(root, f"knowledge/{name}", zones, data_table, schema_root)
            report(f"T-NRM-03[{key}]", "RM-SCHEMA" in codes,
                   f"未知键对象被 schema 拦下（命中 {sorted(codes) or '无'}）")
        chunk = base64.b64encode(b"%PDF-1.7\n" + b"A" * 300).decode("ascii")
        lines = [json.dumps({"chunk": chunk}, ensure_ascii=False) for _ in range(15)]
        _write(root, "knowledge/obj-chunk.jsonl", "\n".join(lines) + "\n")
        codes = _codes(root, "knowledge/obj-chunk.jsonl", zones, data_table, schema_root)
        report("T-NRM-03[chunk]", "RM-SCHEMA" in codes and "RM-BASE64" in codes,
               f"base64 分块同时命中未知键与 base64（命中 {sorted(codes) or '无'}）")

        # T-NRM-04：schema 与配额
        cases = {
            "knowledge/quota.jsonl": [{"term": "ProbeQ", "definition": "自写" * 1300}],
            "knowledge/missing.jsonl": [{"term": "ProbeM"}],
        }
        for name, records in cases.items():
            _write(root, name, "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n")
            codes = _codes(root, name, zones, data_table, schema_root)
            expected = "RM-FIELD" if "quota" in name else "RM-SCHEMA"
            report(f"T-NRM-04[{name.split('/')[-1]}]", expected in codes,
                   f"期望 {expected}（命中 {sorted(codes) or '无'}）")
        file_quota = [
            {"term": f"ProbeF{i}", "definition": "自写" * 700}
            for i in range(30)
        ]
        _write(root, "knowledge/file-quota.jsonl",
               "\n".join(json.dumps(r, ensure_ascii=False) for r in file_quota) + "\n")
        codes = _codes(root, "knowledge/file-quota.jsonl", zones, data_table, schema_root)
        report("T-NRM-04[file-quota]", "RM-FIELD" in codes,
               f"单文件散文字段合计超 {MAX_FILE_PROSE_CHARS // 1024} KiB 被拦"
               f"（命中 {sorted(codes) or '无'}）")

        # T-NRM-05：单行、base64、引用
        _write(root, "spec/huge.txt", "A" * 300000 + "\n")
        codes = _codes(root, "spec/huge.txt", zones, data_table, schema_root)
        report("T-NRM-05[huge-line]", "RM-LONGLINE" in codes and "RM-PROSEBLOCK" not in codes,
               f"30 万字符单行只报长行（命中 {sorted(codes) or '无'}）")
        _write(root, "knowledge/huge.jsonl",
               json.dumps({"term": "ProbeH", "definition": "A" * 300000}) + "\n")
        codes = _codes(root, "knowledge/huge.jsonl", zones, data_table, schema_root)
        report("T-NRM-05[huge-field]", "RM-FIELD" in codes,
               f"超长字段按配额拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "spec/base64.txt", chunk + "\n")
        codes = _codes(root, "spec/base64.txt", zones, data_table, schema_root)
        report("T-NRM-05[base64]", "RM-BASE64" in codes,
               f"base64 PDF 头被识别（命中 {sorted(codes) or '无'}）")
        _write(root, "spec/quote.md", "> " + "自写引证" * 120 + "\n")
        codes = _codes(root, "spec/quote.md", zones, data_table, schema_root)
        report("T-NRM-05[quote]", "RM-QUOTE" in codes,
               f"单条引用超 400 字符被拦（命中 {sorted(codes) or '无'}）")

        # T-NRM-06：魔数与扩展名
        _write(root, "spec/pdf.dat", b"%PDF-1.7\n" + b"\x00" * 300)
        codes = _codes(root, "spec/pdf.dat", zones, data_table, schema_root)
        report("T-NRM-06[pdf]", "RM-MAGIC" in codes,
               f"PDF 头改名 .dat 被拦（命中 {sorted(codes) or '无'}）")
        _write(root, "spec/gz.dat", b"\x1f\x8b\x08\x00" + b"\x00" * 300)
        codes = _codes(root, "spec/gz.dat", zones, data_table, schema_root)
        report("T-NRM-06[gzip]", "RM-MAGIC" in codes,
               f"gzip 头改名 .dat 被拦（命中 {sorted(codes) or '无'}）")
        _write(root, "spec/file.pdf", b"%PDF")
        codes = _codes(root, "spec/file.pdf", zones, data_table, schema_root)
        report("T-NRM-06[ext]", "RM-EXT" in codes,
               f"禁止扩展名被拦（命中 {sorted(codes) or '无'}）")

        # T-NRM-07：未归类与未登记 fail-closed
        _write(root, "unknown/file.md", "自写说明。\n")
        codes = _codes(root, "unknown/file.md", zones, data_table, schema_root)
        report("T-NRM-07[zone]", "RM-ZONE" in codes,
               f"未归类路径被阻断（命中 {sorted(codes) or '无'}）")
        _write(root, "knowledge/unregistered.json", "{}\n")
        codes = _codes(root, "knowledge/unregistered.json", zones, data_table, schema_root)
        report("T-NRM-07[data]", "RM-SCHEMA" in codes,
               f"数据区未登记文件被阻断（命中 {sorted(codes) or '无'}）")
        _write(root, "ontology/data.txt", "自写说明。\n")
        codes = _codes(root, "ontology/data.txt", zones, data_table, schema_root)
        report("T-NRM-07[onto-ext]", "RM-ZONE" in codes,
               f"O 区非本体扩展名被阻断（命中 {sorted(codes) or '无'}）")

        # T-NRM-08：本体字面量分档与注释上限
        header = (
            "# self-authored: true\n# source_id: PMBOK8-2025\n"
            "# source_pages: 1-100\n"
        )
        header_no_pages = "# self-authored: true\n# source_id: PMBOK8-2025\n"
        header_bare = "# self-authored: true\n"
        ttl_ok = header + 'ex:Project a skos:Concept ;\n  skos:definition "' + "自写定义" * 300 + '" .\n'
        _write(root, "ontology/ok.ttl", ttl_ok)
        codes = _codes(root, "ontology/ok.ttl", zones, data_table, schema_root)
        report("T-NRM-08[definition-ok]", not codes,
               f"1500 字符 skos:definition 放行（实际 {sorted(codes) or '无'}）")
        ttl_bad = header + 'ex:Project a skos:Concept ;\n  skos:definition "' + "自写定义" * 600 + '" .\n'
        _write(root, "ontology/bad.ttl", ttl_bad)
        codes = _codes(root, "ontology/bad.ttl", zones, data_table, schema_root)
        report("T-NRM-08[definition-bad]", "RM-ONTO-LITERAL" in codes,
               f"2400 字符 skos:definition 被拦（命中 {sorted(codes) or '无'}）")
        ttl_other = header + 'ex:Project ex:note "' + "自写" * 250 + '" .\n'
        _write(root, "ontology/other.ttl", ttl_other)
        codes = _codes(root, "ontology/other.ttl", zones, data_table, schema_root)
        report("T-NRM-08[other-literal]", "RM-ONTO-LITERAL" in codes,
               f"500 字符非定义字面量被拦（命中 {sorted(codes) or '无'}）")
        _write(root, "ontology/comment.ttl", header + "# " + "自写注释" * 210 + "\n")
        codes = _codes(root, "ontology/comment.ttl", zones, data_table, schema_root)
        report("T-NRM-08[comment-bad]", "RM-ONTO-COMMENT" in codes,
               f"800 字符以上注释被拦（命中 {sorted(codes) or '无'}）")
        _write(root, "ontology/noheader.ttl", 'ex:x a skos:Concept .\n')
        codes = _codes(root, "ontology/noheader.ttl", zones, data_table, schema_root)
        report("T-NRM-08[header]", "RM-ONTO-HEADER" in codes,
               f"缺少头注释被拦（命中 {sorted(codes) or '无'}）")

        # T-NRM-10：复核补漏——人工维护 D 文件、集合字段、配额边界与归区表指纹
        manifest = {
            "package": "probe-package",
            "package_version": "1.0.0",
            "release_tag": "v1.0.0",
            "release_state": "development",
            "entrypoint": "AGENTS.md",
            "state_ledger": "STATE.md",
            "contract_schema": "contracts/schema/pm-slot-contract.schema.json",
            "pm_contract_version": "0.1",
        }
        _write(
            root, "manifest.json",
            json.dumps({**manifest, "notes": "A" * 300000}, ensure_ascii=False) + "\n",
        )
        codes = _codes(root, "manifest.json", zones, data_table, schema_root)
        report("T-NRM-10[manifest-prose]", "RM-SCHEMA" in codes,
               f"300 KB 散文塞入 manifest 被未知键拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "manifest.json", json.dumps(manifest, ensure_ascii=False) + "\n")
        codes = _codes(root, "manifest.json", zones, data_table, schema_root)
        report("T-NRM-10[manifest-ok]", not codes,
               f"合法 manifest 放行（实际 {sorted(codes) or '无'}）")

        contract = {
            "skill_id": "probe-skill",
            "pm_contract_version": "0.1",
            "authoritative": False,
            "slots": {
                "subject_type": "ProbeSubject",
                "deliverable_forms": ["Document"],
                "constraint_domains": [{
                    "name": "goal",
                    "relation_to_generic": "specializes",
                    "generic_class": "goal",
                    "grounding_ref": None,
                }],
                "assertion_vocabulary": [{"name": "what_is", "maps_to": "what_is"}],
                "evidence_forms": ["document"],
            },
        }
        huge_contract = json.loads(json.dumps(contract))
        huge_contract["slots"]["subject_type"] = "长" * 50000
        _write(
            root, "spec/pilot/pilot-contract.yaml",
            json.dumps(huge_contract, ensure_ascii=False) + "\n",
        )
        codes = _codes(root, "spec/pilot/pilot-contract.yaml", zones, data_table, schema_root)
        report("T-NRM-10[pilot-contract]", "RM-FIELD" in codes,
               f"5 万字符契约字段被 maxLength 拦下（命中 {sorted(codes) or '无'}）")

        huge_statement = json.loads(json.dumps(contract))
        huge_statement["assumption_refs"] = [{
            "id": "A-CONTRACT-X",
            "statement": "长" * 50000,
            "verification": {
                "type": "alignment_check",
                "target_document": "AGENTS.md",
                "alignment_criterion": "自写判据",
            },
        }]
        _write(
            root, "contracts/examples/contract.yaml",
            json.dumps(huge_statement, ensure_ascii=False) + "\n",
        )
        codes = _codes(root, "contracts/examples/contract.yaml", zones, data_table, schema_root)
        report("T-NRM-10[examples-statement]", "RM-FIELD" in codes,
               f"5 万字符 statement 被 maxLength 与散文字段配额拦下（命中 {sorted(codes) or '无'}）")

        set_records = {
            "knowledge/sets.jsonl": [
                {"term": "ProbeR", "definition": "自写定义。",
                 "relations": {f"k{i}": "v" for i in range(200)}},
                {"term": "ProbeE", "definition": "自写定义。",
                 "evidence": [{"source_id": "PMBOK8-2025", "locator": "Glossary"} for _ in range(100)]},
                {"term": "ProbeC", "definition": "自写定义。",
                 "claim_mapping": ["claim"] * 100},
                {"term": "ProbeS", "definition": "自写定义。", "definitionStatus": "compleat"},
            ],
            "knowledge/long-def.jsonl": [
                {"term": "ProbeL", "definition": "自" * 2000, "provenance_note": "注" * 800},
            ],
        }
        for name, records in set_records.items():
            _write(root, name, "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n")
        codes = _codes(root, "knowledge/sets.jsonl", zones, data_table, schema_root)
        report("T-NRM-10[relations-200]", "RM-FIELD" in codes,
               f"200 键 relations 被键白名单与 maxProperties 拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "knowledge/sets.jsonl",
               json.dumps(set_records["knowledge/sets.jsonl"][1], ensure_ascii=False) + "\n")
        codes = _codes(root, "knowledge/sets.jsonl", zones, data_table, schema_root)
        report("T-NRM-10[evidence-100]", "RM-FIELD" in codes,
               f"100 条 evidence 被 maxItems 拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "knowledge/sets.jsonl",
               json.dumps(set_records["knowledge/sets.jsonl"][2], ensure_ascii=False) + "\n")
        codes = _codes(root, "knowledge/sets.jsonl", zones, data_table, schema_root)
        report("T-NRM-10[claim-100]", "RM-FIELD" in codes,
               f"100 条 claim_mapping 被 maxItems 拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "knowledge/sets.jsonl",
               json.dumps(set_records["knowledge/sets.jsonl"][3], ensure_ascii=False) + "\n")
        codes = _codes(root, "knowledge/sets.jsonl", zones, data_table, schema_root)
        report("T-NRM-10[definition-status]", "RM-SCHEMA" in codes,
               f"非法 definitionStatus 被枚举拦下（命中 {sorted(codes) or '无'}）")
        codes = _codes(root, "knowledge/long-def.jsonl", zones, data_table, schema_root)
        report("T-NRM-10[long-def-ok]", "RM-FIELD" not in codes,
               f"2000 定义 + 800 说明（共 2800）不被单条配额误杀（命中 {sorted(codes) or '无'}）")

        pinned = json.loads(
            (schema_root / "scripts/spec-pins.json").read_text(encoding="utf-8")
        ).get("sections", {})
        # ADR-0029 甲一：spec 侧只钉 3 个运行期契约，归区表与契约 schema 退出钉扎、
        # 变更转人工审阅；本用例断言缩减后仍成立的事实（zone 配置不再受 spec-pins 钉扎）。
        pinned_ok = (
            "spec/ACCESS_ZONES.md" not in pinned
            and "contracts/schema/pm-slot-contract.schema.json" not in pinned
        )
        report("T-NRM-10[zone-pin]", pinned_ok,
               "归区表与契约 schema 已退出规格钉扎（ADR-0029 甲一，变更转人工审阅）")

        pageseq = header + "# " + " ".join(str(i) for i in range(1, 200)) + "\n"
        _write(root, "ontology/pageseq.ttl", pageseq)
        codes = _codes(root, "ontology/pageseq.ttl", zones, data_table, schema_root)
        report("T-NRM-10[pageseq]", "RM-ONTO-PAGESEQ" in codes,
               f"裸数字页码序列被拦下（命中 {sorted(codes) or '无'}）")
        triple_dump = header + "".join(
            f"ex:p{i} pm:page {i} .\n" for i in range(1, 300)
        )
        _write(root, "ontology/pageseq-triples.ttl", triple_dump)
        codes = _codes(root, "ontology/pageseq-triples.ttl", zones, data_table, schema_root)
        report("T-NRM-10[pageseq-triples]", "RM-ONTO-PAGESEQ" in codes,
               f"299 行 TTL 页码三元组转储被拦下（命中 {sorted(codes) or '无'}）")
        provenance = header_no_pages + 'ex:x a skos:Concept ;\n  dcterms:source "PMBOK8-2025" .\n'
        _write(root, "ontology/provenance.ttl", provenance)
        codes = _codes(root, "ontology/provenance.ttl", zones, data_table, schema_root)
        report("T-NRM-10[provenance]", "RM-ONTO-PROVENANCE" in codes,
               f"有来源无页码被拦下（命中 {sorted(codes) or '无'}）")
        both_missing = header_bare + 'ex:y a skos:Concept ;\n  skos:definition "未标来源也未标页码。" .\n'
        _write(root, "ontology/provenance-both.ttl", both_missing)
        codes = _codes(root, "ontology/provenance-both.ttl", zones, data_table, schema_root)
        report("T-NRM-10[provenance-both]", "RM-ONTO-PROVENANCE" in codes,
               f"来源与页码两项都缺被拦下（命中 {sorted(codes) or '无'}）")
        _write(root, "ontology/noheader.jsonld", '{"@id": "ex:x"}\n')
        codes = _codes(root, "ontology/noheader.jsonld", zones, data_table, schema_root)
        report("T-NRM-10[header-ext]", "RM-ONTO-HEADER" in codes,
               f"非 .ttl 本体扩展名同样要求头注释（命中 {sorted(codes) or '无'}）")

        # T-NRM-10b：`source_pages: n/a` 的依据必须可机械核验
        header_n_a = (
            "# self-authored: true\n# source_id: PMBOK8-2025\n"
            "# source_pages: n/a\n"
        )
        adr_rel = "adr/0010-self-authored-ontology-in-git.md"
        _write(root, adr_rel, "# ADR-0010\n自建本体入库边界。\n")
        body = 'ex:Project a skos:Concept ;\n  skos:definition "自写定义。" .\n'
        _write(root, "ontology/na-bare.ttl", header_n_a + body)
        codes = _codes(root, "ontology/na-bare.ttl", zones, data_table, schema_root)
        report("T-NRM-10b[na-no-basis]",
               {"RM-ONTO-HEADER", "RM-ONTO-PROVENANCE"} <= codes,
               f"只写 n/a 不给依据被两条规则同时拦下（命中 {sorted(codes) or '无'}）")

        basis_ok = header_n_a + (
            f"# source_pages_basis: 本文件结构、类与定义均为自写，未逐页对应来源；"
            f"依据 {adr_rel}\n"
        )
        _write(root, "ontology/na-basis-ok.ttl", basis_ok + body)
        codes = _codes(root, "ontology/na-basis-ok.ttl", zones, data_table, schema_root)
        report("T-NRM-10b[na-basis-ok]",
               not ({"RM-ONTO-HEADER", "RM-ONTO-PROVENANCE"} & codes),
               f"n/a 附自写理由与仓库内 ADR 引用放行（命中 {sorted(codes) or '无'}）")

        _write(root, "ontology/na-basis-empty.ttl",
               header_n_a + "# source_pages_basis:\n" + body)
        codes = _codes(root, "ontology/na-basis-empty.ttl", zones, data_table, schema_root)
        report("T-NRM-10b[na-basis-empty]", "RM-ONTO-PROVENANCE" in codes,
               f"依据为空串被拦下（命中 {sorted(codes) or '无'}）")

        for name, placeholder in (("na-basis-placeholder", "n/a"),
                                  ("na-basis-todo", "TBD"),
                                  ("na-basis-orphan-adr", "无页码定位 adr/9999-not-exist.md")):
            _write(root, f"ontology/{name}.ttl",
                   header_n_a + f"# source_pages_basis: {placeholder}\n" + body)
            codes = _codes(root, f"ontology/{name}.ttl", zones, data_table, schema_root)
            report(f"T-NRM-10b[{name}]",
                   "RM-ONTO-PROVENANCE" in codes,
                   f"依据为占位符或指向不存在的 ADR 被拦下（{placeholder!r}；命中 {sorted(codes) or '无'}）")

        contradict = basis_ok + 'ex:p1 pm:page 12 .\n'
        _write(root, "ontology/na-contradict.ttl", contradict)
        codes = _codes(root, "ontology/na-contradict.ttl", zones, data_table, schema_root)
        report("T-NRM-10b[na-contradict]", "RM-ONTO-PROVENANCE" in codes,
               f"n/a 与正文页码值矛盾仍被拦下，依据不能抵消矛盾（命中 {sorted(codes) or '无'}）")
        real_onto = []
        for path in sorted((schema_root / "ontology").glob("*.ttl")):
            rel = f"ontology/{path.name}"
            check_ontology(schema_root, rel, path.read_text(encoding="utf-8"), ".ttl", real_onto)
        report("T-NRM-10[real-ttl-clean]", not real_onto,
               f"5 份真实 TTL 召回 0（{len(real_onto)} 条命中），规则不再空转")

        # T-NRM-11：完整性 lint、按路径配额与复核攻击输入
        real_lint = lint_schema_files(schema_root)
        report("T-NRM-11[lint-real]", not real_lint,
               f"仓库内 7 份 schema 全部通过完整性 lint（问题 {len(real_lint)}）")

        weaken = json.loads(
            (schema_root / "contracts/schema/package-manifest.schema.json")
            .read_text(encoding="utf-8")
        )
        weaken["additionalProperties"] = True
        lint_errors, _ = lint_schema_doc("package-manifest", weaken)
        report("T-NRM-11[weaken-manifest]",
               any("additionalProperties" in message for message in lint_errors),
               f"package-manifest 削弱为 additionalProperties:true 被 lint 拦下（{lint_errors[:1]}）")

        broken = {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "tags": {"type": "array", "items": {"type": "string"}},
                "label": {"type": "string"},
                "meta": {"type": "object", "properties": {"x": {"type": "string", "maxLength": 10}}},
            },
        }
        lint_errors, _ = lint_schema_doc("broken", broken)
        report("T-NRM-11[lint-limits]",
               sum("缺少" in message for message in lint_errors) == 3,
               f"数组/字符串/对象三类缺上限各报一条（{len(lint_errors)} 条：{lint_errors}）")

        misspelled = {"type": "object", "additionalProperties": False,
                      "properties": {"a": {"type": "string", "mxLength": 10}}}
        lint_errors, _ = lint_schema_doc("misspelled", misspelled)
        report("T-NRM-11[lint-unknown]",
               any("不在支持白名单" in message for message in lint_errors),
               f"拼错的关键字 `mxLength` 被拦（{lint_errors[:1]}）")

        unsupported = {"type": "object", "additionalProperties": False,
                       "patternProperties": {"^x": {"type": "string", "maxLength": 10}}}
        lint_errors, _ = lint_schema_doc("unsupported", unsupported)
        report("T-NRM-11[lint-unsupported]",
               any("未纳入本仓库支持面" in message for message in lint_errors),
               f"未启用关键字 `patternProperties` 被拦（{lint_errors[:1]}）")

        ref_sibling = {
            "type": "object",
            "additionalProperties": False,
            "properties": {"a": {"$ref": "#/$defs/v", "maxLength": 5}},
            "$defs": {"v": {"type": "string", "maxLength": 10}},
        }
        lint_errors, _ = lint_schema_doc("ref-sibling", ref_sibling)
        report("T-NRM-11[lint-ref-sibling]",
               any("$ref` 与同级断言关键字并用" in message for message in lint_errors),
               f"`$ref` 与同级关键字并用被拦（{lint_errors[:1]}）")

        one_of_schema = {"oneOf": [{"type": "number"}, {"type": "integer"}]}
        collisions = validate(3, one_of_schema, root=one_of_schema)
        report("T-NRM-11[oneof-exclusive]",
               any("恰好命中 1 个分支" in message for _, _, message in collisions),
               f"oneOf 命中 2 个分支即失败，不再退化为 anyOf（{len(collisions)} 条）")

        # T-NRM-12：r4 攻击面——成熟实现的结构性消除
        for label, items in (("true", True), ("tuple", [{"type": "string", "maxLength": 3}])):
            loose = {
                "type": "object", "additionalProperties": False,
                "properties": {
                    "tags": {"type": "array", "maxItems": 3, "items": items},
                },
            }
            lint_errors, _ = lint_schema_doc(f"items-{label}", loose)
            report(f"T-NRM-12[items-{label}]",
                   any("`items` 必须是单个 schema 对象" in message for message in lint_errors),
                   f"`items: {label}` 被 lint 拦下（{lint_errors[:1]}）")

        enum_skip = {"type": "string", "maxLength": 5, "enum": ["aaaaaa"]}
        enum_hits = validate("aaaaaa", enum_skip, root=enum_skip)
        report("T-NRM-12[enum-maxlength]",
               any(keyword == "maxLength" for keyword, _, _ in enum_hits),
               f"enum 命中不跳过 maxLength（命中 {enum_hits[:1]}）")
        lint_errors, _ = lint_schema_doc("enum-no-max", {"type": "string", "enum": ["aaaaaa"]})
        report("T-NRM-12[enum-no-max]",
               any("`enum`/`const` 不豁免" in message for message in lint_errors),
               f"带 enum 的字符串仍须 maxLength（{lint_errors[:1]}）")

        typo_schema = {
            "type": "object", "additionalProperties": False,
            "properties": {"definition": {"type": "string", "maxLength": 100}},
            "x-prose-fields": [{"path": "definiton", "maxChars": 100}],
            "x-prose-budget": 100,
        }
        lint_errors, prose = lint_schema_doc("typo", typo_schema)
        report("T-NRM-12[prose-path-typo]",
               any("解析不到" in message for message in lint_errors) and not prose,
               f"散文路径拼错即失败，不静默失效（{lint_errors[:1]}）")
        good_schema = dict(typo_schema)
        good_schema["x-prose-fields"] = [{"path": "definition", "maxChars": 100}]
        lint_errors, prose = lint_schema_doc("good", good_schema)
        report("T-NRM-12[prose-path-ok]",
               not lint_errors and prose == [("definition", 100)],
               f"可解析路径正常登记（{prose}；{lint_errors[:1]}）")

        try:
            _validator_for({"$schema": "https://json-schema.org/draft/2020-12/schema",
                            "type": "strin"})
            meta_ok = False
        except _jsonschema.exceptions.SchemaError:
            meta_ok = True
        report("T-NRM-12[meta-schema]", meta_ok,
               "schema 自身过官方元 schema，写错类型即失败")

        saved = globals().get("_jsonschema")
        globals()["_jsonschema"] = None
        try:
            _validator_for({"type": "object"})
            fail_closed = False
        except SchemaDependencyError as exc:
            fail_closed = "不得跳过" in str(exc) and "pip install" in str(exc)
        finally:
            globals()["_jsonschema"] = saved
        report("T-NRM-12[dependency-fail-closed]", fail_closed,
               "依赖缺失时 fail-closed 并给出安装命令，不降级为跳过")

        with tempfile.TemporaryDirectory() as sub_root:
            sub_dir = Path(sub_root) / "contracts" / "schema" / "sub"
            sub_dir.mkdir(parents=True)
            (sub_dir / "leak.schema.json").write_text(
                json.dumps({"type": "object"}), encoding="utf-8"
            )
            sub_findings = lint_schema_files(Path(sub_root), schema_root=sub_root)
            report("T-NRM-12[recursive-subdir]",
                   any("schema/sub/leak.schema.json" in item.path for item in sub_findings),
                   f"子目录 schema 同样被 lint（{sub_findings[:1]}）")

        contract_many = json.loads(json.dumps(contract))
        contract_many["assumption_refs"] = [
            {
                "id": f"A-CONTRACT-{i}",
                "statement": "假" * 800,
                "verification": {
                    "type": "alignment_check",
                    "target_document": "AGENTS.md",
                    "alignment_criterion": "判" * 600,
                },
            }
            for i in range(1, 4)
        ]
        _write(root, "contracts/examples/three-assumptions.yaml",
               json.dumps(contract_many, ensure_ascii=False) + "\n")
        codes = _codes(root, "contracts/examples/three-assumptions.yaml",
                       zones, data_table, schema_root)
        report("T-NRM-11[assumptions-3]",
               "RM-FIELD" not in codes,
               f"3 条假设 × 1400（合计 4200）不被误杀（命中 {sorted(codes) or '无'}）")

        # r4 Q04：schema 合法的 20 条假设（合计 28,000）不得被路径预算误杀
        contract_max = json.loads(json.dumps(contract))
        contract_max["assumption_refs"] = [
            {
                "id": f"A-CONTRACT-{i}",
                "statement": "假" * 800,
                "verification": {
                    "type": "alignment_check",
                    "target_document": "AGENTS.md",
                    "alignment_criterion": "判" * 600,
                },
            }
            for i in range(1, 21)
        ]
        _write(root, "contracts/examples/twenty-assumptions.yaml",
               json.dumps(contract_max, ensure_ascii=False) + "\n")
        codes = _codes(root, "contracts/examples/twenty-assumptions.yaml",
                       zones, data_table, schema_root)
        report("T-NRM-12[assumptions-20]",
               "RM-FIELD" not in codes,
               f"20 条假设（合计 28,000）按出现次数计量，不被误杀（命中 {sorted(codes) or '无'}）")

        small_conflict = {
            "conflict_id": "C-2", "topic": "探针", "draft_ref": "K-1",
            "positions": [
                {"source_id": "PMBOK8-2025", "page": 10, "stance": "场" * 400}
                for _ in range(8)
            ],
            "relation": "contradicts", "recorded_fields": ["stance"],
            "note": "自写说明。",
        }
        _write(root, "spec/pilot/pilot-conflicts.jsonl",
               json.dumps(small_conflict, ensure_ascii=False) + "\n")
        codes = _codes(root, "spec/pilot/pilot-conflicts.jsonl",
                       zones, data_table, schema_root)
        report("T-NRM-12[positions-8]",
               "RM-FIELD" not in codes,
               f"8 条 positions（合计 3,200）不被路径预算误杀（命中 {sorted(codes) or '无'}）")

        # r5 攻击面：引用、灾难性回溯、深嵌套、运行时替换与指针契约
        missing_ref = {
            "type": "object", "additionalProperties": False,
            "properties": {"a": {"$ref": "#/$defs/nope"}},
            "$defs": {},
        }
        lint_errors, _ = lint_schema_doc("missing-ref", missing_ref)
        ref_hits = validate({"a": 1}, missing_ref, root=missing_ref)
        report(
            "T-NRM-12[missing-ref]",
            any("不存在的 `$defs/nope`" in message for message in lint_errors)
            and any(keyword == "schema" for keyword, _, _ in ref_hits),
            f"缺失本地 $ref 报错而不崩溃（{ref_hits[:1]}）",
        )

        # r6：撤掉嵌套量词启发式（schema 是自写可信资产，正则回溯不在威胁模型内），
        # 只保留 512 字符上限；常见“分隔符+段+重复”写法与交替型必须全部放行。
        common_patterns = {
            "semver": (
                r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
                r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
                r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
                r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
            ),
            "dotted-id": r"^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*$",
            "dotted-version": r"^\d+(?:\.\d+)*$",
            "list-of-pairs": (
                r"^[A-Za-z0-9_-]+:[A-Za-z0-9_-]+"
                r"(?:,[A-Za-z0-9_-]+:[A-Za-z0-9_-]+)*$"
            ),
            "alternation": r"^(a|aa)+$",
        }
        rejected = {}
        for name, pattern in common_patterns.items():
            pattern_errors, _ = lint_schema_doc(
                f"pattern-{name}",
                {"type": "string", "maxLength": 8192, "pattern": pattern},
            )
            if pattern_errors:
                rejected[name] = pattern_errors
        report(
            "T-NRM-12[pattern-common-forms]",
            not rejected,
            f"常见分隔符重复与交替型 pattern 全部放行（拒绝 {rejected}）",
        )

        overlong, _ = lint_schema_doc(
            "pattern-too-long",
            {"type": "string", "maxLength": 8192, "pattern": "a" * 513},
        )
        report(
            "T-NRM-12[pattern-length-only]",
            any("超过 512" in message for message in overlong),
            f"只按 512 字符上限拒绝超长 pattern（{overlong[:1]}）",
        )

        deep = {"type": "string", "maxLength": 5}
        for _ in range(1500):
            deep = {
                "type": "object", "additionalProperties": False,
                "properties": {"a": deep},
            }
        try:
            lint_errors, _ = lint_schema_doc("deep", deep)
            deep_ok = any("嵌套超过" in message for message in lint_errors)
        except RecursionError:
            deep_ok = False
        report(
            "T-NRM-12[deep-nesting]",
            deep_ok,
            "1500 层嵌套转为可诊断失败，不抛 RecursionError",
        )

        class EmptyValidator:
            def __init__(self, schema):
                self.schema = schema

            def iter_errors(self, value):
                return []

        saved_probe = globals().get("_RUNTIME_OK")
        globals()["_RUNTIME_OK"] = None
        try:
            _runtime_probe(EmptyValidator)
            probe_ok = False
        except SchemaDependencyError as exc:
            probe_ok = "sitecustomize" in str(exc)
        finally:
            globals()["_RUNTIME_OK"] = saved_probe
        report(
            "T-NRM-12[sitecustomize]",
            probe_ok,
            "校验器被换成空实现时行为探测 fail-closed",
        )

        ap_schema = {
            "type": "object", "additionalProperties": False,
            "properties": {
                "a": {
                    "type": "object", "additionalProperties": False,
                    "properties": {"b": {"type": "string", "maxLength": 2}},
                },
            },
        }
        ap_pointers = {pointer for _, pointer, _ in validate({"x": 1, "a": {"x": 2}}, ap_schema)}
        report(
            "T-NRM-12[additionalProperties-pointer]",
            "$.x" in ap_pointers and "$.a.x" in ap_pointers,
            f"未知键指针恢复为 $.x / $.a.x（实际 {sorted(ap_pointers)}）",
        )

        pn_schema = {
            "type": "object", "maxProperties": 2,
            "propertyNames": {"type": "string", "maxLength": 3},
            "additionalProperties": {"type": "string", "maxLength": 2},
        }
        pn_pointers = {pointer for _, pointer, _ in validate({"longkey": "v"}, pn_schema)}
        report(
            "T-NRM-12[propertyNames-pointer]",
            "$.longkey" in pn_pointers,
            f"propertyNames 指针恢复到 $.m.<键>（实际 {sorted(pn_pointers)}）",
        )

        id_map = {
            "authoritative": False,
            "purpose": "目" * 800,
            "batch": "M3",
            "generated": "2026-11-15",
            "d4_status": "未定",
            "formal_id_status": "待定",
            "notes": ["注" * 400 for _ in range(12)],
            "entries": [{
                "draft_id": "D-1", "knowledge_ref": "K-1", "entry_type": "term",
                "term": "探针", "candidate_iri": None,
                "candidate_iri_status": "pending", "candidate_iri_reason": None,
                "natural_key": "probe", "formal_id": None, "formal_id_status": "待定",
            }],
            "reverse_index": {},
            "rule_bindings": {},
            "reverse_rule_index": {},
            "statistics": {},
            "grounding_ref_semantics": "语" * 600,
        }
        _write(root, "spec/pilot/pilot-id-map.json",
               json.dumps(id_map, ensure_ascii=False) + "\n")
        codes = _codes(root, "spec/pilot/pilot-id-map.json", zones, data_table, schema_root)
        report("T-NRM-11[idmap-6200]",
               "RM-FIELD" not in codes,
               f"12 条 notes 的 id-map（合计 6200）不被误杀（命中 {sorted(codes) or '无'}）")

        conflicts = {
            "conflict_id": "C-1", "topic": "探针", "draft_ref": "K-1",
            "positions": [
                {"source_id": "PMBOK8-2025", "page": 10, "stance": "场" * 400}
                for _ in range(300)
            ],
            "relation": "contradicts", "recorded_fields": ["stance"],
            "note": "自写说明。",
        }
        _write(root, "spec/pilot/pilot-conflicts.jsonl",
               json.dumps(conflicts, ensure_ascii=False) + "\n")
        codes = _codes(root, "spec/pilot/pilot-conflicts.jsonl",
                       zones, data_table, schema_root)
        report("T-NRM-11[positions-300x400]", "RM-FIELD" in codes,
               f"positions 300×400 被 maxItems 与路径配额拦下（命中 {sorted(codes) or '无'}）")

        conflicts["positions"] = [{"source_id": "PMBOK8-2025", "page": 10, "stance": "场"}]
        conflicts["recorded_fields"] = ["字" * 120 for _ in range(200)]
        _write(root, "spec/pilot/pilot-conflicts.jsonl",
               json.dumps(conflicts, ensure_ascii=False) + "\n")
        codes = _codes(root, "spec/pilot/pilot-conflicts.jsonl",
                       zones, data_table, schema_root)
        report("T-NRM-11[recorded-200x120]", "RM-FIELD" in codes,
               f"recorded_fields 200×120 被 maxItems 拦下（命中 {sorted(codes) or '无'}）")

        tmp_schema = Path(tmp) / "schema-root"
        (tmp_schema / "contracts/schema").mkdir(parents=True)
        (tmp_schema / "contracts/schema/package-manifest.schema.json").write_text(
            json.dumps(weaken, ensure_ascii=False), encoding="utf-8"
        )
        codes = _codes(root, "manifest.json", zones, data_table, tmp_schema)
        report("T-NRM-11[weaken-fail-closed]", "RM-SCHEMA" in codes,
               f"被削弱的 schema 使数据文件 fail-closed（命中 {sorted(codes) or '无'}）")

        # T-NRM-09：归区表最长前缀与全仓覆盖
        real_zones = load_zone_table(schema_root)
        real_data = load_data_table(schema_root)
        checks = [
            ("scripts/README.md", "P"),
            ("ontology/fixtures/manifest.json", "D"),
            ("spec/pilot/pilot-entries.json", "D"),
            ("scripts/check_no_raw_material.py", "C"),
            ("ontology/core.ttl", "O"),
        ]
        ok = real_zones is not None
        for rel, expected in checks:
            entry = _match(rel, real_zones or [])
            ok = ok and entry is not None and entry["zone"] == expected
        report("T-NRM-09[prefix]", ok, "最长前缀归区符合预期")
        files = tracked_files(schema_root)
        unresolved = [f for f in files if _match(f, real_zones or []) is None]
        report("T-NRM-09[coverage]", not unresolved,
               f"全部 {len(files)} 个跟踪文件已归区（未归类 {len(unresolved)}）")
        if real_data is not None:
            d_files = [f for f in files if (_match(f, real_zones) or {}).get("zone") == "D"]
            unregistered = [f for f in d_files if _match(f, real_data) is None]
            report("T-NRM-09[registry]", not unregistered,
                   f"{len(d_files)} 个数据区文件均已登记（未登记 {len(unregistered)}）")
        else:
            report("T-NRM-09[registry]", False, "D 区准入登记表不可解析")

    print(f"自测结论：{executed - failures}/{executed} 通过")
    return 0 if failures == 0 else 1


def main():
    parser = argparse.ArgumentParser(description="按目录分区检查原始资料准入")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="运行分区准入判据双向覆盖自测（合成数据，不依赖本地 PDF）",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if args.self_test:
        return run_self_test()

    if not (root / ".git").exists():
        print(f"[错误] 不是 git 仓库：{root}", file=sys.stderr)
        return 2

    zones = load_zone_table(root)
    data_table = load_data_table(root)
    if zones is None or data_table is None:
        print(
            f"[错误] 无法解析 {ZONES_FILE} 的归区表或准入登记表；"
            "无法评估不等于通过。",
            file=sys.stderr,
        )
        return 2

    if _jsonschema is None:
        print(
            f"[无法评估] 缺少 jsonschema（{JSONSCHEMA_ERROR}）；安装：{JSONSCHEMA_HINT}；"
            "依赖缺失不得视为通过，也不得跳过校验。",
            file=sys.stderr,
        )
        return 2

    findings = []
    findings.extend(lint_schema_files(root))
    files = tracked_files(root)
    for rel in files:
        path = root / rel
        if path.is_symlink() or not path.is_file():
            findings.append(
                Finding(
                    "RM-ZONE", rel, None,
                    "非普通文件（子模块 gitlink、符号链接或缺失路径）；"
                    "D-8 只作声明式排除，出现即需重新裁定扫描范围",
                )
            )
            continue
        findings.extend(check_file(root, rel, zones, data_table))

    for f in findings:
        print(f.render())

    zone_counts = {"D": 0, "O": 0, "P": 0, "C": 0, "未归类": 0}
    for rel in files:
        entry = _match(rel, zones)
        zone_counts[entry["zone"] if entry else "未归类"] += 1

    print(
        f"原始资料入库检查：{len(files)} 个跟踪文件"
        f"（D {zone_counts['D']} / O {zone_counts['O']} / P {zone_counts['P']} / "
        f"C {zone_counts['C']} / 未归类 {zone_counts['未归类']}）；"
        f"{len(findings)} 个错误，阈值（体积 {MAX_FILE_BYTES}B / 单行 "
        f"{MAX_LINE_CHARS} 字符 / base64 {BASE64_RUN_CHARS} 字符 / 单条引用 "
        f"{MAX_QUOTE_LINE_CHARS} 字符 / 引用块 {MAX_QUOTE_BLOCK_CHARS} 字符 / "
        f"单条散文按 schema 的 x-prose-fields 逐路径计量 / 单文件散文字段 "
        f"{MAX_FILE_PROSE_CHARS} / 本体定义字面量 {MAX_DEFINITION_LITERAL_CHARS} / "
        f"其他字面量 {MAX_LITERAL_CHARS} / 本体注释 {MAX_ONTO_COMMENT_CHARS}）"
    )
    if findings:
        print("[阻断] CONSTITUTION 第 13 条：上述内容不得提交。", file=sys.stderr)
        return 1
    print("[通过] 已登记的结构条件成立；未命中不等于合规（见 13.3 第 5 项）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
