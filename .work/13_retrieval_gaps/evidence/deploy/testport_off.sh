# 检索修复上线 (13): 测试端口验证 · 回滚开关 (T6; 在 VM 内执行)。
# 用新镜像起一个把三个新开关都设成 false 的临时实例 (私有档; 线上 chroma 的副本 + 线上 data 只读 + 生产 .env 只读挂载, 不读不印)。
# 看三样: 能启动、健康检查 200; 三个生效值都是 False (容器环境里的 Settings(), 外加服务进程自己的环境里那三个键);
# 留出题 v1 整套在这个实例上退回改前的红绿 (改前 = main f93144d: F-1 形 19/20、F-2 形 3/13、对照 4/6)。另跑一遍 CDISC 140 题, 供本机与线上镜像那一趟比 top5。
# 用法: { echo NEW_TAG=<sha>; cat 本脚本; } | <在 VM 内 bash -s>
set -eu
D=/Volumes/DevSSD/deploy-data/sdtm-rag
R=192.168.100.58/bojiang/sdtm-rag
[[ "${NEW_TAG:-}" =~ ^[0-9a-f]{40}$ ]] || { echo "先设 NEW_TAG=<40 位提交号>"; exit 1; }
NEW=$R:$NEW_TAG
ONLINE_BEFORE="$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')"
W=/tmp/tpo
cleanup() { sudo docker rm -f sdtm-rag-tpoff >/dev/null 2>&1 || true; sudo rm -rf $D/chroma_tp_off /tmp/tpo; }
trap cleanup EXIT
cleanup
sudo cp -a $D/data/chroma $D/chroma_tp_off
mkdir -p $W; chmod 777 $W
K1=SDTM_RAG_DOMAIN_ATTRIBUTE_FACTS_ENABLED; K2=SDTM_RAG_SPEC_SEAT_BY_ASK_ENABLED; K3=SDTM_RAG_GENERIC_VAR_USAGE_INJECT_ENABLED
sudo docker run -d --name sdtm-rag-tpoff --memory 1536m \
  --mount type=bind,src=$D/data,dst=/app/data,readonly \
  --mount type=bind,src=$D/chroma_tp_off,dst=/app/data/chroma \
  --mount type=bind,src=/opt/sdtm-rag/.env,dst=/app/.env,readonly \
  -v $W:/out -e SDTM_RAG_DOGFOOD_LOG_OVERRIDE=/tmp/df.md -e $K1=false -e $K2=false -e $K3=false "$NEW" >/dev/null
T0=$(date +%s); ok=0
for i in $(seq 1 60); do sudo docker exec sdtm-rag-tpoff python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
[ $ok = 1 ] || { echo "off health FAIL"; sudo docker logs --tail 30 sdtm-rag-tpoff 2>&1 | cut -c1-200; exit 1; }
echo "off 启动: health 200 (起容器后 $(( $(date +%s) - T0 )) 秒内); 镜像 $(sudo docker inspect sdtm-rag-tpoff --format '{{.Config.Image}}' | sed 's#.*:##'); 重启计数 $(sudo docker inspect sdtm-rag-tpoff --format '{{.RestartCount}}')"
sudo docker exec sdtm-rag-tpoff python -c "
import urllib.request
from server.config import settings
print('off health http', urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=5).status)
print('off 三个开关的生效值 (Settings()):', {k: getattr(settings, k) for k in ('domain_attribute_facts_enabled', 'spec_seat_by_ask_enabled', 'generic_var_usage_inject_enabled')})
env = dict(kv.split('=', 1) for kv in open('/proc/1/environ').read().split('\0') if '=' in kv)
print('off 服务进程 (PID 1) 环境里的三个键:', {k: env.get(k) for k in ('$K1', '$K2', '$K3')})
"
echo "off freshness: $(sudo docker exec sdtm-rag-tpoff python -m scripts.check_index_freshness 2>&1 | head -2 | tr '\n' ' ')"
sudo docker exec sdtm-rag-tpoff python -m eval.heldout_gaps.check /out/heldout_v1.json --set eval/heldout_gaps/heldout_v1.yml > $W/heldout_v1.log 2>&1 || { echo "heldout v1 退出码非 0"; tail -5 $W/heldout_v1.log; exit 1; }
grep -E '^(GREEN|RED|SUMMARY)' $W/heldout_v1.log
python3 -c "
import json; d = json.load(open('/tmp/tpo/heldout_v1.json')); rs = d['results']; assert len(rs) >= 30
print('@@HELDOUT_off_v1 ' + json.dumps({'summary': d['summary'], 'green': {r['id']: r['green'] for r in rs}, 'has_facts': {r['id']: r['has_facts'] for r in rs}, 'top15': {r['id']: [c['chunk_id'] for c in r['top15']] for r in rs}}, ensure_ascii=False))"
sudo docker exec sdtm-rag-tpoff python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output /out/cdisc.json >$W/cdisc.log 2>&1
python3 -c "
import json; d = json.load(open('/tmp/tpo/cdisc.json')); rs = d['results']; assert len(rs) >= 40
print('off cdisc n', len(rs), 'avg', d['summary']['source_recall_avg'], 'notperfect', sorted(r['id'] for r in rs if r['source_recall'] != 1.0))
print('@@CDISC_off ' + json.dumps({'recall': {r['id']: r['source_recall'] for r in rs}, 'top5': {r['id']: r['top5_sources'] for r in rs}}, ensure_ascii=False))"
echo "线上未受影响: 之前 [$ONLINE_BEFORE] 之后 [$(sudo docker inspect sdtm-rag-api --format '{{.Config.Image}} {{.State.Status}} {{.State.StartedAt}}' | sed 's#.*/##')] health $(curl -s -o /dev/null -w '%{http_code}' --max-time 8 http://127.0.0.1:8000/api/health)"
cleanup
echo "残留检查: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -E 'sdtm-rag-tp' | tr '\n' ' ')] 副本 [$(sudo ls $D | grep -E '_tp_' | tr '\n' ' ')] [$(ls -d /tmp/tpo 2>/dev/null)]"
echo TPDONE
