# 推送后看运行列表: 列出 id > $1 的运行; 其中 event = push 的立即取消 (接口见 DEPLOY.md 第 0 步)。
# 用法: sh push_watch.sh <推送前最新运行的 id>
D=$(dirname "$0"); BASE=$1
sh $D/gitea.sh GET "/repos/bojiang/sdtm-rag/actions/runs?limit=10" | python3 -c "
import sys, json
t = sys.stdin.read(); j = json.loads(t[:t.rindex('HTTP')])
rs = j['workflow_runs']; assert rs, '运行列表是空的'
new = [r for r in rs if r['id'] > $BASE]
print('最新 id', rs[0]['id'], '| id >', $BASE, '的运行:', [(r['id'], r['event'], r['status'], r['head_sha'][:7]) for r in new] or '无')
print('CANCEL_IDS', ' '.join(str(r['id']) for r in new if r['event'] == 'push'))
" | tee /tmp/push_watch_$$.txt
for id in $(sed -n 's/^CANCEL_IDS //p' /tmp/push_watch_$$.txt); do
  echo "⛔ 被推送触发的运行 $id → 取消:"; sh $D/gitea.sh POST "/repos/bojiang/sdtm-rag/actions/runs/$id/cancel" | tail -c 300
done
rm -f /tmp/push_watch_$$.txt
