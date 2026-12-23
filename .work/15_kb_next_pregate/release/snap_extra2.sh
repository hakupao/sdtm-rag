# 快照补充 (在 VM 内执行; 只读): 13 的 snap_extra.sh 去掉读 env 文件的部分 (协调方 2026-12-23: 那份脚本不许再跑)。
echo "连接器: $(sudo docker inspect sdtm-rag-public-cloudflared --format 'id={{slice .Id 0 12}} image={{.Config.Image}} status={{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}')"
ip=$(sudo docker inspect sdtm-rag-public-api --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')
echo "公开站: health=$(sudo docker inspect sdtm-rag-public-api --format '{{.State.Health.Status}}') http=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://$ip:8000/api/health) restarts=$(sudo docker inspect sdtm-rag-public-api --format '{{.RestartCount}}')"
echo "私有 ui: http=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8501/ 2>/dev/null)"
echo "两份 meta.yaml sha256: 私有 $(sudo sha256sum /Volumes/DevSSD/deploy-data/sdtm-rag/data/meta/meta.yaml | cut -c1-64) 公开 $(sudo sha256sum /Volumes/DevSSD/deploy-data/sdtm-rag-public/data/meta/meta.yaml | cut -c1-64)"
echo "[T] $(date -u +%FT%TZ)"
