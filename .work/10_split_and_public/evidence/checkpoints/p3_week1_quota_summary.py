# 只读汇总公开站 quota.sqlite。只输出计数与金额; 不输出任何 key 原值 (key 里是 IP / 访客标识)。
# 用法: docker exec -i sdtm-rag-public-api python -I - < quota_summary.py
import datetime, json, sqlite3, sys
try:
    db = sqlite3.connect("file:/app/data/quota.sqlite?mode=ro", uri=True, timeout=5)
    db.execute("PRAGMA query_only=ON")
    out = {"now_utc": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out["tables"] = sorted(r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'"))
    out["range"] = {t: db.execute(f"SELECT COUNT(*), MIN(day), MAX(day) FROM {t}").fetchone()
                    for t in ("counters", "spend", "reservations")}
    CLS = ("CASE WHEN key LIKE 'w:ip:%' THEN 'w:ip' WHEN key LIKE 'w:v:%' THEN 'w:v' "
           "WHEN key LIKE 'ip:%' THEN 'ip' WHEN key LIKE 'v:%' THEN 'v' WHEN key LIKE 'bs:%' THEN 'bs' "
           "WHEN key LIKE 'bk:%' THEN 'bk' WHEN key LIKE 'fb:%' THEN 'fb' ELSE 'other' END")
    out["counters_by_day"] = [list(r) for r in db.execute(
        f"SELECT day, {CLS} AS c, COUNT(*), SUM(n), MAX(n), SUM(n>0) FROM counters GROUP BY day, c ORDER BY day, c")]
    out["free_keys_at_limit"] = [list(r) for r in db.execute(
        "SELECT day, SUM(key LIKE 'v:%' AND n>=10), SUM(key LIKE 'ip:%' AND n>=50), "
        "SUM(key LIKE 'ip:%' AND n>=10) FROM counters GROUP BY day ORDER BY day")]
    out["distinct_keys_all_days"] = [list(r) for r in db.execute(
        f"SELECT {CLS} AS c, COUNT(DISTINCT key) FROM counters WHERE n>0 GROUP BY c ORDER BY c")]
    out["spend"] = [list(r) for r in db.execute("SELECT day, pool, ROUND(usd, 6) FROM spend ORDER BY day, pool")]
    out["reservations"] = [list(r) for r in db.execute(
        "SELECT day, pool, status, COUNT(*), ROUND(SUM(usd), 6), ROUND(MAX(usd), 6), "
        "SUM(usd >= 0.001) FROM reservations GROUP BY day, pool, status ORDER BY day, pool, status")]
    # 预留行按「创建时刻相隔不到 120 秒」聚成簇 (同池): 粗估请求数, 不含任何标识
    clusters = {}
    for pool, in db.execute("SELECT DISTINCT pool FROM reservations"):
        last = None
        for day, created in db.execute(
                "SELECT day, created FROM reservations WHERE pool=? ORDER BY created", (pool,)):
            if last is None or created - last > 120:
                clusters[(day, pool)] = clusters.get((day, pool), 0) + 1
            last = created
    out["reservation_clusters_120s"] = sorted([d, p, n] for (d, p), n in clusters.items())
    out["last_reservation_utc"] = [
        datetime.datetime.fromtimestamp(r[0], datetime.UTC).strftime("%Y-%m-%dT%H:%MZ") if r[0] else None
        for r in db.execute("SELECT MAX(created) FROM reservations")]
    out["first_reservation_utc"] = [
        datetime.datetime.fromtimestamp(r[0], datetime.UTC).strftime("%Y-%m-%dT%H:%MZ") if r[0] else None
        for r in db.execute("SELECT MIN(created) FROM reservations")]
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
except Exception as e:   # 只报类型, 不带内容
    print("ERROR", type(e).__name__)
    sys.exit(2)
