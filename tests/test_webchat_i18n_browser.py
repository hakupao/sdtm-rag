"""真浏览器闸 (3.4c): 私有档中文界面逐字不变 / 英文界面没有漏翻 / 语言默认值与切换 / 窄屏布局 / 关于。

为什么真浏览器: 这些都是"人实际看到什么"的断言 —— 哪些元素可见、innerText 是什么、390px 宽时谁压住了谁,
node 里的假 DOM 回答不了。/api/* 在浏览器侧用 page.route 截走 (同 test_webchat_stream_render.py), 静态文件是真实的 webchat/。
没装 playwright ⇒ 本文件可见地 skip (装法见 test_webchat_cache_browser.py)。

私有档基线 tests/fixtures/webchat_private_baseline.json 是用 3.4c 动手之前的提交 (4fe4694) 的前端文件录的:
五个界面状态 × zh-CN / ja-JP 两种浏览器语言的可见文字 + title / placeholder / aria-label
(其中「未验证」那行提示 2026-11-29 有意改写, 比对时按 `_with_new_warning` 换成新句; 基线文件本身不动);
另有第六个状态 `settings_own_key` (私有档实例开了自带 key 时的设置面板), 由单独一条测试比对。
3.4c 给两档都加了语言切换和关于两个入口, 所以比对口径 = 「基线逐字、按原顺序都在 + 多出来的恰好是 _ADDED_*」。
重录前五个状态 (只在有意改私有档中文界面时; `settings_own_key` 是从旧提交导出的文件树录的, 这条命令不动它):
    WEBCHAT_BASELINE_REGEN=1 .venv/bin/python -m pytest tests/test_webchat_i18n_browser.py -k baseline -o addopts=""
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

pw_api = pytest.importorskip(
    "playwright.sync_api",
    reason="真浏览器闸需要 playwright (dev-only 可选; 装法见 test_webchat_cache_browser.py)",
)

from tests.fixtures import webchat_ui_probe as P  # noqa: E402

_BASELINE = Path(__file__).parent / "fixtures" / "webchat_private_baseline.json"

# 「未验证」那行提示 2026-11-29 按协调方的裁定改写成访客看得懂的话, 两档用同一句 ⇒ 私有档里这一行跟着变。
# 这是「私有档中文界面逐字不变」的第二个有意例外 (第一个是开了自带 key 时的 key 说明); 其余行仍逐字比对。
_OLD_WARNING = "⚠ 该模型的反捏造边界未在其上验证"
_NEW_WARNING = "⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。"
# 哪几个基线状态里有这一行: 选了没验过的模型之后的三个 (空状态和设置面板是在换模型之前抓的)。
_STATES_WITH_WARNING = {"answered", "flag_open", "error"}


# 第三个有意例外 (2026-12-10 对外内容审查 R-3 / R-6, 主人裁定): 站名统一为「SDTM Pedia 问答」, 几句口语改书面语。
# 两档共用一份文案表, 私有档中文界面跟着变; 比对时把基线里的旧句按此表换成新句 (基线文件本身不动)。
_REWORDED_2026_12_10 = {
    "SDTM 知识库助手": "SDTM Pedia 问答",
    "问点关于 SDTM 的……": "请输入与 SDTM 相关的问题……",
    "基于 CDISC SDTM IG / Model / 术语表的检索增强问答。回答附来源, 请以标准原文为准。":
        "基于 CDISC SDTMIG、SDTM 模型与受控术语的检索增强问答。回答附来源，请以标准原文为准。",
    "哪里答错/答弱? 期望是什么? (可留空)": "请说明回答中的错误或不足，以及期望的内容（可留空）",
}


# 第四个有意例外 (2026-12-18 文案长尾): 中文格全角标点 + 书面语, 私有档的检索范围 / 研读包 / 库判定 / 确定性核验 / 画面页标签
# 由日文 / 口语改为规范中文。逐句「原文 → 新文」= webchat/tests/zh_reworded_2026_12_18.json (与 node 测试共用一份);
# 带占位符的 (「模型: {label} ⚠未验证」「来源 ({n})」…) 按模板匹配整行。基线文件本身仍不动。
_REWORDED_2026_12_18 = {v["old"]: v["new"] for v in json.loads(
    (Path(__file__).parents[1] / "webchat" / "tests" / "zh_reworded_2026_12_18.json").read_text(encoding="utf-8")).values()}
# 设置面板的小标题有 text-transform: uppercase, innerText 里 key 是大写的
_REWORDED_2026_12_18["自己的 API KEY (可选)"] = "自己的 API KEY（可选）"


def _template_re(old: str) -> re.Pattern:
    parts = re.split(r"\{(\w+)\}", old)
    rx = "".join(re.escape(p) if i % 2 == 0 else f"(?P<{p}>.+?)" for i, p in enumerate(parts))
    return re.compile(rx + r"\Z")


_TEMPLATES_2026_12_18 = [(_template_re(o), n) for o, n in _REWORDED_2026_12_18.items() if re.search(r"\{\w+\}", o)]


def _reword_one(val: str) -> str:
    val = _REWORDED_2026_12_10.get(val, val)
    if val in _REWORDED_2026_12_18:
        return _REWORDED_2026_12_18[val]
    for rx, new in _TEMPLATES_2026_12_18:
        m = rx.match(val)
        if m:
            return re.sub(r"\{(\w+)\}", lambda g: m.group(g.group(1)) if g.group(1) in m.groupdict() else g.group(0), new)
    return val


def _reword(x: str) -> str:
    """整行等于旧句 ⇒ 换新句; 属性行 / 选项行 (`placeholder@input=旧句`) 的取值等于旧句 ⇒ 换取值。先 2026-12-10, 再 2026-12-18。"""
    got = _reword_one(x)
    if got != x:
        return got
    head, sep, val = x.partition("=")
    return head + sep + _reword_one(val) if sep else x


def _with_new_warning(lines: list[str]) -> list[str]:
    return [_reword(_NEW_WARNING if x == _OLD_WARNING else x) for x in lines]


# 3.4c 以来在私有档界面上多出来的东西, 一共就这些 (多一个少一个都红)。
# 2026-12 第二轮: 语言入口从「EN」切换钮改成语言菜单 (钮上写当前语言「中文」, 菜单收着时不可见);
# 设置面板最上面多了「主题」一节 (三个图标钮, 只有 title / aria-label)。
_ADDED_LINES = ["中文"]
_ADDED_ATTRS = ["title@lang-btn=语言", "aria-label@lang-btn=语言: 中文",
                "title@about-btn=关于", "aria-label@about-btn=关于"]
_ADDED_SETTINGS_LINES = ["主题"]
_ADDED_SETTINGS_ATTRS = ["aria-label@seg=主题", "title@theme-system=跟随系统", "aria-label@theme-system=跟随系统",
                         "title@theme-light=浅色", "aria-label@theme-light=浅色",
                         "title@theme-dark=深色", "aria-label@theme-dark=深色"]
_SETTINGS_STATES = {"settings", "settings_own_key"}


def _added(name: str) -> tuple[list[str], list[str]]:
    if name in _SETTINGS_STATES:
        return _ADDED_LINES + _ADDED_SETTINGS_LINES, _ADDED_ATTRS + _ADDED_SETTINGS_ATTRS
    return _ADDED_LINES, _ADDED_ATTRS

_CJK = re.compile(r"[぀-ヿ一-鿿]")
# 公开档首屏的多语言示例题 (2026-12 第二轮): 固定用中文 / 日文写, 在任何界面语言里都一样 (webchat/js/render.js MULTI_EXAMPLES)。
_EX_ZH = "AE 域中 AESER 与 AESEV 的区别是什么？"
_EX_JA = "SUPPQUAL はどのような場合に使いますか？AE の例を挙げてください。"
# 英文界面里允许出现的中日文: 公开档的中文 / 日文示例题和它们的语言标签、语言名 (各用自己的文字写),
# 以及服务端给的服务商名字 (/api/info 的 label, 不归界面管)。
_EN_ALLOWED = (_EX_ZH, _EX_JA, "通义千问 (阿里云百炼)", "日本語", "中文")      # 长的在前: 逐个抹掉再查剩下的
_TITLES = {"zh": "SDTM Pedia 问答", "en": "SDTM Pedia Q&A", "ja": "SDTM Pedia Q&A"}

_EXHAUSTED = (429, {"detail": {"code": "free_quota_exhausted", "message": "今日免费提问次数已用完",
                               "remaining": 0, "reset_at": "2026-11-30T00:00:00Z"}})


@pytest.fixture(scope="module")
def live():
    with P.Live() as srv:
        yield srv


@pytest.fixture(scope="module")
def browser():
    with pw_api.sync_playwright() as pw:
        try:
            b = P.launch(pw)
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"没有可用的 chromium/chrome: {exc}")
        yield b
        b.close()


def _page(browser, locale="zh-CN", size=(1280, 800)):
    ctx = browser.new_context(locale=locale, viewport={"width": size[0], "height": size[1]})
    return ctx, ctx.new_page()


_SIDEBAR_W = "getComputedStyle(document.getElementById('sidebar')).width"


def _wait_eval(page, expr: str, ok, timeout_ms: int = 3000):
    """轮询 page.evaluate 直到 ok(值)。不用 page.wait_for_function: 它在页面里 eval 字符串, 被本站的 CSP
    (script-src 'self', 没有 unsafe-eval) 拦下。"""
    waited, val = 0, None
    while waited <= timeout_ms:
        val = page.evaluate(expr)
        if ok(val):
            return val
        page.wait_for_timeout(50)
        waited += 50
    raise AssertionError(f"{expr} 一直是 {val!r}")


def _minus(items: list[str], added: list[str]) -> list[str]:
    """从 items 里按顺序各拿掉一次 added 的每一项; 拿不到 ⇒ 断言失败 (说明"该多出来的"没出来)。"""
    out = list(items)
    for a in added:
        assert a in out, f"预期新增的 {a!r} 没有出现"
        out.remove(a)
    return out


# ── 私有档: 中文界面逐字不变 ──────────────────────────────────────────────

@pytest.mark.parametrize("locale", ["zh-CN"])
def test_private_tier_chinese_ui_is_the_baseline_plus_two_entry_points(live, browser, locale):
    """私有档 + 中文浏览器 (没选过语言): 五个状态的可见文字与属性 = 3.4c 之前的基线 + 语言、关于两个入口 (+ 设置里的主题)。
    基线文件里的 ja-JP 那份不再比对: 2026-12-10 起日文浏览器默认是日文界面 (主人定的语言规则), 见
    test_private_tier_japanese_browser_gets_the_japanese_ui。基线文件本身没有重录。"""
    ctx, page = _page(browser, locale)
    try:
        states = P.private_states(page, live.url)
    finally:
        ctx.close()
    if os.environ.get("WEBCHAT_BASELINE_REGEN") == "1":
        data = json.loads(_BASELINE.read_text(encoding="utf-8")) if _BASELINE.exists() else {}
        data.setdefault(locale, {}).update(states)
        _BASELINE.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        pytest.skip("基线已重录")
    base = json.loads(_BASELINE.read_text(encoding="utf-8"))[locale]
    assert sorted(states) == ["answered", "empty", "error", "flag_open", "settings"]
    assert sorted(base) == [*sorted(states), "settings_own_key"]
    for name, got in states.items():
        want = base[name]
        assert len(want["lines"]) >= 20, f"{name}: 基线只有 {len(want['lines'])} 行 —— 基线文件坏了?"
        assert got["lang"] == want["lang"] == "zh", name
        assert got["title"] == _reword(want["title"]), name
        # 前提自查: 基线里旧句恰好出现在预期的那三个状态里, 各一次 —— 否则下面的替换是在比一个不存在的东西
        assert want["lines"].count(_OLD_WARNING) == (1 if name in _STATES_WITH_WARNING else 0), name
        assert _OLD_WARNING not in got["lines"], f"{name}: 旧的内部用语还在"
        add_lines, add_attrs = _added(name)
        assert _minus(got["lines"], add_lines) == _with_new_warning(want["lines"]), f"{name}: 可见文字变了"
        assert _minus(got["attrs"], add_attrs) == [_reword(x) for x in want["attrs"]], f"{name}: title / placeholder / aria-label 变了"
        assert got["options"] == [_reword(x) for x in want["options"]], f"{name}: 下拉选项变了"


# 3.4c 之前设置面板里的那句 key 说明 (两档共用)。核实后改写了: 浏览器里是明文存的、服务器内存里会留, 旧句都没说。
_OLD_KEY_HINT = "key 只存在本浏览器 (独立存储项), 只随请求头经本站转给所选服务商; 服务端不落盘、不写日志。用自己的 key 不占免费额度。"
_NEW_PRIVATE_KEY_HINT = ("key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; "
                         "服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。")


@pytest.mark.parametrize("locale", ["zh-CN"])
def test_private_tier_with_own_key_enabled_changes_only_the_key_note(live, browser, locale):
    """「私有档中文界面逐字不变」的一个**有意的例外** (独立审查 M2): 实例开了自带 key 的私有档, 设置面板里那句 key 说明
    换成了核实过的版本, 下面多一个通到「关于」的链接。除此之外 (和两个新入口) 这个状态也逐字不变。"""
    ctx, page = _page(browser, locale)
    try:
        got = P.private_byok_state(page, live.url)
    finally:
        ctx.close()
    want = json.loads(_BASELINE.read_text(encoding="utf-8"))[locale]["settings_own_key"]
    assert want["lines"].count(_OLD_KEY_HINT) == 1, "基线里没有旧的 key 说明 —— 基线文件坏了?"
    expected = []
    for line in want["lines"]:
        expected += [_reword(_NEW_PRIVATE_KEY_HINT), _reword("key 的保存和使用 · 详细说明")] if line == _OLD_KEY_HINT else [_reword(line)]
    add_lines, add_attrs = _added("settings_own_key")
    assert _minus(got["lines"], add_lines) == expected
    assert "Cloudflare" not in "\n".join(got["lines"])             # 私有站不经 Cloudflare, 说明里不能出现
    assert _minus(got["attrs"], add_attrs) == [_reword(x) for x in want["attrs"]]
    assert got["options"] == [_reword(x) for x in want["options"]]
    assert got["lang"] == "zh"


def test_private_tier_has_no_public_only_elements(live, browser):
    ctx, page = _page(browser)
    try:
        P.stub(page, P.PRIVATE_INFO)
        P.ready(page, live.url)
        assert page.locator(".note").count() == 0
        assert page.locator(".examples .example").count() == 4          # 联邦开着: 含研究那道示例题
        for sel in ("#quota-badge", "#quota-note", "#about", "#side-backdrop"):
            assert not page.locator(sel).is_visible(), sel
        page.click("#about-btn")
        page.wait_for_selector("#about:not([hidden])")
        secs = page.eval_on_selector_all("#about-body > section", "els => els.map(e => e.dataset.sec)")
        assert secs == ["what", "source", "official", "feedback"]
        text = page.inner_text("#about-body")
        assert "本实例另外接入了内部研究资料" in text       # 联邦开着的私有档如实说
        for s in ("免费", "Cloudflare", "公开演示站"):
            assert s not in text, s
    finally:
        ctx.close()


# ── 语言默认值与切换 ──────────────────────────────────────────────────────

@pytest.mark.parametrize(("info_name", "locale", "want"), [
    ("public", "zh-CN", "zh"), ("public", "en-US", "en"), ("public", "ja-JP", "ja"), ("public", "de-DE", "en"),
    ("private", "zh-CN", "zh"), ("private", "en-US", "en"), ("private", "ja-JP", "ja"), ("private", "de-DE", "en"),
])
def test_default_language_follows_the_browser_and_the_tier(live, browser, info_name, locale, want):
    """没选过语言 (2026-12-10 主人定, 两档相同): 浏览器中文 ⇒ 中文, 日文 ⇒ 日文, 英文 ⇒ 英文, 其它语言 ⇒ 英文。
    (2026-11-29 的旧规则在私有档把日文 / 其它语言浏览器显示成中文; 这条测试的私有档那两格因此改了期望值。)"""
    ctx, page = _page(browser, locale)
    try:
        P.stub(page, P.PUBLIC_INFO if info_name == "public" else P.PRIVATE_INFO)
        P.ready(page, live.url)
        assert page.evaluate("document.documentElement.lang") == want
        assert page.inner_text(".empty h1") == _TITLES[want]
        assert page.title() == _TITLES[want]
        assert page.evaluate("localStorage.getItem('sdtm_ui_lang')") is None, "没点过切换就不该写选择"
        assert page.get_attribute("#lang-opt-auto", "aria-pressed") == "true"
    finally:
        ctx.close()


def _pick_lang(page, choice: str):
    page.click("#lang-btn")
    page.wait_for_selector("#lang-menu:not([hidden])")
    page.click(f"#lang-opt-{choice}")
    assert not page.locator("#lang-menu").is_visible(), "选完菜单要收起"


def test_language_choice_is_remembered_across_reloads(live, browser):
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert page.inner_text("#lang-btn") == "中文"
        assert not page.locator("#lang-menu").is_visible()
        _pick_lang(page, "en")
        assert page.evaluate("document.documentElement.lang") == "en"
        assert page.inner_text(".empty h1") == "SDTM Pedia Q&A"
        assert page.inner_text("#lang-btn") == "English"
        assert page.get_attribute("#input", "placeholder") == "Ask a question about SDTM…"
        assert page.evaluate("localStorage.getItem('sdtm_ui_lang')") == "en"
        P.ready(page, live.url)                                   # 重新打开: 浏览器是中文, 但选过英文
        assert page.evaluate("document.documentElement.lang") == "en"
        assert page.inner_text(".empty h1") == "SDTM Pedia Q&A"
        _pick_lang(page, "ja")
        assert page.inner_text(".empty h1") == "SDTM Pedia Q&A"
        assert page.get_attribute("#input", "placeholder") == "SDTM に関する質問を入力…"
        assert page.evaluate("localStorage.getItem('sdtm_ui_lang')") == "ja"
        assert page.get_attribute("#lang-opt-ja", "aria-pressed") == "true"
        _pick_lang(page, "auto")                                  # 跟随系统: 忘掉选择, 回到浏览器语言
        assert page.inner_text(".empty h1") == "SDTM Pedia 问答"
        assert page.evaluate("localStorage.getItem('sdtm_ui_lang')") is None
        P.ready(page, live.url)
        assert page.evaluate("document.documentElement.lang") == "zh"
        # Esc / 点外面也能收起菜单
        page.click("#lang-btn")
        page.wait_for_selector("#lang-menu:not([hidden])")
        page.keyboard.press("Escape")
        assert not page.locator("#lang-menu").is_visible()
        page.click("#lang-btn")
        page.click(".empty h1")
        assert not page.locator("#lang-menu").is_visible()
    finally:
        ctx.close()


# ── 英文界面: 机械查漏翻 ──────────────────────────────────────────────────

def _cjk_leftovers(d: dict) -> list[str]:
    out = []
    for s in [d["title"], *d["lines"], *d["attrs"], *d["options"]]:
        rest = s
        for ok in _EN_ALLOWED:
            rest = rest.replace(ok, "")
        if _CJK.search(rest):
            out.append(s)
    return out


def test_english_ui_has_no_chinese_left_in_any_public_state(live, browser):
    """公开档 + 英文: 空状态、设置 (选了服务商)、关于、答完一题、标记框、额度用完、服务错误 —— 可见文字和属性里没有中日文。"""
    ctx, page = _page(browser, "en-US")
    seen = {}
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        page.click(".notes-fold > summary")                 # 2026-12: 四段说明折叠了, 点开再扫
        seen["empty"] = P.dump(page)
        assert any("free questions per day" in x for x in seen["empty"]["lines"])
        page.click("#settings-btn")
        page.wait_for_selector("#settings-panel:not([hidden])")
        page.select_option("#byok-provider", "anthropic")
        seen["settings"] = P.dump(page)
        page.click("#byok-more")
        page.wait_for_selector("#about:not([hidden])")
        seen["about"] = P.dump(page)
        page.keyboard.press("Escape")
        assert not page.locator("#settings-panel").is_visible()     # 从设置里点开关于时, 设置面板已收起
        page.click("#settings-btn")
        page.select_option("#byok-provider", "")        # 回到本站额度
        page.keyboard.press("Escape")
        P.ask(page, "What is AETERM?")
        page.wait_for_selector(".turn-tools .flag-btn")
        page.click(".src-snippet > summary")                # 来源卡片的折叠片段也点开扫
        page.hover(".turn.assistant")
        page.click(".turn-tools .flag-btn")
        page.wait_for_selector(".flag-box textarea")
        seen["answered_flag_open"] = P.dump(page)
        page.click(".flag-cancel")
        page.unroute("**/api/ask_stream")
        page.route("**/api/ask_stream", lambda r: r.fulfill(
            status=_EXHAUSTED[0], content_type="application/json", body=json.dumps(_EXHAUSTED[1])))
        P.ask(page, "one more")
        page.wait_for_selector(".open-settings")
        seen["exhausted"] = P.dump(page)
        page.unroute("**/api/ask_stream")
        page.route("**/api/ask_stream", lambda r: r.fulfill(status=500, content_type="text/plain", body="boom"))
        P.ask(page, "and another")
        page.wait_for_selector(".retry")
        seen["error"] = P.dump(page)
    finally:
        ctx.close()
    assert len(seen) == 6
    for name, d in seen.items():
        assert d["lang"] == "en", name
        assert len(d["lines"]) >= 15, f"{name}: 只抓到 {len(d['lines'])} 行 —— 抓取失效?"
        assert _cjk_leftovers(d) == [], f"{name}: 英文界面里还有中文"
    # 额度用完: 徽标归零、输入框下常驻提示、给的是「去填 key」而不是「重试」
    ex = "\n".join(seen["exhausted"]["lines"])
    assert "Free questions left today: 0/10" in ex
    assert ex.count("Today's free questions are used up") == 2      # 气泡里一次 + 输入框下一次
    assert "Add your own API key in Settings" in ex
    assert "Server error 500" in "\n".join(seen["error"]["lines"])


def test_chinese_scan_actually_catches_chinese(live, browser):
    """上一条闸的自证: 同样的抓取 + 同样的判定放到中文界面上必须报出一大堆。否则「没有中文」可能只是没抓到东西。"""
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert len(_cjk_leftovers(P.dump(page))) >= 15
    finally:
        ctx.close()


# ── 公开档空状态 / 关于 ───────────────────────────────────────────────────

def test_public_empty_state_explains_scope_quota_and_own_key(live, browser):
    info = {**P.PUBLIC_INFO, "quota": {**P.PUBLIC_INFO["quota"], "free_per_day": 7, "free_remaining": 7}}
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, info)
        P.ready(page, live.url)
        # 2026-12 换皮: 首屏只留一行折叠 (「每日可免费提问 7 次 · …」, 2026-12-18 改词), 四段说明点开才看得见
        assert page.eval_on_selector(".notes-fold", "d => d.open") is False
        assert page.inner_text(".notes-fold > summary").startswith("每日可免费提问 7 次")
        assert not page.locator(".note").first.is_visible()
        page.click(".notes-fold > summary")
        notes = page.eval_on_selector_all(".note", "els => els.map(e => [e.dataset.note, e.innerText])")
        assert [n[0] for n in notes] == ["ask", "scope", "quota", "byok"]
        assert "不含任何真实临床研究的数据" in notes[1][1]
        assert "免费提问 7 次" in notes[2][1] and "10 次" not in notes[2][1]     # 数字取自 /api/info
        assert page.locator(".examples .example").count() == 3
        page.click(".notes-more")
        page.wait_for_selector("#about:not([hidden])")
        secs = page.eval_on_selector_all("#about-body > section", "els => els.map(e => e.dataset.sec)")
        assert secs == ["what", "source", "official", "quota", "byok", "records", "author", "feedback"]
        links = page.eval_on_selector_all("#about-body a", "els => els.map(a => [a.href, a.target, a.rel])")
        hrefs = [h for h, _t, _r in links]
        assert "https://github.com/hakupao/sdtm-pedia" in hrefs
        assert all(t == "_blank" and "noopener" in r for _h, t, r in links)
        page.keyboard.press("Escape")
        assert not page.locator("#about").is_visible()
        page.click("#quota-badge")                                   # 额度徽标也通到关于 (额度一节)
        page.wait_for_selector("#about:not([hidden])")
        page.click("#about", position={"x": 5, "y": 5})              # 点遮罩关闭
        assert not page.locator("#about").is_visible()
    finally:
        ctx.close()


# ── 窄屏 ─────────────────────────────────────────────────────────────────

def _overflow(page) -> tuple[int, int]:
    return tuple(page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))


@pytest.mark.parametrize("locale", ["zh-CN", "en-US", "ja-JP"])
def test_narrow_screen_layout(live, browser, locale):
    """390px 宽 (3.4c 之前: scrollWidth 532, 标题只剩 46px, 侧栏占着 260px 不收)。"""
    ctx, page = _page(browser, locale, (390, 844))
    try:
        P.stub(page, P.PUBLIC_INFO)
        # 电脑上的偏好是「侧栏展开」: 窄屏不能照着它把侧栏摊开
        page.add_init_script("localStorage.setItem('sdtm_ui_prefs', JSON.stringify({sidebarCollapsed: false}))")
        P.ready(page, live.url)
        sw, iw = _overflow(page)
        assert sw <= iw == 390, f"空状态横向溢出: scrollWidth {sw}"
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert page.locator("#expand-side").is_visible()

        # 顶栏: 标题完整显示, 不被徽标或按钮压住
        box = page.evaluate("""() => { const r = (id) => { const b = document.getElementById(id).getBoundingClientRect();
            return [b.left, b.top, b.right, b.bottom]; };
          const t = document.getElementById('topbar-title');
          return { title: r('topbar-title'), model: r('topbar-model'), quota: r('quota-badge'), lang: r('lang-btn'),
                   gear: r('settings-btn'), clipped: t.scrollWidth > t.clientWidth }; }""")
        assert box["clipped"] is False, "标题被截断"
        assert box["title"][2] - box["title"][0] >= 110, f"标题只有 {box['title'][2] - box['title'][0]:.0f}px 宽"
        assert box["title"][2] <= box["lang"][0] + 1, "标题与语言按钮重叠"
        assert box["model"][1] >= box["title"][3] - 1 and box["quota"][1] >= box["title"][3] - 1, "徽标应在标题下面一行"
        assert box["quota"][2] <= 390 and box["gear"][2] <= 390

        # 侧栏 = 盖在内容上的抽屉: 打开不挤主区; 点遮罩收起; 开合不写偏好
        main_w = page.evaluate("document.getElementById('main').getBoundingClientRect().width")
        page.click("#expand-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w != "0px" and float(w[:-2]) >= 250)
        assert page.locator("#side-backdrop").is_visible()
        assert page.evaluate("document.getElementById('main').getBoundingClientRect().width") == main_w
        assert _overflow(page)[0] <= 390
        page.click("#side-backdrop", position={"x": 370, "y": 400})
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert not page.locator("#side-backdrop").is_visible()
        assert page.evaluate("JSON.parse(localStorage.getItem('sdtm_ui_prefs')).sidebarCollapsed") is False

        # 设置面板 / 关于: 都在屏幕里, 不引入横向滚动
        page.click("#settings-btn")
        page.wait_for_selector("#settings-panel:not([hidden])")
        page.select_option("#byok-provider", "anthropic")
        r = page.evaluate("(() => { const b = document.getElementById('settings-panel').getBoundingClientRect();"
                          " return [b.left, b.right, b.bottom, window.innerHeight]; })()")
        assert r[0] >= 0 and r[1] <= 390 and r[2] <= r[3], f"设置面板超出屏幕: {r}"
        assert _overflow(page)[0] <= 390
        page.click("#byok-more")
        page.wait_for_selector("#about:not([hidden])")
        r = page.evaluate("(() => { const b = document.querySelector('#about .modal-card').getBoundingClientRect();"
                          " return [b.left, b.right, b.bottom, window.innerHeight]; })()")
        assert r[0] >= 0 and r[1] <= 390 and r[2] <= r[3], f"关于面板超出屏幕: {r}"
        assert _overflow(page)[0] <= 390
        page.keyboard.press("Escape")
        page.click("#settings-btn")
        page.select_option("#byok-provider", "")
        page.keyboard.press("Escape")

        # 答完一题
        P.ask(page, "What is AETERM?")
        page.wait_for_selector(".turn-tools .flag-btn")
        assert _overflow(page)[0] <= 390
    finally:
        ctx.close()


def test_wide_screen_sidebar_still_follows_the_saved_preference(live, browser):
    """宽屏行为不变: 收起 / 展开记进偏好, 刷新后保持; 没有遮罩。"""
    ctx, page = _page(browser, "zh-CN", (1280, 800))
    try:
        P.stub(page, P.PRIVATE_INFO)
        P.ready(page, live.url)
        assert page.evaluate("getComputedStyle(document.getElementById('sidebar')).width") == "260px"
        page.click("#collapse-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert page.evaluate("JSON.parse(localStorage.getItem('sdtm_ui_prefs')).sidebarCollapsed") is True
        assert not page.locator("#side-backdrop").is_visible()
        P.ready(page, live.url)
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")          # 收起有 0.18s 的过渡动画
        page.click("#expand-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "260px")
        assert page.evaluate("JSON.parse(localStorage.getItem('sdtm_ui_prefs')).sidebarCollapsed") is False
    finally:
        ctx.close()


# ── 中等宽度 (独立审查 M1): 侧栏展开着占 260px 时, 641–900px 的窗口里主区很窄 ──────────────────

_TOPBAR_GEOM = """() => {
  const bar = document.getElementById('topbar').getBoundingClientRect();
  const out = [];
  for (const id of ['expand-side', 'topbar-title', 'topbar-model', 'quota-badge', 'lang-btn', 'about-btn', 'settings-btn']) {
    const el = document.getElementById(id);
    if (!el || el.hidden || !el.getClientRects().length) continue;
    const r = el.getBoundingClientRect();
    out.push({ id, inside: r.top >= bar.top - 0.5 && r.bottom <= bar.bottom + 0.5 && r.left >= bar.left - 0.5 && r.right <= bar.right + 0.5,
               clipped: el.scrollWidth > el.clientWidth + 1, rect: [r.left, r.top, r.right, r.bottom].map(Math.round) });
  }
  return { bar: [bar.left, bar.top, bar.right, bar.bottom].map(Math.round), items: out,
           overflow: document.documentElement.scrollWidth > window.innerWidth };
}"""

_OWN_KEY = ("localStorage.setItem('sdtm_byok_key_v1', JSON.stringify({provider: 'anthropic', key: '" + "sk-" + "test-0000" + "'}));"
            "localStorage.setItem('sdtm_byok_sel_v1', JSON.stringify({provider: 'anthropic', model: 'claude-haiku-5-5'}));")


@pytest.mark.parametrize(("locale", "col"), [("zh-CN", 0), ("en-US", 1), ("ja-JP", 2)])
def test_quota_badge_title_does_not_mention_a_time_the_badge_does_not_show(live, browser, locale, col):
    """2026-12-18 第二轮: 用自己的 key 时徽标不显示重置时刻 ⇒ title 换成 quota.rulesByok, 不再说「徽标显示的时刻」。"""
    table = _table()
    for own_key, key in ((False, "quota.rules"), (True, "quota.rulesByok")):
        ctx, page = _page(browser, locale)
        try:
            P.stub(page, P.PUBLIC_INFO)
            if own_key:
                page.add_init_script(_OWN_KEY)
            P.ready(page, live.url)
            title = page.get_attribute("#quota-badge", "title")
            assert title == table[key][col], (own_key, title)
            badge = page.inner_text("#quota-badge")
            assert (":" in badge) == (not own_key), badge     # 时刻 (HH:MM) 只在不用自己的 key 时出现
        finally:
            ctx.close()
    assert "徽标显示" not in table["quota.rulesByok"][0] and "badge shows" not in table["quota.rulesByok"][1]


@pytest.mark.parametrize("width", [641, 700, 768, 800, 900, 901, 1024, 1100, 1159, 1161, 1200, 1280])
@pytest.mark.parametrize(("info_name", "locale", "own_key"), [
    ("public", "zh-CN", False), ("public", "en-US", False), ("public", "en-US", True), ("private", "zh-CN", False),
    ("public", "ja-JP", False), ("public", "ja-JP", True),
])
def test_topbar_keeps_everything_inside_at_medium_widths(live, browser, width, info_name, locale, own_key):
    """侧栏展开 (宽屏默认) 时, 顶栏里的每样东西都在顶栏里、标题和徽标上的字都不被截断、页面不横向溢出。
    3.4c 第一版在 641–880px 把徽标挤出了固定高度的顶栏 (4fe4694 是折行但留在顶栏里); 第二版按窗口宽度 900 切,
    英文界面在 901px、自带 key 时在 1024px 徽标被截断 (变异 M35 存活才发现)。现在按主区宽度切 (style.css 的容器查询):
    1159 / 1161 是「有额度徽标」那条界线 (主区 900px) 的两侧。
    own_key: 用自己的 key 时两个徽标的文字最长 (「Anthropic · Claude Haiku 5.5」+「Using your own API key · free quota not used」)。"""
    ctx, page = _page(browser, locale, (width, 800))
    try:
        P.stub(page, P.PUBLIC_INFO if info_name == "public" else P.PRIVATE_INFO)
        if own_key:
            page.add_init_script(_OWN_KEY)
        P.ready(page, live.url)
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "260px")
        g = page.evaluate(_TOPBAR_GEOM)
        ids = [i["id"] for i in g["items"]]
        assert "topbar-title" in ids and "settings-btn" in ids and "topbar-model" in ids, ids
        assert ("quota-badge" in ids) == (info_name == "public"), ids
        assert g["overflow"] is False, g
        outside = [i for i in g["items"] if not i["inside"]]
        assert outside == [], f"掉出顶栏的: {outside} (顶栏 {g['bar']})"
        title = next(i for i in g["items"] if i["id"] == "topbar-title")
        assert title["clipped"] is False, f"标题被截断: {title}"
        # 徽标上的字 (模型名、「今日免费剩余 N/10 次 · HH:MM 重置」) 要读得全: 省略号只是最后的兜底, 这些宽度下不该用到。
        clipped = [i["id"] for i in g["items"] if i["id"] in ("topbar-model", "quota-badge") and i["clipped"]]
        assert clipped == [], f"徽标被截断: {clipped} @ {width}px {g['items']}"
    finally:
        ctx.close()


def test_a_very_long_model_name_shrinks_the_badge_not_the_title(live, browser):
    """顶栏一行、又放不下时的兜底: 缩的是徽标 (省略号), 标题保持完整, 什么都不掉出顶栏。
    正常的名字走不到这里 (上一条测试钉着徽标不被截断); 这里用一个特别长的服务商 / 模型名把它逼出来:
    私有档 + 自带 key (没有额度徽标 ⇒ 主区 520px 以上都是一行)。"""
    long_info = {**P.PRIVATE_INFO, "providers": [{
        "id": "anthropic", "label": "A Provider With A Remarkably Long Display Name", "byok": True, "base_fixed": True,
        "models": [{"id": "claude-haiku-5-5", "label": "A Model With An Equally Long Display Name 9000", "capabilities": {}}]}]}
    ctx, page = _page(browser, "zh-CN", (900, 800))          # 侧栏展开 ⇒ 主区 640px
    try:
        P.stub(page, long_info)
        page.add_init_script(_OWN_KEY)
        P.ready(page, live.url)
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "260px")
        g = page.evaluate(_TOPBAR_GEOM)
        by_id = {i["id"]: i for i in g["items"]}
        assert "quota-badge" not in by_id
        assert by_id["topbar-model"]["clipped"] is True, "前提: 名字长到一行放不下 (否则这条测试什么都没测)"
        assert by_id["topbar-title"]["clipped"] is False, f"标题被截断: {by_id['topbar-title']}"
        assert [i for i in g["items"] if not i["inside"]] == [] and g["overflow"] is False, g
    finally:
        ctx.close()


# ── 键盘与焦点 (独立审查 M5 / M6 / L1 / L8) ─────────────────────────────────────────────

_ACTIVE = "document.activeElement && document.activeElement.id"


def test_drawer_focus_escape_and_selecting_a_conversation(live, browser):
    ctx, page = _page(browser, "zh-CN", (390, 844))
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert page.evaluate("document.getElementById('main').inert") is False
        page.click("#expand-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w != "0px" and float(w[:-2]) >= 250)
        assert page.evaluate(_ACTIVE) == "collapse-side", "打开抽屉后焦点应进抽屉"
        assert page.evaluate("document.getElementById('main').inert") is True, "抽屉盖着时背后的内容不该进 tab 序"
        page.keyboard.press("Tab")
        assert page.evaluate(_ACTIVE) == "new-chat", "Tab 应留在抽屉里"
        page.keyboard.press("Escape")
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert page.evaluate(_ACTIVE) == "expand-side", "收起后焦点回到展开钮"
        assert page.evaluate("document.getElementById('main').inert") is False
        # 选一个会话 ⇒ 抽屉收起 (否则选完还得自己关)
        page.click("#expand-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w != "0px" and float(w[:-2]) >= 250)
        page.click("#conv-list .title")
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        # 抽屉开着时把窗口拉宽 (手机横过来 / 拖窗口): 主区不能留在 inert, 否则宽屏下整页点不动
        page.click("#expand-side")
        _wait_eval(page, "document.getElementById('main').inert", lambda v: v is True)
        page.set_viewport_size({"width": 1280, "height": 800})
        _wait_eval(page, "document.getElementById('main').inert", lambda v: v is False)
        assert not page.locator("#side-backdrop").is_visible()
        page.set_viewport_size({"width": 390, "height": 844})
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
        assert page.evaluate("document.getElementById('main').inert") is False
        # 新建对话同理
        page.click("#expand-side")
        _wait_eval(page, _SIDEBAR_W, lambda w: w != "0px" and float(w[:-2]) >= 250)
        page.click("#new-chat")
        _wait_eval(page, _SIDEBAR_W, lambda w: w == "0px")
    finally:
        ctx.close()


def test_about_dialog_traps_focus_and_returns_it(live, browser):
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert page.evaluate("document.getElementById('app').inert") is False
        page.focus("#about-btn")
        page.keyboard.press("Enter")
        page.wait_for_selector("#about:not([hidden])")
        assert page.evaluate(_ACTIVE) == "about-close"
        assert page.evaluate("document.getElementById('app').inert") is True
        # 面板里有 1 个按钮 + 5 个链接: 多按几轮 Tab, 焦点都不该跑到背后。落在 body 也算过 (Tab 走出最后一个链接后浏览器
        # 会把焦点交给地址栏, 页面里看到的是 body); 「背后不可达」由上面那条 #app.inert 的断言守着。
        for _ in range(12):
            page.keyboard.press("Tab")
            inside = page.evaluate("!document.activeElement || document.activeElement === document.body"
                                   " || document.getElementById('about').contains(document.activeElement)")
            assert inside, page.evaluate(_ACTIVE)
        page.keyboard.press("Escape")
        assert not page.locator("#about").is_visible()
        assert page.evaluate(_ACTIVE) == "about-btn", "关闭后焦点回到打开它的按钮"
        assert page.evaluate("document.getElementById('app').inert") is False
        # 从设置面板里的「详细说明」打开: 那个链接随设置面板一起藏起来了, 焦点还给齿轮
        page.click("#settings-btn")
        page.wait_for_selector("#settings-panel:not([hidden])")
        page.click("#byok-more")
        page.wait_for_selector("#about:not([hidden])")
        page.keyboard.press("Escape")
        assert page.evaluate(_ACTIVE) == "settings-btn"
        assert page.evaluate("document.getElementById('app').inert") is False
    finally:
        ctx.close()


def test_language_names_are_tagged_with_their_own_language(live, browser):
    """语言名各用自己的文字写, 并标上那种语言 (读屏按对的发音读): 钮上的当前语言、菜单里的三项。"""
    ctx, page = _page(browser, "en-US")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert (page.inner_text("#lang-name"), page.get_attribute("#lang-name", "lang")) == ("English", "en")
        assert page.get_attribute("#lang-btn", "aria-label") == "Language: English"
        _pick_lang(page, "zh")
        assert (page.inner_text("#lang-name"), page.get_attribute("#lang-name", "lang")) == ("中文", "zh")
        assert page.get_attribute("#lang-btn", "aria-label") == "语言: 中文"
        for code in ("zh", "en", "ja"):
            assert page.get_attribute(f"#lang-opt-{code}", "lang") == code
    finally:
        ctx.close()


def test_untouched_rename_of_an_untitled_chat_does_not_freeze_its_title(live, browser):
    """英文界面里双击一个没起过名的会话、不改就点开: 标题不该被存成字面量 "New chat" (否则切回中文后它不再跟着变)。"""
    ctx, page = _page(browser, "en-US")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert page.inner_text("#conv-list .title") == "New chat"
        page.dblclick("#conv-list .title")
        page.wait_for_selector("#conv-list .rename-input")
        page.click("#input")                                      # 失焦 = 提交
        _pick_lang(page, "zh")
        assert page.inner_text("#conv-list .title") == "新对话"
        # 真的改了名的照常保存
        page.dblclick("#conv-list .title")
        page.fill("#conv-list .rename-input", "AE notes")
        page.keyboard.press("Enter")
        _pick_lang(page, "en")
        assert page.inner_text("#conv-list .title") == "AE notes"
    finally:
        ctx.close()


# ── 来源卡片 (2026-12 换皮) ───────────────────────────────────────────────

_MANY = [{"chunk_id": f"c{i}", "source": src, "domain": "AE", "file_type": "spec", "section": sec,
          "similarity": 0.5, "text_preview": f"preview {i}", "corpus": corpus}
         for i, (src, sec, corpus) in enumerate([
             ("domains/AE/spec.md", "AESEV", "cdisc"), ("st01__VS.md", "VSTEST", "study"),
             ("terminology/core/ae.md", None, None), ("domains/AE/examples.md", "Example 1", None),
             ("domains/AE/spec.md", "AESER", "study")])]


def _frames(sources):
    return [("sources", {"sources": sources, "routed_corpus": None}), *P.ANSWER_FRAMES[1:]]


@pytest.mark.parametrize("tier", ["public", "private"])
def test_source_cards(live, browser, tier):
    """公开档默认展开、前 3 条直接可见、其余收进「其余 n 条」; 私有档整块默认折叠。
    「原文」只链 KB 公开文件 (研究资料 corpus=study 一律没有链接, 不管路径长什么样); 不显示 sim。"""
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO if tier == "public" else P.PRIVATE_INFO, ask=_frames(_MANY))
        P.ready(page, live.url)
        P.ask(page, "q")
        page.wait_for_selector(".turn-tools .flag-btn")
        assert page.eval_on_selector(".sources", "d => d.open") is (tier == "public")
        assert page.inner_text(".sources > summary") == "来源（5）"
        page.eval_on_selector(".sources", "d => { d.open = true; }")
        assert page.locator(".sources > .src-list > .src").count() == 3
        assert page.inner_text(".src-more > summary") == "其余 2 条"
        cards = page.eval_on_selector_all(".src", """els => els.map(e => ({
            title: e.querySelector('.src-title').textContent, href: e.querySelector('a.src-go')?.href || null }))""")
        assert [c["title"] for c in cards] == ["AESEV", "VSTEST", "ae.md", "Example 1", "AESER"]
        hrefs = [c["href"] for c in cards]
        assert hrefs[1] is None and hrefs[4] is None, "研究资料不出链接"
        assert hrefs[0].startswith("https://github.com/hakupao/sdtm-pedia/blob/kb-") and hrefs[0].endswith(
            "/knowledge_base/domains/AE/spec.md")
        assert hrefs[2] and hrefs[3]
        assert "sim" not in page.inner_text(".sources")
        assert not page.locator(".src-preview").first.is_visible(), "片段默认折叠"
    finally:
        ctx.close()


def test_public_history_sources_open_after_reload(live, browser):
    """公开档刷新后, 历史回答的来源也是展开的 (首帧先于 /api/info 画, 档位到手后要重画)。"""
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO, ask=_frames(_MANY))
        P.ready(page, live.url)
        P.ask(page, "q")
        page.wait_for_selector(".turn-tools .flag-btn")
        page.reload()
        page.wait_for_selector(".sources")
        _wait_eval(page, "document.querySelector('.sources').open", lambda v: v is True)
    finally:
        ctx.close()


# ── 2026-12 第二轮: 日文界面 / 主题 / 宣传口径 ─────────────────────────────────

def _table() -> dict[str, list[str]]:
    """webchat/js/i18n.js 的整张文案表 {key: [zh, en, ja]} (用 node 读, 与页面用的是同一份)。"""
    import subprocess
    out = subprocess.run(["node", "--input-type=module", "-e",
                          "import('./webchat/js/i18n.js').then(m => console.log(JSON.stringify("
                          "Object.fromEntries(m.keys().map(k => [k, m.entry(k)])))))"],
                         cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _foreign_cells(table: dict, d: dict) -> list[str]:
    """日文界面里出现的中文格 / 英文格原句 (说明那一处没走 ja)。只比够长、且和日文格不同的句子, 免得撞上专名。"""
    zh = {e[0] for e in table.values() if len(e[0]) >= 4 and e[0] != e[2]}
    en = {e[1] for e in table.values() if len(e[1]) >= 8 and e[1] != e[2]}
    texts = [d["title"], *d["lines"], *d["attrs"], *d["options"]]
    allowed = (_EX_ZH, "How is a partial ISO 8601 date (only year and month known) written in a --DTC variable?")
    hits = []
    for s in texts:
        if s in allowed or any(a in s for a in allowed):
            continue
        hits += [f"{s!r} ⊃ {c!r}" for c in (zh | en) if c in s and "{" not in c]
    return hits


def test_japanese_ui_has_no_chinese_or_english_ui_text_left(live, browser):
    """公开档 + 日文浏览器: 空状态、设置、关于、答完一题 + 标记框、额度用完、服务错误 —— 没有一处显示的是中文格或英文格的原句。"""
    table = _table()
    assert len(table) >= 160
    ctx, page = _page(browser, "ja-JP")
    seen = {}
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        page.click(".notes-fold > summary")
        seen["empty"] = P.dump(page)
        assert any("1 日 10 問まで無料" in x for x in seen["empty"]["lines"])
        page.click("#settings-btn")
        page.wait_for_selector("#settings-panel:not([hidden])")
        page.select_option("#byok-provider", "anthropic")
        seen["settings"] = P.dump(page)
        page.click("#byok-more")
        page.wait_for_selector("#about:not([hidden])")
        seen["about"] = P.dump(page)
        page.keyboard.press("Escape")
        page.click("#settings-btn")
        page.select_option("#byok-provider", "")
        page.keyboard.press("Escape")
        page.click("#lang-btn")
        seen["lang_menu"] = P.dump(page)
        page.keyboard.press("Escape")
        P.ask(page, "AETERM とは?")
        page.wait_for_selector(".turn-tools .flag-btn")
        page.click(".src-snippet > summary")
        page.hover(".turn.assistant")
        page.click(".turn-tools .flag-btn")
        page.wait_for_selector(".flag-box textarea")
        seen["answered_flag_open"] = P.dump(page)
        page.click(".flag-cancel")
        page.unroute("**/api/ask_stream")
        page.route("**/api/ask_stream", lambda r: r.fulfill(
            status=_EXHAUSTED[0], content_type="application/json", body=json.dumps(_EXHAUSTED[1])))
        P.ask(page, "もう一問")
        page.wait_for_selector(".open-settings")
        seen["exhausted"] = P.dump(page)
        page.unroute("**/api/ask_stream")
        page.route("**/api/ask_stream", lambda r: r.fulfill(status=500, content_type="text/plain", body="boom"))
        P.ask(page, "さらに")
        page.wait_for_selector(".retry")
        seen["error"] = P.dump(page)
    finally:
        ctx.close()
    for name, d in seen.items():
        assert d["lang"] == "ja", name
        assert len(d["lines"]) >= 15, f"{name}: 只抓到 {len(d['lines'])} 行"
        assert _foreign_cells(table, d) == [], f"{name}: 日文界面里还有中文 / 英文原句"
    ex = "\n".join(seen["exhausted"]["lines"])
    assert "本日の無料残り 0/10 問" in ex and ex.count("本日の無料枠を使い切りました") == 2
    assert "サーバーエラー 500" in "\n".join(seen["error"]["lines"])
    assert "自分の API キーを使う" in "\n".join(seen["about"]["lines"])


def test_japanese_scan_actually_catches_chinese(live, browser):
    """上一条闸的自证: 同样的判定放到中文界面上必须报出一大堆。"""
    table = _table()
    ctx, page = _page(browser, "zh-CN")
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert len(_foreign_cells(table, P.dump(page))) >= 10
    finally:
        ctx.close()


def test_private_tier_japanese_browser_gets_the_japanese_ui(live, browser):
    """私有档 + 日文浏览器 (没选过语言): 2026-12-10 起是日文界面 (原来是中文, 基线里 ja-JP 那份因此不再比对)。
    没翻译的只有私有档专用的那组控件 (检索范围 / 研读模式, 2026-11-29 裁定不译), 其余界面文字都是日文。"""
    table = _table()
    ctx, page = _page(browser, "ja-JP")
    try:
        P.stub(page, P.PRIVATE_INFO)
        P.ready(page, live.url)
        d = P.dump(page)
        assert d["lang"] == "ja" and d["title"] == "SDTM Pedia Q&A"
        assert page.inner_text(".empty h1") == "SDTM Pedia Q&A"
        assert page.locator(".examples .example").count() == 4
        assert page.inner_text(".examples .example >> nth=0") == table["ex.1"][2]
        assert _foreign_cells(table, d) == []
        assert page.locator(".note").count() == 0 and not page.locator("#side-foot").is_visible()
    finally:
        ctx.close()
    # 其余四个状态 (设置、答完一题、标记框、报错) 和开了自带 key 的设置面板也扫一遍 (同基线的五 + 一个状态)
    ctx, page = _page(browser, "ja-JP")
    try:
        states = P.private_states(page, live.url)
    finally:
        ctx.close()
    ctx, page = _page(browser, "ja-JP")
    try:
        states["settings_own_key"] = P.private_byok_state(page, live.url)
    finally:
        ctx.close()
    assert sorted(states) == ["answered", "empty", "error", "flag_open", "settings", "settings_own_key"]
    for name, d in states.items():
        assert d["lang"] == "ja", name
        assert len(d["lines"]) >= 15, f"{name}: 只抓到 {len(d['lines'])} 行"
        assert _foreign_cells(table, d) == [], f"{name}: 私有档日文界面里还有中文 / 英文原句"
    own = "\n".join(states["settings_own_key"]["lines"])
    assert table["byok.hintPrivate"][2] in own and "Cloudflare" not in own
    assert "⚠ このモデルは本サイトの抜き取り検査にまだ合格していません" in "\n".join(states["answered"]["lines"])


_BG = "getComputedStyle(document.body).backgroundColor"


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_theme_follows_the_system_by_default(live, browser, scheme):
    ctx = browser.new_context(locale="zh-CN", color_scheme=scheme, viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        assert page.evaluate(_BG) == {"light": "rgb(255, 255, 255)", "dark": "rgb(11, 17, 32)"}[scheme]
        assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == scheme
        assert page.get_attribute("html", "data-theme") is None
        assert page.evaluate("localStorage.getItem('sdtm_ui_theme')") is None
        assert page.get_attribute("#theme-system", "aria-pressed") == "true"
    finally:
        ctx.close()


def test_manual_theme_overrides_the_system_and_survives_reload(live, browser):
    ctx = browser.new_context(locale="zh-CN", color_scheme="dark", viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    try:
        P.stub(page, P.PUBLIC_INFO)
        P.ready(page, live.url)
        page.click("#settings-btn")
        page.click("#theme-light")
        assert page.evaluate(_BG) == "rgb(255, 255, 255)", "系统是暗色, 手动选浅色要压过它"
        assert page.get_attribute("html", "data-theme") == "light"
        P.ready(page, live.url)                                   # 刷新: 首帧脚本按记住的选择定主题
        assert page.evaluate(_BG) == "rgb(255, 255, 255)"
        assert page.get_attribute("#theme-light", "aria-pressed") == "true"
        page.emulate_media(color_scheme="light")
        page.click("#settings-btn")
        page.click("#theme-dark")
        assert page.evaluate(_BG) == "rgb(11, 17, 32)", "系统是亮色, 手动选深色要压过它"
        page.click("#theme-system")
        assert page.evaluate(_BG) == "rgb(255, 255, 255)"
        assert page.evaluate("localStorage.getItem('sdtm_ui_theme')") is None
    finally:
        ctx.close()


@pytest.mark.parametrize("locale", ["zh-CN", "en-US", "ja-JP"])
def test_public_first_screen_pitch_and_multilingual_examples(live, browser, locale):
    """公开档首屏 (宣传口径): 卖点一句 + 痛点一段 + 中 / 日 / 英各一道示例题 (标出语言, 当前界面语言排第一);
    点日文那道题, 发出去的就是那句日文。关于页有痛点、卖点、两个项目的分工和知识库站链接。"""
    table = _table()
    col = {"zh-CN": 0, "en-US": 1, "ja-JP": 2}[locale]
    lang = {"zh-CN": "zh", "en-US": "en", "ja-JP": "ja"}[locale]
    ctx, page = _page(browser, locale)
    sent = []
    try:
        P.stub(page, P.PUBLIC_INFO)
        page.route("**/api/ask_stream", lambda r: (sent.append(json.loads(r.request.post_data)["question"]), r.fulfill(
            status=200, content_type="text/event-stream",
            body="".join(f"event: {e}\ndata: {json.dumps(d)}\n\n" for e, d in P.ANSWER_FRAMES).encode()))[1])
        P.ready(page, live.url)
        assert page.inner_text(".tagline") == table["site.tagline"][col]
        assert page.inner_text(".empty p.lead") == table["site.lead"][col]
        cards = page.eval_on_selector_all(".examples.multi .example", "els => els.map(e => [e.lang, e.querySelector('.ex-q').textContent])")
        assert sorted(c[0] for c in cards) == ["en", "ja", "zh"] and cards[0][0] == lang
        want = {"zh": table["ex.1"][0], "ja": table["ex.2"][2], "en": table["ex.3"][1]}
        assert dict(cards) == want
        page.click('.examples.multi .example[lang="ja"]')
        page.wait_for_selector(".turn-tools .flag-btn")
        assert sent == [want["ja"]]
        page.click("#about-btn")
        page.wait_for_selector("#about:not([hidden])")
        what = page.inner_text('#about-body [data-sec="what"]')
        for k in ("about.pitch.pain", "about.pitch.value", "about.pitch.split"):
            assert table[k][col] in what, k
        hrefs = page.eval_on_selector_all('#about-body [data-sec="what"] a', "els => els.map(a => a.href)")
        assert "https://sdtm.bojiangz.com/" in hrefs
        for bad in ("官方认证", "官方授权", "certified", "official partner", "公式認定"):
            assert bad not in what
    finally:
        ctx.close()


# ── 私有档才有的标签 (2026-12-18 文案长尾): 英文界面没有中日文、日文界面没有中文 ──
# 私有档的检索范围控件、库判定 chip、来源库徽章、研读包 / 确定性核验 / 画面页徽标, 2026-11-29 裁定「这次不译」;
# 2026-12-18 补齐三语。抓取覆盖 webchat_ui_probe.PRIVATE_RICH_ASKS 的四题 (各徽标的各种状态都出现一次)。
# 服务端下发的原因 (2026-12-18 第二轮起): 界面按 code 出三语; 桩里 reasons 是服务端的中文原句, 英日界面不得出现。
_ZH_ONLY = re.compile(r"[这们说该还请没对时应过从实让为与给发个间问题读录将项选择]")   # 只在中文里出现、日文不用的常见字


def _private_rich(browser, live, locale):
    ctx, page = _page(browser, locale)
    try:
        return P.private_rich_state(page, live.url)
    finally:
        ctx.close()


def test_private_tier_english_ui_has_no_chinese_or_japanese_left(live, browser):
    d = _private_rich(browser, live, "en-US")
    assert d["lang"] == "en"
    text = "\n".join(d["lines"])
    for must in ("Final answer.", "Answer four.", "annotated p.3"):      # 四题都答完、各徽标都画出来了
        assert must in text, must
    for must in ("1 OID(s) not found in the item list: X1", "answer language ja ≠ question language en",
                 "unrecognized reason (future_check)", "auto (mapping question)", "turned on manually"):
        assert must in text, must                                         # 原因按 code 出英文, 不认识的 code 走兜底句
    assert len(d["lines"]) >= 40, f"只抓到 {len(d['lines'])} 行 —— 抓取失效?"
    assert _cjk_leftovers(d) == [], "私有档英文界面里还有中日文"


def test_pdf_row_without_pages_has_no_blank_gap_above_it(live, browser):
    """私有档第 2 题: 「画面页：未附图」一行曾带类名 empty, 撞上空状态页的 `.empty { margin: 12vh auto 0 }`,
    上方空出 12vh (f75a7c4 起; 2026-12-18 修)。与上一行的间距应只有 .pdf-attach 自己的 margin-top (8px)。"""
    ctx, page = _page(browser, "zh-CN")
    try:
        P.private_rich_state(page, live.url)
        g = page.evaluate("""() => [...document.querySelectorAll('.turn.assistant > .pdf-attach')].map(row => ({
            cls: row.className, mt: getComputedStyle(row).marginTop,
            gap: Math.round(row.getBoundingClientRect().top - row.previousElementSibling.getBoundingClientRect().bottom) }))""")
        assert len(g) == 2 and {x["cls"] for x in g} == {"pdf-attach", "pdf-attach no-pages"}, g
        assert all(x["mt"] == "8px" and x["gap"] <= 12 for x in g), g
    finally:
        ctx.close()


def test_private_tier_japanese_ui_has_no_chinese_left(live, browser):
    d = _private_rich(browser, live, "ja-JP")
    assert d["lang"] == "ja"
    left = [s for s in [d["title"], *d["lines"], *d["attrs"], *d["options"]]
            if _ZH_ONLY.search(s.replace(_EX_ZH, "").replace("通义千问 (阿里云百炼)", "").replace("中文", ""))]
    assert left == [], "私有档日文界面里还有中文"
    # 逐句比对: 中文格 / 英文格的原句一句都不该出现 (「标准」「两者」这类不含 _ZH_ONLY 字的也拦得住)
    assert _foreign_cells(_table(), d) == [], "私有档日文界面里还有中文格或英文格的原句"


def test_private_tier_leftover_scan_actually_catches_chinese(live, browser):
    """上两条闸的自证: 同样的抓取放到中文界面上, 英文判定必须报出一大堆, 日文判定也必须报出中文。"""
    d = _private_rich(browser, live, "zh-CN")
    assert len(_cjk_leftovers(d)) >= 30
    assert sum(1 for s in d["lines"] if _ZH_ONLY.search(s)) >= 5
    assert len(_foreign_cells(_table(), d)) >= 20
