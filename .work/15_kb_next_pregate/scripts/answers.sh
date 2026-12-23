#!/bin/bash
# 起两个本机公开档服务 (旧库 / 新库), 各答一遍, 然后停掉。用法 (仓根): answers.sh <主仓 .env> <趟次标签> [题号]
set -euo pipefail
S=$PWD/.work/15_kb_next_pregate/scripts; O=$PWD/.cache/kbnext/out; PY=$PWD/.venv/bin/python; 
trap 'pkill -f "uvicorn server.main:app --host 127.0.0.1 --port 1876[12]" || true' EXIT   # launch.py 的孙进程, 按完整命令行停
one() { "$PY" "$S/launch.py" "$ENVF" "pub_$1" --public --answer -- uvicorn server.main:app --host 127.0.0.1 --port "$2" --workers 1 >"$O/serve_$1.log" 2>&1 & }
ENVF=$1; one old 18761; one new 18762
for p in 18761 18762; do for i in $(seq 90); do curl -sf "http://127.0.0.1:$p/api/health" >/dev/null && break; sleep 1; done; curl -sf "http://127.0.0.1:$p/api/info" | cut -c1-300; echo; done
"$PY" "$S/ask.py" 18761 old "$O/ans_old_$2.json" ${3:-} & a=$!; "$PY" "$S/ask.py" 18762 new "$O/ans_new_$2.json" ${3:-} & b=$!; wait $a $b
