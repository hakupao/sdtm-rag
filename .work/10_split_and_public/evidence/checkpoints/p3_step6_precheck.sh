# 演练方案第 6 步 (启动隧道连接器) 动手之前的只读核对, 在 p3_stageC_snapshot.sh 之外追加的部分。在 VM 内执行; 只读。
# 不读 token 文件和 /opt/sdtm-rag-public/.env 的内容 (只 stat)。
echo "token 文件: $(sudo stat -c '%a %u:%g %s 字节' /opt/sdtm-rag-public/cloudflared/tunnel-token)  目录: $(sudo stat -c '%a %U:%G' /opt/sdtm-rag-public/cloudflared)"
echo "公开容器: $(sudo docker inspect sdtm-rag-public-api --format '{{.State.Status}} {{.State.Health.Status}} {{range $k,$v := .NetworkSettings.Networks}}{{$k}}={{$v.IPAddress}}{{end}} PortBindings={{.HostConfig.PortBindings}} started={{.State.StartedAt}} r{{.RestartCount}}')"
echo "公开网络: $(sudo docker network inspect sdtm-rag-public --format '{{range .IPAM.Config}}{{.Subnet}} {{.IPRange}} {{.Gateway}}{{end}} v6={{.EnableIPv6}} {{.Options}}')"
echo "公开网络里的容器: [$(sudo docker network inspect sdtm-rag-public --format '{{range .Containers}}{{.Name}}={{.IPv4Address}} {{end}}')]"
echo "名字含 cloudflared / tunnel 的容器: [$(sudo docker ps -a --format '{{.Names}} {{.Image}}' | grep -iE 'cloudflared|tunnel' | tr '\n' ' ')]"
echo "compose 项目: [$(sudo docker compose ls -a --format json 2>/dev/null)]"
echo "cloudflared 本地镜像: [$(sudo docker images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | grep -i cloudflared | tr '\n' ' ')]"
echo "nft 表:"; sudo nft list tables | sed 's/^/  /'
echo "drop 规则数: $(sudo nft list table inet sdtm_rag_public_isolation | grep -c drop)"
echo "watch.timer=$(systemctl is-active sdtm-rag-public-isolation-watch.timer)/$(systemctl is-enabled sdtm-rag-public-isolation-watch.timer) isolation.service=$(systemctl is-active sdtm-rag-public-isolation.service)/$(systemctl is-enabled sdtm-rag-public-isolation.service) nftables.service=$(systemctl is-enabled nftables.service 2>/dev/null) ufw: $(sudo ufw status | head -1)"
echo "规则文件: $(sudo ls -la /etc/sdtm-rag-public/ | tail -n +2 | tr '\n' ';')"
echo "规则文件 sha256: $(sudo sha256sum /etc/sdtm-rag-public/isolation.nft | cut -c1-64)"
echo "巡检最近日志:"; sudo journalctl -u sdtm-rag-public-isolation-watch.service -n 4 --no-pager | sed 's/^/  /'
echo "巡检日志里 reload failed / table was missing 的计数 (近 2 天): $(sudo journalctl -u sdtm-rag-public-isolation-watch.service --since -2d --no-pager | grep -c 'reload failed') / $(sudo journalctl -u sdtm-rag-public-isolation-watch.service --since -2d --no-pager | grep -c 'was missing')"
echo "私有站: $(sudo docker inspect -f '{{.State.Status}} {{.State.Health.Status}} {{.State.StartedAt}} r{{.RestartCount}}' sdtm-rag-api) http=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health)"
echo "现在 (UTC): $(date -u +%FT%TZ)"
