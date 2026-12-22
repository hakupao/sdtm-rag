# 连接器升级 (在 VM 内执行; 整段在虚拟机里跑完, 本机会话断了也不影响 —— 由调用方用 nohup 放后台, 输出写 /tmp/conn_up/run.log)。
# 前提: 调用方已把两份 compose 文件放到 /tmp/conn_up/new.yml (刚推送的提交里的那一份) 与 /tmp/conn_up/old.yml (升级前的那一份),
#       并通过第一行传入 NEW_SHA / OLD_SHA (两份文件各自的 sha256)、NEW_DIGEST / OLD_DIGEST (镜像摘要)。
# 做法照 p3_step6_connector.md: 配置经标准输入 `docker compose -f - up -d`, 只重建连接器这一个服务 (这个 compose 项目里只有它)。
# 自带回退 (协调方的指示: 不用等它; 条件照它的原话 —— 站点 3 分钟不可达, 或连接器反复重启):
#   成功 = 连接器 running、重启计数 0、从虚拟机经 Cloudflare 访问公开站健康检查连续 5 次 200。
#   回退 = 重建之后 180 秒内没有达成, 或者重启计数 >= 3 → 用 old.yml 重建回旧的版本和摘要, 再等 180 秒确认恢复。
#   注册上的连接数 (日志里的注册记录、metrics 的 ha_connections) 只打印, 不参与回退的判断 —— 那是 C2 的事 (有疑点但站点可达: 不回退, 停下报告)。
# 不读 token 文件, 不读任何 env 文件, 不碰两个站的容器、隔离规则、巡检。不打印原始日志行 (只数固定措辞)。
set -u
C=sdtm-rag-public-cloudflared
W=/tmp/conn_up
D() { sudo docker "$@"; }
now() { date -u +%H:%M:%S.%3N; }
ext() { curl -s -o /dev/null -w '%{http_code}' --max-time 4 "https://sdtm.bojiang.org/api/health?v=$RANDOM"; }
state() { D inspect $C --format '{{.State.Status}} r{{.RestartCount}} {{slice .Id 0 12}}' 2>/dev/null || echo "none"; }
regs() { D logs $C 2>&1 | grep -c 'Registered tunnel connection'; }
ha() { local pid=$(D inspect -f '{{.State.Pid}}' $C 2>/dev/null); [ -n "$pid" ] && [ "$pid" != 0 ] && sudo nsenter -t "$pid" -n curl -s -m 2 http://127.0.0.1:20241/metrics 2>/dev/null | awk '/^cloudflared_tunnel_ha_connections /{print $2}' | head -1; }
others() { echo "两个站: $(for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api; do D inspect $c --format '{{slice .Id 0 12}}|{{.State.StartedAt}}|r{{.RestartCount}}'; done | tr '\n' ' ')"; }
wait_up() {  # $1 = 最多等几秒; 成功返回 0
  local t0=$(date +%s) ok=0
  while [ $(( $(date +%s) - t0 )) -lt $1 ]; do
    local st="$(state)" n=$(regs) h=$(ha) e=$(ext)
    echo "  $(now) 连接器[$st] 注册记录 $n 条 ha_connections ${h:--} 外部健康检查 $e"
    case "$st" in *" r"[3-9]*|*" r"[1-9][0-9]*) echo "  重启计数 >= 3"; return 2;; esac
    case "$st" in "running r0 "*) if [ "$e" = 200 ]; then ok=$((ok+1)); [ $ok -ge 5 ] && return 0; else ok=0; fi;; *) ok=0;; esac
    sleep 2
  done
  return 1
}
cd "$HOME"
echo "[开始] $(date -u +%FT%TZ)"
[ "$(sha256sum $W/new.yml | cut -c1-64)" = "$NEW_SHA" ] || { echo "new.yml 的 sha256 与传入的不符, 什么都没做"; exit 3; }
[ "$(sha256sum $W/old.yml | cut -c1-64)" = "$OLD_SHA" ] || { echo "old.yml 的 sha256 与传入的不符, 什么都没做"; exit 3; }
echo "new.yml sha256=$NEW_SHA ($(wc -c < $W/new.yml) 字节) 镜像行: $(grep -c "@sha256:$NEW_DIGEST" $W/new.yml) 处含目标摘要"
echo "old.yml sha256=$OLD_SHA ($(wc -c < $W/old.yml) 字节) 镜像行: $(grep -c "@sha256:$OLD_DIGEST" $W/old.yml) 处含旧摘要"
[ "$(grep -c "@sha256:$NEW_DIGEST" $W/new.yml)" = 1 ] && [ "$(grep -c "@sha256:$OLD_DIGEST" $W/old.yml)" = 1 ] || { echo "镜像行不对, 什么都没做"; exit 3; }
for dg in $NEW_DIGEST $OLD_DIGEST; do D image inspect cloudflare/cloudflared@sha256:$dg >/dev/null 2>&1 || { echo "本地没有镜像 $dg, 什么都没做"; exit 3; }; done
echo "渲染检查: config 行数 $(D compose -f - config < $W/new.yml | wc -l), eyJ $(D compose -f - config < $W/new.yml | grep -c eyJ) 处, 镜像 $(D compose -f - config < $W/new.yml | grep -c "cloudflared:2026.12.2@sha256:$NEW_DIGEST") 处"
echo "升级前: 连接器[$(state)] 镜像 $(D inspect $C --format '{{.Config.Image}}') 启动 $(D inspect $C --format '{{.State.StartedAt}}') 注册记录累计 $(regs) ha_connections $(ha) 外部健康检查 $(ext)"
others
[ "${DRY:-0}" = 1 ] && { echo "DRY=1: 只做到这里, 没有重建"; exit 0; }
echo "[重建] $(now) docker compose -f - up -d < new.yml"
D compose -f - up -d < $W/new.yml 2>&1 | sed 's/^/  compose: /'; rcc=${PIPESTATUS[0]}
echo "[重建返回] $(now) rc=$rcc"
wait_up 180; rc=$?
if [ $rc = 0 ]; then
  echo "[升级成功] $(now) 连接器[$(state)] 镜像 $(D inspect $C --format '{{.Config.Image}}') 启动 $(D inspect $C --format '{{.State.StartedAt}}')"
  RESULT=upgraded
else
  echo "[升级没有在 180 秒内成立 (rc=$rc) → 回退到旧的版本和摘要] $(now)"
  echo "  回退前的日志汇总 (只数措辞): 行数 $(D logs $C 2>&1 | wc -l) ERR $(D logs $C 2>&1 | grep -c ' ERR ') WRN $(D logs $C 2>&1 | grep -c ' WRN ') tls $(D logs $C 2>&1 | grep -ci 'tls') bootstrap $(D logs $C 2>&1 | grep -ci 'bootstrap') token $(D logs $C 2>&1 | grep -ci 'token') protocol版本 $(D logs $C 2>&1 | grep -ci 'protocol version')"
  D compose -f - up -d < $W/old.yml 2>&1 | sed 's/^/  compose: /'
  echo "[回退重建返回] $(now)"
  wait_up 180; rc2=$?
  [ $rc2 = 0 ] && { echo "[已回退并恢复] $(now) 连接器[$(state)] 镜像 $(D inspect $C --format '{{.Config.Image}}')"; RESULT=rolled_back; } || { echo "[回退之后仍没有恢复 rc=$rc2] $(now) 连接器[$(state)]"; RESULT=rollback_failed; }
fi
others
echo "日志汇总: 行数 $(D logs $C 2>&1 | wc -l) | ha_connections $(ha) | Registered $(regs) | protocol=http2 $(D logs $C 2>&1 | grep -c 'protocol=http2') | Initial protocol http2 $(D logs $C 2>&1 | grep -c 'Initial protocol http2') | ERR $(D logs $C 2>&1 | grep -c ' ERR ') | WRN $(D logs $C 2>&1 | grep -c ' WRN ') | outdated $(D logs $C 2>&1 | grep -c 'outdated') | eyJ $(D logs $C 2>&1 | grep -c eyJ)"
echo "RESULT=$RESULT $(date -u +%FT%TZ)"
