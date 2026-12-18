"""两档 × 三语界面截图 (2026-12-18 文案长尾)。真 uvicorn + 本分支 webchat/, /api/* 用 page.route 截走 (同 tests/fixtures/webchat_ui_probe.py)。
用法 (仓根): .venv/bin/python .work/12_content_polish/evidence/copy_longtail/shots.py <输出目录>
输出: 每张图 + checks.json (每张图对应界面的可见文字里残留的「别种语言」字样、控制台错误)。"""
import json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.fixtures import webchat_ui_probe as P

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
LOC = {"zh": "zh-CN", "en": "en-US", "ja": "ja-JP"}
PUB = {**P.PUBLIC_INFO, "quota": {**P.PUBLIC_INFO["quota"], "free_remaining": 9, "reset_at": "2026-12-19T00:00:00Z"}}
CJK = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
ZH_ONLY = re.compile(r"[这们说该还请没对时应过从实让为与给发个间问题读录将项选择]")
ALLOW = ("AE 域中 AESER 与 AESEV 的区别是什么？", "SUPPQUAL はどのような場合に使いますか？AE の例を挙げてください。",
         "通义千问 (阿里云百炼)", "日本語", "中文", "時点", "違い", "条件", "いつ", "表示", "画面", "レイアウト", "並び")
checks, errs = {}, []


def leftovers(page, lang):
    d = P.dump(page)
    out = []
    for s in [d["title"], *d["lines"], *d["attrs"], *d["options"]]:
        rest = s
        for a in ALLOW: rest = rest.replace(a, "")
        if (lang == "en" and CJK.search(rest)) or (lang == "ja" and ZH_ONLY.search(rest)):
            out.append(s)
    return out


def shot(page, name, lang):
    page.wait_for_timeout(250)
    page.screenshot(path=OUT / f"{name}.png", full_page=False)
    checks[name] = leftovers(page, lang)


with P.Live() as srv, sync_playwright() as pw:
    b = P.launch(pw)
    for lang, loc in LOC.items():
        # 公开档: 首屏 (说明展开) / 设置 / 关于 / 答完一题 / 额度用完
        ctx = b.new_context(locale=loc, viewport={"width": 1280, "height": 900}); pg = ctx.new_page()
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        P.stub(pg, PUB); P.ready(pg, srv.url)
        pg.click(".notes-fold > summary"); shot(pg, f"pub_{lang}_01_home", lang)
        pg.click("#settings-btn"); pg.wait_for_selector("#settings-panel:not([hidden])")
        pg.select_option("#byok-provider", "anthropic"); shot(pg, f"pub_{lang}_02_settings", lang)
        pg.click("#byok-more"); pg.wait_for_selector("#about:not([hidden])"); shot(pg, f"pub_{lang}_03_about", lang)
        pg.keyboard.press("Escape"); pg.click("#settings-btn"); pg.select_option("#byok-provider", ""); pg.keyboard.press("Escape")
        P.ask(pg, "What is AETERM?"); pg.wait_for_selector(".turn-tools .flag-btn")
        pg.click(".src-snippet > summary"); shot(pg, f"pub_{lang}_04_answer", lang)
        pg.unroute("**/api/ask_stream")
        pg.route("**/api/ask_stream", lambda r: r.fulfill(status=429, content_type="application/json", body=json.dumps(
            {"detail": {"code": "free_quota_exhausted", "message": "x", "remaining": 0, "reset_at": "2026-12-19T00:00:00Z"}})))
        P.ask(pg, "one more"); pg.wait_for_selector(".open-settings"); shot(pg, f"pub_{lang}_05_exhausted", lang)
        ctx.close()
        # 私有档: 首屏 (检索范围控件) / 四题徽标全态 (来源与折叠区全部展开)
        ctx = b.new_context(locale=loc, viewport={"width": 1280, "height": 1600}); pg = ctx.new_page()
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        P.stub(pg, P.PRIVATE_INFO); P.ready(pg, srv.url); shot(pg, f"prv_{lang}_01_home", lang)
        ctx.close()
        ctx = b.new_context(locale=loc, viewport={"width": 1280, "height": 1600}); pg = ctx.new_page()
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        P.private_rich_state(pg, srv.url)
        pg.evaluate("document.getElementById('messages').scrollTop = 0"); shot(pg, f"prv_{lang}_02_badges_top", lang)
        pg.evaluate("document.getElementById('messages').scrollTop = 1e9"); shot(pg, f"prv_{lang}_03_badges_bottom", lang)
        ctx.close()
    b.close()
(OUT / "checks.json").write_text(json.dumps({"leftovers": checks, "console_errors": errs}, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: len(v) for k, v in checks.items()}), "console_errors", len(errs))
