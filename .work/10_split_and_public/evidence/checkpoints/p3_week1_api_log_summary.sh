# 只读: 公开容器日志 → 只输出封闭词表上的计数 (UTC 日 / 来源类别 / 方法 / 白名单路径 / 状态码 / 事件名 / 异常类名)。
# 原始日志行不出虚拟机: docker logs 的两路输出在虚拟机里合并后直接进管道。
set -u
PY=$(cat <<'PYEOF'
import collections, json, re, sys
ANSI = re.compile(r"\x1b\[[0-9;]*m")
ACC = re.compile(r'^INFO:\s+(\S+?):\d+ - "([A-Z]+) (\S+) HTTP/[\d.]+" (\d{3})')
EVT = re.compile(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d \[(\w+)\s*\] (\w+)")
PATHS = {"/", "/api/health", "/api/info", "/api/ask_stream", "/api/ask", "/api/flag", "/login",
         "/openapi.json", "/docs", "/favicon.ico", "/robots.txt", "/api/ask_compare", "/api/validate"}
EVENTS = {"ask_stream", "ask", "flag", "stream_refused", "stream_failed", "model_fell_back",
          "retrieve_failed", "stream_retrieve_failed", "llm_failed", "flag_write_failed",
          "quota_settings", "s1_vi_section_map", "shutdown", "byok_upstream_error",
          "continue_round_refused", "continue_round_failed", "continue_budget_exhausted",
          "structured_answer_resolve_failed", "structured_count_violation_stream",
          "stream_options_unsupported_retry_without", "web_search_failed", "web_search_quota_exceeded",
          "byok_client_key_not_cleared", "byok_client_cache_purged", "index_stale", "spec_loader",
          "graph_engine", "startup", "ready"}
CODE = re.compile(r"\bcode=([a-z_]{3,40})\b")
STATUS = re.compile(r"\bstatus=(\d{3})\b")
EXC = re.compile(r"^(?:[A-Za-z_][\w.]*\.)?([A-Z]\w*(?:Error|Exception|Timeout|Refusal))\b")
def peer(a):
    return {"127.0.0.1": "容器内(健康检查)", "10.201.8.2": "连接器(访客)", "10.201.8.1": "虚拟机本机(运维)"}.get(a, "其他")
def pcls(p):
    p = p.split("?", 1)[0]
    if p in PATHS: return p
    if p.startswith("/static/"): return "/static/*"
    if p.startswith("/api/"): return "/api/(其他)"
    return "(其他)"
acc = collections.Counter(); evt = collections.Counter(); codes = collections.Counter()
exc = collections.Counter(); misc = collections.Counter(); n = 0
for raw in sys.stdin.buffer:
    n += 1
    line = raw.decode("utf-8", "replace").rstrip("\n")
    ts, _, rest = line.partition(" ")
    day = ts[:10] if re.match(r"^\d{4}-\d\d-\d\dT", ts) else "?"
    rest = ANSI.sub("", rest)
    m = ACC.match(rest)
    if m:
        acc[(day, peer(m[1]), m[2] if m[2] in ("GET", "POST", "HEAD", "OPTIONS") else "其他方法", pcls(m[3]), m[4])] += 1
        continue
    m = EVT.match(rest)
    if m:
        name = m[2] if m[2] in EVENTS else "(其他事件)"
        evt[(day, m[1], name)] += 1
        if name in ("stream_refused", "continue_round_refused"):
            c = CODE.search(rest); s = STATUS.search(rest)
            codes[(day, name, c[1] if c else "?", s[1] if s else "?")] += 1
        continue
    if rest.startswith("Traceback"): misc[(day, "Traceback")] += 1
    elif rest.startswith(("INFO:", "WARNING:", "ERROR:")): misc[(day, "uvicorn:" + rest.split(":", 1)[0])] += 1
    else:
        m = EXC.match(rest.strip())
        if m: exc[(day, m[1])] += 1
        else: misc[(day, "(其他行)")] += 1
json.dump({"lines": n,
           "access": sorted([*k, v] for k, v in acc.items()),
           "events": sorted([*k, v] for k, v in evt.items()),
           "refusal_codes": sorted([*k, v] for k, v in codes.items()),
           "exception_classes": sorted([*k, v] for k, v in exc.items()),
           "misc": sorted([*k, v] for k, v in misc.items())}, sys.stdout, ensure_ascii=False)
PYEOF
)
docker logs --timestamps sdtm-rag-public-api 2>&1 | python3 -I -c "$PY" || echo '{"error":"summary_failed"}'
