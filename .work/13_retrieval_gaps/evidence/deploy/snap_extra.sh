# 快照补充 (在 VM 内执行; 只读): 连接器的启动时间与重启计数、公开站健康检查 (经网桥直连)、两份 env 文件的元数据与三个新开关键名的出现次数 (不读内容)。
# p3_stageC_snapshot.sh 没有这几项; 部署后核对 P1 / P4 要用。
echo "连接器: $(sudo docker inspect sdtm-rag-public-cloudflared --format 'id={{slice .Id 0 12}} image={{.Config.Image}} status={{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}')"
ip=$(sudo docker inspect sdtm-rag-public-api --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
echo "公开站: health=$(sudo docker inspect sdtm-rag-public-api --format '{{.State.Health.Status}}') http=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://$ip:8000/api/health) restarts=$(sudo docker inspect sdtm-rag-public-api --format '{{.RestartCount}}')"
echo "私有 ui: http=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8501/ 2>/dev/null)"
for F in /opt/sdtm-rag/.env /opt/sdtm-rag-public/.env; do
  echo "ENV $F: $(sudo stat -c '%s 字节|%y|%a|%U:%G|inode %i' $F) 行数=$(sudo sh -c "wc -l < $F") 三个新开关键名出现次数=$(sudo grep -ciE '^\s*(export\s+)?SDTM_RAG_(DOMAIN_ATTRIBUTE_FACTS|SPEC_SEAT_BY_ASK|GENERIC_VAR_USAGE_INJECT)_ENABLED\s*=' $F)"
done
echo "两份 meta.yaml sha256: 私有 $(sudo sha256sum /Volumes/DevSSD/deploy-data/sdtm-rag/data/meta/meta.yaml | cut -c1-64) 公开 $(sudo sha256sum /Volumes/DevSSD/deploy-data/sdtm-rag-public/data/meta/meta.yaml | cut -c1-64)"
echo "[T] $(date -u +%FT%TZ)"
