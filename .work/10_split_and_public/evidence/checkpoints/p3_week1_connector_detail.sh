# 只读: 连接器启停时刻 (固定措辞行的时间戳) / 警告与错误行的消息模板 (去掉数字、地址、URL、引号里的内容) / 开机顺序的时间戳
set -u
C=sdtm-rag-public-cloudflared
echo "== 连接器启停时刻 (UTC) =="
docker logs --timestamps $C 2>&1 | grep -E 'Starting tunnel|Initiating graceful shutdown|Tunnel server stopped' | awk '{t=substr($1,1,19); m="其他"; if ($0 ~ /Starting tunnel/) m="Starting tunnel"; if ($0 ~ /graceful shutdown/) m="graceful shutdown"; if ($0 ~ /Tunnel server stopped/) m="Tunnel server stopped"; print t, m}'
echo "== WRN / ERR 行的消息模板 → 行数 =="
PY=$(cat <<'PYEOF'
import collections, re, sys
c = collections.Counter()
for raw in sys.stdin.buffer:
    line = raw.decode("utf-8", "replace").rstrip("\n")
    m = re.search(r"\b(WRN|ERR|FTL)\b (.*)$", line)
    if not m: continue
    msg = m[2]
    err = re.search(r'\berror="?([^"]*)"?', msg)
    head = re.split(r"\s+\w+=", msg, 1)[0]
    def scrub(s):
        s = re.sub(r"https?://\S+", "<url>", s)
        s = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<addr>", s)
        s = re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]{27}\b", "<id>", s)
        s = re.sub(r"\d+", "N", s)
        return s[:90]
    c[(m[1], scrub(head), scrub(err[1]) if err else "")] += 1
for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:40]:
    print(v, "|", " | ".join(k))
PYEOF
)
docker logs --timestamps $C 2>&1 | python3 -I -c "$PY" || echo summary_failed
echo "== 本次开机: 各单元进入 active 的单调时钟 (微秒) 与 dockerd 进程启动 =="
for u in sdtm-rag-public-isolation.service docker.service containerd.service; do
  printf '%s active_mono=%s exec_start=%s\n' $u "$(systemctl show $u -p ActiveEnterTimestampMonotonic --value)" "$(systemctl show $u -p ExecMainStartTimestamp --value)"
done
systemctl show sdtm-rag-public-isolation.service -p Before -p After -p WantedBy --no-pager | cut -c1-300
echo "== 巡检 journal: 各次开机后第一条巡检成功的时刻 =="
for b in -3 -2 -1 0; do sudo journalctl -b $b -u sdtm-rag-public-isolation.service -u docker.service --no-pager -o short-iso 2>/dev/null | grep -E 'Started|Finished|Starting' | awk '{print $1, $3, $4, $5, $6, $7, $8}' | head -6; echo "-- boot $b"; done
