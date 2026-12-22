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


def test_attribute_seats_need_domain_context_too(lookup):
    """与属性表同一条守卫: 「the PR pipeline」里的 PR 不是域, 不给它的 Req 变量占席。"""
    assert lookup.spec_seat_variables("Which env vars are required for the PR pipeline?", "PR") == []
    assert lookup.spec_seat_variables("Which variables in PR are Required?", "PR")[:2] == ["STUDYID", "DOMAIN"]


@pytest.mark.parametrize("query, expected", [
    ("Which variables in LB are Required?", True),
    ("Which DM variables are Required?", True),
    ("AE 有哪些必填变量?", True),
    ("PCドメインの変数", True),
    ("Which variables in LB and VS are Required?", True),
    ("Which variables in AE that are Required?", True),
    ("Which AE Timing variables are there?", True),
    ("Which PR pipeline variables are required?", False),           # 夹在中间的不是属性取值词
    # 只靠并列助词成立的语境: 第二个域码后面不是助词 (独立审查第四轮: 去掉「和 / 与」测试曾全绿)
    ("LB 和 VS 哪些变量必填?", True),
    ("LB 与 VS 哪些变量必填?", True),
    ("In the Vital Signs dataset, which variables are Required?", True),
    ("Which env vars are required for the PR pipeline?", False),
    ("What variables are required in the IS department, and what is my role?", False),
])
def test_domain_context(lookup, query, expected):
    assert lookup.has_domain_context(query) is expected


def test_negated_filter_gets_no_opinion(lookup):
    """「哪些不是 Req」不能靠给 Req 变量的块来回答 —— 方向正好相反。"""
    assert lookup.spec_seat_variables("Which variables in the AE domain are not required?", "AE") == []
    assert lookup.spec_seat_variables("AE 域里 Perm 以外的变量有哪些?", "AE") == []
    # 域的全名里带否定词 (… Criteria Not Met) 不算题面的否定
    ie = lookup.spec_seat_variables("Inclusion/Exclusion Criteria Not Met 数据集有哪些必填变量？", "IE")
    assert ie[:3] == ["STUDYID", "DOMAIN", "USUBJID"]


def test_several_attributes_are_combined_with_and_then_or(lookup):
    both = lookup.spec_seat_variables("Which Char variables in the LB domain are Permissible?", "LB")
    recs = {r["name"]: r for r in lookup.store.domain_variable_records("LB")}
    assert both and all(recs[v]["type"] == "Char" and recs[v]["core"] == "Perm" for v in both)
    assert "STUDYID" not in both                       # Req: 「或」的话它会排在最前
    # 没有变量同时满足时退回「或」: TA 里没有既是 Topic 又是 Exp 的变量 (复合问法各问一件事)
    either = lookup.spec_seat_variables("In the TA domain, which variable is the Topic and which variables are Expected?", "TA")
    assert either == ["ARMCD", "TABRANCH", "TATRANS"]          # Topic 的 ARMCD + Exp 的两个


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


def _base15():
    """15 席: 1 个直查席 + 第 4 章 #25 排第 2 + 13 个别的块。"""
    return ([_chunk("domains/DM/assumptions.md#1", via=True), _chunk(f"{CH04}#25")]
            + [_chunk(f"domains/X{i}/spec.md#0") for i in range(13)])


def test_only_chunks_not_safely_retrieved_are_added(lookup):
    eng = _inject_engine(lookup, dense=[f"{CH04}#25", f"{CH04}#26", f"{CH04}#27", f"{CH04}#28", f"{CH04}#29"],
                         bm25=[f"{CH04}#25", f"{CH04}#26"])
    out = eng._add_generic_var_usage(Q_DASH, _base15(), None, 15, "searched text", [0.1])
    ids = [c.chunk_id for c in out]
    assert len(ids) == 15 and ids.count(f"{CH04}#25") == 1    # 稳在前面的 #25 不重复占席
    # 补进来的 3 块排在直查席之后、cosine 尾巴之前, 且标成 via_lookup
    assert ids[:5] == ["domains/DM/assumptions.md#1", f"{CH04}#26", f"{CH04}#27", f"{CH04}#28", f"{CH04}#25"]
    assert [c.via_lookup for c in out[:5]] == [True, True, True, True, False]


def test_a_better_chapter_chunk_in_the_tail_is_not_pushed_out(lookup):
    """文件内排名最高的块如果已经在结果里、但排在会被挤掉的末尾 3 席, 它要参与竞争并上移 ——
    否则会出现「排第 1 的块被排第 2 ~ 4 的块挤掉」(独立审查 M1)。"""
    base = [_chunk(f"domains/X{i}/spec.md#0") for i in range(13)] + [_chunk(f"{CH04}#25"), _chunk("domains/Y/spec.md#0")]
    eng = _inject_engine(lookup, dense=[f"{CH04}#25", f"{CH04}#26", f"{CH04}#27", f"{CH04}#28"], bm25=[])
    out = eng._add_generic_var_usage(Q_DASH, base, None, 15, "t", [0.1])
    ids = [c.chunk_id for c in out]
    assert ids[:3] == [f"{CH04}#25", f"{CH04}#26", f"{CH04}#27"]      # #25 留下并上移, #28 没有名额
    assert f"{CH04}#28" not in ids and len(ids) == 15 and len(set(ids)) == 15


@pytest.mark.parametrize("k, expected", [(15, 3), (10, 2), (8, 1), (5, 1), (4, 0), (3, 0)])
def test_added_chunks_scale_with_the_seat_count(lookup, k, expected):
    """名额少的调用方 (联邦 both 路由给 CDISC 侧 8 席) 按比例少补, 不到 5 席不补 —— 补的块不能反客为主。"""
    cands = [f"{CH04}#{i}" for i in range(30, 38)]
    eng = _inject_engine(lookup, dense=cands, bm25=[])
    base = [_chunk(f"domains/X{i}/spec.md#0") for i in range(k)]
    out = eng._add_generic_var_usage(Q_DASH, base, None, k, "t", [0.1])
    assert len(out) == k
    assert [c.chunk_id for c in out if c.chunk_id in cands] == cands[:expected]


def test_in_file_search_uses_the_searched_text_and_one_file(lookup):
    cands = [f"{CH04}#{i}" for i in range(30, 38)]
    eng = _inject_engine(lookup, dense=cands, bm25=[])
    eng._add_generic_var_usage(Q_DASH, _base15(), None, 15, "searched text", [0.1])
    assert RAGEngine._GENERIC_VAR_USAGE_CHUNKS == 3 and RAGEngine._GENERIC_VAR_SEATS_PER_CHUNK == 5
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
    assert eng._add_generic_var_usage(Q_DASH, BASE, {"domain": "DM"}, 5, "t", [0.1]) is BASE
    scoped = {"$and": [{"domain": "DM"}, {"file_type": "chapter"}]}      # 限定了域: 第 4 章不属于任何域
    assert eng._add_generic_var_usage(Q_DASH, BASE, scoped, 5, "t", [0.1]) is BASE
    assert eng._add_generic_var_usage(Q_DASH, BASE, {"file_type": "chapter"}, 5, "t", [0.1]) is not BASE


def test_dense_only_when_hybrid_is_off(lookup):
    eng = _inject_engine(lookup, dense=[f"{CH04}#26"], has_bm25=False)
    out = eng._add_generic_var_usage(Q_DASH, BASE, None, 6, "t", [0.1])
    assert f"{CH04}#26" in [c.chunk_id for c in out] and "bm25" not in eng.seen


def test_engine_defaults_are_off_and_settings_defaults_are_on():
    """直接造引擎 (旧评测脚本、探针、测试替身) 默认不带新行为, 历史数字才可比; 生产与 run_eval 经
    settings (默认 True) 打开。"""
    assert RAGEngine.spec_seat_by_ask is False and RAGEngine.generic_var_usage_inject is False
    import inspect
    params = inspect.signature(RAGEngine.__init__).parameters
    assert params["spec_seat_by_ask"].default is False
    assert params["generic_var_usage_inject"].default is False
    assert settings.model_fields["spec_seat_by_ask_enabled"].default is True
    assert settings.model_fields["generic_var_usage_inject_enabled"].default is True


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
            "federation_enabled": False, "study_lookup_enabled": False, "dossier_enabled": False, **overrides})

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


# ───────────────────────── 真实引擎走一遍 retrieve() (独立审查 H1) ─────────────────────────
# 上面的用例都直接调内部函数、用 __new__ 拼引擎。这里用真实的 __init__ + 临时 Chroma + 假查询向量走
# retrieve(): 新功能从 retrieve / S1 循环里被拆掉、开关在 __init__ 里被写死、或文件内检索用错了文本,
# 都要在这里变红。

DIM = 8


def _unit(i: int, w: float = 1.0, j: int | None = None, wj: float = 0.0) -> list[float]:
    v = [0.0] * DIM
    v[i] = w
    if j is not None:
        v[j] = wj
    return v


@pytest.fixture(scope="module")
def real_engine_factory(tmp_path_factory):
    import chromadb

    root = tmp_path_factory.mktemp("gaps_kb")
    (root / "chapters").mkdir()
    (root / "chapters" / "ch04_general_assumptions.md").write_text("# ch04 stub\n", encoding="utf-8")
    (root / "ROUTING.md").write_text("routing stub", encoding="utf-8")
    (root / "INDEX.md").write_text("index stub", encoding="utf-8")
    chroma = tmp_path_factory.mktemp("gaps_chroma")
    col = chromadb.PersistentClient(path=str(chroma)).create_collection("gaps_t", metadata={"hnsw:space": "cosine"})
    ids, docs, metas, embs = [], [], [], []

    def add(cid, text, emb, **meta):
        ids.append(cid)
        docs.append(text)
        metas.append(meta)
        embs.append(emb)

    # 查询向量 = e0。20 个填充块离查询最近, 把下面的块都挤出全库 top15。
    for i in range(20):
        add(f"domains/AE/assumptions.md#{i}", f"filler {i}", _unit(0, 1.0, 1, 0.01 * i),
            source="domains/AE/assumptions.md", file_type="assumptions", domain="AE", section=f"item_{i}", chunk_index=i)
    # 第 4 章 3 块: 离查询远 (进不了 top15), 文件内次序 #0 > #1 > #2
    for i in range(3):
        add(f"{CH04}#{i}", f"### 4.9.{i} rule {i}", _unit(0, 0.5, 2, 0.5 + 0.1 * i),
            source=CH04, file_type="chapter", section=f"4.9.{i} Rule", chunk_index=i)
    # DM 规格块: 文件内 cosine 次序 DMDY > DMDTC > AGE > STUDYID > DOMAIN > USUBJID
    for i, var in enumerate(["DMDY", "DMDTC", "AGE", "STUDYID", "DOMAIN", "USUBJID"]):
        add(f"{SPEC}#{i}", f"### {var}", _unit(0, 0.4, 3, 0.4 + 0.1 * i),
            source=SPEC, file_type="spec", domain="DM", section=var, chunk_index=i)
    col.add(ids=ids, documents=docs, metadatas=metas, embeddings=embs)

    class _Expander:
        def expand(self, q):
            return q + " EXPANDED"

    def make(monkeypatch, **levers):
        monkeypatch.setattr(RAGEngine, "_embed_query", lambda self, text: _unit(0))
        eng = RAGEngine(chroma_dir=chroma, kb_root=root, collection_name="gaps_t", embedding_model="fake",
                        top_k=15, structured_lookup_enabled=True, domain_expander=_Expander(), **levers)
        eng.seen = []
        orig = eng._search

        def spy(text, n, where, query_embedding=None):
            eng.seen.append((text, where))
            return orig(text, n, where, query_embedding=query_embedding)

        eng._search = spy
        return eng

    return make


Q_USAGE = "How should I populate --DTC for partial dates?"


def test_retrieve_adds_chapter_chunks_only_with_the_lever_on(real_engine_factory, monkeypatch):
    on = real_engine_factory(monkeypatch, generic_var_usage_inject=True)
    got = [c.chunk_id for c in on.retrieve(Q_USAGE)]
    assert got[:3] == [f"{CH04}#0", f"{CH04}#1", f"{CH04}#2"] and len(got) == 15
    # 文件内检索收到的是扩写后的检索文本, 不是原句
    in_file = [text for text, where in on.seen if where and "source" in where]
    assert in_file == [Q_USAGE + " EXPANDED"]

    off = real_engine_factory(monkeypatch, generic_var_usage_inject=False)
    got_off = [c.chunk_id for c in off.retrieve(Q_USAGE)]
    assert not any(c.startswith(CH04) for c in got_off) and len(got_off) == 15


def test_retrieve_seats_the_asked_variables_only_with_the_lever_on(real_engine_factory, monkeypatch):
    def dm_seats(eng):
        return [c.section for c in eng.retrieve(Q_REQ) if c.via_lookup and c.source == SPEC]

    # 开: Req 变量 (库里有 STUDYID / DOMAIN / USUBJID 三块), 第 4 席由文件内 cosine 补 (DMDY)
    assert dm_seats(real_engine_factory(monkeypatch, spec_seat_by_ask=True)) == ["STUDYID", "DOMAIN", "USUBJID", "DMDY"]
    # 关: 纯文件内 cosine —— 改动前的结果
    assert dm_seats(real_engine_factory(monkeypatch, spec_seat_by_ask=False)) == ["DMDY", "DMDTC", "AGE", "STUDYID"]


def test_engine_built_without_the_levers_runs_the_legacy_path(real_engine_factory, monkeypatch):
    eng = real_engine_factory(monkeypatch)                    # 两个开关都不传
    assert eng.spec_seat_by_ask is False and eng.generic_var_usage_inject is False
    assert not any(c.chunk_id.startswith(CH04) for c in eng.retrieve(Q_USAGE))
    assert [c.section for c in eng.retrieve(Q_REQ) if c.via_lookup and c.source == SPEC][:2] == ["DMDY", "DMDTC"]


def test_each_lever_reaches_the_engine_independently(real_engine_factory, monkeypatch):
    a = real_engine_factory(monkeypatch, spec_seat_by_ask=True, generic_var_usage_inject=False)
    assert (a.spec_seat_by_ask, a.generic_var_usage_inject) == (True, False)
    b = real_engine_factory(monkeypatch, spec_seat_by_ask=False, generic_var_usage_inject=True)
    assert (b.spec_seat_by_ask, b.generic_var_usage_inject) == (False, True)


# ───────────────────────── CT 码闸按报告重建引擎 (独立审查复核 N1) ─────────────────────────

_LEVERS = {"top_k": 15, "structured_lookup": True, "hybrid": True, "rerank": False, "query_expansion": "none"}


def test_code_grounding_rebuild_honours_the_recorded_levers_both_ways():
    """run_eval 把两个开关写进报告的 retrieval_levers; 重建引擎时不读, 开着跑出来的报告就会按关着的引擎
    重建 —— 而 fidelity 只比 top5 的来源文件, 席位开关换的是同一个 spec.md 里的块, 会静默通过。"""
    from eval.prod_wirein.check_code_grounding import engine_kwargs_from_levers

    on = engine_kwargs_from_levers({**_LEVERS, "spec_seat_by_ask": True, "generic_var_usage_inject": True})
    assert on["spec_seat_by_ask"] is True and on["generic_var_usage_inject"] is True
    off = engine_kwargs_from_levers({**_LEVERS, "spec_seat_by_ask": False, "generic_var_usage_inject": False})
    assert off["spec_seat_by_ask"] is False and off["generic_var_usage_inject"] is False
    mixed = engine_kwargs_from_levers({**_LEVERS, "spec_seat_by_ask": True, "generic_var_usage_inject": False})
    assert (mixed["spec_seat_by_ask"], mixed["generic_var_usage_inject"]) == (True, False)


def test_code_grounding_rebuild_of_an_old_report_keeps_both_levers_off():
    """缺键 = 那轮跑的时候这两条通道还不存在 = OFF (与其他后加的开关同一约定)。"""
    from eval.prod_wirein.check_code_grounding import engine_kwargs_from_levers

    old = engine_kwargs_from_levers(dict(_LEVERS))
    assert old["spec_seat_by_ask"] is False and old["generic_var_usage_inject"] is False
