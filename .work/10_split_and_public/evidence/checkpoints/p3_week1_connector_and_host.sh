# 只读: 连接器日志 (只数级别和固定措辞) / 连接器 metrics (累计计数) / 隔离巡检 / 开机记录
set -u
C=sdtm-rag-public-cloudflared
echo "[T] $(date -u +%FT%TZ)"
echo "== 连接器日志: 行数 / 首末行时间 =="
docker logs --timestamps $C 2>&1 | awk 'NR==1{a=substr($1,1,19)} {b=substr($1,1,19)} END{print NR, a, b}'
echo "== 连接器日志: UTC 日 | 级别 | 固定措辞 → 行数 =="
PY=$(cat <<'PYEOF'
import collections, re, sys
PH = ["Registered tunnel connection", "Unregistered tunnel connection", "Starting tunnel", "Initial protocol",
      "Initiating graceful shutdown", "Tunnel server stopped", "Unable to reach the origin service",
      "Request failed", "Connection terminated", "Retrying connection", "Lost connection", "Serve tunnel error",
      "failed to serve tunnel connection", "context canceled", "No ingress rules", "Updated to new configuration",
      "Failed to dial a quic", "Switching to fallback protocol", "timeout", "stream", "Metrics server", "Version",
      "GOOS", "Settings", "Generated Connector ID", "ICMP", "Autoupdate", "connectivity", "Connectivity"]
c = collections.Counter(); n = 0
for raw in sys.stdin.buffer:
    n += 1
    line = raw.decode("utf-8", "replace")
    ts, _, rest = line.partition(" ")
    day = ts[:10] if re.match(r"^\d{4}-\d\d-\d\dT", ts) else "?"
    m = re.search(r"\b(INF|WRN|ERR|DBG|FTL)\b", rest)
    lvl = m[1] if m else "-"
    ph = next((p for p in PH if p in rest), "(其他)")
    c[(day, lvl, ph)] += 1
for k in sorted(c):
    print("|".join(k), c[k])
PYEOF
)
docker logs --timestamps $C 2>&1 | python3 -I -c "$PY" || echo summary_failed
echo "== 连接器 metrics (进程启动以来的累计; 只取 cloudflared_tunnel_* 里的计数) =="
pid=$(docker inspect -f '{{.State.Pid}}' $C)
( sudo nsenter -t "$pid" -n curl -s -m 5 http://127.0.0.1:20241/metrics 2>/dev/null || echo "metrics_unreachable" ) \
  | grep -E '^(metrics_unreachable|cloudflared_tunnel_(total_requests|request_errors|response_by_code|concurrent_requests_per_tunnel|ha_connections|server_locations|tunnel_register_success|tunnel_register_fail|timer_retries)|process_start_time_seconds|build_info)' | sed 's/connection_id="[^"]*"/connection_id="…"/' | head -60
echo "== 隔离: 单元与定时器 =="
for u in sdtm-rag-public-isolation.service sdtm-rag-public-isolation-watch.timer sdtm-rag-public-isolation-watch.service nftables.service docker.service; do
  printf '%s active=%s enabled=%s since=%s\n' "$u" "$(systemctl is-active $u 2>/dev/null)" "$(systemctl is-enabled $u 2>/dev/null)" "$(systemctl show $u -p ActiveEnterTimestamp --value)"
done
systemctl show sdtm-rag-public-isolation-watch.timer -p LastTriggerUSec --value
echo "== 隔离表里 drop 规则数 =="
sudo nft list table inet sdtm_rag_public_isolation 2>/dev/null | grep -c drop
echo "== 巡检 journal: 最早一条 / 总行数 / 报警措辞计数 =="
sudo journalctl -u sdtm-rag-public-isolation-watch.service --no-pager -o short-iso 2>/dev/null | awk 'NR==1{print "first", $1} END{print "lines", NR}'
for p in 'reload failed' 'stopping the tunnel connector' 'Failed with result' 'Could not open file'; do
  printf '%s: %s\n' "$p" "$(sudo journalctl -u sdtm-rag-public-isolation-watch.service --no-pager 2>/dev/null | grep -c "$p")"
done
echo "== 巡检按日成功次数 (Finished/Deactivated successfully) 最近 25 天 =="
sudo journalctl -u sdtm-rag-public-isolation-watch.service --no-pager -o short-iso 2>/dev/null | grep -E 'Finished|Deactivated successfully' | cut -c1-10 | sort | uniq -c | tail -26 | tr '\n' ';'; echo
echo "== journal 保留范围 / 开机记录 =="
sudo journalctl --no-pager -o short-iso 2>/dev/null | head -1 | cut -c1-25
sudo journalctl --list-boots --no-pager 2>/dev/null | tail -6
echo "== 内核 OOM 记录数 (journal 全范围) =="
sudo journalctl -k --no-pager 2>/dev/null | grep -c 'out of memory'
