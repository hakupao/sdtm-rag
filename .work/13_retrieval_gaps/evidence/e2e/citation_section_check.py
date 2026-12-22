"""端到端回答的引用核对细到「文件 + 小节」(离线, 不调模型): 条件 2 写的是「对上来源列表里的某一项」, 来源列表是按块 (带小节) 显示的。
对每条引用了 domains/<域>/spec.md 且指明了变量小节的 [Source: …], 看 (文件, 该变量的块) 是否在该题的 15 块里。
另数: 同时含「structured facts / 结构化事实 / 構造化ファクト」字样与 .md 路径的引用 (抽检记下的 F-7 形态)。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/e2e/citation_section_check.py
"""
import glob
import json
import re
from pathlib import Path

import chromadb

from server.config import settings as s

E = Path(__file__).resolve().parent
col = chromadb.PersistentClient(path=str(s.chroma_dir)).get_collection(s.collection_name)
FACTS = re.compile(r"structured\s+facts|结构化事实|構造化ファクト", re.I)
tot = {"answers": 0, "cites": 0, "spec_cites": 0, "spec_with_var": 0, "var_block_missing": 0, "facts_with_path": 0, "facts_without_path": 0}
rows = []
for f in sorted(glob.glob(str(E / "*_response*.json"))):
    r = json.loads(Path(f).read_text())
    name = Path(f).name
    base = name.split("_response")[0]
    top15 = r.get("top15") or json.loads((E / f"{base}_response.json").read_text()).get("top15") or []
    if name.endswith("_after_review.json") or name.endswith("_rerun.json"):
        continue  # 这两批没有存 top15 (检索是当场重跑的), 只核首轮与续写
    got = col.get(ids=top15, include=["metadatas"])
    blocks = {(m.get("source"), m.get("section")) for m in got["metadatas"]}
    tot["answers"] += 1
    miss_here = []
    for c in re.findall(r"\[Source:\s*([^\]]+)\]", r["answer"]):
        tot["cites"] += 1
        if FACTS.search(c):
            tot["facts_with_path" if ".md" in c else "facts_without_path"] += 1
        for m in re.finditer(r"domains/([A-Z]+)/spec\.md(?:\s*(?:--|—|–|-|,|，|：|:)\s*([A-Z][A-Z0-9]+)(?![a-z]))?", c):
            tot["spec_cites"] += 1
            dom, var = m.group(1), m.group(2)
            if var:
                tot["spec_with_var"] += 1
                if (f"domains/{dom}/spec.md", var) not in blocks:
                    tot["var_block_missing"] += 1
                    miss_here.append(f"{dom}:{var}")
    if miss_here:
        rows.append((name, miss_here))
print(json.dumps(tot, ensure_ascii=False))
for name, miss in rows:
    print(f"  {name}: 引了变量小节但该块不在 15 席里 -> {miss}")
