"""本机假上游 (只听 127.0.0.1), 给「自带 key 请求结束后进程里还留不留 key」的测试 / 探针用。

单独一个进程跑: 假上游自己会短暂拿着请求头, 放在被扫描的进程里会把扫描结果弄脏。只用标准库。
启动后在标准输出打印一行端口号。

地址形状: http://127.0.0.1:<端口>/<结局>/<服务商自己的路径...>
  结局: ok        正常回答 (流式 / 非流式按请求定)
        e401      401
        e500      500
        slow      先睡 SLOW_S 秒再正常回答 (调用方用更短的超时 => 超时)
        cut       流式: 发出第一段后不发结束块直接断开; 非流式: 声明的长度比实际发的长, 然后断开
        stall     流式: 发出第一段后一直不再发 (调用方取消 / 关流)
        trunc     正常回答, 但结束原因是「到输出上限」(服务端会接着发续写轮)
        e401echo / e500echo   401 / 500, 并且把收到的凭据原样写在报错信息里 (有的服务商会这样回显)
        hang      先睡 STALL_S 秒才回应 (调用方的超时比它短 => 每次尝试都超时)
        seq       按 POST /_script 给的结局列表, 每个请求取下一个; 取完了按 ok
  形状按路径认: .../chat/completions (OpenAI 兼容), .../v1/messages (Anthropic),
               ...:generateContent / :streamGenerateContent (Gemini)

POST /_script  请求体是结局列表 (JSON), 给 seq 用。
GET /_stats  -> 每个收到的请求一条记录: 结局、路径 (不含 query 的值)、凭据出现在哪 (头名 / query:key)、
               凭据的 sha256 (不记凭据本身)。POST /_reset 清空。
"""
from __future__ import annotations

import contextlib
import hashlib
import http.server
import json
import sys
import threading
import time
import urllib.parse

SLOW_S = 6.0
STALL_S = 30.0
RECORDS: list[dict] = []
SCRIPT: list[str] = []
LOCK = threading.Lock()

_OPENAI_CHUNK = {"id": "c1", "object": "chat.completion.chunk", "created": 1, "model": "stub",
                 "choices": [{"index": 0, "delta": {"role": "assistant", "content": "hello "},
                              "finish_reason": None}]}
_OPENAI_LAST = {"id": "c1", "object": "chat.completion.chunk", "created": 1, "model": "stub",
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}}
_OPENAI_FULL = {"id": "c1", "object": "chat.completion", "created": 1, "model": "stub",
                "choices": [{"index": 0, "message": {"role": "assistant", "content": "hello world"},
                             "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}}
_ANTHROPIC_FULL = {"id": "msg_1", "type": "message", "role": "assistant", "model": "stub",
                   "content": [{"type": "text", "text": "hello world"}], "stop_reason": "end_turn",
                   "stop_sequence": None, "usage": {"input_tokens": 3, "output_tokens": 2}}
_GEMINI_FULL = {"candidates": [{"content": {"parts": [{"text": "hello world"}], "role": "model"},
                                "finishReason": "STOP", "index": 0}],
                "usageMetadata": {"promptTokenCount": 3, "candidatesTokenCount": 2,
                                  "totalTokenCount": 5}}


def _sse(obj, event: str | None = None) -> bytes:
    head = f"event: {event}\n" if event else ""
    return (head + "data: " + (obj if isinstance(obj, str) else json.dumps(obj)) + "\n\n").encode()


def _truncated(shape: str, full: dict, trunc: bool) -> dict:
    """结束原因换成「到输出上限」。"""
    if not trunc:
        return full
    if shape == "openai":
        return {**full, "choices": [{**full["choices"][0], "finish_reason": "length"}]}
    if shape == "anthropic":
        return {**full, "stop_reason": "max_tokens"}
    return {**full, "candidates": [{**full["candidates"][0], "finishReason": "MAX_TOKENS"}]}


def _stream_parts(shape: str, trunc: bool = False) -> list[bytes]:
    """[第一段, 其余...]"""
    if shape == "openai":
        last = {**_OPENAI_LAST, "choices": [{"index": 0, "delta": {},
                                             "finish_reason": "length" if trunc else "stop"}]}
        return [_sse(_OPENAI_CHUNK), _sse(_OPENAI_CHUNK), _sse(last), _sse("[DONE]")]
    if shape == "anthropic":
        return [
            _sse({"type": "message_start", "message": {**_ANTHROPIC_FULL, "content": [],
                                                       "stop_reason": None}}, "message_start")
            + _sse({"type": "content_block_start", "index": 0,
                    "content_block": {"type": "text", "text": ""}}, "content_block_start")
            + _sse({"type": "content_block_delta", "index": 0,
                    "delta": {"type": "text_delta", "text": "hello "}}, "content_block_delta"),
            _sse({"type": "content_block_delta", "index": 0,
                  "delta": {"type": "text_delta", "text": "world"}}, "content_block_delta"),
            _sse({"type": "content_block_stop", "index": 0}, "content_block_stop"),
            _sse({"type": "message_delta",
                  "delta": {"stop_reason": "max_tokens" if trunc else "end_turn",
                            "stop_sequence": None},
                  "usage": {"output_tokens": 2}}, "message_delta"),
            _sse({"type": "message_stop"}, "message_stop"),
        ]
    first = {"candidates": [{"content": {"parts": [{"text": "hello "}], "role": "model"}, "index": 0}]}
    return [_sse(first), _sse(_truncated(shape, _GEMINI_FULL, trunc))]


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):  # noqa: A002
        pass

    def _json(self, status: int, obj) -> None:
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        if self.path == "/_stats":
            with LOCK:
                self._json(200, list(RECORDS))
        else:
            self._json(404, {})

    def _chunk(self, data: bytes) -> None:
        self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
        self.wfile.flush()

    def do_POST(self):  # noqa: N802
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        if self.path == "/_reset":
            with LOCK:
                RECORDS.clear()
                SCRIPT.clear()
            self._json(200, {})
            return
        if self.path == "/_script":
            with LOCK:
                SCRIPT[:] = json.loads(raw)
            self._json(200, {})
            return
        url = urllib.parse.urlsplit(self.path)
        mode, _, rest = url.path.lstrip("/").partition("/")
        query = urllib.parse.parse_qs(url.query)
        creds = []
        raw_cred = ""
        for h in ("authorization", "x-api-key", "x-goog-api-key", "api-key"):
            v = self.headers.get(h)
            if v:
                v = v.split(" ", 1)[1] if v.lower().startswith("bearer ") else v
                raw_cred = raw_cred or v
                creds.append((h, hashlib.sha256(v.encode()).hexdigest()))
        for v in query.get("key", []):
            creds.append(("query:key", hashlib.sha256(v.encode()).hexdigest()))
        try:
            body = json.loads(raw or b"{}")
        except ValueError:
            body = {}
        if rest.endswith("/chat/completions"):
            shape, stream = "openai", bool(body.get("stream"))
        elif rest.endswith("/messages"):
            shape, stream = "anthropic", bool(body.get("stream"))
        else:
            shape, stream = "gemini", "streamGenerateContent" in rest
        with LOCK:
            if mode == "seq":
                mode = SCRIPT.pop(0) if SCRIPT else "ok"
            RECORDS.append({"mode": mode, "path": "/" + rest, "shape": shape, "stream": stream,
                            "query_keys": sorted(query), "creds": creds})
        if mode in ("e401echo", "e500echo"):
            status = 401 if mode == "e401echo" else 500
            self._json(status, {"error": {"message": f"Incorrect API key provided: {raw_cred}. Check it.",
                                          "type": "authentication_error" if status == 401 else "server_error",
                                          "code": status, "status": "UNAUTHENTICATED" if status == 401 else "INTERNAL"}})
            return
        if mode == "hang":
            time.sleep(STALL_S)
        if mode == "e401":
            self._json(401, {"error": {"message": "bad key", "type": "authentication_error",
                                       "code": 401, "status": "UNAUTHENTICATED"}})
            return
        if mode == "e500":
            self._json(500, {"error": {"message": "boom", "type": "server_error", "code": 500,
                                       "status": "INTERNAL"}})
            return
        if mode == "slow":
            time.sleep(SLOW_S)
        trunc = mode == "trunc"
        if not stream:
            full = _truncated(shape, {"openai": _OPENAI_FULL, "anthropic": _ANTHROPIC_FULL,
                                      "gemini": _GEMINI_FULL}[shape], trunc)
            data = json.dumps(full).encode()
            if mode == "cut":
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data) + 64))
                self.end_headers()
                self.wfile.write(data[: len(data) // 2])
                self.wfile.flush()
                self.close_connection = True
                return
            self._json(200, full)
            return
        parts = _stream_parts(shape, trunc)
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("transfer-encoding", "chunked")
        self.end_headers()
        self._chunk(parts[0])
        if mode == "cut":
            self.close_connection = True   # 不发结束块: 调用方看到的是没发完的分块传输
            return
        if mode == "stall":
            time.sleep(STALL_S)
            self.close_connection = True
            return
        for p in parts[1:]:
            self._chunk(p)
        self.wfile.write(b"0\r\n\r\n")
        self.wfile.flush()


class _Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):   # 调用方超时 / 取消后断开: 预期之内, 不打印
        pass


def main() -> None:
    srv = _Server(("127.0.0.1", 0), Handler)
    print(srv.server_address[1], flush=True)
    with contextlib.suppress(KeyboardInterrupt):
        srv.serve_forever()


if __name__ == "__main__":
    sys.exit(main())
