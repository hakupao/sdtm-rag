"""自带 key 留存修正的变异验证: 逐条把修正的一层拿掉, 跑钉住它的测试, 记下红了哪些、失败信息是什么。

规则 5 的做法: 每条变异前先比对被改文件的 sha256 (不是原样就拒跑); 用「原文恰好出现一次」定位并替换; 写盘后读回
确认变异真的在文件里、sha 变了; 测试跑完 (无论结果) 用保存的原始字节写回, 再比对 sha。表里记 pytest 的 summary 行、
红的用例和第一条失败信息 —— 只记条数分不出「红对了」和「红错了原因」。

运行 (检出根目录, 工作区要干净; 约 20 分钟):
  .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_mutations.py <输出.md> [只跑的编号, 逗号分隔]
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TESTS = ["tests/test_byok_key_retention.py", "tests/test_p2_l1_providers.py",
         "tests/test_p2_l2_integration.py"]
P, RC, AU = "server/providers.py", "server/request_context.py", "server/auth.py"

# (编号, 说明, 文件, 原文, 换成, 应该红的用例名片段 —— 至少其中之一要红)
MUTATIONS = [
    ("M01", "不给 OpenAI SDK 形用自建客户端 (回到 litellm 自己建并缓存)", P,
     '''        if t["model"].startswith("openai/"):
            return {**k, "client": _own_openai_client(t, key, is_async=is_async)}
''', "", ["success_on_every_call_path_leaves_no_holder[openai]"]),
    ("M02", "不给 Anthropic / Gemini / DeepSeek 形用自建 http 客户端 (回到 litellm 共用的)", P,
     '''        if t["model"].startswith(_OWN_HTTP_HANDLER_PREFIXES):
            return {**k, "client": _own_http_handler(is_async=is_async)}
''', "", ["failed_and_cancelled_calls_leave_no_holder[anthropic]"]),
    ("M03", "litellm.error_logs 照旧存 (不换成不存的 dict)", P,
     '''    if not isinstance(litellm.error_logs, _NoStore):
        litellm.error_logs = _NoStore()   # also drops what earlier calls left there
''', "    return\n", ["success_on_every_call_path_leaves_no_holder[anthropic]"]),
    ("M04", "关闭后不抹掉 SDK 客户端里的 key", P,
     '''            client.api_key = ""
''', "            pass\n", ["success_on_every_call_path_leaves_no_holder[openai]"]),
    ("M05", "同步路径用完不关客户端", P,
     '''        if client is not None:
            client.close()
''', "        pass\n", ["success_on_every_call_path_leaves_no_holder[openai]"]),
    ("M06", "异步路径用完不关客户端", P,
     '''            with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
                await client.close()
''', "            pass\n", ["success_on_every_call_path_leaves_no_holder[anthropic]"]),
    ("M07", "异步关闭不屏蔽取消 (anyio 取消域里关不掉)", P,
     '''            with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
                await client.close()
''', "            await client.close()\n", ["closing_runs_to_the_end_inside_a_cancelled_anyio_scope[client]"]),
    ("M29", "关上游响应那一步不屏蔽取消", P,
     '''    with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
        for obj in parts:
''', '''    if True:
        for obj in parts:
''', ["closing_runs_to_the_end_inside_a_cancelled_anyio_scope[provider_stream]"]),
    ("M30", "关闭客户端屏蔽取消但没有时间上限", P,
     '''            with anyio.move_on_after(_CLOSE_TIMEOUT_S, shield=True):
                await client.close()
''', '''            with anyio.CancelScope(shield=True):
                await client.close()
''', ["closing_is_bounded_when_the_other_side_never_finishes[client]"]),
    ("M08", "兜底清除什么都不做", P,
     '''    try:
        cache = litellm.in_memory_llm_clients_cache
''', '''    try:
        return 0
        cache = litellm.in_memory_llm_clients_cache
''', ["backstop_purges_sdk_cache", "purge_removes_all_three_places"]),
    ("M09", "清扫到点了但不回收", P,
     '''            loop.call_soon_threadsafe(gc.collect)
            return
        except RuntimeError:   # that loop is closed
            pass
    gc.collect()
''', '''            loop.call_soon_threadsafe(lambda: None)
            return
        except RuntimeError:   # that loop is closed
            pass
''', ["without_the_sweep_a_failed_call_leaves_garbage", "failed_and_cancelled_calls_leave_no_holder"]),
    ("M10", "清扫只做一轮 (第二轮是余量: 实测场景一轮已够, 所以只有钉定时逻辑的用例会红)", P,
     "_SWEEP_ROUNDS = 2 ", "_SWEEP_ROUNDS = 1 ", ["one_schedule_gives_two_collections"]),
    ("M11", "清扫时不抹请求上下文", P,
     '''    for ctx in due:
        ctx.credentials = None
        ctx.request = None
''', "", ["context_captured_by_something_long_lived", "request_ended_blanks_the_context"]),
    ("M12", "刚结束的请求在最近一轮就被抹 (不等满一个间隔)", P,
     "        cutoff = time.monotonic() - SWEEP_DELAY_S * 0.9\n",
     "        cutoff = time.monotonic() + 1.0\n", ["a_round_that_fires_right_after_the_request_ended"]),
    ("M13", "请求结束时不通知 providers (request_context._end)", RC,
     '''    try:
        quota.finalize(ctx)
    finally:
        providers.request_ended(ctx)
''', "    quota.finalize(ctx)\n", ["context_captured_by_something_long_lived",
                                "ask_success_through_the_router_leaves_no_holder"]),
    ("M14", "request_ended 登记了但不排清扫", P,
     '''    with _sweep_lock:
        _ended.append((time.monotonic(), ctx))
    _schedule_sweep()
''', '''    with _sweep_lock:
        _ended.append((time.monotonic(), ctx))
''', ["request_refused_before_any_byok_call", "request_ended_blanks_the_context"]),
    ("M15", "中间件: 带 key 头的请求结束后不排清扫", P,
     '''                    headers[:] = [h for h in headers if h[0] != self._HEADER]
            _schedule_sweep()
''', "                    headers[:] = [h for h in headers if h[0] != self._HEADER]\n",
     ["middleware_schedules_a_sweep", "real_public_app_stack_keyed_422"]),
    ("M16", "install_security 不装这个中间件", AU,
     "    app.add_middleware(providers.ForgetKeyMiddleware)\n", "",
     ["install_security_puts_the_middleware_outermost", "real_public_app_stack_keyed_422"]),
    ("M17", "开了流却没读就丢掉时不兜底", P,
     '''                    dropped.append(weakref.finalize(stream, _forget_dropped, k.get("client"), key,
                                                    asyncio.get_running_loop()))
                    dropped[0].atexit = False
''', "", ["stream_opened_then_dropped_without_reading"]),
    ("M18", "非流式 / 开流失败 / 开流途中被取消时不释放客户端", P,
     "                if not handed_over:   # also on cancellation (BaseException) while opening\n",
     "                if False:\n", ["success_on_every_call_path_leaves_no_holder"]),
    ("M19", "带 key 的请求进来时不先装「不存」(只在 BYOK 调用时装)", P,
     '''    _stop_litellm_keeping_call_locals()   # before this request's first litellm call (see below)
''', "", ["credentials_from_installs_no_store"]),
    ("M20", "BYOK 调用时不装「不存」(只在请求进来时装)", P,
     '''    import litellm

    _stop_litellm_keeping_call_locals()
    key = ctx.credentials.api_key
''', '''    import litellm

    key = ctx.credentials.api_key
''', ["success_on_every_call_path_leaves_no_holder[anthropic]"]),
    ("M22", "流提前结束时不显式关响应和生成器 (留给回收器的终结器链)", P,
     '''            try:
                await _close_provider_stream(raw)
            finally:
                await _release_async(client, api_key)
''', "            await _release_async(client, api_key)\n",
     ["abandoned_stream_is_closed_for_good"]),
    ("M23", "中间件不把 key 头从连接的头列表里拿掉", P,
     '''                if isinstance(headers, list):
                    headers[:] = [h for h in headers if h[0] != self._HEADER]
''', "                pass\n", ["real_uvicorn_keep_alive_connection"]),
    ("M27", "中间件只清 scope 里现在的头列表, 不清服务器原来的那个 (Starlette 读头后两者不是同一个)", P,
     '''            for headers in (servers_list, scope.get("headers")):
''', '''            for headers in (scope.get("headers"),):
''', ["real_uvicorn_keep_alive_connection"]),
    ("M24", "兜底清除按子串匹配 (不是整段 api_key=<key>)", P,
     '''    return isinstance(cache_key, str) and ("api_key=" + api_key) in cache_key.split(",")
''', "    return isinstance(cache_key, str) and api_key in cache_key\n",
     ["purge_with_a_short_key_does_not_touch_other_entries"]),
    ("M25", "被丢掉的流只抹 key、不关客户端", P,
     '''        with contextlib.suppress(RuntimeError):   # loop already closed: its connections went with it
            loop.call_soon_threadsafe(_close_in_background, loop, client)
''', "        pass\n", ["stream_opened_then_dropped_without_reading"]),
    ("M28", "从流包装里取到的对象不验类型就关 (可能关到共用的 http 客户端)", P,
     '''    return gen, response if isinstance(response, httpx.Response) else None
''', "    return gen, response\n", ["provider_stream_parts_only_ever_returns_this_calls_own_response"]),
    ("M26", "Gemini 形: 第一次读到数据后不再去找响应对象", P,
     '''            if raw == (None, None):   # some shapes (Gemini) only open the response on first read
                raw = _provider_stream_parts(stream)
''', "", ["abandoned_stream_is_closed_for_good_not_left_to_finalizers[gemini]"]),
    ("M21", "中间件不装「不存」", P,
     '''        _stop_litellm_keeping_call_locals()
        # The list we are handed IS the server's own''',
     "        # The list we are handed IS the server's own", ["middleware_schedules_a_sweep"]),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_tests() -> tuple[str, list[str], str]:
    r = subprocess.run([str(ROOT / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "-o", "addopts=",
                        "-p", "no:warnings", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True,
                       text=True, timeout=1200)
    out = r.stdout + r.stderr
    summary = next((ln for ln in reversed(out.splitlines())
                    if re.search(r"\d+ (passed|failed|error)", ln)), "(没有 summary 行)")
    failed = [ln.split(" ", 1)[1].split(" - ")[0].replace("tests/test_byok_key_retention.py::", "")
              for ln in out.splitlines() if ln.startswith(("FAILED tests/", "ERROR tests/"))]
    first = next((ln[1:].strip() for ln in out.splitlines() if ln.startswith("E ")), "")
    return summary.strip("= "), failed, first


def main() -> None:
    out_path = Path(sys.argv[1])
    only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    dirty = subprocess.run(["git", "status", "--porcelain", "server", "tests"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("工作区的 server/ 或 tests/ 有未提交的改动: 拒跑 (变异要打在提交过的代码上)\n" + dirty)
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()
    pristine = {f: (ROOT / f).read_bytes() for f in (P, RC, AU)}
    pristine_sha = {f: hashlib.sha256(b).hexdigest() for f, b in pristine.items()}
    base_summary, base_failed, _ = run_tests()
    rows = [f"# 变异验证 —— 代码 {head}", "",
            f"不变异时: `{base_summary}` (红: {base_failed or '无'})", "",
            "| 编号 | 拿掉了什么 | 变异已写入 (读回确认) | pytest summary | 应红的用例红了吗 | 红的用例 (前 6 条) | 第一条失败信息 |",
            "|---|---|---|---|---|---|---|"]
    if base_failed:
        sys.exit("不变异时就有红的用例: " + str(base_failed))
    killed = 0
    ran = 0
    for mid, what, rel, old, new, expect in MUTATIONS:
        if only and mid not in only:
            continue
        ran += 1
        path = ROOT / rel
        if sha(path) != pristine_sha[rel]:
            sys.exit(f"{mid}: {rel} 不是原样 (上一条没还原干净?), 拒跑")
        text = pristine[rel].decode("utf-8")
        if text.count(old) != 1:
            sys.exit(f"{mid}: 原文在 {rel} 里出现 {text.count(old)} 次 (应为 1 次), 拒跑")
        try:
            path.write_text(text.replace(old, new), encoding="utf-8")
            back = path.read_text(encoding="utf-8")
            applied = sha(path) != pristine_sha[rel] and (new == "" or back.count(new) >= 1) \
                and back == text.replace(old, new)
            if not applied:
                sys.exit(f"{mid}: 变异没有写进去")
            summary, failed, first = run_tests()
        finally:
            path.write_bytes(pristine[rel])
        if sha(path) != pristine_sha[rel]:
            sys.exit(f"{mid}: 还原后 sha 对不上")
        hit = [e for e in expect if any(e in f for f in failed)]
        ok = bool(hit) and "error" not in summary.split("in ")[0]
        killed += ok
        rows.append(f"| {mid} | {what} | 是 | `{summary}` | {'是 (' + ', '.join(hit) + ')' if hit else '**否 ⚠**'}"
                    f"{'' if ok or not hit else ' (但有 collection error ⚠)'} | "
                    f"{'<br>'.join(failed[:6])}{' …' if len(failed) > 6 else ''} | {first[:260].replace('|', '/')} |")
        print(rows[-1][:300], flush=True)
    for f in pristine:
        assert sha(ROOT / f) == pristine_sha[f]
    rows += ["", f"结果: {killed} / {ran} 条变异被钉住它的用例打红; 全部文件已还原 (sha256 与变异前一致)。"]
    out_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(rows[-1])


if __name__ == "__main__":
    main()
