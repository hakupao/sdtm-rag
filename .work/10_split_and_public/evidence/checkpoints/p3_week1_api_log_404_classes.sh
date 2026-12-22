# 只读: 经连接器来的 404 按「路径前缀类别 × 扩展名类别」计数 (两者都只取白名单里的词, 其余记为「其他」; 不输出路径)
set -u
PY=$(cat <<'PYEOF'
import collections, re, sys
ANSI = re.compile(r"\x1b\[[0-9;]*m")
ACC = re.compile(r'^INFO:\s+10\.201\.8\.2:\d+ - "GET (\S+) HTTP/[\d.]+" 404')
EXT = {"js", "css", "map", "html", "php", "env", "json", "xml", "txt", "ico", "png", "svg", "jpg", "woff2", "yml", "yaml", "git", "sql", "zip", "bak", "asp", "aspx", "jsp", "cgi", "mjs"}
PRE = ["/static/js/", "/static/vendor/", "/static/css/", "/static/", "/api/", "/.well-known/", "/wp-", "/.git", "/.env", "/admin", "/login"]
c = collections.Counter()
for raw in sys.stdin.buffer:
    line = ANSI.sub("", raw.decode("utf-8", "replace")).partition(" ")[2]
    m = ACC.match(line)
    if not m: continue
    p = m[1].split("?", 1)[0]
    pre = next((x for x in PRE if p.startswith(x)), "(其他前缀)")
    e = p.rsplit("/", 1)[-1].rsplit(".", 1)
    ext = e[1].lower() if len(e) == 2 and e[1].lower() in EXT else ("(无扩展名)" if len(e) == 1 else "(其他扩展名)")
    c[(pre, ext)] += 1
for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:30]:
    print(v, k[0], k[1])
PYEOF
)
docker logs --timestamps sdtm-rag-public-api 2>&1 | python3 -I -c "$PY" || echo summary_failed
