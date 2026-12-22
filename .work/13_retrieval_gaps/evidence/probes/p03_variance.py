"""todo_later 第 10 条 (study top5 趟间波动) 的机制定位: 固定查询向量, 分通道比对。
输出只含题号 / 通道名 / 是否一致 / 位次, 不含来源名 (红线)。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/probes/p03_variance.py <qid> [<qid>...]  -> 一行 JSON 摘要 (sha256)
跨进程比较: 连跑两次, 比两行输出。
"""
import hashlib
import json
import sys

import yaml

from server.config import settings as s
from server.domain_expand import build_expander
from server.rag import RAGEngine
from server.study_lookup import StudyLookup

cache = json.load(open("data/study/st01/eval/runs/rg13_baseline/embcache_study.json"))
_orig = RAGEngine._embed_query
RAGEngine._embed_query = lambda self, t: cache[hashlib.sha256(f"{self.embedding_model}\n{t}".encode()).hexdigest()]

rag = RAGEngine(
    chroma_dir=s.chroma_dir, kb_root=s.kb_root.__class__("data/study/st01/cards"), collection_name="study_st01",
    embedding_model=s.embedding_model, top_k=15, structured_lookup_enabled=False,
    domain_definition_seat=s.domain_definition_seat_enabled, domain_expander=build_expander(s),
    study_lookup=StudyLookup.from_paths(s.study_catalog_path, s.study_aliases_path),
    hybrid_enabled=True, hybrid_fusion=s.hybrid_fusion, hybrid_alpha=s.hybrid_alpha, hybrid_pool=s.hybrid_pool,
    bm25_query_stopwords=s.bm25_query_stopwords_enabled,
)
qs = {q["id"]: q["question"] for q in yaml.safe_load(open("data/study/st01/eval/test_set_study_v2.yml"))["questions"]} \
    if isinstance(yaml.safe_load(open("data/study/st01/eval/test_set_study_v2.yml")), dict) else \
    {q["id"]: q["question"] for q in yaml.safe_load(open("data/study/st01/eval/test_set_study_v2.yml"))}
h = lambda xs: hashlib.sha256("|".join(xs).encode()).hexdigest()[:10]
out = {"bm25_index_order": h(rag._bm25_chunk_ids)}
for qid in sys.argv[1:]:
    q = qs[qid]
    q_ret = rag.domain_expander.expand(q)
    emb = rag._embed_query(q_ret)
    rec = {}
    for rep in range(3):
        dense = rag._search(q_ret, 30, None, query_embedding=emb)
        bm25 = rag._bm25_search(q_ret, 30, None)
        final = rag.retrieve(q)
        res = rag._study_lookup.resolve(q)
        rec[rep] = {"dense": h([c.chunk_id for c in dense]), "dense_sims": h([str(c.similarity) for c in dense]),
                    "bm25": h([c.chunk_id for c in bm25]), "bm25_scores": h([str(c.similarity) for c in bm25]),
                    "lookup_cards": h(list(res.cards)), "lookup_forms": h(list(res.form_scopes)),
                    "final": h([c.chunk_id for c in final]), "final_top5_src": h([c.source for c in final[:5]]),
                    "n_lookup": sum(c.via_lookup for c in final),
                    "bm25_ties_top30": len(bm25) - len({c.similarity for c in bm25}),
                    "dense_ties_top30": len(dense) - len({c.similarity for c in dense})}
    same_in_proc = all(rec[0] == rec[r] for r in rec)
    out[qid] = {"same_within_process": same_in_proc, **rec[0]}
print(json.dumps(out, ensure_ascii=False))
