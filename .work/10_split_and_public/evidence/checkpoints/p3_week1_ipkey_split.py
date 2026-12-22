# 只读: 免费题按 IP 键的分布, 键用代号 (K1, K2…) 表示, 不输出地址;
# 另判每个代号是否等于「跑这份统计的开发机所在网络的出口地址」(只输出 是/否)。
# 用法: 把 __V4__ / __V6__ 换成出口地址 (取不到就留空) 后, docker exec -i sdtm-rag-public-api python -I - < 本文件
import ipaddress, json, sqlite3, sys
MINE = [x for x in ("__V4__", "__V6__") if x and not x.startswith("__")]
def key_of(ip):
    a = ipaddress.ip_address(ip)
    if a.version == 6 and a.ipv4_mapped is not None: return str(a.ipv4_mapped)
    if a.version == 6: return str(ipaddress.ip_network(f"{a}/64", strict=False))
    return str(a)
try:
    mine = {"ip:" + key_of(x) for x in MINE}
    db = sqlite3.connect("file:/app/data/quota.sqlite?mode=ro", uri=True, timeout=5)
    db.execute("PRAGMA query_only=ON")
    label = {}
    rows = []
    for day, key, n in db.execute("SELECT day, key, n FROM counters WHERE key LIKE 'ip:%' ORDER BY day, n DESC"):
        label.setdefault(key, f"K{len(label) + 1}")
        rows.append([day, label[key], n])
    vis = [list(r) for r in db.execute(
        "SELECT day, COUNT(*), SUM(n), MAX(n) FROM counters WHERE key LIKE 'v:%' GROUP BY day ORDER BY day")]
    json.dump({"own_egress_addrs_given": len(MINE), "by_day_ipkey": rows,
               "label_is_own_egress": {lab: (k in mine) for k, lab in label.items()},
               "label_is_v6": {lab: (":" in k[3:]) for k, lab in label.items()},
               "visitors_by_day [day, cookies, sum, max]": vis}, sys.stdout, ensure_ascii=False)
except Exception as e:
    print("ERROR", type(e).__name__); sys.exit(2)
