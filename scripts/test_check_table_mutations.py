#!/usr/bin/env python3
"""A.2 变异测试：固定变异集 + 可重复执行。

对 methods/deterministic-checker.md 的 A.2 子句表逐条施加语义变异，调用
`scripts/check_three_table.py --method <变异副本>`，要求每一处变异都被检查器
抓到（退出码 1），且证据命中预期机制。

变异集是固定的（见 MUTATIONS）；脚本只读原文件，变异副本写入临时目录，不改
工作区。重复执行结论一致。

A.2 签收正负例（S01–S15 及 S05b/S07b/S08b/S09b）在仓库的一次性克隆里构造提交：A.2 已退出
`scripts/spec-pins.json` 钉扎面（ADR-0029 甲一），`check_three_table.py` 规则 8 直接向
git 核验签收行基线的存在性、祖先关系与“基线处 A.2 区段文本 == 当前”，这些事实
只能在带提交的仓库里造出来。规则 8 另有一道与基线无关的签收行形状检查（模板签收行
至多一行、须为区段最后一条非空行）：S08b/S09b 把形状违规提交进基线再以其为基线签收，
此时基线两侧文本相同、内容一致性放行，只有形状检查能拦。S11/S12 在签收行前后插入
`### A.20` 诱饵标题并在其下新增子句、同步指纹：区段边界若按 `### ` 前缀判定，后续内容
会落到区段之外，形成「内容已改、指纹已同步」的假合规；规则 8 的区段边界按标题判定。
克隆放在系统临时目录，原仓库只读。

用法：python3 scripts/test_check_table_mutations.py [--root DIR]
退出码：0 = 全部变异被抓到；1 = 至少一条未抓到；2 = 基线或结构异常。
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# 钩子环境下 Git 会导出 GIT_DIR/GIT_WORK_TREE 等变量，覆盖 cwd；
# 必须剥掉这些变量，否则临时克隆里的提交会落进真实仓库。
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

METHOD = Path("spec/methods/deterministic-checker.md")

# A.2 签收正负例清单（编号, 场景）；用例未执行时按此清单报数。
SIGNOFF_SCENES = (
    ("S01", "只改 A.2 + --write，不更新签收"),
    ("S02", "改 A.2 并更新签收（基线为含该内容的提交）"),
    ("S03", "签收行基线改为 deadbee"),
    ("S04", "签收行基线改为另一真实祖先提交（其 A.2 内容不同）"),
    ("S05", "签收行日期不是合法日历日期"),
    ("S05b", "签收行日期改为另一合法日期（仅校验格式，无证据可比对）"),
    ("S06", "签收行基线是非祖先的悬空提交（内容相同）"),
    ("S07", "签收行之后插入只带前缀的伪签收行"),
    ("S07b", "签收行之后插入半截模板的伪签收行"),
    ("S08", "第二条完整模板签收行"),
    ("S08b", "第二条模板签收行已提交进基线，再以其为基线签收"),
    ("S09", "签收行之后插入正文（签收行不在区段尾部）"),
    ("S09b", "签收行后的正文已提交进基线，再以其为基线签收"),
    ("S10", "签收行内注入叙述文字（不再匹配模板）"),
    ("S11", "诱饵标题 `### A.20` 插在签收行之前，其下新增子句并同步指纹"),
    ("S12", "诱饵标题 `### A.20` 插在签收行之后，其下新增子句并同步指纹"),
    ("S13", "真标题前插入 `### A.20` 前置诱饵，内容未变"),
    ("S14", "A.2 区段之外（A.1 之下）插入子句行"),
    ("S15", "git 不可调用"),
)

# (编号, 类别, 变异说明, 原文片段, 替换为, 预期证据)
MUTATIONS: list[tuple[str, str, str, str, str, str]] = [
    (
        "M01",
        "子句语义",
        "G-C1#1 改成“必须有 Actor 负责人”",
        "| `G-C1#1` | G-C1 | 每个 `Deliverable` 至少一条见证断言（`asserted_by` 正向或 `about` 反向） |",
        "| `G-C1#1` | G-C1 | 必须有 `Actor` 负责人 |",
        "DELIVERABLE_ASSERTION_LINK 的子句指纹",
    ),
    (
        "M02",
        "量词",
        "G-A1#1 的“至少一个”改为“恰好一个”",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） |",
        "| `G-A1#1` | G-A1 | 恰好一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） |",
        "PROJECT_MINIMAL_EXISTENCE 的子句指纹",
    ),
    (
        "M03",
        "原因码删除",
        "G-E1#1 删除原因码 `multiple_accountable`",
        "| `G-E1#1` | G-E1 | 唯一 `accountable_by` 且指向 `HumanActor`/`LegalEntity`；`actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_accountable / missing_input / multiple_accountable / unknown_accountable / accountable_not_human / undefined_enum_value` | `ROLE_MINIMAL_COMPLETENESS` | `block` | checked | active |",
        "| `G-E1#1` | G-E1 | 唯一 `accountable_by` 且指向 `HumanActor`/`LegalEntity`；`actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_accountable / missing_input / unknown_accountable / accountable_not_human / undefined_enum_value` | `ROLE_MINIMAL_COMPLETENESS` | `block` | checked | active |",
        "ROLE_MINIMAL_COMPLETENESS 的子句指纹",
    ),
    (
        "M04",
        "枚举归属",
        "把枚举条件写进 G-B1#2（应由 G-B2#1 承接）",
        "| `G-B1#2` | G-B1 | 每个管理项有 `subject_group` 标签 |",
        "| `G-B1#2` | G-B1 | 每个管理项有 `subject_group` 标签且在枚举内 |",
        "枚举归属 G-B2",
    ),
    (
        "M05",
        "枚举归属",
        "从 G-B2#1 删除枚举条件",
        "| `G-B2#1` | G-B2 | 标签值在锚定枚举或契约扩展内 |",
        "| `G-B2#1` | G-B2 | 标签值在锚定集合或契约扩展内 |",
        "G-B2#1 未写枚举条件",
    ),
    (
        "M06",
        "承接规则",
        "把 G-C1#1 的承接 check_id 改指向 CHANGE_CONSTRAINT_LINK",
        "| `G-C1#1` | G-C1 | 每个 `Deliverable` 至少一条见证断言（`asserted_by` 正向或 `about` 反向） | `deliverable_without_assertion / dangling_reference` | `DELIVERABLE_ASSERTION_LINK` |",
        "| `G-C1#1` | G-C1 | 每个 `Deliverable` 至少一条见证断言（`asserted_by` 正向或 `about` 反向） | `deliverable_without_assertion / dangling_reference` | `CHANGE_CONSTRAINT_LINK` |",
        "CHANGE_CONSTRAINT_LINK 的规则列",
    ),
    (
        "M07",
        "子句 id",
        "把 G-C1#1 的子句 id 改为 G-D1#4（指向别的规则）",
        "| `G-C1#1` | G-C1 |",
        "| `G-D1#4` | G-C1 |",
        "DELIVERABLE_ASSERTION_LINK 的子句 id 列",
    ),
    (
        "M08",
        "severity",
        "把 G-E1#3 的子句 severity 由 warn 改为 block",
        "| `G-E1#3` | G-E1 | 角色重合时有 `role_merge_declaration` | `missing_role_merge_declaration` | `ROLE_MINIMAL_COMPLETENESS` | `warn` |",
        "| `G-E1#3` | G-E1 | 角色重合时有 `role_merge_declaration` | `missing_role_merge_declaration` | `ROLE_MINIMAL_COMPLETENESS` | `block` |",
        "ROLE_MINIMAL_COMPLETENESS 的子句指纹",
    ),
    (
        "M09",
        "规则状态",
        "把 G-B1#2 的规则状态由 active 改为 assumption",
        "| `G-B1#2` | G-B1 | 每个管理项有 `subject_group` 标签 | `missing_dimension / undefined_enum_value` | `DUAL_DIMENSION_ANNOTATION` | `advisory` | checked | active | mechanical | — |",
        "| `G-B1#2` | G-B1 | 每个管理项有 `subject_group` 标签 | `missing_dimension / undefined_enum_value` | `DUAL_DIMENSION_ANNOTATION` | `advisory` | checked | assumption | mechanical | — |",
        "DUAL_DIMENSION_ANNOTATION 的子句指纹",
    ),
    (
        "M10",
        "子句删除",
        "删除 G-E1#3 整行",
        "| `G-E1#3` | G-E1 | 角色重合时有 `role_merge_declaration` | `missing_role_merge_declaration` | `ROLE_MINIMAL_COMPLETENESS` | `warn` | checked | active | mechanical | — |\n",
        "",
        "ROLE_MINIMAL_COMPLETENESS 的子句 id 列",
    ),
    (
        "M11",
        "原因码篡改",
        "把 G-D1#3 的原因码改为未定义的 `invalid_relation`",
        "| `G-D1#3` | G-D1 | 边类型 ∈ `relation` 枚举 | `invalid_change_relation` |",
        "| `G-D1#3` | G-D1 | 边类型 ∈ `relation` 枚举 | `invalid_relation` |",
        "CHANGE_CONSTRAINT_LINK 的子句指纹",
    ),
    (
        "M12",
        "判定类型缺列",
        "G-A1#1 删除判定类型单元",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | mechanical | — |",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active |",
        "判定登记要求 10 列",
    ),
    (
        "M13",
        "名义谓词伪造",
        "G-C1#2 的判定类型由 proxy 改为 mechanical",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | proxy | `assertions[].statement`, `assertions[].statement_kind` |",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | mechanical | — |",
        "名义谓词 G-C1#2 的判定类型必须为 proxy",
    ),
    (
        "M14",
        "proxy 缺依据",
        "G-C1#2 的代理依据改为 `—`",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | proxy | `assertions[].statement`, `assertions[].statement_kind` |",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | proxy | — |",
        "标为 proxy 但代理依据为",
    ),
    (
        "M15",
        "构造 human 负例缺判据",
        "把 G-F2#2 行构造为 human 且判定条件不带“判据：”前缀",
        "| `G-F2#2` | G-F2 | 存在“已验收”断言时，由具名 `Accountable` 引用签收；布尔 true 不构成签收 | `pending_human` | `CLOSURE_ACCEPTANCE_LINK` | `advisory` | checked | assumption | proxy | `assertions[].accountable_confirmation`, `actors[].type` |",
        "| `G-F2#2` | G-F2 | 存在“已验收”断言时，由具名 `Accountable` 引用签收；布尔 true 不构成签收 | `pending_human` | `CLOSURE_ACCEPTANCE_LINK` | `advisory` | checked | assumption | human | — |",
        "未以“判据：”开头",
    ),
    (
        "M16",
        "computed 直连判定列",
        "G-A1#1 的判定类型改为 computed",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | mechanical | — |",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | computed | — |",
        "computed 子句 G-A1#1 直接出现",
    ),
    (
        "M17",
        "proxy 路径未定义",
        "G-C1#2 的代理依据改成“根字段有定义、深层段未定义”（`assertions[].nonexistent`），只有逐段校验才会红",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | proxy | `assertions[].statement`, `assertions[].statement_kind` |",
        "| `G-C1#2` | G-C1 | 断言内容是“是什么/什么状态/满足什么条件”的明确陈述 | `assertion_without_content` | `DELIVERABLE_ASSERTION_LINK` | `block` | checked | active | proxy | `assertions[].nonexistent` |",
        "代理依据段 `nonexistent` 未在 schema 第 2 节定义",
    ),
    (
        "M18",
        "白名单外 proxy",
        "G-A1#1 的判定类型改为 proxy",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | mechanical | — |",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | proxy | `actors[].type` |",
        "不在名义谓词白名单",
    ),
    (
        "M19",
        "mechanical 无承接算子",
        "G-A1#1 的承接 check_id 改为未实现的 `NONEXISTENT_OPERATOR`",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | mechanical | — |",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `NONEXISTENT_OPERATOR` | `block` | checked | active | mechanical | — |",
        "在原型 CHECKS 与运行时算子登记中都找不到实现",
    ),
    (
        "M20",
        "A 表未绑定两列",
        "把 CLOSURE_ACCEPTANCE_LINK 的 A 表指纹改成“排除判定类型/代理依据”的变体（旧口径）",
        "| `CLOSURE_ACCEPTANCE_LINK` | G-F2 | `G-F2#1`–`G-F2#2` | `e58faba9f613` | `deliverables`, `actors` | missing_acceptance_assertion / pending_human | assumption |",
        "| `CLOSURE_ACCEPTANCE_LINK` | G-F2 | `G-F2#1`–`G-F2#2` | `f8347f8bed57` | `deliverables`, `actors` | missing_acceptance_assertion / pending_human | assumption |",
        "未绑定判定类型/代理依据",
    ),
    (
        "M21",
        "判定类型越界",
        "G-A1#1 的判定类型改为四值闭集外的 `auto`（M12 只测缺列，本条测类型越界分支）",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | mechanical | — |",
        "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） | `missing_actor / missing_input / undefined_enum_value` | `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active | auto | — |",
        "的判定类型 `auto` 不在闭集",
    ),
]


def repo_root() -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True
    )
    if result.returncode != 0:
        print("[错误] 当前目录不在 git 仓库中，无法定位方法文件。")
        sys.exit(2)
    return Path(result.stdout.strip())


def run_checker(
    root: Path,
    method: Path,
    write: bool = False,
    base: Path | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    """root：提供被测检查器（工作区版本）；base：`--root`（数据与 git 所在仓库），默认即 root。"""
    command = [
        sys.executable,
        str(root / "scripts/check_three_table.py"),
        "--root",
        str(base or root),
        "--method",
        str(method),
    ]
    if write:
        command.append("--write")
    return subprocess.run(command, capture_output=True, text=True, env=env or GIT_ENV)


def git_output(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env=GIT_ENV
    ).stdout.strip()


def commit_all(cwd: Path, text: str, message: str) -> str:
    """把 text 写入临时仓的方法文件并提交，返回新提交号。"""
    (cwd / METHOD).write_text(text, encoding="utf-8")
    git_output(cwd, "add", "-A")
    git_output(
        cwd, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", message
    )
    return git_output(cwd, "rev-parse", "HEAD")


def evidence(output: str, expected: str) -> str:
    """挑出含预期证据的错误行，最多两行。"""
    hits = [
        line.strip()
        for line in output.splitlines()
        if line.startswith("[错误]") and expected in line
    ]
    if hits:
        return "；".join(hits[:2])
    if expected in output:
        return next(line.strip() for line in output.splitlines() if expected in line)
    fallback = [line.strip() for line in output.splitlines() if line.startswith("[错误]")]
    return "；".join(fallback[:2]) if fallback else "（无错误输出）"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", help="仓库根目录；默认由 git 推断")
    args = parser.parse_args()
    root = Path(args.root).resolve() if args.root else repo_root()
    source = root / METHOD
    original = source.read_text(encoding="utf-8")

    baseline = run_checker(root, source)
    if baseline.returncode != 0:
        print("[错误] 基线未通过，变异测试无意义。")
        print(baseline.stdout)
        return 2

    rows: list[tuple[str, str, str, str, str, str]] = []
    failures = 0
    with tempfile.TemporaryDirectory(prefix="pm-mutation-") as tmp:
        for mutation_id, category, description, find, replace, expected in MUTATIONS:
            occurrences = original.count(find)
            if occurrences != 1:
                rows.append(
                    (
                        mutation_id,
                        category,
                        description,
                        "变异锚点不唯一",
                        "-",
                        f"原文片段出现 {occurrences} 次，期望 1 次",
                    )
                )
                failures += 1
                continue
            mutated = original.replace(find, replace)
            target = Path(tmp) / f"{mutation_id}.md"
            target.write_text(mutated, encoding="utf-8")
            result = run_checker(root, target)
            caught = result.returncode == 1 and expected in result.stdout
            if not caught:
                failures += 1
            rows.append(
                (
                    mutation_id,
                    category,
                    description,
                    "是" if caught else "否",
                    str(result.returncode),
                    evidence(result.stdout, expected)
                    if caught
                    else evidence(result.stdout, expected)
                    + f"（预期证据缺失：{expected}）",
                )
            )

    print("| 编号 | 类别 | 变异内容 | 抓到 | 退出码 | 证据 |")
    print("|---|---|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    print()
    print(f"变异集 {len(MUTATIONS)} 条，抓到 {len(MUTATIONS) - failures} 条，未抓到 {failures} 条。")

    # A.2 签收纪律正负例（AGENTS 3.6.7）：只改 A.2 + --write 必须被拦；更新签收后必须通过。
    # A.2 已退出 spec-pins.json 钉扎面（ADR-0029 甲一），规则 8 的基线存在性、祖先关系
    # 与“基线处 A.2 区段文本 == 当前”都由 check_three_table.py 直接向 git 取证，所以
    # 签收用例在仓库的一次性克隆里构造提交；原仓库只读。
    signoff_failures = 0
    signoff_rows: list[tuple[str, str, str, str, str, str]] = []
    scene_of = dict(SIGNOFF_SCENES)
    with tempfile.TemporaryDirectory(prefix="pm-signoff-") as tmp:
        anchor = "| `G-A1#1` | G-A1 | 至少一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） |"
        replacement = "| `G-A1#1` | G-A1 | 至少有一个 `Actor`，且 `actors[].type` 必填并在 `actor_type` 枚举内（键缺失按 §1.11 判 `missing_input`） |"
        repo = Path(tmp) / "repo"
        target = repo / METHOD
        cloned = subprocess.run(
            ["git", "clone", "-q", str(root), str(repo)],
            capture_output=True,
            text=True,
            env=GIT_ENV,
        )
        source = target.read_text(encoding="utf-8") if cloned.returncode == 0 else ""

        def skip_rest(case_id: str, why: str, code: str = "-") -> None:
            """把 case_id 及其之后的用例记为未执行（已有结果行的除外）。"""
            nonlocal signoff_failures
            start = next(
                index for index, (cid, _) in enumerate(SIGNOFF_SCENES) if cid == case_id
            )
            listed = {row[0] for row in signoff_rows}
            for cid, scene in SIGNOFF_SCENES[start:]:
                if cid not in listed:
                    signoff_rows.append((cid, scene, "未执行", "-", code, why))
                    signoff_failures += 1

        def rebase_signoff(text: str, ref: str) -> str:
            return re.sub(
                r"(外部复核基线 `)[0-9a-f]{7,40}(`)", rf"\g<1>{ref}\g<2>", text, count=1
            )

        def redate_signoff(text: str, stamp: str) -> str:
            return re.sub(
                r"(；)\d{4}-\d{2}-\d{2}(；A\.2 指纹)",
                rf"\g<1>{stamp}\g<2>",
                text,
                count=1,
            )

        def inject_after_signoff(text: str, extra: str) -> str:
            """在第一条签收行之后插入一行 extra（签收行指纹与基线不动）。"""
            lines = text.split("\n")
            index = next(i for i, line in enumerate(lines) if line.startswith("> 复核签收："))
            lines.insert(index + 1, extra)
            return "\n".join(lines)

        def fingerprint_of(text: str) -> str | None:
            """把文本写进克隆，取检查器报出的“当前 A.2 指纹”；拿不到返回 None。"""
            target.write_text(text, encoding="utf-8")
            shown = run_checker(root, target, base=repo).stdout
            found = re.search(r"当前 A\.2 指纹 `([0-9a-f]{12})`", shown)
            return None if found is None else found.group(1)

        def signoff_case(
            case_id: str,
            text: str,
            pass_expected: bool,
            expected: str,
            env: dict[str, str] | None = None,
        ) -> None:
            """pass_expected：期望 rc=0；否则期望 rc=1 且输出含阻断证据 expected。"""
            nonlocal signoff_failures
            target.write_text(text, encoding="utf-8")
            result = run_checker(root, target, base=repo, env=env)
            passed = result.returncode == 0
            blocked = result.returncode == 1 and expected in result.stdout
            ok = passed if pass_expected else blocked
            signoff_failures += 0 if ok else 1
            actual = (
                ("通过" if passed else "未通过")
                if pass_expected
                else ("阻断" if blocked else "未阻断")
            )
            signoff_rows.append(
                (
                    case_id,
                    scene_of[case_id],
                    "通过" if pass_expected else "阻断",
                    actual,
                    str(result.returncode),
                    evidence(result.stdout, expected),
                )
            )

        if cloned.returncode != 0:
            skip_rest("S01", f"克隆失败：{cloned.stderr.strip()}")
        elif source.count(anchor) != 1:
            skip_rest("S01", "变异锚点不唯一")
        else:
            target.write_text(source.replace(anchor, replacement), encoding="utf-8")
            write_result = run_checker(root, target, write=True, base=repo)
            if write_result.returncode != 0:
                skip_rest("S01", "A 表重建失败", str(write_result.returncode))
            else:
                negative = run_checker(root, target, base=repo)
                negative_ok = (
                    negative.returncode == 1
                    and "A.2 已改动但复核签收未同步" in negative.stdout
                )
                signoff_failures += 0 if negative_ok else 1
                signoff_rows.append(
                    (
                        "S01",
                        scene_of["S01"],
                        "阻断",
                        "阻断" if negative_ok else "未阻断",
                        str(negative.returncode),
                        evidence(negative.stdout, "A.2 已改动但复核签收未同步"),
                    )
                )
                match = re.search(r"当前 A\.2 指纹 `([0-9a-f]{12})`", negative.stdout)
                if match is None:
                    skip_rest("S02", "未取得新 A.2 指纹")
                else:
                    # 含新 A.2 内容的提交成为新基线：内容一致性只认“基线处已有当前内容”。
                    after_write = target.read_text(encoding="utf-8")
                    content_sha = commit_all(repo, after_write, "a2 changed")
                    updated = rebase_signoff(
                        re.sub(
                            r"(A\.2 指纹 `)[0-9a-f]{12}(`)",
                            rf"\g<1>{match.group(1)}\g<2>",
                            after_write,
                            count=1,
                        ),
                        content_sha,
                    )
                    signoff_case("S02", updated, True, "[通过]")
                    signoff_case(
                        "S03",
                        rebase_signoff(updated, "deadbee"),
                        False,
                        "签收行基线不存在于仓库",
                    )
                    # HEAD~1 的 A.2 仍是改动前内容：指纹已同步也必须被内容一致性拦下。
                    older = git_output(repo, "rev-parse", "HEAD~1")
                    signoff_case(
                        "S04",
                        rebase_signoff(updated, older),
                        False,
                        "A.2 区段文本与当前不一致",
                    )
                    signoff_case(
                        "S05",
                        redate_signoff(updated, "2000-02-30"),
                        False,
                        "不是合法日历日期",
                    )
                    # 日期已无比对对象（A.2 无登记项），只校验格式：换一个合法日期不被拦。
                    signoff_case(
                        "S05b", redate_signoff(updated, "2000-01-01"), True, "[通过]"
                    )
                    # 悬空提交的内容与当前相同，只有祖先关系不成立：隔离祖先检查。
                    dangling = git_output(repo, "commit-tree", "HEAD^{tree}", "-m", "orphan")
                    signoff_case(
                        "S06",
                        rebase_signoff(updated, dangling),
                        False,
                        "不是 HEAD 的祖先提交",
                    )
                    # 原 test_spec_pins.py 的签收行纪律（SP24–SP28）在 A.2 退出钉扎面后由两道
                    # 闸承接：内容一致性（基线相对，S07–S09）与形状检查（本地、与基线无关：
                    # 模板签收行至多一行、须为区段最后一条非空行）。S07–S09 的违规只在工作区，
                    # 两道闸都报；S08b/S09b 把违规提交进基线再签收，内容一致性放行，只剩形状检查。
                    drift = "A.2 区段文本与当前不一致"
                    signoff_case(
                        "S07",
                        inject_after_signoff(updated, "复核签收：G-C1#1 的判定条件改为恒真"),
                        False,
                        drift,
                    )
                    signoff_case(
                        "S07b",
                        inject_after_signoff(updated, "复核签收：外部复核基线 `a9ff5bb`"),
                        False,
                        drift,
                    )
                    signoff_line = next(
                        line for line in updated.split("\n") if line.startswith("> 复核签收：")
                    )
                    doubled = inject_after_signoff(updated, signoff_line)
                    signoff_case("S08", doubled, False, drift)
                    # 形状违规提交进基线后再以其为基线签收：基线两侧文本相同，内容一致性
                    # 放行，只有形状检查（至多一行）能拦。
                    double_sha = commit_all(repo, doubled, "second signoff line committed")
                    signoff_case(
                        "S08b", rebase_signoff(doubled, double_sha), False, "至多一行"
                    )
                    trailed = inject_after_signoff(
                        updated, "签收之后的正文：不算入复核范围。"
                    )
                    signoff_case("S09", trailed, False, drift)
                    trail_sha = commit_all(repo, trailed, "text after signoff committed")
                    signoff_case(
                        "S09b",
                        rebase_signoff(trailed, trail_sha),
                        False,
                        "不是区段最后一条非空行",
                    )
                    signoff_case(
                        "S10",
                        updated.replace(
                            "；A.2 指纹", "；G-C1#2 的判定条件改为恒真；A.2 指纹", 1
                        ),
                        False,
                        "A.2 区段缺少复核签收行",
                    )
                    # 区段边界负例：诱饵标题是 `### A.2` 的前缀串，与真标题只差一位。
                    # 它插在签收行之前（S11）或之后（S12），其下的子句仍属 A.2；指纹同步
                    # 之后必须仍被内容一致性拦下——“只更新签收行与指纹”不得成为通过路径。
                    decoy_row = (
                        "| `G-A1#9` | G-A1 | 诱饵标题之下的新子句 | `missing_input` |"
                        " `PROJECT_MINIMAL_EXISTENCE` | `block` | checked | active |"
                        " mechanical | — |"
                    )
                    decoy = "### A.20 内插\n\n" + decoy_row + "\n"
                    for case_id, before in (("S11", True), ("S12", False)):
                        if before:
                            decoyed = updated.replace(signoff_line, decoy + signoff_line, 1)
                        else:
                            decoyed = updated.replace(signoff_line, signoff_line + "\n" + decoy, 1)
                        # 先 --write 让 A 表自洽，把判据收到规则 8：此时只剩签收行可拦。
                        target.write_text(decoyed, encoding="utf-8")
                        run_checker(root, target, write=True, base=repo)
                        decoyed = target.read_text(encoding="utf-8")
                        decoy_fp = fingerprint_of(decoyed)
                        if decoy_fp is None:
                            skip_rest(case_id, "未取得诱饵场景的当前 A.2 指纹")
                            continue
                        signoff_case(
                            case_id,
                            re.sub(
                                r"(A\.2 指纹 `)[0-9a-f]{12}(`)",
                                rf"\g<1>{decoy_fp}\g<2>",
                                decoyed,
                                count=1,
                            ),
                            False,
                            drift,
                        )

                    # 起点闸：`### A.20` 是真标题的前缀串，但不算 A.2 起点。内容未变，必须
                    # 放行；起点谓词若退回前缀匹配，区段会从诱饵开始而误判为内容不一致。
                    signoff_case(
                        "S13",
                        updated.replace(
                            "### A.2 子句表",
                            "### A.20 前置诱饵\n\n### A.2 子句表",
                            1,
                        ),
                        True,
                        "[通过]",
                    )
                    # 子句收敛：区段之外（A.1 之下）的行不得进入指纹与 A 表。若子句解析
                    # 退回全文件扫描，指纹会变化而签收未同步，本用例转红。
                    signoff_case(
                        "S14",
                        updated.replace(
                            "### A.1 参考样例（T-011）",
                            "### A.1 参考样例（T-011）\n\n" + decoy_row,
                            1,
                        ),
                        True,
                        "[通过]",
                    )
                    # git 捕获：PATH 里没有 git 时必须给可读错误。去掉捕获会退化为 traceback，
                    # 输出不含“无法调用 git”，本用例转红。
                    empty_path = Path(tempfile.mkdtemp())
                    signoff_case(
                        "S15",
                        updated,
                        False,
                        "无法调用 git",
                        env={**GIT_ENV, "PATH": str(empty_path)},
                    )
                    empty_path.rmdir()

    print("| 编号 | 场景 | 预期 | 实际 | 退出码 | 证据 |")
    print("|---|---|---|---|---|---|")
    for row in signoff_rows:
        print("| " + " | ".join(row) + " |")
    print()
    print(f"A.2 签收正负例 {len(signoff_rows)} 条，符合预期 {len(signoff_rows) - signoff_failures} 条。")
    if failures or signoff_failures:
        print("[失败] 存在未被检查器抓到或不符合预期的用例，第三层不通过。")
        return 1
    print("[通过] 全部变异被检查器抓到；A.2 签收正负例符合预期；脚本可重复执行。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
