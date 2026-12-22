"""方案阶段的候选做法模拟 —— 只在探针里包住引擎 / answerer 的实例方法, 不改任何产品代码。
目的: 给 PLAN 的「影响面」拿数字 (留出题红绿 + 两条检索闸的同进程成对差异)。这里的实现是**草图**,
第二段的正式实现以裁定为准, 不保证与此逐行相同。

族 (family) = spec 块且 section 形如变量名: 以本域码开头 -> '--' + 后缀 (CPDTC -> --DTC); 否则 = section 本身
(VISITNUM / USUBJID / DOMAIN 这类各域逐字同名的块)。纯元数据判定, 不看正文, 不做 embedding。
study 语料的块 file_type 是 field_card / protocol_section, 族恒为 None => F-1 做法对 study 引擎是空操作。
"""
from __future__ import annotations

import json
import re

from server.rag import RetrievedChunk

_VARLIKE = re.compile(r"^[A-Z][A-Z0-9]+$")
_DEEP_MULT = 8   # 限额后从更深名次回填, 池深 (hybrid_pool) 不变

_ATTR_CUE = re.compile(
    r"(?i)(?<![A-Za-z])(core|req|required|exp|expected|perm|permissible|role|type|num|numeric|char|character|"
    r"topic|timing|identifier|qualifier)(?![A-Za-z])|必需|必须|期望|许可|类型|角色")
_VALUE_PATTERNS = [  # (attr, value, regex) —— 只供「按属性选席位」解析题面
    ("Core", "Req", r"(?<![A-Za-z])(Req|Required)(?![A-Za-z])|必需|必须"),
    ("Core", "Exp", r"(?<![A-Za-z])(Exp|Expected)(?![A-Za-z])|期望"),
    ("Core", "Perm", r"(?<![A-Za-z])(Perm|Permissible)(?![A-Za-z])|许可"),
    ("Role", "Timing", r"(?<![A-Za-z])Timing(?![A-Za-z])"),
    ("Role", "Topic", r"(?<![A-Za-z])Topic(?![A-Za-z])"),
    ("Role", "Identifier", r"(?<![A-Za-z])Identifier(?![A-Za-z])"),
    ("Type", "Num", r"(?<![A-Za-z])(Num|Numeric)(?![A-Za-z])|数值"),
    ("Type", "Char", r"(?<![A-Za-z])(Char|Character)(?![A-Za-z])|字符"),
]


def family(c) -> str | None:
    if c.file_type != "spec" or not c.section or not c.domain or not _VARLIKE.match(c.section):
        return None
    if c.section.startswith(c.domain) and len(c.section) > len(c.domain):
        return "--" + c.section[len(c.domain):]
    return c.section


class Policy:
    def __init__(self, rag, answerer, *, f1_cap=None, f1_where="pre", sandwich=False, f2_facts=False, f2_seats=0,
                 dash_ch04=0, dist_exempt=False, dash_keep_dist_silent=False,
                 dash_new=0, j_strip=False):
        self.rag, self.answerer = rag, answerer
        self.f1_cap, self.f1_where, self.sandwich = f1_cap, f1_where, sandwich
        self.dash_ch04 = dash_ch04
        self.dist_exempt = dist_exempt
        self.dash_keep_dist_silent = dash_keep_dist_silent
        self.dash_new, self.j_strip = dash_new, j_strip
        self._dist = False
        self.f2_facts, self.f2_seats = f2_facts, f2_seats
        self.on = True
        self.q = ""
        self.stats = {"capped": 0}
        self._o_search, self._o_bm25, self._o_fuse = rag._search, rag._bm25_search, rag._hybrid_fuse
        self._o_retrieve, self._o_lookup_file = rag.retrieve, rag._lookup_chunks_for_file
        rag._search, rag._bm25_search, rag._hybrid_fuse = self._search, self._bm25, self._fuse
        rag.retrieve, rag._lookup_chunks_for_file = self._retrieve, self._lookup_file
        if answerer is not None:
            self._o_resolve = answerer.resolve
            answerer.resolve = self._resolve
        self._store = rag._structured_lookup.store if rag._structured_lookup is not None else None

    # ---- 公共 ----
    def _domains(self, q):
        sl = self.rag._structured_lookup
        return sl._query_domains(q) if sl is not None else []

    def _exempt(self, c) -> bool:
        """题面点名的具体变量 (整词) 或点名的域的块, 不受限额 (各域同名块本身是答案的问法)。"""
        if re.search(rf"(?<![A-Za-z0-9-]){re.escape(c.section)}(?![A-Za-z0-9])", self.q):
            return not self.q.count("--" + c.section)   # '--DTC' 里的 DTC 不算点名
        return c.domain in self._q_domains

    def _cap(self, lst, n):
        if self.dist_exempt and self._dist:
            return lst[:n]
        seen, out = {}, []
        for c in lst:
            f = family(c)
            if f is not None and not self._exempt(c):
                seen[f] = seen.get(f, 0) + 1
                if seen[f] > self.f1_cap:
                    self.stats["capped"] += 1
                    continue
            out.append(c)
            if len(out) >= n:
                break
        return out

    @staticmethod
    def _is_lookup_where(where) -> bool:
        return where is not None and '"source"' in json.dumps(where)

    def _retrieve(self, query, **kw):
        self.q = query
        self._q_domains = set(self._domains(query))
        sl = self.rag._structured_lookup
        self._dist = bool(sl is not None and sl._is_distribution_intent(query, query.lower()))
        out = self._o_retrieve(query, **kw)
        if self.on and self.sandwich:
            out = self._sandwich(out)
        if self.on and (self.dash_ch04 or self.dash_new):
            out = self._dash_ch04(query, out)
        return out

    # ---- F-1 做法 B: 题面有 '--XXX' 通用变量记号 -> 在 ch04 (通用假设章) 文件内做 dense+BM25 融合, 前 N 块前置注入 ----
    def _dash_ch04(self, query, chunks):
        from server.structured_lookup import _DASHVAR_RE
        sl = self.rag._structured_lookup
        if sl is None or not sl.general_assumptions_file or not _DASHVAR_RE.findall(query):
            return chunks
        if self.dash_keep_dist_silent and self._dist:
            return chunks   # 保留 3b 通道现有的「分布题不触发」边界
        rel = sl.general_assumptions_file
        q_ret = self.rag.domain_expander.expand(query) if self.rag.domain_expander else query
        dense = self._o_search(q_ret, 10, self.rag._source_where(rel), query_embedding=self.rag._embed_query(q_ret))
        bm25 = self._o_bm25(q_ret, 10, {"source": rel})
        if self.dash_new:   # D11: 文件内排名最高、且不在已取结果里的前 dash_new 块
            have = {c.chunk_id for c in chunks}
            picks = [c for c in self._o_fuse(dense, bm25, 10**6) if c.chunk_id not in have][: self.dash_new]
        else:
            picks = self._o_fuse(dense, bm25, self.dash_ch04)
        self.stats["dash_fired"] = self.stats.get("dash_fired", 0) + 1
        seen, out = set(), []
        for c in picks + chunks:
            if c.chunk_id not in seen:
                seen.add(c.chunk_id); out.append(c)
        return out[: len(chunks)]

    # ---- F-1 候选 J (不推翻 3b 边界): 题面有 '--XXX' 记号时, dense 通道再发一路去掉记号的查询,
    #      两路 dense 结果按 RRF 合成一份、截到池深, 再照常与 BM25 融合 (dense 的权重不变) ----
    def _j_dense(self, text, n, where, query_embedding):
        from server.structured_lookup import _DASHVAR_RE
        import re as _re
        base = self._o_search(text, n, where, query_embedding=query_embedding)
        if not _DASHVAR_RE.findall(self.q):
            return base
        stripped = _re.sub(r'\s{2,}', ' ', _DASHVAR_RE.sub(' ', text)).strip()
        if len(stripped) < 4:
            return base
        self.stats['j_fired'] = self.stats.get('j_fired', 0) + 1
        alt = self._o_search(stripped, n, where)
        return self.rag._rrf_fuse([base, alt], n)

    # ---- F-1: 融合前限额 ----
    def _search(self, text, n, where, query_embedding=None):
        if self.on and self.j_strip and not self._is_lookup_where(where) and n >= self.rag.hybrid_pool:
            return self._j_dense(text, n, where, query_embedding)
        if self.on and self.f1_cap and self.f1_where in ("pre", "both") and not self._is_lookup_where(where) and n >= self.rag.hybrid_pool:
            deep = self._o_search(text, n * _DEEP_MULT, where, query_embedding=query_embedding)
            return self._cap(deep, n)
        return self._o_search(text, n, where, query_embedding=query_embedding)

    def _bm25(self, text, n, where):
        if self.on and self.f1_cap and self.f1_where in ("pre", "both") and not self._is_lookup_where(where):
            return self._cap(self._o_bm25(text, n * _DEEP_MULT, where), n)
        return self._o_bm25(text, n, where)

    # ---- F-1: 融合后限额 ----
    def _fuse(self, dense, bm25, k):
        if self.on and self.f1_cap and self.f1_where in ("post", "both"):
            return self._cap(self._o_fuse(dense, bm25, 10**6), k)
        return self._o_fuse(dense, bm25, k)

    # ---- F-1 备选: 夹心补位 (同一章节文件的第 i、i+2 块都在而 i+1 不在 -> 补进来, 挤掉末位) ----
    def _sandwich(self, chunks):
        idx = {}
        for c in chunks:
            if c.file_type == "chapter":
                src, i = c.chunk_id.rsplit("#", 1)
                idx.setdefault(src, set()).add(int(i))
        add = []
        for src, s in idx.items():
            for i in sorted(s):
                if i + 2 in s and i + 1 not in s:
                    add.append(f"{src}#{i + 1}")
        if not add:
            return chunks
        got = self.rag.collection.get(ids=add, include=["documents", "metadatas"])
        extra = [RetrievedChunk(chunk_id=cid, source=self.rag._relative_source(m.get("source", "")), domain=m.get("domain"),
                                file_type=m.get("file_type"), section=m.get("section"), similarity=0.0, text=d)
                 for cid, d, m in zip(got["ids"], got["documents"], got["metadatas"])]
        k = len(chunks)
        return (chunks[: k - len(extra)] + extra)[:k]

    # ---- F-2 A: 事实段带本域逐变量属性 (取 meta.yaml 里该域自己的记录, 不取首见值) ----
    def _domain_vars(self, dom):
        return self._store._domain_by_code[dom]["variables"]

    def _resolve(self, query):
        base = self._o_resolve(query)
        if not (self.on and self.f2_facts and self._store is not None):
            return base
        doms = self._domains(query)[:3]
        if not doms or not _ATTR_CUE.search(query):
            return base
        lines = []
        for d in doms:
            vs = self._domain_vars(d)
            lines.append(f"- Domain **{d}** per-variable attributes ({len(vs)} variables, from domains/{d}/spec.md):")
            lines += [f"  - {v['name']} — Core: {v['core']}; Role: {v['role']}; Type: {v['type']}" for v in vs]
        from server.structured_answer import StructuredFacts
        if base is None:
            return StructuredFacts(text_block="\n".join(lines))
        return StructuredFacts(text_block=base.text_block + "\n" + "\n".join(lines),
                               checkable_counts=base.checkable_counts, advisory_block=base.advisory_block)

    # ---- F-2 B: 单域 spec 注入席位按属性选块 (不再按文件内 cosine) ----
    def _lookup_file(self, query, rel_path, n, query_embedding=None):
        if self.on and self.f2_seats and self.rag._is_domain_spec(rel_path) and self._store is not None:
            dom = rel_path.split("/")[1]
            hits = [(a, v) for a, v, rx in _VALUE_PATTERNS if re.search(rx, query)]
            if hits and dom in self._store._domain_by_code:
                key = {"Core": "core", "Role": "role", "Type": "type"}
                names = [v["name"] for v in self._domain_vars(dom)
                         if any(v[key[a]] == val for a, val in hits)][: (n if self.f2_seats < 0 else self.f2_seats)]
                if names:
                    got = self.rag.collection.get(
                        where={"$and": [self.rag._source_where(rel_path), {"section": {"$in": names}}]},
                        include=["documents", "metadatas"])
                    by = {m["section"]: (cid, d, m) for cid, d, m in zip(got["ids"], got["documents"], got["metadatas"])}
                    return [RetrievedChunk(chunk_id=by[nm][0], source=self.rag._relative_source(by[nm][2].get("source", rel_path)),
                                           domain=by[nm][2].get("domain"), file_type=by[nm][2].get("file_type"),
                                           section=nm, similarity=1.0, text=by[nm][1]) for nm in names if nm in by]
        return self._o_lookup_file(query, rel_path, n, query_embedding=query_embedding)


POLICIES = {
    "f1_pre3": dict(f1_cap=3, f1_where="pre"),
    "f1_pre2": dict(f1_cap=2, f1_where="pre"),
    "f1_post3": dict(f1_cap=3, f1_where="post"),
    "f1_both3": dict(f1_cap=3, f1_where="both"),
    "f1_post3x": dict(f1_cap=3, f1_where="post", dist_exempt=True),
    "f1_dash2_post3x": dict(dash_ch04=2, f1_cap=3, f1_where="post", dist_exempt=True),
    "f1_sandwich": dict(sandwich=True),
    "f1_dash1": dict(dash_ch04=1),
    "f1_dash2": dict(dash_ch04=2),
    "f1_dash3": dict(dash_ch04=3),
    "f1_dash2_post3": dict(dash_ch04=2, f1_cap=3, f1_where="post"),
    "f2_facts": dict(f2_facts=True),
    "f2_seats8": dict(f2_seats=8),
    "f2_seats_same": dict(f2_seats=-1),
    "f2_facts_seats_same": dict(f2_facts=True, f2_seats=-1),
    "f1_dash2x": dict(dash_ch04=2, dash_keep_dist_silent=True),
    "f1_dash1x": dict(dash_ch04=1, dash_keep_dist_silent=True),
    "J": dict(j_strip=True),
    "Ex_new1": dict(dash_new=1, dash_keep_dist_silent=True),
    "Ex_new2": dict(dash_new=2, dash_keep_dist_silent=True),
    "Ex_new3": dict(dash_new=3, dash_keep_dist_silent=True),
    "f2_facts_seats8": dict(f2_facts=True, f2_seats=8),
    "combo": dict(dash_ch04=2, f2_facts=True, f2_seats=8),
    "combo_post3": dict(dash_ch04=2, f1_cap=3, f1_where="post", f2_facts=True, f2_seats=8),
}


def _factory(name):
    def make(rag, answerer):
        make.policy = Policy(rag, answerer, **POLICIES[name])
        return rag, answerer
    return make


for _n in POLICIES:
    globals()[_n] = _factory(_n)
