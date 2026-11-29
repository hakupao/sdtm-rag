#!/bin/sh
# 3.4c: 在本机起一个公开档实例 (只听 127.0.0.1), 给盘点、截图、key 路径核实用。不碰线上站、不碰虚拟机。
#
# 用法 (在检出根目录):
#   sh .work/10_split_and_public/evidence/checkpoints/p3_4c_local_public.sh <数据根> <端口> [日志文件]
#   可选环境变量: FREE_PER_DAY=1 (把每访客每日免费题调成 1, 用来走到「额度用完」的真实拒绝)
#                 KEYS_ENV=<文件> (只从里面取 *_API_KEY 四个键; 默认是主仓的 .env, 只读)
#                 NO_KEYS=1 (不带任何服务端 key: 只看界面、不发真答题时用)
#                 RATE_PER_MIN=600 (把每访客 / 每 IP 的提问限流放宽; 截图脚本要在一分钟内把 10 题用完时用。
#                                   不设 = 代码默认值)
#
# <数据根>/chroma 要先备好: 主仓 data/chroma 的**副本**, 删掉 study* 集合 (公开档启动自检发现研究集合会拒绝启动;
# chromadb 打开库时会写文件, 所以不能直接指向主仓的库)。数据根不要放在检出目录的 data/ 下 (那里有 pre-commit 闸要用的
# data/study, 公开档看到它会拒绝启动)。
#
# 与线上公开站的差别 (本机近似, 不是线上配置的副本): 可选模型 = haiku-5-5 / Claude Haiku 5.5、联网关 (web_search_enabled=false)、
# 每访客每天 10 题 —— 这几项协调方 2026-11-29 只读核对过线上, 本机照此配; 输出上限本机取 16000 (线上的值没有读过);
# 可信代理填了一个不会出现的地址, 访客 IP 一律是 127.0.0.1; 没有隧道, 没有 Cloudflare; 全局限流关 (截图脚本一次要拉十几个静态文件)。
# 想看「联网参考」勾选框和关于页里搜索服务那一条: WEB_SEARCH=true (代码默认值; 线上是关的)。
set -eu
DATA_ROOT=${1:?用法: p3_4c_local_public.sh <数据根> <端口> [日志文件]}
PORT=${2:?需要端口}
LOG=${3:-}
KEYS_ENV=${KEYS_ENV:-/Volumes/DevSSD/Project/sdtm-rag/.env}

[ -d "$DATA_ROOT/chroma" ] || { echo "没有 $DATA_ROOT/chroma" >&2; exit 2; }

# 只留运行需要的最小环境: 不继承外面的 SDTM_RAG_*; key 只取四个 *_API_KEY, 不回显。
get() { sed -n "s/^$1=//p" "$KEYS_ENV" | tail -1 | sed 's/^"\(.*\)"$/\1/'; }
if [ "${NO_KEYS:-0}" = 1 ]; then
  ANTHROPIC_API_KEY=; OPENAI_API_KEY=
else
  ANTHROPIC_API_KEY=$(get ANTHROPIC_API_KEY); OPENAI_API_KEY=$(get OPENAI_API_KEY)
fi

MODEL=anthropic/claude-haiku-5-5
set -- env -i PATH="$PATH" HOME="$HOME" LANG=en_US.UTF-8 \
  LITELLM_MODE=PRODUCTION \
  ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY" OPENAI_API_KEY="$OPENAI_API_KEY" \
  SDTM_RAG_INSTANCE=public \
  SDTM_RAG_DATA_DIR_OVERRIDE="$DATA_ROOT" \
  SDTM_RAG_CHROMA_DIR_OVERRIDE="$DATA_ROOT/chroma" \
  SDTM_RAG_VISITOR_SECRET="local-3-4c-$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')" \
  SDTM_RAG_QUOTA_TRUSTED_PROXIES=127.0.0.2 \
  SDTM_RAG_QUOTA_FREE_PER_DAY="${FREE_PER_DAY:-10}" \
  SDTM_RAG_SELECTABLE_MODELS='[{"id":"haiku-5-5","label":"Claude Haiku 5.5","model":"'$MODEL'","verified":false,"max_output_tokens":16000}]' \
  SDTM_RAG_DEFAULT_MODEL=$MODEL SDTM_RAG_HARD_MODEL=$MODEL SDTM_RAG_LIGHT_MODEL=$MODEL SDTM_RAG_FALLBACK_MODEL=$MODEL \
  SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS=16000 SDTM_RAG_HARD_MAX_OUTPUT_TOKENS=16000 \
  SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS=16000 SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS=16000 \
  SDTM_RAG_RATE_LIMIT_ENABLED=false \
  SDTM_RAG_WEB_SEARCH_ENABLED="${WEB_SEARCH:-false}" \
  ${RATE_PER_MIN:+SDTM_RAG_QUOTA_RATE_PER_MIN=$RATE_PER_MIN SDTM_RAG_QUOTA_RATE_BURST=$RATE_PER_MIN} \
  ${RATE_PER_MIN:+SDTM_RAG_QUOTA_IP_RATE_PER_MIN=$RATE_PER_MIN SDTM_RAG_QUOTA_IP_RATE_BURST=$RATE_PER_MIN} \
  ${RATE_PER_MIN:+SDTM_RAG_QUOTA_INFLIGHT_PER_IP=50} \
  .venv/bin/uvicorn server.main:app --host 127.0.0.1 --port "$PORT" --workers 1
if [ -n "$LOG" ]; then exec "$@" >"$LOG" 2>&1; else exec "$@"; fi
