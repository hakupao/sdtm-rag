"""第三次规则 A 抽检: 核对出题人的 6 道候选, 再与留出题 v1、v2 逐道比对, 每类取第一道不相撞的。规则见同目录 SELECTION_RULES.md。
只读知识库 / 留出题 / 出题人回报里的 JSON, 不跑检索, 不调模型。
用法 (仓根): .venv/bin/python <本文件> <候选 json>
退出码: 0 = 都核对得上, 且文件里的每一类都选出一道; 1 = 有核对不上的 (不做选题); 2 = 某一类三道都相撞。"""
import json, re, sys
from pathlib import Path
import yaml

KB = Path("vendor/sdtm-pedia/knowledge_base")
CH4 = "chapters/ch04_general_assumptions.md"
cands = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
classes = sorted({c["id"][0] for c in cands})     # 第 1 轮 A + B 各 3 道; 之后某一类重出时只有那一类
assert set(classes) <= {"A", "B"} and all(sum(c["id"][0] == k for c in cands) == 3 for k in classes), [c["id"] for c in cands]


def sections(text, pos):
    """原文位置上方最近的 ### 与最近的任意级标题"""
    heads = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r"^(#+) (.+)$", text, re.M) if m.start() <= pos]
    h3 = next((t for _, l, t in reversed(heads) if len(l) <= 3), "")
    return h3, (heads[-1][2] if heads else "")


def num(title):
    m = re.match(r"(\d+(?:\.\d+)+)", title)
    return ".".join(m.group(1).split(".")[:3]) if m else title


def spec_vars(dom, attr, value):
    """独立解析 spec.md: 每个 ### 小节里 `- **<属性>:** <值>` 等于 value 的变量, 按文件顺序"""
    out, total = [], 0
    for block in re.split(r"^### ", (KB / f"domains/{dom}/spec.md").read_text(encoding="utf-8"), flags=re.M)[1:]:
        name = block.split("\n", 1)[0].strip()
        m = re.search(rf"^- \*\*{re.escape(attr)}:\*\*[ \t]*(.*)$", block, re.M)
        if m:
            total += 1
            if m.group(1).strip() == value:
                out.append(name)
    assert total >= 4, f"{dom}: 只解析出 {total} 个变量"
    return out, total


# ── 核对 ──
bad = []
for c in cands:
    text = (KB / c["answer_file"]).read_text(encoding="utf-8")
    probs, secs = [], []
    if not c["quotes"]:
        probs.append("没有给原文")
    for q in c["quotes"]:
        n = text.count(q)
        if n == 0:
            probs.append(f"原文找不到: {q[:60]!r}")
            continue
        secs.append(sorted({sections(text, m.start())[0] for m in re.finditer(re.escape(q), text)}))
    if c["id"][0] == "A":
        if c["answer_file"] != CH4: probs.append(f"答案文件不是第 4 章: {c['answer_file']}")
        gv = re.findall(r"--[A-Z]+", c["question"])
        if not gv: probs.append("题面没有 -- 通用变量")
        if "--DTC" in gv: probs.append("题面问的是 --DTC")
        # 一条原文在多个小节出现时, 以出题人所写小节为准; 否则取全部
        want = num(c["answer_heading"].lstrip("# ").strip())
        c["_secs"] = sorted({want if want in {num(x) for x in s} else num(x) for s in secs for x in s})
        if c["_secs"] != [want]: print(f"  注意 {c['id']}: 出题人写的小节是 {want}, 从原文位置算出的是 {c['_secs']}")
        if "4.4.2" in c["_secs"]: probs.append("目标小节是 4.4.2")
        print(c["id"], "| 目标小节", c["_secs"], "| 原文", len(c["quotes"]), "条 |", c["question"])
    else:
        if c["domain"] == "DM": probs.append("是 DM 域")
        got, total = spec_vars(c["domain"], c["attribute"], c["value"])
        if set(got) != set(c["variables"]) or len(c["variables"]) != len(set(c["variables"])):
            probs.append(f"清单不一致: 只在 spec {sorted(set(got) - set(c['variables']))}, 只在出题人 {sorted(set(c['variables']) - set(got))}")
        print(c["id"], "|", c["domain"], c["attribute"], "=", c["value"], f"| spec 里 {len(got)} / {total} 个:", " ".join(got), "| 顺序相同" if got == c["variables"] else "| 顺序不同", "|", c["question"])
    print("   核对:", "通过" if not probs else "对不上 —— " + "; ".join(probs))
    if probs: bad.append(c["id"])
if bad:
    print("对不上的:", bad, "→ 让出题人重出, 这次不选题"); sys.exit(1)

# ── 留出题的目标 ──
v1 = yaml.safe_load(Path("eval/heldout_gaps/heldout_v1.yml").read_text(encoding="utf-8"))
v2 = yaml.safe_load(Path("eval/heldout_gaps/heldout_v2.yml").read_text(encoding="utf-8"))
author = {a["id"]: a for a in json.loads(Path(".work/13_retrieval_gaps/heldout/heldout_v2_author.json").read_text(encoding="utf-8"))}
sec_used, filt_used = {}, {}
for tag, rows in (("v1", v1), ("v2", v2)):
    for r in rows:
        e = r["expect"]
        if isinstance(e, dict) and "attr" in e:
            filt_used.setdefault((e["domain"], e["attr"], e["value"]), []).append(f"{tag}:{r['id']}")
        elif tag == "v1" and isinstance(e, dict) and e.get("source") == CH4:
            sec_used.setdefault(num(e["section_prefix"]), []).append(f"{tag}:{r['id']}")
        elif tag == "v2" and any(x.startswith(CH4) for x in (e.get("chunk_ids") or [])):
            a = author[r["id"]]
            assert a["answer_file"] == CH4, r["id"]
            text = (KB / CH4).read_text(encoding="utf-8"); at = [m.start() for m in re.finditer(re.escape(a["answer_quote"]), text)]
            assert len(at) == 1, (r["id"], len(at))     # 与候选题同一个算法: 从原文位置算上方最近的 ### (出题人写的可能是不带编号的 ####)
            sec_used.setdefault(num(sections(text, at[0])[0]), []).append(f"{tag}:{r['id']}")
assert len(v1) == 39 and len(v2) == 38 and sum(map(len, sec_used.values())) >= 26 and sum(map(len, filt_used.values())) == 23
print("\n留出题在第 4 章的目标小节:", {k: v for k, v in sorted(sec_used.items(), key=lambda x: [int(p) for p in x[0].split(".")])})
print("留出题的筛选目标:", {" ".join(k): v for k, v in sorted(filt_used.items())})

# ── 逐道比对, 每类取第一道不相撞的 ──
print("\n比对:")
pick = {}
for c in cands:
    if c["id"][0] == "A":
        hit = {s: sec_used[s] for s in c["_secs"] if s in sec_used}
    else:
        k = (c["domain"], c["attribute"], c["value"])
        hit = {" ".join(k): filt_used[k]} if k in filt_used else {}
    print(" ", c["id"], "相撞: " + str(hit) if hit else "不相撞")
    if not hit: pick.setdefault(c["id"][0], c["id"])
print("选中:", pick)
sys.exit(0 if len(pick) == len(classes) else 2)
