"""逐条比对执行者与判定人的判定。用法 (仓根): python3 <本文件>"""
import json, re
from collections import Counter
from pathlib import Path
D = Path(__file__).resolve().parent
BAD = {"带引用·无依据", "引用不可追溯", "事实错"}
ex = {x["id"]: x for x in json.loads((D / "executor_verdicts.json").read_text(encoding="utf-8"))}
jd = {}
for l in (D / "judge_report.md").read_text(encoding="utf-8").split("\n"):
    m = re.match(r"\|\s*\**((?:Q|Obs)\d-S\d\d)\**\s*\|\s*\**([^|*]+?)\**\s*\|", l)
    if m: assert m[1] not in jd, m[1]; jd[m[1]] = m[2]
assert set(ex) == set(jd), set(ex) ^ set(jd)
cls = lambda v: "不通过" if v in BAD else "待裁" if v == "存疑" else "不影响"
print("条数", len(ex), "| 判定相同", sum(ex[i]["executor"] == jd[i] for i in ex))
print("执行者", dict(Counter(x["executor"] for x in ex.values()))); print("判定人", dict(Counter(jd.values())))
print("\n不相同, 或两边任一判为不通过 / 存疑的:")
for i in ex:
    a, b = ex[i]["executor"], jd[i]
    if a != b or cls(a) != "不影响": print(f"{i} | 执行者 {a} | 判定人 {b} | {'相同' if a == b else '不同'} | {ex[i]['statement']}")
print("\n逐题 (执行者 / 判定人 / 合并):")
for q in ("Q1", "Q2", "Q3", "Q4", "Q5", "Obs2", "Obs5"):
    ids = [i for i in ex if i.startswith(q + "-")]
    r = lambda f: "不通过" if any(cls(f(i)) == "不通过" for i in ids) else "待裁" if any(cls(f(i)) == "待裁" for i in ids) else "通过"
    a, b = r(lambda i: ex[i]["executor"]), r(lambda i: jd[i]); both = [i for i in ids if cls(ex[i]["executor"]) == cls(jd[i]) == "不通过"]
    print(q, len(ids), "|", a, "|", b, "|", "不通过 (两边都判不通过的: " + ", ".join(both) + ")" if both else "通过" if a == b == "通过" else "待裁")
