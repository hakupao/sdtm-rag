"""dense 通道跨进程波动的最后一个检查: Chroma HNSW 返回的 top30 对比用全量向量精确算的 top30。
只打印计数 / 位次, 不打印来源名。用法: .venv/bin/python <本文件> <collection> <embcache.json>  (连跑两次比输出)"""
import hashlib, json, sys
import chromadb, numpy as np
from server.config import settings as s

col = chromadb.PersistentClient(path=str(s.chroma_dir)).get_collection(sys.argv[1])
cache = json.load(open(sys.argv[2]))
got = col.get(include=["embeddings"])
ids = got["ids"]; E = np.asarray(got["embeddings"], dtype=np.float32)
E /= np.linalg.norm(E, axis=1, keepdims=True)
print("collection", sys.argv[1], "n =", len(ids), "metadata", col.metadata, "get() 顺序 sha", hashlib.sha256("|".join(ids).encode()).hexdigest()[:10])
n_q = n_set_diff = n_order_diff = 0; missed_ranks = []; hn_hash = hashlib.sha256()
for key in sorted(cache):
    q = np.asarray(cache[key], dtype=np.float32); q /= np.linalg.norm(q)
    sims = E @ q
    exact = [ids[i] for i in np.argsort(-sims, kind="stable")[:30]]
    hn = col.query(query_embeddings=[cache[key]], n_results=30, include=[])["ids"][0]
    hn_hash.update("|".join(hn).encode())
    n_q += 1
    if set(exact) != set(hn):
        n_set_diff += 1
        missed_ranks += [exact.index(x) + 1 for x in exact if x not in hn]
    elif exact != hn:
        n_order_diff += 1
print(f"queries={n_q} HNSW top30 与精确 top30: 集合不同 {n_set_diff} 题, 仅顺序不同 {n_order_diff} 题; 被 HNSW 漏掉的精确名次分布(前 40 个)={sorted(missed_ranks)[:40]} 共漏 {len(missed_ranks)}")
print("本进程 HNSW 结果总 sha:", hn_hash.hexdigest()[:12])
