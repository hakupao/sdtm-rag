"""读 .cache/kbnext/out 里的结果, 按 PREREG 的口径出汇总 (J1-J3、J5 与变化清单)。study 只出计数, 不出题号以外的内容。
用法: python analyze.py <kbnext 目录> <输出 md>"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

W, out = Path(sys.argv[1]), Path(sys.argv[2])
O = W / "out"
J = lambda n: json.loads((O / n).read_text())  # noqa: E731
L = []
p = L.append
changed = set(J("chunk_diff.json")["text_changed"])


def res(name):
    r = J(name)["results"]
    return {x.get("id") or x.get("question_id"): x for x in r}


def rec(x):
    return round(x.get("source_recall", x.get("recall")), 4)


p("## 1. 两条闸与逐题比较 (run_eval, 新库每一趟对旧库每一趟)\n")
for kind, prof, olds, news in [("cdisc", "priv", ["old_r1", "old_r2"], ["new_r1", "new_r2"]), ("cdisc", "pub", ["old_r1", "old_r2"], ["new_r1", "new_r2"]),
                               ("study", "priv", ["old_r1", "old_r2"], ["new_r1", "new_r2"]), ("cdisc", "priv", ["old_r1", "old_r2"], ["ctl_r1"])]:
    R = {a: res(f"{kind}_{prof}_{a}.json") for a in olds + news}
    for a, r in R.items():
        v = [rec(x) for x in r.values()]
        low = {k: rec(x) for k, x in r.items() if rec(x) < 1}
        p(f"- {kind} {prof} {a}: n={len(v)} 平均 {sum(v) / len(v):.4f} 满分 {sum(x >= 1 for x in v)} 非满分 {low if kind == 'cdisc' else len(low)}")
    for n in news:
        for o in olds:
            assert R[n].keys() == R[o].keys()
            dn = [k for k in R[o] if rec(R[n][k]) < rec(R[o][k])]
            up = [k for k in R[o] if rec(R[n][k]) > rec(R[o][k])]
            show = (lambda x: x) if kind == "cdisc" else len     # study 只写计数
            p(f"  - {n} 对 {o}: 降 {show(dn)} 升 {show(up)}")
    p(f"  - 旧库自身两趟不同的题数 {sum(rec(R[olds[0]][k]) != rec(R[olds[1]][k]) for k in R[olds[0]])}")
p("\n补跑 (J2 在 study 上有 1 题下降之后, 只作说明): 各趟满分题数")
for a in ("old", "new", "ctl"):
    p(f"- study priv {a}: " + ", ".join(f"r{n} {sum(rec(x) >= 1 for x in res(f'study_priv_{a}_r{n}.json').values())}/51" for n in range(1, 5) if (O / f"study_priv_{a}_r{n}.json").exists()))
p("- CDISC 变量索引还原库 (只跑一趟): 非满分 " + str({k: rec(x) for k, x in res("cdisc_priv_rev_r1.json").items() if rec(x) < 1}))
p("\n## 2. 留出题 (heldout_gaps.check)\n")
for prof in ("priv", "pub"):
    for v in ("v1", "v2"):
        for a in ("old", "new") + (("ctl", "rev") if prof == "priv" else ()):
            s = re.search(r"SUMMARY (\{.*\}) sim", (O / f"held_{prof}_{a}_r1_{v}.log").read_text())[1]
            p(f"- {prof} {v} {a}: " + ", ".join(f"{k} {x['green']}/{x['green'] + x['red']}" for k, x in json.loads(s).items()))


def cls(cid):
    f, n = cid.rsplit("#", 1)
    if f == "VARIABLE_INDEX.md":
        n = int(n)
        return "变量索引·通用变量行" if n < 24 else "变量索引·域表块" if n <= 86 else "变量索引·CT 行"
    if f.startswith("chapters/"):
        return "章节"
    for a, b in [("assumptions.md", "假设"), ("examples.md", "示例"), ("spec.md", "规格")]:
        if f.endswith(a):
            return b
    return "模型" if f.startswith("model/") else "术语" if f.startswith("terminology/") else f


ATTR = ["q02", "q10", "q128", "q132", "q133", "q134", "q135"] + [f"h2_{i:02d}" for i in range(1, 14)] + [f"C{i:02d}" for i in range(1, 11)]
USE = ["q36", "q78", "q88", "q89", "q119"] + [f"h1_{i:02d}" for i in range(1, 21)] + [f"{g}{i:02d}" for g in "AB" for i in range(1, 11)]
p("\n## 3. 名次变化 (同进程成对比较)\n")
p("| 档 | 方式 | 题集 | 题数 | top5 变 (新 / 重建) | top15 变 (新 / 重建) | top15 有进出 (新 / 重建) | 指标降 (新) |\n|---|---|---|---|---|---|---|---|")
P = {}
for f in sorted(O.glob("pair_*.json")):
    d = J(f.name)
    P[f.stem] = d
    c = {}
    for b in ("new", "ctl"):
        t = {k: {a: [x[0] for x in r["arms"][a]["top"]] for a in ("old", b)} for k, r in d["rows"].items()}
        c[b] = [sum(v["old"][:5] != v[b][:5] for v in t.values()), sum(v["old"] != v[b] for v in t.values()), sum(set(v["old"]) != set(v[b]) for v in t.values())]
    key = "green" if d["qset"] == "heldout" else "recall"
    dn = [k for k, r in d["rows"].items() if r["arms"]["new"][key] < r["arms"]["old"][key]]
    if d["qset"] == "study":
        dn = len(dn)
    p(f"| {d['profile']} | {f.stem.split('_')[2]} | {d['qset']} | {len(d['rows'])} | " + " | ".join(f"{c['new'][i]} / {c['ctl'][i]}" for i in range(3)) + f" | {dn or '无'} |")

p("\n预登记口径「与知识库改动有关」(精确检索里新对旧有变化, 而重建没有同样的变化):\n")
for prof in ("priv", "pub"):
    for qs in ("cdisc", "heldout"):
        T = [{a: [x[0] for x in r["arms"][a]["top"]] for a in ("old", "new", "ctl")} for r in P[f"pair_{prof}_exact_{qs}"]["rows"].values()]
        p(f"- {prof} {qs}: top5 {sum(t['new'][:5] != t['old'][:5] and t['new'][:5] != t['ctl'][:5] for t in T)} 题, top15 {sum(t['new'] != t['old'] and t['new'] != t['ctl'] for t in T)} 题")
tot, seen = {}, {}
for prof in ("priv", "pub"):
    for qs in ("cdisc", "heldout"):
        for how in ("exact", "ann1"):
            rows = P[f"pair_{prof}_{how}_{qs}"]["rows"]
            p(f"\n### {prof} / {how} / {qs}: 逐题\n")
            for k, r in rows.items():
                T = {a: [x[0] for x in r["arms"][a]["top"]] for a in ("old", "new", "ctl")}
                lk = {x[0] for a in ("old", "new") for x in r["arms"][a]["top"] if x[2]}
                if T["old"] == T["new"]:
                    continue
                same = T["new"] == T["ctl"]
                bits = []
                for lab, n in (("top5", 5), ("top15", 99)):
                    o, w, c = (set(T[a][:n]) for a in ("old", "new", "ctl"))
                    for sign, xs, ctl_same in (("进", w - o, lambda x: x in c), ("出", o - w, lambda x: x not in c)):
                        for x in sorted(xs):
                            tag = cls(x) + ("·正文有变" if x in changed else "") + ("·直查席" if x in lk else "") + ("·重建也这样" if ctl_same(x) else "")
                            bits.append(f"{lab} {sign} {x} [{tag}]")
                            tot.setdefault((prof, how, qs, lab), Counter())[(sign, tag)] += 1
                first = next(i for i, (a, b) in enumerate(zip(T["old"], T["new"])) if a != b) + 1 if len(T["old"]) == len(T["new"]) else 0
                seen[(prof, how, qs, k)] = (T["old"][:5] != T["new"][:5], bool(bits))
                if bits or T["old"][:5] != T["new"][:5]:
                    p(f"- {k}{' (重点: 按属性)' if k in ATTR else ' (重点: 通用用法)' if k in USE else ''}: 第 {first} 位起不同{' (与重建完全相同)' if same else ''}; " + ("; ".join(bits) or "只换名次"))
p("\n## 3b. 归因 (精确检索; 正文没变的块沿用旧向量, 不含重建波动)\n")
p("纯内容 = 新版知识库; 变量索引还原 = 新版知识库里只把 VARIABLE_INDEX.md 换回旧版。\n")
for prof in ("priv", "pub"):
    for qs in ("cdisc", "heldout"):
        rows = P[f"pair_{prof}_exact_{qs}"]["rows"]
        for arm, lab in (("pure", "纯内容"), ("purerev", "变量索引还原")):
            if arm not in next(iter(rows.values()))["arms"]:
                continue
            c5 = c15 = 0
            det, cnt = [], Counter()
            for k, r in rows.items():
                o, w = ([x[0] for x in r["arms"][a]["top"]] for a in ("old", arm))
                lk = {x[0] for a in ("old", arm) for x in r["arms"][a]["top"] if x[2]}
                c5, c15 = c5 + (o[:5] != w[:5]), c15 + (o != w)
                bits = []
                for tl, n in (("top5", 5), ("top15", 99)):
                    for sign, xs in (("进", [x for x in w[:n] if x not in o[:n]]), ("出", [x for x in o[:n] if x not in w[:n]])):
                        for x in xs:
                            tag = cls(x) + ("·正文有变" if x in changed else "") + ("·直查席" if x in lk else "")
                            bits.append(f"{tl} {sign} {x} [{tag}]")
                            cnt[(tl, sign, tag)] += 1
                if bits or o[:5] != w[:5]:
                    det.append(f"  - {k}{' (按属性)' if k in ATTR else ' (通用用法)' if k in USE else ''}: " + ("; ".join(bits) or "top5 只换名次"))
            p(f"- **{prof} {qs} {lab}**: top5 变 {c5}, top15 变 {c15}, 有进出 {sum('进' in d or '出' in d for d in det)}")
            p("\n".join(det))
            p("  - 合计: " + "; ".join(f"{a} {b} {t} ×{n}" for (a, b, t), n in sorted(cnt.items(), key=lambda x: (x[0][0], -x[1]))))
p("\n## 4. 进出块按类合计\n")
for k, c in tot.items():
    p(f"- {' / '.join(k)}: " + "; ".join(f"{s} {t} ×{n}" for (s, t), n in sorted(c.items(), key=lambda x: (-x[1], x[0]))))
p("\n## 5. 重点题\n")
for prof in ("priv", "pub"):
    for how in ("exact", "ann1"):
        for lab, ks in (("按属性", ATTR), ("通用用法", USE)):
            hit = {k[3]: v for k, v in seen.items() if k[0] == prof and k[1] == how and k[3] in ks}
            p(f"- {prof} {how} {lab} (共 {len(ks)} 题): top15 顺序有变 {len(hit)}, 其中 top5 变 {[k for k, v in hit.items() if v[0]]}, 有进出 {[k for k, v in hit.items() if v[1]]}")
out.write_text("\n".join(L) + "\n")
print("\n".join(L))
