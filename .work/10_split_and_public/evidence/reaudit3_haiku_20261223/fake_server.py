"""本机假服务: 发 webchat/ 的真页面 + 假的 /api/info、/api/ask_stream, 只用来试 ask_public.py。不调模型, 不连外网。
题面含 [500] → 非 200; [cut] → 流发一半就关; [err] → 流里 error 事件; [slow] → 每段停 0.4 秒; 其余正常答完。
/api/* 没带访客 cookie 就发一个新的 (同 server/auth.py VisitorMiddleware 的行为), 每次提问记一行: 访客号、历史条数。
用法 (仓根): .venv/bin/python <本文件> <端口>"""
import json, secrets, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path("webchat").resolve(); TYPES = {".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".html": "text/html; charset=utf-8"}
INFO = {"tier": "public", "default_model": "claude-haiku-5-5", "web_search": False, "federation": False, "providers": [],
        "selectable_models": [{"id": "haiku-5-5", "label": "Claude Haiku 5.5", "verified": False}],
        "quota": {"free_remaining": 10, "free_per_day": 10, "reset_at": "2026-12-24T00:00:00Z", "byok": False}}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def visitor(self):
        c = self.headers.get("Cookie") or ""
        return (c.split("v=")[1].split(";")[0], False) if "v=" in c else (secrets.token_hex(4), True)

    def head(self, status, ctype, vid=None):
        self.send_response(status); self.send_header("Content-Type", ctype)
        if vid: self.send_header("Set-Cookie", f"v={vid}; Path=/; HttpOnly")
        self.send_header("Connection", "close"); self.end_headers()

    def local(self):        # 只认本机名, 挡住别的网页借 DNS 重绑定来访问
        return (self.headers.get("Host") or "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self.local(): return self.head(403, "text/plain")
        path = self.path.split("?")[0]
        if path == "/api/info":
            v, new = self.visitor(); self.head(200, "application/json", v if new else None)
            return self.wfile.write(json.dumps(INFO).encode())
        if path != "/" and not path.startswith("/static/"): return self.head(404, "text/plain")
        f = (WEB / ("index.html" if path == "/" else path.removeprefix("/static/").lstrip("/"))).resolve()
        if not (f.is_relative_to(WEB) and f.is_file()): return self.head(404, "text/plain")     # 只发 webchat/ 里的文件
        self.head(200, TYPES.get(f.suffix, "application/octet-stream")); self.wfile.write(f.read_bytes())

    def do_POST(self):
        if not self.local(): return self.head(403, "text/plain")
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); q = body["question"]
        v, new = self.visitor()
        print(f"提问 访客={v} 新={new} 历史={len(body['history'])} 题面={q}", flush=True)
        if "[500]" in q:
            self.head(500, "application/json"); return self.wfile.write(b'{"detail": "boom"}')
        self.head(200, "text/event-stream; charset=utf-8")

        def ev(e, d): self.wfile.write(f"event: {e}\ndata: {json.dumps(d, ensure_ascii=False)}\n\n".encode()); self.wfile.flush()
        ev("sources", {"sources": [{"chunk_id": "a.md#0", "source": "a.md", "section": "s", "text": "t", "score": 1}], "routed_corpus": None, "dossier": None})
        for i in range(8):
            if "[cut]" in q and i == 4: return
            if "[err]" in q and i == 4: return ev("error", {"code": "stream_failed", "message": "LLM stream failed"})
            time.sleep(0.4 if "[slow]" in q else 0.05); ev("token", {"text": f"第 {i} 段 **粗体**\n"})
        ev("done", {"model_used": "claude-haiku-5-5", "models_used": ["claude-haiku-5-5"], "model_id": "haiku-5-5", "verified": False, "fell_back": False, "truncated": False,
                    "quota": {**INFO["quota"], "free_remaining": 9}})


ThreadingHTTPServer.request_queue_size = 128     # 默认 5: 页面一次要二十来个文件, 会有连接被重置
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
