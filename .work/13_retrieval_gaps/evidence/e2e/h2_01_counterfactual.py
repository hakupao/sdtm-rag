"""h2_01 在最终代码上的真实回答里有一句「The other 44 PR variables are Req … or Perm」。44 是 Exp 组的补数 (45 − 1), 不是任何单组的大小
(PR: Req 5 / Exp 1 / Perm 39)。这里离线对照: 同一份回答, 允许值只放单组大小 (`fba6d26` 的做法) 时计数闸怎么判, 现在的允许值又怎么判。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/h2_01_counterfactual.py"""
import json
from pathlib import Path

from eval.heldout_gaps import check as hc
from server.grounding import apply_counting_gate
from server.structured_answer import CheckableCount, StructuredFacts

r = json.loads((Path(__file__).resolve().parent / "h2_01_response_final.json").read_text())
raw = r["raw_answer"]
now = hc.build_answerer().resolve(r["question"])
pr = next(c for c in now.checkable_counts if (c.subject, c.kind) == ("PR", "variables"))
print("现在的允许值:", pr.also_ok, "->", apply_counting_gate(raw, now)[1])
old = StructuredFacts(text_block=now.text_block, checkable_counts=[CheckableCount("PR", "variables", 45, also_ok=(1, 5, 39))])
out, viol = apply_counting_gate(raw, old)
print("只放单组大小 (1, 5, 39):", viol, "| 答案被追加更正:", out != raw)
none = StructuredFacts(text_block=now.text_block, checkable_counts=[CheckableCount("PR", "variables", 45)])
print("不放任何其他计数 (改动前 main 的闸):", apply_counting_gate(raw, none)[1])
