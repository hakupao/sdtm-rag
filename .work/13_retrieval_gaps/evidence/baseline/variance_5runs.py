"""基线五趟之间的波动统计。只印题号与计数。用法: .venv/bin/python .work/13_retrieval_gaps/evidence/baseline/variance_5runs.py"""
import itertools
import json

for tag, pat in (("CDISC", ".work/13_retrieval_gaps/evidence/baseline/cdisc140_main_f93144d_run%d.json"),
                 ("STUDY", "data/study/st01/eval/runs/rg13_baseline/study48_run%d.json")):
    runs = [{r["id"]: r for r in json.load(open(pat % i))["results"]} for i in range(1, 6)]
    ids = list(runs[0])
    unstable = sorted(q for q in ids if len({json.dumps(r[q]["top5_sources"]) for r in runs}) > 1)
    rec_unstable = sorted(q for q in ids if len({r[q]["source_recall"] for r in runs}) > 1)
    pair = [sum(a[q]["top5_sources"] != b[q]["top5_sources"] for q in ids) for a, b in itertools.combinations(runs, 2)]
    avgs = [json.load(open(pat % i))["summary"]["source_recall_avg"] for i in range(1, 6)]
    print(f"{tag}: 5 趟 recall_avg={avgs} | recall 有波动的题={rec_unstable} | top5_sources 在 5 趟里不全相同的题 {len(unstable)}: {unstable} "
          f"| 两两之间 top5 不同的题数 min/max={min(pair)}/{max(pair)}")
