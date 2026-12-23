# 每一遍探测之后看连接器动过没有 (只读)
docker inspect -f '连接器 id={{slice .Id 0 12}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' sdtm-rag-public-cloudflared
echo "残留探测容器: $(docker ps -a --filter name=sdtm-rag-public-boot-probe --format '{{.Names}}')|"
