"""D8 端到端的第四批 (协调方 2026-12-22 追加): 在**最终产品代码**上对着真实回答跑一遍计数闸现在的形态。
`52e5a71`、`35e2917` 放宽了计数闸的允许值 (补数、点名各组之和、多属性交集), 之前的端到端都早于这两个提交。

路径与前三批相同: 本机、公开档的答题路径 (retrieve → answerer.resolve → format_context → augment_context →
build_messages → Haiku 5.5, 单轮输出上限 1600; 被截断时按生产的自动续写形状接一轮) → 计数闸。
题目 (都出自留出题; 不含抽检 5 题, 不含任务点名的两处原始现象):
  h2_08  当初被追加「更正」的那一道 (EX, Role = Timing)
  h2_03  回答里通常会带其他分组的计数 (SC, Core = Perm; 中文)
  C09    同上 (DV, Core = Perm; 日文)
  D05    D 类: 提到域与属性词, 但问的是一个具体变量, 不该出属性表
  B03    F-1: 决定选 Ex(3) 的那一道
每题看四样: 期望变量是否列全; 计数闸判定 (0 违例、答案没有被改写); 引用是否对得上来源列表 (文件级 + 指明变量小节的细到块);
D 类题的事实段里没有属性表。另记: 计数闸实际检查到的数字各属于哪一类 (总数 / 允许的其他计数 / 其他)。
预算闸: 本批最多 8 次调用、0.05 美元, 超了就停。key 由 server.config 从 .env 载入, 本脚本不读不印。

补充 (同一批的第二次运行): 头 5 道跑完后发现 h2_03 / C09 是中 / 日文题, 事实段里没有「域变量总数」这条核对 (那一行只对含 domain / sdtm
的英文题面出), 计数闸在这两题上无事可做; h2_08 回答里的 12 是普通的分组大小。也就是说新放行的那几类计数还没有被真实回答碰到。
于是用剩下的 3 次调用补 3 道**有总数核对**、且目标组的补数不等于任何单组大小的英文留出题:
  h2_11 (SV, Req 4 / 16, 补数 12 = Exp + Perm)、h2_04 (SC, Perm 16 / 24, 补数 8 = Req + Exp)、h2_01 (PR, Exp 1 / 45, 补数 44)。
模型说不说补数由不得我; 多属性交集在留出题里没有对应的题面 (没有一道题同时按两个属性筛)。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/run_e2e_final_code.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import litellm

from eval.heldout_gaps import check as hc
from server import grounding
from server.config import settings as s
from server.cost import _PRICES  # noqa: PLC2701
from server.grounding import apply_counting_gate
from server.rag import RAGEngine
from server.router import CONTINUE_PROMPT
from server.structured_answer import augment_context

OUT = Path(__file__).resolve().parent
MODEL, MAX_OUT = "anthropic/claude-haiku-5-5", 1600
P_IN, P_OUT = _PRICES["claude-haiku-5-5"]
MAX_CALLS, MAX_COST = 8, 0.05
IDS = sys.argv[1:] or ["h2_08", "h2_03", "C09", "D05", "B03"]   # 第二次运行: h2_11 h2_04 h2_01 (见文件头的补充说明)
CODE = "35e2917"
PATHS = ["server", "eval/run_eval.py", "eval/heldout_gaps", "eval/prod_wirein"]

# 自证: 现在磁盘上的产品代码就是 CODE 那个提交的
if subprocess.run(["git", "diff", "--quiet", CODE, "--", *PATHS]).returncode != 0:
    sys.exit(f"磁盘上的产品代码与 {CODE} 不一致, 拒跑")
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()

items = {it["id"]: it for name in ("heldout_v1.yml", "heldout_v2.yml") for it in hc.load_items(Path(hc.__file__).parent / name)}
rag = hc.build_engine()
rag.prompt_guardrail_enabled, rag.web_search_enabled = s.prompt_guardrail_enabled, False   # 公开档: 护栏规则开, 联网规则关
rag._system_prompt = RAGEngine._build_system_prompt(rag)
answerer = hc.build_answerer()
assert rag.spec_seat_by_ask and rag.generic_var_usage_inject and s.domain_attribute_facts_enabled, "三个开关没有全开"
calls, cost, rows = 0, 0.0, []
_prev = OUT / "summary_final.json"
if _prev.exists():                                 # 同一批的第二次运行: 预算与结果接着上一次算
    _p = json.loads(_prev.read_text())
    calls, cost, rows = _p["calls"], _p["cost_usd"], _p["rows"]


def ask(messages):
    global calls, cost
    if calls >= MAX_CALLS or cost > MAX_COST:
        sys.exit(f"预算闸: calls={calls} cost={cost:.4f}, 停; 已完成 {[r['id'] for r in rows]}")
    resp = litellm.completion(model=MODEL, messages=messages, max_tokens=MAX_OUT)
    calls += 1
    u = resp.usage
    cost += u.prompt_tokens / 1e6 * P_IN + u.completion_tokens / 1e6 * P_OUT
    return resp.choices[0].message.content or "", resp.choices[0].finish_reason, [u.prompt_tokens, u.completion_tokens]


def gate_numbers(answer, facts):
    """计数闸对「变量数」这一类实际会检查到的数字 (与 grounding._wrong_count_in_answer 同一套句子切分与邻近判定)。"""
    out = []
    for cc in (facts.checkable_counts if facts else []):
        if cc.kind != "variables":
            continue
        subj = re.compile(rf"\b{re.escape(cc.subject)}\b", re.IGNORECASE)
        for sent in grounding._sentences(answer):
            if not subj.search(sent):
                continue
            for m in grounding._INT_RE.finditer(sent):
                n = int(m.group())
                if grounding._kind_adjacent(sent, m.start(), cc.kind):
                    cls = "总数" if n == cc.value else "允许的其他计数" if n in cc.also_ok else "其他"
                    out.append({"subject": cc.subject, "n": n, "class": cls, "sentence": sent.strip()[:160]})
    return out


for qid in IDS:
    it = items[qid]
    q = it["question"]
    chunks = rag.retrieve(q)
    facts = answerer.resolve(q)
    facts_text = "" if facts is None else facts.text_block
    context = rag.format_context(chunks)
    if facts is not None:
        context = augment_context(facts, context)
    messages = rag.build_messages(q, context, None)
    (OUT / f"{qid}_messages_final.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
    raw, finish, tok = ask(messages)
    rounds, toks = 1, [tok]
    if finish in ("length", "max_tokens"):
        more, finish, tok = ask(messages + [{"role": "assistant", "content": raw}, {"role": "user", "content": CONTINUE_PROMPT}])
        raw += more
        rounds += 1
        toks.append(tok)
    answer, viol = apply_counting_gate(raw, facts) if facts is not None else (raw, [])
    blocks = {(c.source, c.section) for c in chunks}
    files = {c.source for c in chunks}
    cites = re.findall(r"\[Source:\s*([^\]]+)\]", answer)
    bad_file = [c for c in cites if not re.findall(r"[\w./-]+\.md", c) or any(f not in files for f in re.findall(r"[\w./-]+\.md", c))]
    var_cites = [(m.group(1), m.group(2)) for c in cites
                 for m in re.finditer(r"domains/([A-Z]+)/spec\.md\s*(?:--|—|–|-|,|，|：|:)\s*([A-Z][A-Z0-9]+)(?![a-z])", c)]
    bad_block = [f"{d}:{v}" for d, v in var_cites if (f"domains/{d}/spec.md", v) not in blocks]
    row = {"id": qid, "kind": it["kind"], "question": q, "code_commit": CODE, "head": head, "rounds": rounds, "finish_reason": finish,
           "tokens_in_out": toks, "has_facts": facts is not None, "facts_has_attr_table": "variables grouped by" in facts_text,
           "checkable_counts": [[c.subject, c.kind, c.value, list(c.also_ok)] for c in (facts.checkable_counts if facts else [])],
           "gate_violations": viol, "gate_changed_answer": answer != raw, "gate_numbers": gate_numbers(raw, facts),
           "n_citations": len(cites), "citations_file_unmatched": bad_file, "n_var_section_citations": len(var_cites),
           "citations_block_unmatched": bad_block, "sources": sorted(files),
           "top15": [{"chunk_id": c.chunk_id, "section": c.section, "via_lookup": c.via_lookup} for c in chunks]}
    if it["kind"] == "attr_filter":
        ex = it["expect"]
        truth = hc.spec_truth(ex["domain"])
        want = {v for v, a in truth.items() if a[ex["attr"]] == ex["value"]}
        said = {v for v in truth if hc._has_token(answer, v)}
        row.update(expect_n=len(want), missing=sorted(want - said), extra=sorted(said - want))
        four = f"期望 {len(want)} 缺 {row['missing']} 多 {len(row['extra'])}"
    else:
        green, detail = hc.check(it, chunks, facts_text)
        row.update(heldout_green=green, heldout_detail=detail)
        four = f"留出题判定 {'绿' if green else '红'}: {detail[-70:]}"
    (OUT / f"{qid}_response_final.json").write_text(json.dumps({**row, "answer": answer, "raw_answer": raw, "facts_text": facts_text},
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    rows.append(row)
    print(f"{qid:6s} 轮数 {rounds} finish={finish} | {four} | 计数闸违例 {len(viol)} 改写 {row['gate_changed_answer']} "
          f"检查到的数字 {[(g['n'], g['class']) for g in row['gate_numbers']]} | 引用 {len(cites)} 文件对不上 {len(bad_file)} "
          f"指明变量小节 {len(var_cites)} 块对不上 {len(bad_block)} | 事实段有属性表 {row['facts_has_attr_table']}", flush=True)
(OUT / "summary_final.json").write_text(json.dumps({"model": MODEL, "code_commit": CODE, "head": head, "calls": calls, "cost_usd": round(cost, 4),
                                                    "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"本批调用 {calls} 次, 合计 {cost:.4f} 美元 (产品代码 {CODE}, HEAD {head})")
