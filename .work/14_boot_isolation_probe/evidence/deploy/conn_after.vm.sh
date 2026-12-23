# 连接器与两个站的现状 (只读): 启动时间、这次启动以来的注册记录数、metrics 里的连接数、固定措辞的计数 (不带原始日志行)。演练前后各取一次。
C=sdtm-rag-public-cloudflared; st=$(docker inspect -f '{{.State.StartedAt}}' $C)
echo "[T] $(date -u +%FT%TZ)"
docker inspect -f '连接器 id={{slice .Id 0 12}} image={{.Config.Image}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' $C
L() { docker logs --since "$st" $C 2>&1; }
echo "这次启动以来: 日志 $(L | wc -l) 行; Registered $(L | grep -c 'Registered tunnel connection') (http2 $(L | grep 'Registered tunnel connection' | grep -c 'protocol=http2')); ERR $(L | grep -c ' ERR '); WRN $(L | grep -c ' WRN '); 断线重连类 $(L | grep -cE 'Lost connection|Retrying connection|Unregistered|Connection terminated'); 版本过期提示 $(L | grep -c outdated)"
pid=$(docker inspect -f '{{.State.Pid}}' $C)
echo "metrics: $(sudo nsenter -t $pid -n curl -s -m 5 http://127.0.0.1:20241/metrics | grep -E '^cloudflared_tunnel_(ha_connections|tunnel_register_success|tunnel_register_fail|request_errors)' | sed 's/{[^}]*}//' | tr '\n' ';')"
for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api; do docker inspect -f '{{.Name}} id={{slice .Id 0 12}} image={{.Config.Image}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' $c | sed 's#192.168.100.58/bojiang/##'; done
echo "巡检: $(systemctl is-active sdtm-rag-public-isolation-watch.timer) / $(systemctl is-enabled sdtm-rag-public-isolation-watch.timer), 上次触发 $(systemctl show sdtm-rag-public-isolation-watch.timer -p LastTriggerUSec --value)"
