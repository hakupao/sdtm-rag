echo "开工前同名定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"      # 必须是 0（上一次中断留下的也会被数到）
sudo systemctl reset-failed sdtm-killswitch-drill-restore.service 2>/dev/null || true                                             # 上一次若以失败结束，同名单元会残留
sudo systemd-run --unit=sdtm-killswitch-drill-restore --on-active=25min --timer-property=AccuracySec=1s /bin/sh -c 'F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill; if [ -e "$B" ]; then cp -p "$B" "$F" && docker restart sdtm-rag-public-api; fi'
echo "systemd-run 退出码=$?"
echo "现在的定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"
