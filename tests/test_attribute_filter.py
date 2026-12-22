"""F-2: 「某个域里哪些变量的某属性等于某值」这种问法的识别 (server/attribute_filter.py)。

词表在看到盲出题集之前定死 (.work/13_retrieval_gaps/PREREG_stage2.md §3); 这里钉的是形状:
变量名词 + 集合提问词 + 属性词三者缺一不可, 英 / 中 / 日都认。"""
import pytest

from server.attribute_filter import is_negated, parse_attribute_ask


@pytest.mark.parametrize("query, attrs, values", [
    ("Which variables are Expected (Core = Exp) in the PR domain?", ("Core",), {("Core", "Exp")}),
    ("List the Required variables of the SV domain.", ("Core",), {("Core", "Req")}),
    ("SC 域里哪些变量的 Core 是 Perm?", ("Core",), {("Core", "Perm")}),
    ("IE 数据集有哪些必填变量？", ("Core",), {("Core", "Req")}),
    ("BEドメインで期待されている変数はどれですか？", ("Core",), {("Core", "Exp")}),
    ("DVドメインで、任意で入れればよい変数はどれですか？", ("Core",), {("Core", "Perm")}),
    ("EX 域中 Role 为 Timing 的变量有哪些?", ("Role",), {("Role", "Timing")}),
    ("HOドメインで識別子にあたる変数は何がありますか？", ("Role",), {("Role", "Identifier")}),
    ("Which variables in the VS domain have the data type Num?", ("Type",), {("Type", "Num")}),
    ("PCドメインの変数のうち、数値型のものを一覧にしてください。", ("Type",), {("Type", "Num")}),
    # 只说了属性名、没说取值: 仍是属性题 (按该属性分组), 但没有可用来选块的取值
    ("FA 域里有哪些变量的角色是记录限定词？", ("Role",), set()),
])
def test_recognises_attribute_filter_asks(query, attrs, values):
    ask = parse_attribute_ask(query)
    assert ask is not None, query
    assert ask.attrs == attrs
    assert set(ask.values) == values


def test_bare_qualifier_means_every_qualifier_role():
    ask = parse_attribute_ask("Which variables in the LB domain are qualifiers?")
    assert {v for a, v in ask.values} == {
        "Record Qualifier", "Variable Qualifier", "Result Qualifier",
        "Grouping Qualifier", "Synonym Qualifier"}
    # 点了具体子类时不再展开成全部
    one = parse_attribute_ask("Which variables in the LB domain are Result Qualifiers?")
    assert set(one.values) == {("Role", "Result Qualifier")}


@pytest.mark.parametrize("query", [
    # 「Supplemental Qualifier(s)」是 SUPP-- 机制的名字, 不是变量角色 (140 题 q06 / q74 的误触发)
    "What is SUPPQUAL and when should supplemental qualifiers be used instead of adding variables to a domain?",
    "How are Supplemental Qualifier datasets named, and what variable ties each record back?",
    "What is the DM domain?",                                   # 没有属性词
    "Which domains use the EPOCH variable?",                    # 有变量名词与提问词, 没有属性词
    "Is AESER a required field in AE?",                         # 没有变量名词
    "CM 域的 spec 里有些变量的 Core 是 Perm, 还要留一个空列吗?",        # 没有集合提问词
    "Tell me about the expected results of the experiment.",    # 普通英语里的 expected
    "The EXPOSURE dataset has numbered rows.",                  # exp / num 不能在词内命中
])
def test_stays_silent_on_other_shapes(query):
    assert parse_attribute_ask(query) is None, query


@pytest.mark.parametrize("query, expected", [
    ("SC 域里哪些变量的 Core 是 Perm?", ("Core",)),
    ("Which variables carry a Core designation in the AE domain?", ("Core",)),
    ("AE ドメインで Core が設定されている変数はどれですか？", ("Core",)),
])
def test_core_counts_as_the_attribute_name_only_when_used_as_one(query, expected):
    assert parse_attribute_ask(query).attrs == expected


@pytest.mark.parametrize("query", [
    "What is the core purpose of the DM domain and its variables?",      # core 修饰别的名词
    "AE 域里所有变量的长度必须小于 200 吗?",                                  # 必须 = must, 不是 Req
    "哪些变量有必要保留?",                                                  # 必要 + 动词, 不是「必要的变量」
])
def test_everyday_words_are_not_attribute_words(query):
    assert parse_attribute_ask(query) is None, query


@pytest.mark.parametrize("query, negated", [
    ("Which variables in the AE domain are not required?", True),
    ("AE 域里 Perm 以外的变量有哪些?", True),
    ("DMドメインで必須ではない変数はどれですか？", True),
    ("Which variables are neither Required nor Expected in AE?", True),
    ("Which variables aren’t required in the AE domain?", True),          # 弯引号
    ("AE 域里哪些变量不必填?", True),
    ("Which non-required variables does AE have?", True),
    ("非计划访视的 VISITNUM 怎么填?", False),                              # 「非」单独不算否定
    ("Which variables can have no missing values in AE?", False),          # no 单独不算
    ("Which variables in the AE domain are required?", False),
    ("AE 域里哪些变量是必需的?", False),
])
def test_negation_is_detected(query, negated):
    assert is_negated(query) is negated


def test_latin_terms_are_whole_words_only():
    """'exp' 在 EXPOSURE / expected 里、'num' 在 VISITNUM 里都不算取值词。"""
    ask = parse_attribute_ask("Which variables are listed for EXPOSURE with VISITNUM?")
    assert ask is None
