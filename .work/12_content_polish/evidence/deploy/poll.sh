# 部署期间每秒一次的只读轮询 (在 VM 内执行; 第一行由调用方拼上 SECS=<秒数>)。公开实例经网桥直连其地址, 私有站走 127.0.0.1:8000。
end=$(( $(date +%s) + SECS ))
while [ $(date +%s) -lt $end ]; do
  p=$(sudo docker inspect sdtm-rag-public-api --format '{{slice .Id 0 8}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}} {{.Config.Image}}|{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' 2>/dev/null || echo "none|")
  ip=${p##*|}; p=${p%|*}
  ph=$( [ -n "$ip" ] && curl -s -o /dev/null -w '%{http_code}' --max-time 1 http://$ip:8000/api/health || echo 000)
  vh=$(curl -s -o /dev/null -w '%{http_code}' --max-time 1 http://127.0.0.1:8000/api/health)
  cf=$(sudo docker inspect sdtm-rag-public-cloudflared --format '{{.State.Status}} r{{.RestartCount}} {{.State.StartedAt}}' 2>/dev/null)
  echo "$(date -u +%H:%M:%S.%3N) pub[${p##*/sdtm-rag:}] pubhealth=$ph prv=$vh cf[$cf]"
  sleep 1
done
