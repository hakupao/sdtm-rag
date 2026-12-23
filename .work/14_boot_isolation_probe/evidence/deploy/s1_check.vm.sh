# 装机第 1 步 (设计文档第 10 节): 开工前只读检查。收尾核对 (第 8 步) 也用它, 前后对照。只读; 不碰 env 文件和 token。
echo "[T] $(date -u +%FT%TZ)"
/usr/bin/python3 -V; ls -lL /usr/bin/python3 /usr/bin/docker
systemctl --version | head -1; echo "is-system-running: $(systemctl is-system-running)"
echo "failed 单元: $(systemctl list-units --state=failed --no-legend --plain | awk '{print $1}' | tr '\n' ' ')|"
echo "开机时刻: $(uptime -s) ($(date +%Z))"
for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api sdtm-rag-public-cloudflared; do
  docker inspect -f '{{.Name}} id={{slice .Id 0 12}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' $c; done
echo "默认网桥: $(docker network inspect bridge -f '{{range .IPAM.Config}}{{.Subnet}}{{end}}') 上面的容器地址: $(docker network inspect bridge -f '{{range .Containers}}{{.IPv4Address}} {{end}}')|"
echo "公开网络: $(docker network inspect sdtm-rag-public -f '{{range .IPAM.Config}}{{.Subnet}}{{end}} 成员 {{len .Containers}}')"
echo "巡检定时器: $(systemctl is-active sdtm-rag-public-isolation-watch.timer) / $(systemctl is-enabled sdtm-rag-public-isolation-watch.timer); 上次触发 $(systemctl show sdtm-rag-public-isolation-watch.timer -p LastTriggerUSec --value)"
echo "隔离规则 drop 条数: $(sudo nft list table inet sdtm_rag_public_isolation 2>/dev/null | grep -c drop)"
echo "装机位置:"; ls -ld /usr/local/lib/sdtm-rag-public-boot-probe /etc/systemd/system/sdtm-rag-public-boot-probe.service /etc/systemd/system/sdtm-rag-public-boot-probe.timer 2>&1 | sed 's/^/  /'
echo "同名探测容器: $(docker ps -a --filter name=sdtm-rag-public-boot-probe --format '{{.Names}} {{.Status}}')|"
echo "临时文件: $(ls -d /tmp/bp_* /tmp/bp-* 2>/dev/null | tr '\n' ' ')|"
