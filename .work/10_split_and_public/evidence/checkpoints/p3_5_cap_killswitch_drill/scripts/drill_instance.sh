# drill_instance.sh —— 在虚拟机内执行。init = 拷数据副本并起实例；restart = 只重写演练用配置文件并重建容器（不碰数据副本）；down = 拆除。
set -eu
PD=/Volumes/DevSSD/deploy-data/sdtm-rag-public; W=/tmp/drillpub; C=sdtm-rag-drill
down() {
  sudo docker rm -f $C >/dev/null 2>&1 || true; sudo rm -rf $W
  echo "残留: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -x $C || true)] 目录 [$(ls -d $W 2>/dev/null || true)]"
}
if [ "$ACTION" = down ]; then down; exit 0; fi
if [ "$ACTION" = init ]; then
  down; sudo mkdir -p $W/data; sudo cp -a $PD/data/chroma $PD/data/meta $W/data/      # 只拷 chroma / meta，不拷额度库
fi
printf '\n%s\n' "${ENVLINE:-}" | sudo tee $W/env >/dev/null     # 演练用配置文件：整份重写，不含任何密钥；字节与 B 段追加到线上文件的相同
IMG=$(sudo docker inspect -f '{{.Config.Image}}' sdtm-rag-public-api)                 # 与线上同一个镜像
sudo docker rm -f $C >/dev/null 2>&1 || true
sudo docker run -d --name $C --memory 1536m -p 192.168.64.2:18103:8000 \
  --mount type=bind,src=$W/data,dst=/app/data --mount type=bind,src=$W/env,dst=/app/.env,readonly \
  -e SDTM_RAG_INSTANCE=public \
  -e SDTM_RAG_VISITOR_SECRET="drill-$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')" -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=127.0.0.2 \
  -e SDTM_RAG_SELECTABLE_MODELS='[{"id":"haiku-5-5","label":"Claude Haiku 5.5","model":"anthropic/claude-haiku-5-5","verified":false,"max_output_tokens":16000}]' \
  -e SDTM_RAG_DEFAULT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_HARD_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_LIGHT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_FALLBACK_MODEL=anthropic/claude-haiku-5-5 \
  -e SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_HARD_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS=16000 \
  -e SDTM_RAG_RATE_LIMIT_ENABLED=false -e SDTM_RAG_WEB_SEARCH_ENABLED=false "$IMG" >/dev/null
ok=0; for i in $(seq 1 20); do
  sudo docker exec $C python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3
done
echo "health=$ok"
sudo docker logs $C 2>&1 | grep 'quota_settings' | tail -1 | sed 's/\x1b\[[0-9;]*m//g' \
  | grep -oE '\b(free_tier_disabled|quota_site_cap_usd|quota_byok_side_budget_usd)=[A-Za-z0-9_.]+' || true
echo "拒绝启动的报错行数=$(sudo docker logs $C 2>&1 | grep -c 'bad quota setting' || true)"
