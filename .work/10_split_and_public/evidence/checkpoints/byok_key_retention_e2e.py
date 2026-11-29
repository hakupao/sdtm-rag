"""自带 key 端到端: 真应用 (server.main:app, 公开档) + 真 uvicorn (与本进程同进程, 这样才能扫它的堆) + 真 litellm,
访客 = 单独的子进程, 服务商 = 本机假上游。每个请求结束后查四处有没有那把假 key: 响应、日志、数据目录
(这三样与 p3_4c_key_e2e.py 相同 —— 来源: 分支 hakupao/public-productize 提交 fcd8613), 以及服务进程的全堆。

与 p3_4c_key_e2e.py 的差别 (都是因为「不向任何真实服务商发带 key 的请求」):
  - 注册表预设的官方地址在本进程里改指本机假上游 (只换主机, 路径后缀保留), 假 key 不出站;
  - 所以结局不止 401: 成功 / 401 / 500 / 中途断流 / 访客中途断开 都能走到;
  - 检索用的 embedding 等服务端 key 调用照常走真实服务商 (与 p3_4c_local_public.sh 相同), 报告里写明次数。
环境变量与 p3_4c_local_public.sh 相同 (公开档、只听 127.0.0.1、限流放开); 服务端 key 只从 KEYS_ENV 读两个键, 不回显。

<数据根>/chroma: 主仓 data/chroma 的副本, 删掉 study* 集合 (公开档发现研究集合会拒绝启动; chromadb 打开库会写文件,
不能直接指主仓)。数据根不要放在检出目录下。

运行 (检出根目录; 约 5 分钟):
  .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_e2e.py <数据根> <报告.md> <日志文件>
"""
from __future__ import annotations

import asyncio
import dataclasses
import gc
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
DATA_ROOT, REPORT, LOG = (Path(a).resolve() for a in sys.argv[1:4])
KEYS_ENV = Path(os.environ.get("KEYS_ENV", "/Volumes/DevSSD/Project/sdtm-rag/.env"))
PORT = int(os.environ.get("PORT", "8791"))
sys.path.insert(0, str(ROOT))


def _env_value(name: str) -> str:
    val = ""
    for line in KEYS_ENV.read_text(encoding="utf-8").splitlines():
        if line.startswith(name + "="):
            val = line.split("=", 1)[1].strip().strip('"')
    return val


# ── 环境: 只留运行需要的, 不继承外面的 SDTM_RAG_* (必须在 import server 之前) ──
for k in [k for k in os.environ if k.startswith("SDTM_RAG_") or k.endswith("_API_KEY")
          or k.endswith("_API_BASE")]:
    del os.environ[k]
MODEL = "anthropic/claude-haiku-5-5"
os.environ.update({
    "LITELLM_MODE": "PRODUCTION",
    "ANTHROPIC_API_KEY": _env_value("ANTHROPIC_API_KEY"), "OPENAI_API_KEY": _env_value("OPENAI_API_KEY"),
    "SDTM_RAG_INSTANCE": "public",
    "SDTM_RAG_DATA_DIR_OVERRIDE": str(DATA_ROOT),
    "SDTM_RAG_CHROMA_DIR_OVERRIDE": str(DATA_ROOT / "chroma"),
    "SDTM_RAG_VISITOR_SECRET": "local-e2e-" + os.urandom(16).hex(),
    "SDTM_RAG_QUOTA_TRUSTED_PROXIES": "127.0.0.2",
    "SDTM_RAG_QUOTA_RATE_PER_MIN": "600", "SDTM_RAG_QUOTA_RATE_BURST": "600",
    "SDTM_RAG_QUOTA_IP_RATE_PER_MIN": "600", "SDTM_RAG_QUOTA_IP_RATE_BURST": "600",
    "SDTM_RAG_QUOTA_BYOK_BAD_KEY_PER_IP_DAY": "1000",
    "SDTM_RAG_SELECTABLE_MODELS": json.dumps([{"id": "haiku-5-5", "label": "Claude Haiku 5.5",
                                               "model": MODEL, "verified": False,
                                               "max_output_tokens": 16000}]),
    "SDTM_RAG_DEFAULT_MODEL": MODEL, "SDTM_RAG_HARD_MODEL": MODEL, "SDTM_RAG_LIGHT_MODEL": MODEL,
    "SDTM_RAG_FALLBACK_MODEL": MODEL,
    "SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS": "16000", "SDTM_RAG_HARD_MAX_OUTPUT_TOKENS": "16000",
    "SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS": "16000", "SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS": "16000",
    "SDTM_RAG_RATE_LIMIT_ENABLED": "false",
})

# 服务的全部输出 (uvicorn + structlog + 任何库直接写 stdout / stderr 的东西) 进日志文件; 本脚本自己的话走 OUT。
OUT = os.fdopen(os.dup(1), "w", encoding="utf-8")
_log = open(LOG, "w", encoding="utf-8")   # noqa: SIM115 — 进程存续期间一直开着
os.dup2(_log.fileno(), 1)
os.dup2(_log.fileno(), 2)

import uvicorn  # noqa: E402

from server import provider_registry, providers  # noqa: E402
from tests import key_retention_support as ks  # noqa: E402

# 假 key: 各家的形状 (与 p3_4c_key_e2e.py 同; 通义那把没有任何已知形状, 日志脱敏只能靠精确匹配)。以片段保存。
KEYS = {
    "anthropic": ("claude-haiku-5-5", ("sk-ant-", "e2eA", "probe3c4A" * 5, "1")),
    "qwen": ("qwen3-max", ("probe3c4", "ShapelessKey", "NoPrefix", "77e2e")),
    "gemini": ("gemini-3.5-flash", ("AIza", "Probe3c4" * 4, "xyz", "e2e")),
    "deepseek": ("deepseek-v4-pro", ("sk-", "probe3c4d" * 4, "9", "e2e")),
}
CLIENT = r'''
import http.client, json, sys, time
job = json.loads(sys.stdin.readline())
key = "".join(job["key"])
conn = http.client.HTTPConnection("127.0.0.1", job["port"], timeout=180)
body = json.dumps(job["body"])
conn.request("POST", job["path"], body=body,
             headers={"Content-Type": "application/json", "X-LLM-Api-Key": key})
r = conn.getresponse()
if job.get("drop_after") is not None:          # 访客中途断开: 读到一点就把连接关掉
    got = r.read(job["drop_after"]).decode("utf-8", "replace")
    conn.sock.close()
    print(json.dumps({"status": r.status, "tail": "(读了一点就断开)", "in_body": key in got,
                      "in_headers": key in str(r.headers)}), flush=True)
    sys.exit(0)
text = r.read().decode("utf-8", "replace")
lines = [l for l in text.split("\n") if l.startswith(("event:", "data:"))][-2:]
tail = " | ".join(x[:110] for x in lines) if lines else text[:160]
print(json.dumps({"status": r.status, "tail": tail.replace(key, "<KEY!>"), "in_body": key in text,
                  "in_headers": key in str(r.headers)}), flush=True)
time.sleep(job.get("hold_open", 0))            # 连接不关, 空闲挂着 (keep-alive)
'''
CALLS: list[tuple[str, str, bool]] = []       # (用途, 种类, 是不是用访客的 key)
BYOK_TIMEOUT_S = 4.0                           # 线上 120 秒; 调短只为让「超时」场景几秒内走完
OPEN_CONNS = lambda: -1                        # noqa: E731 — main() 里换成「uvicorn 现在开着几条连接」


def _wire_stub(stub) -> None:
    """注册表预设的官方地址 -> 本机假上游的 seq 结局 (只换主机); 并旁路记下每一次出站调用的用途。"""
    real_load = provider_registry.load

    def load(path=None):
        reg = real_load(path)
        return dataclasses.replace(reg, byok_timeout_s=BYOK_TIMEOUT_S, providers=tuple(
            p if p.api_base is None else dataclasses.replace(
                p, api_base=f"{stub.base}/seq{urlsplit(p.api_base).path.rstrip('/')}")
            for p in reg.providers))

    provider_registry.load = load
    real_resolve = providers.resolve

    def resolve(ctx, purpose, kind, llm_router, kw):
        byok = bool(ctx is not None and ctx.credentials is not None
                    and purpose in providers.BYOK_PURPOSES and kind != "embedding")
        CALLS.append((purpose, kind, byok))
        return real_resolve(ctx, purpose, kind, llm_router, kw)

    providers.resolve = resolve


async def _client(job: dict):
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-c", CLIENT, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
    proc.stdin.write((json.dumps(job) + "\n").encode())
    await proc.stdin.drain()
    proc.stdin.close()
    line = await asyncio.wait_for(proc.stdout.readline(), 200)
    return proc, json.loads(line)


def _grep(key: str, path: Path, recursive: bool) -> bool:
    cmd = ["grep", "-r", "-l", "-a", "-F", key, str(path)] if recursive else ["grep", "-c", "-a", "-F", key, str(path)]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    return out not in ("", "0")


async def case(stub, name, prov, path, modes, *, drop_after=None, hold_open=0, body=None) -> dict:
    model, parts = KEYS[prov]
    stub.reset()
    stub.script(modes)
    n_calls = len(CALLS)
    if body is None:
        body = {"question": "What is AETERM?", "corpus": "auto", "provider": prov, "model": model}
        if path.endswith("_stream"):   # 与 p3_4c_key_e2e.py 的请求体相同
            body.update(history=[], web=False, dossier="auto")
    job = {"port": PORT, "path": path, "key": parts, "drop_after": drop_after, "hold_open": hold_open,
           "body": body}
    proc, res = await _client(job)
    idle = late = None
    if hold_open:
        # 访客的连接不关 (keep-alive): uvicorn 的连接对象是活的, 清扫回收不了它。响应刚发完就看一次,
        # 两轮清扫后 (连接仍开着, 见 OPEN_CONNS) 再看一次。
        await asyncio.sleep(0.3)
        idle = (len(ks.find_key_holders(parts, collect=False, chains=False)), OPEN_CONNS())
        await asyncio.sleep(2 * providers.SWEEP_DELAY_S + 1.0)
        late_holders = ks.find_key_holders(parts, collect=False)
        late = (len(late_holders), OPEN_CONNS(), late_holders)
    await proc.wait()
    del proc, job, body
    await asyncio.sleep(2 * providers.SWEEP_DELAY_S + 1.5)      # 服务自己的清扫 (默认间隔, 两轮) 跑完
    held = ks.find_key_holders(parts, collect=False)             # 本脚本不做回收; 自动回收也关着
    stats = stub.stats()
    upstream_ok = all(d == ks.sha(parts) for r in stats for _h, d in r["creds"])
    key = ks.join(parts)
    res.update(name=name, prov=prov, path=path, upstream=[r["mode"] for r in stats],
               upstream_key_ok=upstream_ok, held=held, idle=idle, late=late,
               in_log=_grep(key, LOG, False), in_log_prefix=_grep(key[:14], LOG, False),
               in_data=_grep(key, DATA_ROOT, True),
               calls=CALLS[n_calls:])
    del key
    return res


async def main() -> None:
    stub = ks.Stub()
    _wire_stub(stub)
    # 空闲连接的超时调到 60 秒 (线上默认 5 秒): 只为了在两轮清扫之后连接还开着时量一次
    server = uvicorn.Server(uvicorn.Config("server.main:app", host="127.0.0.1", port=PORT, workers=1,
                                           timeout_keep_alive=60))
    serve = asyncio.create_task(server.serve())
    global OPEN_CONNS
    OPEN_CONNS = lambda: len(server.server_state.connections)   # noqa: E731
    while not server.started:
        if serve.done():
            stub.close()        # 端口被占等启动失败: 别把假上游留成孤儿进程
            serve.result()
            raise RuntimeError("uvicorn 没有启动")
        await asyncio.sleep(0.2)
    rows = []
    gc.collect()
    gc.disable()   # 最坏情况 = 空闲的服务器: 解释器自己不回收, 只有服务自己的清扫在回收
    try:
        stream, ask = "/api/ask_stream", "/api/ask"
        for prov in KEYS:
            rows.append(await case(stub, "上游 401", prov, stream, ["e401"] * 8))
            rows.append(await case(stub, "成功", prov, stream, ["ok"] * 8))
            rows.append(await case(stub, "上游 500 (开流失败, 带异常打日志)", prov, stream, ["e500"] * 12))
            rows.append(await case(stub, "中途断流", prov, stream, ["cut"] * 8))
            rows.append(await case(stub, "访客中途断开", prov, stream, ["stall"] * 8, drop_after=40))
        # 脱敏真正被考到的几条: 上游把 key 回显在报错里 (qwen 那把没有任何已知形状, 只能靠精确匹配); 超时
        for prov in ("qwen", "anthropic", "gemini"):
            rows.append(await case(stub, "上游 500 且在报错里回显 key (带异常打日志)", prov, stream,
                                   ["e500echo"] * 12))
            rows.append(await case(stub, "上游 401 且在报错里回显 key", prov, stream, ["e401echo"] * 8))
        rows.append(await case(stub, "续写轮失败且上游回显 key (非流式接口, 带异常打日志)", "qwen", ask,
                               ["trunc", *["e500echo"] * 8]))
        rows.append(await case(stub, f"超时 (每次尝试 {BYOK_TIMEOUT_S:.0f} 秒)", "anthropic", stream, ["hang"] * 8))
        rows.append(await case(stub, f"超时 (非流式接口, 每次尝试 {BYOK_TIMEOUT_S:.0f} 秒)", "qwen", ask, ["hang"] * 8))
        rows.append(await case(stub, "成功 (非流式接口)", "qwen", ask, ["ok"] * 8))
        rows.append(await case(stub, "上游 401 (非流式接口)", "anthropic", ask, ["e401"] * 8))
        rows.append(await case(stub, "续写轮失败 (非流式接口)", "deepseek", ask, ["trunc", *["e500"] * 8]))
        rows.append(await case(stub, "请求体不合法 (422, 走不到接口)", "anthropic", ask, [],
                               body={"question": 123, "nope": True}))
        rows.append(await case(stub, "成功, 之后连接不关 (keep-alive)", "gemini", stream, ["ok"] * 8,
                               hold_open=9))
        rows.append(await case(stub, "成功 (非流式接口), 之后连接不关", "qwen", ask, ["ok"] * 8, hold_open=9))
        # 回收一次要多久 (会停住进程里所有在流的请求): 线上同样大小的堆上量
        times = []
        for _ in range(5):
            t0 = time.perf_counter()
            gc.collect()
            times.append((time.perf_counter() - t0) * 1000)
        n_objs = len(gc.get_objects())
    finally:
        server.should_exit = True
        await serve
        stub.close()

    import importlib.metadata as md

    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                          cwd=ROOT).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "server"], capture_output=True, text=True,
                           cwd=ROOT).stdout.strip()
    lines = [f"# 自带 key 端到端 —— 代码 {head}{' + 未提交的 server/ 改动' if dirty else ''}, "
             f"litellm {md.version('litellm')}, uvicorn {md.version('uvicorn')}, "
             f"事件循环 {type(asyncio.get_running_loop()).__module__}, Python {sys.version.split()[0]}",
             "", "真应用 (公开档) + 真 uvicorn + 真 litellm; 访客是单独的子进程; 服务商是本机假上游 (假 key 不出站)。",
             f"清扫间隔: 默认 {providers.SWEEP_DELAY_S} 秒 x {providers._SWEEP_ROUNDS} 轮; 解释器自动回收: 关 "
             "(最坏情况 = 空闲的服务器, 只有服务自己的清扫在回收; 本脚本自己不做回收)。", "",
             "| 服务商 | 接口 | 场景 | HTTP | 响应末尾 | 上游收到 (结局序列) | 上游收到的就是这把 key | 响应体含 key | 响应头含 key "
             "| 日志含 key | 日志含 key 前 14 位 | 数据目录含 key | 请求结束并清扫后进程里持有 key 的对象 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    yn = lambda b: "是 ⚠" if b else "否"   # noqa: E731
    for r in rows:
        lines.append(f"| {r['prov']} | {r['path']} | {r['name']} | {r['status']} | `{r['tail'][:120]}` | "
                     f"{','.join(r['upstream']) or '—'} | "
                     f"{'—' if not r['upstream'] else '是' if r['upstream_key_ok'] else '否 ⚠'} | "
                     f"{yn(r['in_body'])} | {yn(r['in_headers'])} | {yn(r['in_log'])} | "
                     f"{yn(r['in_log_prefix'])} | {yn(r['in_data'])} | {len(r['held'])} |")
    idle = [r for r in rows if r["idle"] is not None]
    lines += ["", "## 连接空闲还开着时 (keep-alive)", ""]
    lines += [f"- {r['prov']} {r['name']}: 响应发完 0.3 秒后: {r['idle'][0]} 处 (uvicorn 开着 {r['idle'][1]} 条连接); "
              f"两轮清扫后: {r['late'][0]} 处 (开着 {r['late'][1]} 条连接); 连接关掉之后: {len(r['held'])} 处"
              for r in idle]
    log_text = LOG.read_text(encoding="utf-8", errors="replace")
    lines += ["", "## 日志里确实有这些场景的痕迹 (脱敏被考到了, 不是没打日志)", "",
              f"- 「Incorrect API key provided」(上游回显的那句) 出现 {log_text.count('Incorrect API key provided')} 次, "
              "其后紧跟脱敏占位 (`[REDACTED]`, 或 litellm 自己打的 `REDACTED`) 的 "
              f"{log_text.count('Incorrect API key provided: [REDACTED]') + log_text.count('Incorrect API key provided: REDACTED')} 次",
              f"- 带异常栈的日志行 (Traceback) {log_text.count('Traceback')} 处; "
              f"`byok_upstream_error` {log_text.count('byok_upstream_error')} 行; "
              f"超时 (Timeout) 字样 {log_text.count('Timeout')} 处"]
    del log_text
    lines += ["", "## 仍持有 key 的对象 (类型链, 不含 key)", ""]
    lines += [f"- {r['prov']} / {r['name']}: {h}" for r in rows
              for h in [*r["held"][:6], *((r["late"] or (0, 0, []))[2][:6])]] or ["(没有)"]
    by: dict = {}
    for r in rows:
        for purpose, kind, byok in r["calls"]:
            k = (purpose, kind, "访客的 key -> 本机假上游" if byok else "服务端 key -> 真实服务商")
            by[k] = by.get(k, 0) + 1
    lines += ["", f"## 出站调用 (共 {len(rows)} 个请求)", ""]
    lines += [f"- {p} / {k} / {who}: {n} 次" for (p, k, who), n in sorted(by.items())]
    lines += ["", "## 完整回收一次的耗时 (本实例的堆)", "",
              f"- gc 跟踪的对象数: {n_objs}",
              f"- gc.collect() 连续 5 次: {', '.join(f'{t:.1f}' for t in times)} 毫秒",
              f"- 每次自带 key 的请求结束后做 {providers._SWEEP_ROUNDS} 次 (间隔 {providers.SWEEP_DELAY_S} 秒), "
              "期间整个进程停住这么久。"]
    bad = [r for r in rows if r["in_body"] or r["in_headers"] or r["in_log"] or r["in_log_prefix"]
           or r["in_data"] or r["held"] or (r["late"] and (r["late"][0] or r["late"][1] < 1))
           or not r["upstream_key_ok"]]
    lines += ["", "## 结论", "",
              ("⚠ 有问题的场景: " + "; ".join(f"{r['prov']} / {r['name']}" for r in bad)) if bad else
              f"{len(rows)} 个场景: 响应、日志、数据目录里都没有 key; 请求结束并清扫后服务进程里没有对象持有 key。"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), file=OUT, flush=True)


try:    # 线上: uvicorn[standard] 默认用 uvloop —— 这里用同一种事件循环
    import uvloop
except ImportError:
    asyncio.run(main())
else:
    asyncio.run(main(), loop_factory=uvloop.new_event_loop)
