"""离线回放 (不调模型): 把前三批存档的**真实回答原文** (首轮 28 份 + 续写 4 份 + 两次补跑 6 份) 交给**最终代码**的计数闸再判一遍。
回答是在较早的代码上生成的 (事实段的写法略有不同), 但计数闸只看回答正文与 answerer.resolve(题面) 给出的计数, 所以这是
「现在的计数闸 × 真实回答」的回放, 不是新的端到端。另把闸检查到的每个数字细分: 总数 / 某一组的大小 / 只属于新放行的那几类
(补数、点名各组之和、多属性交集; 即 52e5a71、35e2917 放行的) / 其他 (= 违例)。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/gate_replay_archived.py
"""
import glob
import json
import re
from pathlib import Path

from eval.heldout_gaps import check as hc
from server import grounding
from server.grounding import apply_counting_gate

E = Path(__file__).resolve().parent
answerer = hc.build_answerer()
tot = {"answers": 0, "with_variable_count_check": 0, "violations": 0, "answer_changed": 0,
       "n_total": 0, "n_group_size": 0, "n_new_class_only": 0, "n_other": 0}
detail = []
for f in sorted(glob.glob(str(E / "*_response*.json"))):
    name = Path(f).name
    if name.endswith("_final.json"):
        continue                                   # 第四批是在最终代码上直接跑的, 不属于回放
    r = json.loads(Path(f).read_text())
    q = r.get("question") or json.loads((E / f"{name.split('_response')[0]}_response.json").read_text())["question"]
    raw = r.get("raw_answer")
    if raw is None:                                # 续写 / 补跑的存档只有过闸后的答案; 去掉可能被追加的更正段
        raw = r["answer"].split("\n\n---\n\n" + grounding._CORRECTION_HEADER)[0]
    facts = answerer.resolve(q)
    tot["answers"] += 1
    if facts is None:
        continue
    out, viol = apply_counting_gate(raw, facts)
    tot["violations"] += len(viol)
    tot["answer_changed"] += out != raw
    group_sizes = {int(n) for n in re.findall(r"^  - \S+ — \w+ = [^(]+\((\d+)\):", facts.text_block, re.M)}
    cnts = [c for c in facts.checkable_counts if c.kind == "variables"]
    tot["with_variable_count_check"] += bool(cnts)
    for cc in cnts:
        subj = re.compile(rf"\b{re.escape(cc.subject)}\b", re.IGNORECASE)
        total_stated = not grounding._correct_value_absent(raw, cc.value)
        for sent in grounding._sentences(raw):
            if not subj.search(sent):
                continue
            for m in grounding._INT_RE.finditer(sent):
                n = int(m.group())
                if not grounding._kind_adjacent(sent, m.start(), cc.kind):
                    continue
                cls = ("n_total" if n == cc.value else "n_group_size" if n in group_sizes
                       else "n_new_class_only" if n in cc.also_ok else "n_other")
                tot[cls] += 1
                if cls in ("n_new_class_only", "n_other"):
                    detail.append(f"{name}: {cc.subject} 总数 {cc.value}{' (回答里出现了总数, 闸对这个主题整体跳过)' if total_stated else ''}; "
                                  f"数字 {n} = {cls}; 句子: {sent.strip()[:150]}")
    if viol:
        detail.append(f"{name}: 违例 {viol}")
print(json.dumps(tot, ensure_ascii=False))
for d in detail:
    print("  ", d)
