# 引用登记表（REFERENCE_LEDGER）

**批次**：0197（2026-12-12）建立。

1. 本表是 `ROADMAP.md` 出口 2（M7「治理收口与 v0.9.0」出口条件第 2 条）的凭证，逐条给出落点与负责人。
2. 数据来源：`python3 scripts/check_anchors.py` 的 `I-PLANNED` 与 `I-EXTERNAL` 行；本表按该输出逐条人工登记，不得省略、不得合并同类项。
3. 重生成方式：重跑该命令，逐条比对；新增或消失的条目须同批更新本表与 `CHANGELOG.md`。
4. 本表**不接检查器、不新增门禁**，仅供人工评审（与 `adr/README.md` 评审清单同一处置）。
5. `I-EXTERNAL` 项是宿主技能入口，不在本仓，其存在不构成悬空。
6. 排序：按「引用处」升序（文件名字典序，同行按行号数值升序）。

| 编号 | 引用对象 | 引用处 | 类型 | 落点 | 负责人 | 状态 |
|---|---|---|---|---|---|---|
| R-001 | scripts/check_state.py | AGENTS.md:132 | I-PLANNED | AGENTS.md#3.5.2 | 人类责任方 | planned |
| R-002 | scripts/check_state.py | CHANGELOG.md:647 | I-PLANNED | CHANGELOG.md#批次 0186 | 人类责任方 | planned |
| R-003 | AGENTS.md | CHANGELOG.md:647 | I-PLANNED | CHANGELOG.md#批次 0186 | 人类责任方 | planned |
| R-004 | scripts/README.md | CHANGELOG.md:647 | I-PLANNED | CHANGELOG.md#批次 0186 | 人类责任方 | planned |
| R-005 | adr/0029-pin-shrink-and-release-path.md | CHANGELOG.md:647 | I-PLANNED | CHANGELOG.md#批次 0186 | 人类责任方 | planned |
| R-006 | SKILL.md | GLOSSARY.md:207 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-007 | SKILL.md | ROADMAP.md:198 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-008 | CHANGELOG.md | STATE.md:5 | I-PLANNED | STATE.md#状态台账 | 人类责任方 | planned |
| R-009 | TODO.md | STATE.md:5 | I-PLANNED | STATE.md#状态台账 | 人类责任方 | planned |
| R-010 | ROADMAP.md | STATE.md:5 | I-PLANNED | STATE.md#状态台账 | 人类责任方 | planned |
| R-011 | 2026-11-21/review-a2/A2-review.md | TODO.md:49 | I-PLANNED | TODO.md:T-184 | 人类责任方 | planned |
| R-012 | 2026-11-22/review-b16/b2-checker-input-schema.md | TODO.md:49 | I-PLANNED | TODO.md:T-184 | 人类责任方 | planned |
| R-013 | scripts/predicate_dsl.py | TODO.md:51 | I-PLANNED | TODO.md:T-186 | 人类责任方 | planned |
| R-014 | scripts/predicate_lint.py | TODO.md:51 | I-PLANNED | TODO.md:T-186 | 人类责任方 | planned |
| R-015 | 2026-11-22/review-b12/0135-07-config-codes-value-path.md | TODO.md:57 | I-PLANNED | TODO.md:T-192 | 执行方 | planned |
| R-016 | rogue.md | TODO.md:58 | I-PLANNED | TODO.md:T-193 | 执行方 | planned |
| R-017 | 2026-11-22/review-b12/0135-09-pm-check-four-excepts.md | TODO.md:58 | I-PLANNED | TODO.md:T-193 | 执行方 | planned |
| R-018 | 2026-11-22/review-b12/0134-03-migration.md | TODO.md:59 | I-PLANNED | TODO.md:T-194 | 复核方 | planned |
| R-019 | 0135-08-pm-config-skip.md | TODO.md:61 | I-PLANNED | TODO.md:T-196 | 复核方 | planned |
| R-020 | 0135-12-test-pm-runtime.md | TODO.md:62 | I-PLANNED | TODO.md:T-197 | 复核方 | planned |
| R-021 | 2026-11-22/review-b16/b2-checker-input-schema.md | TODO.md:63 | I-PLANNED | TODO.md:T-198 | 执行方 | planned |
| R-022 | 0135-09-pm-check-four-excepts.md | TODO.md:65 | I-PLANNED | TODO.md:T-200 | 复核方 | planned |
| R-023 | run_arm.py | TODO.md:76 | I-PLANNED | TODO.md:T-211 | 人类责任方 | planned |
| R-024 | runs/repeats/rep1-consistency.json | TODO.md:76 | I-PLANNED | TODO.md:T-211 | 人类责任方 | planned |
| R-025 | 2026-11-22/review-b27/check-state-t207.md | TODO.md:82 | I-PLANNED | TODO.md:T-217 | 复核方 | planned |
| R-026 | test-state-ts01-06.md | TODO.md:82 | I-PLANNED | TODO.md:T-217 | 复核方 | planned |
| R-027 | pre-commit-test-state-line.md | TODO.md:82 | I-PLANNED | TODO.md:T-217 | 复核方 | planned |
| R-028 | check-checker-pins-py-exclude.md | TODO.md:83 | I-PLANNED | TODO.md:T-218 | 复核方 | planned |
| R-029 | test-checker-pins-cp25.md | TODO.md:83 | I-PLANNED | TODO.md:T-218 | 复核方 | planned |
| R-030 | ledger-invariant-registration.md | TODO.md:83 | I-PLANNED | TODO.md:T-218 | 复核方 | planned |
| R-031 | agents-3-5-3-no-exception.md | TODO.md:83 | I-PLANNED | TODO.md:T-218 | 复核方 | planned |
| R-032 | 2026-11-22/evaluations/t132-withdrawal-assessment.md | TODO.md:92 | I-PLANNED | TODO.md:T-132 | 人类责任方 | planned |
| R-033 | verify-g019/REPORT.md | TODO.md:96 | I-PLANNED | TODO.md:T-141 | 执行方 | planned |
| R-034 | verify-g019/REPORT.md | TODO.md:97 | I-PLANNED | TODO.md:T-142 | 人类责任方 | planned |
| R-035 | spec/methods/skill-card.md | TODO.md:159 | I-PLANNED | TODO.md:T-060 | 人类责任方 | planned |
| R-036 | spec/methods/human-checklist.md | TODO.md:160 | I-PLANNED | TODO.md:T-061 | 人类责任方 | planned |
| R-037 | spec/methods/pact-rules.md | TODO.md:161 | I-PLANNED | TODO.md:T-062 | 人类责任方 | planned |
| R-038 | spec/methods/neuro-symbolic.md | TODO.md:162 | I-PLANNED | TODO.md:T-063 | 人类责任方 | planned |
| R-039 | SKILL.md | TODO.md:178 | I-EXTERNAL | 宿主技能入口（不在本仓） | 执行方 | external |
| R-040 | 2026-11-23/review-b40/REPORT_8837f2.md | TODO.md:187 | I-PLANNED | TODO.md:T-153 | 人类责任方 | planned |
| R-041 | 2026-11-15/pm-governance-review/batch5/REVIEW-RECORD.md | TODO.md:200 | I-PLANNED | TODO.md:T-166 | 复核方 | planned |
| R-042 | 2026-11-22/review-b16/b3-pm-schema.md | TODO.md:201 | I-PLANNED | TODO.md:T-167 | 复核方 | planned |
| R-043 | review-pins/pre-commit.md | TODO.md:202 | I-PLANNED | TODO.md:T-168 | 复核方 | planned |
| R-044 | review-pins/clause-registry.md | TODO.md:202 | I-PLANNED | TODO.md:T-168 | 复核方 | planned |
| R-045 | 2026-11-16/pm-governance-review/d6f/REVIEW-RECORD.md | TODO.md:204 | I-PLANNED | TODO.md:T-170 | 复核方 | planned |
| R-046 | results/phase1-synthetic/run.json | TODO.md:206 | I-PLANNED | TODO.md:T-172 | 复核方 | planned |
| R-047 | .lock.json | TODO.md:212 | I-PLANNED | TODO.md:T-178 | 复核方 | planned |
| R-048 | run.json | TODO.md:217 | I-PLANNED | TODO.md:T-183 | 复核方 | planned |
| R-049 | run.json | TODO.md:217 | I-PLANNED | TODO.md:T-183 | 复核方 | planned |
| R-050 | SUMMARY.md | TODO.md:217 | I-PLANNED | TODO.md:T-183 | 复核方 | planned |
| R-051 | 2026-11-22/review-b30/REPORT_c93a442.md | TODO.md:218 | I-PLANNED | TODO.md:T-220 | 复核方 | planned |
| R-052 | 2026-11-24/review-r43/REPORT_0a9e92.md | TODO.md:226 | I-PLANNED | TODO.md:T-228 | 执行方 | planned |
| R-053 | 2026-11-24/review-t228/REPORT_694a47.md | TODO.md:226 | I-PLANNED | TODO.md:T-228 | 执行方 | planned |
| R-054 | SKILL.md | adr/0001-separate-grammar-from-governance.md:32 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-055 | spec/methods/deterministic-checker.md | adr/0002-compilation-meta-vs-methods.md:11 | I-PLANNED | adr/0002-compilation-meta-vs-methods.md#ADR-0002 | 人类责任方 | planned |
| R-056 | SKILL.md | adr/0007-anchor-discipline.md:71 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-057 | STATE.md | adr/0011-schedule-layer-and-plan.md:47 | I-PLANNED | adr/0011-schedule-layer-and-plan.md#决定 | 人类责任方 | planned |
| R-058 | SKILL.md | contracts/resolver.md:7 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-059 | SKILL.md | contracts/resolver.md:50 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-060 | check_state.py | scripts/README.md:126 | I-PLANNED | scripts/README.md#运行方式 | 人类责任方 | planned |
| R-061 | STATE.md | scripts/README.md:126 | I-PLANNED | scripts/README.md#运行方式 | 人类责任方 | planned |
| R-062 | manifest.json | scripts/README.md:126 | I-PLANNED | scripts/README.md#运行方式 | 人类责任方 | planned |
| R-063 | spec/methods/deterministic-checker.md | spec/COMPILATION_METHODS.md:28 | I-PLANNED | spec/COMPILATION_METHODS.md#CM-DET-CHECKER | 人类责任方 | planned |
| R-064 | spec/COMPILATION_META.md | spec/COMPILATION_METHODS.md:28 | I-PLANNED | spec/COMPILATION_METHODS.md#CM-DET-CHECKER | 人类责任方 | planned |
| R-065 | spec/methods/skill-card.md | spec/COMPILATION_METHODS.md:44 | I-PLANNED | spec/methods/skill-card.md（§0–§10，批次 0217） | 人类责任方 | 已落盘（批次 0217；原 I-PLANNED 引用随批次 0216 的 spec 字段改写消失，本批按第 3 条更新） |
| R-066 | spec/methods/human-checklist.md | spec/COMPILATION_METHODS.md:60 | I-PLANNED | spec/methods/human-checklist.md（§0–§10，批次 0217） | 人类责任方 | 已落盘（批次 0217；原 I-PLANNED 引用随批次 0216 的 spec 字段改写消失，本批按第 3 条更新） |
| R-067 | spec/methods/pact-rules.md | spec/COMPILATION_METHODS.md:76 | I-PLANNED | spec/COMPILATION_METHODS.md#CM-PACT | 人类责任方 | planned |
| R-068 | spec/methods/neuro-symbolic.md | spec/COMPILATION_METHODS.md:92 | I-PLANNED | spec/COMPILATION_METHODS.md#CM-NEURO-SYMB | 人类责任方 | planned |
| R-069 | runtime/task-catalog.yaml | spec/D6_REBASELINE_PROPOSAL.md:282 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#4.2 | 人类责任方 | planned |
| R-070 | runtime/glossary.jsonl | spec/D6_REBASELINE_PROPOSAL.md:286 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#4.2 | 人类责任方 | planned |
| R-071 | scripts/pm_check.py | spec/D6_REBASELINE_PROPOSAL.md:288 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#4.2 | 人类责任方 | planned |
| R-072 | scripts/approval_router.py | spec/D6_REBASELINE_PROPOSAL.md:289 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#4.2 | 人类责任方 | planned |
| R-073 | runtime/task-catalog.yaml | spec/D6_REBASELINE_PROPOSAL.md:442 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#5 | 人类责任方 | planned |
| R-074 | config.lock.json | spec/D6_REBASELINE_PROPOSAL.md:699 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#9.3 | 人类责任方 | planned |
| R-075 | config.schema.json | spec/D6_REBASELINE_PROPOSAL.md:702 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#9.3 | 人类责任方 | planned |
| R-076 | config.lock.json | spec/D6_REBASELINE_PROPOSAL.md:704 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#9.3 | 人类责任方 | planned |
| R-077 | config.json | spec/D6_REBASELINE_PROPOSAL.md:740 | I-PLANNED | spec/D6_REBASELINE_PROPOSAL.md#9.5 | 人类责任方 | planned |
| R-078 | STATE.md | spec/GOVERNANCE_RESTRUCTURE.md:46 | I-PLANNED | spec/GOVERNANCE_RESTRUCTURE.md#1.2 | 人类责任方 | planned |
| R-079 | STATE.md | spec/GOVERNANCE_RESTRUCTURE.md:58 | I-PLANNED | spec/GOVERNANCE_RESTRUCTURE.md#1.3 | 人类责任方 | planned |
| R-080 | ROADMAP.md | spec/GOVERNANCE_RESTRUCTURE.md:199 | I-PLANNED | spec/GOVERNANCE_RESTRUCTURE.md#3.4 | 人类责任方 | planned |
| R-081 | SKILL.md | spec/INTERFACE_CONTRACT_SPEC.md:93 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-082 | SKILL.md | spec/INTERFACE_CONTRACT_SPEC.md:163 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-083 | SKILL.md | spec/INTERFACE_CONTRACT_SPEC.md:165 | I-EXTERNAL | 宿主技能入口（不在本仓） | 人类责任方 | external |
| R-084 | scripts/predicate_dsl.py | spec/PREDICATION_DESIGN.md:248 | I-PLANNED | spec/PREDICATION_DESIGN.md#8 | 人类责任方 | planned |
| R-085 | scripts/predicate_dsl.py | spec/PREDICATION_PLAN.md:147 | I-PLANNED | spec/PREDICATION_PLAN.md#4.1 | 人类责任方 | planned |
| R-086 | scripts/predicate_lint.py | spec/PREDICATION_PLAN.md:148 | I-PLANNED | spec/PREDICATION_PLAN.md#4.1 | 人类责任方 | planned |
| R-087 | scripts/render_paraphrase.py | spec/PREDICATION_PLAN.md:174 | I-PLANNED | spec/PREDICATION_PLAN.md#5 | 人类责任方 | planned |
| R-088 | scripts/predicate_dsl.py | spec/PREDICATION_PLAN.md:205 | I-PLANNED | spec/PREDICATION_PLAN.md#7 | 人类责任方 | planned |
| R-089 | scripts/predicate_lint.py | spec/PREDICATION_PLAN.md:205 | I-PLANNED | spec/PREDICATION_PLAN.md#7 | 人类责任方 | planned |
| R-090 | spec/ACCESS_ZONES.md | spec/RAW_MATERIAL_ADMISSION.md:58 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#3.2 | 人类责任方 | planned |
| R-091 | knowledge/anchored-entries.jsonl | spec/RAW_MATERIAL_ADMISSION.md:87 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-092 | contracts/schema/knowledge-entry.schema.json | spec/RAW_MATERIAL_ADMISSION.md:87 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-093 | spec/pilot/pilot-entries.json | spec/RAW_MATERIAL_ADMISSION.md:88 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-094 | contracts/schema/knowledge-entry.schema.json | spec/RAW_MATERIAL_ADMISSION.md:88 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-095 | spec/pilot/pilot-conflicts.jsonl | spec/RAW_MATERIAL_ADMISSION.md:89 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-096 | contracts/schema/pilot-conflict.schema.json | spec/RAW_MATERIAL_ADMISSION.md:89 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#4.2 | 人类责任方 | planned |
| R-097 | spec/ACCESS_ZONES.md | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-098 | contracts/schema/knowledge-entry.schema.json | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-099 | contracts/schema/pilot-conflict.schema.json | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-100 | check_no_raw_material.py | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-101 | scripts/README.md | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-102 | check_state.py | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-103 | checker-pins.json | spec/RAW_MATERIAL_ADMISSION.md:227 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#10.1 | 人类责任方 | planned |
| R-104 | spec/ACCESS_ZONES.md | spec/RAW_MATERIAL_ADMISSION.md:272 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#13.1 | 人类责任方 | planned |
| R-105 | knowledge/anchored-entries.jsonl | spec/RAW_MATERIAL_ADMISSION.md:341 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#附录 A：现有 131 个跟踪文件判定表 | 人类责任方 | planned |
| R-106 | contracts/schema/knowledge-entry.schema.json | spec/RAW_MATERIAL_ADMISSION.md:341 | I-PLANNED | spec/RAW_MATERIAL_ADMISSION.md#附录 A：现有 131 个跟踪文件判定表 | 人类责任方 | planned |
