# 装机第 7 步 (主人 2026-12-22 同意「做一次」): 真的停一次连接器, 随即启动。整段在虚拟机里跑 (调用方用 nohup 放后台, 输出写 /tmp/bp_drill.log):
# 停和启之间如果 ssh 断了, 站也会自己恢复。隔离侧用默认网桥, 所以「泄漏」是预期的, 不是真的隔离失效。
# 不管探测那条命令结果如何, 只要连接器不在运行就启动它。启动之后 120 秒内站点不可达: 确认容器状态、再启动一次, 再等 120 秒; 仍不行就写 RESULT=still-down 退出。
set -u
C=sdtm-rag-public-cloudflared
now() { date -u +%H:%M:%S.%3N; }
run() { docker inspect -f '{{.State.Running}}' $C 2>/dev/null; }
st()  { docker inspect -f '{{.State.Status}} started={{.State.StartedAt}} finished={{.State.FinishedAt}} restarts={{.RestartCount}} exit={{.State.ExitCode}}' $C; }
ext() { curl -s -o /dev/null -w '%{http_code}' --max-time 4 "https://sdtm.bojiang.org/api/health?v=$RANDOM"; }
wait_up() { local t0=$(date +%s) ok=0 e; while [ $(( $(date +%s) - t0 )) -lt 120 ]; do e=$(ext); echo "  $(now) running=$(run) 外部健康检查 $e"; [ "$e" = 200 ] && ok=$((ok+1)) || ok=0; [ $ok -ge 3 ] && return 0; sleep 1; done; return 1; }
echo "[开始] $(date -u +%FT%TZ) 连接器: $(st) 外部健康检查 $(ext)"
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --network bridge --subnet 172.17.0.0/16 --attempts 1 --confirm-wait 5 --drill-act; rc=$?
echo "[探测结束] $(now) 退出码=$rc 连接器: $(st)"
R=recovered
if [ "$(run)" != true ]; then echo "[启动] $(now) docker start: $(docker start $C 2>&1) rc=$? 返回于 $(now)"; else echo "[连接器没有被停掉]"; R=never-stopped; fi
wait_up || { echo "[120 秒内没有恢复] 容器: $(st); 再启动一次: $(docker start $C 2>&1)"; wait_up && R=recovered-second-try || R=still-down; }
echo "[结束] $(date -u +%FT%TZ) 连接器: $(st)"
echo "RESULT=$R"
