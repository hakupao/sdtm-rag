# 只对 run 371 / job 748 的作业容器执行一次 docker exec: 只解析 event.json, 只打印 inputs 的三个字段 (协调方 2026-12-23 许可, 只用于这一次只构建)。TASK 由调用方拼上 (取自该作业日志的「received task N of job deploy」)。
C=$(sudo docker ps --format '{{.Names}}' | grep -E "^GITEA-ACTIONS-TASK-${TASK}-WORKFLOW-sdtm-rag-JOB-deploy-[0-9a-f]+$")
[ "$(printf '%s\n' "$C" | grep -c .)" = 1 ] || { echo "没有找到唯一的作业容器, 不执行"; exit 0; }
echo "作业容器 TASK-$TASK 启动于 $(sudo docker inspect "$C" --format '{{.State.StartedAt}}')"
sudo docker exec "$C" python3 -c "
import json
i = json.load(open('/var/run/act/workflow/event.json')).get('inputs') or {}
print({k: i.get(k, '<没有这个键>') for k in ('tag', 'deploy', 'force_data_mismatch')})" 2>&1 | tail -1 | cut -c1-200
