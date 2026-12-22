# 连接器的只读状态 (在 VM 内执行): 镜像与摘要、启动时间、重启计数、加固项、本地 cloudflared 镜像、日志汇总 (只数级别与固定措辞, 不带原始日志行)、metrics 里的计数、两个站与巡检的现状。
# 日志汇总的写法照 .work/10_split_and_public/evidence/checkpoints/p3_week1_connector_and_host.sh; 另加「版本过期」提示的计数与它建议的版本号 (只取版本号这个词)。
# 不读 token 文件 (只 stat), 不读任何 env 文件。带 [T] 的行含时间, 前后比较时去掉。
set -u
C=sdtm-rag-public-cloudflared
D() { sudo docker "$@"; }
echo "[T] $(date -u +%FT%TZ)"
echo "== 连接器容器 =="
D inspect $C --format 'id={{slice .Id 0 12}} image={{.Config.Image}} imageid={{.Image}} status={{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}} oom={{.State.OOMKilled}} exit={{.State.ExitCode}}'
D inspect $C --format 'ip={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} ro={{.HostConfig.ReadonlyRootfs}} cap_drop={{.HostConfig.CapDrop}} user={{.Config.User}} ports={{.NetworkSettings.Ports}} portbindings={{.HostConfig.PortBindings}} secopt={{.HostConfig.SecurityOpt}} mem={{.HostConfig.Memory}} restart={{.HostConfig.RestartPolicy.Name}} cmd={{.Config.Cmd}} mounts={{range .Mounts}}{{.Destination}}:rw={{.RW}} {{end}}'
D inspect $C --format 'compose: project={{index .Config.Labels "com.docker.compose.project"}} config_files={{index .Config.Labels "com.docker.compose.project.config_files"}} working_dir={{index .Config.Labels "com.docker.compose.project.working_dir"}} config_hash={{index .Config.Labels "com.docker.compose.config-hash"}}' | sed -E 's#working_dir=/home/[^ ]+#working_dir=<虚拟机里登录用户的 home>#'
echo "环境变量名 (只列名字): $(D inspect $C --format '{{range .Config.Env}}{{println .}}{{end}}' | sed 's/=.*//' | sort | tr '\n' ' ')"
echo "inspect 里 eyJ 的个数: $(D inspect $C | grep -c eyJ) (行数 $(D inspect $C | wc -l)); 日志里 eyJ 的个数: $(D logs $C 2>&1 | grep -c eyJ)"
echo "== 本地 cloudflared 镜像 =="
D images cloudflare/cloudflared --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} id={{.ID}} {{.CreatedSince}}'
echo "== token 文件 (只 stat) =="
sudo stat -c '%a %U:%G(%u:%g) %s 字节' /opt/sdtm-rag-public/cloudflared/tunnel-token; sudo stat -c '目录 %a %U:%G' /opt/sdtm-rag-public/cloudflared
echo "== 连接器日志: 行数 / 首末行时间 =="
D logs --timestamps $C 2>&1 | awk 'NR==1{a=substr($1,1,19)} {b=substr($1,1,19)} END{print NR, a, b}'
echo "== 连接器日志: UTC 日 | 级别 | 固定措辞 → 行数 =="
PY=$(cat <<'PYEOF'
import collections, re, sys
PH = ["Registered tunnel connection", "Unregistered tunnel connection", "Starting tunnel", "Initial protocol",
      "Initiating graceful shutdown", "Tunnel server stopped", "Unable to reach the origin service",
      "Request failed", "Connection terminated", "Retrying connection", "Lost connection", "Serve tunnel error",
      "failed to serve tunnel connection", "context canceled", "No ingress rules", "Updated to new configuration",
      "Failed to dial a quic", "Switching to fallback protocol", "outdated", "timeout", "stream", "Metrics server", "Version",
      "GOOS", "Settings", "Generated Connector ID", "ICMP", "Autoupdate", "connectivity", "Connectivity"]
c = collections.Counter(); n = 0; rec = collections.Counter(); proto = collections.Counter(); lastreg = []
for raw in sys.stdin.buffer:
    n += 1
    line = raw.decode("utf-8", "replace")
    ts, _, rest = line.partition(" ")
    day = ts[:10] if re.match(r"^\d{4}-\d\d-\d\dT", ts) else "?"
    m = re.search(r"\b(INF|WRN|ERR|DBG|FTL)\b", rest)
    lvl = m[1] if m else "-"
    ph = next((p for p in PH if p in rest), "(其他)")
    c[(day, lvl, ph)] += 1
    if "outdated" in rest:
        for v in re.findall(r"\b20\d\d\.\d{1,2}\.\d+\b", rest): rec[v] += 1
    if "Registered tunnel connection" in rest:
        pm = re.search(r"protocol=(\w+)", rest); im = re.search(r"connIndex=(\d)", rest); lm = re.search(r"location=(\w+)", rest)
        proto[pm[1] if pm else "?"] += 1; lastreg.append((ts[:19], im[1] if im else "?", lm[1] if lm else "?"))
    if "Starting tunnel" in rest: lastreg = []
for k in sorted(c):
    print("|".join(k), c[k])
print("版本过期提示里出现的版本号 (版本号 → 次数):", dict(rec))
print("注册记录的协议:", dict(proto), "| 最近一次启动之后的注册 (时刻, connIndex, 接入点):", lastreg[-8:])
PYEOF
)
D logs --timestamps $C 2>&1 | python3 -I -c "$PY" || echo summary_failed
echo "== 连接器 metrics (进程启动以来的累计; 只取计数) =="
pid=$(D inspect -f '{{.State.Pid}}' $C)
( sudo nsenter -t "$pid" -n curl -s -m 5 http://127.0.0.1:20241/metrics 2>/dev/null || echo "metrics_unreachable" ) \
  | grep -E '^(metrics_unreachable|cloudflared_tunnel_(total_requests|request_errors|response_by_code|concurrent_requests_per_tunnel|ha_connections|server_locations|tunnel_register_success|tunnel_register_fail|timer_retries)|process_start_time_seconds|build_info)' | sed 's/connection_id="[^"]*"/connection_id="…"/' | head -60
echo "== 两个站与巡检 =="
for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api; do D inspect $c --format '{{.Name}} image={{.Config.Image}} started={{.State.StartedAt}} restarts={{.RestartCount}} status={{.State.Status}}' | sed 's#192.168.100.58/bojiang/##'; done
for u in sdtm-rag-public-isolation.service sdtm-rag-public-isolation-watch.timer nftables.service; do printf '%s active=%s enabled=%s\n' "$u" "$(systemctl is-active $u 2>/dev/null)" "$(systemctl is-enabled $u 2>/dev/null)"; done
echo "巡检上次触发: $(systemctl show sdtm-rag-public-isolation-watch.timer -p LastTriggerUSec --value) | 隔离表 drop 规则数: $(sudo nft list table inet sdtm_rag_public_isolation 2>/dev/null | grep -c drop) | 巡检近 1 小时: 成功 $(sudo journalctl -u sdtm-rag-public-isolation-watch.service --since '-1h' --no-pager 2>/dev/null | grep -c 'Finished') 失败 $(sudo journalctl -u sdtm-rag-public-isolation-watch.service --since '-1h' --no-pager 2>/dev/null | grep -c 'Failed with result') reload failed $(sudo journalctl -u sdtm-rag-public-isolation-watch.service --since '-1h' --no-pager 2>/dev/null | grep -c 'reload failed')"
echo "公开网络成员数 $(D network inspect sdtm-rag-public --format '{{len .Containers}}') | 容器总数 $(D ps -a -q | wc -l) 运行中 $(D ps -q | wc -l)"
