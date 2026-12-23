# 测试端口验证 (在 VM 内执行; 不发布宿主端口, 全部经 docker exec)。从 13 的 testport_{prv,prv_ask,pub,pub_ask}.sh 合并改写。
# 新镜像 + 过闸候选 chroma / meta 的副本, 对照线上镜像 + 线上数据的副本。候选目录与线上目录只被 cp / sha256sum 读, 不挂进容器、不被 chromadb 打开。
# env 文件照上次的做法只读挂给测试容器 (本脚本不读不印)。真答题与响应头探测分开, 中间等 40 秒 (上次连发把限流突发额度用完了)。
# study 评测输出只留在 VM 的临时目录 (结束时删除), 只打印题号与计数。"@@" 开头的行给 testport_judge.py 读 (只含 CDISC 公开内容)。
# 用法: { echo NEW_TAG=<sha>; echo TIER=prv|pub; cat 本脚本; } | <在 VM 内 bash -s>
set -eu
R=192.168.100.58/bojiang/sdtm-rag; FP12=433b329d815a; OLD_TAG=aa2cc88eaf6a7b9e57fde159d22d0bd55f434386
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG"; exit 1; }
NEW=$R:$NEW_TAG; OLD=$R:$OLD_TAG
case $TIER in
  prv) ROOT=/Volumes/DevSSD/deploy-data/sdtm-rag; LIVE=sdtm-rag-api; ENVF=/opt/sdtm-rag/.env; XENV="-e SDTM_RAG_DOGFOOD_LOG_OVERRIDE=/tmp/df.md";;
  pub) ROOT=/Volumes/DevSSD/deploy-data/sdtm-rag-public; LIVE=sdtm-rag-public-api; ENVF=/opt/sdtm-rag-public/.env
       XENV="-e SDTM_RAG_INSTANCE=public -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=10.201.8.2 -e FORWARDED_ALLOW_IPS= -e SDTM_RAG_RATE_LIMIT_ENABLED=true -e SDTM_RAG_RATE_LIMIT_PER_MIN=60 -e SDTM_RAG_RATE_LIMIT_BURST=20";;
  *) echo "TIER?"; exit 1;; esac
D=$ROOT/data; CC=chroma_cand_$FP12; CM=meta_cand_$FP12
[ "$(sudo docker inspect $LIVE --format '{{.Config.Image}}')" = "$OLD" ] || { echo "线上镜像不是 aa2cc88"; exit 1; }
sudo test -f $D/$CC/kbsync_gate.json && sudo test -f $D/$CM/meta.yaml || { echo "没有候选"; exit 1; }
sudo docker image inspect "$NEW" >/dev/null 2>&1 || sudo docker pull -q "$NEW" >/dev/null
echo "NEW id=$(sudo docker image inspect "$NEW" --format '{{.Id}}') OLD id=$(sudo docker image inspect "$OLD" --format '{{.Id}}')"
online() { for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api sdtm-rag-public-cloudflared; do sudo docker inspect $c --format '{{.Name}} {{.Config.Image}} {{.State.Status}} {{.State.StartedAt}} r{{.RestartCount}}' | sed 's#192.168.100.58/bojiang/##; s#@sha256:[0-9a-f]*##'; done | tr '\n' ' '; }
dig() { sudo sh -c "cd $D && find $CC $CM -type f -print0 | sort -z | xargs -0 sha256sum" | sha256sum | cut -c1-16; }
B1="$(online)"; C1=$(dig); echo "候选内容摘要 (前) $C1"
W=/tmp/tp15; S=$ROOT/tp15_copy                              # 副本放在数据根之外 (数据盘上)
cleanup() { sudo docker rm -f sdtm-rag-tpnew sdtm-rag-tpold >/dev/null 2>&1 || true; sudo rm -rf $S $W; }
trap cleanup EXIT; cleanup
mkdir -p $W/new $W/old; chmod 777 $W/new $W/old; sudo mkdir -p $S/new $S/old
t=$(date +%s.%N); el() { python3 -c "import time;print(round(time.time()-$t,1))"; }
sudo cp -a $D/chroma $S/old/chroma; sudo cp -a $D/$CC $S/new/chroma; echo "计时: 复制线上 + 候选两份 chroma $(el) 秒; 大小 $(sudo du -sm $S/old/chroma | cut -f1) / $(sudo du -sm $S/new/chroma | cut -f1) MB"
sudo cp -a $D/meta $S/old/meta; sudo cp -a $D/$CM $S/new/meta; sudo chown --reference=$D $S/new $S/old

# ── P: 预演部署会卡的几关 (换入核对: 非 KB 集合的条数与内容摘要; chromadb 版本; 镜像指纹) ──
cat > $W/cols.py <<'PY'
import chromadb, hashlib, json, sys
c = chromadb.PersistentClient(path="/c"); out = {}
for x in c.list_collections():
    col = c.get_collection(x.name); n = col.count(); e = {"count": n}
    if x.name != "sdtm_kb_v1":
        rows = []
        for off in range(0, n, 1000):
            g = col.get(limit=1000, offset=off, include=["documents", "metadatas"]); k = len(g["ids"])
            rows += zip(g["ids"], g["documents"] or [None] * k, g["metadatas"] or [None] * k)
        h = hashlib.sha256()
        for row in sorted(rows, key=lambda r: r[0]): h.update(json.dumps(list(row), sort_keys=True, ensure_ascii=False, default=str).encode() + b"\n")
        e["digest"] = h.hexdigest()[:16]
    out[x.name] = e
print(json.dumps(out))
PY
t=$(date +%s.%N)
for x in new old; do sudo docker run -i --rm --mount type=bind,src=$S/$x/chroma,dst=/c --entrypoint python "$NEW" - < $W/cols.py > $W/cols_$x.json; done; echo "计时: 两次集合摘要 $(el) 秒"
sudo cat $D/$CC/kbsync_gate.json > $W/marker.json
CV=$(sudo docker run --rm --entrypoint python "$NEW" -c "import chromadb;print(chromadb.__version__)")
IFP=$(sudo docker run --rm --entrypoint python "$NEW" -c "from scripts.kb_freshness import kb_fingerprint;from server.config import settings;print(kb_fingerprint(settings.kb_root))" | tail -1)
CV=$CV IFP=$IFP TIER=$TIER python3 - <<'PY'
import json, os
n, o, m = (json.load(open(f"/tmp/tp15/{f}.json")) for f in ("cols_new", "cols_old", "marker"))
f = lambda d: {k: v for k, v in d.items() if k != "sdtm_kb_v1"}
print("P 候选集合", n); print("P 线上集合", o)
print("P 非 KB 集合一致:", f(n) == f(o), "| 非 KB 集合数 候选/线上:", len(f(n)), len(f(o)), "| chromadb 镜像/候选标记:", os.environ["CV"], m.get("chromadb"), "| 镜像指纹 = 候选标记指纹:", os.environ["IFP"] == m["fingerprint"], m["fingerprint"][:12], "| 标记:", {k: m.get(k) for k in ("verdict", "ref", "n_questions", "baseline_full", "candidate_full", "candidate_avg", "regressed_ids", "improved_ids")})
PY

run_tp() {  # $1 new|old  $2 镜像
  if [ $TIER = prv ]; then M="--mount type=bind,src=$D,dst=/app/data,readonly --mount type=bind,src=$S/$1/chroma,dst=/app/data/chroma --mount type=bind,src=$S/$1/meta,dst=/app/data/meta,readonly"
  else M="--mount type=bind,src=$S/$1,dst=/app/data"; fi
  sudo docker run -d --name sdtm-rag-tp$1 --memory 1536m $M --mount type=bind,src=$ENVF,dst=/app/.env,readonly -v $W/$1:/out $XENV "$2" >/dev/null
}
T0=$(date +%s); run_tp new "$NEW"; run_tp old "$OLD"
for x in new old; do c=sdtm-rag-tp$x; ok=0
  for i in $(seq 1 60); do sudo docker exec $c python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 2; done
  [ $ok = 1 ] && echo "$x health ok ($(( $(date +%s) - T0 )) 秒内)" || { echo "$x health FAIL"; exit 1; }
  echo "$x freshness: $(sudo docker exec $c python -m scripts.check_index_freshness 2>&1 | head -2 | tr '\n' ' ') meta.yaml $(sudo sha256sum $S/$x/meta/meta.yaml | cut -c1-12)"
done
free -m | awk '/^Mem:/{print "两个测试容器在跑时可用内存 MB", $7}'

# ── 评测: CDISC 140 (+ 私有档 study), 新旧并行; 之后留出题 v1 / v2, 新旧并行 ──
fail=0; pids=()
for x in new old; do
  sudo docker exec sdtm-rag-tp$x python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output /out/cdisc.json >$W/$x/cdisc.log 2>&1 & pids+=($!)
  [ $TIER = prv ] && { sudo docker exec sdtm-rag-tp$x python -m eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup --collection study_st01 --kb-root data/study/st01/cards --output /out/study.json >$W/$x/study.log 2>&1 & pids+=($!); }
done; for p in "${pids[@]}"; do wait $p || fail=1; done
echo "评测退出码全 0: $([ $fail = 0 ] && echo 是 || echo 否)"
fail=0; pids=()
for x in new old; do for v in v1 v2; do sudo docker exec sdtm-rag-tp$x python -m eval.heldout_gaps.check /out/held_$v.json --set eval/heldout_gaps/heldout_$v.yml >$W/$x/held_$v.log 2>&1 & pids+=($!); done; done
for p in "${pids[@]}"; do wait $p || fail=1; done; echo "留出题退出码全 0: $([ $fail = 0 ] && echo 是 || echo 否)"

# ── 响应头 12 项 + 静态文件 ──
cat > $W/probe.py <<'PY'
import hashlib, json, os, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8000"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
opener = urllib.request.build_opener(NoRedirect)
def req(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {**({"Content-Type": "application/json"} if body is not None else {}), **(headers or {})}
    try: resp = opener.open(urllib.request.Request(B + path, data=data, headers=h, method=method), timeout=300)
    except urllib.error.HTTPError as e: resp = e
    hs = [(k.lower(), v) for k, v in resp.headers.items()]; raw = resp.read(); ck = [v for k, v in hs if k == "set-cookie"]
    skip = ("date", "content-length", "etag", "last-modified", "set-cookie", "x-ratelimit-remaining", "x-ratelimit-reset", "retry-after")
    return raw, {"status": resp.status if hasattr(resp, "status") else resp.code, "names": sorted({k for k, _ in hs}), "values": {k: v for k, v in hs if k not in skip},
                 "cookies": sorted([c.split("=")[0]] + sorted(p.split("=")[0].strip().lower() for p in c.split(";")[1:]) for c in ck)}
if sys.argv[1] == "headers":
    P = [("GET", "/"), ("GET", "/api/health"), ("GET", "/api/info"), ("GET", "/static/app.js"), ("GET", "/openapi.json"), ("GET", "/docs"), ("GET", "/no-such-path"), ("GET", "/login"),
         ("POST", "/login", {"password": "wrong-on-purpose"}), ("POST", "/api/ask", {}), ("POST", "/api/flag", {}), ("GET", "/api/info", None, {"X-Forwarded-Proto": "https", "CF-Connecting-IP": "203.0.113.9"})]
    out = []
    for p in P:
        raw, r = req(*p); out.append({"probe": f"{p[0]} {p[1]}{' +fwd' if len(p) > 3 else ''}", **r})
        if p[:2] == ("GET", "/api/info") and len(p) == 2: info = json.loads(raw)
        if p[:2] == ("GET", "/"): idx = hashlib.sha256(raw).hexdigest()[:16]
    files = {os.path.relpath(os.path.join(d, f), "/app/webchat"): hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()[:16] for d, _, fs in os.walk("/app/webchat") for f in fs if "/tests" not in d}
    json.dump({"probes": out, "info_keys": sorted(info), "index_fresh": info.get("index_fresh"), "chunk_count": info.get("chunk_count"), "index_sha": idx, "files": files}, open("/out/headers.json", "w"))
else:
    for a in json.load(open("/out/asks.json")):
        raw, r = req("POST", "/api/ask", a["body"]); open(f"/out/ask_{a['id']}.json", "wb").write(raw); json.dump(r, open(f"/out/ask_{a['id']}_meta.json", "w")); print(sys.argv[2], a["id"], r["status"], flush=True)
PY
TIER=$TIER python3 - <<'PY'
import json, os
sv = {"id": "h2_11", "body": {"question": "List the Required variables of the SV domain.", "model": "sonnet-5-5", "corpus": "cdisc"}}
q = lambda i, t: {"id": i, "body": {"question": t, "model": "haiku-5-5"}}
q03 = q("q03", "What are the key assumptions for adverse event data collection and coding?")
new = [sv] if os.environ["TIER"] == "prv" else [q03, q("h2_01", "Which variables are Expected (Core = Exp) in the PR domain?"), q("a3", "一份血样分离出血浆，血浆又分装成几管，这种标本之间的上下级关系在 SDTM 里用哪个数据集表示？关键变量怎么填？")]
json.dump(new, open("/tmp/tp15/new/asks.json", "w")); json.dump([sv] if os.environ["TIER"] == "prv" else [q03], open("/tmp/tp15/old/asks.json", "w"))
PY
for x in new old; do sudo docker cp $W/probe.py sdtm-rag-tp$x:/tmp/probe.py >/dev/null; sudo docker exec sdtm-rag-tp$x python /tmp/probe.py headers; done
sleep 40
for x in new old; do sudo docker exec sdtm-rag-tp$x python /tmp/probe.py ask $x & done; wait

python3 - <<'PY'
import glob, json, os
W = "/tmp/tp15"; L = lambda x, f: json.load(open(f"{W}/{x}/{f}.json"))
for f in ("cdisc", "study"):
    if not os.path.exists(f"{W}/new/{f}.json"): continue
    n, o = ({r["id"]: r for r in L(x, f)["results"]} for x in ("new", "old")); assert set(n) == set(o) and len(n) >= 50
    rec = lambda d: {k: r["source_recall"] for k, r in d.items()}; rn, ro = rec(n), rec(o)
    diff = sorted(k for k in n if n[k]["top5_sources"] != o[k]["top5_sources"])
    print(f, "题数", len(n), "满分 new/old", sum(v == 1 for v in rn.values()), sum(v == 1 for v in ro.values()), "avg", L("new", f)["summary"]["source_recall_avg"], L("old", f)["summary"]["source_recall_avg"], "| 下降", sorted(k for k in rn if rn[k] < ro[k]), "上升", sorted(k for k in rn if rn[k] > ro[k]), "| top5 有变化", len(diff), diff)
    if f == "cdisc": print("@@CDISC " + json.dumps({"new": {"recall": rn, "top5": {k: r["top5_sources"] for k, r in n.items()}}, "old": {"recall": ro, "top5": {k: r["top5_sources"] for k, r in o.items()}}}, ensure_ascii=False))
for v in ("v1", "v2"):
    out = {}
    for x in ("new", "old"):
        d = L(x, f"held_{v}"); assert len(d["results"]) >= 30
        out[x] = {"summary": d["summary"], "green": {r["id"]: r["green"] for r in d["results"]}}
    print("留出题", v, "new", out["new"]["summary"], "| 新旧红绿不同的题", sorted(k for k in out["new"]["green"] if out["new"]["green"][k] != out["old"]["green"][k]))
    print(f"@@HELDOUT_{v} " + json.dumps(out, ensure_ascii=False))
n, o = L("new", "headers"), L("old", "headers"); assert len(n["probes"]) == 12 and len(n["files"]) >= 20
bad = [a["probe"] for a, b in zip(n["probes"], o["probes"]) if a != b]
print("响应头 12 项, 不同的:", bad, "| 状态码", [a["status"] for a in n["probes"]], "| /api/info 键相同:", n["info_keys"] == o["info_keys"], len(n["info_keys"]), "| index_fresh / chunk_count new:", n["index_fresh"], n["chunk_count"], "old:", o["index_fresh"], o["chunk_count"])
print("首页 sha 相同:", n["index_sha"] == o["index_sha"], "| 静态文件", len(n["files"]), len(o["files"]), "不同的:", sorted(k for k in set(n["files"]) | set(o["files"]) if n["files"].get(k) != o["files"].get(k)))
for x in ("new", "old"):
    for a in L(x, "asks"):
        i = a["id"]; m = L(x, f"ask_{i}_meta"); raw = open(f"{W}/{x}/ask_{i}.json", encoding="utf-8").read()
        if m["status"] != 200: print("ASK", x, i, m["status"], raw[:200]); continue
        j = json.loads(raw)
        print("ASK", x, i, 200, j["model_used"], j.get("usage"), "续写", j.get("continue_rounds", 0), "截断", j.get("truncated", False), "字数", len(j["answer"]), "来源", len(j["sources"]))
        print(f"@@ASK_{x}_{i} " + json.dumps({"id": i, "arm": x, "header": m, **{k: j.get(k) for k in ("answer", "model_used", "usage", "continue_rounds", "truncated")}, "sources": [{k: s.get(k) for k in ("chunk_id", "source", "section")} for s in j["sources"]]}, ensure_ascii=False))
PY
for x in new old; do echo "$x 日志: structured_count_violation $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c structured_count_violation) llm_failed $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c llm_failed)"; done
C2=$(dig); B2="$(online)"
echo "候选没有被动过: $([ $C1 = $C2 ] && echo 是 || echo 否) | 线上四个容器没有变化: $([ "$B1" = "$B2" ] && echo 是 || echo "否 [$B1] → [$B2]")"
cleanup; echo "残留: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(sudo ls $ROOT | grep tp15 | tr '\n' ' ')$(ls -d $W 2>/dev/null)]"
echo TPDONE
