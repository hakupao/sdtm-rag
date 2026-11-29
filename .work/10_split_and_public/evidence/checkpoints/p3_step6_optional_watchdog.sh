# 第 6 步可选验证: 规则文件挪开 → 巡检重装失败 → 连接器被停; 随后复原。在 VM 内执行。
# 不开 set -e (预期有一步失败); 复原挂在 trap 上: 本机会话断了也会在虚拟机里把文件挪回去。
D=/etc/sdtm-rag-public; F=$D/isolation.nft; c=sdtm-rag-public-cloudflared; W=sdtm-rag-public-isolation-watch.service
restore() { if sudo test -e $F.off && ! sudo test -e $F; then sudo mv $F.off $F; echo "[trap] 规则文件已挪回"; fi; }
trap restore EXIT HUP INT TERM
drops() { sudo nft list table inet sdtm_rag_public_isolation 2>/dev/null | grep -c drop; }
cs() { sudo docker inspect $c --format 'status={{.State.Status}} started={{.State.StartedAt}} finished={{.State.FinishedAt}} exit={{.State.ExitCode}} restarts={{.RestartCount}}'; }
# 等到定时器刚触发过 (它每分钟整分前后触发), 留出最长的空档
while :; do s=$(date +%S); s=${s#0}; [ "$s" -ge 12 ] && [ "$s" -le 22 ] && break; sleep 1; done
echo "0 之前: $(date -u +%FT%TZ) 文件 sha=$(sudo sha256sum $F | cut -c1-16) $(sudo stat -c '%a %U:%G %s' $F) drop=$(drops) 巡检=$(systemctl is-active $W)/$(systemctl is-failed $W) 连接器 $(cs)"
T0=$(date '+%F %T')
sudo mv $F $F.off; echo "1 挪开 rc=$? 目录: [$(sudo ls $D | tr '\n' ' ')] .off sha=$(sudo sha256sum $F.off | cut -c1-16) 内核里 drop=$(drops)"
TS=$(date -u +%FT%T.%NZ)
sudo systemctl start $W; echo "2 systemctl start 巡检 rc=$? (预期非 0) 触发时刻 $TS 结束 $(date -u +%FT%TZ)"
echo "3 巡检状态: is-failed=$(systemctl is-failed $W) Result=$(systemctl show $W -p Result --value) ExecMainStatus=$(systemctl show $W -p ExecMainStatus --value)"
echo "4 连接器: $(cs)"
echo "5 文件仍挪开时: 内核里 drop=$(drops) 隔离表数=$(sudo nft list tables | grep -c sdtm_rag_public_isolation) 公开容器=$(sudo docker inspect sdtm-rag-public-api --format '{{.State.Status}}/{{.State.Health.Status}}') 定时器=$(systemctl is-active sdtm-rag-public-isolation-watch.timer)"
echo "6 巡检日志 (自 $T0):"; sudo journalctl -u $W --since "$T0" --no-pager -o short-iso | sed 's/^/    /'
# —— 复原 ——
sudo mv $F.off $F; echo "7 挪回 rc=$? 目录: [$(sudo ls $D | tr '\n' ' ')] sha=$(sudo sha256sum $F | cut -c1-16) $(sudo stat -c '%a %U:%G %s' $F)"
sudo systemctl start $W; echo "8 systemctl start 巡检 rc=$? (预期 0) is-failed=$(systemctl is-failed $W) Result=$(systemctl show $W -p Result --value)"
echo "9 nft 表: $(sudo nft list tables | tr '\n' ';') drop=$(drops)"
echo "10 复原后、启动前 连接器: $(cs)"
sudo docker start $c; echo "11 docker start rc=$? $(date -u +%FT%TZ)"
sleep 3; echo "12 连接器: $(cs)"
echo "13 定时器=$(systemctl is-active sdtm-rag-public-isolation-watch.timer)/$(systemctl is-enabled sdtm-rag-public-isolation-watch.timer) nftables.service=$(systemctl is-enabled nftables.service)"
