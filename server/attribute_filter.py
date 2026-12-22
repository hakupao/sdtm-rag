"""Recognise "which variables of domain X have attribute = value" asks (F-2).

A per-variable spec chunk is 50-80 tokens and differs from its siblings only in the
variable name and one or two attribute values, so neither cosine nor BM25 can rank
"all variables whose Core is Req" — the answer is a whole column, not a chunk. This
module only *recognises* that question shape; the two consumers act on it:

  * server/structured_answer.py — lists the domain's variables grouped by the asked
    attribute (from the domain's OWN records in meta.yaml);
  * server/rag.py (S1 seats)     — picks the spec chunks matching the asked value
    instead of the file's top cosine chunks.

Pattern-level and lexicon-based (English / Chinese / Japanese). The lexicon was fixed
before the blind held-out set was read (.work/13_retrieval_gaps/PREREG_stage2.md §3);
later edits are marked where they happen (review / gate-set driven, none taken from the
held-out sets).

A miss only means the legacy behaviour. A misfire states nothing false, but it is not
free: it adds a table of true facts to the prompt, and it makes S1 seat the matching
variable blocks instead of the file's top cosine rows.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


def _latin(*words: str) -> str:
    """Whole-word, case-insensitive alternation for Latin terms (letters must not
    continue on either side, so `exp` never matches inside `expected`/`EXPOSURE`)."""
    return r"(?i:(?<![A-Za-z])(?:" + "|".join(words) + r")(?![A-Za-z]))"


def _any(latin: tuple[str, ...], cjk: tuple[str, ...]) -> re.Pattern[str]:
    parts = ([_latin(*latin)] if latin else []) + [re.escape(w) for w in cjk]
    return re.compile("|".join(parts))


# attribute -> pattern naming the attribute itself (no value implied)
_ATTR_NAME: dict[str, re.Pattern[str]] = {
    # "core" alone is an everyday word ("the core purpose of the DM domain"); as an
    # attribute NAME it must be used like one: "Core = Req", "Core designation",
    # "Core 是 Perm", "Core が…" (review M5, 2026-12-22).
    # Also when it closes the phrase ("...variables with their Core.", "所有变量的 Core"),
    # which is how "list everything by Core" is asked (review re-check N3).
    "Core": re.compile(
        r"(?i:(?<![A-Za-z])core(?![A-Za-z]))\s*"
        r"(?:=|:|：|(?i:designations?|status|values?|attributes?|columns?)(?![A-Za-z])"
        r"|是|为|值|属性|列|が|は|の|[?？.。!！]|$)"
        r"|(?:(?i:(?<![A-Za-z])(?:their|its|by|each|per))\s+|[的の]\s*)(?i:core(?![A-Za-z]))"
    ),
    "Role": _any(("role",), ("角色", "役割", "ロール")),
    "Type": _any((r"data\s+type", "datatype"), ("数据类型", "データ型")),
}

# (attribute, value as stored in meta.yaml, pattern). Order is the output order.
_QUAL = ("Record Qualifier", "Variable Qualifier", "Result Qualifier",
         "Grouping Qualifier", "Synonym Qualifier")
_VALUE: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    # 必须 / 必要 are the everyday "must / necessary" ("所有变量的长度必须小于 200 吗", review
    # M5), so they count only in the adjectival form that describes a variable: 必须的,
    # 必要的, 必要な (review re-check N3). The pre-registered lexicon had them bare.
    ("Core", "Req", _any(("req", "required", "mandatory"),
                         ("必需", "必填", "必須", "必须的", "必要的", "必要な"))),
    ("Core", "Exp", _any(("exp", "expected"), ("期望", "预期", "期待"))),
    ("Core", "Perm", _any(("perm", "permissible", "optional"),
                          ("可选", "许可", "任意", "許容", "省略可"))),
    ("Role", "Identifier", _any(("identifiers?",), ("标识符", "标识变量", "識別子", "識別変数"))),
    ("Role", "Topic", _any(("topic",), ("主题", "トピック"))),
    ("Role", "Timing", _any(("timing",), ("时间变量", "时间类", "时序", "タイミング", "時間変数"))),
    ("Role", "Record Qualifier", _any((r"record\s+qualifiers?",), ("记录限定符",))),
    ("Role", "Variable Qualifier", _any((r"variable\s+qualifiers?",), ("变量限定符",))),
    ("Role", "Result Qualifier", _any((r"result\s+qualifiers?",), ("结果限定符",))),
    ("Role", "Grouping Qualifier", _any((r"grouping\s+qualifiers?",), ("分组限定符",))),
    ("Role", "Synonym Qualifier", _any((r"synonym\s+qualifiers?",), ("同义词限定符",))),
    ("Type", "Num", _any(("num", "numeric"), ("数值", "数値", "数字型"))),
    ("Type", "Char", _any(("char", "character"), ("字符", "文字型", "文字列"))),
)
# A bare "qualifier" (no sub-type) means every Qualifier role. "Supplemental Qualifier(s)"
# is the SDTM name of the SUPP-- mechanism, not a variable role, so it is excluded
# (added 2026-12-22 after the 140-question set showed two such misfires, q06 / q74 —
# a post-hoc change to the pre-registered lexicon, driven by the gate set, not by the
# held-out sets).
_BARE_QUALIFIER = re.compile(
    r"(?i:(?<![A-Za-z])(?<!supplemental )qualifiers?(?![A-Za-z]))"
    r"|(?<!补充)限定符|(?<!補足)修飾子"
)

_VARIABLE_NOUN = _any(("variables?", "vars?"), ("变量", "変数"))
_SET_CUE = _any(
    ("which", "what", "list", "all", "every", "enumerate", r"how\s+many"),
    ("哪些", "哪个", "哪几个", "有哪些", "列出", "列举", "所有", "全部", "多少", "几个",
     "どの", "どれ", "何", "一覧", "すべて", "全て", "挙げ", "列挙", "教えて"),
)

# A negated filter ("which variables are NOT required", "Perm 以外") cannot be answered
# by seating the variables that DO carry the named value — the caller gives no opinion.
_NEGATION = _any(
    ("not", "neither", "nor", r"non-?\w+", r"(?:is|are|do|does)n['’]t", "except",
     r"other\s+than", "excluding", "without"),
    ("不是", "不属于", "不必", "不需要", "非必", "以外", "除了", "除外",
     "ではない", "でない", "じゃない", "を除"),
)


def is_negated(query: str) -> bool:
    return _NEGATION.search(query) is not None


ATTRIBUTES = ("Core", "Role", "Type")
META_KEY = {"Core": "core", "Role": "role", "Type": "type"}


@dataclass(frozen=True)
class AttributeAsk:
    attrs: tuple[str, ...]                 # asked attributes, in ATTRIBUTES order
    values: tuple[tuple[str, str], ...]    # (attribute, value) pairs named in the query


def parse_attribute_ask(query: str) -> AttributeAsk | None:
    """The attribute(s) a variable-set question filters on, or None when the query is
    not such a question. Requires a variable noun AND a set-question cue AND at least
    one attribute name / value word; the caller adds the domain and the
    "no domain-specific variable named" conditions (they need the meta layer)."""
    if not (_VARIABLE_NOUN.search(query) and _SET_CUE.search(query)):
        return None
    values = [(attr, val) for attr, val, rx in _VALUE if rx.search(query)]
    if _BARE_QUALIFIER.search(query) and not any(v in _QUAL for _a, v in values):
        values += [("Role", q) for q in _QUAL]
    attrs = {attr for attr, _v in values} | {a for a, rx in _ATTR_NAME.items() if rx.search(query)}
    if not attrs:
        return None
    return AttributeAsk(tuple(a for a in ATTRIBUTES if a in attrs), tuple(values))
