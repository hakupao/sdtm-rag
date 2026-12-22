# Gitea 接口小工具: 凭据取自 git credential (不打印)。主机取自 origin 的 fetch 地址, 不写进仓库。
# 用法: sh gitea.sh <METHOD> <"/api/v1" 之后的路径> [JSON 正文]   → 打印响应正文, 末行 "HTTP <状态码>"
H=$(git remote get-url origin | sed -E 's#https://([^/]+)/.*#\1#')
C=$(printf 'protocol=https\nhost=%s\n\n' "$H" | git credential fill 2>/dev/null)
U=$(printf '%s\n' "$C" | sed -n 's/^username=//p'); P=$(printf '%s\n' "$C" | sed -n 's/^password=//p')
M=$1; X=$2; B=${3:-}
if [ -n "$B" ]; then curl -s -u "$U:$P" -H 'Content-Type: application/json' -X "$M" "https://$H/api/v1$X" -d "$B" -w '\nHTTP %{http_code}\n'
else curl -s -u "$U:$P" -X "$M" "https://$H/api/v1$X" -w '\nHTTP %{http_code}\n'; fi
