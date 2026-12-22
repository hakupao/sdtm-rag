"""F-2 (B' + D4) 规格席位按题面选 / F-1 通用变量用法题补第 4 章 —— server/rag.py + server/structured_lookup.py。

embedding-free: 假 collection + 假 _search / _bm25_search, 只测选块规则、席位算术、触发边界与接线。
生产接线 (lifespan) 也在这里钉: 两个开关 ON / OFF 两个方向各看引擎构造实参的取值。
"""
from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI

from server import federation as federation_mod
from server import main as main_mod
from server.config import settings
from server.meta_store import MetaStore
from server.rag import RAGEngine, RetrievedChunk
from server.structured_lookup import StructuredLookup

pytestmark = pytest.mark.skipif(
    not settings.meta_path.exists() or not (settings.kb_root / "domains").is_dir(),
    reason="需要 data/meta/meta.yaml 与 KB submodule")

CH04 = "chapters/ch04_general_assumptions.md"


@pytest.fixture(scope="module")
def lookup():
    return StructuredLookup(settings.kb_root, MetaStore(settings.meta_path))


def _chunk(cid, *, via=False, section=None, source=None):
    return RetrievedChunk(chunk_id=cid, source=source or cid.rsplit("#", 1)[0], domain=None,
                          file_type=None, section=section, similarity=0.5, text=cid, via_lookup=via)


# ───────────────────────── F-2: 席位给哪些变量 (StructuredLookup) ─────────────────────────

def test_named_variable_in_that_domain_takes_the_seat(lookup):
    q = "VISITNUM 在 SV 域和 LB 域里的 Core 分别是什么?"
    assert lookup.spec_seat_variables(q, "SV") == ["VISITNUM"]
    assert lookup.spec_seat_variables(q, "LB") == ["VISITNUM"]
    assert lookup.spec_seat_variables(q, "DM") == []          # DM 没有 VISITNUM, 也不是属性题


def test_domain_anchor_word_is_not_the_domain_variable(lookup):
    """「the DS DOMAIN」里的 DOMAIN 是英文词, 不是点名 DOMAIN 变量 —— 否则域级问法的席位
    会被 DS 的 DOMAIN 变量块占掉。"""
    assert lookup.spec_seat_variables("Which data belong in the DS DOMAIN?", "DS") == []
    assert lookup.spec_seat_variables("What is STUDYID in the DS domain?", "DS") == ["STUDYID"]


def test_attribute_value_selects_matching_variables_in_spec_order(lookup):
    got = lookup.spec_seat_variables(
        "Which variables are Required (Core = Req) in the DM domain?", "DM")
    assert got == ["STUDYID", "DOMAIN", "USUBJID", "SUBJID", "SITEID", "SEX", "COUNTRY"]


def test_attribute_selection_uses_the_domains_own_values(lookup):
    """TA 的 Topic 是 ARMCD; ETCD 在首见域 (SE) 是 Topic, 在 TA 是 Record Qualifier。"""
    assert lookup.spec_seat_variables("TA 域里哪个变量是 Topic 变量?", "TA") == ["ARMCD"]
    perm = lookup.spec_seat_variables("SC 域里哪些变量的 Core 是 Perm?", "SC")
    assert "VISITNUM" in perm and len(perm) == 16             # 首见值 Exp 会漏掉 VISITNUM


def test_no_opinion_without_named_variable_or_value(lookup):
    assert lookup.spec_seat_variables("What is the DM domain?", "DM") == []
    # 属性题但没解析出取值 (只说了「角色」): 不强行选块
    assert lookup.spec_seat_variables("FA 域里有哪些变量的角色是记录限定词？", "FA") == []


# ───────────────────────── F-2: 席位算术 (RAGEngine._spec_seat_chunks) ─────────────────────────

class _FakeCollection:
    def __init__(self, rows):
        self.rows = rows

    def get(self, where=None, include=None, **_):
        def match(actual, v):
            if isinstance(v, dict) and "$in" in v:
                return actual in v["$in"]
            return actual == (v["$eq"] if isinstance(v, dict) and "$eq" in v else v)

        conds = where.get("$and", [where]) if where else []
        sel = [r for r in self.rows if all(match(r[2].get(k), v) for c in conds for k, v in c.items())]
        return {"ids": [r[0] for r in sel], "documents": [r[1] for r in sel], "metadatas": [r[2] for r in sel]}


SPEC = "domains/DM/spec.md"
DM_ROWS = [(f"{SPEC}#{i}", f"### {v}", {"source": SPEC, "domain": "DM", "file_type": "spec", "section": v})
           for i, v in enumerate(["STUDYID", "DOMAIN", "USUBJID", "SUBJID", "DMDTC", "DMDY"])]


def _seat_engine(lookup, *, lever, cosine):
    eng = RAGEngine.__new__(RAGEngine)
    eng.kb_root = Path("/kb")
    eng.collection = _FakeCollection(DM_ROWS)
    eng._structured_lookup = lookup
    eng.spec_seat_by_ask = lever
    eng.calls = []

    def fake_file(query, rel_path, n, query_embedding=None):
        eng.calls.append(n)
        return [_chunk(c) for c in cosine[:n]]

    eng._lookup_chunks_for_file = fake_file
    return eng


Q_REQ = "Which variables are Required (Core = Req) in the DM domain?"
COSINE = [f"{SPEC}#5", f"{SPEC}#4", f"{SPEC}#0", f"{SPEC}#1"]     # 文件内 cosine: DMDY, DMDTC, STUDYID, DOMAIN


def test_seats_go_to_matching_variables_not_to_top_cosine(lookup):
    eng = _seat_engine(lookup, lever=True, cosine=COSINE)
    got = eng._spec_seat_chunks(Q_REQ, SPEC, 3)
    assert [c.section for c in got] == ["STUDYID", "DOMAIN", "USUBJID"]
    assert all(c.similarity == 1.0 for c in got)
    assert eng.calls == []                                   # 席位已满, 不再做文件内 cosine


def test_lever_off_is_plain_in_file_cosine(lookup):
    eng = _seat_engine(lookup, lever=False, cosine=COSINE)
    got = eng._spec_seat_chunks(Q_REQ, SPEC, 3)
    assert [c.chunk_id for c in got] == COSINE[:3]            # DMDY, DMDTC, STUDYID —— 改动前的结果
    assert eng.calls == [3]


def test_remaining_seats_are_filled_by_cosine_without_duplicates(lookup):
    eng = _seat_engine(lookup, lever=True, cosine=[f"{SPEC}#0", f"{SPEC}#5", f"{SPEC}#4"])
    got = eng._spec_seat_chunks("What is STUDYID in the DM domain?", SPEC, 3)
    # 点名的 STUDYID 占第 1 席; cosine 又把 STUDYID 排第 1, 不能重复占席
    assert [c.chunk_id for c in got] == [f"{SPEC}#0", f"{SPEC}#5", f"{SPEC}#4"]


def test_seat_count_never_grows(lookup):
    eng = _seat_engine(lookup, lever=True, cosine=COSINE)
    assert len(eng._spec_seat_chunks(Q_REQ, SPEC, 1)) == 1
    assert len(eng._spec_seat_chunks(Q_REQ, SPEC, 4)) == 4


def test_non_spec_files_are_untouched(lookup):
    eng = _seat_engine(lookup, lever=True, cosine=["domains/DM/assumptions.md#2"])
    got = eng._spec_seat_chunks(Q_REQ, "domains/DM/assumptions.md", 1)
    assert [c.chunk_id for c in got] == ["domains/DM/assumptions.md#2"] and eng.calls == [1]


# ───────────────────────── F-1: 触发边界 (StructuredLookup.generic_var_usage_file) ─────────────────────────

@pytest.mark.parametrize("query", [
    "How should I populate --DTC for partial dates?",                 # 用法题 (旧通道有意不触发的那条)
    "Is it acceptable to use --SEQ as the join key in RELREC?",       # 用法题, 答案在第 8 章
    "--TEST 的检查名称超过 40 个字符怎么办?",                               # 中文
    "What does the --DUR variable represent?",                        # 定义题照样触发
])
def test_usage_channel_fires_on_any_non_distribution_dash_ask(lookup, query):
    assert lookup.generic_var_usage_file(query) == CH04


@pytest.mark.parametrize("query", [
    # S1 判为分布题 (点了 CT 码) -> VARIABLE_INDEX, 这条边界保留
    "Which domains use the Completion Status codelist (C66789) for their --STAT variable?",
    "What is the difference between the AE and CE domains?",          # 没有 '--' 记号
    "How should I populate AESTDTC for partial dates?",               # 具体变量, 不是通用写法
])
def test_usage_channel_stays_silent(lookup, query):
    assert lookup.generic_var_usage_file(query) is None


def test_bare_dash_distribution_ask_is_a_known_gap(lookup):
    """只点了通用记号的分布题 ("which domains use --STAT?") S1 本来就不判为分布题 ('--STAT' 不是已知变量),
    所以本通道会触发。这是已知缺口, 不是保证: 钉在这里是为了让它哪天变了有人知道
    (理由见 generic_var_usage_file 的 docstring)。"""
    q = "Which domains use the --STAT variable?"
    assert lookup._is_distribution_intent(q, q.lower()) is False
    assert lookup.generic_var_usage_file(q) == CH04


def test_usage_channel_does_not_change_resolve_targets(lookup):
    """新通道不经 resolve(): 目标数不变, 「恰好一个目标且是域规格 -> 单域多块注入」的判定不受影响。"""
    q = "In the LB domain, how should --DTC be populated for a 24-hour urine collection?"
    assert lookup.resolve(q) == ["domains/LB/spec.md"]
    assert lookup.generic_var_usage_file(q) == CH04
    # 旧通道的边界原样: 用法题不进 resolve() 的目标
    assert CH04 not in lookup.resolve("How should I populate --DTC for partial dates?")


# ───────────────────────── F-1: 注入规则 (RAGEngine) ─────────────────────────

def _inject_engine(lookup, *, lever=True, dense=(), bm25=(), has_bm25=True):
    eng = RAGEngine.__new__(RAGEngine)
    eng.kb_root = settings.kb_root
    eng._structured_lookup = lookup
    eng.generic_var_usage_inject = lever
    eng.hybrid_fusion = "rrf"
    eng._bm25 = object() if has_bm25 else None
    eng.seen = {}

    def fake_search(text, n, where, query_embedding=None):
        eng.seen["dense"] = (text, n, where, query_embedding)
        return [_chunk(c) for c in dense]

    def fake_bm25(text, n, where):
        eng.seen["bm25"] = (text, n, where)
        return [_chunk(c) for c in bm25]

    eng._search, eng._bm25_search = fake_search, fake_bm25
    return eng


Q_DASH = "--DTC 变量只知道年月怎么写?"
BASE = [_chunk("domains/DM/assumptions.md#1", via=True), _chunk(f"{CH04}#25"), _chunk("domains/CP/spec.md#55"),
        _chunk("domains/DS/spec.md#12"), _chunk("domains/SC/spec.md#22")]


def test_only_chunks_not_already_retrieved_are_added(lookup):
    eng = _inject_engine(lookup, dense=[f"{CH04}#25", f"{CH04}#26", f"{CH04}#27"], bm25=[f"{CH04}#25", f"{CH04}#26"])
    out = eng._add_generic_var_usage(Q_DASH, BASE, None, 5, "searched text", [0.1])
    ids = [c.chunk_id for c in out]
    assert ids.count(f"{CH04}#25") == 1                       # 已取到的不重复占席
    # 补进来的排在直查席之后、cosine 尾巴之前, 且标成 via_lookup; 总数仍是 k
    assert ids == ["domains/DM/assumptions.md#1", f"{CH04}#26", f"{CH04}#27", f"{CH04}#25", "domains/CP/spec.md#55"]
    assert [c.via_lookup for c in out] == [True, True, True, False, False]


def test_at_most_three_chunks_and_in_file_search_uses_the_searched_text(lookup):
    cands = [f"{CH04}#{i}" for i in range(30, 38)]
    eng = _inject_engine(lookup, dense=cands, bm25=[])
    out = eng._add_generic_var_usage(Q_DASH, BASE, None, 15, "searched text", [0.1])
    added = [c.chunk_id for c in out if c.chunk_id in cands]
    assert added == cands[:3] and RAGEngine._GENERIC_VAR_USAGE_CHUNKS == 3
    text, n, where, emb = eng.seen["dense"]
    assert text == "searched text" and emb == [0.1] and n == RAGEngine._GENERIC_VAR_INFILE_DEPTH
    assert CH04 in where["source"]["$in"]                     # 检索范围限定在第 4 章这一个文件
    assert eng.seen["bm25"][2] == where


def test_lever_off_adds_nothing(lookup):
    eng = _inject_engine(lookup, lever=False, dense=[f"{CH04}#26"])
    assert eng._add_generic_var_usage(Q_DASH, BASE, None, 5, "t", [0.1]) is BASE
    assert eng.seen == {}                                     # 连文件内检索都不发


def test_distribution_ask_and_scoped_search_add_nothing(lookup):
    eng = _inject_engine(lookup, dense=[f"{CH04}#26"])
    dist = "Which domains use the Completion Status codelist (C66789) for their --STAT variable?"
    assert eng._add_generic_var_usage(dist, BASE, None, 5, "t", [0.1]) is BASE
    assert eng._add_generic_var_usage(Q_DASH, BASE, {"file_type": "spec"}, 5, "t", [0.1]) is BASE
    assert eng._add_generic_var_usage(Q_DASH, BASE, {"file_type": "chapter"}, 5, "t", [0.1]) is not BASE


def test_dense_only_when_hybrid_is_off(lookup):
    eng = _inject_engine(lookup, dense=[f"{CH04}#26"], has_bm25=False)
    out = eng._add_generic_var_usage(Q_DASH, BASE, None, 6, "t", [0.1])
    assert f"{CH04}#26" in [c.chunk_id for c in out] and "bm25" not in eng.seen


def test_class_level_default_is_off_for_engines_built_without_init():
    """用 __new__ 拼出来的引擎 (既有测试的替身) 必须走旧路径; 生产引擎由 __init__ 的默认参数打开。"""
    assert RAGEngine.spec_seat_by_ask is False and RAGEngine.generic_var_usage_inject is False
    import inspect
    params = inspect.signature(RAGEngine.__init__).parameters
    assert params["spec_seat_by_ask"].default is True
    assert params["generic_var_usage_inject"].default is True


def test_bm25_post_filter_understands_in_and_eq():
    m = RAGEngine._meta_matches_where
    assert m({"source": "a.md"}, {"source": {"$in": ["/kb/a.md", "a.md"]}})
    assert not m({"source": "b.md"}, {"source": {"$in": ["/kb/a.md", "a.md"]}})
    assert m({"section": "X"}, {"section": {"$eq": "X"}}) and not m({"section": "Y"}, {"section": {"$eq": "X"}})
    assert m({"domain": "DM", "file_type": "spec"}, {"$and": [{"domain": "DM"}, {"file_type": "spec"}]})


# ───────────────────────── 生产接线 (lifespan): 两个开关, 两个方向 ─────────────────────────

@pytest.fixture
def boot(monkeypatch):
    engines: list[dict] = []

    class FakeEngine:
        def __init__(self, **kwargs):
            engines.append(kwargs)
            self.collection = SimpleNamespace(count=lambda: 0)

        def _vi_section_map(self):
            return {}

    monkeypatch.setattr(main_mod, "RAGEngine", FakeEngine)
    monkeypatch.setattr(main_mod, "create_router", lambda *a, **k: None)
    monkeypatch.setattr(main_mod, "maybe_build_answerer", lambda s: None)
    monkeypatch.setattr(federation_mod, "FederatedEngine", lambda *a, **k: object())
    monkeypatch.setattr(main_mod, "SpecLoader", lambda root: SimpleNamespace(domains=[], codelists=[]))
    monkeypatch.setattr("server.meta_store.MetaStore", lambda p: SimpleNamespace())
    monkeypatch.setattr("server.graph_engine.GraphEngine",
                        lambda store: SimpleNamespace(store=SimpleNamespace(n_domains=0)))
    monkeypatch.setattr("scripts.kb_freshness.check_freshness",
                        lambda *a, **k: SimpleNamespace(fresh=True, reason=""))

    def _run(**overrides):
        app = FastAPI()
        app.state.settings = settings.model_copy(update={
            "federation_enabled": False, "study_lookup_enabled": False, **overrides})

        async def _enter():
            async with main_mod.lifespan(app):
                pass

        asyncio.run(_enter())
        return engines[0]                                    # 第一台 = CDISC 引擎

    return _run


def test_prod_engine_receives_both_levers_on_by_default(boot):
    kw = boot(spec_seat_by_ask_enabled=True, generic_var_usage_inject_enabled=True)
    assert kw["spec_seat_by_ask"] is True and kw["generic_var_usage_inject"] is True


def test_prod_engine_receives_each_lever_off_independently(boot):
    kw = boot(spec_seat_by_ask_enabled=False, generic_var_usage_inject_enabled=True)
    assert kw["spec_seat_by_ask"] is False and kw["generic_var_usage_inject"] is True


def test_prod_engine_receives_the_other_lever_off_independently(boot):
    kw = boot(spec_seat_by_ask_enabled=True, generic_var_usage_inject_enabled=False)
    assert kw["spec_seat_by_ask"] is True and kw["generic_var_usage_inject"] is False
