"""两趟 eval.run_eval 输出逐题比较 (起点: .work/10_split_and_public/evidence/checkpoints/kb_update_testport_f798709.sh 末尾的比较段)。
取 `top5_sources` 键 (todo_later 第 9 条: 旧脚本取错键只比了 recall)。只打印题号 / 计数 / 位次, 不打印来源文件名
(study 的来源名含研究标识, 红线); 加 --show-sources 才打印来源 (只用于 CDISC, 公开语料)。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/compare_runs.py <old.json> <new.json> [--show-sources]
退出码: 0 = recall 逐题无下降; 1 = 有题 recall 下降; 2 = 题集不一致 / 读不到键 (脚本自身失效不许静默成 0 差)。
"""
import json
import sys


def load(p):
    d = json.load(open(p))
    rs = d.get("results") or []
    if not rs:
        sys.exit(f"ERR {p}: results 为空")
    missing = [r.get("id") for r in rs if "top5_sources" not in r or "source_recall" not in r]
    if missing:
        sys.exit(f"ERR {p}: 缺 top5_sources / source_recall 键的题 {missing[:5]}")
    return d.get("summary", {}), {r["id"]: r for r in rs}


def main(old_p, new_p, show):
    so, o = load(old_p)
    sn, n = load(new_p)
    if set(o) != set(n):
        print("ERR 题集不一致", sorted(set(o) ^ set(n)))
        return 2
    # 自证: top5 非空的题数 (全空说明键取错 / 检索没跑, 「0 差」将毫无意义)
    nonempty_o = sum(bool(r["top5_sources"]) for r in o.values())
    nonempty_n = sum(bool(r["top5_sources"]) for r in n.values())
    print(f"n={len(o)} top5 非空题数 old/new={nonempty_o}/{nonempty_n} "
          f"recall_avg old/new={so.get('source_recall_avg')}/{sn.get('source_recall_avg')} "
          f"满分题数 old/new={sum(r['source_recall'] == 1.0 for r in o.values())}/{sum(r['source_recall'] == 1.0 for r in n.values())}")
    if not nonempty_o or not nonempty_n:
        print("ERR top5_sources 全空")
        return 2
    down = sorted(k for k in o if (n[k]["source_recall"] or 0) < (o[k]["source_recall"] or 0))
    up = sorted(k for k in o if (n[k]["source_recall"] or 0) > (o[k]["source_recall"] or 0))
    print("recall 下降:", down)
    print("recall 上升:", up)
    print("非满分 old:", sorted(k for k, r in o.items() if r["source_recall"] != 1.0))
    print("非满分 new:", sorted(k for k, r in n.items() if r["source_recall"] != 1.0))
    diff = sorted(k for k in o if o[k]["top5_sources"] != n[k]["top5_sources"])
    print(f"top5_sources 有变化的题: {len(diff)} -> {diff}")
    for k in diff:
        a, b = o[k]["top5_sources"], n[k]["top5_sources"]
        pos = [i + 1 for i in range(max(len(a), len(b))) if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)]
        kind = "同集合换序" if sorted(a) == sorted(b) else "集合不同"
        print(f"  {k}: 变化位次 {pos} ({kind}) recall {o[k]['source_recall']} -> {n[k]['source_recall']}")
        if show:
            print(f"    old {a}\n    new {b}")
    return 1 if down else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(args[0], args[1], "--show-sources" in sys.argv))
