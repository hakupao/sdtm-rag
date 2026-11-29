"""3.4c key 隐私核实: 一次自带 key 的调用结束之后, key 还留在服务进程的内存里吗?

做法: 本机起一个只会回 401 的假上游, 用 litellm (与 server/providers.py `_byok_call` 同一个入口 `litellm.acompletion`,
同样逐次传 api_key / api_base) 各发一次 OpenAI 兼容形 (通义 / Kimi / 智谱 / 硅基 / OpenAI / DeepSeek 走这一类) 和
Anthropic 形的调用, 调用返回后在 `litellm.in_memory_llm_clients_cache` 里找这把假 key。不出站: 假上游在 127.0.0.1。

运行 (检出根目录):
  LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_key_memory_probe.py
"""
import asyncio
import gc
import http.server
import threading

import litellm

FAKE = "sk-" + "probe3c4" + "Zq7" * 9          # 运行时拼出来, 仓库里没有完整形状的假 key
SEEN_AUTH = []


class Stub(http.server.BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        self.rfile.read(int(self.headers.get("content-length") or 0))
        SEEN_AUTH.append((self.path, FAKE in (self.headers.get("authorization") or ""),
                          FAKE in (self.headers.get("x-api-key") or "")))
        body = b'{"error": {"message": "bad key", "type": "authentication_error"}}'
        self.send_response(401)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def holders(obj, depth=0, seen=None):
    """obj 及其属性 (到 4 层) 里有没有哪个字符串含这把 key。"""
    seen = seen if seen is not None else set()
    if id(obj) in seen or depth > 4:
        return False
    seen.add(id(obj))
    if isinstance(obj, str):
        return FAKE in obj
    if isinstance(obj, (bytes, bytearray)):
        return FAKE.encode() in bytes(obj)
    if isinstance(obj, dict):
        return any(holders(k, depth + 1, seen) or holders(v, depth + 1, seen) for k, v in obj.items())
    if isinstance(obj, (list, tuple, set)):
        return any(holders(x, depth + 1, seen) for x in obj)
    d = getattr(obj, "__dict__", None)
    return holders(d, depth + 1, seen) if isinstance(d, dict) else False


async def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    cache = litellm.in_memory_llm_clients_cache
    print("litellm", getattr(litellm, "version", None) or __import__("importlib.metadata").metadata.version("litellm"),
          "| 客户端缓存:", type(cache).__name__, "default_ttl =", getattr(cache, "default_ttl", "?"), "秒")
    for label, model, api_base in (("OpenAI 兼容形", "openai/qwen3-max", base + "/v1"),
                                   ("Anthropic 形", "anthropic/claude-haiku-5-5", base)):
        before = set(cache.cache_dict)
        try:
            await litellm.acompletion(model=model, api_key=FAKE, api_base=api_base, num_retries=0, timeout=10,
                                      messages=[{"role": "user", "content": "hi"}], max_tokens=8)
            outcome = "意外成功"
        except Exception as e:  # noqa: BLE001
            outcome = f"{type(e).__name__} (消息里含 key: {FAKE in str(e)})"
        gc.collect()
        new = [k for k in cache.cache_dict if k not in before]
        print(f"\n[{label}] 调用结果: {outcome}")
        print("  新增的缓存项:", len(new))
        for k in new:
            v = cache.cache_dict[k]
            print(f"   - 键里含明文 key: {FAKE in k} | 值类型: {type(v).__name__} | 值里含明文 key: {holders(v)}")
    print("\n假上游收到的请求 (路径, Authorization 含 key, x-api-key 含 key):", SEEN_AUTH)
    still = [k for k, v in cache.cache_dict.items() if holders(v) or FAKE in k]
    print("调用全部结束后, 缓存里仍含明文 key 的项数:", len(still))
    srv.shutdown()


asyncio.run(main())
