#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C1 检索通道（T-040，批次 0218；分档报告 T-245，批次 0219；降级匹配 T-252，批次 0236）。

只读两个数据源，不读取其他任何数据：
  knowledge/methods/registry-skeleton.md  方法条目（8 条）
  knowledge/anchored-entries.jsonl        本体条目（16 行）

纯标准库、确定性、无外部索引、不调用模型；精确/子串均无命中时使用确定性词面重叠（字符二元组覆盖率）降级匹配取前 3 候选（非语义模型匹配）。
检索 v2（批次 0289，ADR-0045 冻结；--c1-v2 默认关闭）：降级改用 FS1 字段 IDF 加权字符 n-gram；与 --concept-bridges 同开时恒算词面、禁跨池；关闭时行为与输出与旧版逐字节一致。
测试集三档：exact（链路可用性）/ derived（归一化健壮性，自证类）/ paraphrase（C1 主口径）。
impasse 行（status="impasse"）计入报告、不计入分母。
退出码：0 = 运行成功（召回率不作门禁）；2 = 数据错误或用法错误。
"""

import argparse
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METHODS_PATH = ROOT / "knowledge" / "methods" / "registry-skeleton.md"
ONTOLOGY_PATH = ROOT / "knowledge" / "anchored-entries.jsonl"
BRIDGES_PATH = ROOT / "knowledge" / "concept-bridges.jsonl"

KEYS = ("term", "method_name", "scenario")
KEY_FIELD = {"term": "term", "method_name": "method_name", "scenario": "when_to_use"}
TRACKS = ("exact", "derived", "paraphrase")
MAIN_TRACK = "paraphrase"
RANK_RULE_SUBSTR = "子串匹配；按 entry_id 升序"
RANK_RULE_EXACT_FIRST = "精确优先，其次子串；组内按 entry_id 升序"
FALLBACK_TOP_K = 3
RANK_RULE_FALLBACK = "无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）"
# 桥接模式（T-254，批次 0245，ADR-0042 冻结；默认关闭，--concept-bridges 开启）
EXACT_WEIGHT = 100
SUBSTR_WEIGHT = 60
BRIDGE_WEIGHT = 40
BRIDGE_TOP_K = 3
RANK_RULE_BRIDGE = ("桥接模式：精确100/子串60/桥接40 加和降序，同分按 entry_id 升序取前 3；"
                    "无命中时沿用词面重叠降级")
# 检索 v2（批次 0289，ADR-0045 冻结；--c1-v2 默认关闭，关闭时行为与输出与旧版逐字节一致）
RANK_RULE_V2_FALLBACK = ("v2 降级：FS1 字段 IDF 加权字符 n-gram（二元1.0/单字0.5，"
                         "idf=ln(1+N/df)）得分降序，同分按 entry_id 升序取前 3")
RANK_RULE_V2_BRIDGE = ("v2 桥接模式：精确100/子串60/桥接40 加和＋FS1 IDF 词面得分"
                       "（恒计算，禁跨池）降序，同分按 entry_id 升序取前 3")
# A-1 FS1 降级字段集（拼接顺序冻结）
FS1_ONTOLOGY_FIELDS = ("term", "definition", "label_zh", "relations")
FS1_METHOD_FIELDS = ("method_name", "when_to_use", "steps", "inputs", "outputs")
# A-2 权重（冻结）：二元组 1.0、单字 0.5
V2_BIGRAM_WEIGHT = 1.0
V2_UNIGRAM_WEIGHT = 0.5
# 通用虚词表（ADR-0045 全文冻结，先验构造，不取自测试集高频字、无外部语料；变更须新 ADR）
V2_STOPWORDS = (
    # 助词/语气
    "的", "了", "着", "过", "吗", "呢", "吧", "啊", "呀", "嘛", "啦", "哦", "哟", "呗",
    "么", "哇", "地", "得", "之",
    # 代词
    "我", "我们", "你", "你们", "他", "她", "它", "他们", "她们", "它们", "咱", "咱们",
    "自己", "别人", "人家", "大家", "大伙儿", "这", "那", "这个", "那个", "这些", "那些",
    "这里", "那里", "这儿", "那儿", "这么", "那么", "这样", "那样", "此", "其", "该",
    "本", "某", "各", "每",
    # 疑问
    "什么", "怎么", "怎样", "咋", "为什么", "为何", "哪个", "哪些", "哪里", "谁", "多少",
    "几", "啥", "如何", "何时", "能不能", "可不可以", "行不行", "好不好", "有没有",
    "是不是", "要不要", "该不该", "请问", "请教",
    # 系词/存在/连词
    "是", "在", "有", "和", "与", "及", "或", "并", "而", "但", "但是", "可是", "不过",
    "虽然", "因为", "所以", "如果", "要是", "即使", "只要", "只有", "除非", "无论", "不管",
    # 副词
    "就", "才", "又", "也", "还", "都", "全", "总", "总是", "一直", "已经", "曾经",
    "正在", "将", "将要", "很", "太", "挺", "蛮", "十分", "非常", "特别", "更", "最",
    "越", "稍", "略", "几乎", "差不多", "大概", "大约", "左右", "上下",
    # 助动词/意愿
    "会", "能", "能够", "可以", "可能", "应该", "必须", "得", "要", "想", "想要",
    # 介词
    "把", "被", "让", "给", "对", "对于", "关于", "从", "自", "到", "向", "往", "朝",
    "沿", "按", "按照", "根据", "通过", "经过", "以", "用", "拿",
    # 否定
    "不", "没", "没有", "别", "莫", "勿", "非", "无",
    # 量词
    "个", "只", "条", "件", "张", "份", "台", "套", "批", "家", "位", "名", "种", "类",
    "样", "些", "点", "下", "次", "回", "遍", "趟", "番", "阵", "段", "块", "片", "面",
    "根", "支", "笔", "项", "桩", "摊", "堆", "串", "排", "行", "层",
    # 数词
    "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "百", "千", "万", "亿",
    "两", "半", "数", "若干", "多", "少",
    # 口语框架
    "麻烦", "帮忙", "一下", "一点", "有点", "有些", "说白了", "到底", "究竟",
)
# 剥离顺序（冻结）：词长降序、同长按码位升序
V2_STOPWORD_ORDER = tuple(sorted(set(V2_STOPWORDS), key=lambda w: (-len(w), w)))
# 检索 v3 开发候选（批次 0305，ADR-0047 阶段一；--c1-v3 默认关闭；开发阶段候选选择器、非冻结规格）
# 公式/参数按 dev0305-predeclaration.md（仓库外封存件）与执行单 §3.1 冻结；不得新增候选或调参数。
V3_BM25_B = 0.75
V3_FIELD_WEIGHTS_ONTOLOGY = {"term": 3, "definition": 2, "label_zh": 1, "relations": 1}
V3_FIELD_WEIGHTS_METHOD = {"method_name": 3, "when_to_use": 2, "steps": 1, "inputs": 1, "outputs": 1}
V3_VARIANTS = {
    "H1A": {"q": "union", "w1": 0.5, "field": False, "len_norm": False,
            "summary": "H1 双集并集（q=剥离后∪未剥离 n-gram）"},
    "H1B": {"q": "multi_strip", "w1": 0.5, "field": False, "len_norm": False,
            "summary": "H1 仅剥离多字虚词（len≥2，单字虚词保留）"},
    "H2A": {"q": "v2", "w1": 0.5, "field": True, "len_norm": False,
            "summary": "H2 字段加权（本体 term3/definition2/label_zh1/relations1，"
                       "方法 method_name3/when_to_use2/steps1/inputs1/outputs1）"},
    "H2B": {"q": "v2", "w1": 0.5, "field": False, "len_norm": True,
            "summary": "H2 长度归一（BM25 式 b=0.75，除以 1−b+b·len_e/avg_len）"},
    "H3A": {"q": "v2", "w1": 0.25, "field": False, "len_norm": False,
            "summary": "H3 单字权重下调（w1=0.25）"},
    "H3B": {"q": "v2", "w1": 0.0, "field": False, "len_norm": False,
            "summary": "H3 仅二元组（w1=0.0，单字贡献为 0）"},
    "COMB1": {"q": "union", "w1": 0.5, "field": False, "len_norm": True,
              "summary": "H1+H2 双集并集＋长度归一（b=0.75）"},
    "COMB2": {"q": "multi_strip", "w1": 0.5, "field": False, "len_norm": True,
              "summary": "H1+H2 仅多字虚词剥离＋长度归一（b=0.75）"},
    "COMB3": {"q": "union", "w1": 0.25, "field": False, "len_norm": False,
              "summary": "H1+H3 双集并集＋单字权重 0.25"},
    "COMB4": {"q": "union", "w1": 0.5, "field": True, "len_norm": False,
              "summary": "H1+H2 双集并集＋字段加权（w_f 同 H2A）"},
}
REPORT_NOTE = ("本数值仅为 C1 召回率的实测候选值；C1 主口径 = paraphrase 档；"
               "阈值由 T-050 的 ADR 裁定，本通道不宣称 C1 达标。")


class DataError(Exception):
    pass


def normalize(text):
    """NFKC → 去首尾空白 → 连续空白折叠 → 大小写折叠（中文不受影响）。"""
    text = unicodedata.normalize("NFKC", text)
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text.casefold()


def _strip_cell_backticks(value):
    if value.startswith("`") and value.endswith("`") and value.count("`") == 2:
        return value[1:-1]
    return value


def _parse_method_section(header_id, lines):
    fields = {}
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if not re.fullmatch(r"`[a-z_]+`", cells[0]):
            continue
        fields[cells[0][1:-1]] = _strip_cell_backticks(cells[1])
    for required in ("method_id", "method_name", "when_to_use"):
        if not fields.get(required):
            raise DataError(f"方法节 {header_id} 缺少字段 {required}")
    if fields["method_id"] != header_id:
        raise DataError(f"方法节标题 {header_id} 与 method_id {fields['method_id']} 不一致")
    return {
        "entry_id": fields["method_id"],
        "fields": fields,
        "text": "\n".join(lines),
    }


def load_methods(path):
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DataError(f"无法读取方法数据源 {path}: {exc}")
    entries = []
    current_id = None
    current_lines = []
    for line in text.splitlines():
        m = re.match(r"^####\s+(M-[A-Z]+-\d+)\b", line)
        if m:
            if current_id is not None:
                entries.append(_parse_method_section(current_id, current_lines))
            current_id, current_lines = m.group(1), [line]
        elif current_id is not None:
            if line.startswith("#"):
                entries.append(_parse_method_section(current_id, current_lines))
                current_id, current_lines = None, []
            else:
                current_lines.append(line)
    if current_id is not None:
        entries.append(_parse_method_section(current_id, current_lines))
    if not entries:
        raise DataError(f"方法数据源 {path} 未解析到任何方法条目")
    return entries


def load_ontology(path):
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取本体数据源 {path}: {exc}")
    entries = []
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"本体数据源 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        term = obj.get("term")
        if not isinstance(term, str) or not term.strip():
            raise DataError(f"本体数据源 {path} 第 {lineno} 行缺少 term 字段")
        entries.append({
            "entry_id": term,
            "fields": {"term": term, "definition": obj.get("definition", ""),
                       "label_zh": obj.get("label_zh", ""),
                       "relations": obj.get("relations", {})},
            "text": raw,
        })
    if not entries:
        raise DataError(f"本体数据源 {path} 未解析到任何本体条目")
    return entries


def check_unique(entries, source):
    seen = set()
    for e in entries:
        if e["entry_id"] in seen:
            raise DataError(f"{source} 存在重复 entry_id: {e['entry_id']}")
        seen.add(e["entry_id"])


def _bigrams(text):
    """归一化后去空白/标点/符号/下划线，取相邻字符二元组集合（空→空集，单字→{s}）。"""
    s = re.sub(r"[\W_]+", "", normalize(text))
    if not s:
        return set()
    if len(s) == 1:
        return {s}
    return {s[i:i + 2] for i in range(len(s) - 1)}


def _fallback_text_bigrams(key, entry):
    """条目文本二元组集合：逐字段取二元组后求并集，避免跨字段拼接产生伪二元组。"""
    if key == "term":
        names = ("term", "definition")
    else:
        names = ("method_name", "when_to_use", "steps")
    bigrams = set()
    for name in names:
        bigrams |= _bigrams(entry["fields"].get(name, ""))
    return bigrams


def _fallback_search(key, value, entries):
    """确定性词面重叠降级：覆盖率 |Q∩T|/|Q|（同查询等价交集数降序），同分 entry_id 升序取前 3。"""
    q = _bigrams(value)
    if not q:
        return [], RANK_RULE_FALLBACK
    scored = []
    for e in entries:
        overlap = len(q & _fallback_text_bigrams(key, e))
        if overlap > 0:
            scored.append((-overlap, e["entry_id"]))
    scored.sort()
    return [eid for _, eid in scored[:FALLBACK_TOP_K]], RANK_RULE_FALLBACK


def _fs1_text(key, entry):
    """A-1 FS1：按冻结字段序以单空格拼接；relations 为 dict 时逐条「键 空格 值」
    按 key 升序再以单空格连接；缺省字段按空串。"""
    names = FS1_ONTOLOGY_FIELDS if key == "term" else FS1_METHOD_FIELDS
    parts = []
    for name in names:
        val = entry["fields"].get(name, "")
        if isinstance(val, dict):
            val = " ".join(f"{k} {val[k]}" for k in sorted(val))
        parts.append(val)
    return " ".join(parts)


def _ngrams_from_normalized(s):
    """对已归一化文本去标点/空白/符号/下划线后取单字与相邻二元组（空→空集，单字→{该字}）。"""
    s = re.sub(r"[\W_]+", "", s)
    if not s:
        return set()
    grams = set(s)
    grams |= {s[i:i + 2] for i in range(len(s) - 1)}
    return grams


def _v2_query_ngrams(value):
    """查询侧：归一化 → 按冻结虚词表（词长降序、同长码位升序）逐个 str.replace 剥离 → 取 n-gram。"""
    v = normalize(value)
    for w in V2_STOPWORD_ORDER:
        v = v.replace(w, "")
    return _ngrams_from_normalized(v)


def _v2_lexical_scores(key, value, entries):
    """A-2：FS1 IDF 加权字符 n-gram 词面得分。idf=ln(1+N/df)，N=池条目数，
    df=池内 FS1 文本含该 n-gram 的条目数（按集合计一次）；
    得分对该条目 FS1 集合含有的查询 n-gram 按字符串升序用 math.fsum 求和；score>0 入候选。"""
    grams_by_eid = {e["entry_id"]: _ngrams_from_normalized(normalize(_fs1_text(key, e)))
                    for e in entries}
    n = len(entries)
    df = {}
    for grams in grams_by_eid.values():
        for g in grams:
            df[g] = df.get(g, 0) + 1
    q = _v2_query_ngrams(value)
    scores = {}
    for e in entries:
        eid = e["entry_id"]
        hit = q & grams_by_eid[eid]
        if not hit:
            continue
        terms = [(V2_BIGRAM_WEIGHT if len(g) == 2 else V2_UNIGRAM_WEIGHT)
                 * math.log(1 + n / df[g]) for g in sorted(hit)]
        score = math.fsum(terms)
        if score > 0:
            scores[eid] = score
    return scores


def _v3_query_ngrams(value, q_mode):
    """v3 查询侧 n-gram（批次 0305）：v2＝冻结剥离；union＝剥离后∪未剥离；
    multi_strip＝仅对 len≥2 的冻结虚词项 str.replace（单字虚词保留）。"""
    if q_mode == "union":
        return _v2_query_ngrams(value) | _ngrams_from_normalized(normalize(value))
    if q_mode == "multi_strip":
        v = normalize(value)
        for w in V2_STOPWORD_ORDER:
            if len(w) >= 2:
                v = v.replace(w, "")
        return _ngrams_from_normalized(v)
    return _v2_query_ngrams(value)


def _v3_field_text(entry, name):
    """v3 字段加权用单字段文本：字典字段序列化同 _fs1_text 规则；缺省空串。"""
    val = entry["fields"].get(name, "")
    if isinstance(val, dict):
        val = " ".join(f"{k} {val[k]}" for k in sorted(val))
    return val


def _v3_lexical_scores(key, value, entries, variant):
    """v3 开发候选得分（批次 0305；仅降级路径调用）。df/idf 恒按 v2 池级 FS1；
    公式/参数按 dev0305-predeclaration.md 冻结：字段加权（H2A/COMB4）、
    长度归一（H2B/COMB1/COMB2，b=0.75）、单字权重（H3A 0.25/H3B 0.0）；score>0 入候选。"""
    spec = V3_VARIANTS[variant]
    names = FS1_ONTOLOGY_FIELDS if key == "term" else FS1_METHOD_FIELDS
    field_weights = V3_FIELD_WEIGHTS_ONTOLOGY if key == "term" else V3_FIELD_WEIGHTS_METHOD
    grams_by_eid = {e["entry_id"]: _ngrams_from_normalized(normalize(_fs1_text(key, e)))
                    for e in entries}
    n = len(entries)
    df = {}
    for grams in grams_by_eid.values():
        for g in grams:
            df[g] = df.get(g, 0) + 1
    q = _v3_query_ngrams(value, spec["q"])
    w1 = spec["w1"]

    def _weight(g):
        return V2_BIGRAM_WEIGHT if len(g) == 2 else w1

    scores = {}
    if spec["field"]:
        for e in entries:
            terms = []
            for name in names:
                grams_f = _ngrams_from_normalized(normalize(_v3_field_text(e, name)))
                hit = q & grams_f
                if hit:
                    terms.append(field_weights[name] * math.fsum(
                        _weight(g) * math.log(1 + n / df[g]) for g in sorted(hit)))
            score = math.fsum(terms)
            if score > 0:
                scores[e["entry_id"]] = score
    else:
        for e in entries:
            eid = e["entry_id"]
            hit = q & grams_by_eid[eid]
            if not hit:
                continue
            score = math.fsum(_weight(g) * math.log(1 + n / df[g]) for g in sorted(hit))
            if score > 0:
                scores[eid] = score
    if spec["len_norm"]:
        lens = {e["entry_id"]: len(re.sub(r"[\W_]+", "", normalize(_fs1_text(key, e))))
                for e in entries}
        avg_len = sum(lens.values()) / len(entries)
        scores = {eid: s / (1 - V3_BM25_B + V3_BM25_B * lens[eid] / avg_len)
                  for eid, s in scores.items()}
    return scores


def _v3_rank_rule(variant):
    spec = V3_VARIANTS[variant]
    return (f"v3 开发候选 {variant}：{spec['summary']}；FS1 IDF 字符 n-gram"
            f"（二元{V2_BIGRAM_WEIGHT}/单字{spec['w1']}，idf=ln(1+N/df)）得分降序，"
            f"同分按 entry_id 升序取前 3；读数仅开发/回归参考、不宣称达标")


def search(key, value, methods, ontology, c1_v2=False, c1_v3_variant=None):
    v = normalize(value)
    if not v:
        raise DataError(f"查询值为空（归一化后）: key={key}")
    if key == "term":
        entries = ontology
    else:
        entries = methods
    field = KEY_FIELD[key]
    exact, substr = [], []
    for e in entries:
        f = normalize(e["fields"][field])
        if f == v:
            exact.append(e["entry_id"])
        elif v in f:
            substr.append(e["entry_id"])
    if not exact and not substr:
        if c1_v3_variant is not None:
            scores = _v3_lexical_scores(key, value, entries, c1_v3_variant)
            ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
            return ranked[:FALLBACK_TOP_K], _v3_rank_rule(c1_v3_variant)
        if c1_v2:
            scores = _v2_lexical_scores(key, value, entries)
            ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
            return ranked[:FALLBACK_TOP_K], RANK_RULE_V2_FALLBACK
        return _fallback_search(key, value, entries)
    if key == "scenario":
        return sorted(exact + substr), RANK_RULE_SUBSTR
    return sorted(exact) + sorted(substr), RANK_RULE_EXACT_FIRST


def load_bridges(path):
    """加载冻结桥接表（仅桥接模式调用；默认模式不读取该文件）。"""
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取桥接表 {path}: {exc}")
    rows = []
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"桥接表 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        for field in ("surface", "entry_id", "source", "evidence"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise DataError(f"桥接表第 {lineno} 行缺少非空字段 {field}")
        rows.append(row)
    if not rows:
        raise DataError(f"桥接表 {path} 为空")
    return rows


def bridge_hit_surfaces(v, bridges):
    """最长表面匹配（ADR-0042 冻结）：取归一化查询中全部 surface 出现区间，
    按（长度降序, 起点升序, surface 升序）扫描；被更长已保留区间严格包含的区间丢弃，
    同长并列与部分重叠均保留。返回命中 surface 集合。"""
    spans = []
    for row in bridges:
        s = row["surface"]
        start = v.find(s)
        while start != -1:
            spans.append((start, start + len(s), s))
            start = v.find(s, start + 1)
    spans.sort(key=lambda x: (-(x[1] - x[0]), x[0], x[2]))
    kept = []
    for a, b, s in spans:
        if any(ka <= a and b <= kb and (kb - ka) > (b - a) for ka, kb, _ in kept):
            continue
        kept.append((a, b, s))
    return {s for _, _, s in kept}


def search_bridged(key, value, methods, ontology, bridges):
    """桥接模式检索：精确 100 / 子串 60 / 桥接 40（每条目计一次）加和，
    降序、同分按 entry_id 升序取前 3；无任何命中时沿用现有词面重叠降级。
    返回 (matched, rank_rule, trace)；trace 为命中桥接行（可解释输出）。"""
    v = normalize(value)
    if not v:
        raise DataError(f"查询值为空（归一化后）: key={key}")
    entries = ontology if key == "term" else methods
    field = KEY_FIELD[key]
    scores = {}
    for e in entries:
        f = normalize(e["fields"][field])
        if f == v:
            scores[e["entry_id"]] = EXACT_WEIGHT
        elif v in f:
            scores[e["entry_id"]] = SUBSTR_WEIGHT
    hit_surfaces = bridge_hit_surfaces(v, bridges)
    trace = []
    bridged_entries = set()
    for row in sorted(bridges, key=lambda r: (r["surface"], r["entry_id"])):
        if row["surface"] in hit_surfaces:
            trace.append({"surface": row["surface"], "entry_id": row["entry_id"],
                          "source": row["source"], "evidence": row["evidence"]})
            if row["entry_id"] not in bridged_entries:
                bridged_entries.add(row["entry_id"])
                scores[row["entry_id"]] = scores.get(row["entry_id"], 0) + BRIDGE_WEIGHT
    if not scores:
        matched, rank_rule = _fallback_search(key, value, entries)
        return matched, rank_rule, []
    ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
    return ranked[:BRIDGE_TOP_K], RANK_RULE_BRIDGE, trace


def search_bridged_v2(key, value, methods, ontology, bridges):
    """A-3 v2 桥接模式：精确 100/子串 60/桥接 40（每条目计一次）加和＋FS1 IDF 词面得分
    （恒计算，不因任一类命中而旁路降级）；禁跨池：桥接命中行 entry_id 不在查询键对应池内者
    不计分、不入候选，但 trace 仍记录全部命中行（含跨池，供审计）。
    合并排序 (-score, entry_id) 取前 3。返回 (matched, rank_rule, trace)。"""
    v = normalize(value)
    if not v:
        raise DataError(f"查询值为空（归一化后）: key={key}")
    entries = ontology if key == "term" else methods
    pool_ids = {e["entry_id"] for e in entries}
    field = KEY_FIELD[key]
    scores = _v2_lexical_scores(key, value, entries)
    for e in entries:
        f = normalize(e["fields"][field])
        if f == v:
            scores[e["entry_id"]] = scores.get(e["entry_id"], 0) + EXACT_WEIGHT
        elif v in f:
            scores[e["entry_id"]] = scores.get(e["entry_id"], 0) + SUBSTR_WEIGHT
    hit_surfaces = bridge_hit_surfaces(v, bridges)
    trace = []
    bridged_entries = set()
    for row in sorted(bridges, key=lambda r: (r["surface"], r["entry_id"])):
        if row["surface"] in hit_surfaces:
            trace.append({"surface": row["surface"], "entry_id": row["entry_id"],
                          "source": row["source"], "evidence": row["evidence"]})
            if row["entry_id"] in pool_ids and row["entry_id"] not in bridged_entries:
                bridged_entries.add(row["entry_id"])
                scores[row["entry_id"]] = scores.get(row["entry_id"], 0) + BRIDGE_WEIGHT
    ranked = sorted(scores, key=lambda eid: (-scores[eid], eid))
    return ranked[:BRIDGE_TOP_K], RANK_RULE_V2_BRIDGE, trace


def load_testset(path):
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DataError(f"无法读取测试集 {path}: {exc}")
    rows = []
    seen_ids = set()
    for lineno, raw in enumerate(raw_lines, 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DataError(f"测试集 {path} 第 {lineno} 行 JSON 解析失败: {exc}")
        if row.get("status") == "impasse":
            for field in ("query_id", "reason"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise DataError(f"测试集第 {lineno} 行 impasse 缺少非空字段 {field}")
        else:
            for field in ("query_id", "key", "value", "expected", "derivation", "track"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise DataError(f"测试集第 {lineno} 行缺少非空字段 {field}")
            if row["key"] not in KEYS:
                raise DataError(f"测试集第 {lineno} 行键名非法: {row['key']}（仅限 term/method_name/scenario）")
            if row["track"] not in TRACKS:
                raise DataError(f"测试集第 {lineno} 行 track 非法: {row['track']}（仅限 exact/derived/paraphrase）")
        if row["query_id"] in seen_ids:
            raise DataError(f"测试集 query_id 重复: {row['query_id']}")
        seen_ids.add(row["query_id"])
        rows.append(row)
    if not rows:
        raise DataError(f"测试集 {path} 为空")
    return rows


def classify_failure(row, methods_by_id, ontology_by_id):
    entry = methods_by_id.get(row["expected"]) or ontology_by_id.get(row["expected"])
    raw_field = entry["fields"].get(KEY_FIELD[row["key"]], "")
    v = normalize(row["value"])
    if row["value"] in raw_field and v not in normalize(raw_field):
        return "归一化问题"
    if v in normalize(entry["text"]) and v not in normalize(raw_field):
        return "匹配语义"
    if v not in normalize(entry["text"]):
        return "条目文本不含该表述"
    return "其他"


def build_report(rows, results, methods, ontology):
    methods_by_id = {e["entry_id"]: e for e in methods}
    ontology_by_id = {e["entry_id"]: e for e in ontology}
    known_ids = set(methods_by_id) | set(ontology_by_id)
    per_key = {k: {"total": 0, "hit": 0} for k in KEYS}
    per_track = {t: {"total": 0, "hit": 0} for t in TRACKS}
    per_entry = {eid: {"total": 0, "hit": 0} for eid in
                 [e["entry_id"] for e in methods] + [e["entry_id"] for e in ontology]}
    failures = []
    impasse = []
    total = hit = 0
    scored = [row for row in rows if row.get("status") != "impasse"]
    for row in rows:
        if row.get("status") == "impasse":
            impasse.append({"query_id": row["query_id"], "reason": row["reason"]})
    for row, res in zip(scored, results):
        if row["expected"] not in known_ids:
            raise DataError(f"测试集 {row['query_id']} 的 expected 不是已知 entry_id: {row['expected']}")
        is_hit = row["expected"] in res["matched"]
        total += 1
        hit += int(is_hit)
        per_key[row["key"]]["total"] += 1
        per_key[row["key"]]["hit"] += int(is_hit)
        per_track[row["track"]]["total"] += 1
        per_track[row["track"]]["hit"] += int(is_hit)
        per_entry[row["expected"]]["total"] += 1
        per_entry[row["expected"]]["hit"] += int(is_hit)
        if not is_hit:
            failures.append({
                "query_id": row["query_id"],
                "track": row["track"],
                "value": row["value"],
                "expected": row["expected"],
                "matched": res["matched"],
                "reason": classify_failure(row, methods_by_id, ontology_by_id),
            })
    main = per_track[MAIN_TRACK]
    return {
        "note": REPORT_NOTE,
        "main_track": MAIN_TRACK,
        "main_track_status": ("main_track_unavailable" if main["total"] == 0
                              else main["hit"] / main["total"]),
        "per_track": {
            t: {"total": v["total"], "hit": v["hit"],
                "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for t, v in per_track.items()
        },
        "impasse_count": len(impasse),
        "impasse": impasse,
        "total_queries": total,
        "hit_queries": hit,
        "recall": (hit / total) if total else None,
        "per_key": {
            k: {"total": v["total"], "hit": v["hit"],
                "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for k, v in per_key.items()
        },
        "per_entry": [
            {"entry_id": eid, "total": v["total"], "hit": v["hit"],
             "recall": (v["hit"] / v["total"]) if v["total"] else None}
            for eid, v in per_entry.items()
        ],
        "failures": failures,
    }


def format_recall(hit, total):
    return f"{hit}/{total} = {hit / total:.4f}" if total else f"{hit}/{total} = N/A"


def print_report_human(report):
    print("召回率汇总（分档）")
    print(f"  C1 主口径 = {report['main_track']}")
    print("  分档召回率:")
    for t in TRACKS:
        v = report["per_track"][t]
        label = f"    {t}: {format_recall(v['hit'], v['total'])}"
        if t == report["main_track"]:
            label += "（C1 主口径）"
        print(label)
    if report["impasse_count"]:
        print(f"  impasse: {report['impasse_count']} 条（计入报告，不计入分母）")
        for item in report["impasse"]:
            print(f"    {item['query_id']}: {item['reason']}")
    if report["main_track_status"] == "main_track_unavailable":
        print("  主口径: main_track_unavailable（paraphrase 档无有效查询）")
    print(f"  总口径（三档合计，不作 C1 结论）: "
          f"{format_recall(report['hit_queries'], report['total_queries'])}")
    print("  三分键:")
    for k in KEYS:
        v = report["per_key"][k]
        print(f"    {k}: {format_recall(v['hit'], v['total'])}")
    print("  逐条目命中表:")
    for item in report["per_entry"]:
        print(f"    {item['entry_id']}: {format_recall(item['hit'], item['total'])}")
    if report["failures"]:
        print(f"  失败清单（{len(report['failures'])} 条）:")
        for f in report["failures"]:
            print(f"    {f['query_id']} [{f['track']}] value={f['value']!r} expected={f['expected']} "
                  f"matched={f['matched']} 原因={f['reason']}")
    else:
        print("  失败清单: 无")
    print(f"  声明: {report['note']}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="retrieve_knowledge.py",
        description="C1 检索通道：按 term / method_name / scenario 三键检索方法条目与本体条目（只读、确定性、纯标准库）。",
        epilog=(
            "查询键（与 CHARTER.md C1 逐字对应）:\n"
            "  term         对本体条目（anchored-entries.jsonl）的 term 字段\n"
            "  method_name  对方法条目（registry-skeleton.md）的 method_name 字段\n"
            "  scenario     对方法条目的 when_to_use 字段（适用场景）\n"
            "\n"
            "匹配语义:\n"
            "  归一化: Unicode NFKC → 去首尾空白 → 连续空白折叠 → 大小写折叠（中文不受影响）\n"
            "  term / method_name: 先精确匹配，再子串匹配；两类都命中时精确优先排序，组内按 entry_id 升序\n"
            "  scenario: 子串匹配（查询词出现在 when_to_use 内即命中），按 entry_id 升序\n"
            "  降级匹配: 精确与子串均无命中时，按字段集（term: term/definition；method_name/scenario: method_name/when_to_use/steps）\n"
            "    的字符二元组覆盖率降序取前 3 候选，同分按 entry_id 升序；rank_rule 记为「无精确/子串命中 → 词面重叠降级（字符二元组覆盖率降序，同分按 entry_id 升序，取前 3）」\n"
            "\n"
            "输出: 每查询一行 {query_id, key, value, matched, rank_rule}；--json 供机读（JSON 行），默认人读。\n"
            "  --report 与 --json 联用时输出单个 JSON 对象 {results, report}。\n"
            "测试集三档（track 键）: exact = 链路可用性；derived = 归一化健壮性（自证类）；paraphrase = C1 主口径。\n"
            "  impasse 行（status=\"impasse\"）计入报告、不计入分母；paraphrase 全为 impasse 时输出 main_track_unavailable。\n"
            "召回率 = 命中查询数（expected ∈ matched）/ 有效查询数；总口径为三档合计，不作 C1 结论。\n"
            "召回率不作门禁，运行成功 rc=0，数据/用法错误 rc=2。\n"
            "数据源仅限 knowledge/methods/registry-skeleton.md 与 knowledge/anchored-entries.jsonl，不引外部索引、不调用模型；降级匹配为确定性字符二元组词面重叠（非语义模型匹配）。\n"
            "\n"
            "桥接模式（--concept-bridges，默认关闭；T-254，ADR-0042 冻结）:\n"
            "  开启后额外读取冻结桥接表 knowledge/concept-bridges.jsonl（中文表面 → 条目映射，含证据回指）。\n"
            "  匹配: 归一化查询含桥接 surface 即命中；最长表面匹配（被更长命中区间严格包含的短区间丢弃，同长并列保留）。\n"
            "  计分: 精确 100 / 子串 60 / 桥接 40（每条目计一次）加和降序，同分按 entry_id 升序取前 3；无命中时沿用词面重叠降级。\n"
            "  输出: 每结果附 bridges 追溯行（surface/entry_id/source/evidence）；默认模式行为与输出不变。\n"
            "\n"
            "检索 v2（--c1-v2，默认关闭；批次 0289，ADR-0045 冻结参数，无待调项）:\n"
            "  默认模式: 精确/子串语义与排序不变；仅当两者皆无命中时降级改用 FS1 字段 IDF 加权字符 n-gram 打分\n"
            "    （本体字段序 term/definition/label_zh/relations，方法字段序 method_name/when_to_use/steps/inputs/outputs；\n"
            "    二元1.0/单字0.5，idf=ln(1+N/df)，查询先按冻结虚词表剥离；math.fsum 按 n-gram 升序求和，取前 3）。\n"
            "  与 --concept-bridges 同开: 精确100/子串60/桥接40 加和＋FS1 IDF 词面得分（恒计算，禁跨池）合并排序取前 3；\n"
            "    trace 仍记录全部命中桥接行（含跨池行，供审计，不贡献得分）。\n"
            "  关闭时行为与输出与旧版逐字节一致；v2 读数仅作开发/回归参考，不作达标依据。\n"
            "\n"
            "检索 v3 开发通道（--c1-v3，默认关闭；批次 0305，ADR-0047 阶段一开发批）:\n"
            "  --c1-v3-variant NAME 为开发阶段候选选择器、非冻结规格；仅允许 10 个预声明候选：\n"
            "    H1A/H1B（H1 虚词剥离策略）、H2A/H2B（H2 字段加权/长度归一）、H3A/H3B（H3 n-gram 权重）、\n"
            "    COMB1–COMB4（上述机制组合）；公式/参数见批次 0305 预声明封存件与 ADR-0047。\n"
            "  仅降级路径生效（精确/子串均无命中时）；精确/子串语义与默认/--c1-v2 行为输出逐字节不变。\n"
            "  用法: --c1-v3 必须同时给 --c1-v3-variant；与 --c1-v2、--concept-bridges 互斥（用法错误 rc=2；\n"
            "    组合规则由冻结阶段写死，开发阶段不支持）。\n"
            "  读数仅开发/回归参考、不宣称达标；冻结形态由后继冻结批另定。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--query", action="append", default=[], metavar="KEY=VALUE",
                        help="单查询，可重复（如 --query term=Project）；query_id 自动编号 ADHOC-NNN")
    parser.add_argument("--testset", metavar="PATH", help="批量测试集（JSONL，含 expected/derivation/track；允许 impasse 行）")
    parser.add_argument("--report", action="store_true", help="输出分档召回率汇总（需与 --testset 联用；C1 主口径 = paraphrase）")
    parser.add_argument("--json", action="store_true", help="机读输出（JSON 行；与 --report 联用时为单个 JSON 对象）")
    parser.add_argument("--concept-bridges", action="store_true",
                        help="开启概念桥接模式（默认关闭；读取冻结桥接表，计分与追溯见 epilog；ADR-0042）")
    parser.add_argument("--c1-v2", action="store_true",
                        help="开启 C1 检索 v2（默认关闭；ADR-0045 冻结：FS1＋IDF 字符 n-gram 降级与桥接治理，见 epilog）")
    parser.add_argument("--c1-v3", action="store_true",
                        help="开启 C1 检索 v3 开发通道（默认关闭；批次 0305，ADR-0047 阶段一；须同时给 --c1-v3-variant，见 epilog）")
    parser.add_argument("--c1-v3-variant", metavar="NAME",
                        help="v3 开发阶段候选选择器（非冻结规格）：H1A/H1B/H2A/H2B/H3A/H3B/COMB1–COMB4；读数仅开发/回归参考、不宣称达标")
    args = parser.parse_args(argv)

    if not args.query and not args.testset:
        parser.error("需要 --query 或 --testset 之一")
    if args.report and not args.testset:
        parser.error("--report 需与 --testset 联用")
    if args.c1_v3 and not args.c1_v3_variant:
        parser.error("--c1-v3 必须同时给 --c1-v3-variant NAME（开发阶段候选选择器）")
    if args.c1_v3_variant and not args.c1_v3:
        parser.error("--c1-v3-variant 需与 --c1-v3 联用")
    if args.c1_v3 and args.c1_v2:
        parser.error("--c1-v3 与 --c1-v2 互斥，不得同开")
    if args.c1_v3 and args.concept_bridges:
        parser.error("--c1-v3 与 --concept-bridges 开发阶段不支持同开（组合规则由冻结阶段写死）")

    try:
        if args.c1_v3 and args.c1_v3_variant not in V3_VARIANTS:
            raise DataError(f"未知 --c1-v3-variant: {args.c1_v3_variant!r}"
                            f"（仅限 {'/'.join(sorted(V3_VARIANTS))}）")
        methods = load_methods(METHODS_PATH)
        ontology = load_ontology(ONTOLOGY_PATH)
        check_unique(methods, "方法数据源")
        check_unique(ontology, "本体数据源")
        bridges = load_bridges(BRIDGES_PATH) if args.concept_bridges else None

        if args.testset:
            rows = load_testset(Path(args.testset))
        else:
            rows = []
            for i, item in enumerate(args.query, 1):
                if "=" not in item:
                    raise DataError(f"--query 需要 KEY=VALUE 形态: {item!r}")
                key, value = item.split("=", 1)
                if key not in KEYS:
                    raise DataError(f"键名非法: {key!r}（仅限 term/method_name/scenario）")
                rows.append({"query_id": f"ADHOC-{i:03d}", "key": key, "value": value})

        results = []
        for row in rows:
            if row.get("status") == "impasse":
                continue
            if bridges is None:
                matched, rank_rule = search(row["key"], row["value"], methods, ontology,
                                            c1_v2=args.c1_v2,
                                            c1_v3_variant=(args.c1_v3_variant
                                                           if args.c1_v3 else None))
                res = {
                    "query_id": row["query_id"],
                    "key": row["key"],
                    "value": row["value"],
                    "matched": matched,
                    "rank_rule": rank_rule,
                }
            else:
                if args.c1_v2:
                    matched, rank_rule, trace = search_bridged_v2(
                        row["key"], row["value"], methods, ontology, bridges)
                else:
                    matched, rank_rule, trace = search_bridged(
                        row["key"], row["value"], methods, ontology, bridges)
                res = {
                    "query_id": row["query_id"],
                    "key": row["key"],
                    "value": row["value"],
                    "matched": matched,
                    "rank_rule": rank_rule,
                    "bridges": trace,
                }
            results.append(res)

        report = build_report(rows, results, methods, ontology) if args.report else None
    except DataError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2

    if args.json:
        if report is not None:
            print(json.dumps({"results": results, "report": report}, ensure_ascii=False))
        else:
            for res in results:
                print(json.dumps(res, ensure_ascii=False))
    else:
        for res in results:
            matched = ", ".join(res["matched"]) if res["matched"] else "（无命中）"
            print(f"{res['query_id']} [{res['key']}] {res['value']!r} -> {matched} | {res['rank_rule']}")
            for b in res.get("bridges", []):
                print(f"  桥接: {b['surface']} -> {b['entry_id']}（{b['source']}；{b['evidence']}）")
        if report is not None:
            print_report_human(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
