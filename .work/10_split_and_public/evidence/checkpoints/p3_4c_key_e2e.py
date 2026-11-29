"""假 key 走本机公开档实例的真实链路 (会真的出站到服务商, 拿到 401), 然后在响应、日志、数据目录里找这把 key。"""
import json, subprocess, sys, urllib.request, urllib.error
base, data_root, log = sys.argv[1], sys.argv[2], sys.argv[3]
KEYS = {
  "anthropic": ("claude-haiku-5-5", "sk-ant-" + "probe3c4A" * 5 + "1"),
  "qwen": ("qwen3-max", "probe3c4" + "ShapelessKeyNoPrefix" + "77"),     # 没有任何已知形状: 只能靠精确匹配脱敏
  "gemini": ("gemini-3.5-flash", "AIza" + "Probe3c4" * 4 + "xyz"),
  "deepseek": ("deepseek-v4-pro", "sk-" + "probe3c4d" * 4 + "9"),
}
found = []
for prov, (model, key) in KEYS.items():
    req = urllib.request.Request(base + "/api/ask_stream", method="POST",
        data=json.dumps({"question": "What is AETERM?", "history": [], "corpus": "auto", "web": False,
                         "dossier": "auto", "provider": prov, "model": model}).encode(),
        headers={"Content-Type": "application/json", "X-LLM-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            status, body, hdrs = r.status, r.read().decode(), str(r.headers)
    except urllib.error.HTTPError as e:
        status, body, hdrs = e.code, e.read().decode(), str(e.headers)
    last = [l for l in body.split("\n") if l.startswith(("event:", "data:"))][-2:]
    print(f"{prov}: HTTP {status}; 响应末尾: {' | '.join(x[:150] for x in last) if last else body[:200]}")
    print(f"   响应体含 key: {key in body}; 响应头含 key: {key in hdrs}")
    for where, cmd in (("日志", ["grep", "-c", "-F", key, log]), ("数据目录", ["grep", "-r", "-l", "-a", "-F", key, data_root])):
        out = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        hit = out not in ("", "0")
        print(f"   {where}含 key: {hit}" + (f" ({out[:200]})" if hit else ""))
        if hit: found.append((prov, where))
    # 把 key 截成前 12 位再搜一次: 防「打了一半码」的形态漏进去
    out = subprocess.run(["grep", "-c", "-F", key[:14], log], capture_output=True, text=True).stdout.strip()
    print(f"   日志含 key 的前 14 位: {out != '0'}")
print("\n结论:", "发现 key 被写出 -> " + str(found) if found else "四家都没有在响应、日志、数据目录里出现 key")
