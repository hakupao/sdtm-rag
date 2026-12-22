"""产品代码的同进程成对比较: 同一台引擎、同一个查询向量, 逐题先把新开关全关 (= 改动前的路径) 再全开。
跨进程波动来自 Chroma HNSW (进程内稳定), 所以这里的差异只来自开关本身。判据函数用 eval.run_eval.check_source_recall。
报: recall 升降、top5_sources 变化、全 15 块 chunk_id 差异 (D6), 并按开关归因 (单开一个开关各跑一遍)。
study 模式只印题号与计数 (红线)。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/paired_levers.py cdisc|study <out.json>
"""
import json
import sys
from pathlib import Path

from eval.run_eval import check_source_recall, load_test_set
from server.config import settings as s
from server.rag import RAGEngine

mode, out_path = sys.argv[1], sys.argv[2]
_memo, _orig = {}, RAGEngine._embed_query
RAGEngine._embed_query = lambda self, t: _memo.get(t) or _memo.setdefault(t, _orig(self, t))

if mode == "cdisc":
    from eval.heldout_gaps.check import build_engine
    rag = build_engine()
    qs = load_test_set("eval/test_set_v3.yml")
else:
    from server.domain_expand import build_expander
    from server.study_lookup import StudyLookup
    rag = RAGEngine(chroma_dir=s.chroma_dir, kb_root=Path("data/study/st01/cards"), collection_name="study_st01",
                    embedding_model=s.embedding_model, top_k=15, structured_lookup_enabled=False,
                    domain_definition_seat=s.domain_definition_seat_enabled, domain_expander=build_expander(s),
                    study_lookup=StudyLookup.from_paths(s.study_catalog_path, s.study_aliases_path),
                    hybrid_enabled=True, hybrid_fusion=s.hybrid_fusion, hybrid_alpha=s.hybrid_alpha,
                    hybrid_pool=s.hybrid_pool, bm25_query_stopwords=s.bm25_query_stopwords_enabled)
    qs = load_test_set("data/study/st01/eval/test_set_study_v2.yml")
if mode == "cdisc":
    assert rag.spec_seat_by_ask is True and rag.generic_var_usage_inject is True, "引擎没有收到 settings 里默认开的开关"
else:
    # study 引擎在生产里不传这两个开关 (没有 S1, 它们在上面是空操作); 这里照样把属性拨开再比, 证明确实是空操作
    assert rag.spec_seat_by_ask is False and rag._structured_lookup is None
ARMS = {"both": (True, True), "spec_seat_only": (True, False), "generic_var_only": (False, True)}


def run(q, seat, dash):
    rag.spec_seat_by_ask, rag.generic_var_usage_inject = seat, dash
    ch = rag.retrieve(q["question"], top_k=15)
    rec, _, _ = check_source_recall([c.source for c in ch], q.get("expected_sources", []),
                                    any_of=q.get("expected_sources_any"), retrieved_sections=[c.section for c in ch])
    return ch, round(rec, 4)


rep = {a: {"recall_down": [], "recall_up": [], "top5_src_changed": [], "top15_changed": [], "detail": {}} for a in ARMS}
n = 0
for q in qs:
    if q.get("out_of_scope"):
        continue
    n += 1
    b, br = run(q, False, False)
    b2, _ = run(q, False, False)
    assert [c.chunk_id for c in b] == [c.chunk_id for c in b2], f"{q['id']}: 同进程两次基线不一致"
    for arm, (seat, dash) in ARMS.items():
        c, cr = run(q, seat, dash)
        r = rep[arm]
        bi, ci = [x.chunk_id for x in b], [x.chunk_id for x in c]
        if cr < br: r["recall_down"].append(q["id"])
        if cr > br: r["recall_up"].append(q["id"])
        if [x.source for x in b[:5]] != [x.source for x in c[:5]]: r["top5_src_changed"].append(q["id"])
        if bi != ci:
            r["top15_changed"].append(q["id"])
            d = {"recall": [br, cr], "n_out": len(set(bi) - set(ci)), "n_in": len(set(ci) - set(bi)),
                 "same_set_reorder": set(bi) == set(ci)}
            if mode == "cdisc":
                d["question"] = q["question"]
                d["out"] = [f"{x.chunk_id} [{x.section}]" for x in b if x.chunk_id not in ci]
                d["in"] = [f"{x.chunk_id} [{x.section}]" for x in c if x.chunk_id not in bi]
                d["top5_before"] = [x.source for x in b[:5]]
                d["top5_after"] = [x.source for x in c[:5]]
            r["detail"][q["id"]] = d
print(f"mode={mode} scored={n}")
for arm, r in rep.items():
    print(f"[{arm}] recall 下降 {r['recall_down']} 上升 {r['recall_up']} | top5_sources 变 {len(r['top5_src_changed'])} 题 {r['top5_src_changed']} "
          f"| 全 15 块有变 {len(r['top15_changed'])} 题 {r['top15_changed']}")
json.dump(rep, open(out_path, "w"), ensure_ascii=False, indent=1)
