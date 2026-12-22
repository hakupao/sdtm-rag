"""F-1 根因反事实: (1) 题面变体 (语言 / 去掉 --DTC) 下 4.4.2 的名次; (2) 把「各域同名通用变量块」按族限额后 4.4.2 的名次。
族 = spec 块且 section 以本域码开头 -> '--' + 去掉域码的后缀 (CPDTC -> --DTC)。纯元数据判定, 不看正文。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from probe_common import build_engine

rag = build_engine()
GOLD = "chapters/ch04_general_assumptions.md#26"


def family(c):
    if c.file_type == "spec" and c.domain and c.section and c.section.startswith(c.domain) and len(c.section) > len(c.domain):
        return "--" + c.section[len(c.domain):]
    return None


def cap_families(chunks, cap):
    seen, out = {}, []
    for c in chunks:
        f = family(c)
        if f is not None:
            seen[f] = seen.get(f, 0) + 1
            if seen[f] > cap:
                continue
        out.append(c)
    return out


def run(tag, q):
    q_ret = rag.domain_expander.expand(q) if rag.domain_expander else q
    emb = rag._embed_query(q_ret)
    dense = rag._search(q_ret, 400, None, query_embedding=emb)
    bm25 = rag._bm25_search(q_ret, 400, None)
    rk = lambda lst: next((i + 1 for i, c in enumerate(lst) if c.chunk_id == GOLD), None)
    pool = max(rag.top_k, rag.hybrid_pool)
    fused = rag._hybrid_fuse(dense[:pool], bm25[:pool], 10**6)
    top15 = fused[:15]
    fams = {}
    for c in top15:
        f = family(c)
        if f: fams[f] = fams.get(f, 0) + 1
    n_spec_dense30 = sum(family(c) is not None for c in dense[:30])
    print(f"[{tag}] {q}")
    print(f"   dense={rk(dense)} bm25={rk(bm25)} fused={rk(fused)} | top15 里的同族通用变量块: {fams} | dense 前 30 里通用变量 spec 块 {n_spec_dense30}/30")
    for cap in (1, 2, 3):
        # (a) 融合后限额  (b) 融合前对两个池各自限额再融合 (池深不变, 让被挤在 30 名外的块进池)
        a = cap_families(fused, cap)
        d2, b2 = cap_families(dense, cap)[:pool], cap_families(bm25, cap)[:pool]
        b = rag._hybrid_fuse(d2, b2, 10**6)
        print(f"   cap={cap}: 融合后限额 -> fused={rk(a)} | 融合前限额 -> dense_pool_rank={rk(d2)} bm25_pool_rank={rk(b2)} fused={rk(b)}")


run("原题 zh", "--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?")
run("英文同义", "How should a partial date (only year and month known) be written in ISO 8601 for a --DTC variable?")
run("zh 去掉 --DTC", "ISO 8601 部分日期 (只知道年月) 怎么写?")
run("en 去掉 --DTC", "How should a partial date (only year and month known) be written in ISO 8601?")
