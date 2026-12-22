# drill_lib.sh —— 从方案 v3.1 的代码块原样取出 (只把 <mini 主机> 换成实际主机名); 每次调用先 source
# 入库时 (2026-12-22) 的两处改动: ① 主机名换回 <mini 主机> (复跑前换成实际主机名); ② ASK byok 用的那串编出来的 key ——
#   演练当时在下面的 Python 里直接写成: sk- 加 ant-drill- 再加 40 个 0 (不是任何人的 key); 公开仓库的扫描器对完整形状的假 key 也会报警,
#   入库版改成从环境变量 DRILL_FAKE_KEY 取, 经第 2 个参数传进容器 (复跑 ASK byok 前先 export DRILL_FAKE_KEY=<一串编出来的值>)。
VM()  { ssh <mini 主机> "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- $*"; }
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
STATE() { VMS <<'EOF'
F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill
sudo stat -c '%n|%s|%y|%a|%U:%G|%i' $F
sudo test -e $B && sudo stat -c '%n|%s|%y|%a|%U:%G|%i' $B && { sudo cmp -s $F $B && echo "与备份逐字节相同" || echo "与备份不同"; }
echo "行数=$(sudo sh -c "wc -l < $F") 开关键行数=$(sudo grep -ci '^SDTM_RAG_FREE_TIER_DISABLED=' $F)"
sudo find /opt/sdtm-rag-public -maxdepth 1 -mindepth 1 -printf '%f|%y|%s|%m\n' | sort
EOF
}
ASK() { VM "docker exec -i sdtm-rag-drill python -I - $1 ${DRILL_FAKE_KEY:-}" <<'PY'
import json, sys, urllib.request, urllib.error
byok = sys.argv[1] == "byok"
body = {"question": "drill", "model": "claude-haiku-5-5" if byok else "haiku-5-5"}
headers = {"Content-Type": "application/json"}
if byok:
    body["provider"] = "anthropic"; headers["X-LLM-Api-Key"] = sys.argv[2]
req = urllib.request.Request("http://127.0.0.1:8000/api/ask_stream", method="POST", data=json.dumps(body).encode(), headers=headers)
try:
    r = urllib.request.urlopen(req, timeout=90); print(r.status, "stream-opened")
except urllib.error.HTTPError as e:
    try: d = json.loads(e.read().decode("utf-8", "replace")).get("detail", {})
    except Exception: d = {}
    print(e.code, d.get("code"), "reset_at" in d, e.headers.get("Retry-After") is not None)
except Exception as e:
    print("ERROR", type(e).__name__)
PY
}
SEED() { VM "docker exec -i sdtm-rag-drill python -I - $1 $2" <<'PY'
import datetime, sqlite3, sys
day = (datetime.datetime.now(datetime.UTC).date() - datetime.timedelta(days=int(sys.argv[1]))).isoformat()
db = sqlite3.connect("/app/data/quota.sqlite", timeout=10)
db.execute("INSERT INTO spend (day, pool, usd) VALUES (?, 'free', ?) ON CONFLICT (day, pool) DO UPDATE SET usd = excluded.usd", (day, float(sys.argv[2])))
db.commit(); print([tuple(r) for r in db.execute("SELECT day, pool, usd FROM spend ORDER BY day, pool")])
PY
}
LIVE() { { echo "DO_RESTART=$1"; cat <<'EOF'
t0=$(date -u +%Y-%m-%dT%H:%M:%SZ); st_before=$(docker inspect -f '{{.State.StartedAt}}' sdtm-rag-public-api)
if [ "$DO_RESTART" = 1 ]; then docker restart sdtm-rag-public-api >/dev/null; echo "docker restart 退出码=$?"; since=$t0; else since=10m; fi
ok=0; for i in $(seq 1 30); do [ "$(docker inspect -f '{{.State.Health.Status}}' sdtm-rag-public-api)" = healthy ] && { ok=1; break; }; sleep 3; done
st=$(docker inspect -f '{{.State.StartedAt}}' sdtm-rag-public-api)
echo "healthy=$ok 启动时间: 之前 $st_before 之后 $st 重启计数=$(docker inspect -f '{{.RestartCount}}' sdtm-rag-public-api) 此刻=$(date -u +%T)"
docker logs --since "$st" sdtm-rag-public-api 2>&1 | grep 'quota_settings' | tail -1 | sed 's/\x1b\[[0-9;]*m//g' | grep -oE '\bfree_tier_disabled=[A-Za-z]+' || echo "没有取到生效值"
echo "拒绝启动的报错行数=$(docker logs --since "$since" sdtm-rag-public-api 2>&1 | grep -ciE 'refuses to start|bad quota setting|unknown quota setting' || true)"
EOF
} | VMS; }
LIVE_RESTART() { LIVE 1; }
LIVE_CHECK()   { LIVE 0; }
