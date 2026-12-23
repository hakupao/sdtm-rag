"""从 poll.sh 的日志算两个站各自的中断时长。用法: python3 outage.py <日志>  (下限 = 第一个非 200 → 最后一个非 200; 上限 = 最后一个 200 → 恢复 200)"""
import re, sys
from datetime import datetime
rows = []
for l in open(sys.argv[1]):
    m = re.match(r"(\d\d:\d\d:\d\d\.\d{3}) pub\[(.*?)\] pubhealth=(\d+) prv=(\d+) cf\[(.*?)\]", l)
    if m: rows.append((datetime.strptime(m[1], "%H:%M:%S.%f"), m[2], m[3], m[4], m[5]))
assert len(rows) > 30, len(rows)
print("样本", len(rows), rows[0][0].time(), "→", rows[-1][0].time(), "| 连接器状态出现过的值:", sorted({r[4] for r in rows}))
print("公开容器依次出现的状态:", [r[1] for i, r in enumerate(rows) if i == 0 or r[1] != rows[i - 1][1]])
for name, k in (("私有站", 3), ("公开站", 2)):
    i = 0; n = 0
    while i < len(rows):
        if rows[i][k] == "200": i += 1; continue
        j = i
        while j + 1 < len(rows) and rows[j + 1][k] != "200": j += 1
        lo = (rows[j][0] - rows[i][0]).total_seconds(); n += 1
        hi = (rows[j + 1][0] - rows[i - 1][0]).total_seconds() if i and j + 1 < len(rows) else None
        print(f"{name} 中断 {n}: 第一个非 200 {rows[i][0].time()} 最后一个非 200 {rows[j][0].time()} → {lo:.1f} – {hi if hi is None else round(hi, 1)} 秒"); i = j + 1
    if not n: print(name, "没有中断")
