#!/usr/bin/env python3
"""运行期对象清单的生成与校验（T-151 第一阶段，批次 0164）。

从既有事实源只读盘点 7 类运行期对象（任务/工序/工件/检查/计算方法/闸门/配置键），
规范化为 runtime/runtime-objects.json。本脚本是读数不是改数：不修改任何事实源，
仅 --write 写清单文件。闸门取自任务目录各任务 gates 字段的并集（目录无独立 gates[] 段）。

结构校验（错误，阻断）：E01 任务工序存在；E02 任务输出工件已登记；E03 任务检查已实现；
E04 工序 schema 工件已登记；E05 工序检查已实现；E06 工序计算方法已实现；
E07 counts 与实际统计一致；E08 --check 时磁盘清单与再生成字节一致。
告警（不阻断）：W01 已实现未引用检查；W02 未引用工件；W03 无任务引用的闸门。

用法：python3 scripts/check_runtime_objects.py [--check | --write | --self-test] [--root DIR]
退出码：0 = 通过（含警告）/写入成功/自测全过；1 = 结构错误或字节漂移/自测失败；
      2 = 输入不可解析。
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

MANIFEST = Path("runtime/runtime-objects.json")
MANIFEST_VERSION = "1.0.0"
GENERATED_FROM = [
    "runtime/task-catalog.json",
    "runtime/procedures/*.json",
    "runtime/artifacts/*.schema.json",
    "scripts/pm_caps.py::CHECK_REGISTRY",
    "scripts/pm_caps.py::COMPUTE_REGISTRY",
    "scripts/pm_config.py::CFG_IDS",
]


class InputError(Exception):
    """事实源不可解析（退出码 2）。"""


def repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if result.returncode != 0:
        print("[错误] 当前目录不在 git 仓库中，无法盘点运行期对象。")
        sys.exit(2)
    return Path(result.stdout.strip())


def _load_registry_module(root: Path, name: str):
    path = root / "scripts" / f"{name}.py"
    if not path.is_file():
        raise InputError(f"缺少注册表脚本：scripts/{name}.py")
    spec = importlib.util.spec_from_file_location(f"_runtime_objects_{name}", path)
    module = importlib.util.module_from_spec(spec)
    # dataclasses 等会按 __module__ 回查 sys.modules，须先注册再执行。
    sys.modules[spec.name] = module
    scripts_dir = str(root / "scripts")
    inserted = scripts_dir not in sys.path
    if inserted:
        sys.path.insert(0, scripts_dir)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        raise InputError(f"注册表脚本不可解析：scripts/{name}.py（{exc}）")
    finally:
        sys.modules.pop(spec.name, None)
        if inserted:
            sys.path.remove(scripts_dir)
    return module


def load_sources(root: Path) -> dict:
    """读取全部事实源；任何不可解析情形抛 InputError。"""
    try:
        catalog = json.loads(
            (root / "runtime/task-catalog.json").read_text(encoding="utf-8")
        )
        tasks = catalog["tasks"]
        if not isinstance(tasks, list):
            raise InputError("task-catalog.json 的 tasks 不是数组")
        for task in tasks:
            for key in ("id", "domain", "procedure"):
                if key not in task:
                    raise InputError(f"任务缺少字段 {key}：{task}")
        procedures = []
        for path in sorted((root / "runtime/procedures").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            if "procedure" not in data or "steps" not in data:
                raise InputError(f"工序文件缺少 procedure/steps：{path.name}")
            for step in data["steps"]:
                if "id" not in step or "op" not in step:
                    raise InputError(f"工序步骤缺少 id/op：{path.name}")
            procedures.append(data)
        artifacts = []
        for path in sorted((root / "runtime/artifacts").glob("*.schema.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            const = data.get("properties", {}).get("artifact_type", {}).get("const")
            if const is None:
                raise InputError(f"工件 schema 缺少 artifact_type.const：{path.name}")
            artifacts.append(
                {
                    "id": path.name[: -len(".schema.json")],
                    "schema": path.relative_to(root).as_posix(),
                    "artifact_type": const,
                }
            )
        caps = _load_registry_module(root, "pm_caps")
        config = _load_registry_module(root, "pm_config")
        check_registry = getattr(caps, "CHECK_REGISTRY", None)
        compute_registry = getattr(caps, "COMPUTE_REGISTRY", None)
        cfg_ids = getattr(config, "CFG_IDS", None)
        if not isinstance(check_registry, dict) or not isinstance(compute_registry, dict):
            raise InputError("pm_caps 的 CHECK_REGISTRY/COMPUTE_REGISTRY 不是字典")
        if cfg_ids is None:
            raise InputError("pm_config 缺少 CFG_IDS")
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise InputError(f"事实源不可解析：{exc}")
    return {
        "tasks": tasks,
        "procedures": procedures,
        "artifacts": artifacts,
        "check_ids": sorted(check_registry),
        "method_ids": sorted(compute_registry),
        "cfg_ids": sorted(cfg_ids),
    }


def build_manifest(sources: dict) -> dict:
    """规范化生成清单：键序固定，数组按 id 字典序。"""
    tasks = sources["tasks"]
    procedures = sources["procedures"]
    artifacts = sources["artifacts"]
    check_ids = sources["check_ids"]
    method_ids = sources["method_ids"]
    cfg_ids = sources["cfg_ids"]

    check_catalog_refs = {cid: [] for cid in check_ids}
    gate_refs: dict[str, list[str]] = {}
    task_entries = []
    for task in sorted(tasks, key=lambda t: t["id"]):
        procedure = task["procedure"]
        if procedure.endswith(".json"):
            procedure = procedure[: -len(".json")]
        outputs = sorted(task.get("outputs", []))
        gates = sorted(task.get("gates", []))
        checks = sorted(task.get("checks", []))
        task_entries.append(
            {
                "id": task["id"],
                "domain": task["domain"],
                "procedure": procedure,
                "outputs": outputs,
                "gates": gates,
                "checks": checks,
            }
        )
        for gate in gates:
            gate_refs.setdefault(gate, []).append(task["id"])
        for cid in checks:
            if cid in check_catalog_refs:
                check_catalog_refs[cid].append(task["id"])

    check_procedure_refs = {cid: [] for cid in check_ids}
    method_refs = {mid: [] for mid in method_ids}
    procedure_entries = []
    for proc in sorted(procedures, key=lambda p: p["procedure"]):
        schemas: set[str] = set()
        pchecks: set[str] = set()
        pmethods: set[str] = set()
        steps = []
        for step in proc["steps"]:
            steps.append({"id": step["id"], "op": step["op"]})
            if "schema" in step:
                schemas.add(step["schema"])
            pchecks.update(step.get("checks", []))
            if "method" in step:
                pmethods.add(step["method"])
        for cid in sorted(pchecks):
            if cid in check_procedure_refs:
                check_procedure_refs[cid].append(proc["procedure"])
        for mid in sorted(pmethods):
            if mid in method_refs:
                method_refs[mid].append(proc["procedure"])
        procedure_entries.append(
            {
                "id": proc["procedure"],
                "schemas": sorted(schemas),
                "checks": sorted(pchecks),
                "methods": sorted(pmethods),
                "steps": sorted(steps, key=lambda s: s["id"]),
            }
        )

    artifact_entries = [
        {"id": a["id"], "schema": a["schema"], "artifact_type": a["artifact_type"]}
        for a in sorted(artifacts, key=lambda a: a["id"])
    ]
    check_entries = []
    unreferenced = []
    for cid in check_ids:
        catalog = sorted(set(check_catalog_refs[cid]))
        procs = sorted(set(check_procedure_refs[cid]))
        check_entries.append(
            {
                "id": cid,
                "implemented": True,
                "referenced_by": {"catalog": catalog, "procedures": procs},
            }
        )
        if not catalog and not procs:
            unreferenced.append(cid)
    method_entries = [
        {"id": mid, "implemented": True, "referenced_by": sorted(set(method_refs[mid]))}
        for mid in method_ids
    ]
    gate_entries = [
        {"id": gate, "referenced_by": sorted(set(gate_refs[gate]))}
        for gate in sorted(gate_refs)
    ]
    config_entries = [{"id": cid} for cid in cfg_ids]

    counts = {
        "tasks": len(task_entries),
        "procedures": len(procedure_entries),
        "artifacts": len(artifact_entries),
        "checks_implemented": len(check_entries),
        "checks_referenced": len(check_entries) - len(unreferenced),
        "methods": len(method_entries),
        "gates": len(gate_entries),
        "config_keys": len(config_entries),
    }
    return {
        "manifest_version": MANIFEST_VERSION,
        "generated_from": list(GENERATED_FROM),
        "objects": {
            "tasks": task_entries,
            "procedures": procedure_entries,
            "artifacts": artifact_entries,
            "checks": check_entries,
            "methods": method_entries,
            "gates": gate_entries,
            "config_keys": config_entries,
        },
        "counts": counts,
        "unreferenced_checks": unreferenced,
    }


def validate(manifest: dict, sources: dict) -> tuple[list[str], list[str]]:
    """E01–E07 结构校验与 W01–W03 告警。"""
    errors: list[str] = []
    warnings: list[str] = []
    objs = manifest["objects"]
    procedure_ids = {p["procedure"] for p in sources["procedures"]}
    artifact_ids = {a["id"] for a in sources["artifacts"]}
    check_ids = set(sources["check_ids"])
    method_ids = set(sources["method_ids"])

    for task in objs["tasks"]:
        if task["procedure"] not in procedure_ids:
            errors.append(f"E01：任务 {task['id']} 指向不存在工序 {task['procedure']}")
        for out in task["outputs"]:
            if out not in artifact_ids:
                errors.append(f"E02：任务 {task['id']} 输出未登记工件 {out}")
        for cid in task["checks"]:
            if cid not in check_ids:
                errors.append(f"E03：任务 {task['id']} 引用未实现检查 {cid}")
    for proc in sources["procedures"]:
        for step in proc["steps"]:
            if "schema" in step and step["schema"] not in artifact_ids:
                errors.append(
                    f"E04：工序 {proc['procedure']} 步骤 {step['id']} "
                    f"引用未登记工件 {step['schema']}"
                )
            for cid in step.get("checks", []):
                if cid not in check_ids:
                    errors.append(
                        f"E05：工序 {proc['procedure']} 步骤 {step['id']} "
                        f"引用未实现检查 {cid}"
                    )
            if "method" in step and step["method"] not in method_ids:
                errors.append(
                    f"E06：工序 {proc['procedure']} 步骤 {step['id']} "
                    f"引用未实现计算方法 {step['method']}"
                )

    actual = {
        "tasks": len(objs["tasks"]),
        "procedures": len(objs["procedures"]),
        "artifacts": len(objs["artifacts"]),
        "checks_implemented": len(objs["checks"]),
        "checks_referenced": sum(
            1
            for c in objs["checks"]
            if c["referenced_by"]["catalog"] or c["referenced_by"]["procedures"]
        ),
        "methods": len(objs["methods"]),
        "gates": len(objs["gates"]),
        "config_keys": len(objs["config_keys"]),
    }
    for key, value in actual.items():
        if manifest["counts"].get(key) != value:
            errors.append(
                f"E07：counts.{key} 登记 {manifest['counts'].get(key)}，实际 {value}"
            )

    for check in objs["checks"]:
        refs = check["referenced_by"]
        if check["implemented"] and not refs["catalog"] and not refs["procedures"]:
            warnings.append(f"W01：检查 {check['id']} 已实现但未被任何任务或工序引用")
    used_artifacts = {out for t in objs["tasks"] for out in t["outputs"]} | {
        s for p in objs["procedures"] for s in p["schemas"]
    }
    for artifact in objs["artifacts"]:
        if artifact["id"] not in used_artifacts:
            warnings.append(
                f"W02：工件 {artifact['id']} 未被任何任务输出或工序 schema 引用"
            )
    for gate in objs["gates"]:
        if not gate["referenced_by"]:
            warnings.append(f"W03：闸门 {gate['id']} 没有任何任务引用")
    return errors, warnings


def serialize(manifest: dict) -> str:
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def summary_line(manifest: dict) -> str:
    counts = manifest["counts"]
    unreferenced = len(manifest["unreferenced_checks"])
    return (
        f"运行期对象清单：tasks {counts['tasks']} / procedures {counts['procedures']} / "
        f"artifacts {counts['artifacts']} / checks {counts['checks_implemented']}"
        f"（引用 {counts['checks_referenced']}，未引用 {unreferenced}）/ "
        f"methods {counts['methods']} / gates {counts['gates']} / "
        f"config {counts['config_keys']}。"
    )


def evaluate(root: Path, sources: dict) -> tuple[dict, list[str], list[str]]:
    """再生成 + 结构校验 + E08 字节比较（纯函数，供运行与自测共用）。"""
    manifest = build_manifest(sources)
    errors, warnings = validate(manifest, sources)
    path = root / MANIFEST
    expected = serialize(manifest).encode("utf-8")
    if not path.is_file():
        errors.append("E08：清单文件不存在：runtime/runtime-objects.json")
    elif path.read_bytes() != expected:
        errors.append("E08：清单文件与再生成结果字节不一致")
    return manifest, errors, warnings


def run_check(root: Path, sources: dict) -> int:
    manifest, errors, warnings = evaluate(root, sources)
    for warning in warnings:
        print(f"[警告] {warning}")
    for error in errors:
        print(f"[错误] {error}")
    print(summary_line(manifest))
    if errors:
        print(f"[失败] 结构校验或字节一致性未通过（{len(errors)} 个错误）。")
        return 1
    print(f"[通过] 清单与再生成字节一致，结构校验通过（警告 {len(warnings)} 条）。")
    return 0


def run_write(root: Path, sources: dict) -> int:
    manifest = build_manifest(sources)
    errors, warnings = validate(manifest, sources)
    for warning in warnings:
        print(f"[警告] {warning}")
    for error in errors:
        print(f"[错误] {error}")
    print(summary_line(manifest))
    if errors:
        print("[失败] 存在结构错误，未写入。")
        return 1
    path = root / MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(serialize(manifest), encoding="utf-8")
    print("[完成] 已写入 runtime/runtime-objects.json。")
    return 0


FIXTURE_CAPS = (
    "CHECK_REGISTRY = {\n"
    '    "c.ok": lambda payload: None,\n'
    '    "c.unused": lambda payload: None,\n'
    "}\n"
    "COMPUTE_REGISTRY = {\n"
    '    "m.ok": lambda payload: None,\n'
    "}\n"
)
FIXTURE_CONFIG = 'CFG_IDS = ("CFG-01",)\n'


def _fixture_root(tmp: Path, task: dict | None = None, steps: list | None = None) -> Path:
    """在临时目录构造最小夹具；不读取真实仓库文件。"""
    (tmp / "runtime/procedures").mkdir(parents=True)
    (tmp / "runtime/artifacts").mkdir(parents=True)
    (tmp / "scripts").mkdir(parents=True)
    if task is None:
        task = {
            "id": "T01",
            "domain": "schedule",
            "procedure": "p1.json",
            "outputs": ["a1"],
            "gates": ["G1"],
            "checks": ["c.ok"],
        }
    catalog = {"catalog_version": "1.0.0", "tasks": [task]}
    (tmp / "runtime/task-catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False), encoding="utf-8"
    )
    if steps is None:
        steps = [
            {"id": "S1", "op": "fill_schema", "schema": "a1"},
            {"id": "S2", "op": "check", "checks": ["c.ok"]},
            {"id": "S3", "op": "compute", "method": "m.ok"},
        ]
    proc = {"procedure": "p1", "version": "1.0.0", "task": "T01", "steps": steps}
    (tmp / "runtime/procedures/p1.json").write_text(
        json.dumps(proc, ensure_ascii=False), encoding="utf-8"
    )
    schema = {"properties": {"artifact_type": {"const": "a1"}}}
    (tmp / "runtime/artifacts/a1.schema.json").write_text(
        json.dumps(schema), encoding="utf-8"
    )
    (tmp / "scripts/pm_caps.py").write_text(FIXTURE_CAPS, encoding="utf-8")
    (tmp / "scripts/pm_config.py").write_text(FIXTURE_CONFIG, encoding="utf-8")
    return tmp


def self_test() -> int:
    cases: list[tuple[str, str, str, bool, str]] = []
    with tempfile.TemporaryDirectory(prefix="runtime-objects-selftest-") as tmp:
        base = Path(tmp)

        root = _fixture_root(
            base / "e01",
            task={
                "id": "T01",
                "domain": "schedule",
                "procedure": "ghost.json",
                "outputs": ["a1"],
                "gates": ["G1"],
                "checks": ["c.ok"],
            },
        )
        sources = load_sources(root)
        errors, _ = validate(build_manifest(sources), sources)
        hit = next((e for e in errors if e.startswith("E01")), "")
        cases.append(("E01", "任务指向不存在工序", "报错", bool(hit), hit or "未报 E01"))

        root = _fixture_root(
            base / "e02",
            task={
                "id": "T01",
                "domain": "schedule",
                "procedure": "p1.json",
                "outputs": ["ghost"],
                "gates": ["G1"],
                "checks": ["c.ok"],
            },
        )
        sources = load_sources(root)
        errors, _ = validate(build_manifest(sources), sources)
        hit = next((e for e in errors if e.startswith("E02")), "")
        cases.append(("E02", "任务输出未登记工件", "报错", bool(hit), hit or "未报 E02"))

        root = _fixture_root(
            base / "e03",
            task={
                "id": "T01",
                "domain": "schedule",
                "procedure": "p1.json",
                "outputs": ["a1"],
                "gates": ["G1"],
                "checks": ["c.ghost"],
            },
        )
        sources = load_sources(root)
        errors, _ = validate(build_manifest(sources), sources)
        hit = next((e for e in errors if e.startswith("E03")), "")
        cases.append(("E03", "任务引用未实现检查", "报错", bool(hit), hit or "未报 E03"))

        root = _fixture_root(
            base / "e06",
            steps=[
                {"id": "S1", "op": "fill_schema", "schema": "a1"},
                {"id": "S2", "op": "compute", "method": "m.ghost"},
            ],
        )
        sources = load_sources(root)
        errors, _ = validate(build_manifest(sources), sources)
        hit = next((e for e in errors if e.startswith("E06")), "")
        cases.append(
            ("E06", "工序引用未实现计算方法", "报错", bool(hit), hit or "未报 E06")
        )

        root = _fixture_root(base / "e08")
        sources = load_sources(root)
        good = serialize(build_manifest(sources)).encode("utf-8")
        (root / MANIFEST).write_bytes(good + b"\n")
        _, errors, _ = evaluate(root, sources)
        hit = next((e for e in errors if e.startswith("E08")), "")
        cases.append(("E08", "清单字节漂移", "报错", bool(hit), hit or "未报 E08"))

        root = _fixture_root(base / "w01")
        sources = load_sources(root)
        manifest = build_manifest(sources)
        (root / MANIFEST).write_bytes(serialize(manifest).encode("utf-8"))
        _, errors, warnings = evaluate(root, sources)
        hit = next((w for w in warnings if w.startswith("W01") and "c.unused" in w), "")
        cases.append(
            (
                "W01",
                "存在未引用检查",
                "通过并列出该检查",
                not errors and bool(hit),
                hit or ("未列出 c.unused" if not errors else "；".join(errors)),
            )
        )

    print("| 编号 | 场景 | 预期 | 实际 | 证据 |")
    print("|---|---|---|---|---|")
    passed = 0
    for cid, scene, expect, ok, evidence in cases:
        passed += 1 if ok else 0
        print(f"| {cid} | {scene} | {expect} | {'符合' if ok else '不符'} | {evidence} |")
    print(f"自测 {passed}/{len(cases)} 通过")
    return 0 if passed == len(cases) else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="再生成并与磁盘清单逐字节比较（默认行为）"
    )
    parser.add_argument("--write", action="store_true", help="规范化生成并写盘")
    parser.add_argument(
        "--self-test", action="store_true", help="内置正负例，不依赖仓库状态"
    )
    parser.add_argument("--root", help="仓库根目录；默认由 git 推断")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    root = Path(args.root).resolve() if args.root else repo_root()
    try:
        sources = load_sources(root)
    except InputError as exc:
        print(f"[错误] {exc}")
        return 2
    if args.write:
        return run_write(root, sources)
    return run_check(root, sources)


if __name__ == "__main__":
    sys.exit(main())
