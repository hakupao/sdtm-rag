"""study 集合在旧库 / 候选库里是不是同一份向量; 再各开 N 个新进程, 看同一题的近似检索命中波动。只打印计数与散列 (题面、OID 不打印)。
用法 (经 launch.py): study_probe.py <kbnext 目录> <题号> <进程数>"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import chromadb
import numpy as np

W, qid = Path(sys.argv[1]), sys.argv[2]
D = {"old": W / "D_priv/chroma", "new": next((W / "D_priv").glob("chroma_cand_*")), "ctl": W / "D_ctl/chroma"}
if len(sys.argv) == 5:      # 子进程: 一个库、一次查询
    from eval.run_eval import load_test_set
    q = next(x for x in load_test_set("data/study/st01/eval/test_set_study_v2.yml") if x["id"] == qid)
    v = json.loads((W / "out/qvec_study.json").read_text())[hashlib.sha256(q["question"].encode()).hexdigest()]
    c = chromadb.PersistentClient(path=str(D[sys.argv[4]])).get_collection("study_st01")
    print(hashlib.sha256("|".join(c.query(query_embeddings=[v], n_results=30, include=[])["ids"][0]).encode()).hexdigest()[:8])
    sys.exit()
for a, d in D.items():
    for col in ("study_st01", *sorted(x.name for x in chromadb.PersistentClient(path=str(d)).list_collections() if x.name not in ("study_st01", "sdtm_kb_v1"))):
        g = chromadb.PersistentClient(path=str(d)).get_collection(col).get(include=["embeddings", "documents"])
        o = np.argsort(np.array(g["ids"]))
        h = hashlib.sha256(np.asarray(g["embeddings"], dtype=np.float32)[o].tobytes() + "".join(g["ids"][i] + g["documents"][i] for i in o).encode()).hexdigest()[:16]
        print(a, "study 集合", len(o), "块, 向量 + 正文散列", h)
for a in D:
    r = [subprocess.run([sys.executable, __file__, str(W), qid, sys.argv[3], a], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1] for _ in range(int(sys.argv[3]))]
    print(a, "各进程 top30 列表散列的分布", {x: r.count(x) for x in sorted(set(r))})
