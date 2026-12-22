"""F-2: 结构化事实段的「本域属性」—— 分组属性表 + 点名变量用本域取值 (server/structured_answer.py)。

钉的不变量:
  * 取值来自**该域自己的记录**, 不是 MetaStore 的首见值 (Core 有 24 处、Role 有 14 处两者不同);
  * 事实段不自相矛盾: 同一道题里点名变量那一行与属性表给同一个值;
  * 属性表写明出处文件 (回答才能按文件引用到来源列表里的块);
  * 开关关 = 逐字节等于改动前; 开关在 main 与 run_eval 两处都接上, 两个方向各钉取值。
"""
from __future__ import annotations

import pytest

from eval import run_eval
from server.config import settings
from server.grounding import apply_counting_gate
from server.main import maybe_build_answerer
from server.meta_store import MetaStore
from server.structured_answer import StructuredAnswerer, build_structured_answerer
from server.structured_lookup import StructuredLookup

pytestmark = pytest.mark.skipif(
    not settings.meta_path.exists() or not (settings.kb_root / "domains").is_dir(),
    reason="需要 data/meta/meta.yaml 与 KB submodule")


@pytest.fixture(scope="module")
def store():
    return MetaStore(settings.meta_path)


@pytest.fixture(scope="module")
def on(store):
    return StructuredAnswerer(store, lookup=StructuredLookup(settings.kb_root, store))


@pytest.fixture(scope="module")
def off(store):
    return StructuredAnswerer(store)


def _lines(facts):
    return facts.text_block.split("\n")


# ── 数据层: 本域记录 vs 首见值 ──

def test_first_seen_and_own_domain_values_really_differ(store):
    """反例数据本身要成立, 否则下面的断言对「拿首见值当本域值」的错误实现没有分辨力。"""
    assert store.variable_attributes("VISITNUM")["core"] == "Exp"          # 首见域 (AG)
    assert store.variable_attributes_in_domain("VISITNUM", "PR")["core"] == "Perm"
    assert store.variable_attributes("ARMCD")["role"] == "Record Qualifier"  # 首见域 (DM)
    assert store.variable_attributes_in_domain("ARMCD", "TA")["role"] == "Topic"


def test_domain_variable_records_are_complete_and_ordered(store):
    recs = store.domain_variable_records("DM")
    assert [r["name"] for r in recs] == store.variables_in_domain("DM")
    assert len(recs) == 32
    assert store.domain_variable_records("NOPE") == []
    assert store.variable_attributes_in_domain("AESEV", "DM") is None


# ── 属性表 ──

def test_table_groups_by_asked_attribute_with_own_domain_values(on):
    facts = on.resolve("Which variables are Expected (Core = Exp) in the PR domain?")
    lines = _lines(facts)
    head = next(ln for ln in lines if ln.startswith("- Domain **PR** — variables grouped by Core"))
    assert "from domains/PR/spec.md" in head and "all 45 variables" in head
    assert "  - PR — Core = Exp (1): PRSTDTC" in lines
    perm = next(ln for ln in lines if ln.startswith("  - PR — Core = Perm "))
    assert "VISITNUM" in perm.split(": ", 1)[1].split(", ")     # 本域 Perm; 首见值 Exp 会把它放错组
    # 每个变量恰好出现在一组里, 三组加起来是全域
    grouped = [v for ln in lines if ln.startswith("  - PR — Core = ") for v in ln.split(": ", 1)[1].split(", ")]
    assert sorted(grouped) == sorted(on.store.variables_in_domain("PR"))


def test_table_covers_role_and_type_and_cjk_asks(on):
    role = on.resolve("TA 域里哪个变量是 Topic 变量?")
    assert "  - TA — Role = Topic (1): ARMCD" in _lines(role)  # 首见值会给 ETCD
    typ = on.resolve("PCドメインの変数のうち、数値型のものを一覧にしてください。")
    num = next(ln for ln in _lines(typ) if ln.startswith("  - PC — Type = Num "))
    assert "PCSEQ" in num and "from domains/PC/spec.md" in typ.text_block


def test_table_reaches_domain_by_long_name(on):
    facts = on.resolve("In the Laboratory Test Results dataset, which variables are Required?")
    assert "  - LB — Core = Req (6): STUDYID, DOMAIN, USUBJID, LBSEQ, LBTESTCD, LBTEST" in _lines(facts)


def test_four_domain_query_is_blocked_by_the_domain_cap_not_by_another_guard(on):
    """上面那条「超过 3 个域不出表」的输入要有分辨力: 去掉一个域, 同样的句子就该出表。"""
    three = on.resolve("Which variables are Required in the DM, AE and CM domains?")
    assert three is not None and three.text_block.count("variables grouped by Core") == 3


def test_table_fires_for_exactly_three_domains(on):
    """上限是 3 个域 (含): 恰好 3 个要出表, 4 个不出 (见 test_table_does_not_fire)。"""
    facts = on.resolve("Which variables are Required in the DM, AE and CM domains?")
    heads = [ln for ln in _lines(facts) if "variables grouped by Core" in ln]
    assert [h.split("**")[1] for h in heads] == ["DM", "AE", "CM"]


def test_second_domains_identical_group_survives_the_facts_merge():
    """两个域常有逐字相同的分组 (TA 与 TE 的 Identifier 都是 STUDYID, DOMAIN)。merge_facts 按整行
    去重 —— 分组行不带域名的话, 另一个 answerer 也触发时第二个域的那一行会被删掉, 而表头还写着
    「all 7 variables, each listed once」。走生产装配 (CompositeAnswerer) 才看得见。"""
    comp = maybe_build_answerer(settings)
    facts = comp.resolve("Which variables in the TA and TE domains are Identifiers, "
                         "and which domains are affected if C66742 changes?")
    lines = _lines(facts)
    assert "  - TA — Role = Identifier (2): STUDYID, DOMAIN" in lines
    assert "  - TE — Role = Identifier (2): STUDYID, DOMAIN" in lines
    # 另一个 answerer (图通道) 确实也触发了 —— 用它独有的措辞判, 结构化事实段自己也会写出 C66742
    assert "Changing codelist" in facts.text_block or "Changing C66742" in facts.text_block, facts.text_block[-400:]


@pytest.mark.parametrize("query, domain", [
    ("Which variables in LB are Required?", "LB"),                 # 介词 + 域码收尾
    ("Which DM variables are Required?", "DM"),                    # 域码紧邻变量名词
    ("AE 有哪些必填变量?", "AE"),                                    # 域码 + 中文助词
    ("AE 域里哪些变量是必须的?", "AE"),                              # 「必须的」是形容变量的用法
    ("DMドメインで必要な変数はどれですか?", "DM"),
    ("列出 DM 域所有变量的 Core", "DM"),                            # Core 收尾
    ("List all DM domain variables with their Core.", "DM"),
    ("Which variables in LB and VS are Required?", "VS"),          # 并列域码 (第二个域也要出表)
    ("What are the Required variables in AE and CM?", "CM"),
    ("Which variables in LB with Core = Req are there?", "LB"),    # with 收尾
    ("Which variables in AE that are Required?", "AE"),            # that 收尾
    ("LB 和 VS 有哪些必填变量?", "LB"),                              # 中文的并列
])
def test_normal_sdtm_phrasings_without_the_word_domain_still_fire(on, query, domain):
    """这是一个专门的 SDTM 服务, 省略「domain」是常态 (独立审查复核 N3)。"""
    facts = on.resolve(query)
    assert facts is not None and f"- Domain **{domain}** — variables grouped by Core" in facts.text_block


@pytest.mark.parametrize("query", [
    "Which env vars are required for the PR pipeline?",                  # PR 不是域
    "What variables are required in the IS department, and what is my role?",
    "What is the core purpose of the DM domain and its variables?",      # core 不是当属性名用
    "AE 域里所有变量的长度必须小于 200 吗?",                                  # 必须 = 日常的 must
])
def test_everyday_wording_does_not_fire_the_table(on, query):
    facts = on.resolve(query)
    assert facts is None or "variables grouped by" not in facts.text_block


def test_table_failure_keeps_the_legacy_facts(on, off, monkeypatch):
    """属性表是附加内容: 它炸了, 改动前就有的事实段与计数核对要留着 (router 的外层 except
    否则会把整段事实一起丢掉)。"""
    q = "List the Required variables of the SV domain."
    legacy = off.resolve(q)
    assert legacy is not None

    def boom(_query):
        raise RuntimeError("boom")

    monkeypatch.setattr(on, "_attribute_table", boom)
    got = on.resolve(q)
    assert got.text_block == legacy.text_block
    assert got.checkable_counts == legacy.checkable_counts


@pytest.mark.parametrize("query", [
    "What is the Core designation of AESEV in the AE domain?",   # 点了域专属变量 = 变量题
    "Which variables are Required?",                             # 没有认出域
    "What does Core = Exp mean in the LB domain?",               # 没有变量集合提问
    # 超过 3 个域。题面必须带域的语境词 —— 否则是语境守卫把它挡下的, 域数上限这条就没人在测
    # (变异「去掉上限」曾因此存活)。
    "Which variables are Required in the DM, AE, CM and EX domains?",
])
def test_table_does_not_fire(on, query):
    facts = on.resolve(query)
    assert facts is None or "variables grouped by" not in facts.text_block


# ── 计数闸: 子集计数不能被当成总数纠正 ──

def test_subset_count_is_not_corrected_as_a_wrong_domain_total(on, off):
    """端到端实测 (h2_08): 回答说「EX 域有 12 个 Timing 变量」, 计数闸只认得 EX 的总数 37,
    把 12 当成说错的总数, 在答案末尾追加一段「更正」。总数核对保留, 属性表支持的计数列为允许值。"""
    q = "Which variables in the EX domain have the Role Timing?"
    answer = "The EX domain has 12 variables with the Timing role: TAETORD, EPOCH, EXSTDTC."
    f_on, f_off = on.resolve(q), off.resolve(q)
    assert apply_counting_gate(answer, f_off)[1] == [
        {"subject": "EX", "kind": "variables", "expected": 37, "stated": 12}]   # 关着: 12 被判成说错的总数
    out, violations = apply_counting_gate(answer, f_on)
    assert violations == [] and out == answer
    ex = next(c for c in f_on.checkable_counts if (c.subject, c.kind) == ("EX", "variables"))
    assert ex.value == 37 and 12 in ex.also_ok and 37 not in ex.also_ok


def test_a_wrong_domain_total_is_still_corrected_when_the_table_fires(on):
    """总数核对没有被整条撤掉: 不是任何一组大小的数字照旧是违例。"""
    q = "How many variables are in the EX domain, and how many of them are Timing variables?"
    facts = on.resolve(q)
    assert "EX — Role = Timing (12)" in facts.text_block
    _out, violations = apply_counting_gate("The EX domain has 30 variables.", facts)
    assert violations == [{"subject": "EX", "kind": "variables", "expected": 37, "stated": 30}]


@pytest.mark.parametrize("query, answer", [
    ("Which variables in the LB domain are qualifiers?", "The LB domain has 38 variables with a Qualifier role."),
    ("Which variables in the AE domain are not required?", "The AE domain has 54 variables that are not Required."),
    ("Which variables in the DM domain are Required or Expected?",
     "The DM domain has 24 variables that are Required or Expected."),
])
def test_correct_sums_of_groups_are_not_corrected(on, query, answer):
    """合计也是对的数: 题面点名的几组之和 (38 个 Qualifier)、补数 (60 − 6 = 54)、Core 的两组之和 (7 + 17 = 24)。
    只放单个分组的大小, 这三句正确的回答都会被追加「更正」(独立审查复核 N2)。"""
    out, violations = apply_counting_gate(answer, on.resolve(query))
    assert violations == [] and out == answer


def test_intersection_count_is_not_corrected(on):
    """题面同时按两个属性筛 (Char 且 Permissible), 正确回答说的是交集的大小。"""
    facts = on.resolve("Which variables in the LB domain are Char and Permissible?")
    recs = on.store.domain_variable_records("LB")
    both = sum(1 for r in recs if r["type"] == "Char" and r["core"] == "Perm")
    answer = f"There are {both} variables in LB that are both Char and Permissible."
    out, violations = apply_counting_gate(answer, facts)
    assert 0 < both < len(recs) and violations == [] and out == answer


def test_attribute_role_word_between_code_and_variables_fires(on):
    facts = on.resolve("Which AE Timing variables are there?")
    assert facts is not None and "- Domain **AE** — variables grouped by Role" in facts.text_block


def test_role_sums_are_limited_to_what_the_question_named(on):
    """Role 有九组: 把所有子集和都放行, 几乎任何数字都算对, 闸就瞎了。只放题面点名的那几组之和。"""
    facts = on.resolve("Which variables in the EX domain have the Role Timing?")
    ex = next(c for c in facts.checkable_counts if (c.subject, c.kind) == ("EX", "variables"))
    assert 12 in ex.also_ok and 25 in ex.also_ok          # Timing 组与它的补数
    assert 36 in ex.also_ok                               # 没被点名的组的补数也放行 (37 − Topic 的 1)
    assert 13 not in ex.also_ok                           # Timing (12) + Topic (1): 没人问, 不放行
    _out, violations = apply_counting_gate("The EX domain has 13 variables.", facts)
    assert violations == [{"subject": "EX", "kind": "variables", "expected": 37, "stated": 13}]


def test_total_count_check_is_untouched_when_no_table_fires(on):
    facts = on.resolve("How many variables does the EX domain contain?")
    ex = next(c for c in facts.checkable_counts if (c.subject, c.kind) == ("EX", "variables"))
    assert ex.value == 37 and ex.also_ok == ()


# ── 条件 1: 事实段不自相矛盾 ──

def test_named_variable_line_uses_the_asked_domains_values(on, off):
    q = "What is the Core designation of VISITNUM in the PR domain?"
    new, old = on.resolve(q).text_block, off.resolve(q).text_block
    assert "- **VISITNUM** in domain PR — Visit Number (Role: Timing; Type: Num; Core: Perm) " \
           "[from domains/PR/spec.md]." in new
    assert "Core: Exp" not in new                       # 首见值不许再出现
    assert "Core: Exp" in old and "in domain PR" not in old   # 关着时是旧输出


def test_named_variable_line_uses_the_asked_domains_ct_codes(on, off):
    """CT 码也可以是域专属的: FOCID 只在 OE 里带 C119013, 首见域 (MB) 没有。"""
    q = "What is the codelist and role of FOCID in the OE domain?"
    assert "Controlled-terminology codes: C119013." in on.resolve(q).text_block
    assert "C119013" not in off.resolve(q).text_block


def test_named_variable_without_a_domain_keeps_legacy_line(on, off):
    q = "What is the Core designation of the VISITNUM variable in SDTM?"
    assert on.resolve(q).text_block == off.resolve(q).text_block


def test_named_variable_absent_from_the_asked_domain_keeps_legacy_line(on, off):
    q = "What is the label of AESEV in the DM domain?"      # DM 没有 AESEV
    assert on.resolve(q).text_block == off.resolve(q).text_block


# ── 开关: 关 = 旧输出 ──

# 字面量取自 main (`f93144d`) 的 server/structured_answer.py 对同一题的输出 —— 不与现在的代码
# 自己比自己 (那样改掉旧格式的文字也是全绿)。
_LEGACY = {
    "What is the Core designation of VISITNUM in the PR domain?": (
        "- **VISITNUM** — Visit Number (Role: Timing; Type: Num; Core: Exp).\n"
        "  Appears in exactly **36** SDTM domains: AG, BE, BS, CP, CV, DA, EG, FA, FT, GF, IE, IS, LB, MB, MI, MK, "
        "ML, MS, NV, OE, PC, PE, PR, QS, RE, RP, RS, SC, SR, SS, SV, TR, TU, TV, UR, VS.\n"
        "- Domain **PR** — Procedures (Class: Interventions; Structure: One record per recorded procedure per "
        "occurrence per subject). Contains exactly **45** variables."),
    "List the variables in the TA domain.": (
        "- Domain **TA** — Trial Arms (Class: Trial Design; Structure: One record per planned Element per Arm). "
        "Contains exactly **10** variables.\n"
        "  Variables: STUDYID, DOMAIN, ARMCD, ARM, TAETORD, ETCD, ELEMENT, TABRANCH, TATRANS, EPOCH."),
    "PR 域里 Core = Exp 的变量有哪些?": None,
    "Which env vars are required for the PR pipeline?": None,
}


@pytest.mark.parametrize("query", list(_LEGACY))
def test_lever_off_is_the_legacy_output(off, query):
    facts = off.resolve(query)
    assert (None if facts is None else facts.text_block) == _LEGACY[query]
    assert facts is None or all(c.also_ok == () for c in facts.checkable_counts)


# ── 接线: 两个装配点, 两个方向 ──

def _structured(answerer):
    parts = getattr(answerer, "_answerers", None) or [answerer]
    return next(a for a in parts if isinstance(a, StructuredAnswerer))


def test_factory_wires_the_lever_both_ways(store):
    assert build_structured_answerer(store, settings.kb_root, True).lookup is not None
    assert build_structured_answerer(store, settings.kb_root, False).lookup is None


def test_default_setting_is_on():
    assert settings.model_fields["domain_attribute_facts_enabled"].default is True
    assert settings.model_fields["spec_seat_by_ask_enabled"].default is True
    assert settings.model_fields["generic_var_usage_inject_enabled"].default is True


def test_prod_assembly_follows_the_setting_both_ways():
    on_ = _structured(maybe_build_answerer(settings.model_copy(update={"domain_attribute_facts_enabled": True})))
    off_ = _structured(maybe_build_answerer(settings.model_copy(update={"domain_attribute_facts_enabled": False})))
    assert on_.lookup is not None and off_.lookup is None


@pytest.fixture
def eval_run(tmp_path, monkeypatch):
    """跑 run_eval.main() (重协作者全 stub), 返回 RAGEngine 实参、answerer 与落盘的 summary。"""
    ts = tmp_path / "ts.yml"
    ts.write_text("- id: q1\n  question: hi\n  category: c\n  expected_facts: []\n  expected_sources: ['x.md']\n",
                  encoding="utf-8")
    seen: dict = {}

    class FakeEngine:
        def __init__(self, **kw):
            seen["engine_kwargs"] = kw
            self.__dict__.update(kw)
            self.collection = type("C", (), {"count": lambda self: 0})()
            self.domain_definition_seat = kw.get("domain_definition_seat", True)

    def fake_eval(*a, **k):
        seen["answerer"] = k.get("answerer")
        return []

    monkeypatch.setattr(run_eval, "RAGEngine", FakeEngine)
    monkeypatch.setattr(run_eval, "run_evaluation", fake_eval)
    monkeypatch.setattr(run_eval, "print_summary", lambda *a, **k: {"verdict": "PASS"})
    monkeypatch.setattr(run_eval, "create_router", lambda *a, **k: type("R", (), {"model_list": []})())

    def _run(extra):
        out = tmp_path / "out.json"
        run_eval.main([str(ts), "--retrieval-only", "--output", str(out), *extra])
        import json
        seen["summary"] = json.loads(out.read_text(encoding="utf-8"))["summary"]
        return seen

    return _run


def test_eval_assembly_wires_the_answer_lever_both_ways(eval_run):
    on_ = eval_run(["--structured-answer"])
    assert _structured(on_["answerer"]).lookup is not None
    assert on_["summary"]["domain_attribute_facts"] is True
    off_ = eval_run(["--structured-answer", "--no-domain-attribute-facts"])
    assert _structured(off_["answerer"]).lookup is None
    assert off_["summary"]["domain_attribute_facts"] is False


def test_eval_assembly_wires_the_retrieval_levers_both_ways(eval_run):
    on_ = eval_run(["--structured-lookup"])
    assert on_["engine_kwargs"]["spec_seat_by_ask"] is True
    assert on_["engine_kwargs"]["generic_var_usage_inject"] is True
    assert on_["summary"]["retrieval_levers"]["spec_seat_by_ask"] is True
    assert on_["summary"]["retrieval_levers"]["generic_var_usage_inject"] is True
    off_ = eval_run(["--structured-lookup", "--no-spec-seat-by-ask", "--no-generic-var-usage-inject"])
    assert off_["engine_kwargs"]["spec_seat_by_ask"] is False
    assert off_["engine_kwargs"]["generic_var_usage_inject"] is False
    assert off_["summary"]["retrieval_levers"]["spec_seat_by_ask"] is False
    assert off_["summary"]["retrieval_levers"]["generic_var_usage_inject"] is False


def test_eval_levers_are_reported_off_without_s1(eval_run):
    """两条检索开关只经 S1 起作用; S1 关着时落盘成 ON 就是贴在空处的标签。"""
    out = eval_run([])
    assert out["engine_kwargs"]["structured_lookup_enabled"] is False
    assert out["summary"]["retrieval_levers"]["spec_seat_by_ask"] is False
    assert out["summary"]["retrieval_levers"]["generic_var_usage_inject"] is False
