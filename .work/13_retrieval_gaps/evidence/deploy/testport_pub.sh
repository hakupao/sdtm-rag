# 检索修复上线 (13): 测试端口验证 · 公开档 (在 VM 内执行; 不发布宿主端口, 全部经 docker exec)。
# 新镜像 (第一行 NEW_TAG=<40 位提交号>) 对线上镜像 b31d27a。两个临时容器各用公开线上 chroma / meta 的一份副本 (放在 /tmp/tpp, 结束时删除;
# quota 库不复制, 由容器在副本目录里新建, 不碰线上的账本); 档位与限流设置照 deploy/container/compose.public.yml。
# 公开站的 env 文件只读挂载 (与正式部署的验收容器相同; 本脚本不读不印它的内容) —— 真答题要用线上那把答题 key 和线上的模型设置。
# 网络: 默认网桥 (能出网; 临时容器没有入站端口, 不加入 sdtm-rag-public 网络, 不改那张网络的成员数)。
# 用法: { echo NEW_TAG=<sha>; cat 本脚本; } | <在 VM 内 bash -s>
# 以 "@@" 开头的行是给本机脚本 (testport_judge.py) 读的机器可读结果 (只含 CDISC 公开内容)。
set -eu
PD=/Volumes/DevSSD/deploy-data/sdtm-rag-public
R=192.168.100.58/bojiang/sdtm-rag
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG=<40 位提交号>"; exit 1; }
NEW=$R:$NEW_TAG
OLD=$(sudo docker inspect sdtm-rag-public-api --format '{{.Config.Image}}')
[ "$OLD" = "$R:b31d27af7599e5986e2b70c83058fd0c5a1f0fdd" ] || { echo "公开线上镜像不是 b31d27a: ${OLD##*:}"; exit 1; }
sudo docker image inspect "$NEW" >/dev/null 2>&1 || sudo docker pull -q "$NEW" >/dev/null
echo "NEW=${NEW##*:} OLD=${OLD##*:}"
online() { for c in sdtm-rag-public-api sdtm-rag-api sdtm-rag-public-cloudflared; do sudo docker inspect $c --format '{{.Name}} {{.Config.Image}} {{.State.Status}} {{.State.StartedAt}} r{{.RestartCount}}' | sed 's#192.168.100.58/bojiang/##'; done | tr '\n' ' '; }
pubfiles() { echo "chroma listing=$(sudo find $PD/data/chroma -printf '%P|%i|%s|%y\n' | sort | sha256sum | cut -c1-16) meta=$(sudo sha256sum $PD/data/meta/meta.yaml | cut -c1-16) quota 文件数=$(sudo ls $PD/data | grep -c '^quota')"; }
ONLINE_BEFORE="$(online)"; PUB_BEFORE="$(pubfiles)"
W=/tmp/tpp
cleanup() {
  sudo docker rm -f sdtm-rag-tppubnew sdtm-rag-tppubold >/dev/null 2>&1 || true
  sudo rm -rf /tmp/tpp
}
trap cleanup EXIT
cleanup
mkdir -p $W/new/out $W/old/out; chmod 777 $W/new/out $W/old/out
for x in new old; do
  sudo mkdir -p $W/$x/data && sudo cp -a $PD/data/chroma $PD/data/meta $W/$x/data/ && sudo chown --reference=$PD/data $W/$x/data
done
run_tp() {  # $1 容器名  $2 数据副本  $3 输出目录  $4 镜像
  sudo docker run -d --name "$1" --memory 1536m \
    --mount type=bind,src=$2,dst=/app/data \
    --mount type=bind,src=/opt/sdtm-rag-public/.env,dst=/app/.env,readonly \
    -v "$3":/out -e SDTM_RAG_INSTANCE=public -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=10.201.8.2 -e FORWARDED_ALLOW_IPS= \
    -e SDTM_RAG_RATE_LIMIT_ENABLED=true -e SDTM_RAG_RATE_LIMIT_PER_MIN=60 -e SDTM_RAG_RATE_LIMIT_BURST=20 "$4" >/dev/null
}
wait_health() {
  for i in $(seq 1 60); do sudo docker exec "$1" python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && return 0; sleep 3; done
  return 1
}
T0=$(date +%s)
run_tp sdtm-rag-tppubnew $W/new/data $W/new/out "$NEW"
run_tp sdtm-rag-tppubold $W/old/data $W/old/out "$OLD"
for x in new old; do
  c=sdtm-rag-tppub$x
  wait_health $c && echo "$x health ok (起容器后 $(( $(date +%s) - T0 )) 秒内)" || { echo "$x health FAIL; 拒绝启动的报错行数=$(sudo docker logs $c 2>&1 | grep -ciE 'refuses to start|bad quota setting|unknown quota setting')"; sudo docker logs --tail 15 $c 2>&1 | cut -c1-200; exit 1; }
  echo "$x freshness: $(sudo docker exec $c python -m scripts.check_index_freshness 2>&1 | head -2 | tr '\n' ' ')"
  echo "$x stamp: $(sudo docker exec $c sh -c 'grep -E "kb_fingerprint|total_chunks" /app/data/chroma/ingested_at_commit.txt' | tr '\n' ' ')"
  sudo docker exec $c python -c "
import chromadb, json, urllib.request
c = chromadb.PersistentClient(path='/app/data/chroma')
print('$x collections', {x.name: c.get_collection(x.name).count() for x in c.list_collections()})
i = json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/info', timeout=10))
json.dump(sorted(i), open('/out/info_keys.json', 'w'))
print('$x info keys', len(i), sorted(i), 'chunk_count', i.get('chunk_count'), 'index_fresh', i.get('index_fresh'), '可选模型', [(m['id'], m.get('verified')) for m in i.get('selectable_models', [])], 'quota 键', sorted(i.get('quota') or {}))
from server.config import settings
from server import quota
print('$x 开关 (只有布尔与档位):', {'instance': settings.instance, 'auth_enabled': settings.auth_enabled, 'rate_limit_enabled': settings.rate_limit_enabled, 'security_headers_enabled': settings.security_headers_enabled, 'quota_app_enabled': quota.app_enabled(settings), 'web_search_enabled': settings.web_search_enabled})
print('$x 三个新开关的生效值 (旧镜像没有这三个设置 → None):', {k: getattr(settings, k, None) for k in ('domain_attribute_facts_enabled', 'spec_seat_by_ask_enabled', 'generic_var_usage_inject_enabled')})
"
done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tpp/new/out/info_keys.json")); o = json.load(open("/tmp/tpp/old/out/info_keys.json"))
assert len(n) >= 5 and len(o) >= 5, "没有取到 /api/info 的键"      # 公开档的 /api/info 只有 7 个键
print("/api/info 键集 new/old:", len(n), len(o), "相同" if n == o else f"不同 只在新 {sorted(set(n)-set(o))} 只在旧 {sorted(set(o)-set(n))}")
PY

# ── T2 / T3: CDISC 140, 两边并行 ──
for x in new old; do
  sudo docker exec sdtm-rag-tppub$x python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output /out/cdisc.json >$W/$x/out/cdisc.log 2>&1 &
done
wait
python3 - <<'PY'
import json
EXPECT15 = {"q22","q44","s03","s05","q58","q59","q62","q94","q95","q97","q101","q36","q78","q88","q89"}
def load(p):
    d = json.load(open(p)); rs = d["results"]
    assert len(rs) >= 40, (p, len(rs))
    return d["summary"], {r["id"]: r["source_recall"] for r in rs}, {r["id"]: r["top5_sources"] for r in rs}
sn, n, tn = load("/tmp/tpp/new/out/cdisc.json"); so, o, to = load("/tmp/tpp/old/out/cdisc.json")
assert set(n) == set(o), "新旧题号不同"
diff = sorted(k for k in o if tn[k] != to[k])
print("cdisc n new/old", len(n), len(o), "avg new/old", sn["source_recall_avg"], so["source_recall_avg"], "full new/old", sum(v == 1.0 for v in n.values()), sum(v == 1.0 for v in o.values()),
      "| recall 下降的题", sorted(k for k in n if n[k] < o[k]), "上升的题", sorted(k for k in n if n[k] > o[k]),
      "| notperfect_new", sorted(k for k, v in n.items() if v != 1.0), "notperfect_old", sorted(k for k, v in o.items() if v != 1.0))
print("cdisc top5_sources 有变化的题", len(diff), diff)
print("cdisc T3: 落在 15 题内", len(set(diff) & EXPECT15), "| 15 题里没变的", sorted(EXPECT15 - set(diff)), "| 15 题之外多出来的", sorted(set(diff) - EXPECT15))
print("@@CDISC " + json.dumps({"new": {"recall": n, "top5": tn}, "old": {"recall": o, "top5": to}}, ensure_ascii=False))
PY

# ── T4: 留出题 v1 / v2 (新镜像 + 公开数据根的 meta.yaml 副本) ──
for v in v1 v2; do
  sudo docker exec sdtm-rag-tppubnew python -m eval.heldout_gaps.check /out/heldout_$v.json --set eval/heldout_gaps/heldout_$v.yml > $W/new/out/heldout_$v.log 2>&1 || { echo "heldout $v 退出码非 0"; tail -5 $W/new/out/heldout_$v.log; exit 1; }
  grep -E '^(GREEN|RED|SUMMARY)' $W/new/out/heldout_$v.log
  python3 -c "
import json; d = json.load(open('/tmp/tpp/new/out/heldout_$v.json')); rs = d['results']; assert len(rs) >= 30
print('@@HELDOUT_$v ' + json.dumps({'summary': d['summary'], 'green': {r['id']: r['green'] for r in rs}, 'has_facts': {r['id']: r['has_facts'] for r in rs}, 'top15': {r['id']: [c['chunk_id'] for c in r['top15']] for r in rs}}, ensure_ascii=False))"
done

# ── T7: 13 个响应头探测 (第 13 项是真答题: 140 题里没有受影响的 q03, 新旧各一次) ──
cat > $W/hprobe.py <<'PY'
import json, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8000"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
opener = urllib.request.build_opener(NoRedirect)
ASK_Q = "What are the key assumptions for adverse event data collection and coding?"   # eval/test_set_v3.yml 的 q03 (不在成对比较有变化的 37 题里)
def req(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"} if body is not None else {}
    h.update(headers or {})
    r = urllib.request.Request(B + path, data=data, headers=h, method=method)
    try: resp = opener.open(r, timeout=300)
    except urllib.error.HTTPError as e: resp = e
    hs = [(k.lower(), v) for k, v in resp.headers.items()]
    raw = resp.read()
    status = resp.status if hasattr(resp, "status") else resp.code
    if body and body.get("question"):
        open("/out/ask_q03.json", "wb").write(raw)
        json.dump({"status": status}, open("/out/ask_q03_status.json", "w"))
    cookies = [v for k, v in hs if k == "set-cookie"]
    return {"status": status, "names": sorted({k for k, _ in hs}),
            "values": {k: v for k, v in hs if k not in ("date", "content-length", "etag", "last-modified", "set-cookie", "x-ratelimit-remaining", "x-ratelimit-reset", "retry-after")},
            "cookie_attrs": [sorted(p.split("=")[0].strip().lower() for p in c.split(";")[1:]) for c in cookies],
            "cookie_names": sorted(c.split("=")[0] for c in cookies)}
probes = [("GET", "/", None, None), ("GET", "/api/health", None, None), ("GET", "/api/info", None, None),
          ("GET", "/static/app.js", None, None), ("GET", "/openapi.json", None, None), ("GET", "/docs", None, None),
          ("GET", "/no-such-path", None, None), ("GET", "/login", None, None),
          ("POST", "/login", {"password": "wrong-on-purpose"}, None),
          ("POST", "/api/ask", {}, None),
          ("POST", "/api/flag", {}, None),
          ("GET", "/api/info", None, {"X-Forwarded-Proto": "https", "CF-Connecting-IP": "203.0.113.9"}),
          ("POST", "/api/ask", {"question": ASK_Q}, None)]
out = [{"probe": f"{m} {p}" + (" +fwd" if h else "") + (" +q" if b and b.get("question") else ""), **req(m, p, b, h)} for m, p, b, h in probes]
json.dump(out, open("/out/headers.json", "w"))
PY
for x in new old; do sudo docker cp $W/hprobe.py sdtm-rag-tppub$x:/tmp/hprobe.py >/dev/null; sudo docker exec sdtm-rag-tppub$x python /tmp/hprobe.py; done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tpp/new/out/headers.json")); o = json.load(open("/tmp/tpp/old/out/headers.json"))
assert len(n) == len(o) == 13 and all(len(r["names"]) >= 3 for r in n + o), "探测没有拿到响应头"
bad = 0
for a, b in zip(n, o):
    assert a["probe"] == b["probe"]
    same = (a["status"], a["names"], a["values"], a["cookie_attrs"], a["cookie_names"]) == (b["status"], b["names"], b["values"], b["cookie_attrs"], b["cookie_names"])
    bad += not same
    print(f'  {a["probe"]:28s} status new/old {a["status"]}/{b["status"]}  头 {len(a["names"])}/{len(b["names"])}  cookie {len(a["cookie_names"])}/{len(b["cookie_names"])}  {"相同" if same else "不同"}')
    if not same:
        print("     只在新:", sorted(set(a["names"]) - set(b["names"])), "只在旧:", sorted(set(b["names"]) - set(a["names"])),
              "值不同的头:", sorted(k for k in set(a["values"]) & set(b["values"]) if a["values"][k] != b["values"][k]), "cookie 属性 new/old:", a["cookie_attrs"], b["cookie_attrs"])
print("H 新镜像出现过的全部响应头名:", sorted({k for r in n for k in r["names"]}))
print("H 逐项不同的探测数:", bad, "| 真答题 status new/old:", n[-1]["status"], o[-1]["status"])
PY

# ── T8: 新镜像上再真答两题 (h2_01: F-2 有计数核对; B03: F-1) ──
cat > $W/askx.py <<'PY'
import json, urllib.request, urllib.error
QS = {"h2_01": "Which variables are Expected (Core = Exp) in the PR domain?",
      "B03": "研究者在一条不良事件里写了“头痛伴恶心”两个症状，--TERM 应该原样保留还是拆成多条记录？"}
for qid, q in QS.items():
    r = urllib.request.Request("http://127.0.0.1:8000/api/ask", data=json.dumps({"question": q}).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try: resp = urllib.request.urlopen(r, timeout=300); status = resp.status
    except urllib.error.HTTPError as e: resp = e; status = e.code
    open(f"/out/ask_{qid}.json", "wb").write(resp.read())
    json.dump({"status": status}, open(f"/out/ask_{qid}_status.json", "w"))
    print("ASK", qid, "status", status)
PY
sudo docker cp $W/askx.py sdtm-rag-tppubnew:/tmp/askx.py >/dev/null; sudo docker exec sdtm-rag-tppubnew python /tmp/askx.py
python3 - <<'PY'
import json, os
for x, ids in (("new", ("q03", "h2_01", "B03")), ("old", ("q03",))):
    for qid in ids:
        st = json.load(open(f"/tmp/tpp/{x}/out/ask_{qid}_status.json"))["status"]
        raw = open(f"/tmp/tpp/{x}/out/ask_{qid}.json", encoding="utf-8").read()
        if st != 200:
            print(f"ASK {x} {qid}: status {st} 正文前 200 字: {raw[:200]!r}"); continue
        j = json.loads(raw)
        print(f"ASK {x} {qid}: 200 model_used {j['model_used']} usage {j.get('usage')} 续写轮 {j.get('continue_rounds', 0)} 截断 {j.get('truncated', False)} 答案字数 {len(j['answer'])} 来源 {len(j['sources'])} 响应键 {sorted(j)}")
        print(f"@@ASK_pub_{x}_{qid} " + json.dumps({"id": qid, "answer": j["answer"], "model_used": j["model_used"], "usage": j.get("usage"),
              "continue_rounds": j.get("continue_rounds", 0), "truncated": j.get("truncated", False), "quota_keys": sorted(j.get("quota") or {}),
              "sources": [{k: s.get(k) for k in ("chunk_id", "source", "section")} for s in j["sources"]]}, ensure_ascii=False))
PY
for x in new old; do echo "$x 测试容器日志: structured_count_violation $(sudo docker logs sdtm-rag-tppub$x 2>&1 | grep -c structured_count_violation) 条, llm_failed $(sudo docker logs sdtm-rag-tppub$x 2>&1 | grep -c llm_failed) 条, 拒绝启动 $(sudo docker logs sdtm-rag-tppub$x 2>&1 | grep -ciE 'refuses to start') 条"; done

# ── U: 静态文件清单与首页, 新旧对比 ──
cat > $W/uprobe.py <<'PY'
import json, os, hashlib, urllib.request
html = urllib.request.urlopen("http://127.0.0.1:8000/", timeout=10).read()
files = {os.path.relpath(os.path.join(d, f), "/app/webchat"): hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()[:16] for d, _, fs in os.walk("/app/webchat") for f in fs if "/tests" not in d}
json.dump({"files": files, "index_sha": hashlib.sha256(html).hexdigest()[:16]}, open("/out/ui.json", "w"))
PY
for x in new old; do sudo docker cp $W/uprobe.py sdtm-rag-tppub$x:/tmp/uprobe.py >/dev/null; sudo docker exec sdtm-rag-tppub$x python /tmp/uprobe.py; done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tpp/new/out/ui.json")); o = json.load(open("/tmp/tpp/old/out/ui.json"))
assert len(n["files"]) >= 20 and len(o["files"]) >= 20, "没取到静态文件"
print("U 首页 sha new/old:", n["index_sha"], o["index_sha"], "| 静态文件数 new/old:", len(n["files"]), len(o["files"]), "| 清单与内容逐个相同:", n["files"] == o["files"],
      "| 不同的文件:", sorted(k for k in set(n["files"]) | set(o["files"]) if n["files"].get(k) != o["files"].get(k)))
PY

echo "线上之前: [$ONLINE_BEFORE]"
echo "线上之后: [$(online)]"
echo "公开线上数据之前: [$PUB_BEFORE] 之后: [$(pubfiles)]"
IP=$(sudo docker inspect sdtm-rag-public-api --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
echo "health: 公开 $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://$IP:8000/api/health) 私有 $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health); 公开网络成员数 $(sudo docker network inspect sdtm-rag-public --format '{{len .Containers}}')"
cleanup
echo "残留检查: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(ls -d /tmp/tpp 2>/dev/null)]"
echo TPDONE
