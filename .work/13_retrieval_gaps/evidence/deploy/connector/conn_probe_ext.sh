# 从外面 (本机, 经 Cloudflare) 每秒探一次公开站的健康检查, 量连接器重建时打不开的时长。
# 用法: OTHER_HOST=<经同一条隧道的另一个主机名, 不写进仓库> sh conn_probe_ext.sh <秒数> > probe_ext.log
# 每行: 发出请求的 UTC 时刻 | 主站 /api/health 的状态码与耗时 | 另一个主机名 /api/health 的状态码 (输出里只写 other, 不写主机名)。
# 每秒发一轮 (不等上一轮回来; 行按完成先后写出, 分析时按时刻排序)。状态码 000 = 没连上 / 超时 (每次最多等 5 秒)。/api/health 不计入应用的限流。
end=$(( $(date +%s) + $1 ))
T=$(mktemp -d)
while [ $(date +%s) -lt $end ]; do
  (
    t=$(python3 -c "import datetime; print(datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M:%S.%f')[:-3])")
    f=$T/$$.$RANDOM.$RANDOM
    if [ -n "${OTHER_HOST:-}" ]; then curl -s -o /dev/null -w '%{http_code}' --max-time 5 "https://$OTHER_HOST/api/health?p=$RANDOM" > $f & fi
    a=$(curl -s -o /dev/null -w '%{http_code} %{time_total}' --max-time 5 "https://sdtm.bojiang.org/api/health?p=$RANDOM")
    wait
    echo "$t main=$a other=$(cat $f 2>/dev/null || echo -)"; rm -f $f
  ) &
  sleep 1
done
wait; rm -rf $T
