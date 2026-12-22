"""D8 端到端的第三次补跑: 独立代码审查之后事实段的格式有两处变化 (分组行带域名; 各组大小交给计数闸而不撤总数核对)。
挑 5 道 F-2 题在最终代码上各重答一次 (含首轮触发过计数闸的 h2_08), 判法同 run_e2e.py。仍在 40 次 / 0.20 美元之内。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/run_e2e_after_review.py
"""
import json
import re
from pathlib import Path

import litellm

from eval.heldout_gaps import check as hc
from server.config import settings as s
from server.cost import _PRICES  # noqa: PLC2701
from server.grounding import apply_counting_gate
from server.rag import RAGEngine
from server.structured_answer import augment_context

OUT = Path(__file__).resolve().parent
MODEL, MAX_OUT = "anthropic/claude-haiku-5-5", 1600
P_IN, P_OUT = _PRICES["claude-haiku-5-5"]
IDS = ["h2_08", "h2_03", "h2_12", "C06", "C10"]
prev = json.loads((OUT / "summary_followup.json").read_text())
calls, cost = prev["calls_total"], prev["cost_usd_total"]
items = {it["id"]: it for name in ("heldout_v1.yml", "heldout_v2.yml") for it in hc.load_items(Path(hc.__file__).parent / name)}
rag = hc.build_engine()
rag.prompt_guardrail_enabled, rag.web_search_enabled = s.prompt_guardrail_enabled, False
rag._system_prompt = RAGEngine._build_system_prompt(rag)
answerer = hc.build_answerer()
rows = []
for qid in IDS:
    it = items[qid]
    chunks = rag.retrieve(it["question"]); facts = answerer.resolve(it["question"])
    messages = rag.build_messages(it["question"], augment_context(facts, rag.format_context(chunks)), None)
    (OUT / f"{qid}_messages_after_review.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
    assert calls < 40 and cost <= 0.20
    resp = litellm.completion(model=MODEL, messages=messages, max_tokens=MAX_OUT)
    calls += 1
    u = resp.usage; cost += u.prompt_tokens / 1e6 * P_IN + u.completion_tokens / 1e6 * P_OUT
    raw = resp.choices[0].message.content or ""
    answer, viol = apply_counting_gate(raw, facts)
    ex = it["expect"]; truth = hc.spec_truth(ex["domain"])
    want = {v for v, a in truth.items() if a[ex["attr"]] == ex["value"]}
    said = {v for v in truth if hc._has_token(answer, v)}
    sources = sorted({c.source for c in chunks})
    cites = re.findall(r"\[Source:\s*([^\]]+)\]", answer)
    bad = [x for x in cites if not re.findall(r"[\w./-]+\.md", x) or any(f not in sources for f in re.findall(r"[\w./-]+\.md", x))]
    row = {"id": qid, "finish_reason": resp.choices[0].finish_reason, "expect_n": len(want), "missing": sorted(want - said),
           "extra": sorted(said - want), "n_citations": len(cites), "citations_unmatched": bad, "gate_violations": viol,
           "gate_changed_answer": answer != raw, "checkable_counts": [[c.subject, c.kind, c.value, list(c.also_ok)] for c in facts.checkable_counts],
           "dm_spec_seats": [c.section for c in chunks if c.via_lookup and c.source == f"domains/{ex['domain']}/spec.md"]}
    (OUT / f"{qid}_response_after_review.json").write_text(json.dumps({**row, "answer": answer}, ensure_ascii=False, indent=1), encoding="utf-8")
    rows.append(row)
    print(f"{qid:6s} finish={row['finish_reason']} 期望 {len(want)} 缺 {row['missing']} 多 {len(row['extra'])} | 引用 {len(cites)} 对不上 {len(bad)} "
          f"| 计数闸违例 {len(viol)} | 规格席位 {row['dm_spec_seats']}", flush=True)
(OUT / "summary_after_review.json").write_text(json.dumps({"calls_total": calls, "cost_usd_total": round(cost, 4), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"累计调用 {calls} 次, 累计 {cost:.4f} 美元")
