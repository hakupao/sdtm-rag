"""把选中的两道新题、期望依据、7 道题的完整题面和提问顺序写成冻结文件 questions.json。
原题从 audit_input_haiku_20261129.md 逐字取, 并与预登记 (audit_matrix.md) 里抄的题面核对; 新题从出题人回报的 JSON 逐字取, 选中的编号从选题输出里取。
用法 (仓根): .venv/bin/python <本文件> <用法题的轮次> <筛选题的轮次>   (已存在就拒绝覆盖)"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; EV = HERE.parent
out = HERE / "questions.json"
if out.exists(): sys.exit("questions.json 已存在, 不覆盖")
old = dict(re.findall(r"^## (Q\d)\n\n\*\*问题\*\*：(.+)$", (EV / "audit_input_haiku_20261129.md").read_text(encoding="utf-8"), re.M))
assert sorted(old) == ["Q1", "Q2", "Q3", "Q4", "Q5"]
matrix = (EV / "audit_matrix.md").read_text(encoding="utf-8"); prereg = matrix[matrix.index("## 3.5 规则 A 抽检 第三次 —— 预登记"):]
for k in ("Q1", "Q3", "Q4"): assert f"   - 第 {k[1]} 题: `{old[k]}`" in prereg, k
for k in ("Q2", "Q5"): assert f"「{old[k]}」" in prereg, k


def picked(cls, rnd):
    sel = (HERE / f"author/round{rnd}_selection.txt").read_text(encoding="utf-8")
    pid = re.search(rf"^选中: .*'{cls}': '(\w+)'", sel, re.M).group(1)
    c = next(c for c in json.loads((HERE / f"author/round{rnd}_candidates.json").read_text(encoding="utf-8")) if c["id"] == pid)
    return pid, c


rows = []
a_id, a = picked("A", sys.argv[1]); b_id, b = picked("B", sys.argv[2])
basis = lambda c: {k: c[k] for k in ("answer_file", "answer_heading", "quotes", "answer", "domain", "attribute", "value", "variables") if k in c}
for qid, scored, origin, text, extra in (
        ("q1", True, "原第 1 题", old["Q1"], None), ("q2", True, f"新第 2 题 = 候选 {a_id} (第 {sys.argv[1]} 轮)", a["question"], basis(a)),
        ("q3", True, "原第 3 题", old["Q3"], None), ("q4", True, "原第 4 题", old["Q4"], None),
        ("q5", True, f"新第 5 题 = 候选 {b_id} (第 {sys.argv[2]} 轮)", b["question"], basis(b)),
        ("obs2", False, "原第 2 题, 只作观察", old["Q2"], None), ("obs5", False, "原第 5 题, 只作观察", old["Q5"], None)):
    rows.append({"id": qid, "scored": scored, "origin": origin, "question": text, **({"expected_basis": extra} if extra else {})})
doc = {
    "about": "3.5 规则 A 抽检第三次的冻结题目 (Claude Haiku 5.5, 公开站免费档)。提交本文件的那个提交就是冻结点; 之后不改。规则: ../audit_matrix.md「第三次 —— 预登记」与它后面的「补记 2026-12-23」; 选题过程: SELECTION_RULES.md 与 author/。",
    "kb": "kb-2026.11.28",
    "order": "按 questions 的顺序逐题问: 先计分的 5 题 (按题号), 再观察的 2 题。预登记没有规定顺序, 这是执行者定的。",
    "ask": "ask_public.py; 每题一个全新的浏览器上下文, 只问一次, 不重新生成, 不挑答案; 存原始事件流、回答、来源、结束事件。",
    "retry": "只有 http_error (非 200) 与 stream_cut (200, 但事件流没有 done 也没有 error 就断了) 可以重问一次, 两次都存。流里出现 error 事件 (stream_error) 预登记没有写到: 停下, 报协调方, 不自己决定。页面没有准备好、请求没有发出去的, 不算问过。",
    "expected_basis_note": "期望依据是出题人写的, 由脚本核对过原文与变量清单。判定以知识库原文为准, 不以参考答案的措辞为准; 答非所问、漏答不计入判据 (第一节统一口径第 3 条)。",
    "questions": rows,
}
out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for r in rows: print(r["id"], "计分" if r["scored"] else "观察", "|", r["origin"], "|", r["question"])
