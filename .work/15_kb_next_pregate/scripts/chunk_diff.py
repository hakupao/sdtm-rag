"""不经过向量库: 对新旧两份知识库各切一遍块, 比正文 / 元数据。再按 id 与两个向量库里存的正文对照 (判据 J5)。
用法 (经 launch.py, 在 priv_new 目录里跑): chunk_diff.py <kbnext 目录> <输出 json>"""
import json
import sys
from pathlib import Path

import chromadb

import scripts.ingest as g

W, out = Path(sys.argv[1]), Path(sys.argv[2])


def cut(kb: Path) -> dict:
    g.KB_ROOT = kb
    chunks, per, _ = g.collect_chunks()
    return {f"{Path(c.source).relative_to(kb).as_posix()}#{c.chunk_index}":
            (c.text, json.dumps(g._coerce_metadata({**c.to_metadata(), "source": ""}), sort_keys=True), c.section, c.chunk_size_tokens or 0)
            for c in chunks}, per


def stored(d: Path) -> dict:
    got = chromadb.PersistentClient(path=str(d)).get_collection("sdtm_kb_v1").get(include=["documents"])
    return dict(zip(got["ids"], got["documents"]))


import hashlib  # noqa: E402

(o, po), (n, pn) = cut(W / "kb_old" / "knowledge_base"), cut(W / "kb_new" / "knowledge_base")
changed = sorted(k for k in o.keys() & n.keys() if o[k][0] != n[k][0])
meta_only = sorted(k for k in o.keys() & n.keys() if o[k][0] == n[k][0] and
                   {a: b for a, b in json.loads(o[k][1]).items() if a not in ("kb_commit_sha", "ingested_at", "content_hash")} !=
                   {a: b for a, b in json.loads(n[k][1]).items() if a not in ("kb_commit_sha", "ingested_at", "content_hash")})
cand = next((W / "D_priv").glob("chroma_cand_*"))
so, sn = stored(W / "D_priv" / "chroma"), stored(cand)
db_changed = sorted(k for k in so.keys() & sn.keys() if so[k] != sn[k])
rep = {"n_old": len(o), "n_new": len(n), "per_type_old": po, "per_type_new": pn, "added": sorted(n.keys() - o.keys()), "removed": sorted(o.keys() - n.keys()),
       "text_changed": changed, "sections": {k: n[k][2] for k in changed}, "metadata_only_changed": meta_only,
       "tokens_old": sum(v[3] for v in o.values()), "tokens_new": sum(v[3] for v in n.values()),
       "tokens_changed_old_new": [sum(o[k][3] for k in changed), sum(n[k][3] for k in changed)],
       "db_ids_equal": so.keys() == sn.keys(), "db_changed_equals_cut_changed": db_changed == changed,
       "db_old_equals_cut_old": all(so.get(k) == v[0] for k, v in o.items()) and len(so) == len(o),
       "db_new_equals_cut_new": all(sn.get(k) == v[0] for k, v in n.items()) and len(sn) == len(n),
       "old_text_sha": hashlib.sha256("".join(o[k][0] for k in sorted(o)).encode()).hexdigest()[:16]}
out.write_text(json.dumps(rep, ensure_ascii=False, indent=1))
print(json.dumps({k: (v if not isinstance(v, (list, dict)) or len(v) < 9 else len(v)) for k, v in rep.items()}, ensure_ascii=False, indent=1))
