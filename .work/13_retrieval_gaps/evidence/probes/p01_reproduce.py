"""复现 F-1 / F-2 (抽检原题只用来复现现象, 不用来调参): 打印 top15、S1 resolve、结构化事实段。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from probe_common import build_engine, build_answerer

QS = {
    "F-2 (audit Q5)": "Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?",
    "F-1 (audit Q2)": "--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?",
}
rag = build_engine()
ans = build_answerer()
for tag, q in QS.items():
    print("=" * 100); print(tag, "|", q)
    print("S1 resolve:", rag._structured_lookup.resolve(q))
    print("S1 def targets:", rag._structured_lookup.domain_definition_targets(q))
    print("q_ret:", rag.domain_expander.expand(q) if rag.domain_expander else q)
    for i, c in enumerate(rag.retrieve(q), 1):
        print(f"{i:2d} {'L' if c.via_lookup else ' '} {c.chunk_id:55s} sim={c.similarity:.3f} sec={c.section!r}")
    f = ans.resolve(q) if ans else None
    print("facts:", None if f is None else f.text_block[:1500])
