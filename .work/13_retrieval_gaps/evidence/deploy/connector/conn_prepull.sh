# 升级准备 (在 VM 内执行; 不动正在运行的连接器): 拉新版本的镜像、记下实际的摘要、用不联网不带 token 的一次性容器看版本与我们用到的参数是否还在;
# 再从公开网络里的一次性容器 (参数照部署工作流的隔离探测: 去掉全部 capability、no-new-privileges) 试两样新版本启动时会用到的出站:
#   ① 到 Cloudflare 接入点 TCP 7844 的 TLS 1.3 握手 (2026.12.2 起连接器要求 TLS 1.3; SNI 用 http2 连接的 h2.cftunnel.com);
#   ② 到 api.cftunnel.com:443 的 TLS 握手 (2026.12.1 起新增的「启动时引导」在灰度打开时会访问它)。
# 握手不校验证书 (只看能不能在这条网络路径上协商出 TLS 1.3), 不发送任何请求。
set -u
D() { sudo docker "$@"; }
NEW=cloudflare/cloudflared:2026.12.2
APP=192.168.100.58/bojiang/sdtm-rag:aa2cc88eaf6a7b9e57fde159d22d0bd55f434386
echo "[T] $(date -u +%FT%TZ)"
D pull -q $NEW; echo "pull rc=$?"
echo "RepoDigests: $(D image inspect $NEW --format '{{.RepoDigests}}') | id=$(D image inspect $NEW --format '{{.Id}}') | 平台 $(D image inspect $NEW --format '{{.Os}}/{{.Architecture}}') | 镜像自带用户 $(D image inspect $NEW --format '{{.Config.User}}') | entrypoint $(D image inspect $NEW --format '{{.Config.Entrypoint}}') cmd $(D image inspect $NEW --format '{{.Config.Cmd}}')"
echo "本地 cloudflared 镜像:"; D images cloudflare/cloudflared --digests --format '  {{.Repository}}:{{.Tag}} {{.Digest}} id={{.ID}}'
for IMG in $NEW cloudflare/cloudflared@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6; do
  echo "== $IMG =="
  echo "version: $(D run --rm --network none --cap-drop ALL --security-opt no-new-privileges --read-only --user 65532:65532 --entrypoint cloudflared $IMG --version 2>&1 | head -1)"
  H=$(D run --rm --network none --cap-drop ALL --security-opt no-new-privileges --read-only --user 65532:65532 --entrypoint cloudflared $IMG tunnel --help 2>&1)
  R=$(D run --rm --network none --cap-drop ALL --security-opt no-new-privileges --read-only --user 65532:65532 --entrypoint cloudflared $IMG tunnel run --help 2>&1)
  for k in TUNNEL_TOKEN_FILE TUNNEL_TRANSPORT_PROTOCOL TUNNEL_EDGE_IP_VERSION TUNNEL_METRICS NO_AUTOUPDATE TUNNEL_POST_QUANTUM TUNNEL_API_BASE_URL; do
    echo "  $k: tunnel --help 里 $(printf '%s' "$H" | grep -c "$k") 处, tunnel run --help 里 $(printf '%s' "$R" | grep -c "$k") 处"
  done
  for f in -- '--no-autoupdate' '--token-file' '--protocol' '--edge-ip-version' '--metrics' '--post-quantum'; do [ "$f" = -- ] && continue; echo "  $f: tunnel --help 里 $(printf '%s' "$H" | grep -c -e "$f") 处, tunnel run --help 里 $(printf '%s' "$R" | grep -c -e "$f") 处"; done
  echo "  help 行数: tunnel $(printf '%s\n' "$H" | wc -l), tunnel run $(printf '%s\n' "$R" | wc -l)"
done
echo "== 出站握手 (公开网络里的一次性容器) =="
D run --rm -i --cap-drop ALL --security-opt no-new-privileges --network sdtm-rag-public --entrypoint python $APP - <<'PY'
import socket, ssl
def probe(host, port, sni, minv):
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        ctx.minimum_version = minv
        with socket.create_connection((host, port), timeout=8) as s:
            src = s.getsockname()[0]
            with ctx.wrap_socket(s, server_hostname=sni) as t:
                return f"握手成功 {t.version()} cipher={t.cipher()[0]} 源地址={src}"
    except Exception as e:
        return f"失败 {type(e).__name__}: {str(e)[:120]}"
print("接入点 region1.v2.argotunnel.com:7844 (SNI h2.cftunnel.com) 只许 TLS 1.3:", probe("region1.v2.argotunnel.com", 7844, "h2.cftunnel.com", ssl.TLSVersion.TLSv1_3))
print("接入点 region2.v2.argotunnel.com:7844 (SNI h2.cftunnel.com) 只许 TLS 1.3:", probe("region2.v2.argotunnel.com", 7844, "h2.cftunnel.com", ssl.TLSVersion.TLSv1_3))
print("api.cftunnel.com:443 只许 TLS 1.3:", probe("api.cftunnel.com", 443, "api.cftunnel.com", ssl.TLSVersion.TLSv1_3))
import socket as so
try: print("DNS api.cftunnel.com 解析出地址数:", len({a[4][0] for a in so.getaddrinfo("api.cftunnel.com", 443, so.AF_INET)}))
except Exception as e: print("DNS 失败", type(e).__name__)
PY
echo "连接器未受影响: $(D inspect sdtm-rag-public-cloudflared --format '{{.Config.Image}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' | sed 's/@sha256:.*\( running\)/\1/') | 公开网络成员数 $(D network inspect sdtm-rag-public --format '{{len .Containers}}') | 残留一次性容器 $(D ps -a --filter status=exited --filter status=created -q | wc -l)"
