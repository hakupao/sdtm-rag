"""真答: 对本机起的公开档服务逐题发 /api/ask_stream, 存回答、来源、用量、费用, 做机械核对。只连 127.0.0.1。
用法: ask.py <端口> <标签 old|new> <输出 json> [题号,题号]   题面与 PREREG 相同"""
import json
import re
import sys
import time
import urllib.request

port, tag, out = sys.argv[1:4]
Q = {"a1": "LBNRIND 对应哪个受控术语码表？允许填哪些值？",
     "a2": "SDTMIG 规格表的 Controlled Terms 列里，单独一个星号（*）是什么意思？这时申办方该怎么处理？",
     "a3": "一份血样分离出血浆，血浆又分装成几管，这种标本之间的上下级关系在 SDTM 里用哪个数据集表示？关键变量怎么填？",
     "a4": "Inclusion/Exclusion Criteria Not Met 数据集有哪些必填变量？",
     "a5": "采血时间只知道日期和小时，分钟没记录，--DTC 应该怎么填？",
     "a6": "AE 域里哪些变量有指定的 CDISC 码表，哪些变量目前没有码表？",
     "a7": "BDI-II 问卷的条目编码在哪个码表里？"}
IE_REQ = ["STUDYID", "DOMAIN", "USUBJID", "IESEQ", "IETESTCD", "IETEST", "IECAT", "IEORRES", "IESTRESC"]
res = {}
for k in (sys.argv[4].split(",") if len(sys.argv) > 4 else Q):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/ask_stream", method="POST", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"question": Q[k], "model": "haiku-5-5"}).encode())
    t, ev, txt, r = time.time(), None, [], {"question": Q[k], "events": {}}
    with urllib.request.urlopen(req, timeout=300) as resp:
        for line in resp:
            line = line.decode().rstrip("\n")
            if line.startswith("event: "):
                ev = line[7:]
                r["events"][ev] = r["events"].get(ev, 0) + 1
            elif line.startswith("data: "):
                d = json.loads(line[6:])
                if ev == "token":
                    txt.append(d["text"])
                elif ev == "sources":
                    r["sources"] = [[x["chunk_id"], x["section"]] for x in (d if isinstance(d, list) else d["sources"])]
                elif ev in ("done", "error"):
                    r[ev] = d
    a = r["answer"] = "".join(txt)
    r["seconds"] = round(time.time() - t, 1)
    u = (r.get("done") or {}).get("usage") or {}
    r["cost_usd"] = round(u.get("prompt_tokens", 0) * 0.1e-6 + u.get("completion_tokens", 0) * 0.5e-6, 6)
    have = {c.rsplit("#", 1)[0] for c, _ in r.get("sources", [])}
    r["cited_not_in_sources"] = sorted({m for m in re.findall(r"[\w/]+\.md", a) if not any(h.endswith(m) for h in have)})
    r["c_codes"] = sorted(set(re.findall(r"\bC\d{4,6}\b", a)))
    if k == "a4":
        r["missing_vars"] = [v for v in IE_REQ if v not in a]
    res[k] = r
    print(tag, k, "done" in r, "截断", (r.get("done") or {}).get("truncated"), "字数", len(a), "秒", r["seconds"], "费用", r["cost_usd"], "引用不在来源", r["cited_not_in_sources"], "码", r["c_codes"][:12], r.get("missing_vars", ""), r.get("error", ""), flush=True)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("合计费用", round(sum(x["cost_usd"] for x in res.values()), 5))
