# 隔离探测 (在 VM 内执行): 与 13 的 iso_probe.sh 相同, 但目标取自 main 上的清单 (调用方用 read_targets.py 读出来, 拼成 LAN / EGRESS 两行), 不再写死。
# 用法: { echo IMG=…; echo SIDE=isolated|control; echo "LAN='…'"; echo "EGRESS='…'"; echo "cat > /tmp/iso_probe.py <<'PYEOF'"; cat deploy/public-net/isolation_probe.py; echo PYEOF; cat 本脚本; } | <在 VM 内 bash -s>
A=; for t in $LAN; do A="$A --lan $t"; done; [ "$SIDE" = isolated ] && for t in $EGRESS; do A="$A --egress $t"; done
if [ "$SIDE" = isolated ]; then sudo docker run --rm -i --cap-drop ALL --security-opt no-new-privileges --network sdtm-rag-public --entrypoint python "$IMG" - probe $A < /tmp/iso_probe.py
else python3 /tmp/iso_probe.py probe $A; fi
rm -f /tmp/iso_probe.py
