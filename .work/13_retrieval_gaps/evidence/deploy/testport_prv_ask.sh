# 检索修复上线 (13): 测试端口 · 私有档真答题的补跑 (在 VM 内执行)。
# 起因: testport_prv.sh 的第 13 项探测新旧都拿到 429 —— 我在探测脚本开头多加了一次 /api/info (取可选模型), 连同前 12 项探测把私有档限流的突发额度用完了 (先例是 13 个请求, 这次是 14 个)。
# 那一次没有发生模型调用。这里只补那一项: 新旧镜像各起一个临时实例 (挂载与 testport_prv.sh 相同), 健康后先等 30 秒, 各发一次真答题 (留出题 h2_11),
# 比这一个响应的状态码与响应头 (T7 的第 13 项), 并取回答供本机判 T8 的私有档那一道。
# 模型: 第一次运行看到私有档可选模型是 opus-5 / sonnet-5 / opus-5-5 / sonnet-5-5 (没有 haiku) → 用 sonnet-5-5 (与 sonnet-5 同价, 是可选里最便宜的一档)。corpus=cdisc (不走判库模型)。
# 用法: { echo NEW_TAG=<sha>; cat 本脚本; } | <在 VM 内 bash -s>
set -eu
D=/Volumes/DevSSD/deploy-data/sdtm-rag
R=192.168.100.58/bojiang/sdtm-rag
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG=<40 位提交号>"; exit 1; }
NEW=$R:$NEW_TAG
OLD=$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}}')
[ "$OLD" = "$R:b31d27af7599e5986e2b70c83058fd0c5a1f0fdd" ] || { echo "线上镜像不是 b31d27a: ${OLD##*:}"; exit 1; }
echo "NEW=${NEW##*:} OLD=${OLD##*:}"
ONLINE_BEFORE="$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')"
W=/tmp/tp
cleanup() {
  sudo docker rm -f sdtm-rag-tpnew sdtm-rag-tpold >/dev/null 2>&1 || true
  for n in chroma_tp_new chroma_tp_old; do sudo rm -rf $D/$n; done
  sudo rm -rf /tmp/tp
}
trap cleanup EXIT
cleanup
sudo cp -a $D/data/chroma $D/chroma_tp_new
sudo cp -a $D/data/chroma $D/chroma_tp_old
mkdir -p $W/new $W/old; chmod 777 $W/new $W/old
run_tp() {
  sudo docker run -d --name "$1" --memory 1536m \
    --mount type=bind,src=$D/data,dst=/app/data,readonly \
    --mount type=bind,src=$D/$2,dst=/app/data/chroma \
    --mount type=bind,src=/opt/sdtm-rag/.env,dst=/app/.env,readonly \
    -v "$3":/out -e SDTM_RAG_DOGFOOD_LOG_OVERRIDE=/tmp/df.md "$4" >/dev/null
}
run_tp sdtm-rag-tpnew chroma_tp_new $W/new "$NEW"
run_tp sdtm-rag-tpold chroma_tp_old $W/old "$OLD"
for x in new old; do
  ok=0; for i in $(seq 1 60); do sudo docker exec sdtm-rag-tp$x python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
  [ $ok = 1 ] && echo "$x health ok" || { echo "$x health FAIL"; exit 1; }
done
sleep 30
cat > $W/ask1.py <<'PY'
import json, urllib.request, urllib.error
body = {"question": "List the Required variables of the SV domain.", "model": "sonnet-5-5", "corpus": "cdisc"}
r = urllib.request.Request("http://127.0.0.1:8000/api/ask", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
try: resp = urllib.request.urlopen(r, timeout=300)
except urllib.error.HTTPError as e: resp = e
hs = [(k.lower(), v) for k, v in resp.headers.items()]
status = resp.status if hasattr(resp, "status") else resp.code
open("/out/ask_full.json", "wb").write(resp.read())
json.dump({"probe": "POST /api/ask +q", "status": status, "names": sorted({k for k, _ in hs}),
           "values": {k: v for k, v in hs if k not in ("date", "content-length", "etag", "last-modified", "set-cookie")},
           "cookie_names": sorted(v.split("=")[0] for k, v in hs if k == "set-cookie")}, open("/out/ask_headers.json", "w"))
print("ask status", status)
PY
for x in new old; do sudo docker cp $W/ask1.py sdtm-rag-tp$x:/tmp/ask1.py >/dev/null; echo -n "$x: "; sudo docker exec sdtm-rag-tp$x python /tmp/ask1.py; done
python3 - <<'PY'
import json
n = json.load(open("/tmp/tp/new/ask_headers.json")); o = json.load(open("/tmp/tp/old/ask_headers.json"))
print("第 13 项探测 (真答题) status new/old:", n["status"], o["status"], "| 头名相同:", n["names"] == o["names"], "| 头值相同:", n["values"] == o["values"], "| cookie:", n["cookie_names"], o["cookie_names"], "| 头名:", n["names"])
for x in ("new", "old"):
    raw = open(f"/tmp/tp/{x}/ask_full.json", encoding="utf-8").read()
    st = (n if x == "new" else o)["status"]
    if st != 200:
        print(f"ASK {x}: status {st} 正文前 200 字 {raw[:200]!r}"); continue
    j = json.loads(raw)
    print(f"ASK {x}: 200 model_used {j['model_used']} usage {j.get('usage')} 续写轮 {j.get('continue_rounds', 0)} 截断 {j.get('truncated', False)} routed {j.get('routed_corpus')} 答案字数 {len(j['answer'])} 来源 {len(j['sources'])} 响应键 {sorted(j)}")
    print(f"@@ASK_prv_{x} " + json.dumps({"id": "h2_11", "answer": j["answer"], "model_used": j["model_used"], "usage": j.get("usage"),
          "continue_rounds": j.get("continue_rounds", 0), "truncated": j.get("truncated", False), "routed_corpus": j.get("routed_corpus"),
          "sources": [{k: s.get(k) for k in ("chunk_id", "source", "section")} for s in j["sources"]]}, ensure_ascii=False))
PY
for x in new old; do echo "$x 测试容器日志: structured_count_violation $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c structured_count_violation) 条, llm_failed $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -c llm_failed) 条, 发往模型的请求 (ask 日志行) $(sudo docker logs sdtm-rag-tp$x 2>&1 | grep -cE '\] ask +')"; done
echo "线上未受影响: 之前 [$ONLINE_BEFORE] 之后 [$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')] health $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health)"
cleanup
echo "残留检查: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(sudo ls $D | grep -E '_tp_' | tr '\n' ' ')]"
echo TPDONE
