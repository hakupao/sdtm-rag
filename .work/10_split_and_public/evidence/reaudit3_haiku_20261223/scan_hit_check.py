"""推送前补充扫描有命中时的本机排查: 重合片段是不是公开文字。只输出片段的属性和所在文件, 不打印片段和题面。
用法 (仓根): .venv/bin/python <本文件> <题集文件名里的一段, 如 test_set_docs_v1> [<范围, 默认 origin/main..HEAD>]"""
import os, pathlib, re, subprocess, sys
sys.path.insert(0, os.getcwd())
from scripts.leakscan_evidence import collect_needles  # noqa: E402
name, rng = sys.argv[1], (sys.argv[2:] or ["origin/main..HEAD"])[0]
sh = lambda *a: subprocess.run(a, capture_output=True, text=True, errors="replace").stdout
added, cur = [], ""
for c in sh("git", "rev-list", rng).split():
    for l in sh("git", "show", "--format=", "--unified=0", "--text", c).splitlines():
        if l.startswith("+++ "): cur = l[6:]
        elif l.startswith("+"): added.append((cur, l[1:]))
blob = "\n".join(t for _, t in added)
kb = "\n".join(p.read_text(errors="ignore") for p in pathlib.Path("vendor/sdtm-pedia/knowledge_base").rglob("*.md"))
pub = sh("git", "grep", "-h", "-I", "", "origin/main", "--", "docs", ".work", "server", "eval")
for src, q in collect_needles()[0]:
    if name not in str(src): continue
    frags = set()
    for i in range(len(q) - 11):
        if q[i:i + 12] in blob:
            a, b = i, i + 12
            while a > 0 and q[a - 1:b] in blob: a -= 1
            while b < len(q) and q[a:b + 1] in blob: b += 1
            frags.add(q[a:b])
    for f in frags:
        print("片段长", len(f), "| 全 ASCII", f.isascii(), "| 含数字", bool(re.search(r"\d", f)), "| 在公开知识库里", f in kb, "| 已在 origin/main 公开文件里", f in pub, "| 文件数", len({p for p, t in added if f in t}))
