"""问答站换皮上线 (11): 浏览器检查。用法: python ui_check.py <输出目录> <名字=URL>... [--ask 名字]
每个实例 × 语言 (zh-CN / en-US / ja-JP) × 系统配色 (light / dark): 打开首页, 记 <html lang>、背景色、首屏标题、控制台错误 / 页面异常 / 失败请求,
打开「关于」记外链; 桌面 1440×900 截图, 另有手机 390×844 (zh / light)。--ask 的实例上用中文真问一题, 等来源卡片出来, 记卡片数与「对应的知识库文件」链接。
同时取首页与页面实际加载的 /static/* 文本, 计旧地址 (环境变量 OLD_HOST, 不写进仓库) 出现次数。系统 Chrome (本机 playwright 自带的 headless shell 不出帧, 见 10 的记录)。"""
import json, os, pathlib, sys
OLD = os.environ["OLD_HOST"]
from playwright.sync_api import sync_playwright
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
args = sys.argv[2:]; ask = None
if "--ask" in args: i = args.index("--ask"); ask = args[i + 1]; del args[i:i + 2]
targets = dict(a.split("=", 1) for a in args)
Q = "AE 域中 AESER 与 AESEV 的区别是什么？"
report = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for name, url in targets.items():
        for loc in ("zh-CN", "en-US", "ja-JP"):
            for scheme in ("light", "dark"):
                for dev, vp, mob in (("desktop", (1440, 900), False), ("mobile", (390, 844), True)):
                    if dev == "mobile" and not (loc == "zh-CN" and scheme == "light") and not (loc == "en-US" and scheme == "dark"):
                        continue
                    ctx = b.new_context(locale=loc, color_scheme=scheme, viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=mob)
                    pg = ctx.new_page(); errs = []; loaded = []
                    pg.on("console", lambda m, e=errs: m.type == "error" and e.append("console: " + m.text[:200]))
                    pg.on("pageerror", lambda x, e=errs: e.append("pageerror: " + str(x)[:200]))
                    pg.on("requestfailed", lambda r, e=errs: e.append("requestfailed: " + r.url))
                    pg.on("response", lambda r, l=loaded: l.append((r.url, r.status)))
                    pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(600)
                    key = f"{name}_{loc[:2]}_{scheme}_{dev}"
                    r = pg.evaluate("""() => ({lang: document.documentElement.lang, theme: document.documentElement.getAttribute('data-theme'),
                        bg: getComputedStyle(document.body).backgroundColor, title: document.title,
                        h: (document.querySelector('.tagline, .eyebrow, h1') || {}).textContent || '',
                        input_ph: document.querySelector('#input').placeholder,
                        side_author: (document.querySelector('.side-author') || {}).innerText || ''})""")
                    pg.screenshot(path=out / f"{key}_01_home.png")
                    if dev == "desktop":
                        pg.click("#about-btn"); pg.wait_for_selector("#about:not([hidden])"); pg.wait_for_timeout(300)
                        r["about_links"] = pg.eval_on_selector_all("#about a", "as => as.map(a => a.href)")
                        r["about_title"] = pg.text_content("#about-title")
                        pg.screenshot(path=out / f"{key}_02_about.png")
                        pg.click("#about-close")
                    r["page_links"] = sorted(set(pg.eval_on_selector_all("a[href^='http']", "as => as.map(a => a.href)")))
                    if ask == name and loc == "zh-CN" and scheme == "light" and dev == "desktop":
                        pg.fill("#input", Q); pg.press("#input", "Enter")
                        pg.wait_for_selector(".src", state="attached", timeout=300000)
                        pg.wait_for_function("() => !document.querySelector('#send')?.disabled && document.querySelectorAll('.turn').length >= 2", timeout=300000)
                        pg.wait_for_timeout(1500)
                        for d in pg.query_selector_all(".sources-slot details:not([open])"):
                            try: d.click()
                            except Exception: pass
                        for d in pg.query_selector_all(".sources-slot summary"):
                            pass
                        pg.wait_for_timeout(500)
                        r["ask"] = pg.evaluate("""() => ({cards: document.querySelectorAll('.src').length,
                            open_links: [...document.querySelectorAll('.src-go')].map(a => a.href).slice(0, 5),
                            open_text: [...document.querySelectorAll('.src-go')].map(a => a.textContent).slice(0, 1),
                            answer_chars: (document.querySelectorAll('.bubble')[1] || {}).innerText?.length || 0,
                            chips: [...document.querySelectorAll('.chip')].map(c => c.textContent)})""")
                        pg.screenshot(path=out / f"{key}_03_answer.png", full_page=True)
                    r["errors"] = errs
                    r["static_loaded"] = sorted({u.split('/static/')[1] for u, s in loaded if '/static/' in u})
                    r["bad_status"] = [(u, s) for u, s in loaded if s >= 400]
                    if dev == "desktop" and loc == "zh-CN" and scheme == "light":
                        texts = {"/": pg.evaluate("fetch('/').then(r => r.text())")}
                        for f in r["static_loaded"]:
                            texts[f] = pg.evaluate(f"fetch('/static/{f}').then(r => r.text())")
                        r["old_host_hits"] = {k: v.count(OLD) for k, v in texts.items() if OLD in v}
                        r["files_scanned"] = len(texts)
                    report[key] = r
                    ctx.close()
    b.close()
json.dump(report, open(out / "ui_check.json", "w"), ensure_ascii=False, indent=1)
for k, r in report.items():
    print(k, "| lang", r["lang"], "| theme", r["theme"], "| bg", r["bg"], "| h", r["h"][:40].replace("\n", " "), "| errors", len(r["errors"]), r["errors"][:2], "| bad", r["bad_status"][:2],
          "| old_host", r.get("old_host_hits", "-"), r.get("files_scanned", ""))
    if "about_links" in r and k.endswith("zh_light_desktop"): print("   about_links", r["about_links"]); print("   page_links", r["page_links"])
    if "ask" in r: print("   ASK", r["ask"])
