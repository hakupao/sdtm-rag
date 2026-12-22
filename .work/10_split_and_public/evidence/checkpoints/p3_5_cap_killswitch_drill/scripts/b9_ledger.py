# 只读: 公开站额度库里今天 (UTC) 的汇总。只输出计数与金额, 不输出任何键的原值。
# 用法: docker exec -i sdtm-rag-public-api python -I - < b9_ledger.py
import datetime, json, sqlite3, sys
try:
    db = sqlite3.connect("file:/app/data/quota.sqlite?mode=ro", uri=True, timeout=5)
    db.execute("PRAGMA query_only=ON")
    today = datetime.datetime.now(datetime.UTC).date().isoformat()
    out = {"now_utc": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "day": today}
    out["counters_today [类别, 键数, 合计, 最大]"] = [list(r) for r in db.execute(
        "SELECT CASE WHEN key LIKE 'ip:%' THEN 'ip' WHEN key LIKE 'v:%' THEN 'v' ELSE 'other' END c, COUNT(*), SUM(n), MAX(n) "
        "FROM counters WHERE day=? GROUP BY c ORDER BY c", (today,))]
    out["spend_today [池, 美元]"] = [list(r) for r in db.execute("SELECT pool, ROUND(usd, 6) FROM spend WHERE day=? ORDER BY pool", (today,))]
    out["reservations_today [池, 状态, 条数, 预留合计, 最大一笔]"] = [list(r) for r in db.execute(
        "SELECT pool, status, COUNT(*), ROUND(SUM(usd), 6), ROUND(MAX(usd), 6) FROM reservations WHERE day=? GROUP BY pool, status ORDER BY pool, status", (today,))]
    out["reservations_today_times_utc [最早, 最晚]"] = [
        datetime.datetime.fromtimestamp(x, datetime.UTC).strftime("%H:%M:%SZ") if x else None
        for x in db.execute("SELECT MIN(created), MAX(created) FROM reservations WHERE day=?", (today,)).fetchone()]
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
except Exception as e:
    print("ERROR", type(e).__name__); sys.exit(2)
