"""同进程成对比较: old / ctl / new 三台引擎 (参数同生产), 共用同一份查询向量, 记每题全部 15 块。
模式 ann = 生产那样的近似检索; exact = 把 collection.query 换成暴力余弦 (没有索引误差, 两次跑结果相同)。
题集: cdisc = 140 题; heldout = 留出题 v1 + v2 (带机械判定与事实段); study = 51 条 (只在私有档, 只写到 gitignored 处, 只打印计数与题号)。
事实段与域码扩写读 meta.yaml; 三方的 meta.yaml 字节相同才允许这样比, 脚本里断言。
用法 (经 launch.py): pair.py <kbnext 目录> <priv|pub> <ann|exact> <cdisc|heldout|study> <输出 json> <查询向量缓存 json>"""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from eval.heldout_gaps import check as hc
from eval.run_eval import check_source_recall, load_test_set
from server.config import settings as s
from server.domain_expand import build_expander
from server.main import maybe_build_answerer
from server.rag import RAGEngine

W, prof, mode, qset, out, cache_p = Path(sys.argv[1]), *sys.argv[2:5], Path(sys.argv[5]), Path(sys.argv[6])
assert (prof == "pub") == (s.instance == "public")
cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
n_cached = len(cache)
_orig = RAGEngine._embed_query


def _emb(self, t):
    k = hashlib.sha256(t.encode()).hexdigest()
    if k not in cache:
        cache[k] = _orig(self, t)
    return cache[k]


RAGEngine._embed_query = _emb


class Exact:
    """collection 的替身: 只换 query, 其余原样转发。"""
    def __init__(self, col, base=None):
        self._c, self._w = col, {}
        g = col.get(include=["embeddings", "documents", "metadatas"])
        order = np.argsort(np.array(g["ids"]))
        self.ids = [g["ids"][i] for i in order]
        self.docs, self.metas = [g["documents"][i] for i in order], [g["metadatas"][i] for i in order]
        e = np.asarray(g["embeddings"], dtype=np.float64)[order]
        self.e = e / np.linalg.norm(e, axis=1, keepdims=True)
        if base is not None:  # 正文没变的块换回旧库的向量, 去掉「同一段正文重新算向量」的波动, 只留内容改动的作用
            at = {x: i for i, x in enumerate(base.ids)}
            same = [(i, at[x]) for i, x in enumerate(self.ids) if x in at and base.docs[at[x]] == self.docs[i]]
            self.e[[i for i, _ in same]] = base.e[[j for _, j in same]]
            print("沿用旧向量的块", len(same), "/", len(self.ids))

    def __getattr__(self, a):
        return getattr(self._c, a)

    def query(self, query_embeddings, n_results, where=None, include=None):
        q = np.asarray(query_embeddings[0], dtype=np.float64)
        d = 1 - self.e @ (q / np.linalg.norm(q))
        if where:
            k = json.dumps(where, sort_keys=True)
            if k not in self._w:
                have = set(self._c.get(where=where, include=[])["ids"])
                self._w[k] = np.array([i for i, x in enumerate(self.ids) if x in have], dtype=int)
            idx = self._w[k]
        else:
            idx = np.arange(len(self.ids))
        top = idx[np.argsort(d[idx], kind="stable")[:n_results]]
        return {"ids": [[self.ids[i] for i in top]], "distances": [[float(d[i]) for i in top]],
                "documents": [[self.docs[i] for i in top]], "metadatas": [[self.metas[i] for i in top]]}


D = W / f"D_{prof}"
cand = next(D.glob("chroma_cand_*"))
arms = {"old": (D / "chroma", W / "kb_old"), "new": (cand, W / "kb_new")}
metas = {hashlib.sha256((D / m / "meta.yaml").read_bytes()).hexdigest() for m in ("meta", cand.name.replace("chroma", "meta"))}
if (W / "D_ctl/chroma/.ctl_done").exists():
    arms["ctl"] = (W / "D_ctl/chroma", W / "kb_old")
assert len(metas) == 1 and hashlib.sha256(s.meta_path.read_bytes()).hexdigest() in metas, "meta.yaml 不同, 不能同进程比"


def engine(chroma, kb, base=None):
    kb = kb / "knowledge_base"
    exp = build_expander(SimpleNamespace(kb_root=kb, meta_path=s.meta_path)) if s.domain_expand_enabled else None
    common = dict(chroma_dir=chroma, embedding_model=s.embedding_model, top_k=s.top_k, domain_definition_seat=s.domain_definition_seat_enabled,
                  domain_expander=exp, hybrid_enabled=s.hybrid_enabled, hybrid_fusion=s.hybrid_fusion, hybrid_alpha=s.hybrid_alpha,
                  hybrid_pool=s.hybrid_pool, bm25_query_stopwords=s.bm25_query_stopwords_enabled)
    if qset == "study":
        from server.study_lookup import StudyLookup
        r = RAGEngine(kb_root=s.study_kb_root, collection_name=s.study_collection_name, structured_lookup_enabled=False,
                      study_lookup=StudyLookup.from_paths(s.study_catalog_path, s.study_aliases_path), **common)
    else:
        r = RAGEngine(kb_root=kb, collection_name=s.collection_name, structured_lookup_enabled=s.structured_lookup_enabled,
                      spec_seat_by_ask=s.spec_seat_by_ask_enabled, generic_var_usage_inject=s.generic_var_usage_inject_enabled,
                      prompt_guardrail_enabled=s.prompt_guardrail_enabled, web_search_enabled=s.web_search_enabled, **common)
        assert r.spec_seat_by_ask and r.generic_var_usage_inject and r._structured_lookup is not None
    if mode == "exact":
        r.collection = Exact(r.collection, base)
    return r


R = {a: engine(*v) for a, v in arms.items()}
if mode == "exact" and qset != "study":
    arms["pure"] = arms["new"]
    R["pure"] = engine(*arms["new"], base=R["old"].collection)
    if (W / "D_rev/.done").exists():     # 变量索引还原成旧版、其余 5 个文件是新版, 同样沿用旧向量
        arms["purerev"] = (W / "D_rev/chroma", W / "kb_rev")
        R["purerev"] = engine(*arms["purerev"], base=R["old"].collection)
if qset != "study":
    prompts = {a: r.system_prompt for a, r in R.items()}
    assert prompts["old"] != prompts["new"], "系统提示词相同: 两臂读了同一份知识库"
    print("系统提示词字符数", {a: len(p) for a, p in prompts.items()})
answerer = maybe_build_answerer(s)
if qset == "heldout":
    qs = [dict(it, _set=n) for n in ("v1", "v2") for it in hc.load_items(Path(hc.__file__).parent / f"heldout_{n}.yml")]
else:
    qs = load_test_set("eval/test_set_v3.yml" if qset == "cdisc" else "data/study/st01/eval/test_set_study_v2.yml")
rows = {}
for q in qs:
    row = {"question": q["question"], "group": q.get("group") or q.get("category"), "arms": {}}
    facts = answerer.resolve(q["question"])
    ft = "" if facts is None else facts.text_block
    for a, r in R.items():
        ch = r.retrieve(q["question"], top_k=s.top_k)
        x = {"top": [[c.chunk_id, c.section, c.via_lookup, c.similarity, hashlib.sha256(c.text.encode()).hexdigest()[:12]] for c in ch]}
        if qset == "heldout":
            x["green"], x["detail"] = hc.check(q, ch, ft)
        else:
            x["recall"] = round(check_source_recall([c.source for c in ch], q.get("expected_sources", []), any_of=q.get("expected_sources_any"),
                                                    retrieved_sections=[c.section for c in ch])[0], 4)
        row["arms"][a] = x
    rows[q["id"]] = row
if len(cache) > n_cached:  # 缓存已满的趟次不写, 可以并行
    cache_p.write_text(json.dumps(cache))
out.write_text(json.dumps({"profile": prof, "mode": mode, "qset": qset, "rows": rows}, ensure_ascii=False))
ids = lambda k, a, n: [t[0] for t in rows[k]["arms"][a]["top"][:n]]  # noqa: E731
for b in [a for a in arms if a != "old"]:
    ch15, ch5 = [k for k in rows if ids(k, "old", 99) != ids(k, b, 99)], [k for k in rows if ids(k, "old", 5) != ids(k, b, 5)]
    st15 = [k for k in rows if set(ids(k, "old", 99)) != set(ids(k, b, 99))]
    key = "green" if qset == "heldout" else "recall"
    dn = [k for k in rows if rows[k]["arms"][b][key] < rows[k]["arms"]["old"][key]]
    up = [k for k in rows if rows[k]["arms"][b][key] > rows[k]["arms"]["old"][key]]
    print(f"{prof} {mode} {qset} old→{b}: n={len(rows)} {key} 降 {dn} 升 {up} | top5 变 {len(ch5)} | top15 变 {len(ch15)} (有进出 {len(st15)})")
