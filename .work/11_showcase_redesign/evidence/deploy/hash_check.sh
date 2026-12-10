# 线上文件与提交逐个比对: sha256(线上 GET) vs sha256(git show <提交>:webchat/<文件>); 首页 / 对应 index.html。另计 itms.work 出现次数。
# 用法: sh hash_check.sh <提交> <站点根 URL>...   (每次请求带不同查询串, 避开中间缓存)
C=$1; shift
for B in "$@"; do
  same=0; diff=0; itms=0; n=0
  for f in $(git ls-tree -r --name-only $C webchat | grep -v '^webchat/tests/' | sed 's#^webchat/##'); do
    case $f in index.html) u="$B/";; *) u="$B/static/$f";; esac
    got=$(curl -s --max-time 20 "$u?v=$(date +%s%N)" | tee /tmp/hc_body | shasum -a 256 | cut -c1-64)
    want=$(git show $C:webchat/$f | shasum -a 256 | cut -c1-64)
    n=$((n+1)); [ "$got" = "$want" ] && same=$((same+1)) || { diff=$((diff+1)); echo "  不同: $f"; }
    k=$(grep -c "itms\.work" /tmp/hc_body); itms=$((itms+k))
  done
  echo "$B: 文件 $n, 相同 $same, 不同 $diff, itms.work 出现 $itms 次; 首页 HTTP $(curl -s -o /dev/null -w '%{http_code}' "$B/")"
done
rm -f /tmp/hc_body
