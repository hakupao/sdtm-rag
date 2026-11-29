"""接缝探针 (p3_ui_byok_merge_seam_probe.py) 自己的变异: 每条先记 sha → 原文恰好出现一次才替换 → 读回确认 → 跑探针 →
用保存的原始字节还原 → 再比 sha。记退出码和第一条失败信息。

⚠ 它改的是**当前目录**下的 server/*.py: 只在副本里跑 (深度 1 的克隆 + 副本自己的 venv), 不要在主仓里跑。
用法 (副本根目录):  .venv/bin/python <本文件> <探针脚本的路径>
"""
import hashlib, subprocess, sys, os
probe = sys.argv[1]
MUTS = [
 ("P1 不装最外层中间件", "server/auth.py", "    app.add_middleware(providers.ForgetKeyMiddleware)\n", "    pass\n"),
 ("P2 带 key 头的请求不排清扫", "server/providers.py", "                    headers[:] = [h for h in headers if h[0] != self._HEADER]\n            _schedule_sweep()\n", "                    headers[:] = [h for h in headers if h[0] != self._HEADER]\n"),
 ("P3 不带 key 头的请求也排清扫", "server/providers.py", "            return await self.app(scope, receive, send)\n        _stop_litellm_keeping_call_locals()\n", "            _schedule_sweep()\n            return await self.app(scope, receive, send)\n        _stop_litellm_keeping_call_locals()\n"),
 ("P4 带 key 头的请求在进应用前就把头拿掉 (公开档 /api/info 的 quota.byok 会变)", "server/providers.py", "        servers_list = scope.get(\"headers\")\n        try:\n", "        servers_list = scope.get(\"headers\")\n        scope[\"headers\"] = [h for h in servers_list if h[0] != self._HEADER]\n        try:\n"),
 ("P5 带 key 头的请求直接回 404", "server/providers.py", "        _stop_litellm_keeping_call_locals()\n        # The list we are handed IS", "        _stop_litellm_keeping_call_locals()\n        if scope[\"path\"].startswith(\"/static\"):\n            from starlette.responses import PlainTextResponse\n            return await PlainTextResponse(\"no\", 404)(scope, receive, send)\n        # The list we are handed IS"),
]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run():
    r = subprocess.run([sys.executable, probe], capture_output=True, text=True)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and "quota_settings" not in l and "eprecat" not in l and "from starlette" not in l]
    last = [l for l in lines if "AssertionError" in l or l.startswith("PASS") or "探针失败" in l or "Error" in l]
    return r.returncode, (last[0] if last else lines[-1])[:230]
print("基线:", run())
ok = 0
for name, path, old, new in MUTS:
    orig = open(path, "rb").read(); h0 = sha(path)
    src = orig.decode()
    assert src.count(old) == 1, (name, src.count(old))
    try:
        open(path, "w", encoding="utf-8").write(src.replace(old, new))
        assert new in open(path, encoding="utf-8").read() and sha(path) != h0
        rc, msg = run()
    finally:
        open(path, "wb").write(orig)
    assert sha(path) == h0
    ok += rc != 0
    print(f"{name}: 退出码 {rc} | {msg}")
print("还原后:", run()); print(f"{ok} / {len(MUTS)} 被打红")
