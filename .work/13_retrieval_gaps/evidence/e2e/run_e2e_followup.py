"""D8 端到端的补跑 (同一预算内): ① 首轮被 1600 输出上限截断的题, 按生产的自动续写形状接一轮
(上一轮原文作 assistant 消息 + server.router.CONTINUE_PROMPT 作 user 消息), 拼接后重新判分;
② h2_08 用修后的代码 (属性表覆盖的域撤掉总数核对) 整题重跑, 记录计数闸判定。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/run_e2e_followup.py
"""
import json
import re
from pathlib import Path

import litellm

from eval.heldout_gaps import check as hc
from server.cost import _PRICES  # noqa: PLC2701
from server.grounding import apply_counting_gate
from server.router import CONTINUE_PROMPT
from server.structured_answer import augment_context

OUT = Path(__file__).resolve().parent
MODEL, MAX_OUT = "anthropic/claude-haiku-5-5", 1600
P_IN, P_OUT = _PRICES["claude-haiku-5-5"]
prev = json.loads((OUT / "summary.json").read_text())
items = {it["id"]: it for name in ("heldout_v1.yml", "heldout_v2.yml") for it in hc.load_items(Path(hc.__file__).parent / name)}
answerer = hc.build_answerer()
calls, cost, rows = prev["calls"], prev["cost_usd"], []


def score(it, answer):
    ex = it["expect"]; truth = hc.spec_truth(ex["domain"])
    want = {v for v, a in truth.items() if a[ex["attr"]] == ex["value"]}
    said = {v for v in truth if hc._has_token(answer, v)}
    return len(want), sorted(want - said), sorted(said - want)


def cite_check(answer, sources):
    cites = re.findall(r"\[Source:\s*([^\]]+)\]", answer)
    bad = [x for x in cites if not re.findall(r"[\w./-]+\.md", x) or any(f not in sources for f in re.findall(r"[\w./-]+\.md", x))]
    return len(cites), bad


for r in prev["rows"]:
    if r["finish_reason"] != "length":
        continue
    it = items[r["id"]]
    messages = json.loads((OUT / f"{r['id']}_messages.json").read_text())
    first = json.loads((OUT / f"{r['id']}_response.json").read_text())["raw_answer"]
    assert calls < 40 and cost <= 0.20
    resp = litellm.completion(model=MODEL, max_tokens=MAX_OUT,
                              messages=messages + [{"role": "assistant", "content": first}, {"role": "user", "content": CONTINUE_PROMPT}])
    calls += 1
    u = resp.usage; cost += u.prompt_tokens / 1e6 * P_IN + u.completion_tokens / 1e6 * P_OUT
    full = first + (resp.choices[0].message.content or "")
    facts = answerer.resolve(it["question"])
    answer, viol = apply_counting_gate(full, facts) if facts is not None else (full, [])
    n, missing, extra = score(it, answer)
    nc, bad = cite_check(answer, r["sources"])
    row = {"id": r["id"], "what": "续写一轮", "finish_reason_round2": resp.choices[0].finish_reason, "expect_n": n, "missing": missing,
           "extra": extra, "n_citations": nc, "citations_unmatched": bad, "gate_violations": viol,
           "round2_tokens_in_out": [u.prompt_tokens, u.completion_tokens]}
    (OUT / f"{r['id']}_response_continued.json").write_text(json.dumps({**row, "answer": answer}, ensure_ascii=False, indent=1), encoding="utf-8")
    rows.append(row)
    print(f"{r['id']:6s} 续写后 finish={row['finish_reason_round2']} 期望 {n} 缺 {missing} 多 {len(extra)} | 引用 {nc} 对不上 {len(bad)} | 计数闸违例 {len(viol)}", flush=True)

# ② h2_08 整题重跑 (修后的事实段)
it = items["h2_08"]
rag = hc.build_engine()
from server.config import settings as s  # noqa: E402
from server.rag import RAGEngine  # noqa: E402
rag.prompt_guardrail_enabled, rag.web_search_enabled = s.prompt_guardrail_enabled, False
rag._system_prompt = RAGEngine._build_system_prompt(rag)
chunks = rag.retrieve(it["question"]); facts = answerer.resolve(it["question"])
context = augment_context(facts, rag.format_context(chunks))
messages = rag.build_messages(it["question"], context, None)
(OUT / "h2_08_messages_rerun.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
assert calls < 40 and cost <= 0.20
resp = litellm.completion(model=MODEL, messages=messages, max_tokens=MAX_OUT)
calls += 1
u = resp.usage; cost += u.prompt_tokens / 1e6 * P_IN + u.completion_tokens / 1e6 * P_OUT
raw = resp.choices[0].message.content or ""
answer, viol = apply_counting_gate(raw, facts)
n, missing, extra = score(it, answer)
nc, bad = cite_check(answer, sorted({c.source for c in chunks}))
row = {"id": "h2_08", "what": "修后整题重跑", "finish_reason": resp.choices[0].finish_reason, "expect_n": n, "missing": missing, "extra": extra,
       "n_citations": nc, "citations_unmatched": bad, "gate_violations": viol, "gate_changed_answer": answer != raw,
       "checkable_counts": [[c.subject, c.kind, c.value] for c in facts.checkable_counts]}
(OUT / "h2_08_response_rerun.json").write_text(json.dumps({**row, "answer": answer}, ensure_ascii=False, indent=1), encoding="utf-8")
rows.append(row)
print(f"h2_08  重跑 finish={row['finish_reason']} 期望 {n} 缺 {missing} 多 {len(extra)} | 引用 {nc} 对不上 {len(bad)} | 计数闸违例 {len(viol)} 改写答案 {row['gate_changed_answer']}")
(OUT / "summary_followup.json").write_text(json.dumps({"calls_total": calls, "cost_usd_total": round(cost, 4), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"累计调用 {calls} 次, 累计 {cost:.4f} 美元")
