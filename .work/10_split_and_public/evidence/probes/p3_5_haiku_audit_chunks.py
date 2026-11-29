"""3.5 规则 A 抽检 (Haiku 5.5, 5 题) —— 只读探针。

用法 (仓根):
  .venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py list
  .venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py show 'domains/AE/spec.md#26' ...
  .venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py facts

list  : 从抽检输入文件读每题 15 个 chunk_id, 逐个在本机 chroma (sdtm_kb_v1) 里取小节名与正文,
        并核对正文是否逐字出现在 KB 文件里 (去掉切块器加的前缀行后比对)。
show  : 打印指定 chunk 的小节名与正文。
facts : 用本机 data/meta/meta.yaml 确定性复算每题的「结构化事实」块 (不调用任何模型)。

只读: sqlite 以 mode=ro 打开, 不经 chromadb 客户端, 不写任何索引文件。
局限: 读的是本机 data/chroma, 不是线上公开站的索引; 两者同为 kb-2026.11.28 构建
      (本机新鲜度: `.venv/bin/python -m scripts.check_index_freshness`)。
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
KB = ROOT / "vendor/sdtm-pedia/knowledge_base"
INPUT = Path(__file__).resolve().parents[1] / "audit_input_haiku_20261129.md"
DB = ROOT / "data/chroma/chroma.sqlite3"
COLLECTION = "sdtm_kb_v1"


def _open():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = con.cursor()
    seg = cur.execute(
        "select s.id from segments s join collections c on s.collection=c.id "
        "where c.name=? and s.scope='METADATA'",
        (COLLECTION,),
    ).fetchone()[0]
    return cur, seg


def fetch(cur, seg, cid):
    row = cur.execute(
        "select id from embeddings where segment_id=? and embedding_id=?", (seg, cid)
    ).fetchone()
    if not row:
        return None, None
    md = {
        k: (sv if sv is not None else iv)
        for k, sv, iv in cur.execute(
            "select key,string_value,int_value from embedding_metadata where id=?", (row[0],)
        )
    }
    return md.get("section"), md.get("chroma:document")


def questions():
    text = INPUT.read_text(encoding="utf-8")
    return [
        [x.strip() for x in m.group(1).split(";")]
        for m in re.finditer(r"\*\*来源\*\*：(.+)", text)
    ]


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def cmd_list():
    cur, seg = _open()
    for qi, ids in enumerate(questions(), 1):
        print(f"Q{qi}  ({len(ids)} 个来源)")
        for cid in ids:
            section, doc = fetch(cur, seg, cid)
            if doc is None:
                print(f"  MISSING  {cid}")
                continue
            kb_text = _norm((KB / cid.split("#")[0]).read_text(encoding="utf-8"))
            body = _norm(doc)
            verbatim = body in kb_text
            if not verbatim:
                # 切块器可能在块首加一行说明 (如 terminology 的 "Used by variable(s): ..."); 去掉首行再比
                rest = _norm(doc.split("\n", 1)[1]) if "\n" in doc else ""
                verbatim = bool(rest) and rest in kb_text
                tag = "逐字(去首行)" if verbatim else "不逐字"
            else:
                tag = "逐字"
            heads = re.findall(r"^#{1,3} .+$", doc, flags=re.M)
            print(f"  {tag:10s} {cid} | section={section} | {len(doc)} 字符 | 块内标题={heads[:6]}")


def cmd_show(ids):
    cur, seg = _open()
    for cid in ids:
        section, doc = fetch(cur, seg, cid)
        print(f"===== {cid} | section={section}")
        print(doc)


def cmd_facts():
    sys.path.insert(0, str(ROOT))
    from types import SimpleNamespace

    from server.main import maybe_build_answerer

    s = SimpleNamespace(
        structured_answer_enabled=True,
        graph_answer_enabled=True,
        aggregate_answer_enabled=True,
        meta_path=ROOT / "data/meta/meta.yaml",
    )
    answerer = maybe_build_answerer(s)
    text = INPUT.read_text(encoding="utf-8")
    for qi, m in enumerate(re.finditer(r"\*\*问题\*\*：(.+)", text), 1):
        facts = answerer.resolve(m.group(1).strip())
        print(f"--- Q{qi}: {m.group(1).strip()}")
        print("  (无结构化事实块)" if facts is None else facts.text_block)
        if facts is not None and facts.advisory_block:
            print("  [advisory]\n" + facts.advisory_block)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        cmd_list()
    elif cmd == "show":
        cmd_show(sys.argv[2:])
    elif cmd == "facts":
        cmd_facts()
    else:
        sys.exit(__doc__)
