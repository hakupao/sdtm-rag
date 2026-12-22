"""D12: 属性表 (事实段) 与按属性选席 (B') 在 140 题 + 全部留出题上的触发清单。不检索, 不调 embedding。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/trigger_listing.py"""
import yaml

from eval.run_eval import load_test_set
from server.attribute_filter import parse_attribute_ask
from server.config import settings as s
from server.meta_store import MetaStore
from server.structured_answer import StructuredAnswerer
from server.structured_lookup import StructuredLookup

store = MetaStore(s.meta_path)
lk = StructuredLookup(s.kb_root, store)
ans = StructuredAnswerer(store, lookup=lk)
sets = [("140", [(q["id"], q["question"]) for q in load_test_set("eval/test_set_v3.yml")])]
for name in ("heldout_v1", "heldout_v2"):
    sets.append((name, [(q["id"], q["question"]) for q in yaml.safe_load(open(f"eval/heldout_gaps/{name}.yml"))]))
for name, qs in sets:
    fired = []
    for qid, q in qs:
        table, _domains = ans._attribute_table(q)
        if table:
            ask = parse_attribute_ask(q)
            fired.append((qid, lk.query_domains(q), ask.attrs, [v for _a, v in ask.values], len(table), q))
    print(f"== {name}: {len(qs)} 题, 属性表触发 {len(fired)} 题")
    for qid, doms, attrs, vals, n, q in fired:
        print(f"  {qid:6s} 域={doms} 属性={list(attrs)} 取值={vals} 新增 {n} 字符 | {q[:150]}")
