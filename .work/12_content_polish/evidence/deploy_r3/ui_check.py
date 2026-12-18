"""对外内容审查上线 (12): 浏览器检查 (从 11 的 ui_check.py 改)。用法: python ui_check.py <输出目录> <名字=URL>... [--ask 名字]
12 新增: 每个组合记站名 (document.title / #topbar-title) 与来源按钮文案 (页面自己的 i18n 模块按当前语言取 src.open), 与期望值比对;
--ask 的实例上中文、英文各真问一题, 答案正文 (innerText) 查三种出处残留: 空的 Sources 行、（来源：[…md…]）、连排的「· ·」, 另查正文里任何 .md 文件名。
每个实例 × 语言 (zh-CN / en-US / ja-JP) × 系统配色 (light / dark): 打开首页, 记 <html lang>、背景色、首屏标题、控制台错误 / 页面异常 / 失败请求,
打开「关于」记外链; 桌面 1440×900 截图, 另有手机 390×844 (zh / light)。--ask 的实例上用中文真问一题, 等来源卡片出来, 记卡片数与「对应的知识库文件」链接。
同时取首页与页面实际加载的 /static/* 文本, 计旧地址 (环境变量 OLD_HOST, 不写进仓库) 出现次数。系统 Chrome (本机 playwright 自带的 headless shell 不出帧, 见 10 的记录)。"""
import json, os, pathlib, sys
OLD = os.environ.get("OLD_HOST")   # 12: 可不设, 不设就不计旧地址
from playwright.sync_api import sync_playwright
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
args = sys.argv[2:]; ask = None
if "--ask" in args: i = args.index("--ask"); ask = args[i + 1]; del args[i:i + 2]
targets = dict(a.split("=", 1) for a in args)
QS = {"zh-CN": "AE 域中 AESER 与 AESEV 的区别是什么？", "en-US": "What is the difference between AESER and AESEV in the AE domain?"}
TITLE = {"zh": "SDTM Pedia 问答", "en": "SDTM Pedia Q&A", "ja": "SDTM Pedia Q&A"}
SRC = {"zh": "知识库文件 ↗", "en": "KB file ↗", "ja": "KB ファイル ↗"}
import re
RESIDUE = {"empty_sources_line": re.compile(r"^\s*(Sources?|来源|出典)\s*[:：]\s*$", re.M | re.I),
           "paren_md": re.compile(r"[（(]\s*(来源|出典|Sources?)\s*[:：][^）)]*\.md"),
           "dot_run": re.compile(r"·\s*·"),
           "md_filename": re.compile(r"[\w./-]+\.md\b")}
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
                    r["topbar"] = pg.text_content("#topbar-title")
                    r["src_open"] = pg.evaluate("import('/static/js/i18n.js').then(m => m.t('src.open'))")
                    L = loc[:2]
                    r["name_ok"] = r["title"] == TITLE[L] and r["topbar"] == TITLE[L]
                    r["src_ok"] = r["src_open"] == SRC[L]
                    pg.screenshot(path=out / f"{key}_01_home.png")
                    if dev == "desktop":
                        pg.click("#about-btn"); pg.wait_for_selector("#about:not([hidden])"); pg.wait_for_timeout(300)
                        r["about_links"] = pg.eval_on_selector_all("#about a", "as => as.map(a => a.href)")
                        r["about_title"] = pg.text_content("#about-title")
                        pg.screenshot(path=out / f"{key}_02_about.png")
                        pg.click("#about-close")
                    r["page_links"] = sorted(set(pg.eval_on_selector_all("a[href^='http']", "as => as.map(a => a.href)")))
                    if ask == name and loc in QS and scheme == "light" and dev == "desktop":
                        pg.fill("#input", QS[loc]); pg.press("#input", "Enter")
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
                            chips: [...document.querySelectorAll('.chip')].map(c => c.textContent),
                            answer_text: (document.querySelectorAll('.bubble')[1] || {}).innerText || ''})""")
                        at = r["ask"].pop("answer_text")
                        (out / f"{key}_answer.txt").write_text(at)
                        r["ask"]["residue"] = {k: rx.findall(at)[:5] for k, rx in RESIDUE.items()}
                        r["ask"]["src_label_ok"] = bool(r["ask"]["open_text"]) and r["ask"]["open_text"][0].startswith(SRC[loc[:2]])   # 链接文字 = 按钮文案 + 文件路径
                        pg.screenshot(path=out / f"{key}_03_answer.png", full_page=True)
                    r["errors"] = errs
                    r["static_loaded"] = sorted({u.split('/static/')[1] for u, s in loaded if '/static/' in u})
                    r["bad_status"] = [(u, s) for u, s in loaded if s >= 400]
                    if dev == "desktop" and loc == "zh-CN" and scheme == "light":
                        texts = {"/": pg.evaluate("fetch('/').then(r => r.text())")}
                        for f in r["static_loaded"]:
                            texts[f] = pg.evaluate(f"fetch('/static/{f}').then(r => r.text())")
                        r["old_host_hits"] = {k: v.count(OLD) for k, v in texts.items() if OLD in v} if OLD else "未设"
                        r["files_scanned"] = len(texts)
                    report[key] = r
                    ctx.close()
    b.close()
json.dump(report, open(out / "ui_check.json", "w"), ensure_ascii=False, indent=1)
for k, r in report.items():
    print(k, "| lang", r["lang"], "| theme", r["theme"], "| bg", r["bg"], "| h", r["h"][:40].replace("\n", " "), "| errors", len(r["errors"]), r["errors"][:2], "| bad", r["bad_status"][:2],
          "| old_host", r.get("old_host_hits", "-"), r.get("files_scanned", ""), "| name_ok", r["name_ok"], r["topbar"], "| src_ok", r["src_ok"], r["src_open"])
    if "about_links" in r and k.endswith("zh_light_desktop"): print("   about_links", r["about_links"]); print("   page_links", r["page_links"])
    if "ask" in r: print("   ASK", r["ask"])
