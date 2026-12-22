# P2 / P3 / P4  [先例改写：上次统计的写法]
VMS <<'EOF'
date -u +%FT%TZ; uptime -s
for c in sdtm-rag-public-api sdtm-rag-public-cloudflared; do
  docker inspect -f '{{.Name}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}} {{.State.StartedAt}} {{.RestartCount}} {{.Config.Image}}' $c
done
free -m | sed -n 2p
EOF
