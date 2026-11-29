"""合并后的接缝探针: 新加的最外层中间件 (ForgetKeyMiddleware) 对前端要用的请求有没有影响。

对私有档、公开档各建一个真 create_app() (不跑 lifespan, 不碰索引; /api/info 要的检索引擎用一个只供取值的桩,
路由、中间件栈、静态文件都是真的), 对首页、前端静态文件、/api/info、/api/health
各发两次: 不带 key 头 / 带一个假的 X-LLM-Api-Key 头。判据 (不满足直接报错):
  - 两次的状态码、正文、响应头 (去掉 date / set-cookie) 完全相同; 不带头的请求不排清扫, 带头的请求排一次;
    唯一允许的差异: 公开档 /api/info 的 quota.byok (带头为 true, 不带为 false) 和随之变化的 content-length ——
    这是 server/quota.py 的 info_fields 原有的行为 (基点 4fe4694 就有; quota.py / router.py / instance.py 自基点没有变),
    不是新中间件带来的; 前端请求 /api/info 时不带 key 头 (webchat/app.js 的 fetch("/api/info") 没有 headers);
  - 最外层中间件就是 ForgetKeyMiddleware;
  - 前端读的 /api/info 字段在响应里都有 (公开档另查 tier / providers / quota)。
没有覆盖: /api/ask_stream (SSE) 和 /api/flag —— 流式响应走完整中间件栈的情形由 tests/test_byok_key_retention.py 的
test_ask_stream_*_leaves_no_holder 钉着 (逐个解析 SSE 事件); 独立审查另用真 uvicorn 实测过流不被截断、首字节不变慢。
用法 (在要查的检出里, 用它自己的 venv):  .venv/bin/python <本文件>
两档各起一个子进程, 环境只给最小的一组 (不继承外面的 SDTM_RAG_*; LITELLM_MODE=PRODUCTION ⇒ litellm 不去读 .env)。
注意: 检出目录里有 .env 时 server/config.py 仍会读它; 要与本机配置无关, 请在没有 .env 的检出 (深度 1 的克隆) 里跑。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from types import SimpleNamespace

sys.path.insert(0, os.getcwd())

from fastapi.testclient import TestClient  # noqa: E402

from server import providers  # noqa: E402
from server.config import Settings  # noqa: E402
from server.main import create_app  # noqa: E402

FAKE = "probe-" + "k" * 24          # 没有任何服务商的 key 形状
PATHS = ["/", "/static/app.js", "/static/style.css", "/static/js/i18n.js", "/static/js/about.js", "/static/js/byok.js",
         "/api/info", "/api/health"]


def snap(r):
    h = {k.lower(): v for k, v in r.headers.items() if k.lower() not in ("date", "set-cookie")}
    return r.status_code, h, r.content


def run(name, settings, expect_info):
    app = create_app(settings)
    # 不跑 lifespan ⇒ 应用上没有检索引擎; /api/info 只读它的几个开关和条数, 给一个桩 (取值与本探针的判据无关)
    app.state.settings = settings
    app.state.rag = SimpleNamespace(collection=SimpleNamespace(count=lambda: 0), structured_lookup_enabled=True,
                                    hybrid_enabled=False, hybrid_fusion=None, prompt_guardrail_enabled=True,
                                    web_search_enabled=False)
    outer = app.user_middleware[0].cls
    assert outer is providers.ForgetKeyMiddleware, outer
    calls = []
    real = providers._schedule_sweep
    providers._schedule_sweep = lambda: calls.append(1)
    try:
        client = TestClient(app)        # 不进 with: 不跑 lifespan
        rows = []
        for p in PATHS:
            n0 = len(calls)
            a = snap(client.get(p))
            n1 = len(calls)
            b = snap(client.get(p, headers={providers.BYOK_KEY_HEADER: FAKE}))
            n2 = len(calls)
            if name == "public" and p == "/api/info":
                ja, jb = json.loads(a[2]), json.loads(b[2])
                assert (ja["quota"]["byok"], jb["quota"]["byok"]) == (False, True), (ja["quota"], jb["quota"])
                jb["quota"]["byok"] = False
                ha, hb = dict(a[1]), dict(b[1])
                ha.pop("content-length"), hb.pop("content-length")
                assert (a[0], ha, ja) == (b[0], hb, jb), f"{name} {p}: 除 quota.byok 外还有别的差异"
            else:
                assert a == b, f"{name} {p}: 带不带 key 头结果不同: {a[0]} vs {b[0]}"
            assert FAKE.encode() not in b[2] and FAKE not in repr(b[1]), f"{name} {p}: 响应里出现了 key"
            assert (n1 - n0, n2 - n1) == (0, 1), f"{name} {p}: 清扫次数 (不带头, 带头) = {(n1 - n0, n2 - n1)}"
            rows.append((p, a[0], len(a[2])))
        assert all(s == 200 for _p, s, _n in rows), rows
        assert all(n > 0 for _p, _s, n in rows), rows
        info = client.get("/api/info").json()
        missing = [k for k in expect_info if k not in info]
        assert not missing, f"{name}: /api/info 缺字段 {missing}"
        print(f"{name}: 最外层 = {outer.__name__}; {len(rows)} 个路径 × 2 (不带 / 带 key 头) 状态码、正文、响应头相同"
              f"{' (/api/info 只差 quota.byok 与 content-length)' if name == 'public' else ''}; "
              f"带头的请求各排 1 次清扫, 不带头 0 次")
        for p, s, n in rows:
            print(f"   {p:<22} {s}  {n} bytes")
        print(f"   /api/info 键 ({len(info)}): {sorted(info)}")
    finally:
        providers._schedule_sweep = real


MODEL = "anthropic/claude-haiku-5-5"
# 公开档的环境照 p3_4c_local_public.sh (本机近似, 不是线上配置的副本); key 是占位串, 本探针不发任何出站请求
PUBLIC_ENV = {
    "SDTM_RAG_INSTANCE": "public", "SDTM_RAG_VISITOR_SECRET": "probe-" + "s" * 32,
    "SDTM_RAG_QUOTA_TRUSTED_PROXIES": "127.0.0.2", "SDTM_RAG_QUOTA_FREE_PER_DAY": "10",
    "SDTM_RAG_SELECTABLE_MODELS": '[{"id":"haiku-5-5","label":"Claude Haiku 5.5","model":"' + MODEL
                                  + '","verified":false,"max_output_tokens":16000}]',
    "SDTM_RAG_DEFAULT_MODEL": MODEL, "SDTM_RAG_HARD_MODEL": MODEL, "SDTM_RAG_LIGHT_MODEL": MODEL,
    "SDTM_RAG_FALLBACK_MODEL": MODEL, "SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS": "16000",
    "SDTM_RAG_HARD_MAX_OUTPUT_TOKENS": "16000", "SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS": "16000",
    "SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS": "16000", "SDTM_RAG_WEB_SEARCH_ENABLED": "false",
    "ANTHROPIC_API_KEY": "placeholder-not-a-key", "OPENAI_API_KEY": "placeholder-not-a-key",
}
PRIVATE_ENV = {"SDTM_RAG_INSTANCE": "private", "SDTM_RAG_AUTH_ENABLED": "false"}
# 前端读的 /api/info 字段: app.js loadModelName (default_model / federation / selectable_models) +
# js/byok.js normalizeInfo (tier / providers / quota / selectable_models / web_search)。
# 公开档的响应本来就不带 default_model / federation (instance.shape_info 裁掉; 前端对缺键有兜底: `info.default_model || ""`、`!info.federation`)。
EXPECT = {"private": ["default_model", "federation", "selectable_models", "web_search"],
          "public": ["selectable_models", "web_search", "tier", "providers", "quota"]}


def main():
    if len(sys.argv) == 2:               # 子进程: 环境已由父进程备好, Settings 从环境读
        name = sys.argv[1]
        run(name, Settings(), EXPECT[name])
        return
    import subprocess

    for name, extra in (("private", PRIVATE_ENV), ("public", PUBLIC_ENV)):
        with tempfile.TemporaryDirectory() as d:
            env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", d), "LANG": "en_US.UTF-8",
                   "LITELLM_MODE": "PRODUCTION", "SDTM_RAG_DATA_DIR_OVERRIDE": d, "SDTM_RAG_RATE_LIMIT_ENABLED": "false",
                   "SDTM_RAG_FEDERATION_ENABLED": "false", "SDTM_RAG_STUDY_LOOKUP_ENABLED": "false",
                   "SDTM_RAG_STUDY_DOCS_ENABLED": "false", **extra}
            r = subprocess.run([sys.executable, __file__, name], env=env, cwd=os.getcwd())
            if r.returncode:
                raise SystemExit(f"{name}: 探针失败 (退出码 {r.returncode})")
    print("PASS")


if __name__ == "__main__":
    main()
