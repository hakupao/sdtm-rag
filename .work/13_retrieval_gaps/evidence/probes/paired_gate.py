"""两条检索闸的**同进程成对比较**: 同一台引擎、同一个查询向量, 逐题先关后开候选做法。
p03 / p05 证明跨进程波动来自 Chroma HNSW 近似检索 (进程内稳定), 所以同进程成对差异 = 做法本身的效果, 不含噪声。
判据函数直接用 eval.run_eval.check_source_recall (不另写一份)。study 模式只打印题号与计数 (红线)。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/probes/paired_gate.py cdisc|study <out.json> <policy> [<policy>...]
"""
import json
import sys

sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from eval.run_eval import check_source_recall, load_test_set  # noqa: E402
from probe_common import build_engine  # noqa: E402
from server.config import settings as s  # noqa: E402
from server.rag import RAGEngine  # noqa: E402
from sim_policies import POLICIES, Policy, family  # noqa: E402

mode, out_path, arms = sys.argv[1], sys.argv[2], sys.argv[3:]
_memo, _orig = {}, RAGEngine._embed_query
RAGEngine._embed_query = lambda self, t: _memo.get(t) or _memo.setdefault(t, _orig(self, t))

if mode == "cdisc":
    rag = build_engine()
    qs = load_test_set("eval/test_set_v3.yml")
else:
    from pathlib import Path
    from server.domain_expand import build_expander
    from server.study_lookup import StudyLookup
    rag = RAGEngine(chroma_dir=s.chroma_dir, kb_root=Path("data/study/st01/cards"), collection_name="study_st01",
                    embedding_model=s.embedding_model, top_k=15, structured_lookup_enabled=False,
                    domain_definition_seat=s.domain_definition_seat_enabled, domain_expander=build_expander(s),
                    study_lookup=StudyLookup.from_paths(s.study_catalog_path, s.study_aliases_path),
                    hybrid_enabled=True, hybrid_fusion=s.hybrid_fusion, hybrid_alpha=s.hybrid_alpha,
                    hybrid_pool=s.hybrid_pool, bm25_query_stopwords=s.bm25_query_stopwords_enabled)
    qs = load_test_set("data/study/st01/eval/test_set_study_v2.yml")
pol = Policy(rag, None)
DEFAULT = dict(f1_cap=None, f1_where="pre", sandwich=False, f2_facts=False, f2_seats=0, dash_ch04=0, dist_exempt=False, dash_keep_dist_silent=False, dash_new=0, j_strip=False)


def run(q):
    ch = rag.retrieve(q["question"], top_k=15)
    rec, _, miss = check_source_recall([c.source for c in ch], q.get("expected_sources", []),
                                       any_of=q.get("expected_sources_any"), retrieved_sections=[c.section for c in ch])
    return ch, round(rec, 4), miss


report = {a: {"recall_down": [], "recall_up": [], "top5_src_changed": [], "top15_changed": [], "detail": {}} for a in arms}
base_sum = 0.0
for q in qs:
    if q.get("out_of_scope"):
        continue
    pol.on = False
    b, br, _ = run(q)
    b2, br2, _ = run(q)
    assert [c.chunk_id for c in b] == [c.chunk_id for c in b2], f"{q['id']}: 同进程两次基线不一致, 成对比较前提不成立"
    base_sum += br
    for a in arms:
        for k, v in {**DEFAULT, **POLICIES[a]}.items():
            setattr(pol, k, v)
        pol.on = True
        n, nr, nmiss = run(q)
        r = report[a]
        if nr < br: r["recall_down"].append(q["id"])
        if nr > br: r["recall_up"].append(q["id"])
        bi, ni = [c.chunk_id for c in b], [c.chunk_id for c in n]
        if [c.source for c in b[:5]] != [c.source for c in n[:5]]: r["top5_src_changed"].append(q["id"])
        if bi != ni:
            r["top15_changed"].append(q["id"])
            out_ = [c for c in b if c.chunk_id not in ni]; in_ = [c for c in n if c.chunk_id not in bi]
            d = {"recall": [br, nr], "n_out": len(out_), "n_in": len(in_), "same_set_reorder": not out_ and not in_}
            if mode == "cdisc":
                d["out"] = [f"{c.chunk_id} [{family(c) or '-'}]" for c in out_]
                d["in"] = [f"{c.chunk_id} [{c.section}]" for c in in_]
                d["miss_new"] = nmiss
            r["detail"][q["id"]] = d
n_scored = sum(not q.get("out_of_scope") for q in qs)
print(f"mode={mode} scored={n_scored} baseline_recall_avg={base_sum / n_scored:.4f}")
for a in arms:
    r = report[a]
    print(f"[{a}] recall 下降 {r['recall_down']} 上升 {r['recall_up']} | top5_sources 变 {len(r['top5_src_changed'])} 题 | top15 变 {len(r['top15_changed'])} 题: {r['top15_changed']}")
json.dump(report, open(out_path, "w"), ensure_ascii=False, indent=1)
