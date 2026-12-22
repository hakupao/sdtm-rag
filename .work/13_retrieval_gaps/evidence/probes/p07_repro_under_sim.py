"""两道复现题 (抽检 Q2 / Q5 原题) 在候选做法下的结果 —— 只作复现确认, 不用于选参数 (参数取舍看留出题与两条闸)。"""
import sys
sys.path.insert(0, ".work/13_retrieval_gaps/evidence/probes")
from probe_common import build_answerer, build_engine
from sim_policies import POLICIES, Policy, family

rag, ans = build_engine(), build_answerer()
pol = Policy(rag, ans)
DEFAULT = dict(f1_cap=None, f1_where="pre", sandwich=False, f2_facts=False, f2_seats=0, dash_ch04=0, dist_exempt=False, dash_keep_dist_silent=False, dash_new=0, j_strip=False)
Q2 = "--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?"
Q5 = "Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?"
for arm in ("off", "f1_dash1", "f1_dash2", "f1_post3", "f1_pre3", "f1_dash2_post3", "f1_dash2_post3x"):
    for k, v in {**DEFAULT, **POLICIES.get(arm, {})}.items(): setattr(pol, k, v)
    pol.on = arm != "off"
    ch = rag.retrieve(Q2)
    pos = [i + 1 for i, c in enumerate(ch) if c.chunk_id == "chapters/ch04_general_assumptions.md#26"]
    print(f"Q2 [{arm:16s}] 4.4.2 位次={pos or '不在'} | --DTC 族块数={sum(family(c) == '--DTC' for c in ch)} | ch04 块={[c.chunk_id.split('#')[1] for c in ch if 'ch04' in c.chunk_id]}")
REQ = ["STUDYID", "DOMAIN", "USUBJID", "SUBJID", "SITEID", "SEX", "COUNTRY"]
for arm in ("off", "f2_facts", "f2_seats8", "f2_facts_seats8"):
    for k, v in {**DEFAULT, **POLICIES.get(arm, {})}.items(): setattr(pol, k, v)
    pol.on = arm != "off"
    ch = rag.retrieve(Q5); f = ans.resolve(Q5)
    blocks = [c.section for c in ch if c.source == "domains/DM/spec.md"]
    lines = [l for l in (f.text_block.splitlines() if f else []) if "Core: Req" in l]
    print(f"Q5 [{arm:16s}] DM spec 块={blocks} | 事实段里 Core: Req 的行数={len(lines)} 变量={[l.split('—')[0].strip(' -') for l in lines]} | 事实段字符数={len(f.text_block) if f else 0}")
