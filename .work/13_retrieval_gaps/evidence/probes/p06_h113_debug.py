"""h1_13 (zh, --TEST > 40 字符) 在三种限额位置下, 期望块 ch04#38 (4.5.3) 的名次。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from probe_common import build_engine
from sim_policies import Policy, family

rag = build_engine()
q = "--TEST 的检查名称超过 40 个字符怎么办?"
GOLD = "chapters/ch04_general_assumptions.md#38"
q_ret = rag.domain_expander.expand(q)
emb = rag._embed_query(q_ret)
dense = rag._search(q_ret, 400, None, query_embedding=emb)
bm25 = rag._bm25_search(q_ret, 400, None)
rk = lambda lst: next((i + 1 for i, c in enumerate(lst) if (c.chunk_id if hasattr(c, "chunk_id") else c) == GOLD), None)
print("原始: dense", rk(dense), "bm25", rk(bm25), "fused(30+30)", rk(rag._hybrid_fuse(dense[:30], bm25[:30], 10**6)))
p = Policy(rag, None, f1_cap=3, f1_where="pre"); p.q = q; p._q_domains = set()
d3, b3 = p._cap(dense, 30), p._cap(bm25, 30)
fused = p._o_fuse(d3, b3, 10**6)
print("融合前限额 3: dense_pool", rk(d3), "bm25_pool", rk(b3), "fused", rk(fused), "| fused 前 15 的族:", [family(c) or c.chunk_id.split('/')[-1][:28] for c in fused[:15]])
print("融合前 + 融合后都限额 3: fused", rk(p._cap(fused, 10**6)))
print("只融合后限额 3:", rk(p._cap(p._o_fuse(dense[:30], bm25[:30], 10**6), 10**6)))
