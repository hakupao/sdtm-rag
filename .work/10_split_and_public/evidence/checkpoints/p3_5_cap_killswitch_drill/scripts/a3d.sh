VMS <<'EOF'
W=/tmp/drillpub
sudo systemctl reset-failed sdtm-killswitch-drill-restore-test.service 2>/dev/null || true   # 上一次试跑若以失败结束，同名单元会残留
printf '\n\n' | sudo tee $W/env.before-killswitch-drill >/dev/null        # 当作「演练前的文件」：不含开关那一行
st0=$(sudo docker inspect -f '{{.State.StartedAt}}' sdtm-rag-drill); st1=$st0
sudo systemd-run --unit=sdtm-killswitch-drill-restore-test --on-active=1min --timer-property=AccuracySec=1s /bin/sh -c 'F=/tmp/drillpub/env; B=$F.before-killswitch-drill; if [ -e "$B" ]; then cp -p "$B" "$F" && docker restart sdtm-rag-drill; fi'
echo "systemd-run 退出码=$?"
for i in $(seq 1 30); do st1=$(sudo docker inspect -f '{{.State.StartedAt}}' sdtm-rag-drill); [ "$st1" != "$st0" ] && break; sleep 3; done
ok=0; for i in $(seq 1 10); do sudo docker exec sdtm-rag-drill python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
sudo cmp -s $W/env $W/env.before-killswitch-drill && echo "文件已恢复" || echo "文件没有恢复"
echo "启动时间: 之前 $st0 之后 $st1 health=$ok"
echo "残留的定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore-test' || true)"
EOF
