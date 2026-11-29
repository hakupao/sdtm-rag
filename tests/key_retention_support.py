"""「自带 key 请求结束后, 进程里还留不留那把 key」的公用件: 全堆扫描 + 本机假上游 + 一次调用的场景执行。

测试 (tests/test_byok_key_retention.py) 和探针 (.work/10_split_and_public/evidence/checkpoints/
byok_key_retention_survey.py) 共用。只用假 key (运行时拼接) 和本机假上游, 不出站。

扫描看得见的: 所有被 gc 跟踪的对象直接引用的 str / bytes / bytearray (含未被跟踪的 tuple / dict 等容器里的)、
每个 dict 的键 (键全是 str 的 dict 解释器遍历时不走键, 所以单独查)、每个线程当前调用栈上各帧的局部变量。
扫描看不见的: 不实现遍历的 C 扩展对象内部的缓冲区 (ssl / 套接字缓冲等)、已释放但还没被覆盖的内存。
"""
from __future__ import annotations

import asyncio
import gc
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

_STUB = Path(__file__).parent / "fixtures" / "byok_stub_upstream.py"
_ATOMS = (int, float, complex, bool, type(None), type(Ellipsis))
_ATOM_TYPES = frozenset(_ATOMS)
_seq = 0


# ── 假 key ────────────────────────────────────────────────────────────────

def fresh_key_parts(tag: str = "") -> tuple[str, ...]:
    """一把每次都不同的假 key, 以**片段**形式返回: 调用方只保留片段, 完整的 key 现拼现用、不留引用,
    否则扫描会扫到测试自己手里的那一份。形状带 sk- 前缀和数字 (日志脱敏的通用规则也认)。"""
    global _seq
    _seq += 1
    return ("sk-", "retain", f"{_seq:04d}", "Zq7x" * 6, tag[:8])


def join(parts) -> str:
    return "".join(parts)


def sha(parts) -> str:
    return hashlib.sha256(join(parts).encode()).hexdigest()


# ── 全堆扫描 ──────────────────────────────────────────────────────────────

def _unsafe_to_traverse(version: tuple = sys.version_info) -> set[int]:
    """不能交给 gc.get_referents 的对象的 id: 只有「Python < 3.13 且对象就是 _asyncio 模块本身」这一种。

    根因 (CPython 3.12 早期补丁版本的 _asyncio; 3.12.3 / 3.12.4 实测复现, 3.12.8 起已修, 3.11 没有):
    _asyncio 模块的遍历函数把 FutureIter 空闲链表里已经死掉、等着复用的对象也报出来; gc.get_referents
    给它们加了引用, 返回的列表释放时它们又被放回空闲链表 (同一个对象进两次), 链表成环。之后对这个模块的
    任何遍历都停不下来: 下一次 get_referents 会一次把内存吃满; gc.collect / gc.get_referrers 则卡住不返回。
    扫描器先 _any_holder 再 _slow_scan, 正好对它调两次; CI 的 Linux runner 用系统 Python 3.12.3,
    2 GB 上限下被杀 (run 223)。只要整个进程里没有人对 _asyncio 调过 get_referents, 链表就不会坏,
    _chain 用的 gc.get_referrers 也就安全。
    最小复现 (与本仓无关, 系统 python3 3.12.3):
        import asyncio, gc, _asyncio
        async def m():
            loop = asyncio.get_running_loop()
            f = loop.create_future(); loop.call_soon(f.set_result, 1); await f
        asyncio.run(m())
        gc.get_referents(_asyncio)   # 第 1 次: 21 个引用, 其中 1 个是死掉的 FutureIter
        gc.get_referents(_asyncio)   # 第 2 次: 停不下来 (设了 RLIMIT_AS 时是 MemoryError)
    条件按 < 3.13 写 (比必要的宽: 3.12 的后期补丁版本其实没事), 有意如此 —— 多跳过的只是这一个模块对象。
    3.13 起不跳; 本机与线上镜像 (3.14) 返回空集合, 行为不变。
    跳过它几乎不漏扫: 这个模块状态里的有效引用是类型和被 gc 跟踪的对象 (current_tasks 等, 它们各自就在
    gc.get_objects() 里, 照常被扫), 另外只有一个放固定名字的常量元组 ('context',)。详见 checkpoint
    p3_ui_byok_deploy.md。条件和两个调用点都由 test_byok_key_retention.py 里的用例钉住。"""
    mod = sys.modules.get("_asyncio")
    return {id(mod)} if mod is not None and tuple(version[:2]) < (3, 13) else set()


def _name(o) -> str:
    t = type(o)
    return f"{t.__module__}.{t.__qualname__}"


def _step(o, child) -> str:
    """o 引用 child: 写出 o 的类型, 能看出是哪个键 / 属性 / 帧就带上。"""
    n = _name(o)
    if isinstance(o, dict):
        if "__name__" in o and "__spec__" in o:
            n = f"模块 {o['__name__']} 的全局变量"
        for k, v in o.items():
            if v is child:
                return f"{n}[{k!r:.40}]"
        return n
    if n == "builtins.frame":
        return f"帧 {o.f_code.co_filename.rsplit('/', 1)[-1]}:{o.f_code.co_name}"
    if n in ("builtins.function", "builtins.method"):
        return f"{n} {getattr(o, '__qualname__', '?')}"
    if n in ("builtins.coroutine", "builtins.async_generator", "builtins.generator"):
        return f"{n} {getattr(o, '__qualname__', '?')}"
    try:
        for k, v in vars(o).items():
            if v is child:
                return f"{n}.{k}"
    except TypeError:
        pass
    return n


def _chain(owner, skip_ids: set, depth: int = 14, budget: int = 400) -> str:
    """owner 被谁吊着: 沿引用者做广度优先, 给出到「模块全局变量」的最短一条链 (只写类型和键名);
    走不到模块全局 (只剩循环引用 / 线程栈) 时给出能走到的最远一条。"""
    from collections import deque

    queue = deque([(owner, ())])
    seen = {id(owner)}
    best: tuple = ()
    while queue and budget > 0:
        cur, path = queue.popleft()
        budget -= 1
        if len(path) > len(best):
            best = path
        if isinstance(cur, dict) and "__name__" in cur and "__spec__" in cur:
            return " <- ".join(path)
        if len(path) >= depth:
            continue
        refs = gc.get_referrers(cur)
        skip_ids.add(id(refs))
        for r in refs:
            if id(r) in seen or id(r) in skip_ids:
                continue
            if type(r).__name__ == "frame" and r.f_code in _SCANNER_CODE:
                continue
            seen.add(id(r))
            queue.append((r, (*path, _step(r, cur))))
        del refs
    skip_ids.add(id(queue))
    return (" <- ".join(best) + " (没有走到模块全局: 只剩循环引用或线程栈)") if best else "(找不到引用者)"


def _is_hit(v, needle: str, nb: bytes, own: set) -> bool:
    if id(v) in own:
        return False
    if isinstance(v, str):
        return needle in v
    if isinstance(v, (bytes, bytearray)):
        return nb in v
    if isinstance(v, memoryview):
        try:
            return nb in v.tobytes()
        except Exception:  # noqa: BLE001
            return False
    return False


def _in_dict_keys(d: dict, needle: str, nb: bytes) -> bool:
    """dict 的**键**里有没有 key。必须单独查: 键全是 str 的 dict, 解释器遍历它时只走值不走键,
    gc.get_referents 根本不返回这些键 (litellm 客户端缓存的键字符串就是这种)。"""
    try:
        return needle in "\0".join(d)      # 键全是 str 时一次 C 层拼接 + 一次查找
    except TypeError:
        pass
    except RuntimeError:                   # 别的线程正在改这个 dict
        return False
    try:
        for k in list(d):
            if isinstance(k, str):
                if needle in k:
                    return True
            elif isinstance(k, (bytes, bytearray)) and nb in k:
                return True
    except RuntimeError:
        pass
    return False


def _any_holder(needle: str, nb: bytes, own: set) -> bool:
    """快速预检: 堆里有没有任何一个对象持有 needle (不记录是谁)。分批把引用对象交给 C 层取出来,
    比逐个对象在 Python 里走一遍快得多; 有命中才值得做下面带归属的慢扫描。"""
    skip = _unsafe_to_traverse()
    objs = [o for o in gc.get_objects() if id(o) not in skip]
    own = own | {id(objs)}
    seen: set[int] = set()
    try:
        for o in objs:
            if isinstance(o, dict) and id(o) not in own and _in_dict_keys(o, needle, nb):
                return True
        for i in range(0, len(objs), 4096):
            stack = gc.get_referents(*objs[i:i + 4096])
            while stack:
                r = stack.pop()
                t = type(r)
                if t is str:
                    if needle in r and id(r) not in own:
                        return True
                elif t is bytes or t is bytearray:
                    if nb in r and id(r) not in own:
                        return True
                elif t in _ATOM_TYPES:
                    continue
                elif isinstance(r, (str, bytes, bytearray, memoryview)):
                    if _is_hit(r, needle, nb, own):
                        return True
                elif not gc.is_tracked(r) and id(r) not in seen and id(r) not in own:
                    seen.add(id(r))   # 没被跟踪的容器不在 gc.get_objects() 里: 钻进去
                    if isinstance(r, dict) and _in_dict_keys(r, needle, nb):
                        return True
                    stack.extend(gc.get_referents(r))
        return False
    finally:
        del objs


def _frame_holders(needle: str, nb: bytes, own: set) -> list[str]:
    """各线程当前调用栈上, 局部变量里拿着 key 的帧 (正在运行的帧不是 gc 对象, 上面的堆扫描看不到)。"""
    out = []
    for tid, f in sys._current_frames().items():
        while f is not None:
            if f.f_code not in _SCANNER_CODE:
                for k, v in list(f.f_locals.items()):
                    if _is_hit(v, needle, nb, own):
                        out.append(f"线程 {tid} 的帧 {f.f_code.co_filename.rsplit('/', 1)[-1]}:"
                                   f"{f.f_code.co_name} 的局部变量 {k}")
            f = f.f_back
    return out


def _dict_label(owner: dict, needle: str, nb: bytes, own: set) -> str:
    if "__name__" in owner and "__spec__" in owner:
        return f" (模块 {owner['__name__']} 的全局变量)"
    keys, in_key = [], False
    for k, v in owner.items():
        if isinstance(k, str) and needle in k:
            in_key = True
        elif isinstance(k, str) and _is_hit(v, needle, nb, own):
            keys.append(k)
    return f"[{','.join(keys[:3])}]" if keys else ("[键字符串里]" if in_key else "")


def _slow_scan(needle: str, nb: bytes, own: set, limit: int, chains: bool) -> list[str]:
    owners: list = []
    paths: list[str] = []
    seen: set[int] = set()
    stack: list = []
    objs = gc.get_objects()
    own = own | {id(objs), id(owners), id(paths), id(stack)} | _unsafe_to_traverse()
    try:
        for o in objs:
            if id(o) in own:
                continue
            try:
                refs = gc.get_referents(o)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(o, dict) and _in_dict_keys(o, needle, nb):
                owners.append(o)
                paths.append("键字符串")
            for r in refs:
                stack.append((r, "", 0))
            del refs
            while stack:
                r, path, depth = stack.pop()
                if _is_hit(r, needle, nb, own):
                    owners.append(o)
                    paths.append(path + _name(r))
                elif (depth <= 6 and not isinstance(r, (str, bytes, bytearray, memoryview, *_ATOMS))
                      and not gc.is_tracked(r) and id(r) not in seen):
                    seen.add(id(r))
                    if isinstance(r, dict) and _in_dict_keys(r, needle, nb):
                        owners.append(o)
                        paths.append(path + _name(r) + " 的键字符串")
                    for x in gc.get_referents(r):
                        stack.append((x, path + _name(r) + " -> ", depth + 1))
        out: list[str] = []
        for i in range(min(limit, len(owners))):
            owner = owners[i]
            label = _dict_label(owner, needle, nb, own) if isinstance(owner, dict) else ""
            # 每条引用链要对全堆做几百次反查: 只给前 6 处, 其余只写持有者
            chain = _chain(owner, set(own)) if chains and i < 6 else "(未展开)"
            out.append(f"{_name(owner)}{label} 持有 {paths[i]} | 被引用: {chain}")
            del owner
        if len(owners) > limit:
            out.append(f"... 另有 {len(owners) - limit} 处")
        return out
    finally:
        del objs, owners, stack


def find_key_holders(parts, *, collect: bool = True, limit: int = 40,
                     chains: bool = True) -> list[str]:
    """进程里现在还有哪些对象持有这把 key。返回人能读的位置描述 (类型链), 不含 key 本身。
    collect=True 先做完整垃圾回收 (只靠循环引用吊着、回收一次就没了的对象不算「长期存活」)。
    扫描器自己不留垃圾: 不用闭包、不把帧存进局部变量, 拼出来的 key 在返回前丢掉。"""
    if collect:
        for _ in range(3):
            gc.collect()
    needle = "".join(parts)
    nb = needle.encode()
    own = {id(needle), id(nb), id(parts)}
    try:
        out = _slow_scan(needle, nb, own, limit, chains) if _any_holder(needle, nb, own) else []
        return out + _frame_holders(needle, nb, own)
    finally:
        del needle, nb


_SCANNER_CODE = frozenset(f.__code__ for f in (find_key_holders, _slow_scan, _any_holder, _chain,
                                               _step, _frame_holders, _dict_label, _is_hit,
                                               _in_dict_keys))


def litellm_client_cache_hits(parts) -> list[str]:
    """探针 p3_4c_key_memory_probe.py 的同一种查法, 但三处都查: litellm 客户端缓存的 cache_dict
    (键和值)、ttl_dict (键)、expiration_heap (键)。"""
    import litellm

    needle = "".join(parts)
    cache = litellm.in_memory_llm_clients_cache
    out = []
    for k, v in list(cache.cache_dict.items()):
        if isinstance(k, str) and needle in k:
            out.append(f"cache_dict 的键 (值类型 {type(v).__name__})")
        if needle == getattr(v, "api_key", None):
            out.append(f"cache_dict 的值 {type(v).__name__}.api_key")
    out += ["ttl_dict 的键" for k in list(cache.ttl_dict) if isinstance(k, str) and needle in k]
    out += ["expiration_heap 的键" for _t, k in list(cache.expiration_heap)
            if isinstance(k, str) and needle in k]
    return out


# ── 假上游 ────────────────────────────────────────────────────────────────

class Stub:
    def __init__(self) -> None:
        self.proc = subprocess.Popen([sys.executable, str(_STUB)], stdout=subprocess.PIPE, text=True)
        self.port = int(self.proc.stdout.readline())
        self.base = f"http://127.0.0.1:{self.port}"

    def stats(self) -> list[dict]:
        with urllib.request.urlopen(self.base + "/_stats", timeout=10) as r:   # noqa: S310
            return json.loads(r.read())

    def reset(self) -> None:
        req = urllib.request.Request(self.base + "/_reset", data=b"{}", method="POST")   # noqa: S310
        urllib.request.urlopen(req, timeout=10).read()   # noqa: S310

    def script(self, modes: list[str]) -> None:
        """seq 结局: 接下来每个请求依次用这些结局。"""
        req = urllib.request.Request(self.base + "/_script", data=json.dumps(modes).encode(),   # noqa: S310
                                     method="POST")
        urllib.request.urlopen(req, timeout=10).read()   # noqa: S310

    def close(self) -> None:
        self.proc.terminate()
        self.proc.wait(timeout=10)
        self.proc.stdout.close()


# ── 目标: 注册表里每种 litellm 模型前缀一条 ───────────────────────────────

def registry_shapes() -> dict[str, tuple]:
    """{litellm 模型前缀: (provider, model entry)} —— 从真实注册表取, 每种前缀取第一条预设。"""
    from server import provider_registry

    out: dict[str, tuple] = {}
    for p in provider_registry.load().providers:
        for m in p.models:
            out.setdefault(m.model.split("/", 1)[0], (p, m))
    return out


def target_for(shape: str, stub: Stub, mode: str, *, timeout: float = 20.0) -> dict:
    """check_model 写进 ctx.flags["byok"] 的同一个 dict, 只把官方地址的主机换成本机假上游
    (路径后缀保留: /v1、/v1beta、/beta ...)。"""
    from server import provider_registry

    reg = provider_registry.load()
    prov, entry = registry_shapes()[shape]
    suffix = urlsplit(prov.api_base).path.rstrip("/")
    return {"provider": prov.id, "model": entry.model, "api_base": f"{stub.base}/{mode}{suffix}",
            "max_tokens": entry.max_output_tokens, "caps": entry.caps, "pin": None,
            "timeout": timeout, "num_retries": reg.byok_num_retries}


def custom_target(stub: Stub, mode: str, *, timeout: float = 20.0) -> dict:
    """「自定义地址」那条路 (私有档): 钉住的 https 地址, 内层传输改写到本机假上游 (测试接缝)。"""
    from server import provider_registry
    from server.provider_registry_net import PinnedBase

    prov = provider_registry.load().provider("custom")
    pin = PinnedBase(url=f"https://custom.example.test/{mode}/v1", host="custom.example.test",
                     port=443, ip="203.0.113.9")
    return {"provider": "custom", "model": "openai/some-model", "api_base": pin.url,
            "max_tokens": prov.default_max_output_tokens, "caps": prov.default_caps, "pin": pin,
            "timeout": timeout, "num_retries": 1}


def _sync_to_stub(port: int):
    """httpx 同步传输: 把钉住的 https 目标改写成本机假上游。"""
    import httpx

    class T(httpx.BaseTransport):
        def __init__(self) -> None:
            self.inner = httpx.HTTPTransport(retries=0)

        def handle_request(self, request):
            request.url = request.url.copy_with(scheme="http", host="127.0.0.1", port=port)
            return self.inner.handle_request(request)

        def close(self) -> None:
            self.inner.close()
    return T()


def _async_to_stub(port: int):
    import httpx

    class T(httpx.AsyncBaseTransport):
        def __init__(self) -> None:
            self.inner = httpx.AsyncHTTPTransport(retries=0)

        async def handle_async_request(self, request):
            request.url = request.url.copy_with(scheme="http", host="127.0.0.1", port=port)
            return await self.inner.handle_async_request(request)

        async def aclose(self) -> None:
            await self.inner.aclose()
    return T()


# ── 一次调用 ──────────────────────────────────────────────────────────────

MESSAGES = [{"role": "user", "content": "hi"}]


def make_ctx(parts, target: dict, endpoint: str = "ask_stream"):
    from server.request_context import Credentials, RequestContext

    return RequestContext(endpoint=endpoint, tier="public", model="m", provider=target["provider"],
                          credentials=Credentials(api_key="".join(parts)), flags={"byok": target})


def run_sync(parts, target: dict, purpose: str = "answer", *, stub: Stub | None = None) -> str:
    """/api/ask 的调用形状: outbound.completion (同步, 非流式)。返回结局名。"""
    from server import outbound, provider_registry_net

    ctx = make_ctx(parts, target, "ask")
    if target["pin"] is not None:
        provider_registry_net.SYNC_INNER = _sync_to_stub(stub.port)
    try:
        outbound.completion(ctx, purpose, None, model="m", messages=list(MESSAGES))
        return "ok"
    except BaseException as e:  # noqa: BLE001
        return _outcome(e)
    finally:
        provider_registry_net.SYNC_INNER = None


def _outcome(e: BaseException) -> str:
    detail = getattr(e, "detail", None)
    if isinstance(detail, dict) and "code" in detail:
        return f"refusal:{detail['code']}"
    return type(e).__name__


async def run_async(parts, target: dict, *, stream: bool, purpose: str = "answer",
                    read: int | None = None, cancel_after: float | None = None,
                    stub: Stub | None = None) -> str:
    """/api/ask_stream 的调用形状: outbound.acompletion。read=N: 只读 N 段就关流 (访客断开);
    cancel_after=秒: 到点取消整个任务 (开流途中 / 读流途中被取消)。返回结局名。"""
    from server import outbound, provider_registry_net

    ctx = make_ctx(parts, target)
    if target["pin"] is not None:
        provider_registry_net.ASYNC_INNER = _async_to_stub(stub.port)

    async def go() -> str:
        kw = {"model": "m", "messages": list(MESSAGES)}
        if stream:
            kw.update(stream=True, stream_options={"include_usage": True})
        resp = await outbound.acompletion(ctx, purpose, None, **kw)
        if not stream:
            return "ok"
        n = 0
        try:
            async for _chunk in resp:
                n += 1
                if read is not None and n >= read:
                    return "closed_early"
        finally:
            await resp.aclose()
        return "ok"

    task = asyncio.ensure_future(go())
    try:
        if cancel_after is not None:
            await asyncio.sleep(cancel_after)
            task.cancel()
        return await task
    except asyncio.CancelledError:
        return "cancelled"
    except BaseException as e:  # noqa: BLE001
        return _outcome(e)
    finally:
        provider_registry_net.ASYNC_INNER = None
        del task


def hold_sweep() -> None:
    """服务自己的清扫先不让它跑 (定时拉到很久以后), 好看「调用刚结束」时的样子。"""
    from server import providers

    providers.SWEEP_DELAY_S = 3600.0


async def run_product_sweep(delay: float = 0.15, timeout: float = 20.0) -> None:
    """「请求结束了」: 让服务自己的清扫按真实的定时逻辑跑完一整串 (只把间隔调短) —— 丢掉被拉长的那个定时,
    像请求结束时那样排一次 (providers._schedule_sweep), 等到没有待执行的定时为止。到点的 RequestContext
    也在这时被抹掉。没有清扫机制的代码版本: 什么都不做。"""
    from server import providers

    if not hasattr(providers, "_schedule_sweep"):
        return
    with providers._sweep_lock:
        if providers._sweep_timer is not None:
            providers._sweep_timer.cancel()
            providers._sweep_timer = None
    providers.SWEEP_DELAY_S = delay
    with providers._sweep_lock:   # 已登记的「请求已结束」按新的间隔算
        providers._ended[:] = [(0.0, c) for _t, c in getattr(providers, "_ended", [])]
    providers._schedule_sweep()
    loop = asyncio.get_running_loop()
    end = loop.time() + timeout
    while providers._sweep_timer is not None:
        if loop.time() > end:
            raise TimeoutError("清扫定时没有跑完")
        await asyncio.sleep(0.05)
    await asyncio.sleep(0.05)   # 最后一轮回收是定时线程投回本事件循环执行的: 让出一下, 让它跑完
    with providers._sweep_lock:
        pass


async def settle(seconds: float = 0.4) -> None:
    """让 litellm 的后台日志任务 / 线程池回调跑完。"""
    await asyncio.sleep(seconds)
