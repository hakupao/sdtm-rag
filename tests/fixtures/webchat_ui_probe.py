"""真浏览器里把 webchat 界面上「人看得见的字」抓成结构化清单 (3.4c 的私有档基线 / 英文完整性检查共用)。

不是测试文件 (文件名不以 test_ 开头): tests/test_webchat_i18n_browser.py 导入它;
重录基线也经它 (见该测试文件的 docstring)。

抓的范围 = 可见文本 (innerText, 按行) + 所有元素上的 title / placeholder / aria-label + <title> + <html lang>。
hidden 的元素 innerText 本来就不含; 属性类的只收元素本身可见的 (祖先 hidden ⇒ 不收)。
"""
from __future__ import annotations

import json
import socket
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import uvicorn

WEBCHAT = Path(__file__).resolve().parents[2] / "webchat"

# 私有档 /api/info: 没有 tier / providers / quota (P2 前的形状) + 联邦开着 (study 范围控件、ST01 示例题都会出来)
# + 两个可选模型 (一个验过一个没验过: 「未验证」提示在切换模型时显隐)。
PRIVATE_INFO = {
    "default_model": "anthropic/claude-sonnet-5-5",
    "federation": True,
    "selectable_models": [
        {"id": "opus-5", "label": "Claude Opus 5", "model": "anthropic/claude-opus-5", "verified": True},
        {"id": "sonnet-5-5", "label": "Claude Sonnet 5.5", "model": "anthropic/claude-sonnet-5-5",
         "verified": False},
    ],
}

# 公开档 /api/info 的形状 (本机公开档实例 2026-11-29 实际返回的键; providers 只留两家)。
PUBLIC_INFO = {
    "top_k": 15, "web_search": True, "index_fresh": True, "tier": "public",
    "selectable_models": [{"id": "haiku-5-5", "label": "Claude Haiku 5.5", "verified": False,
                           "max_output_tokens": 16000}],
    "providers": [
        {"id": "anthropic", "label": "Anthropic", "byok": True, "base_fixed": True,
         "models": [{"id": "claude-haiku-5-5", "label": "Claude Haiku 5.5",
                     "capabilities": {"tools": True, "vision": True, "context_tokens": 1000000}}]},
        {"id": "qwen", "label": "通义千问 (阿里云百炼)", "byok": True, "base_fixed": True,
         "models": [{"id": "qwen3-max", "label": "Qwen3 Max",
                     "capabilities": {"tools": True, "vision": False, "context_tokens": 258048}}]},
    ],
    "quota": {"free_remaining": 10, "free_per_day": 10, "reset_at": "2026-11-30T00:00:00Z", "byok": False},
}

# 私有档实例开了自带 key (settings.byok_enabled): /api/info 多一个 providers, 仍没有 tier / quota。
PRIVATE_BYOK_INFO = {**PRIVATE_INFO, "providers": PUBLIC_INFO["providers"]}

ANSWER_FRAMES = [
    ("sources", {"sources": [{"chunk_id": "c1", "source": "domains/AE.md", "domain": "AE", "file_type": "spec",
                              "section": "§1", "similarity": 0.9, "text_preview": "AETERM"}],
                 "routed_corpus": None}),
    ("token", {"text": "AETERM is the verbatim term."}),
    ("done", {"model_id": "sonnet-5-5", "verified": False, "web_status": "off", "web_searches_ok": 0,
              "models_used": ["sonnet-5-5"], "fell_back": False, "continue_rounds": 1, "truncated": False}),
]

_DUMP_JS = """
() => {
  const visible = (el) => { for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
    if (e.hidden) return false; const cs = getComputedStyle(e);
    if (cs.display === "none" || cs.visibility === "hidden") return false; } return true; };
  const attrs = [];
  for (const el of document.querySelectorAll("*")) {
    if (!visible(el)) continue;
    for (const a of ["title", "placeholder", "aria-label"]) {
      const v = el.getAttribute(a);
      if (v) attrs.push(`${a}@${el.id || el.className || el.tagName.toLowerCase()}=${v}`);
    }
  }
  // <select> 的 innerText 在 Chromium 里会把所有 option 拼进来; 选项另列, 正文里只留当前选中的那个。
  const options = [...document.querySelectorAll("select")].filter(visible)
    .flatMap((s) => [...s.options].map((o) => `option@${s.id}=${o.textContent}`));
  const lines = document.body.innerText.split("\\n").map((s) => s.trim()).filter(Boolean);
  return { title: document.title, lang: document.documentElement.lang, lines, attrs, options };
}
"""


def dump(page) -> dict:
    return page.evaluate(_DUMP_JS)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Live:
    """真 uvicorn + 真 create_app() (私有档 Settings, lifespan 关), 静态文件是真实的 webchat/;
    /api/* 由调用方用 page.route 在浏览器侧截走 (同 test_webchat_stream_render.py 的 live 夹具)。
    webchat: 换一棵静态文件树 (录基线时指向从旧提交导出的 webchat/)。"""

    def __init__(self, webchat: Path = WEBCHAT):
        self._webchat = Path(webchat)

    def __enter__(self):
        from server import main as main_mod
        from server.config import Settings

        self._old = main_mod._WEBCHAT_DIR
        main_mod._WEBCHAT_DIR = self._webchat
        settings = Settings(federation_enabled=False, study_lookup_enabled=False,
                            study_docs_enabled=False, rate_limit_enabled=False, auth_enabled=False,
                            instance="private")
        port = free_port()
        self._server = uvicorn.Server(uvicorn.Config(main_mod.create_app(settings), host="127.0.0.1",
                                                     port=port, lifespan="off", log_level="warning"))
        self._t = threading.Thread(target=self._server.run, daemon=True)
        self._t.start()
        deadline = time.monotonic() + 15
        while not self._server.started:
            if time.monotonic() > deadline or not self._t.is_alive():
                self._server.should_exit = True
                raise RuntimeError("uvicorn 没起来")
            time.sleep(0.05)
        return SimpleNamespace(url=f"http://127.0.0.1:{port}/")

    def __exit__(self, *exc):
        from server import main as main_mod

        self._server.should_exit = True
        self._t.join(timeout=15)
        main_mod._WEBCHAT_DIR = self._old


def stub(page, info, *, ask=None, flag_status=200):
    """/api/info 固定; /api/ask_stream: ask = 帧列表 (一次吐完) 或 (status, json 体) 表示开流前被拒。"""
    page.route("**/api/info", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps(info)))

    def sse(route):
        if isinstance(ask, tuple):
            status, body = ask
            route.fulfill(status=status, content_type="application/json", body=json.dumps(body))
            return
        body = b"".join(f"event: {ev}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode()
                        for ev, data in (ask or ANSWER_FRAMES))
        route.fulfill(status=200, content_type="text/event-stream", body=body)

    page.route("**/api/ask_stream", sse)
    page.route("**/api/flag", lambda r: r.fulfill(status=flag_status, content_type="application/json",
                                                  body='{"ok": true}'))


def ready(page, url):
    page.goto(url)
    page.wait_for_selector(".empty h1")
    page.wait_for_selector("#model-select option", state="attached")
    page.wait_for_timeout(150)   # applyTierInfo 在模型表之后同一轮里跑; 留一拍给重画


def ask(page, text):
    page.fill("#input", text)
    page.press("#input", "Enter")


def private_states(page, url) -> dict:
    """私有档的五个界面状态 → {状态名: dump}。重录基线与比对走同一个函数, 步骤不会漂。"""
    out = {}
    stub(page, PRIVATE_INFO)
    ready(page, url)
    out["empty"] = dump(page)
    page.click("#settings-btn")
    page.wait_for_selector("#settings-panel:not([hidden])")
    out["settings"] = dump(page)
    page.keyboard.press("Escape")
    page.select_option("#model-select", "sonnet-5-5")     # 没验过的模型 ⇒ 「未验证」提示出现
    ask(page, "What is AETERM?")
    page.wait_for_selector(".turn-tools .flag-btn")
    page.hover(".turn.assistant")
    out["answered"] = dump(page)
    page.click(".turn-tools .flag-btn")
    page.wait_for_selector(".flag-box textarea")
    out["flag_open"] = dump(page)
    page.click(".flag-cancel")
    page.unroute("**/api/ask_stream")
    page.route("**/api/ask_stream", lambda r: r.fulfill(status=500, content_type="text/plain", body="boom"))
    ask(page, "second question")
    page.wait_for_selector(".retry")
    out["error"] = dump(page)
    return out


def launch(pw):
    """playwright 自带的 chromium 优先, 没有就用本机的 Google Chrome; 都不行抛出原异常 (测试里转成 skip)。"""
    try:
        return pw.chromium.launch()
    except Exception:  # noqa: BLE001
        return pw.chromium.launch(channel="chrome")


def private_byok_state(page, url) -> dict:
    """私有档 + 实例开了自带 key: 设置面板打开、选了一家服务商时的界面 (key 的说明文字在这里)。"""
    stub(page, PRIVATE_BYOK_INFO)
    ready(page, url)
    page.click("#settings-btn")
    page.wait_for_selector("#settings-panel:not([hidden])")
    page.select_option("#byok-provider", "anthropic")
    return dump(page)
