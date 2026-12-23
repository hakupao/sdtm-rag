"""测试端口结果的本机判定。用法 (仓根): .venv/bin/python <本文件> split <原始输出> <prv|pub>  /  judge。对照物 expected_*.json 取自预跑 (近似检索三趟、留出题)。"""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; T = H / "tp_data"; sys.path[:0] = [str(H.parents[2])]
PRICES = {"haiku-5-5": (0.10, 0.50), "sonnet-5-5": (2.00, 10.00)}
if sys.argv[1] == "split":
    T.mkdir(exist_ok=True); keep = []
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        if line.startswith("@@"):
            n, p = line[2:].split(" ", 1); (T / f"{sys.argv[3]}__{n}.json").write_text(json.dumps(json.loads(p), ensure_ascii=False, indent=1), encoding="utf-8"); line = f"@@{n} → tp_data"
        keep.append(line)
    (H / f"testport_{sys.argv[3]}_out.txt").write_text("\n".join(keep) + "\n", encoding="utf-8"); sys.exit()
import yaml
exp, held = json.loads((H / "expected_top5.json").read_text()), json.loads((H / "expected_heldout.json").read_text())
items = {i["id"]: i for v in ("v1", "v2") for i in yaml.safe_load((H.parents[2] / f"eval/heldout_gaps/heldout_{v}.yml").read_text(encoding="utf-8"))}
cost = n_calls = 0
for t in ("prv", "pub"):
    c = json.loads((T / f"{t}__CDISC.json").read_text()); n, o = c["new"], c["old"]
    down = [q for q in n["recall"] if n["recall"][q] < o["recall"][q]]; diff = {q for q in n["top5"] if n["top5"][q] != o["top5"][q]}
    a, b = set(exp[t]["ann_new_always"]), set(exp[t]["ann_new_or_rebuild_any"])
    print(f"[{t}] T2 CDISC {len(n['recall'])} 题, 下降 {down} → {'过' if not down else '不过'}")
    print(f"[{t}] T3 top5 有变化 {len(diff)} 题; 预跑三趟都变的 {len(a)} 题里变了 {len(diff & a)} (没变的 {sorted(a - diff)}); 预跑没见过的 {sorted(diff - b)} → {'过' if len(diff & a) >= 0.7 * len(a) else '不过'}")
    for v in ("v1", "v2"):
        g = json.loads((T / f"{t}__HELDOUT_{v}.json").read_text()); e = held[f"{t}_{v}"]; assert set(g["new"]["green"]) == set(e)
        d = [q for q in e if g["new"]["green"][q] != e[q]]; d2 = [q for q in e if g["old"]["green"][q] and not g["new"]["green"][q]]
        print(f"[{t}] T4 留出题 {v}: 与预跑新库红绿不同 {d}; 新红旧绿 {d2}; 红的 {[q for q in e if not g['new']['green'][q]]} → {'过' if not d and not d2 else '不过'}")
    asks = {p.stem.split("ASK_")[1]: json.loads(p.read_text()) for p in sorted(T.glob(f"{t}__ASK_*.json"))}
    for k, j in asks.items():
        m = next(x for x in PRICES if x in j["model_used"]); u = j["usage"] or {}
        i, w = (next((u[y] for y in ys if u.get(y)), 0) for ys in (("prompt_tokens", "input_tokens"), ("completion_tokens", "output_tokens")))
        usd = (i * PRICES[m][0] + w * PRICES[m][1]) / 1e6; cost += usd; n_calls += 1 + (j["continue_rounds"] or 0)
        files = {s["source"] for s in j["sources"]}; cites = re.findall(r"\[Source:\s*([^\]]+)\]", j["answer"])
        bad = [x for x in cites if any(f not in files for f in re.findall(r"[\w./-]+\.md", x)) or not re.search(r"\.md", x)]
        ex = items.get(j["id"], {}).get("expect", {}).get("expect_vars", []); miss = [x for x in ex if not re.search(rf"\b{x}\b", j["answer"])]
        ok = j["header"]["status"] == 200 and not j["truncated"] and "Authoritative correction" not in j["answer"] and not miss and not bad
        print(f"[{t}] T7 {k}: {j['model_used']} {usd:.4f} 美元, 截断 {j['truncated']}, 期望变量 {len(ex)} 缺 {miss}, 引用 {len(cites)} 处 对不上 {bad} → {'过' if ok else '要人看'}")
    qi = "h2_11" if t == "prv" else "q03"; x, y = asks[f"new_{qi}"]["header"], asks[f"old_{qi}"]["header"]
    print(f"[{t}] T6 真答题响应头新旧相同: {x == y}")
print(f"真答题 {n_calls} 次, {cost:.4f} 美元")
