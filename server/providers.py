"""Provider / model / BYOK hooks — L1 (P2 steps 2.4 / 2.6). Frozen seam: docs/design/P2_request_context.md.

Registry + capability matrix: `server/provider_registry.{py,yaml}`. Custom-base SSRF guard and IP
pinning: `server/provider_registry_net.py`.

BYOK is active on the public tier, and on the private tier only when the instance sets
`byok_enabled` (settings, L3). With it off every hook here reproduces pre-P2 behaviour exactly.

Probe facts (.work/10_split_and_public/evidence/checkpoints/p2_byok_spike.md): a per-call api_key
is carried into Router `fallbacks` ⇒ BYOK calls never go through the Router; they call litellm
directly with the user's key, and an upstream failure never retries on the server key.
"""
from __future__ import annotations

import asyncio
import contextlib
import gc
import logging
import re
import threading
import time
import weakref

import structlog
from fastapi import HTTPException

from server.request_context import Credentials, ServiceRefusal, current

log = structlog.get_logger()

# Frozen v1 header names (contract §2.1). Read only here; never logged.
BYOK_KEY_HEADER = "X-LLM-Api-Key"
BYOK_BASE_HEADER = "X-LLM-Api-Base"

# Purposes that carry the user's key. Everything else (route / embedding / hyde / multiquery /
# review / compare / judge / web) is a server-side call and stays on the server key (L2 meters it).
BYOK_PURPOSES = ("answer", "continue", "regen")
CUSTOM = "custom"
_NON_BYOK_ENDPOINTS = frozenset({"ask_compare", "validate"})
_MAX_KEY_LEN = 512
_CUSTOM_MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,127}$")
# Marker the dossier prompt-cache layout puts in the system prompt (router._DOSSIER_RULES).
_DOSSIER_SYSTEM_MARKER = "研読パッケージ】"


# ── helpers ──────────────────────────────────────────────────────────────

def _settings(request):
    return getattr(getattr(getattr(request, "app", None), "state", None), "settings", None)


def _tier(request) -> str:
    from server import instance

    return instance.tier(request) if request is not None else "private"


def byok_enabled(request) -> bool:
    return _tier(request) == "public" or bool(getattr(_settings(request), "byok_enabled", False))


def _registry(request):
    from server import provider_registry

    return provider_registry.for_settings(_settings(request))


def _note(ctx, capability: str, reason: str, detail: str | None = None) -> None:
    if any(n.get("capability") == capability and n.get("reason") == reason for n in ctx.notes):
        return
    ctx.notes.append({"capability": capability, "reason": reason,
                      **({"detail": detail} if detail else {})})


def _server_model_string(s, model_id: str | None) -> str | None:
    from server.llm_config import _INTERNAL_GROUP_MODEL_FIELDS

    by_id = {m.id: m.model for m in getattr(s, "selectable_models", [])}
    if model_id in by_id:
        return by_id[model_id]
    field = _INTERNAL_GROUP_MODEL_FIELDS.get(model_id)
    return getattr(s, field, None) if field else None


def _caps(ctx):
    """Capabilities of the model this request answers with; None = unknown (keep defaults)."""
    t = ctx.flags.get("byok")
    if t is not None:
        return t["caps"]
    s = _settings(ctx.request)
    if s is None:
        return None
    e = _registry(ctx.request).entry_for_model(_server_model_string(s, ctx.model))
    return e.caps if e is not None else None


def _refuse_model(allowed: list[str], message: str):
    raise ServiceRefusal(422, "model_not_allowed", message, allowed=allowed)


# ── hooks ────────────────────────────────────────────────────────────────

def credentials_from(request):
    """-> Credentials | None. Headers are read only when BYOK is enabled for this instance;
    shape checks happen in check_model (begin() must not raise)."""
    if request is None or not byok_enabled(request):
        return None
    key = (request.headers.get(BYOK_KEY_HEADER) or "").strip()
    if not key:
        return None
    base = (request.headers.get(BYOK_BASE_HEADER) or "").strip() or None
    _stop_litellm_keeping_call_locals()   # before this request's first litellm call (see below)
    return Credentials(api_key=key, api_base=base)


def check_model(ctx, s) -> None:
    """Validate provider / key / model before any work (contract §2.1 table, §2.3 codes)."""
    request = ctx.request
    headers = getattr(request, "headers", None) or {}
    has_key_hdr = bool((headers.get(BYOK_KEY_HEADER) or "").strip())
    has_base_hdr = bool((headers.get(BYOK_BASE_HEADER) or "").strip())

    if not byok_enabled(request):
        if ctx.provider is not None or has_key_hdr or has_base_hdr:
            # ⛔ never answer a "use my key" request on the server key
            raise ServiceRefusal(403, "not_on_this_tier", "本站未开启自带 key (BYOK)", feature="byok")
        _check_server_model(ctx, s)
        return

    public = ctx.tier == "public"
    if has_base_hdr and (public or ctx.provider != CUSTOM):
        raise ServiceRefusal(400, "custom_base_not_allowed",
                             "自定义地址只在私有站的 custom provider 下可用")
    if ctx.credentials is None:
        if ctx.provider is not None:
            raise ServiceRefusal(400, "byok_key_missing", "选择了 provider 但没有提供 API key",
                                 provider=ctx.provider)
        _check_server_model(ctx, s)
        return
    if ctx.provider is None:
        raise ServiceRefusal(400, "provider_required", "提供了 API key 时必须同时指定 provider")

    from server import quota

    quota.check_byok_probing(ctx)   # N bad keys from this IP today ⇒ 429 (metered tiers)
    key = ctx.credentials.api_key
    if len(key) > _MAX_KEY_LEN or not key.isprintable():
        quota.note_bad_key(ctx)
        raise ServiceRefusal(401, "byok_key_invalid", "API key 格式无效", provider=ctx.provider)
    reg = _registry(request)
    prov = reg.provider(ctx.provider)
    if prov is None or (prov.private_only and public):
        visible = [p.id for p in reg.providers if not (p.private_only and public)]
        raise ServiceRefusal(400, "provider_required", f"未知 provider: {ctx.provider!r}",
                             allowed=visible)

    if prov.custom_base:
        target = _custom_target(ctx, prov)
    else:
        entry = prov.model(ctx.model)
        if entry is None:
            _refuse_model([m.id for m in prov.models], f"{prov.label} 没有模型 {ctx.model!r}")
        target = {"provider": prov.id, "model": entry.model, "api_base": prov.api_base,
                  "max_tokens": entry.max_output_tokens, "caps": entry.caps, "pin": None}
    target["timeout"] = reg.byok_timeout_s
    target["num_retries"] = reg.byok_num_retries
    ctx.flags["byok"] = target


def _custom_target(ctx, prov) -> dict:
    from server.llm_config import known_model_groups
    from server.provider_registry_net import UnsafeBase, validate_custom_base

    model = ctx.model or ""
    if not _CUSTOM_MODEL_RE.match(model) or model in known_model_groups(_settings(ctx.request)):
        _refuse_model([], "custom provider 的模型名无效")
    if not ctx.credentials.api_base:
        raise ServiceRefusal(400, "custom_base_not_allowed", "custom provider 需要自定义地址")
    try:
        pin = validate_custom_base(ctx.credentials.api_base)
    except UnsafeBase as e:
        raise ServiceRefusal(400, "custom_base_not_allowed", str(e)) from None
    return {"provider": prov.id, "model": "openai/" + model, "api_base": pin.url,
            "max_tokens": prov.default_max_output_tokens, "caps": prov.default_caps, "pin": pin}


def _check_server_model(ctx, s) -> None:
    from server.llm_config import known_model_groups

    if ctx.tier == "public":
        from server.instance import public_model_ids

        allowed = public_model_ids(s)   # the ONE public whitelist (L3); same refusal as check_request
        if ctx.model not in allowed:
            _refuse_model(allowed, "该模型在公开站不可用。")
        return
    known = known_model_groups(s)
    if ctx.model not in known:
        # ⛔ 不静默退回 default: 静默退回会让"选了模型 X 却拿到 Y 的答案"完全不可见。
        raise HTTPException(status_code=422,
                            detail=f"unknown model {ctx.model!r}; known: {sorted(known)}")


def resolve(ctx, purpose: str, kind: str, llm_router, kw: dict):
    """-> (callable, kwargs). Server-key calls: unchanged (Router method, or the litellm function
    looked up at call time). BYOK answer calls: litellm directly — never the Router (fallbacks
    would carry the user's key to another provider) — with the user's key and the registry's
    model / base / max_tokens; upstream errors become typed refusals without the upstream text."""
    if ctx is not None and ctx.credentials is not None and ctx.endpoint in _NON_BYOK_ENDPOINTS:
        # compare / validate never use a user key: refuse rather than silently run on the server key
        raise ServiceRefusal(403, "not_on_this_tier", "该功能不支持自带 key (BYOK)", feature="byok")
    if ctx is not None and ctx.credentials is not None and purpose in BYOK_PURPOSES \
            and kind != "embedding":
        target = ctx.flags.get("byok")
        if target is None:   # check_model did not run: fail closed, never the server key
            raise ServiceRefusal(400, "provider_required", "BYOK 请求缺少 provider 校验")
        return _byok_call(ctx, purpose, kind, target, kw)
    if llm_router is not None:
        return getattr(llm_router, kind), kw
    import litellm

    return getattr(litellm, kind), kw


def _byok_call(ctx, purpose, kind, t, kw):
    import litellm

    _stop_litellm_keeping_call_locals()
    key = ctx.credentials.api_key
    is_async = kind == "acompletion"
    out = {k: v for k, v in kw.items() if k not in ("model", "api_key", "api_base", "client")}
    out.update(model=t["model"], api_key=key, max_tokens=t["max_tokens"],
               timeout=t["timeout"], num_retries=t["num_retries"])
    out["api_base"] = t["api_base"]   # always the preset's official base (env *_API_BASE must not win)
    if t["pin"] is not None:
        out["num_retries"] = 0
    if (t["provider"] == "anthropic" and t["caps"].prompt_cache and "messages" in out
            and getattr(_settings(ctx.request), "dossier_prompt_cache", False)):   # kill switch
        out["messages"] = _with_cache_breakpoint(out["messages"])
    provider = t["provider"]

    def with_client(k: dict) -> dict:
        """Kwargs + this call's own client: nothing a BYOK call sends goes through a client or a
        connection pool that outlives the call. Built inside the call so the same try/finally
        releases it whatever happens. A model prefix not listed here gets litellm's shared client
        (operator-supplied registry): _purge_client_cache covers what that leaves in the cache."""
        if t["pin"] is not None:
            from server.provider_registry_net import openai_client

            return {**k, "client": openai_client(t["pin"], key, is_async=is_async,
                                                 timeout=t["timeout"])}
        if t["model"].startswith("openai/"):
            return {**k, "client": _own_openai_client(t, key, is_async=is_async)}
        if t["model"].startswith(_OWN_HTTP_HANDLER_PREFIXES):
            return {**k, "client": _own_http_handler(is_async=is_async)}
        return k

    if is_async:
        async def acall(**k):
            handed_over = False
            try:
                k = with_client(k)
                resp = await litellm.acompletion(**k)
                if k.get("stream"):
                    # the stream owns the release from here: when it ends, is closed, or is dropped
                    dropped: list = []
                    stream = _translating_stream(resp, purpose, provider, k.get("client"), ctx, key,
                                                 dropped)
                    dropped.append(weakref.finalize(stream, _forget_dropped, k.get("client"), key,
                                                    asyncio.get_running_loop()))
                    dropped[0].atexit = False
                    handed_over = True
                    return stream
                return resp
            except Exception as e:  # noqa: BLE001
                raise _translate(e, purpose, provider, k, ctx) from None
            finally:
                if not handed_over:   # also on cancellation (BaseException) while opening
                    await _release_async(k.get("client"), key)
        return acall, out

    def call(**k):
        try:
            k = with_client(k)
            return litellm.completion(**k)
        except Exception as e:  # noqa: BLE001
            raise _translate(e, purpose, provider, k, ctx) from None
        finally:
            _release_sync(k.get("client"), key)
    return call, out


# ── a user's key must not outlive the request (design: docs/design/BYOK_key_retention.md) ──
#
# What used to keep a per-call api_key alive in this process, and the one answer to each:
#   1. `litellm.in_memory_llm_clients_cache`: every OpenAI-SDK-shaped call builds an SDK client
#      (api_key attribute + the key spelled out in the cache key string) and caches it for an hour;
#      expired entries are only dropped when another entry is written  => _own_openai_client
#      (litellm uses a passed `client` as-is and does not cache it), plus _purge_client_cache as the
#      backstop for model prefixes litellm routes to the SDK that with_client does not recognise.
#   2. `litellm.error_logs`: pre_call / post_call store their `locals()` there on EVERY call of
#      every provider shape (api_key, request headers, the Logging object, a failure's exception
#      with its traceback frames) until the next call overwrites it
#      => _stop_litellm_keeping_call_locals.
#   3. a provider stream abandoned midway (visitor gone, cancelled) on litellm's SHARED http client
#      (Anthropic / Gemini / DeepSeek shapes): litellm's iterators for these cannot close the
#      response, so the connection — its request headers carry the key, and the provider keeps
#      generating on the user's bill — stayed open until the provider finished or the read timed
#      out  => _own_http_handler (closing the call's own client closes its connections).
#   4. the request's `contextvars.Context` (-> request_context._CURRENT -> RequestContext ->
#      credentials + the Starlette request headers) is captured by any timer or task created during
#      the request that outlives it — aiohttp's connection-pool cleanup timer on litellm's shared
#      client does exactly that  => request_ended blanks the RequestContext itself.
#   5. reference cycles (exception <-> traceback <-> frame locals, a client <-> its resources,
#      uvicorn's per-request cycle object <-> the middleware closures around it) keep copies —
#      the request headers among them — alive until the cyclic collector runs, which an idle
#      server never triggers  => _schedule_sweep once the request is over (ForgetKeyMiddleware
#      for every HTTP request that carried the header, request_ended for the endpoints).

_OWN_HTTP_HANDLER_PREFIXES = ("anthropic/", "gemini/", "deepseek/")   # litellm httpx-handler shapes


class _NoStore(dict):
    """Stands in for `litellm.error_logs` (written on every call, never read by litellm)."""

    def __setitem__(self, key, value) -> None:
        pass

    def setdefault(self, key, default=None):
        return default

    def update(self, *args, **kwargs) -> None:
        pass


def _stop_litellm_keeping_call_locals() -> None:
    """Idempotent. From the first request that carries a key on, for every call in the process."""
    import litellm

    if not isinstance(litellm.error_logs, _NoStore):
        litellm.error_logs = _NoStore()   # also drops what earlier calls left there


def _own_openai_client(t: dict, api_key: str, *, is_async: bool):
    """The client litellm would build for this call (same http-client factory => same TLS / proxy
    settings; same timeout / retries), but ours: never in litellm's cache, released by _release_*."""
    import litellm
    import openai
    from litellm.llms.openai.openai import OpenAIChatCompletion

    shared = litellm.aclient_session if is_async else litellm.client_session
    # a process-wide session (not configured in this server) must not be closed with our client
    http = None if shared is not None else (OpenAIChatCompletion._get_async_http_client() if is_async
                                            else OpenAIChatCompletion._get_sync_http_client())
    cls = openai.AsyncOpenAI if is_async else openai.OpenAI
    return cls(api_key=api_key, base_url=t["api_base"], http_client=http, timeout=t["timeout"],
               max_retries=t["num_retries"])


def _own_http_handler(*, is_async: bool):
    """The http client litellm would fetch from its cache for an httpx-handler shape, built with
    the same defaults, but ours alone: released (connections closed) by _release_*."""
    from litellm.llms.custom_httpx.http_handler import AsyncHTTPHandler, HTTPHandler

    return AsyncHTTPHandler() if is_async else HTTPHandler()


def _forget(client, api_key: str) -> None:
    """A BYOK call has ended, whatever the outcome. The closed SDK client can sit in a reference
    cycle until the next collection: blank its copy of the key now rather than wait for it."""
    if getattr(client, "api_key", None):
        try:
            client.api_key = ""
        except Exception:  # noqa: BLE001
            log.warning("byok_client_key_not_cleared", client_type=type(client).__name__)
    _purge_client_cache(api_key)


def _forget_dropped(client, api_key: str, loop) -> None:
    """Finalizer of a stream that was opened and then thrown away without being run to its end (an
    unstarted generator's `finally` never runs). Cannot await here: forget the key now, and have
    the loop close the client, or its connection stays open with the provider still generating."""
    _forget(client, api_key)
    if client is not None:
        with contextlib.suppress(RuntimeError):   # loop already closed: its connections went with it
            loop.call_soon_threadsafe(_close_in_background, loop, client)


_CLOSE_TIMEOUT_S = 5.0          # closing takes milliseconds (measured); never let it hang a request
_closing: set = set()           # asyncio keeps only weak references to tasks


def _close_in_background(loop, client) -> None:
    async def close() -> None:
        try:
            await asyncio.wait_for(client.close(), _CLOSE_TIMEOUT_S)
        except Exception as e:  # noqa: BLE001
            log.warning("byok_dropped_client_close_failed", error_type=type(e).__name__)

    task = loop.create_task(close())
    _closing.add(task)
    task.add_done_callback(_closing.discard)


def _release_sync(client, api_key: str) -> None:
    try:
        if client is not None:
            client.close()
    finally:
        _forget(client, api_key)


async def _release_async(client, api_key: str) -> None:
    import anyio

    try:
        if client is not None:
            # shielded: under a cancelled request scope every await is cancelled again; bounded,
            # because a shielded wait cannot be cancelled by anything else either
            with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
                await client.close()
    finally:
        _forget(client, api_key)


def _cache_key_has(cache_key, api_key: str) -> bool:
    """litellm spells the client-cache key as comma-joined `name=value` parts; match the whole
    `api_key=<key>` part, never a substring (a one-letter "key" must not match every entry)."""
    return isinstance(cache_key, str) and ("api_key=" + api_key) in cache_key.split(",")


def _purge_client_cache(api_key: str) -> int:
    """Backstop for 1.: drop litellm client-cache entries made with exactly this key (the
    `api_key=` part of the cache key, or the cached client's api_key); -> number dropped. Entries
    are only removed from the cache, not closed: a concurrent call with the same key may still be
    using the client."""
    import heapq

    import litellm

    try:
        cache = litellm.in_memory_llm_clients_cache
        hit = {k for k, v in list(cache.cache_dict.items())
               if _cache_key_has(k, api_key) or getattr(v, "api_key", None) == api_key}
        hit |= {k for k in list(cache.ttl_dict) if _cache_key_has(k, api_key)}
        hit |= {k for _t, k in list(cache.expiration_heap) if _cache_key_has(k, api_key)}
        if not hit:
            return 0
        for k in hit:
            cache.cache_dict.pop(k, None)
            cache.ttl_dict.pop(k, None)
        cache.expiration_heap[:] = [e for e in cache.expiration_heap if e[1] not in hit]
        heapq.heapify(cache.expiration_heap)
        # a model prefix with_client should learn about: the key sat in the cache during the call
        log.warning("byok_client_cache_purged", entries=len(hit))
        return len(hit)
    except Exception as e:  # noqa: BLE001 — cleanup must not turn a finished call into a failure
        log.warning("byok_client_cache_purge_failed", error_type=type(e).__name__)
        return 0


SWEEP_DELAY_S = 2.0   # a finished / failed / cancelled request is over well within this
_SWEEP_ROUNDS = 2     # one was enough in every measured scenario; the second is margin for objects
#                       that are only released by a finalizer the first collection ran
_sweep_lock = threading.Lock()
_sweep_timer: threading.Timer | None = None
_sweep_rounds_left = 0
_sweep_loop = None    # the event loop BYOK work was last seen on: collections run there
_ended: list[tuple[float, object]] = []   # (when, RequestContext) of finished keyed requests


class ForgetKeyMiddleware:
    """Outermost ASGI layer (auth.install_security). An HTTP request that carried the key header
    is followed by sweeps once it is over, whatever became of it — including requests that never
    reach an endpoint (422 body validation, 404, rate-limited, refused by the login gate), whose
    header bytes would otherwise sit in uvicorn's request cycle until some later collection —
    and takes the header off the connection's header list, which a keep-alive connection holds on
    to after the response. Requests without the header pass straight through."""

    _HEADER = BYOK_KEY_HEADER.lower().encode()

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not any(k == self._HEADER for k, _v in scope.get("headers", ())):
            return await self.app(scope, receive, send)
        _stop_litellm_keeping_call_locals()
        # The list we are handed IS the server's own (uvicorn keeps it on the connection object
        # until the next request on that connection or the keep-alive timeout). Starlette swaps
        # scope["headers"] for a copy the first time anything reads the headers, so hold on to
        # the original now.
        servers_list = scope.get("headers")
        try:
            await self.app(scope, receive, send)
        finally:
            # The response is done; nothing reads this request's headers again: take the key off
            # the server's list and off whatever scope["headers"] is by now, in place.
            for headers in (servers_list, scope.get("headers")):
                if isinstance(headers, list):
                    headers[:] = [h for h in headers if h[0] != self._HEADER]
            _schedule_sweep()


def request_ended(ctx) -> None:
    """Request-end hook (request_context calls it once per request, after quota.finalize). The
    RequestContext of a keyed request can stay reachable long after the request (4. above), so the
    next sweep takes the key and the request (its headers) off it. Not right here: an exception
    still on its way out is logged after this, and the log redaction looks the key up on ctx."""
    if ctx is None or ctx.credentials is None:
        return
    with _sweep_lock:
        _ended.append((time.monotonic(), ctx))
    _schedule_sweep()


def _start_sweep_timer() -> None:
    global _sweep_timer
    _sweep_timer = threading.Timer(SWEEP_DELAY_S, _sweep)
    _sweep_timer.daemon = True
    _sweep_timer.start()


def _schedule_sweep() -> None:
    """Every call of this is followed by _SWEEP_ROUNDS full collections, SWEEP_DELAY_S apart, the
    first at least SWEEP_DELAY_S later. Never more than one collection per SWEEP_DELAY_S however
    often it is called: with a timer pending it only extends the series (one extra round, because
    the pending one may fire right away). Callable from any thread (event loop, sync endpoint
    worker, a finalizer)."""
    global _sweep_rounds_left, _sweep_loop
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    with _sweep_lock:
        if loop is not None:
            _sweep_loop = loop
        if _sweep_timer is None:
            _sweep_rounds_left = _SWEEP_ROUNDS
            _start_sweep_timer()
        else:
            _sweep_rounds_left = _SWEEP_ROUNDS + 1


def _sweep() -> None:
    """Timer thread. The collection itself runs on the event loop thread when there is one: it
    finalizes loop-bound objects (abandoned streams, their connections)."""
    global _sweep_timer, _sweep_rounds_left
    with _sweep_lock:
        _sweep_rounds_left -= 1
        _sweep_timer = None
        if _sweep_rounds_left > 0:
            _start_sweep_timer()
        loop = _sweep_loop
        # only requests that ended a full delay ago (a later round always follows the others)
        cutoff = time.monotonic() - SWEEP_DELAY_S * 0.9
        due = [c for t, c in _ended if t <= cutoff]
        _ended[:] = [(t, c) for t, c in _ended if t > cutoff]
    for ctx in due:
        ctx.credentials = None
        ctx.request = None
    del due
    if loop is not None:
        try:
            loop.call_soon_threadsafe(gc.collect)
            return
        except RuntimeError:   # that loop is closed
            pass
    gc.collect()


async def _translating_stream(stream, purpose, provider, client=None, ctx=None, api_key=None,
                              dropped=()):
    """`dropped`: the weakref.finalize that forgets the key if this generator is thrown away
    without being run to its end (an unstarted generator's `finally` never runs)."""
    raw = _provider_stream_parts(stream)   # now: a cancelled read tears the generators down
    try:
        async for chunk in stream:
            if raw == (None, None):   # some shapes (Gemini) only open the response on first read
                raw = _provider_stream_parts(stream)
            yield chunk
    except Exception as e:  # noqa: BLE001
        raise _translate(e, purpose, provider, {}, ctx) from None
    finally:
        for f in dropped:
            f.detach()
        try:
            close = getattr(stream, "aclose", None)
            if close is not None:
                await close()
        finally:
            try:
                await _close_provider_stream(raw)
            finally:
                await _release_async(client, api_key)


def _provider_stream_parts(stream) -> tuple:
    """(generator, response) inside litellm's stream wrapper: the async generator that reads the
    provider's response, and the httpx response itself. litellm closes the response of an
    OpenAI-SDK stream but not the SDK's generator; for its own iterators (Anthropic / Gemini /
    DeepSeek shapes) it closes nothing and keeps no handle on the response — the response is only
    the `self` of the `response.aiter_lines()` generator they iterate."""
    import inspect

    import httpx

    inner = getattr(stream, "completion_stream", None)
    gen = getattr(inner, "_iterator", None) or getattr(inner, "streaming_response", None)
    if not inspect.isasyncgen(gen):
        gen = None
    response = getattr(inner, "response", None)
    if response is None:
        response = getattr(getattr(gen, "ag_frame", None), "f_locals", {}).get("self")
    # Only ever this call's own response: whatever else a future litellm keeps there (a shared
    # http client has an `aclose` too) is not ours to close.
    return gen, response if isinstance(response, httpx.Response) else None


async def _close_provider_stream(parts: tuple) -> None:
    """Close the provider's response for good when the stream ends early (visitor gone, cancelled,
    failed midway): otherwise the suspended generators and the response (request headers = the
    key) are only released through a chain of garbage-collector finalizers, several collections
    long, and aiohttp reports the connection as never closed. No-op on a stream read to its end."""
    import anyio

    with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
        for obj in parts:
            if obj is not None:
                try:
                    await obj.aclose()
                except Exception as e:  # noqa: BLE001 — an already broken stream; the client close follows
                    log.warning("byok_provider_stream_close_failed", error_type=type(e).__name__)


def _translate(e: Exception, purpose: str, provider: str, kw: dict, ctx=None) -> Exception:
    """Upstream error -> what the router should see. 401/403 ⇒ byok_key_invalid. Other failures
    on the first answer call ⇒ byok_provider_error (no upstream text: it may echo the key) — except
    a failure with stream_options set, which stays raw so the router's narrow retry runs.
    continue / regen failures stay raw: the router keeps the partial answer / restores round 1."""
    if isinstance(e, ServiceRefusal):
        return e
    status = getattr(e, "status_code", None)
    log.warning("byok_upstream_error", provider=provider, purpose=purpose,
                upstream_status=status, error_type=type(e).__name__)
    if status in (401, 403):
        if ctx is not None:
            from server import quota

            quota.note_bad_key(ctx)
        return ServiceRefusal(401, "byok_key_invalid", "API key 无效或无权限", provider=provider)
    if purpose != "answer" or "stream_options" in kw:
        return e
    return ServiceRefusal(502, "byok_provider_error", "模型服务商返回错误", provider=provider,
                          upstream_status=status)


def _with_cache_breakpoint(messages):
    """BYOK Anthropic + dossier prompt-cache layout: the router only marks cache_control for
    server-configured Anthropic models (`_prompt_cache_capable`), so mark it here — same layout
    (single system block, ephemeral breakpoint). Copies; the router reuses `messages`."""
    if not messages or messages[0].get("role") != "system":
        return messages
    sys_text = messages[0]["content"]
    if not isinstance(sys_text, str) or _DOSSIER_SYSTEM_MARKER not in sys_text:
        return messages
    first = {**messages[0], "content": [{"type": "text", "text": sys_text,
                                         "cache_control": {"type": "ephemeral"}}]}
    return [first, *messages[1:]]


def capability(ctx, name: str, default):
    """Capability gate (contract §2.4). Returns the value to use; a downgrade appends a note that
    reaches `sources.downgrades` / `done.downgrades` / AskResponse.downgrades."""
    if ctx is None:
        return default
    caps = _caps(ctx)
    if name == "web_tools":
        from server import quota

        # the ONE owner of the free-question web policy (key: quota_free_web_enabled)
        if default and ctx.credentials is None and not quota.free_web_allowed(ctx):
            _note(ctx, "web_tools", "free_tier_no_web")
            return False
        if default and caps is not None and not caps.tools:
            _note(ctx, "web_tools", "no_tool_calling")
            return False
        return default
    if name == "vision":
        if default and caps is not None and not caps.vision:
            _note(ctx, "vision", "no_vision")
            return False
        return default
    if name == "dossier_auto":
        need = _registry(ctx.request).dossier_auto_min_context_tokens
        if ctx.credentials is not None:
            # Decision (main session, PLAN D5): BYOK never auto-attaches the dossier; explicit
            # dossier="on" / corpus=study stay allowed (no provider whitelist for study data).
            return False
        if default and caps is not None and caps.context_tokens < need:
            _note(ctx, "dossier_auto", "context_too_small", str(caps.context_tokens))
            return False
        return default
    return default


def info_fields(request) -> dict:
    """/api/info `providers` (contract §2.6). Absent while BYOK is off (private default)."""
    if request is None or not byok_enabled(request):
        return {}
    public = _tier(request) == "public"
    out = []
    for p in _registry(request).providers:
        if p.private_only and public:
            continue
        out.append({"id": p.id, "label": p.label, "byok": True, "base_fixed": not p.custom_base,
                    "models": [{"id": m.id, "label": m.label, "capabilities": m.caps.public()}
                               for m in p.models]})
    return {"providers": out}


# ── log redaction (contract §3: grep the RENDERED line) ─────────────────

# Left boundary: not glued to a word (so `risk-benefit-…` survives), but DO match after a URL-encoded
# byte (`%3Dsk-…`), a repr/JSON escape (`\nsk-…`, `\u003dsk-…`). The sk- tail must contain a digit
# (real keys do; ordinary hyphenated words do not).
_LB = r"(?:(?<![A-Za-z0-9])|(?<=%[0-9A-Fa-f]{2})|(?<=\\[ntrbf])|(?<=\\u[0-9A-Fa-f]{4})|(?<=\\x[0-9A-Fa-f]{2}))"
_SECRET_PATTERNS = [
    re.compile(_LB + r"sk-(?=[A-Za-z_\-]*[0-9])[A-Za-z0-9_\-]{12,}"),   # OpenAI / Anthropic / DeepSeek / Kimi …
    re.compile(_LB + r"AIza[0-9A-Za-z_\-]{20,}"),                       # Google
    re.compile(_LB + r"[0-9a-fA-F]{32}\.[A-Za-z0-9]{16}(?![A-Za-z0-9])"),  # Zhipu GLM (id.secret)
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-~+/=]{12,}"),
    re.compile(r"(?i)((?:x-api-key|x-goog-api-key|api[_-]?key|authorization|x-llm-api-key)"
               r"[\"']?\s*[:=]\s*[\"']?)[^\s\"',}]{8,}"),
]
REDACTED = "[REDACTED]"


def redact_text(text: str, secrets: tuple[str, ...] = ()) -> str:
    for s in secrets:
        if s:
            text = text.replace(s, REDACTED)
    for p in _SECRET_PATTERNS:
        text = p.sub(lambda m: (m.group(1) if m.groups() else "") + REDACTED, text)
    return text


def _secrets() -> tuple[str, ...]:
    ctx = current()
    c = getattr(ctx, "credentials", None)
    return (c.api_key,) if c is not None and c.api_key else ()


def _scrub(v, secrets):
    if isinstance(v, str):
        return redact_text(v, secrets)
    if isinstance(v, (int, float, bool)) or v is None:
        return v
    if isinstance(v, dict):
        return {_scrub(k, secrets): _scrub(x, secrets) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return type(v)(_scrub(x, secrets) for x in v)
    r = repr(v)
    clean = redact_text(r, secrets)
    return v if clean == r else clean


def _redact_processor(logger, method_name, event_dict):
    """Render exc_info to text first (the renderer would format it itself, past any scrubbing),
    then scrub every value: the current request's exact key + generic key shapes."""
    if event_dict.get("exc_info"):
        event_dict = structlog.processors.format_exc_info(logger, method_name, event_dict)
    secrets = _secrets()
    return {_scrub(k, secrets): _scrub(v, secrets) for k, v in event_dict.items()}


def log_processors() -> list:
    """structlog processors inserted before the renderer (main.py)."""
    return [_redact_processor]


# ── stdlib logging (litellm / httpx / openai log through `logging`, not structlog) ──

class RedactFilter(logging.Filter):
    """Handler filter: renders the record's message (args merged) and exception text, then scrubs
    them like _redact_processor. On HANDLERS, so records from child loggers (httpcore.http11 …)
    that propagate up are covered too (a logger filter only sees its own records)."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            secrets = _secrets()
            msg = record.getMessage()
            record.msg, record.args = redact_text(msg, secrets), None
            if record.exc_info and not record.exc_text:
                record.exc_text = logging.Formatter().formatException(record.exc_info)
            if record.exc_text:
                record.exc_text = redact_text(record.exc_text, secrets)
            if record.stack_info:
                record.stack_info = redact_text(record.stack_info, secrets)
        except Exception:  # noqa: BLE001 — a logging filter must never break logging
            pass
        return True


_REDACT_FILTER = RedactFilter()
_THIRD_PARTY_LOGGERS = ("LiteLLM", "LiteLLM Router", "LiteLLM Proxy", "litellm", "httpx",
                        "httpcore", "openai", "anthropic")


def install_log_redaction(public: bool) -> None:
    """Attach RedactFilter to every handler that can emit a third-party record: root's, the
    named loggers', and logging.lastResort (used when root has none). Public: those loggers are
    held at WARNING (litellm/httpx INFO/DEBUG lines carry request detail). Idempotent."""
    handlers = [*logging.getLogger().handlers, logging.lastResort]
    for name in _THIRD_PARTY_LOGGERS:
        lg = logging.getLogger(name)
        handlers += lg.handlers
        if public and lg.getEffectiveLevel() < logging.WARNING:
            lg.setLevel(logging.WARNING)
    for h in handlers:
        if h is not None and _REDACT_FILTER not in h.filters:
            h.addFilter(_REDACT_FILTER)
