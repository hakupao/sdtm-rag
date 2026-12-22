"""根因实验 1: 目标块在 dense / BM25 / RRF 融合里的名次 (深池 400), 以及块正文长什么样。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from probe_common import build_engine

rag = build_engine()
DEPTH = 400


def ranks(q, targets, where=None):
    q_ret = rag.domain_expander.expand(q) if rag.domain_expander else q
    emb = rag._embed_query(q_ret)
    dense = rag._search(q_ret, DEPTH, where, query_embedding=emb)
    bm25 = rag._bm25_search(q_ret, DEPTH, where)
    d = {c.chunk_id: (i + 1, c.similarity) for i, c in enumerate(dense)}
    b = {c.chunk_id: (i + 1, c.similarity) for i, c in enumerate(bm25)}
    # 生产的融合只看各自前 hybrid_pool (30) 名
    pool = max(rag.top_k, rag.hybrid_pool)
    fused = [c.chunk_id for c in rag._hybrid_fuse(dense[:pool], bm25[:pool], 10**6)]
    f = {cid: i + 1 for i, cid in enumerate(fused)}
    print(f"  pool={pool} fused_len={len(fused)}")
    for t in targets:
        print(f"  {t:45s} dense={d.get(t, ('>%d' % DEPTH, None))} bm25={b.get(t, ('>%d' % DEPTH, None))} fused_rank={f.get(t, 'not in pool')}")
    return dense, bm25, fused


print("### F-2 原题")
q5 = "Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?"
req = [f"domains/DM/spec.md#{i}" for i in (0, 1, 2, 3, 14, 20, 29)] + ["VARIABLE_INDEX.md#35"]
dense, bm25, fused = ranks(q5, req)
print("  -- DM/spec.md 文件内 cosine 排名 (S1 单域注入取文件内前 3):")
infile = rag._search(q5, 40, rag._source_where("domains/DM/spec.md"), query_embedding=rag._embed_query(rag.domain_expander.expand(q5)))
for i, c in enumerate(infile, 1):
    print(f"   {i:2d} {c.chunk_id:28s} sim={c.similarity:.3f} sec={c.section!r} {'<-- Req' if c.chunk_id in req else ''}")

print("### F-1 原题")
q2 = "--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?"
t1 = [f"chapters/ch04_general_assumptions.md#{i}" for i in (25, 26, 27)]
dense, bm25, fused = ranks(q2, t1)
print("  dense top30:"); [print(f"   {i:2d} {c.chunk_id:50s} {c.similarity:.3f} {c.section!r}") for i, c in enumerate(dense[:30], 1)]
print("  bm25 top30:"); [print(f"   {i:2d} {c.chunk_id:50s} {c.similarity:.3f} {c.section!r}") for i, c in enumerate(bm25[:30], 1)]
print("  fused 16-40:"); [print(f"   {i:2d} {cid}") for i, cid in enumerate(fused[:40], 1) if i > 15]
import bm25s
from server.ja_tokenize import cjk_bigrams
from server.rag import _BM25_QUERY_STOPWORDS
tk = bm25s.tokenize(cjk_bigrams(q2), stopwords=_BM25_QUERY_STOPWORDS, show_progress=False)
print("  BM25 query tokens:", sorted(tk.vocab))

for cid in ("chapters/ch04_general_assumptions.md#26", "domains/CP/spec.md#55", "domains/DS/spec.md#12", "domains/DM/spec.md#0", "VARIABLE_INDEX.md#35"):
    e = rag._bm25_chunk_meta[cid]
    print("=" * 80); print(cid, e["meta"]); print(len(e["text"]), "chars"); print(e["text"][:1800])
