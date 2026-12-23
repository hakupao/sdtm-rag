# 第 2–8 步实际执行的命令

从执行会话的记录里原样取出，只把主机名、仓库路径和临时目录换成占位符。`VMS` / `VMPUT` 见 `lib.sh`；第 1 步是 `s1_check.vm.sh`，第 7 步送进虚拟机的脚本是 `s7_drill.vm.sh`，外部探测是 `probe_ext.py`。
第 6 步有两段：前一段写好单元后停在启用之前（它要求 `verify` 一行输出都没有，而系统自带 `xfs_scrub` 单元的弃用提示占了几行）；看过输出、两个退出码都是 0 之后，用后一段启用。

## 2026-12-23T02:12:54Z

````bash
set -e; cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; I=<临时目录>/inst
export MINI=<mini 主机>; . ./lib.sh; D=/usr/local/lib/sdtm-rag-public-boot-probe
{ date -u +%FT%TZ; echo "sudo install -d -m 755 -o root -g root $D" | VMS
for f in boot_probe.py isolation_probe.py isolation_targets.env; do VMPUT $D/$f < $I/$f; done
VMS <<EOF
sudo chmod 644 $D/boot_probe.py $D/isolation_probe.py $D/isolation_targets.env
stat -c '%U:%G %a %n' /usr/local/lib $D $D/*
cd $D && sha256sum boot_probe.py isolation_probe.py isolation_targets.env
EOF
} | tee s2_install_out.txt
echo "== 与提交 cf48fe2 比"; grep -E '^[0-9a-f]{64}' s2_install_out.txt | diff - <(head -3 sha256_commit_cf48fe2.txt) && echo 三个文件逐字节相同
````

## 2026-12-23T02:12:59Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
{ VMS <<'EOF'
date -u +%FT%TZ
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --dry-run --attempts 1; echo "退出码=$?"
date -u +%FT%TZ
EOF
VMS < conn_mark.vm.sh; } 2>&1 | tee s3_green_out.txt
````

## 2026-12-23T02:13:32Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
{ VMS <<'EOF'
date -u +%FT%TZ
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --network bridge --subnet 172.17.0.0/16 --attempts 1 --confirm-wait 5; echo "退出码=$?"
date -u +%FT%TZ
EOF
VMS < conn_mark.vm.sh; } 2>&1 | tee s4_red_out.txt
````

## 2026-12-23T02:13:44Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
{ VMS <<'EOF'
date -u +%FT%TZ
echo "默认网桥上的容器地址: $(docker network inspect bridge -f '{{range .Containers}}{{.IPv4Address}} {{end}}')|"
sed 's/192\.168\.100\.58:443/172.17.255.254:9/' /usr/local/lib/sdtm-rag-public-boot-probe/isolation_targets.env > /tmp/bp_targets.env
grep -c '172.17.255.254:9' /tmp/bp_targets.env
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --targets /tmp/bp_targets.env --attempts 2 --interval 5
echo "退出码=$?"; rm /tmp/bp_targets.env; ls /tmp/bp_targets.env 2>&1
date -u +%FT%TZ
EOF
VMS < conn_mark.vm.sh; } 2>&1 | tee s5_inconclusive_out.txt | grep -v ' PASS  '
````

## 2026-12-23T02:15:07Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; I=<临时目录>/inst; export MINI=<mini 主机>; . ./lib.sh
{ date -u +%FT%TZ
for u in service timer; do VMPUT /etc/systemd/system/sdtm-rag-public-boot-probe.$u < $I/sdtm-rag-public-boot-probe.$u; done
VMS <<'EOF'
cd /etc/systemd/system; stat -c '%U:%G %a %n' sdtm-rag-public-boot-probe.*; sha256sum sdtm-rag-public-boot-probe.service sdtm-rag-public-boot-probe.timer
for u in service timer; do sudo systemd-analyze verify /etc/systemd/system/sdtm-rag-public-boot-probe.$u; echo "verify $u 退出码=$?"; done
EOF
} 2>&1 | tee s6_units_out.txt
grep -E '^[0-9a-f]{64}' s6_units_out.txt | diff - <(tail -2 sha256_commit_cf48fe2.txt) && [ "$(grep -c '退出码=0' s6_units_out.txt)" = 2 ] && [ "$(wc -l < s6_units_out.txt)" -eq 7 ] && echo "两个单元逐字节相同, verify 无输出" && VMS <<'EOF' 2>&1 | tee -a s6_units_out.txt
sudo systemctl daemon-reload; echo "启用于 $(date -u +%FT%TZ)"
sudo systemctl enable --now sdtm-rag-public-boot-probe.timer; echo "enable 退出码=$?"
sleep 2; U=sdtm-rag-public-boot-probe
for i in $(seq 1 45); do s=$(systemctl is-active $U.service); [ "$s" = activating ] || break; sleep 2; done
echo "service: $s 于 $(date -u +%FT%TZ)"
sudo journalctl -u $U.service --since -5min --no-pager -o cat
systemctl show $U.service -p Result -p ExecMainStatus -p ExecMainStartTimestamp -p ExecMainExitTimestamp
echo "timer: $(systemctl is-enabled $U.timer) / $(systemctl is-active $U.timer)"; systemctl list-timers --all --no-pager $U.timer
docker inspect -f '连接器 id={{slice .Id 0 12}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' sdtm-rag-public-cloudflared
echo "is-system-running: $(systemctl is-system-running)"
EOF
````

## 2026-12-23T02:15:15Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
grep -c 'boot-probe.*:[0-9]*:' s6_units_out.txt
VMS <<'EOF' 2>&1 | tee s6_enable_out.txt
sudo systemctl daemon-reload; echo "启用于 $(date -u +%FT%TZ)"
sudo systemctl enable --now sdtm-rag-public-boot-probe.timer; echo "enable 退出码=$?"
sleep 2; U=sdtm-rag-public-boot-probe
for i in $(seq 1 45); do s=$(systemctl is-active $U.service); [ "$s" = activating ] || break; sleep 2; done
echo "service: $s 于 $(date -u +%FT%TZ)"
sudo journalctl -u $U.service --since -5min --no-pager -o cat
systemctl show $U.service -p Result -p ExecMainStatus -p ExecMainStartTimestamp -p ExecMainExitTimestamp
echo "timer: $(systemctl is-enabled $U.timer) / $(systemctl is-active $U.timer)"; systemctl list-timers --all --no-pager $U.timer
docker inspect -f '连接器 id={{slice .Id 0 12}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' sdtm-rag-public-cloudflared
echo "is-system-running: $(systemctl is-system-running)"
echo "== 文档第 9 节的查询命令"; sudo journalctl -b -u sdtm-rag-public-boot-probe.service -g '^boot-probe RESULT' --no-pager
EOF
curl -s -o /dev/null -w '外部首页 %{http_code}\n' https://sdtm.bojiang.org/
````

## 2026-12-23T02:16:03Z（第 7 步）

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
# (此处原有写出 conn_after.vm.sh 的一段, 内容就是同目录那个文件)
bash -n conn_after.vm.sh && VMS < conn_after.vm.sh | tee s7_before_out.txt
rm -f s7_probe_ext.log; nohup python3 probe_ext.py 100 s7_probe_ext.log > /dev/null 2>&1 &
sleep 6; cat <仓库>/.work/14_boot_isolation_probe/evidence/deploy/s7_probe_ext.log
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy
if [ "$(grep -c ' 200 ' s7_probe_ext.log)" -ge 4 ]; then
 { echo "cat > /tmp/bp_drill.sh <<'DRILLEOF'"; cat s7_drill.vm.sh; echo DRILLEOF; echo 'sha256sum /tmp/bp_drill.sh; nohup bash /tmp/bp_drill.sh > /tmp/bp_drill.log 2>&1 < /dev/null & sleep 1; echo "已在后台启动 $(date -u +%T)"'; } | VMS; shasum -a 256 s7_drill.vm.sh
 echo 'for i in $(seq 1 80); do grep -q ^RESULT= /tmp/bp_drill.log && break; sleep 1; done; cat /tmp/bp_drill.log' | VMS | tee s7_drill_out.txt
else echo "外部探测不正常, 没有动手"; fi
````

## 2026-12-23T02:16:33Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
{ cat conn_after.vm.sh; echo 'echo "date 的毫秒写法: $(for i in 1 2 3 4 5 6; do date +%3N; done | tr "\n" " ") / $(date --version | head -1)"; for i in $(seq 1 40); do date "+%3N %N"; done | awk "substr(\$2,1,1)==\"0\"" | head -3'; } | VMS | tee s7_after_out.txt
until ! pgrep -f 'probe_ext.py 100' >/dev/null; do sleep 1; done
sort s7_probe_ext.log | awk '{print $2}' | sort | uniq -c; sort s7_probe_ext.log | awk '$1>="02:16:13" && $1<="02:16:25"'
python3 - <<'EOF'
rows=sorted(l.split() for l in open("s7_probe_ext.log"))
sec=lambda t:(lambda h,m,s:int(h)*3600+int(m)*60+float(s))(*t.split(":"))
bad=[i for i,r in enumerate(rows) if r[1]!="200"]
print("样本",len(rows),"非200",len(bad), rows[0][0],"-",rows[-1][0])
if bad:
    a,b=bad[0],bad[-1]; print("最后一个200",rows[a-1],"首个非200",rows[a],"末个非200",rows[b],"恢复200",rows[b+1])
    print("按发出时刻: 下限 %.2f 上限 %.2f 秒"%(sec(rows[b][0])-sec(rows[a][0]),sec(rows[b+1][0])-sec(rows[a-1][0])))
EOF
curl -s -o /dev/null -w '外部首页 %{http_code}\n' https://sdtm.bojiang.org/
````

## 2026-12-23T02:17:56Z

````bash
cd <仓库>/.work/14_boot_isolation_probe/evidence/deploy; export MINI=<mini 主机>; . ./lib.sh
{ VMS <<'EOF'
echo "== 隔离探测再跑一遍 $(date -u +%FT%TZ)"
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --dry-run --attempts 1; echo "退出码=$?"
echo "== date 毫秒 (第 7 步日志里毫秒对不上的原因): 5 毫秒写成 $(date -d @1.005 +%S.%3N), 99 毫秒写成 $(date -d @1.099 +%S.%3N)"
rm -f /tmp/bp_drill.sh /tmp/bp_drill.log
echo "== 装上的文件"; sha256sum /usr/local/lib/sdtm-rag-public-boot-probe/* /etc/systemd/system/sdtm-rag-public-boot-probe.service /etc/systemd/system/sdtm-rag-public-boot-probe.timer; ls -A /usr/local/lib/sdtm-rag-public-boot-probe | tr '\n' ' '; echo
echo "== 定时器: $(systemctl is-enabled sdtm-rag-public-boot-probe.timer) / $(systemctl is-active sdtm-rag-public-boot-probe.timer); 服务上次 $(systemctl show sdtm-rag-public-boot-probe.service -p Result --value)"
EOF
VMS < s1_check.vm.sh; curl -s -o /dev/null -w '外部首页 %{http_code}\n' https://sdtm.bojiang.org/; } 2>&1 | tee s8_final_out.txt
echo "== 与第 1 步的差异"; diff s1_check_out.txt <(sed -n '/^\[T\]/,/^临时/p' s8_final_out.txt)
````
