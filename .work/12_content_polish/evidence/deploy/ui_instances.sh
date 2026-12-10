# 对外内容审查上线 (12): 用新镜像起两个临时实例供浏览器检查 (在 VM 内执行; 从 11 原样复制)。第一行由调用方拼上 NEW_TAG=<sha> 与 ACTION=up|down。
# 私有档: 线上 chroma 副本 + 线上 data 只读 + 生产 .env 只读 (与测试端口相同)。公开档: 公开线上 chroma / meta 的副本,
# SDTM_RAG_INSTANCE=public, 不带 .env、不带任何 key; 模型 / 额度设置照 10 的 p3_4c_local_public.sh (与线上公开档一样只有 haiku-5-5)。端口只绑虚拟机 lima0 地址 192.168.64.2 (只有 mini 本机能到), 本机经 ssh 转发访问。
set -eu
D=/Volumes/DevSSD/deploy-data/sdtm-rag
PD=/Volumes/DevSSD/deploy-data/sdtm-rag-public
IMG=192.168.100.58/bojiang/sdtm-rag:$NEW_TAG
down() {
  sudo docker rm -f sdtm-rag-uiprv sdtm-rag-uipub >/dev/null 2>&1 || true
  sudo rm -rf $D/chroma_ui_prv /tmp/uipub
  echo "残留: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-ui(prv|pub)' | tr '\n' ' ')] 副本 [$(sudo ls $D | grep -E '_ui_' | tr '\n' ' ')] [$(ls -d /tmp/uipub 2>/dev/null)]"
}
if [ "$ACTION" = down ]; then down; exit 0; fi
down
sudo cp -a $D/data/chroma $D/chroma_ui_prv
sudo mkdir -p /tmp/uipub/data && sudo cp -a $PD/data/chroma $PD/data/meta /tmp/uipub/data/
sudo docker run -d --name sdtm-rag-uiprv --memory 1536m -p 192.168.64.2:18101:8000 \
  --mount type=bind,src=$D/data,dst=/app/data,readonly --mount type=bind,src=$D/chroma_ui_prv,dst=/app/data/chroma \
  --mount type=bind,src=/opt/sdtm-rag/.env,dst=/app/.env,readonly -e SDTM_RAG_DOGFOOD_LOG_OVERRIDE=/tmp/df.md "$IMG" >/dev/null
sudo docker run -d --name sdtm-rag-uipub --memory 1536m -p 192.168.64.2:18102:8000 \
  --mount type=bind,src=/tmp/uipub/data,dst=/app/data -e SDTM_RAG_INSTANCE=public \
  -e SDTM_RAG_VISITOR_SECRET="ui-check-$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')" -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=127.0.0.2 -e SDTM_RAG_QUOTA_FREE_PER_DAY=10 \
  -e SDTM_RAG_SELECTABLE_MODELS='[{"id":"haiku-5-5","label":"Claude Haiku 5.5","model":"anthropic/claude-haiku-5-5","verified":false,"max_output_tokens":16000}]' \
  -e SDTM_RAG_DEFAULT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_HARD_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_LIGHT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_FALLBACK_MODEL=anthropic/claude-haiku-5-5 \
  -e SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_HARD_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS=16000 \
  -e SDTM_RAG_RATE_LIMIT_ENABLED=false -e SDTM_RAG_WEB_SEARCH_ENABLED=false "$IMG" >/dev/null
for c in sdtm-rag-uiprv sdtm-rag-uipub; do
  ok=0; for i in $(seq 1 60); do sudo docker exec $c python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
  [ $ok = 1 ] && echo "$c health ok, 档位 $(sudo docker exec $c python -c 'from server.config import settings;print(settings.instance)')" || { echo "$c health FAIL"; sudo docker logs --tail 30 $c 2>&1 | cut -c1-300; down; exit 1; }
done
