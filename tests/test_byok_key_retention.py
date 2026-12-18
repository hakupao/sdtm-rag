"""自带 key 的请求结束后 (成功 / 失败 / 被取消), 进程里不再有长期存活的对象拿着那把 key。
设计与取舍: docs/design/BYOK_key_retention.md。

怎么查: 真 litellm (不替换) -> 本机假上游 (单独进程, tests/fixtures/byok_stub_upstream.py); 调用结束后
对整个进程做全堆扫描 (tests/key_retention_support.py), 外加探针 p3_4c_key_memory_probe.py 那种查法
(litellm 客户端缓存, 三处都查)。每条用例都把解释器的自动垃圾回收关掉 —— 只有被测代码自己的清扫能回收,
拿掉哪一层修正, 哪一层的断言就红 (规则 5: 各层会互相遮盖, 所以每层各有只属于它的断言)。

修正的各层 (server/providers.py「a user's key must not outlive the request」), 每层只属于它的断言:
  1. 自建 SDK 客户端 (_own_openai_client)     —— 兜底清除一次都没命中 + 客户端已关、key 已抹掉
  2. 兜底清除 (_purge_client_cache)            —— 注册表外、走 SDK 的前缀也不留
  3. litellm.error_logs 不存 (_NoStore)        —— 调用后全堆扫描为空 (它是回收不掉的全局引用)
  4. 自建 http 客户端 (_own_http_handler)      —— 访客断开后被弃的流不再留着连接和请求头
  5. 请求结束后抹掉请求上下文 (request_ended)  —— 被长寿对象抓住的 contextvars.Context 里拿不到 key
  6. 清扫 (_schedule_sweep)                     —— 关着自动回收, 清扫前有残留、清扫后为空
  7. 流提前结束时显式关上游响应 (_close_provider_stream) —— 只给一轮清扫也干净, aiohttp 不报没关的连接
  8. 把 key 头从连接的头列表里拿掉 (ForgetKeyMiddleware) —— 真 uvicorn 上连接还开着时已经扫不到
各层拿掉后哪条用例红、失败信息是什么: .work/10_split_and_public/evidence/checkpoints/byok_key_retention/mutations.md
"""
from __future__ import annotations

import asyncio
import contextvars
import dataclasses
import gc
import io
import json
import threading
import time
from types import SimpleNamespace
from urllib.parse import urlsplit

import litellm
import pytest

from server import outbound, provider_registry, providers, request_context
from server import provider_registry_net as net
from server.request_context import Credentials, RequestContext
from tests import key_retention_support as ks
from tests.test_p2_9_public_e2e import MODEL as PUB_MODEL
from tests.test_p2_9_public_e2e import pub  # noqa: F401
from tests.test_p2_l1_byok_wire import tier  # noqa: F401
from tests.test_p2_l2_integration import engines  # noqa: F401
from tests.test_p2_seam_characterization import _chunk, _resp, harness  # noqa: F401

# 收集阶段取下来的真函数: 请求级用例的 harness 会把这两个换成假的, real_wire 再换回来。
_REAL = (litellm.completion, litellm.acompletion)
SHAPES = [*ks.registry_shapes(), "custom"]


@pytest.fixture(scope="module")
def stub():
    s = ks.Stub()
    yield s
    s.close()


def _cancel_sweeps() -> None:
    with providers._sweep_lock:
        if providers._sweep_timer is not None:
            providers._sweep_timer.cancel()
            providers._sweep_timer = None
        providers._sweep_rounds_left = 0
        providers._ended.clear()


@pytest.fixture(autouse=True)
def retention_env(monkeypatch):
    """每条用例: litellm 的全局状态像刚启动的进程 (error_logs 是普通 dict), 清扫定时先按住
    (ks.run_product_sweep 再放开), 自动回收关掉。"""
    monkeypatch.setattr(litellm, "suppress_debug_info", True)
    monkeypatch.setattr(litellm, "error_logs", {})
    _cancel_sweeps()
    monkeypatch.setattr(providers, "SWEEP_DELAY_S", 3600.0)
    monkeypatch.setattr(providers, "_sweep_loop", None)
    gc.collect()
    was = gc.isenabled()
    gc.disable()
    yield
    _cancel_sweeps()
    if was:
        gc.enable()
    gc.collect()


@pytest.fixture
def spy(monkeypatch):
    """purged: 兜底清除每次的命中数; clients: 本次用例里建出来的每个自建客户端
    (SDK 客户端 / 钉住的 SDK 客户端 / http 客户端)。"""
    rec = SimpleNamespace(purged=[], clients=[])
    real_purge, real_own, real_pinned, real_http = (
        providers._purge_client_cache, providers._own_openai_client, net.openai_client,
        providers._own_http_handler)

    def http(**kw):
        rec.clients.append(real_http(**kw))
        return rec.clients[-1]

    def purge(key):
        rec.purged.append(real_purge(key))
        return rec.purged[-1]

    def own(*a, **kw):
        rec.clients.append(real_own(*a, **kw))
        return rec.clients[-1]

    def pinned(*a, **kw):
        rec.clients.append(real_pinned(*a, **kw))
        return rec.clients[-1]

    monkeypatch.setattr(providers, "_purge_client_cache", purge)
    monkeypatch.setattr(providers, "_own_openai_client", own)
    monkeypatch.setattr(net, "openai_client", pinned)
    monkeypatch.setattr(providers, "_own_http_handler", http)
    return rec


def _closed(client) -> bool:
    return client.is_closed() if hasattr(client, "is_closed") else client.client.is_closed


def _assert_released(clients, n: int) -> None:
    """n 个自建客户端, 个个已关; 带 api_key 的 (SDK 客户端) 已抹成空串。"""
    assert len(clients) == n, f"预期每次调用建一个自建客户端, 共 {n} 个, 实际 {len(clients)}"
    for c in clients:
        assert _closed(c), f"{type(c).__name__} 用完没关"
        assert getattr(c, "api_key", "") == "", f"{type(c).__name__} 关掉后还留着 key"


def _target(shape: str, stub, mode: str, **kw) -> dict:
    return (ks.custom_target(stub, mode, **kw) if shape == "custom"
            else ks.target_for(shape, stub, mode, **kw))


def _digests(stub) -> list[str]:
    return [d for r in stub.stats() for _h, d in r["creds"]]


# ── 扫描器自己: 埋得进去才扫得出来 ──────────────────────────────────────────

def test_scanner_finds_planted_key_in_each_kind_of_holder_and_nothing_when_removed():
    parts = ks.fresh_key_parts("plant")
    assert ks.find_key_holders(parts, collect=False) == []

    class Box:
        pass

    held = {
        "实例属性": Box(),
        "头列表里的 bytes": [(b"authorization", ("Bearer " + ks.join(parts)).encode())],
        "没被 gc 跟踪的嵌套 tuple": (("x", ks.join(parts)),),
        "dict 的键字符串": {"api_key=" + ks.join(parts): 1},
    }
    held["实例属性"].secret = "Bearer " + ks.join(parts)

    def closure():
        k = ks.join(parts)
        return lambda: k
    held["闭包"] = closure()

    class Never:
        def __await__(self):
            yield

    async def suspended():
        k = ks.join(parts)   # noqa: F841 — 挂起的协程帧里的局部变量
        await Never()
    held["挂起的协程"] = suspended()
    held["挂起的协程"].send(None)

    started, release = threading.Event(), threading.Event()

    def other_thread():
        k = ks.join(parts)   # noqa: F841 — 另一个线程正在运行的帧
        started.set()
        release.wait(30)
    t = threading.Thread(target=other_thread, daemon=True)
    t.start()
    started.wait(10)
    try:
        found = ks.find_key_holders(parts, collect=False)
        assert len(found) >= 7, found
        assert any("other_thread" in h for h in found), found   # 线程帧: 不在 gc 对象里, 单独走
        assert not any(ks.join(parts) in h for h in found)      # 描述里不带 key
    finally:
        release.set()
        t.join(10)
        held["挂起的协程"].close()
    held.clear()
    del closure, suspended, other_thread, t
    assert ks.find_key_holders(parts, collect=False) == []


def test_scanner_skips_only_the_asyncio_module_and_only_before_3_13():
    """扫描器只在 Python < 3.13 跳过 _asyncio 模块本身 (CPython 3.12 的遍历缺陷, 见 _unsafe_to_traverse);
    3.13 起一个都不跳。条件放宽 (别的对象、别的版本) 都会让这条红。"""
    import _asyncio
    import sys

    for v in [(3, 13, 0), (3, 13, 9), (3, 14, 4), (3, 15), (4, 0)]:
        assert ks._unsafe_to_traverse(v) == set(), v
    for v in [(3, 11, 9), (3, 12, 0), (3, 12, 3)]:
        assert ks._unsafe_to_traverse(v) == {id(_asyncio)}, v
    assert ks._unsafe_to_traverse() == ({id(_asyncio)} if sys.version_info < (3, 13) else set())


def test_scanner_still_finds_a_key_held_by_a_suspended_asyncio_task():
    """跳过 _asyncio 模块之后, asyncio 任务里拿着的 key 仍然找得到 (任务、协程帧都是被 gc 跟踪的对象);
    任务挂起之后再在协程里 await 一批 future (扫描时空闲链表里有东西), 再做一次会命中的扫描 (_any_holder 命中 → _slow_scan,
    连扫两次)。在 3.12.3 上去掉跳过, 这条会在扫描或之后的 gc.collect 里卡死 / 吃满内存 —— 是挂死不是断言,
    所以条件本身另由下面两条用例用断言钉住。"""
    parts = ks.fresh_key_parts("task")

    async def holder(fut):
        k = ks.join(parts)   # noqa: F841 — 挂起的任务帧里的局部变量
        await fut

    async def warm():   # 在协程里真的 await future, 才会用到 FutureIter, 用完进空闲链表 (3.12 缺陷的前提)
        for _ in range(20):
            f = loop.create_future()
            loop.call_soon(f.set_result, 1)
            await f

    loop = asyncio.new_event_loop()
    try:
        fut = loop.create_future()
        task = loop.create_task(holder(fut))
        loop.run_until_complete(asyncio.sleep(0))
        loop.run_until_complete(warm())   # 放在任务挂起之后: 挂起的任务会取走空闲链表里的那一个, 预热要在它之后
        found = ks.find_key_holders(parts, collect=False)
        assert found, "挂起的 asyncio 任务里的 key 没有被找到"
        fut.set_result(None)
        loop.run_until_complete(task)
        del task, fut
    finally:
        loop.close()
    assert ks.find_key_holders(parts, collect=True) == []


def test_both_scan_passes_leave_out_what_unsafe_to_traverse_names(monkeypatch):
    """两个调用点 (_any_holder、_slow_scan) 都不把 _unsafe_to_traverse 点名的对象交给 gc.get_referents:
    在任何 Python 版本上都假装 _asyncio 要跳过, 记下 get_referents 的每个参数, 断言它从没出现。"""
    import _asyncio

    monkeypatch.setattr(ks, "_unsafe_to_traverse", lambda version=None: {id(_asyncio)})
    passed_in: list[int] = []
    real = gc.get_referents

    def spy(*objs):
        passed_in.extend(id(o) for o in objs)
        return real(*objs)

    monkeypatch.setattr(ks.gc, "get_referents", spy)
    # 没有命中: _any_holder 必须扫完全堆 (有命中时它会提前返回, 看不到排在后面的对象)
    assert ks.find_key_holders(ks.fresh_key_parts("none"), collect=False, chains=False) == []
    assert id(_asyncio) not in passed_in, "_any_holder 把 _asyncio 模块交给了 gc.get_referents"
    parts = ks.fresh_key_parts("spy")
    holder = [ks.join(parts)]   # 有命中: 两遍扫描都会走到 (用 list: 3.12 里只装 str 的 dict 不被 gc 跟踪, 扫描器经堆看不到)
    found = ks.find_key_holders(parts, collect=False, chains=False)
    del holder
    assert found, "放好的 key 没有找到 (两遍扫描没有都走到, 这条就证明不了什么)"
    assert len(passed_in) > 1000, "get_referents 几乎没被调用: 间谍没装上"
    assert id(_asyncio) not in passed_in, "_slow_scan 把 _asyncio 模块交给了 gc.get_referents"


def test_registry_prefixes_are_the_ones_these_tests_were_written_for():
    """下面按注册表逐形状跑; 这里钉住形状集合本身, 注册表多出一种 litellm 前缀时先红在这里。"""
    assert set(ks.registry_shapes()) == {"anthropic", "openai", "gemini", "deepseek"}


# ── 每种形状 x 三条调用路径: 成功 ──────────────────────────────────────────

@pytest.mark.parametrize("shape", SHAPES)
def test_success_on_every_call_path_leaves_no_holder(shape, stub, spy):
    parts = ks.fresh_key_parts(shape)

    async def go():
        stub.reset()
        assert await asyncio.to_thread(ks.run_sync, parts, _target(shape, stub, "ok"), stub=stub) == "ok"
        assert await ks.run_async(parts, _target(shape, stub, "ok"), stream=False, stub=stub) == "ok"
        assert await ks.run_async(parts, _target(shape, stub, "ok"), stream=True, stub=stub) == "ok"
        seen = _digests(stub)
        await ks.run_product_sweep()
        return seen, ks.find_key_holders(parts, collect=False)

    seen, left = asyncio.run(go())
    assert seen == [ks.sha(parts)] * 3, "三次调用应各带着这把 key 打到上游一次"
    assert left == [], "调用结束并清扫后仍有对象持有 key:\n" + "\n".join(left)
    assert ks.litellm_client_cache_hits(parts) == []
    # 缓存干净是因为没进去, 不是兜底清除事后清掉的 (拿掉自建客户端 => 这里红)
    assert len(spy.purged) == 3 and set(spy.purged) == {0}, spy.purged
    _assert_released(spy.clients, 3)
    assert {type(c).__name__ for c in spy.clients} == (
        {"OpenAI", "AsyncOpenAI"} if shape in ("openai", "custom") else {"HTTPHandler", "AsyncHTTPHandler"})
    assert type(litellm.error_logs) is providers._NoStore and len(litellm.error_logs) == 0


# ── 每种形状: 上游报错 / 断流 / 访客断开 / 被取消 ──────────────────────────
# (调用方看到的结局, 上游被打次数) —— 字面值, 取自修正前的实测 (survey_before_fix.md): 修正不改变重试行为。
_E401 = {"anthropic": 2, "openai": 2, "gemini": 2, "deepseek": 2, "custom": 1}
_E500_SYNC = {"anthropic": 2, "openai": 3, "gemini": 2, "deepseek": 2, "custom": 1}
_E500_STREAM = {"anthropic": ("InternalServerError", 2), "openai": ("InternalServerError", 3),
                "gemini": ("refusal:byok_provider_error", 1), "deepseek": ("InternalServerError", 2),
                "custom": ("InternalServerError", 1)}
_CUT_STREAM = {"anthropic": "ok", "openai": "ok", "gemini": "ok", "deepseek": "ok",
               "custom": "refusal:byok_provider_error"}


@pytest.mark.parametrize("shape", SHAPES)
def test_failed_and_cancelled_calls_leave_no_holder(shape, stub, spy):
    parts = ks.fresh_key_parts(shape)
    got: dict[str, tuple] = {}

    async def step(name, coro):
        stub.reset()
        out = await coro
        await ks.settle(0.05)
        got[name] = (out, len(stub.stats()))

    async def go():
        t = lambda mode: _target(shape, stub, mode)   # noqa: E731
        await step("同步 401", asyncio.to_thread(ks.run_sync, parts, t("e401"), stub=stub))
        await step("同步 500", asyncio.to_thread(ks.run_sync, parts, t("e500"), stub=stub))
        await step("异步 401", ks.run_async(parts, t("e401"), stream=False, stub=stub))
        await step("流式 500", ks.run_async(parts, t("e500"), stream=True, stub=stub))
        await step("流式 中途断流", ks.run_async(parts, t("cut"), stream=True, stub=stub))
        await step("流式 读一段后关流", ks.run_async(parts, t("stall"), stream=True, read=1, stub=stub))
        await step("流式 读流途中被取消",
                   ks.run_async(parts, t("stall"), stream=True, cancel_after=0.3, stub=stub))
        await step("流式 开流途中被取消",
                   ks.run_async(parts, t("slow"), stream=True, cancel_after=0.15, stub=stub))
        await step("异步 等回应时被取消",
                   ks.run_async(parts, t("slow"), stream=False, cancel_after=0.15, stub=stub))
        await ks.run_product_sweep()
        return ks.find_key_holders(parts, collect=False)

    left = asyncio.run(go())
    assert got == {
        "同步 401": ("refusal:byok_key_invalid", _E401[shape]),
        "同步 500": ("refusal:byok_provider_error", _E500_SYNC[shape]),
        "异步 401": ("refusal:byok_key_invalid", _E401[shape]),
        "流式 500": _E500_STREAM[shape],
        "流式 中途断流": (_CUT_STREAM[shape], 1),
        "流式 读一段后关流": ("closed_early", 1),
        "流式 读流途中被取消": ("cancelled", 1),
        "流式 开流途中被取消": ("cancelled", 1),
        "异步 等回应时被取消": ("cancelled", 1),
    }
    assert left == [], "失败 / 取消的调用结束并清扫后仍有对象持有 key:\n" + "\n".join(left)
    assert ks.litellm_client_cache_hits(parts) == []
    assert len(spy.purged) == 9 and set(spy.purged) == {0}, spy.purged
    _assert_released(spy.clients, 9)   # 含开流途中被取消、读流途中被取消的那几个


@pytest.mark.parametrize("shape", ["openai", "anthropic"])
def test_timeout_leaves_no_holder_and_retries_as_before(shape, stub, spy):
    parts = ks.fresh_key_parts(shape)

    async def go():
        stub.reset()
        out = await ks.run_async(parts, _target(shape, stub, "slow", timeout=0.6), stream=True, stub=stub)
        hits = len(stub.stats())
        await ks.run_product_sweep()
        return out, hits, ks.find_key_holders(parts, collect=False)

    out, hits, left = asyncio.run(go())
    assert (out, hits) == ("Timeout", {"openai": 3, "anthropic": 2}[shape])
    assert left == [], "\n".join(left)


@pytest.mark.parametrize("shape", ["openai", "anthropic"])
def test_cancelled_the_way_starlette_cancels_still_closes_the_client(shape, stub, spy):
    """访客断开时 Starlette 用 anyio 的取消域取消请求: 真链路上客户端照样关掉、key 照样不留。
    (「关闭步骤屏蔽取消」本身由 test_closing_runs_to_the_end_inside_a_cancelled_anyio_scope 钉:
    真客户端关闭时往往不挂起, 这条用例分辨不出有没有屏蔽 —— 变异 M07 实测如此。)"""
    import anyio

    parts = ks.fresh_key_parts(shape)

    async def go():
        ctx = ks.make_ctx(parts, _target(shape, stub, "stall"))
        with anyio.move_on_after(0.3) as scope:
            resp = await outbound.acompletion(ctx, "answer", None, model="m",
                                              messages=list(ks.MESSAGES), stream=True)
            async for _ in resp:
                pass
        del ctx
        assert scope.cancelled_caught
        await ks.run_product_sweep()
        return ks.find_key_holders(parts, collect=False)

    left = asyncio.run(go())
    _assert_released(spy.clients, 1)
    assert left == [], "\n".join(left)


class _SlowToClose:
    """close / aclose 要真的等一会儿 (挂起一次) 才完成的假对象。"""

    def __init__(self, delay: float):
        self.delay, self.closed, self.api_key = delay, False, "k" * 24

    async def close(self):
        await asyncio.sleep(self.delay)
        self.closed = True

    aclose = close


@pytest.mark.parametrize("which", ["client", "provider_stream"])
def test_closing_runs_to_the_end_inside_a_cancelled_anyio_scope(which):
    """Starlette 取消请求后, 取消域里每个真正挂起的 await 都会再被取消一次: 关闭步骤要屏蔽取消才能做完。
    (真客户端在当前依赖版本下关闭时往往不挂起, 所以用一个关闭时一定会挂起的假对象来钉这一条。)"""
    import anyio

    async def go():
        obj = _SlowToClose(0.05)
        with anyio.move_on_after(0.05) as scope:
            try:
                await asyncio.sleep(5)
            finally:
                if which == "client":
                    await providers._release_async(obj, "k" * 24)
                else:
                    await providers._close_provider_stream((obj, None))
        return obj, scope.cancelled_caught

    obj, cancelled = asyncio.run(go())
    assert cancelled, "取消域没有触发: 这条用例没在测它要测的情况"
    assert obj.closed, "被取消的请求里, 关闭步骤没做完"


@pytest.mark.parametrize("which", ["client", "provider_stream"])
def test_closing_is_bounded_when_the_other_side_never_finishes(which, monkeypatch):
    """屏蔽了取消的等待谁也取消不了: 给它一个上限, 关不掉也要往下走 (key 照样抹掉)。"""
    monkeypatch.setattr(providers, "_CLOSE_TIMEOUT_S", 0.1)

    async def go():
        obj = _SlowToClose(3600)
        t0 = time.monotonic()
        coro = (providers._release_async(obj, "k" * 24) if which == "client"
                else providers._close_provider_stream((obj, None)))
        await asyncio.wait_for(coro, 3)        # 没有上限的话在这里超时 (而不是把测试挂死)
        return obj, time.monotonic() - t0

    obj, took = asyncio.run(go())
    assert 0.1 <= took < 1.5, took
    assert not obj.closed
    if which == "client":
        assert obj.api_key == "", "关不掉的客户端上 key 也要抹掉"


def test_provider_stream_parts_only_ever_returns_this_calls_own_response():
    """从 litellm 流包装的内部取对象去关: 只认异步生成器和 httpx.Response。别的东西 (比如共用的
    http 客户端, 它也有 aclose) 即使出现在那些位置上也不碰。"""
    import httpx

    shared = httpx.AsyncClient()          # 假想: 以后某个形状的迭代器把共用客户端放在 response 上
    closed = []

    class NotAGenerator:
        async def aclose(self):
            closed.append("gen")

    async def lines(self):                # 生成器的 self 是共用客户端 (而不是响应)
        yield self

    async def go():
        agen = lines(shared)
        await agen.__anext__()
        cases = [
            SimpleNamespace(completion_stream=SimpleNamespace(response=shared, _iterator=NotAGenerator())),
            SimpleNamespace(completion_stream=SimpleNamespace(streaming_response=agen)),
            SimpleNamespace(completion_stream=None),
            object(),
        ]
        out = [providers._provider_stream_parts(c) for c in cases]
        for parts in out:
            await providers._close_provider_stream(parts)
        still_open = not shared.is_closed
        await agen.aclose()
        await shared.aclose()
        return out, still_open

    out, still_open = asyncio.run(go())
    assert [(type(g).__name__, r) for g, r in out] == [
        ("NoneType", None), ("async_generator", None), ("NoneType", None), ("NoneType", None)]
    assert still_open, "把不属于本次调用的共用客户端关掉了"
    assert closed == []


def test_stream_opened_then_dropped_without_reading_still_forgets_the_key(stub, spy):
    """没启动过的异步生成器, 它的 finally 永远不会跑: 靠 weakref.finalize 兜住。"""
    parts = ks.fresh_key_parts("drop")

    async def go():
        ctx = ks.make_ctx(parts, _target("openai", stub, "ok"))
        s = await outbound.acompletion(ctx, "answer", None, model="m", messages=list(ks.MESSAGES),
                                       stream=True)
        del s, ctx
        await ks.run_product_sweep()
        return ks.find_key_holders(parts, collect=False)

    left = asyncio.run(go())
    _assert_released(spy.clients, 1)   # 终结器里没法 await: key 当场抹掉, 关闭投回事件循环去做
    assert left == [], "\n".join(left)


# ── 第 4 层单独看: 没有清扫就有残留 (扫描器在真实链路上的阳性对照) ──────────

def test_without_the_sweep_a_failed_call_leaves_garbage_holding_the_key(stub):
    parts = ks.fresh_key_parts("ctrl")

    async def go():
        assert await ks.run_async(parts, _target("anthropic", stub, "e401"), stream=False,
                                  stub=stub) == "refusal:byok_key_invalid"
        await ks.settle(0.3)
        before = ks.find_key_holders(parts, collect=False, chains=False)   # 清扫还按着 (3600 秒)
        await ks.run_product_sweep()
        return before, ks.find_key_holders(parts, collect=False)

    before, after = asyncio.run(go())
    assert len(before) >= 5, f"预期失败调用留下一串只靠循环引用吊着的对象, 实际 {len(before)} 处"
    assert after == [], "\n".join(after)


@pytest.mark.parametrize("shape", SHAPES)
def test_abandoned_stream_is_closed_for_good_not_left_to_finalizers(shape, stub, spy, monkeypatch):
    """访客断开时被弃的上游流: 响应和读它的生成器由我们显式关掉。只靠回收器的话要连着好几轮回收
    (每轮只推进终结器链的一环), aiohttp 还会报「Unclosed connection」。所以这里只给一轮清扫。"""
    monkeypatch.setattr(providers, "_SWEEP_ROUNDS", 1)
    parts = ks.fresh_key_parts(shape)
    complaints: list = []

    async def go():
        asyncio.get_running_loop().set_exception_handler(
            lambda _loop, context: complaints.append(context.get("message")))
        assert await ks.run_async(parts, _target(shape, stub, "stall"), stream=True, read=1,
                                  stub=stub) == "closed_early"
        assert await ks.run_async(parts, _target(shape, stub, "stall"), stream=True, cancel_after=0.3,
                                  stub=stub) == "cancelled"
        await ks.run_product_sweep()
        left = ks.find_key_holders(parts, collect=False)
        gc.collect()                 # 还有没关的连接的话, 这里回收时 aiohttp 会报
        await asyncio.sleep(0.05)
        return left

    left = asyncio.run(go())
    assert left == [], "\n".join(left)
    assert complaints == [], f"事件循环收到了没关干净的报告: {complaints}"
    _assert_released(spy.clients, 2)


# ── 第 2 层单独看: 注册表外、litellm 走 SDK 客户端的前缀 ───────────────────

def test_backstop_purges_sdk_cache_for_a_prefix_the_own_client_does_not_cover(stub, spy):
    """moonshot/ 前缀 litellm 也走 OpenAI SDK 客户端 (并缓存), 但 with_client 只认 openai/。
    运营方用 provider_registry_path 换注册表时可能出现这种前缀: 兜底清除负责它。"""
    parts = ks.fresh_key_parts("back")
    target = {**_target("openai", stub, "ok"), "model": "moonshot/kimi-k3"}
    during: list = []

    async def go():
        assert await asyncio.to_thread(ks.run_sync, parts, target, stub=stub) == "ok"
        during.append(spy.purged[-1])
        assert await ks.run_async(parts, target, stream=True, stub=stub) == "ok"
        during.append(spy.purged[-1])
        await ks.run_product_sweep()
        return ks.find_key_holders(parts, collect=False)

    left = asyncio.run(go())
    assert spy.clients == [], "这个前缀不该走自建客户端 (否则本用例测不到兜底)"
    assert all(n >= 1 for n in during), f"兜底清除没有命中: {during} (前提变了: 该前缀不再进缓存?)"
    assert ks.litellm_client_cache_hits(parts) == []
    assert left == [], "\n".join(left)


@pytest.mark.parametrize("short", ["a", "sk-", "=", ",", "api_key", "0"])
def test_purge_with_a_short_key_does_not_touch_other_entries(short):
    """key 的形状只限长度和可打印: 一个字母也能走到这里。按子串匹配的话它会把缓存里所有客户端
    (包括服务端 key 的) 都清掉。"""
    cache = litellm.in_memory_llm_clients_cache
    server = ks.fresh_key_parts("srv")
    keys = [f"hashed_api_key=0a1b,is_async=True,api_key={ks.join(server)},timeout=600.0,max_retries=2",
            "async_httpx_clientssl_verify_Noneanthropic"]
    for k in keys:
        cache.set_cache(key=k, value=SimpleNamespace(api_key=ks.join(server)), ttl=3600)
    # 像 litellm 那样: 缓存的值是带 api_key 的客户端 (key 里有逗号时键字符串拆不出来, 靠值认)
    cache.set_cache(key=f"is_async=False,api_key={short},timeout=1", value=SimpleNamespace(api_key=short),
                    ttl=3600)
    try:
        n = providers._purge_client_cache(short)
        assert n == 1, f"应当只清掉它自己的那一项, 实际清掉 {n} 项"
        assert len([k for k in cache.cache_dict if ks.join(server) in k or "anthropic" in k]) == 2, (
            "别的缓存项被短 key 误删")
    finally:
        providers._purge_client_cache(ks.join(server))
        for k in list(cache.cache_dict):
            if k.startswith("async_httpx_clientssl_verify_Noneanthropic"):
                cache.cache_dict.pop(k, None)
                cache.ttl_dict.pop(k, None)


def test_purge_removes_all_three_places_and_leaves_other_entries_alone():
    cache = litellm.in_memory_llm_clients_cache
    parts, other = ks.fresh_key_parts("p3"), ks.fresh_key_parts("oth")
    cache.set_cache(key="is_async=True,api_key=" + ks.join(parts) + ",x=1", value=object(), ttl=3600)
    cache.set_cache(key="hashed-only", value=SimpleNamespace(api_key=ks.join(parts)), ttl=3600)
    cache.set_cache(key="api_key=" + ks.join(other), value=object(), ttl=3600)
    try:
        assert len(ks.litellm_client_cache_hits(parts)) == 4   # 键 + ttl + 堆 (第一项), 值 (第二项)
        assert providers._purge_client_cache(ks.join(parts)) == 2
        assert ks.litellm_client_cache_hits(parts) == []
        assert len(ks.litellm_client_cache_hits(other)) == 3, "别人的缓存项被误删"
        assert providers._purge_client_cache(ks.join(parts)) == 0
    finally:
        providers._purge_client_cache(ks.join(other))


# ── 服务端 key 的路径: 行为不变 ───────────────────────────────────────────

def test_server_key_call_keeps_litellm_defaults_no_sweep_no_own_client(stub, spy):
    """没带自带 key 的调用: litellm 照旧缓存客户端、照旧写 error_logs, 不排清扫、不建自建客户端。"""
    server_parts = ks.fresh_key_parts("srv")
    logs = litellm.error_logs
    ctx = RequestContext(endpoint="ask", tier="private", model="default")
    resp = outbound.completion(ctx, "answer", None, model="openai/gpt-5.5", api_key=ks.join(server_parts),
                               api_base=f"{stub.base}/ok/v1", messages=list(ks.MESSAGES))
    try:
        assert resp.choices[0].message.content == "hello world"
        assert litellm.error_logs is logs and type(logs) is dict and "PRE_CALL" in logs
        assert len(ks.litellm_client_cache_hits(server_parts)) == 4   # 连接复用还在
        assert providers._sweep_timer is None
        assert spy.clients == [] and spy.purged == []
    finally:
        logs.clear()
        providers._purge_client_cache(ks.join(server_parts))   # 收拾本用例自己留下的缓存项


# ── 清扫的定时逻辑 ────────────────────────────────────────────────────────

@pytest.fixture
def fake_gc(monkeypatch):
    calls: list[tuple[float, int]] = []
    monkeypatch.setattr(providers, "gc", SimpleNamespace(
        collect=lambda: calls.append((time.monotonic(), threading.get_ident()))))
    monkeypatch.setattr(providers, "SWEEP_DELAY_S", 0.15)
    return calls


def _wait_sweeps_done(timeout: float = 10.0) -> None:
    end = time.monotonic() + timeout
    while providers._sweep_timer is not None:
        assert time.monotonic() < end, "清扫定时没有跑完"
        time.sleep(0.02)
    time.sleep(0.1)


def test_sweep_defaults():
    """间隔的默认值: 每条用例都把它调短 / 拉长了 (retention_env), 所以从源码读。"""
    from pathlib import Path

    src = Path(providers.__file__).read_text(encoding="utf-8")
    assert "\nSWEEP_DELAY_S = 2.0 " in src
    assert providers._SWEEP_ROUNDS == 2


def test_one_schedule_gives_two_collections_a_delay_apart(fake_gc):
    t0 = time.monotonic()
    providers._schedule_sweep()
    _wait_sweeps_done()
    assert len(fake_gc) == 2, fake_gc
    assert fake_gc[0][0] - t0 >= 0.15 and fake_gc[1][0] - fake_gc[0][0] >= 0.15


def test_burst_of_schedules_is_one_series_never_one_collection_each(fake_gc):
    for _ in range(50):
        providers._schedule_sweep()
    _wait_sweeps_done()
    assert len(fake_gc) == 3, fake_gc   # 定时没到时再来的调用只把这一串延长一轮
    gaps = [b[0] - a[0] for a, b in zip(fake_gc, fake_gc[1:], strict=False)]
    assert all(g >= 0.15 for g in gaps), gaps


def test_collection_runs_on_the_event_loop_thread_when_one_was_seen(fake_gc):
    async def go():
        providers._schedule_sweep()
        end = asyncio.get_running_loop().time() + 10
        while len(fake_gc) < 2:
            assert asyncio.get_running_loop().time() < end
            await asyncio.sleep(0.02)
        return threading.get_ident()

    loop_thread = asyncio.run(go())
    assert {tid for _t, tid in fake_gc} == {loop_thread}


def test_collection_falls_back_to_the_timer_thread_without_a_live_loop(fake_gc):
    asyncio.run(asyncio.sleep(0))            # 一个已经关掉的事件循环
    dead = asyncio.new_event_loop()
    dead.close()
    providers._sweep_loop = dead
    providers._schedule_sweep()
    _wait_sweeps_done()
    assert len(fake_gc) == 2 and threading.get_ident() not in {tid for _t, tid in fake_gc}


# ── 请求级: 带 key 的请求一进来就挂上的两个触发点 ───────────────────────────

def _request(headers: dict, **settings):
    return SimpleNamespace(headers=headers,
                           app=SimpleNamespace(state=SimpleNamespace(settings=SimpleNamespace(**settings))))


def test_credentials_from_installs_no_store_before_the_requests_first_call():
    """本请求里先于 BYOK 调用的服务端 key 调用 (检索 / 路由) 若失败, 异常连着请求上下文: 也不许进 error_logs。"""
    parts = ks.fresh_key_parts("cred")
    assert type(litellm.error_logs) is dict
    creds = providers.credentials_from(_request({providers.BYOK_KEY_HEADER: ks.join(parts)},
                                                byok_enabled=True))
    assert creds is not None
    assert type(litellm.error_logs) is providers._NoStore, "带 key 的请求进来后 error_logs 仍会存"


def test_request_ended_blanks_the_context_one_delay_later_not_at_once(monkeypatch):
    """请求结束时不立刻抹: 还在往外抛的异常稍后才打日志, 日志脱敏要从 ctx 上取那把 key 做精确匹配。"""
    monkeypatch.setattr(providers, "SWEEP_DELAY_S", 0.2)
    parts = ks.fresh_key_parts("ended")
    ctx = RequestContext(endpoint="ask", request=object(), credentials=Credentials(api_key=ks.join(parts)))
    free = RequestContext(endpoint="ask", request=object())
    providers.request_ended(ctx)
    providers.request_ended(free)
    providers.request_ended(None)
    assert ctx.credentials is not None and ctx.request is not None
    assert [c for _t, c in providers._ended] == [ctx], "没带 key 的请求不登记"
    _wait_sweeps_done()
    assert ctx.credentials is None and ctx.request is None
    assert free.request is not None
    assert providers._ended == []
    assert ks.find_key_holders(parts, collect=False) == []


def test_request_without_a_key_touches_nothing():
    logs = litellm.error_logs
    for req in (_request({}, byok_enabled=True),
                _request({providers.BYOK_KEY_HEADER: "k" * 20}, byok_enabled=False)):   # BYOK 关着
        assert providers.credentials_from(req) is None
    assert litellm.error_logs is logs and type(logs) is dict
    assert providers._sweep_timer is None


# ── 请求级: 真路由 + 真 litellm (只对 BYOK 调用) + 假上游 ───────────────────

@pytest.fixture
def real_wire(harness, tier, stub, monkeypatch):  # noqa: F811
    """harness 把 litellm.completion / acompletion 换成了假的: 换回真的, 注册表预设的官方地址改指假上游的
    seq 结局 (用 stub.script 逐请求定结局)。服务端 key 的调用仍走 harness 的假 Router / 假 embedding。"""
    monkeypatch.setattr(litellm, "completion", _REAL[0])
    monkeypatch.setattr(litellm, "acompletion", _REAL[1])
    reg = provider_registry.load()

    def to_stub(p):
        if p.api_base is None:
            return p
        return dataclasses.replace(p, api_base=f"{stub.base}/seq{urlsplit(p.api_base).path.rstrip('/')}")

    patched = dataclasses.replace(reg, providers=tuple(to_stub(p) for p in reg.providers))
    monkeypatch.setattr(provider_registry, "for_settings", lambda s: patched)
    client, rec, router = harness
    stub.reset()
    # 日志走线上的处理链 (main.py: 先脱敏、异常不带帧局部变量)。structlog 的默认配置会用 rich 把每一帧的
    # 局部变量 (含 api_key) 打出来, 还留在 rich 的字符宽度缓存里 —— 那不是线上的配置。
    import structlog

    import server.main as main_mod

    buf = io.StringIO()
    old = structlog.get_config()
    structlog.configure(processors=main_mod.LOG_PROCESSORS,
                        logger_factory=structlog.PrintLoggerFactory(buf),
                        cache_logger_on_first_use=False)
    yield SimpleNamespace(client=client, rec=rec, router=router, tier=tier, stub=stub, log=buf)
    structlog.configure(**old)


def _post(w, path: str, body: dict, parts=None) -> tuple[int, str]:
    """只返回 (状态码, 响应文本): 测试自己不留住带着 key 的请求 / 响应对象。"""
    headers = {providers.BYOK_KEY_HEADER: ks.join(parts)} if parts is not None else {}
    r = w.client.post(path, json=body, headers=headers)
    out = (r.status_code, r.text)
    del r, headers
    w.rec.calls.clear()
    if parts is not None:   # 请求一结束就该排好清扫 (下面 _swept_holders 自己也会排, 所以在这里钉)
        assert providers._sweep_timer is not None, "带 key 的请求结束后没有排清扫"
    return out


def _events(text: str) -> list[tuple[str, dict]]:
    out = []
    for block in text.strip().split("\n\n"):
        lines = block.split("\n")
        out.append((lines[0][len("event: "):], json.loads(lines[1][len("data: "):])))
    return out


def _swept_holders(w, parts) -> list[str]:
    """清扫后的全堆扫描; 顺带查这次请求的日志里没有 key。"""
    assert ks.join(parts) not in w.log.getvalue(), "key 被写进了日志"
    asyncio.run(ks.run_product_sweep())
    return ks.find_key_holders(parts, collect=False)


def test_request_refused_before_any_byok_call_leaves_no_holder(real_wire):
    """provider 没给: check_model 就拒了, 一次 BYOK 调用都没有 —— 清扫靠 credentials_from 排。"""
    real_wire.tier(byok_enabled=True)
    parts = ks.fresh_key_parts("refuse")
    status, text = _post(real_wire, "/api/ask", {"question": "q", "corpus": "cdisc"}, parts)
    assert status == 400 and json.loads(text)["detail"]["code"] == "provider_required"
    assert real_wire.stub.stats() == []
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)


def test_ask_success_through_the_router_leaves_no_holder(real_wire, spy):
    real_wire.tier(byok_enabled=True)
    parts = ks.fresh_key_parts("ask")
    status, text = _post(real_wire, "/api/ask", {"question": "What is AETERM?", "corpus": "cdisc",
                                                 "provider": "qwen", "model": "qwen3-max"}, parts)
    assert status == 200 and json.loads(text)["answer"] == "hello world"
    assert _digests(real_wire.stub) == [ks.sha(parts)]
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)
    _assert_released(spy.clients, 1)
    assert set(spy.purged) == {0}


def test_ask_stream_success_on_the_public_tier_leaves_no_holder(real_wire, tmp_path):
    real_wire.tier(instance="public", quota_db_path=str(tmp_path / "quota.sqlite"))
    parts = ks.fresh_key_parts("pub")
    status, text = _post(real_wire, "/api/ask_stream", {
        "question": "Define AETERM", "corpus": "cdisc", "provider": "anthropic",
        "model": "claude-sonnet-5-5"}, parts)
    ev = _events(text)
    assert status == 200 and ev[-1][0] == "done", text[-300:]
    assert _digests(real_wire.stub) == [ks.sha(parts)]
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)


def test_ask_stream_upstream_401_leaves_no_holder(real_wire):
    real_wire.tier(byok_enabled=True)
    real_wire.stub.script(["e401"] * 4)
    parts = ks.fresh_key_parts("s401")
    _status, text = _post(real_wire, "/api/ask_stream", {
        "question": "q", "corpus": "cdisc", "provider": "deepseek", "model": "deepseek-v4-pro"}, parts)
    ev = _events(text)
    assert ev[-1][0] == "error" and ev[-1][1]["code"] == "byok_key_invalid"
    assert ks.join(parts) not in text
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)


def test_continue_round_failure_on_both_endpoints_leaves_no_holder(real_wire):
    """续写轮失败: 原始异常交还给路由, 不翻成拒绝 (/api/ask 保住已有正文并带异常打日志; /api/ask_stream
    以 error 事件收尾) —— 这条路上的异常对象同样不能留。"""
    real_wire.tier(byok_enabled=True)
    parts = ks.fresh_key_parts("cont")
    body = {"question": "q", "corpus": "cdisc", "provider": "openai", "model": "gpt-5.5"}

    real_wire.stub.script(["trunc", *["e500"] * 3])
    status, text = _post(real_wire, "/api/ask", body, parts)
    ans = json.loads(text)
    assert status == 200 and ans["truncated"] is True and ans["continue_error"] == "InternalServerError"
    assert ans["answer"] == "hello world"
    assert "continue_round_failed" in real_wire.log.getvalue() and "Traceback" in real_wire.log.getvalue()

    # 流式: 续写轮开流失败 (3 次) 后路由去掉 stream_options 再开一次 (又 3 次), 都失败才以 error 收尾
    real_wire.stub.script(["trunc", *["e500"] * 6])
    _status, text = _post(real_wire, "/api/ask_stream", body, parts)
    ev = _events(text)
    assert [e for e, _d in ev if e != "sources"] == ["token", "token", "continue", "error"]
    assert ev[-1][1] == {"code": "stream_failed", "message": "LLM stream failed"}
    assert [r["mode"] for r in real_wire.stub.stats()] == ["trunc", *["e500"] * 3, "trunc", *["e500"] * 6]
    assert ks.join(parts) not in text
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)


def test_narrow_retry_after_open_failure_leaves_no_holder(real_wire):
    """带 stream_options 的开流失败: 原始异常交还路由, 路由带 exc_info 打日志后去掉 stream_options 重开。"""
    real_wire.tier(byok_enabled=True)
    real_wire.stub.script([*["e500"] * 3, "ok"])   # openai 形: 首次开流连同重试共打 3 次
    parts = ks.fresh_key_parts("narrow")
    _status, text = _post(real_wire, "/api/ask_stream", {
        "question": "q", "corpus": "cdisc", "provider": "openai", "model": "gpt-5.5"}, parts)
    ev = _events(text)
    assert ev[-1][0] == "done", text[-300:]
    assert [r["mode"] for r in real_wire.stub.stats()] == ["e500", "e500", "e500", "ok"]
    assert "stream_options_unsupported_retry_without" in real_wire.log.getvalue()
    assert "Traceback" in real_wire.log.getvalue()          # 这条路确实带着异常打了日志
    left = _swept_holders(real_wire, parts)
    assert left == [], "\n".join(left)


def test_context_captured_by_something_long_lived_no_longer_leads_to_the_key(real_wire, monkeypatch):
    """请求期间建的定时器 / 任务会把当时的 contextvars.Context 抓住 (实测: litellm 共用的 aiohttp
    连接池清理定时器)。这里用检索时取一份上下文副本来模拟「活得比请求久的东西」: 请求结束并清扫后,
    副本里的 RequestContext 还在, 但已经拿不到 key 和请求头。"""
    real_wire.tier(byok_enabled=True)
    captured: list[contextvars.Context] = []
    fake_embedding = litellm.embedding

    def embedding(**kw):
        captured.append(contextvars.copy_context())
        return fake_embedding(**kw)

    monkeypatch.setattr(litellm, "embedding", embedding)
    parts = ks.fresh_key_parts("ctxvar")
    status, _text = _post(real_wire, "/api/ask_stream", {
        "question": "Define AETERM", "corpus": "cdisc", "provider": "anthropic",
        "model": "claude-sonnet-5-5"}, parts)
    assert status == 200 and captured
    ctx = captured[0].get(request_context._CURRENT)
    assert isinstance(ctx, RequestContext) and ctx.endpoint == "ask_stream"
    left = _swept_holders(real_wire, parts)
    assert ctx.credentials is None and ctx.request is None, "请求结束并清扫后上下文里还留着 key / 请求"
    assert left == [], "\n".join(left)


def test_a_round_that_fires_right_after_the_request_ended_does_not_blank_it_yet(fake_gc):
    """别的请求排下的清扫可能在本请求刚结束时就到点: 这一轮不抹 (日志脱敏还要用), 留给下一轮。"""
    parts = ks.fresh_key_parts("early")
    ctx = RequestContext(endpoint="ask", request=object(), credentials=Credentials(api_key=ks.join(parts)))
    providers._schedule_sweep()                 # 别的请求排的, 0.15 秒后到点
    time.sleep(0.1)
    providers.request_ended(ctx)                # 本请求此刻结束
    end = time.monotonic() + 5
    while not fake_gc:
        assert time.monotonic() < end
        time.sleep(0.005)
    assert ctx.credentials is not None and ctx.request is not None, "刚结束 0.05 秒就被抹了"
    _wait_sweeps_done()
    assert ctx.credentials is None and ctx.request is None
    assert len(fake_gc) == 3


# ── 最外层中间件: 带过 key 头的请求, 不管落到哪, 结束后都清扫 ─────────────────

def _mini_app():
    from starlette.applications import Starlette
    from starlette.responses import PlainTextResponse
    from starlette.routing import Route
    from starlette.testclient import TestClient

    async def ok(request):
        return PlainTextResponse("ok")

    async def boom(request):
        raise RuntimeError("boom")

    app = Starlette(routes=[Route("/ok", ok), Route("/boom", boom)])
    app.add_middleware(providers.ForgetKeyMiddleware)
    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(("path", "status"), [("/ok", 200), ("/nowhere", 404), ("/boom", 500)])
def test_middleware_schedules_a_sweep_after_any_request_that_carried_the_key(path, status):
    client = _mini_app()
    assert client.get(path).status_code == status
    assert providers._sweep_timer is None and type(litellm.error_logs) is dict, "没带 key 头的请求不该触发"
    parts = ks.fresh_key_parts("mw")
    r = client.get(path, headers={providers.BYOK_KEY_HEADER.upper(): ks.join(parts)})   # 头名大小写不敏感
    assert r.status_code == status
    del r
    assert providers._sweep_timer is not None, f"带 key 头的 {status} 请求结束后没有排清扫"
    assert type(litellm.error_logs) is providers._NoStore


def test_real_uvicorn_keep_alive_connection_does_not_keep_the_header():
    """uvicorn 的连接对象在请求结束后还留着上一个请求的头 (和 scope["headers"] 是同一个 list), 直到同一条
    连接上来了下一个请求或空闲超时 (默认 5 秒)。它是活对象, 清扫回收不了: 中间件在请求结束时把 key 头
    从这个 list 里原地拿掉。真 uvicorn + 一条不关的连接, 响应一收完就扫。"""
    import socket

    import uvicorn
    from starlette.applications import Starlette
    from starlette.responses import PlainTextResponse
    from starlette.routing import Route

    async def ok(request):
        # 像真接口那样读请求头: Starlette 第一次读头时会把 scope["headers"] 换成一份拷贝,
        # 之后 scope 里的 list 就不再是 uvicorn 连接对象上的那一个 (端到端实测发现)
        assert request.headers.get(providers.BYOK_KEY_HEADER)
        return PlainTextResponse("ok")

    app = Starlette(routes=[Route("/ok", ok)])
    app.add_middleware(providers.ForgetKeyMiddleware)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off", timeout_keep_alive=30))
    t = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    t.start()
    parts = ks.fresh_key_parts("keepalive")
    client = None
    try:
        end = time.monotonic() + 10
        while not server.started:
            assert time.monotonic() < end, "uvicorn 没起来"
            time.sleep(0.02)
        client = socket.create_connection(("127.0.0.1", port), timeout=10)
        client.sendall(b"GET /ok HTTP/1.1\r\nHost: x\r\n" + providers.BYOK_KEY_HEADER.encode() + b": "
                       + ks.join(parts).encode() + b"\r\n\r\n")
        buf = b""
        while not buf.endswith(b"ok"):
            chunk = client.recv(4096)
            assert chunk, buf
            buf += chunk
        assert buf.startswith(b"HTTP/1.1 200")
        del buf, chunk
        time.sleep(0.2)
        assert len(server.server_state.connections) == 1, "连接应当还开着 (keep-alive)"
        gc.collect()   # 这条用例只看活对象: 循环垃圾先收掉 (清扫的事, 别的用例钉)
        left = ks.find_key_holders(parts, collect=False)
        assert left == [], "连接还开着, 请求头里的 key 还在:\n" + "\n".join(left)
    finally:
        if client is not None:
            client.close()
        server.should_exit = True
        t.join(15)
        sock.close()


def test_install_security_puts_the_middleware_outermost_on_every_instance():
    from fastapi import FastAPI

    from server.auth import install_security
    from server.config import Settings

    for kw in ({}, {"security_headers_enabled": False}, {"rate_limit_enabled": True}):
        app = FastAPI()
        install_security(app, Settings(**kw))
        assert app.user_middleware[0].cls is providers.ForgetKeyMiddleware, (
            f"{kw}: 最外层是 {app.user_middleware[0].cls.__name__}")


def test_real_public_app_stack_keyed_422_is_swept_and_free_question_is_not(pub):  # noqa: F811
    """create_app(公开档) 的完整中间件栈: 请求体不合法 (422, 走不到接口, 也就走不到 credentials_from /
    request_ended) 的带 key 请求照样排清扫; 免费题照常回答, 不触发任何一层。"""
    client, router, _s = pub()
    logs = litellm.error_logs
    router.ask_script = [_resp("Answer [Source: x].")]
    r = client.post("/api/ask", json={"question": "What is AETERM?", "model": PUB_MODEL})
    assert r.status_code == 200 and r.json()["answer"] == "Answer [Source: x].", r.text
    assert providers._sweep_timer is None and providers._ended == []
    assert litellm.error_logs is logs and type(logs) is dict

    parts = ks.fresh_key_parts("422")
    r = client.post("/api/ask", json={"question": 123, "nope": True},
                    headers={providers.BYOK_KEY_HEADER: ks.join(parts)})
    assert r.status_code == 422
    del r
    assert providers._sweep_timer is not None, "走不到接口的带 key 请求结束后没有排清扫"
    asyncio.run(ks.run_product_sweep())
    left = ks.find_key_holders(parts, collect=False)
    assert left == [], "\n".join(left)


@pytest.mark.parametrize("public", [False, True], ids=["private", "public"])
def test_server_key_request_engages_none_of_this_on_either_tier(real_wire, spy, public, tmp_path,
                                                                monkeypatch):
    """免费题 (服务端 key): 走 Router, 回答照旧; 不换 error_logs、不排清扫、不建自建客户端、不做兜底清除、
    请求结束时不登记要抹的上下文。"""
    from server.config import SelectableModel

    s = real_wire.client.app.state.settings
    free = SelectableModel(id="ds-free", label="DS", model="deepseek/deepseek-v4-pro", verified=False)
    monkeypatch.setattr(s, "selectable_models", [*s.selectable_models, free])
    if public:
        real_wire.tier(instance="public", quota_db_path=str(tmp_path / "quota.sqlite"))
    else:
        real_wire.tier(byok_enabled=True)
    logs = litellm.error_logs
    real_wire.router.ask_script = [_resp("server answer")]
    real_wire.router.stream_script = [[_chunk("stream "), _chunk("answer"), _chunk(finish="stop"),
                                       _chunk(usage=True)]]
    real_wire.rec.calls.clear()
    r = real_wire.client.post("/api/ask", json={"question": "q", "corpus": "cdisc", "model": "ds-free"})
    assert r.status_code == 200 and r.json()["answer"] == "server answer", r.text
    on_router = [c for c in real_wire.rec.calls if c["call"] == "router.completion"
                 and c["model"] == "ds-free"]
    assert len(on_router) == 1 and not on_router[0]["api_key"]
    ev = _events(real_wire.client.post("/api/ask_stream", json={
        "question": "q", "corpus": "cdisc", "model": "ds-free"}).text)
    assert ev[-1][0] == "done", ev[-1]
    assert "".join(d["text"] for e, d in ev if e == "token") == "stream answer"
    assert real_wire.stub.stats() == []                       # 没有任何调用走到 BYOK 的直连
    assert litellm.error_logs is logs and type(logs) is dict
    assert providers._sweep_timer is None and providers._ended == []
    assert spy.clients == [] and spy.purged == []
