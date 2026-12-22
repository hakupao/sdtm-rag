"""把独立出题人的 JSON (答案文件 + 标题 + 逐字原文) 机械地转成 heldout_v2.yml (规则见 PREREG_stage2.md 第 5 节)。
A / B / D 类: 在索引里找 source == answer_file 且正文 (空白归一后) 含 answer_quote 的块 -> chunk_id_any / no_attr_table。
C 类: attr_filter (期望集由 heldout_check.py 运行时对 spec.md 独立解析并核对)。找不到引文的题不写入, 列在 stdout。
不改题面, 不换期望位置。用法: .venv/bin/python .work/13_retrieval_gaps/heldout/build_v2.py <author.json> <out.yml>
"""
import json
import re
import sys

import chromadb
import yaml

from server.config import settings as s

norm = lambda t: re.sub(r"\s+", " ", t).strip()
col = chromadb.PersistentClient(path=str(s.chroma_dir)).get_collection(s.collection_name)
src = json.load(open(sys.argv[1], encoding="utf-8"))
GROUP = {"A": "v2_usage_not_ch04", "B": "v2_f1_ch04", "C": "v2_f2", "D": "v2_no_table"}
items, bad, noquote = [], [], []
for q in src:
    base = {"id": q["id"], "group": GROUP[q["class"]], "lang": q["lang"], "question": q["question"]}
    ids = []
    if q["class"] != "C" or q.get("answer_quote"):
        got = col.get(where={"source": q["answer_file"]}, include=["documents"])
        ids = sorted(i for i, d in zip(got["ids"], got["documents"]) if norm(q["answer_quote"]) in norm(d))
    if q["class"] == "C":
        items.append({**base, "kind": "attr_filter",
                      "expect": {"domain": q["domain"], "attr": q["attr"], "value": q["value"], "expect_vars": q["expect_vars"]}})
    elif q["class"] == "D":
        # D 类的过闸条件只看事实段 (no_attr_table), 答案块只作观察: 引文不在任何块里时 chunk_ids 留空, 题目照留。
        # 域: 出题人给了就用; 否则取答案文件所在的域目录; 再否则取题面里第一个是已知域码的大写词 (派单格式没要求 D 类填 domain)。
        dom = q.get("domain") or (re.match(r"domains/([A-Z]+)/", q["answer_file"]) or [None, None])[1]
        if not dom:
            known = {d.name for d in (s.kb_root / "domains").iterdir() if d.is_dir()}
            dom = next((t for t in re.findall(r"[A-Z][A-Z0-9]+", q["question"]) if t in known), None)
        if not dom:
            bad.append((q["id"], "D 类题认不出域", 0)); continue
        if not ids:
            noquote.append(q["id"])
        items.append({**base, "kind": "no_attr_table", "expect": {"domain": dom, "chunk_ids": ids}})
    elif not ids:
        bad.append((q["id"], q["answer_file"], len(got["ids"])))
    else:
        items.append({**base, "kind": "chunk_id_any", "expect": {"chunk_ids": ids}})
HEADER = """# 13_retrieval_gaps 留出题 v2 —— 独立出题人 (scientist 类 subagent, 不看实现与候选设计, 只读 knowledge_base/) 出题,
# 由 build_v2.py 从 heldout_v2_author.json 机械转换 (不改题面、不换期望位置)。判定规则: PREREG_stage2.md 第 5 节。
# 派单原文: evidence/subagent_prompts/step_2.1_heldout_v2_author.md。冻结于首次运行之前。
# group: v2_usage_not_ch04 = A 类 (带 -- 记号的用法题, 答案不在第 4 章; D2 对照题); v2_f1_ch04 = B 类 (答案在第 4 章);
#        v2_f2 = C 类 (按属性筛选, 中 / 日文, 题面不出现列名与取值缩写); v2_no_table = D 类 (不该触发属性表)。
"""
with open(sys.argv[2], "w", encoding="utf-8") as f:
    f.write(HEADER)
    yaml.safe_dump(items, f, allow_unicode=True, sort_keys=False, width=1000)
print(f"写入 {len(items)} 题; 引文在索引里找不到而剔除的 {len(bad)} 题: {bad}; D 类里引文不在任何块里 (答案块观察项留空) 的: {noquote}")
