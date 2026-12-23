#!/usr/bin/env python3
"""技能分发包构建工具（批次 0208）。**非检查器**：不改判定语义、不进 pre-commit 门禁。

把 `git ls-files` 跟踪文件按显式白名单收录进 `dist/`（gitignore，不入库），
并生成四个挂载就绪产物：

- `LOADSET.md`：四场景速查索引。加载集与切片规则的唯一权威是
  `spec/CONTEXT_ASSEMBLY.md` §3，本工具只引用文号与预算，不复制定义。
- `runtime-config.template.json`：由 `contracts/schema/runtime-config.schema.json`
  递归推导的占位骨架，**不取任何 default**（AGENTS 1bis：未配置即
  cannot_evaluate）；生成后与 `scripts/config_codes.py` 的 CFG-01～19 登记
  交叉断言，键集合不符即退出 2（执行单停点 S2）。
- `runtime-config.template.md`：模板旁附说明（schema 各层
  additionalProperties=false，不允许 `_comment` 键，故以同名 .md 旁附）。
- `dist-manifest.json`：构建指纹（源提交、源 release_tag、逐文件 sha256）。

幂等：产物只依赖源文件内容与 HEAD 提交号，禁止时间戳/构建次数/随机序；
JSON 一律键排序 + indent=2 + 保留非 ASCII + 尾换行。

用法：
  python3 scripts/build_dist.py           # 全量重建 dist/
  python3 scripts/build_dist.py --check   # 内存重建并与现存 dist/ 对照
退出码：0 成功/一致；1 --check 发现漂移（列出文件）；2 输入不合法
（schema/manifest 缺失或不可解析、模板与 CFG 登记不符、git 不可用）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

# 收录白名单（执行单 §1.1 + 人类责任方 2026-12-13 裁决扩入
# LICENSE、README.en.md、runtime/ 整目录）。
ROOT_FILES = (
    "README.md",
    "QUICKSTART.md",
    "CHARTER.md",
    "CONSTITUTION.md",
    "GRAMMAR.md",
    "SOURCE_LEDGER.md",
    "GLOSSARY.md",
    "AGENTS.md",
    "manifest.json",
    "CHANGELOG.md",
    "CHANGELOG-archive.md",
    "CHANGELOG-archive-002.md",
    "TODO.md",
    "ROADMAP.md",
    "ERRATA.md",
    "STATE.md",
    "REFERENCE_LEDGER.md",
    "GAP_LEDGER.md",
    "LICENSE",
    "README.en.md",
)
DIRS = (
    "spec/",
    "contracts/",
    "knowledge/",
    "validation/",
    "adr/",
    "ontology/",
    "scripts/",
    "runtime/",
)
# 排除表：宿主挂载不需要本仓开发钩子与忽略规则。
EXCLUDE_FILES = (".gitignore",)
EXCLUDE_DIRS = (".githooks/",)

SCHEMA_PATH = ROOT / "contracts/schema/runtime-config.schema.json"
MANIFEST_PATH = ROOT / "manifest.json"
SELF_NAME = "dist-manifest.json"


def fail_input(detail: str) -> None:
    print(f"输入不合法：{detail}", file=sys.stderr)
    sys.exit(2)


def git_bytes(*args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True
    )
    if result.returncode != 0:
        fail_input(f"git {' '.join(args)} 失败：{result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def tracked_files() -> list[str]:
    raw = git_bytes("-c", "core.quotepath=off", "ls-files", "-z")
    return sorted(name for name in raw.decode("utf-8").split("\0") if name)


def classify(name: str) -> str:
    """返回 include / exclude / warn 三态；warn 不收录也不静默丢弃。"""
    if name in ROOT_FILES or any(name.startswith(d) for d in DIRS):
        return "include"
    if name in EXCLUDE_FILES or any(name.startswith(d) for d in EXCLUDE_DIRS):
        return "exclude"
    return "warn"


def canonical_json(value: object) -> bytes:
    return (
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    ).encode("utf-8")


def skeleton(schema: dict) -> object:
    """由 schema 递归推导占位骨架。只认 const/properties/items/additionalProperties；
    **不读 default**——判定性项无默认，非判定性项（CFG-10/11）的默认也不进模板。"""
    if "const" in schema:
        return schema["const"]
    kind = schema.get("type")
    if kind == "object":
        properties = schema.get("properties")
        if isinstance(properties, dict):
            return {key: skeleton(child) for key, child in properties.items()}
        # additionalProperties 为子 schema 的开放映射（如 CFG-12.approver_role_map）
        # 占位为空映射，键由挂载方与项目约定后填写。
        return {}
    if kind == "array":
        items = schema.get("items")
        if isinstance(items, dict) and items.get("type") == "object":
            return [skeleton(items)]
        return []
    return None


def build_template() -> bytes:
    try:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail_input(f"无法读取配置 schema：{exc}")
    template = skeleton(schema)
    # 交叉断言（停点 S2）：模板 config 键集合必须恰好等于 config_codes 的登记。
    sys.path.insert(0, str(ROOT / "scripts"))
    import config_codes

    got = set(template.get("config", {}))
    want = set(config_codes.CFG_IDS)
    if got != want:
        fail_input(
            "模板与 CFG 登记不符（S2）："
            f"多出 {sorted(got - want)}，缺少 {sorted(want - got)}"
        )
    return canonical_json(template)


TEMPLATE_MD = """# runtime-config.template.json 使用说明

本模板由 `scripts/build_dist.py` 从 `contracts/schema/runtime-config.schema.json`
递归推导生成，是**占位骨架，不是可用配置**：

- 每个占位（`null`、空数组、空映射）必须由挂载方（项目用户）与项目约定后填写；
  本技能不内置任何默认值（`AGENTS.md` 1bis）。
- 判定性配置项未填写即 `cannot_evaluate`（退出码 3），不得回落为通过；
  CFG-10/CFG-11 虽为非判定性项，模板同样不预填其 schema 默认值。
- 填写后的配置实例须通过 `contracts/schema/runtime-config.schema.json` 校验，
  并按 `contracts/schema/runtime-config-lock.schema.json` 生成配置摘要
  （`config.digest` / `item_digests`，算法见 `scripts/config_codes.py`），
  指纹随产出工件留痕；缺指纹的结果不得用于验收或对外宣称。
"""


def build_loadset(manifest: dict) -> bytes:
    entrypoint = manifest.get("entrypoint", "README.md")
    text = f"""# LOADSET — 四场景加载速查索引

**加载集与切片规则的唯一权威是本包内 `spec/CONTEXT_ASSEMBLY.md` §3**；
本文件只是快速索引，两者冲突以前者为准。

| 场景 | 触发（定义见 §2） | 必读文件（加载级别与切片规则见 §3） | 预算参考（见 §3） |
|---|---|---|---|
| S1 首次接触 | 首次了解本技能，无项目输入 | `README.md`、`CHARTER.md` | 总计 8–12k，见 §3 S1 |
| S2 检查执行 | 有项目上下文，执行规则检查 | `validation/CHECKLIST.md`（按规则组切片）、`spec/methods/deterministic-checker.md`（涉及 check_id 行 + 附录 B）、挂载领域契约文件 | 单规则组 3–5k；跨规则组 6–10k，见 §3 S2 |
| S3 日常使用 | 完整走一次项目管理活动 | S2 基础上追加 `AGENTS.md`（第 1、2、5、5bis、6 条）、`spec/ASSUMPTION_PROTOCOL.md`、`spec/INTERFACE_CONTRACT_SPEC.md`（第 2、4 节） | 单类别 8–12k；跨类别 12–18k，见 §3 S3 |
| S4 治理修改 | 修改成文法、来源、术语或编译方法 | `CONSTITUTION.md`、`adr/ADR-TEMPLATE.md`、`adr/0001-*.md`、`adr/0002-*.md`、`CHANGELOG.md`（最近 3 批次）、`TODO.md`、目标文件 | 通常 15–25k，见 §3 S4 |

## 挂载入口

- 本包 `manifest.json` 的 `entrypoint` = `{entrypoint}`。
- 宿主运行时按 `AGENTS.md` 6bis 在每次运行前执行装配（依据
  `spec/CONTEXT_ASSEMBLY.md`），产出装配清单；运行后检查清单的
  `degradations` 与 `blocked` 字段，降级不得静默（§4）。
- 运行期配置从 `runtime-config.template.json` 起步，说明见
  `runtime-config.template.md`。
"""
    return text.encode("utf-8")


def collect() -> tuple[dict[str, bytes], list[str]]:
    """内存构建全部产物内容。返回 (路径→字节, 白名单外告警清单)。"""
    files: dict[str, bytes] = {}
    warnings: list[str] = []
    for name in tracked_files():
        verdict = classify(name)
        if verdict == "include":
            files[name] = (ROOT / name).read_bytes()
        elif verdict == "warn":
            warnings.append(name)
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail_input(f"无法读取源 manifest.json：{exc}")
    files["LOADSET.md"] = build_loadset(manifest)
    files["runtime-config.template.json"] = build_template()
    files["runtime-config.template.md"] = TEMPLATE_MD.encode("utf-8")
    dist_manifest = {
        "dist_format": 1,
        "source_commit": git_bytes("rev-parse", "HEAD").decode().strip(),
        "source_release_tag": manifest["release_tag"],
        "package_version": manifest["package_version"],
        "file_count": len(files),
        "files": {
            name: hashlib.sha256(content).hexdigest()
            for name, content in sorted(files.items())
        },
    }
    files[SELF_NAME] = canonical_json(dist_manifest)
    return files, warnings


def check(files: dict[str, bytes]) -> int:
    if not DIST.is_dir():
        print("dist/ 不存在，请先运行默认构建", file=sys.stderr)
        return 1
    actual = {
        str(path.relative_to(DIST)): path
        for path in sorted(DIST.rglob("*"))
        if path.is_file()
    }
    missing = sorted(set(files) - set(actual))
    extra = sorted(set(actual) - set(files))
    changed = sorted(
        name
        for name in set(files) & set(actual)
        if actual[name].read_bytes() != files[name]
    )
    if missing or extra or changed:
        for name in missing:
            print(f"漂移（缺失）：{name}")
        for name in extra:
            print(f"漂移（多余）：{name}")
        for name in changed:
            print(f"漂移（内容异）：{name}")
        return 1
    print(f"--check 通过：{len(files)} 个文件与重新构建逐字节一致")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="构建技能分发包 dist/（非检查器）")
    parser.add_argument("--check", action="store_true", help="对照现存 dist/，不写盘")
    args = parser.parse_args()

    files, warnings = collect()
    if warnings:
        print("告警：以下跟踪文件不在白名单也不在排除表，未收录：", file=sys.stderr)
        for name in warnings:
            print(f"  {name}", file=sys.stderr)

    if args.check:
        return check(files)

    if DIST.exists():
        shutil.rmtree(DIST)
    for name, content in sorted(files.items()):
        target = DIST / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    print(f"dist/ 构建完成：{len(files)} 个文件（含 {SELF_NAME}，file_count={len(files) - 1}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())