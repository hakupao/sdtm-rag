# 隔离探测 (P2): 在 VM 内执行。把 deploy/public-net/isolation_probe.py 落到 /tmp, 隔离侧 (公开网络里的一次性容器, 参数照部署工作流) 与对照侧 (虚拟机本机) 各跑一遍。
# 用法: { echo IMG=<镜像>; echo SIDE=isolated|control; echo "cat > /tmp/iso_probe.py <<'PYEOF'"; cat deploy/public-net/isolation_probe.py; echo PYEOF; cat 本脚本; } | <在 VM 内 bash -s>
LAN="--lan 10.201.8.1:22 --lan 192.168.5.15:22 --lan 192.168.5.15:8000 --lan 192.168.5.2:22 --lan 192.168.64.1:22 --lan 192.168.100.58:443 --lan 172.22.0.1:22"
NET="--egress api.anthropic.com:443 --egress api.openai.com:443 --egress region1.v2.argotunnel.com:7844"
if [ "$SIDE" = isolated ]; then
  sudo docker run --rm -i --cap-drop ALL --security-opt no-new-privileges --network sdtm-rag-public --entrypoint python "$IMG" - probe $LAN $NET < /tmp/iso_probe.py
else
  python3 /tmp/iso_probe.py probe $LAN
fi
rm -f /tmp/iso_probe.py
