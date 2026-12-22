# 检索修复上线 (13): 测试端口 · 公开档真答题的补跑 (在 VM 内执行)。
# 起因: testport_pub.sh 里的真答题没有带 model 字段, 公开档只放行可选模型表里的 id, 4 次请求都是 422 model_not_allowed (没有发生模型调用)。
# 这里只补真答题: 新旧镜像各起一个临时实例 (挂载、档位、限流设置与 testport_pub.sh 完全相同), 请求体里加 "model": "haiku-5-5" (公开档唯一可选的模型)。
# 新镜像: q03 (140 题里没有受影响的普通题)、h2_01 (F-2, 有计数核对)、B03 (F-1); 旧镜像: q03 一次, 与新镜像的 q03 比状态码与响应头 (T7 的第 13 项)。
# 用法: { echo NEW_TAG=<sha>; cat 本脚本; } | <在 VM 内 bash -s>
set -eu
PD=/Volumes/DevSSD/deploy-data/sdtm-rag-public
R=192.168.100.58/bojiang/sdtm-rag
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG=<40 位提交号>"; exit 1; }
NEW=$R:$NEW_TAG
OLD=$(sudo docker inspect sdtm-rag-public-api --format '{{.Config.Image}}')
[ "$OLD" = "$R:b31d27af7599e5986e2b70c83058fd0c5a1f0fdd" ] || { echo "公开线上镜像不是 b31d27a: ${OLD##*:}"; exit 1; }
echo "NEW=${NEW##*:} OLD=${OLD##*:}"
online() { for c in sdtm-rag-public-api sdtm-rag-api sdtm-rag-public-cloudflared; do sudo docker inspect $c --format '{{.Name}} {{.Config.Image}} {{.State.Status}} {{.State.StartedAt}} r{{.RestartCount}}' | sed 's#192.168.100.58/bojiang/##; s#@sha256:[0-9a-f]*##'; done | tr '\n' ' '; }
pubfiles() { echo "chroma listing=$(sudo find $PD/data/chroma -printf '%P|%i|%s|%y\n' | sort | sha256sum | cut -c1-16) meta=$(sudo sha256sum $PD/data/meta/meta.yaml | cut -c1-16) quota 文件数=$(sudo ls $PD/data | grep -c '^quota')"; }
ONLINE_BEFORE="$(online)"; PUB_BEFORE="$(pubfiles)"
W=/tmp/tpp
cleanup() { sudo docker rm -f sdtm-rag-tppubnew sdtm-rag-tppubold >/dev/null 2>&1 || true; sudo rm -rf /tmp/tpp; }
trap cleanup EXIT
cleanup
mkdir -p $W/new/out $W/old/out; chmod 777 $W/new/out $W/old/out
for x in new old; do
  sudo mkdir -p $W/$x/data && sudo cp -a $PD/data/chroma $PD/data/meta $W/$x/data/ && sudo chown --reference=$PD/data $W/$x/data
done
run_tp() {
  sudo docker run -d --name "$1" --memory 1536m \
    --mount type=bind,src=$2,dst=/app/data \
    --mount type=bind,src=/opt/sdtm-rag-public/.env,dst=/app/.env,readonly \
    -v "$3":/out -e SDTM_RAG_INSTANCE=public -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=10.201.8.2 -e FORWARDED_ALLOW_IPS= \
    -e SDTM_RAG_RATE_LIMIT_ENABLED=true -e SDTM_RAG_RATE_LIMIT_PER_MIN=60 -e SDTM_RAG_RATE_LIMIT_BURST=20 "$4" >/dev/null
}
run_tp sdtm-rag-tppubnew $W/new/data $W/new/out "$NEW"
run_tp sdtm-rag-tppubold $W/old/data $W/old/out "$OLD"
for x in new old; do
  ok=0; for i in $(seq 1 60); do sudo docker exec sdtm-rag-tppub$x python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
  [ $ok = 1 ] && echo "$x health ok" || { echo "$x health FAIL"; exit 1; }
done
cat > $W/askx.py <<'PY'
import json, sys, urllib.request, urllib.error
QS = {"q03": "What are the key assumptions for adverse event data collection and coding?",
      "h2_01": "Which variables are Expected (Core = Exp) in the PR domain?",
      "B03": "研究者在一条不良事件里写了“头痛伴恶心”两个症状，--TERM 应该原样保留还是拆成多条记录？"}
for qid in sys.argv[1:]:
    r = urllib.request.Request("http://127.0.0.1:8000/api/ask", data=json.dumps({"question": QS[qid], "model": "haiku-5-5"}).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try: resp = urllib.request.urlopen(r, timeout=300)
    except urllib.error.HTTPError as e: resp = e
    status = resp.status if hasattr(resp, "status") else resp.code
    hs = [(k.lower(), v) for k, v in resp.headers.items()]
    open(f"/out/ask_{qid}.json", "wb").write(resp.read())
    cookies = [v for k, v in hs if k == "set-cookie"]
    json.dump({"status": status, "names": sorted({k for k, _ in hs}),
               "values": {k: v for k, v in hs if k not in ("date", "content-length", "etag", "last-modified", "set-cookie")},
               "cookie_attrs": [sorted(p.split("=")[0].strip().lower() for p in c.split(";")[1:]) for c in cookies],
               "cookie_names": sorted(c.split("=")[0] for c in cookies)}, open(f"/out/ask_{qid}_meta.json", "w"))
    print("ASK", qid, "status", status)
PY
for x in new old; do sudo docker cp $W/askx.py sdtm-rag-tppub$x:/tmp/askx.py >/dev/null; done
sudo docker exec sdtm-rag-tppubnew python /tmp/askx.py q03 h2_01 B03
sudo docker exec sdtm-rag-tppubold python /tmp/askx.py q03
python3 - <<'PY'
import json
n = json.load(open("/tmp/tpp/new/out/ask_q03_meta.json")); o = json.load(open("/tmp/tpp/old/out/ask_q03_meta.json"))
print("第 13 项探测 (真答题 q03) status new/old:", n["status"], o["status"], "| 头名相同:", n["names"] == o["names"], "| 头值相同:", n["values"] == o["values"],
      "| cookie 名与属性相同:", (n["cookie_names"], n["cookie_attrs"]) == (o["cookie_names"], o["cookie_attrs"]), n["cookie_names"], n["cookie_attrs"], "| 头名:", n["names"])
for x, ids in (("new", ("q03", "h2_01", "B03")), ("old", ("q03",))):
    for qid in ids:
        st = json.load(open(f"/tmp/tpp/{x}/out/ask_{qid}_meta.json"))["status"]
        raw = open(f"/tmp/tpp/{x}/out/ask_{qid}.json", encoding="utf-8").read()
        if st != 200:
            print(f"ASK {x} {qid}: status {st} 正文前 200 字: {raw[:200]!r}"); continue
        j = json.loads(raw)
        print(f"ASK {x} {qid}: 200 model_used {j['model_used']} usage {j.get('usage')} 续写轮 {j.get('continue_rounds', 0)} 截断 {j.get('truncated', False)} 答案字数 {len(j['answer'])} 来源 {len(j['sources'])} quota {j.get('quota')} 响应键 {sorted(j)}")
        print(f"@@ASK_pub_{x}_{qid} " + json.dumps({"id": qid, "answer": j["answer"], "model_used": j["model_used"], "usage": j.get("usage"),
              "continue_rounds": j.get("continue_rounds", 0), "truncated": j.get("truncated", False), "quota": j.get("quota"),
              "sources": [{k: s.get(k) for k in ("chunk_id", "source", "section")} for s in j["sources"]]}, ensure_ascii=False))
PY
for x in new old; do echo "$x 测试容器日志: structured_count_violation $(sudo docker logs sdtm-rag-tppub$x 2>&1 | grep -c structured_count_violation) 条, llm_failed $(sudo docker logs sdtm-rag-tppub$x 2>&1 | grep -c llm_failed) 条"; done
echo "线上之前: [$ONLINE_BEFORE]"; echo "线上之后: [$(online)]"
echo "公开线上数据之前: [$PUB_BEFORE] 之后: [$(pubfiles)]"
IP=$(sudo docker inspect sdtm-rag-public-api --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
echo "health: 公开 $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://$IP:8000/api/health) 私有 $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health); 公开网络成员数 $(sudo docker network inspect sdtm-rag-public --format '{{len .Containers}}')"
cleanup
echo "残留检查: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(ls -d /tmp/tpp 2>/dev/null)]"
echo TPDONE
