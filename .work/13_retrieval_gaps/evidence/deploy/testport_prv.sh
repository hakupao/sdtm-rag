# 检索修复上线 (13): 测试端口验证 · 私有档 (在 VM 内执行; 不发布宿主端口, 全部经 docker exec)。
# 从 12 的 deploy_r3/testport.sh 复制后改: 线上镜像改为 b31d27a; top5 差异打印题号并与本机那 15 题比对 (T3); 加留出题 v1 / v2 的机械判定 (T4);
# 第 13 项探测 (真答题) 改为留出题 h2_11 + 私有档能选的最便宜的模型 + corpus=cdisc (不走判库模型), 兼作 T8 的私有档那一道; 新镜像打印三个开关的生效值。
# 新镜像 (第一行 NEW_TAG=<40 位提交号>) 对线上镜像, 各用线上 chroma 的一份副本, 线上 meta / 生产 .env 只读挂载 (不读不印)。
# 用法: { echo NEW_TAG=<sha>; cat 本脚本; } | <在 VM 内 bash -s>
# 线上目录只被 cp 读; 副本放在数据根之外, 结束时删除。study 评测输出含研究标识, 只留在 VM 的 /tmp/tp (结束时删除), 只打印题号与计数。
# 以 "@@" 开头的行是给本机脚本 (testport_judge.py) 读的机器可读结果 (只含 CDISC 公开内容)。
set -eu
D=/Volumes/DevSSD/deploy-data/sdtm-rag
R=192.168.100.58/bojiang/sdtm-rag
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG=<40 位提交号>"; exit 1; }
NEW=$R:$NEW_TAG
OLD=$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}}')
[ "$OLD" = "$R:b31d27af7599e5986e2b70c83058fd0c5a1f0fdd" ] || { echo "线上镜像不是 b31d27a: ${OLD##*:}"; exit 1; }
sudo docker image inspect "$NEW" >/dev/null 2>&1 || sudo docker pull -q "$NEW" >/dev/null
echo "NEW=${NEW##*:} OLD=${OLD##*:}"
echo "NEW image id=$(sudo docker image inspect "$NEW" --format '{{.Id}}') OLD image id=$(sudo docker image inspect "$OLD" --format '{{.Id}}')"
ONLINE_BEFORE="$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')"
for n in chroma_tp_new chroma_tp_old; do sudo rm -rf $D/$n; done
sudo cp -a $D/data/chroma $D/chroma_tp_new
sudo cp -a $D/data/chroma $D/chroma_tp_old
W=/tmp/tp; sudo rm -rf $W; mkdir -p $W/new $W/old; chmod 777 $W/new $W/old
cleanup() {  # 中途出错也清掉临时容器与副本 (set -e 下断言失败会直接退出)
  sudo docker rm -f sdtm-rag-tpnew sdtm-rag-tpold >/dev/null 2>&1 || true
  for n in chroma_tp_new chroma_tp_old; do sudo rm -rf $D/$n; done
  sudo rm -rf /tmp/tp
}
trap cleanup EXIT
sudo docker rm -f sdtm-rag-tpnew sdtm-rag-tpold >/dev/null 2>&1 || true
run_tp() {  # $1 容器名  $2 chroma 副本  $3 输出目录  $4 镜像
  sudo docker run -d --name "$1" --memory 1536m \
    --mount type=bind,src=$D/data,dst=/app/data,readonly \
    --mount type=bind,src=$D/$2,dst=/app/data/chroma \
    --mount type=bind,src=/opt/sdtm-rag/.env,dst=/app/.env,readonly \
    -v "$3":/out -e SDTM_RAG_DOGFOOD_LOG_OVERRIDE=/tmp/df.md "$4" >/dev/null
}
wait_health() {
  for i in $(seq 1 60); do sudo docker exec "$1" python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && return 0; sleep 3; done
  return 1
}
T0=$(date +%s)
run_tp sdtm-rag-tpnew chroma_tp_new $W/new "$NEW"
run_tp sdtm-rag-tpold chroma_tp_old $W/old "$OLD"
for x in new old; do
  wait_health sdtm-rag-tp$x && echo "$x health ok (起容器后 $(( $(date +%s) - T0 )) 秒内)" || { echo "$x health FAIL"; sudo docker logs --tail 40 sdtm-rag-tp$x 2>&1 | cut -c1-300; exit 1; }
  echo "$x freshness: $(sudo docker exec sdtm-rag-tp$x python -m scripts.check_index_freshness 2>&1 | head -2 | tr '\n' ' ')"
  echo "$x stamp: $(sudo docker exec sdtm-rag-tp$x sh -c 'grep -E "kb_fingerprint|total_chunks" /app/data/chroma/ingested_at_commit.txt' | tr '\n' ' ')"
  sudo docker exec sdtm-rag-tp$x python -c "
import chromadb, yaml, json, urllib.request
c = chromadb.PersistentClient(path='/app/data/chroma')
print('$x collections', {x.name: c.get_collection(x.name).count() for x in c.list_collections()})
m = yaml.safe_load(open('/app/data/meta/meta.yaml'))
print('$x meta model_defhome', len(m['model_defhome']), 'EPOCH ->', m['model_defhome']['EPOCH'])
i = json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/info', timeout=10))
json.dump(sorted(i), open('/out/info_keys.json', 'w'))
print('$x info keys', len(i), 'bad', [k for k in ('tier','providers','quota') if k in i], 'chunk_count', i['chunk_count'], 'index_fresh', i['index_fresh'])
from server.config import settings
from server import quota
print('$x 开关 (只有布尔与档位):', {'instance': settings.instance, 'auth_enabled': settings.auth_enabled, 'rate_limit_enabled': settings.rate_limit_enabled, 'security_headers_enabled': settings.security_headers_enabled, 'quota_app_enabled': quota.app_enabled(settings)})
print('$x 三个新开关的生效值 (旧镜像没有这三个设置 → None):', {k: getattr(settings, k, None) for k in ('domain_attribute_facts_enabled', 'spec_seat_by_ask_enabled', 'generic_var_usage_inject_enabled')})
"
done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tp/new/info_keys.json")); o = json.load(open("/tmp/tp/old/info_keys.json"))
assert len(n) >= 10 and len(o) >= 10, "没有取到 /api/info 的键"
print("/api/info 键集 new/old:", len(n), len(o), "相同" if n == o else f"不同 只在新 {sorted(set(n)-set(o))} 只在旧 {sorted(set(o)-set(n))}")
print("/api/info 键:", n)
PY

# ── 评测: CDISC 140 + study, 两边并行 ───────────────────────────────────────
for x in new old; do
  sudo docker exec sdtm-rag-tp$x python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output /out/cdisc.json >$W/$x/cdisc.log 2>&1 &
  sudo docker exec sdtm-rag-tp$x python -m eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup --collection study_st01 --kb-root data/study/st01/cards --output /out/study48.json >$W/$x/study.log 2>&1 &
done
wait
python3 - <<'PY'
import json
EXPECT15 = {"q22","q44","s03","s05","q58","q59","q62","q94","q95","q97","q101","q36","q78","q88","q89"}   # 本机同进程成对比较的 15 题 (stage2_report §5)
def load(p):
    d = json.load(open(p)); rs = d["results"]
    assert len(rs) >= 40, (p, len(rs))                       # 抽取端下限: 结果为空时下面的比较会变成永真
    return d["summary"], {r["id"]: r["source_recall"] for r in rs}, {r["id"]: r["top5_sources"] for r in rs}
for f in ("cdisc", "study48"):
    sn, n, tn = load(f"/tmp/tp/new/{f}.json"); so, o, to = load(f"/tmp/tp/old/{f}.json")
    assert set(n) == set(o), "新旧题号不同"
    down = sorted(k for k in n if n[k] < o[k]); up = sorted(k for k in n if n[k] > o[k])
    diff = sorted(k for k in o if tn[k] != to[k])
    print(f, "n new/old", len(n), len(o), "avg new/old", sn["source_recall_avg"], so["source_recall_avg"],
          "full new/old", sum(v == 1.0 for v in n.values()), sum(v == 1.0 for v in o.values()),
          "| recall 下降的题", down, "上升的题", up,
          "| notperfect_new", sorted(k for k, v in n.items() if v != 1.0), "notperfect_old", sorted(k for k, v in o.items() if v != 1.0),
          "| top5_nonempty_new", sum(bool(v) for v in tn.values()))
    print(f, "top5_sources 有变化的题", len(diff), diff)
    if f == "cdisc":
        print("cdisc T3: 落在 15 题内", len(set(diff) & EXPECT15), "| 15 题里没变的", sorted(EXPECT15 - set(diff)), "| 15 题之外多出来的", sorted(set(diff) - EXPECT15))
        print("@@CDISC " + json.dumps({"new": {"recall": n, "top5": tn}, "old": {"recall": o, "top5": to}}, ensure_ascii=False))
PY

# ── T4: 留出题 v1 / v2 的机械判定 (只在新镜像; 旧镜像没有 eval/heldout_gaps) ──
for v in v1 v2; do
  sudo docker exec sdtm-rag-tpnew python -m eval.heldout_gaps.check /out/heldout_$v.json --set eval/heldout_gaps/heldout_$v.yml > $W/new/heldout_$v.log 2>&1 || { echo "heldout $v 退出码非 0"; tail -5 $W/new/heldout_$v.log; exit 1; }
  grep -E '^(GREEN|RED|SUMMARY)' $W/new/heldout_$v.log
  python3 -c "
import json; d = json.load(open('/tmp/tp/new/heldout_$v.json')); rs = d['results']; assert len(rs) >= 30
print('@@HELDOUT_$v ' + json.dumps({'summary': d['summary'], 'green': {r['id']: r['green'] for r in rs}, 'has_facts': {r['id']: r['has_facts'] for r in rs}, 'top15': {r['id']: [c['chunk_id'] for c in r['top15']] for r in rs}}, ensure_ascii=False))"
done

# ── H: 私有档响应头逐项对比 (最后一个探测是真答题, 顺带记下服务商回报的模型名与用量) ──────
cat > $W/hprobe.py <<'PY'
import json, sys, urllib.request, urllib.error
B = "http://127.0.0.1:8000"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
opener = urllib.request.build_opener(NoRedirect)
ASK_Q = "List the Required variables of the SV domain."        # 留出题 v1 的 h2_11 (F-2, 英文, 事实段有总数核对)
_sm = json.load(urllib.request.urlopen(B + "/api/info", timeout=10)).get("selectable_models") or []
_h = [m["id"] for m in _sm if "haiku" in (m.get("id", "") + m.get("model", "")).lower()]
ASK_MODEL = _h[0] if _h else "default"                               # 私有档能选的最便宜的模型; 没有 haiku 就用 default
print("H 可选模型 id:", [m["id"] for m in _sm], "→ 真答题用", ASK_MODEL)
ask = {"ask_model": ASK_MODEL}
def req(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"} if body is not None else {}
    h.update(headers or {})
    r = urllib.request.Request(B + path, data=data, headers=h, method=method)
    try: resp = opener.open(r, timeout=240)
    except urllib.error.HTTPError as e: resp = e
    hs = [(k.lower(), v) for k, v in resp.headers.items()]
    raw = resp.read()
    status = resp.status if hasattr(resp, "status") else resp.code
    if body and body.get("question") and status == 200:
        j = json.loads(raw)
        ask.update({"model_used": j["model_used"], "usage": j.get("usage"), "answer_chars": len(j.get("answer") or ""), "keys": sorted(j)})
        json.dump(j, open("/out/ask_full.json", "w"), ensure_ascii=False)
    cookies = [v for k, v in hs if k == "set-cookie"]
    return {"status": status,
            "names": sorted({k for k, _ in hs}),
            # 值会随请求变的头不比值 (date / content-length / etag / last-modified / set-cookie 的值本身)
            "values": {k: v for k, v in hs if k not in ("date", "content-length", "etag", "last-modified", "set-cookie")},
            "cookie_attrs": [sorted(p.split("=")[0].strip().lower() for p in c.split(";")[1:]) for c in cookies],
            "cookie_names": sorted(c.split("=")[0] for c in cookies)}
probes = [("GET", "/", None, None), ("GET", "/api/health", None, None), ("GET", "/api/info", None, None),
          ("GET", "/static/app.js", None, None), ("GET", "/openapi.json", None, None), ("GET", "/docs", None, None),
          ("GET", "/no-such-path", None, None), ("GET", "/login", None, None),
          ("POST", "/login", {"password": "wrong-on-purpose"}, None),
          ("POST", "/api/ask", {}, None),                                   # 422: 不花模型费用, 但走完整条中间件链
          ("POST", "/api/flag", {}, None),
          ("GET", "/api/info", None, {"X-Forwarded-Proto": "https", "CF-Connecting-IP": "203.0.113.9"}),  # 伪装成经隧道来的请求
          ("POST", "/api/ask", {"question": ASK_Q, "model": ASK_MODEL, "corpus": "cdisc"}, None)]  # 真答题一次 (两边各一次; 留出题 h2_11)
out = [{"probe": f"{m} {p}" + (" +fwd" if h else "") + (" +q" if b and b.get("question") else ""), **req(m, p, b, h)} for m, p, b, h in probes]
json.dump(out, open("/out/headers.json", "w"))
json.dump(ask, open("/out/ask.json", "w"))
PY
for x in new old; do sudo docker cp $W/hprobe.py sdtm-rag-tp$x:/tmp/hprobe.py >/dev/null; sudo docker exec sdtm-rag-tp$x python /tmp/hprobe.py; done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tp/new/headers.json")); o = json.load(open("/tmp/tp/old/headers.json"))
assert len(n) == len(o) == 13 and all(len(r["names"]) >= 3 for r in n + o), "探测没有拿到响应头"   # 下限: 防空比较
print("H 探测数", len(n))
bad = 0
for a, b in zip(n, o):
    assert a["probe"] == b["probe"]
    same = (a["status"], a["names"], a["values"], a["cookie_attrs"], a["cookie_names"]) == (b["status"], b["names"], b["values"], b["cookie_attrs"], b["cookie_names"])
    bad += not same
    print(f'  {a["probe"]:28s} status new/old {a["status"]}/{b["status"]}  头 {len(a["names"])}/{len(b["names"])}  cookie {len(a["cookie_names"])}/{len(b["cookie_names"])}  {"相同" if same else "不同"}')
    if not same:
        print("     只在新:", sorted(set(a["names"]) - set(b["names"])), "只在旧:", sorted(set(b["names"]) - set(a["names"])),
              "值不同的头:", sorted(k for k in set(a["values"]) & set(b["values"]) if a["values"][k] != b["values"][k]),
              "cookie 属性 new/old:", a["cookie_attrs"], b["cookie_attrs"])
print("H 新镜像出现过的全部响应头名:", sorted({k for r in n for k in r["names"]}))
print("H strict-transport-security 出现次数 new/old:", sum("strict-transport-security" in r["names"] for r in n), sum("strict-transport-security" in r["names"] for r in o))
print("H Set-Cookie 条数 new/old:", sum(len(r["cookie_names"]) for r in n), sum(len(r["cookie_names"]) for r in o),
      "| 带 secure 属性的 new/old:", sum("secure" in a for r in n for a in r["cookie_attrs"]), sum("secure" in a for r in o for a in r["cookie_attrs"]))
print("H 逐项不同的探测数:", bad, "| 真答题 status new/old:", n[-1]["status"], o[-1]["status"])
an = json.load(open("/tmp/tp/new/ask.json")); ao = json.load(open("/tmp/tp/old/ask.json"))
assert an.get("model_used") and ao.get("model_used"), "真答题没有拿到 model_used"
print("真答题 new:", {k: an[k] for k in ("model_used", "usage", "answer_chars")}, "| 响应键集与旧相同:", an["keys"] == ao["keys"])
print("真答题 old:", {k: ao[k] for k in ("model_used", "usage", "answer_chars")})
for x in ("new", "old"):
    j = json.load(open(f"/tmp/tp/{x}/ask_full.json"))
    print(f"@@ASK_prv_{x} " + json.dumps({"id": "h2_11", "answer": j["answer"], "model_used": j["model_used"], "usage": j.get("usage"),
          "continue_rounds": j.get("continue_rounds", 0), "truncated": j.get("truncated", False), "routed_corpus": j.get("routed_corpus"),
          "sources": [{k: s.get(k) for k in ("chunk_id", "source", "section")} for s in j["sources"]]}, ensure_ascii=False))
PY
for x in new old; do echo "$x 测试容器日志: structured_count_violation $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c structured_count_violation) 条, llm_failed $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c llm_failed) 条"; done

# ── U: 私有档界面 —— 首页里的控件 id 与静态文件清单, 新旧对比 (预期只多语言切换、关于两个入口及其对话框) ──
cat > $W/uprobe.py <<'PY'
import json, re, os, hashlib, urllib.request
html = urllib.request.urlopen("http://127.0.0.1:8000/", timeout=10).read().decode()
ids = sorted(set(re.findall(r'\bid="([^"]+)"', html)))
buttons = sorted(set(re.findall(r'<button[^>]*\bid="([^"]+)"', html)))
files = sorted(os.path.relpath(os.path.join(d, f), "/app/webchat") for d, _, fs in os.walk("/app/webchat") for f in fs if "/tests" not in d)
st = {f: urllib.request.urlopen("http://127.0.0.1:8000/static/" + f, timeout=10).status for f in ("app.js", "js/i18n.js", "js/about.js", "js/site.js", "js/sources.js", "js/theme.js", "js/theme-boot.js", "favicon.svg")
      if os.path.exists("/app/webchat/" + f)}
info = json.load(urllib.request.urlopen("http://127.0.0.1:8000/api/info", timeout=10))
json.dump({"ids": ids, "buttons": buttons, "files": files, "static_status": st,
           "index_sha": hashlib.sha256(html.encode()).hexdigest()[:16], "byok_in_info": "providers" in info or "quota" in info}, open("/out/ui.json", "w"))
PY
for x in new old; do sudo docker cp $W/uprobe.py sdtm-rag-tp$x:/tmp/uprobe.py >/dev/null; sudo docker exec sdtm-rag-tp$x python /tmp/uprobe.py; done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tp/new/ui.json")); o = json.load(open("/tmp/tp/old/ui.json"))
assert len(n["ids"]) >= 20 and len(o["ids"]) >= 20, "首页没取到控件"
print("U index.html sha new/old:", n["index_sha"], o["index_sha"])
print("U 按钮 只在新:", sorted(set(n["buttons"]) - set(o["buttons"])), "只在旧:", sorted(set(o["buttons"]) - set(n["buttons"])))
print("U 全部 id 只在新:", sorted(set(n["ids"]) - set(o["ids"])), "只在旧:", sorted(set(o["ids"]) - set(n["ids"])))
print("U 静态文件 只在新:", sorted(set(n["files"]) - set(o["files"])), "只在旧:", sorted(set(o["files"]) - set(n["files"])))
print("U 新镜像静态文件状态码:", n["static_status"], "| 旧:", o["static_status"])
print("U /api/info 里有自带 key / 额度字段 new/old:", n["byok_in_info"], o["byok_in_info"])
PY

echo "线上未受影响: 之前 [$ONLINE_BEFORE] 之后 [$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')] ; 线上 stamp $(sudo grep kb_fingerprint $D/data/chroma/ingested_at_commit.txt | cut -c1-27) ; health $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health)"
for x in new old; do sudo docker rm -f sdtm-rag-tp$x >/dev/null; done
for n in chroma_tp_new chroma_tp_old; do sudo rm -rf $D/$n; done
sudo rm -rf /tmp/tp
echo "残留检查: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(sudo ls $D | grep -E '_tp_' | tr '\n' ' ')]"
echo TPDONE
