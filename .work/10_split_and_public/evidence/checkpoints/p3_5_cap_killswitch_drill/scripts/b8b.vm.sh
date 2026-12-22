sudo systemctl stop sdtm-killswitch-drill-restore.timer; echo "定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"
