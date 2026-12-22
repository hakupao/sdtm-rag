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
    assert "  - Core = Exp (1): PRSTDTC" in lines
    perm = next(ln for ln in lines if ln.startswith("  - Core = Perm "))
    assert "VISITNUM" in perm.split(": ", 1)[1].split(", ")     # 本域 Perm; 首见值 Exp 会把它放错组
    # 每个变量恰好出现在一组里, 三组加起来是全域
    grouped = [v for ln in lines if ln.startswith("  - Core = ") for v in ln.split(": ", 1)[1].split(", ")]
    assert sorted(grouped) == sorted(on.store.variables_in_domain("PR"))


def test_table_covers_role_and_type_and_cjk_asks(on):
    role = on.resolve("TA 域里哪个变量是 Topic 变量?")
    assert "  - Role = Topic (1): ARMCD" in _lines(role)       # 首见值会给 ETCD
    typ = on.resolve("PCドメインの変数のうち、数値型のものを一覧にしてください。")
    num = next(ln for ln in _lines(typ) if ln.startswith("  - Type = Num "))
    assert "PCSEQ" in num and "from domains/PC/spec.md" in typ.text_block


def test_table_reaches_domain_by_long_name(on):
    facts = on.resolve("In the Laboratory Test Results dataset, which variables are Required?")
    assert "  - Core = Req (6): STUDYID, DOMAIN, USUBJID, LBSEQ, LBTESTCD, LBTEST" in _lines(facts)


@pytest.mark.parametrize("query", [
    "What is the Core designation of AESEV in the AE domain?",   # 点了域专属变量 = 变量题
    "Which variables are Required?",                             # 没有认出域
    "What does Core = Exp mean in the LB domain?",               # 没有变量集合提问
    "Which variables are Required in DM, AE, CM and EX?",        # 超过 3 个域
])
def test_table_does_not_fire(on, query):
    facts = on.resolve(query)
    assert facts is None or "variables grouped by" not in facts.text_block


# ── 计数闸: 子集计数不能被当成总数纠正 ──

def test_subset_count_is_not_corrected_as_a_wrong_domain_total(on, off):
    """端到端实测 (h2_08): 回答说「EX 域有 12 个 Timing 变量」, 计数闸只认得 EX 的总数 37,
    把 12 当成说错的总数, 在答案末尾追加一段「更正」。属性表覆盖的域撤掉这条总数核对。"""
    from server.grounding import apply_counting_gate
    q = "Which variables in the EX domain have the Role Timing?"
    answer = "The EX domain has 12 variables with the Timing role: TAETORD, EPOCH, EXSTDTC."
    f_on, f_off = on.resolve(q), off.resolve(q)
    assert ("EX", "variables") in {(c.subject, c.kind) for c in f_off.checkable_counts}     # 旧行为确有这条核对
    assert ("EX", "variables") not in {(c.subject, c.kind) for c in f_on.checkable_counts}
    assert apply_counting_gate(answer, f_off)[1] != []       # 关着: 误判为违例
    out, violations = apply_counting_gate(answer, f_on)
    assert violations == [] and out == answer


def test_total_count_check_stays_when_no_table_fires(on):
    facts = on.resolve("How many variables does the EX domain contain?")
    assert ("EX", "variables", 37) in {(c.subject, c.kind, c.value) for c in facts.checkable_counts}


# ── 条件 1: 事实段不自相矛盾 ──

def test_named_variable_line_uses_the_asked_domains_values(on, off):
    q = "What is the Core designation of VISITNUM in the PR domain?"
    new, old = on.resolve(q).text_block, off.resolve(q).text_block
    assert "- **VISITNUM** in domain PR — Visit Number (Role: Timing; Type: Num; Core: Perm) " \
           "[from domains/PR/spec.md]." in new
    assert "Core: Exp" not in new                       # 首见值不许再出现
    assert "Core: Exp" in old and "in domain PR" not in old   # 关着时是旧输出


def test_named_variable_without_a_domain_keeps_legacy_line(on, off):
    q = "What is the Core designation of the VISITNUM variable in SDTM?"
    assert on.resolve(q).text_block == off.resolve(q).text_block


def test_named_variable_absent_from_the_asked_domain_keeps_legacy_line(on, off):
    q = "What is the label of AESEV in the DM domain?"      # DM 没有 AESEV
    assert on.resolve(q).text_block == off.resolve(q).text_block


# ── 开关: 关 = 旧输出 ──

@pytest.mark.parametrize("query", [
    "Which variables are Expected (Core = Exp) in the PR domain?",
    "SC 域里哪些变量的 Core 是 Perm?",
    "List the variables in the TA domain.",
    "How many domains use EPOCH?",
])
def test_lever_off_is_the_legacy_output(store, off, query):
    legacy = StructuredAnswerer(store)                 # 不传 lookup = 改动前的构造方式
    a, b = off.resolve(query), legacy.resolve(query)
    assert (a is None) == (b is None)
    assert a is None or a.text_block == b.text_block
    assert a is None or "variables grouped by" not in a.text_block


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
