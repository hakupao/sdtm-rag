"""D8 端到端: 本机按公开档的答题路径 (server/router.py ask 的公开路径: retrieve → answerer.resolve → format_context →
augment_context → build_messages → 答题模型 → 计数闸) 跑留出题, 模型 Haiku 5.5, 单轮输出上限 1600 (公开档的值)。
不用抽检 5 题。存档: 每题发给模型的完整 messages (含事实段)、原始回答、用量、计数闸判定。
判分 (机械): F-2 题 = 回答里出现的本域变量名 对 期望集; 引用 = 回答里每个 [Source: …] 的文件能否对上该题来源列表里的文件。
key 由 server.config 从 .env 载入环境, 本脚本不读不印。预算闸: 调用数 > 40 或累计费用 > 0.20 美元即停。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/run_e2e.py
"""
import json
import re
import sys
from pathlib import Path

import litellm

from eval.heldout_gaps import check as hc
from server.config import settings as s
from server.cost import _PRICES  # noqa: PLC2701  固定价目 (每百万 token 美元)
from server.grounding import apply_counting_gate
from server.structured_answer import augment_context

OUT = Path(__file__).resolve().parent
MODEL, MAX_OUT = "anthropic/claude-haiku-5-5", 1600
P_IN, P_OUT = _PRICES["claude-haiku-5-5"]
F1_IDS = {"h1_13", "B03", "B05", "A01", "A03"}

rag = hc.build_engine()
# 公开档的 system prompt: 护栏规则开, 联网规则关
from server.rag import RAGEngine  # noqa: E402
rag.prompt_guardrail_enabled, rag.web_search_enabled = s.prompt_guardrail_enabled, False
rag._system_prompt = RAGEngine._build_system_prompt(rag)
answerer = hc.build_answerer()
items = [it for name in ("heldout_v1.yml", "heldout_v2.yml") for it in hc.load_items(Path(hc.__file__).parent / name)
         if it["kind"] == "attr_filter" or it["id"] in F1_IDS]
print(f"{len(items)} 题; 模型 {MODEL}; 单价 in/out = {P_IN}/{P_OUT} 美元每百万 token", flush=True)
rows, calls, cost = [], 0, 0.0
for it in items:
    q = it["question"]
    chunks = rag.retrieve(q)
    facts = answerer.resolve(q)
    context = rag.format_context(chunks)
    if facts is not None:
        context = augment_context(facts, context)
    messages = rag.build_messages(q, context, None)
    (OUT / f"{it['id']}_messages.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
    if calls >= 40 or cost > 0.20:
        sys.exit(f"预算闸: calls={calls} cost={cost:.4f}, 停")
    resp = litellm.completion(model=MODEL, messages=messages, max_tokens=MAX_OUT)
    calls += 1
    raw = resp.choices[0].message.content or ""
    u = resp.usage
    c = u.prompt_tokens / 1e6 * P_IN + u.completion_tokens / 1e6 * P_OUT
    cost += c
    answer, violations = apply_counting_gate(raw, facts) if facts is not None else (raw, [])
    sources = sorted({ch.source for ch in chunks})
    cites = re.findall(r"\[Source:\s*([^\]]+)\]", answer)
    cited_files = [re.findall(r"[\w./-]+\.md", x) for x in cites]
    unmatched = [x for x, fs in zip(cites, cited_files) if not fs or any(f not in sources for f in fs)]
    row = {"id": it["id"], "kind": it["kind"], "question": q, "finish_reason": resp.choices[0].finish_reason,
           "prompt_tokens": u.prompt_tokens, "completion_tokens": u.completion_tokens, "cost_usd": round(c, 5),
           "has_facts": facts is not None, "gate_violations": violations, "gate_changed_answer": answer != raw,
           "n_citations": len(cites), "citations_unmatched": unmatched, "sources": sources,
           "top15": [ch.chunk_id for ch in chunks]}
    if it["kind"] == "attr_filter":
        ex = it["expect"]
        truth = hc.spec_truth(ex["domain"])
        want = {v for v, a in truth.items() if a[ex["attr"]] == ex["value"]}
        said = {v for v in truth if hc._has_token(answer, v)}
        row.update(expect_n=len(want), said_expected=len(want & said), missing=sorted(want - said), extra=sorted(said - want))
    else:
        green, detail = hc.check(it, chunks, "" if facts is None else facts.text_block)
        row.update(retrieval_green=green, retrieval_detail=detail)
    (OUT / f"{it['id']}_response.json").write_text(json.dumps({**row, "answer": answer, "raw_answer": raw}, ensure_ascii=False, indent=1), encoding="utf-8")
    rows.append(row)
    print(f"{it['id']:6s} finish={row['finish_reason']:6s} in/out={u.prompt_tokens}/{u.completion_tokens} "
          f"{'期望 %d 说到 %d 缺 %s 多 %d' % (row['expect_n'], row['said_expected'], row['missing'], len(row['extra'])) if 'expect_n' in row else row['retrieval_detail'][-28:]} "
          f"| 引用 {row['n_citations']} 对不上 {len(unmatched)} | 计数闸违例 {len(violations)}", flush=True)
(OUT / "summary.json").write_text(json.dumps({"model": MODEL, "calls": calls, "cost_usd": round(cost, 4), "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"调用 {calls} 次, 合计 {cost:.4f} 美元")
