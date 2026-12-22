"""测试端口结果的本机判定 (T2 / T3 / T4 / T6 / T8)。读三批脚本的原始输出, 把 "@@" 行拆到 tp_data/<名字>.json, 其余行另存为 *_out.txt, 然后逐条对着预登记的判据判。
用法: .venv/bin/python <本文件> split <原始输出> <prv|pub|off>      # 拆分 (每批跑完做一次)
      .venv/bin/python <本文件> judge                                 # 判定 (读 tp_data/ 里已有的)
对照物: ../heldout/v1_after_35e2917.json、v2_after_35e2917.json (本机最终产品代码)、redlist_main_f93144d.json (改前)。
"""
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DATA = HERE / "tp_data"
HELD = HERE.parent / "heldout"
EXPECT15 = {"q22", "q44", "s03", "s05", "q58", "q59", "q62", "q94", "q95", "q97", "q101", "q36", "q78", "q88", "q89"}
PRICES = {"haiku-5-5": (0.10, 0.50), "sonnet-5-5": (2.00, 10.00), "sonnet-5": (2.00, 10.00), "opus-5-5": (4.00, 20.00), "opus-5": (5.00, 25.00)}  # server/cost.py 的 _PRICES (美元 / 百万 token)
CORRECTION = "Authoritative correction"          # server/grounding.py 的 _CORRECTION_HEADER


def split(raw_path: str, tag: str) -> None:
    DATA.mkdir(exist_ok=True)
    keep = []
    for line in Path(raw_path).read_text(encoding="utf-8").splitlines():
        if line.startswith("@@"):
            name, payload = line[2:].split(" ", 1)
            (DATA / f"{tag}__{name}.json").write_text(json.dumps(json.loads(payload), ensure_ascii=False, indent=1), encoding="utf-8")
            keep.append(f"@@{name} → tp_data/{tag}__{name}.json")
        else:
            keep.append(line)
    (HERE / f"testport_{tag}_out.txt").write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"{tag}: {len(keep)} 行 → testport_{tag}_out.txt")


def load(name):
    p = DATA / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def tally(green: dict, items: dict) -> dict:
    out = {}
    for i, g in green.items():
        out.setdefault(items[i]["group"], [0, 0])[0 if g else 1] += 1
    return {k: f"{v[0]}/{v[0] + v[1]}" for k, v in sorted(out.items())}


def cost_of(a: dict) -> float:
    u = a.get("usage") or {}
    key = next((k for k in PRICES if k in a["model_used"]), None)
    if key is None or "prompt_tokens" not in u:
        return float("nan")
    return u["prompt_tokens"] / 1e6 * PRICES[key][0] + u["completion_tokens"] / 1e6 * PRICES[key][1]


def spec_truth(domain):
    from eval.heldout_gaps.check import spec_truth as st
    return st(domain)


def judge() -> int:
    from eval.heldout_gaps.check import _has_token
    items = {i["id"]: i for f in ("heldout_v1.yml", "heldout_v2.yml") for i in yaml.safe_load((HERE.parents[2] / ".." / "eval" / "heldout_gaps" / f).resolve().read_text(encoding="utf-8"))}
    bad = []
    for tier in ("prv", "pub"):
        c = load(f"{tier}__CDISC")
        if not c:
            print(f"[{tier}] 还没有结果"); continue
        n, o, tn, to = c["new"]["recall"], c["old"]["recall"], c["new"]["top5"], c["old"]["top5"]
        down = sorted(k for k in n if n[k] < o[k]); diff = {k for k in o if tn[k] != to[k]}
        t2 = not down
        t3 = len(diff & EXPECT15) >= 12
        print(f"[{tier}] T2 CDISC {len(n)} 题: recall 下降 {down} 上升 {sorted(k for k in n if n[k] > o[k])} → {'过' if t2 else '不过'}")
        print(f"[{tier}] T3 top5 有变化 {len(diff)} 题; 15 题内 {len(diff & EXPECT15)} (没变的 {sorted(EXPECT15 - diff)}); 多出来的 {sorted(diff - EXPECT15)} → "
              f"{'过' if t3 and not diff - EXPECT15 else '15 题内不少于 12 成立, 多出来的要逐题解释' if t3 else '不过 (15 题里少于 12 题有变化)'}")
        if not t2 or not t3: bad.append(f"{tier} T2/T3")
        for v, ref in (("v1", "v1_after_35e2917.json"), ("v2", "v2_after_35e2917.json")):
            h = load(f"{tier}__HELDOUT_{v}")
            loc = {r["id"]: r for r in json.loads((HELD / ref).read_text(encoding="utf-8"))["results"]}
            assert set(h["green"]) == set(loc), "题号不同"
            dif = sorted(i for i in loc if h["green"][i] != loc[i]["green"])
            same15 = sum(h["top15"][i] == [c["chunk_id"] for c in loc[i]["top15"]] for i in loc)
            sameset = sum(set(h["top15"][i]) == {c["chunk_id"] for c in loc[i]["top15"]} for i in loc)
            print(f"[{tier}] T4 留出题 {v}: {tally(h['green'], items)}; 与本机逐题红绿不同的题 {dif}; 红的题 {sorted(i for i, g in h['green'].items() if not g)}"
                  f" | 仅供参考: 15 席完全相同 {same15}/{len(loc)}, 集合相同 {sameset}/{len(loc)}")
            if dif: bad.append(f"{tier} T4 {v}")
    off = load("off__HELDOUT_off_v1")
    if off:
        base = {r["id"]: r["green"] for r in json.loads((HELD / "redlist_main_f93144d.json").read_text(encoding="utf-8"))["results"]}
        dif = sorted(i for i in base if off["green"][i] != base[i])
        back = sorted(i for i in base if items[i]["group"] == "f2" and not off["green"][i])
        print(f"[off] T6 留出题 v1 (三个开关都关): {tally(off['green'], items)}; 与改前 (main f93144d) 逐题红绿不同的题 {dif}; 退回红的 F-2 题 {len(back)} 道 {back}")
        co, cp = load("off__CDISC_off"), load("prv__CDISC")
        if co and cp:
            d = sorted(k for k in co["top5"] if co["top5"][k] != cp["old"]["top5"][k])
            print(f"[off] CDISC 140 (三个开关都关) 对线上镜像那一趟: recall 不同的题 {sorted(k for k in co['recall'] if co['recall'][k] != cp['old']['recall'][k])}; top5 有变化 {len(d)} 题 {d}")
        if dif or not back: bad.append("T6")
    calls, cost = 0, 0.0
    for p in sorted(DATA.glob("*__ASK_*.json")):
        a = json.loads(p.read_text(encoding="utf-8"))
        qid, ans = a["id"], a["answer"]
        files = {s["source"] for s in a["sources"]}; blocks = {(s["source"], s["section"]) for s in a["sources"]}
        cites = re.findall(r"\[Source:\s*([^\]]+)\]", ans)
        bad_file = [c for c in cites if not re.findall(r"[\w./-]+\.md", c) or any(f not in files for f in re.findall(r"[\w./-]+\.md", c))]
        var_cites = [(m.group(1), m.group(2)) for c in cites for m in re.finditer(r"domains/([A-Z]+)/spec\.md\s*(?:--|—|–|-|,|，|：|:|§)\s*([A-Z][A-Z0-9]+)(?![a-z])", c)]
        bad_block = [f"{d}:{v}" for d, v in var_cites if (f"domains/{d}/spec.md", v) not in blocks]
        k = 1 + (a.get("continue_rounds") or 0); calls += k; c = cost_of(a); cost += c
        msg = f"[{p.stem}] 模型 {a['model_used']} 调用 {k} 次 {c:.4f} 美元 截断 {a.get('truncated')} | 更正段 {'有' if CORRECTION in ans else '无'} | 引用 {len(cites)} 处, 文件对不上 {len(bad_file)} {bad_file[:3]}, 指明变量小节 {len(var_cites)} 处, 块对不上 {len(bad_block)} {bad_block[:3]} | 来源 {len(a['sources'])} 块"
        it = items.get(qid)
        if it and it["kind"] == "attr_filter":
            ex = it["expect"]; truth = spec_truth(ex["domain"])
            want = {v for v, at in truth.items() if at[ex["attr"]] == ex["value"]}
            said = {v for v in truth if _has_token(ans, v)}
            msg += f" | 期望变量 {len(want)} 个, 缺 {sorted(want - said)}, 另提到本域变量 {len(said - want)} 个"
        elif it:
            ex = it["expect"]
            ids = ex.get("chunk_ids") or []
            pos = [i + 1 for i, s in enumerate(a["sources"]) if s["chunk_id"] in ids or (ex.get("source") == s["source"] and (s["section"] or "").startswith(ex.get("section_prefix", "\0")))]
            want_sec = [s["section"] for s in a["sources"] if s["chunk_id"] in ids] or [ex.get("section_prefix", "").strip()]
            num = (re.match(r"[\d.]+", want_sec[0] or "") or [None])[0]
            msg += f" | 期望块位次 {pos or '不在来源里'}; 期望小节 {num}, 回答里引到它: {bool(num and re.search(re.escape(num.rstrip('.')), ans))}"
        print(msg)
        if CORRECTION in ans or bad_file: bad.append(p.stem)
    print(f"真答题合计: {calls} 次模型调用, {cost:.4f} 美元 (只算 tp_data/ 里有记录的; 预算 14 次 / 0.60 美元)")
    print("需要人看的项:", bad or "无")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "split":
        split(sys.argv[2], sys.argv[3])
    else:
        sys.exit(judge())
