"""F-2 做法 A (事实段属性表) 的触发面: 对 140 题 + 39 道留出题只跑 answerer.resolve (不检索, 不调 embedding),
数「改前有没有事实段 / 改后新增了多少字符」。草图的触发条件 = 题面认出 1 ~ 3 个域 且 含属性词 (sim_policies._ATTR_CUE)。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
import yaml
from eval.run_eval import load_test_set
from probe_common import build_answerer, build_engine
from sim_policies import Policy

rag, ans = build_engine(hybrid_enabled=False), build_answerer()
pol = Policy(rag, ans, f2_facts=True)
sets = {"140 题": [(q["id"], q["question"]) for q in load_test_set("eval/test_set_v3.yml")],
        "留出题": [(q["id"], q["question"]) for q in yaml.safe_load(open(".work/13_retrieval_gaps/heldout/heldout_v1.yml"))]}
for name, qs in sets.items():
    fired, added = [], []
    for qid, q in qs:
        pol.on = False; a = ans.resolve(q)
        pol.on = True; b = ans.resolve(q)
        la, lb = (len(a.text_block) if a else 0), (len(b.text_block) if b else 0)
        if lb != la:
            fired.append(qid); added.append(lb - la)
    print(f"{name}: {len(qs)} 题里触发 {len(fired)} 题; 新增字符 min/中位/max = {min(added)}/{sorted(added)[len(added)//2]}/{max(added)}; 触发题: {fired}")
