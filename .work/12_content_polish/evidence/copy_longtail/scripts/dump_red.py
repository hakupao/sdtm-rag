import json, re, sys
sys.path.insert(0, ".")
from playwright.sync_api import sync_playwright
from tests.fixtures import webchat_ui_probe as P
from tests.test_webchat_i18n_browser import _cjk_leftovers, _ZH_ONLY, _EX_ZH
out = {}
with P.Live() as srv, sync_playwright() as pw:
    b = P.launch(pw)
    for loc in ("en-US", "ja-JP"):
        ctx = b.new_context(locale=loc, viewport={"width": 1280, "height": 800}); page = ctx.new_page()
        d = P.private_rich_state(page, srv.url); ctx.close()
        if loc == "en-US":
            out[loc] = _cjk_leftovers(d)
        else:
            out[loc] = [s for s in [d["title"], *d["lines"], *d["attrs"], *d["options"]]
                        if _ZH_ONLY.search(s.replace(_EX_ZH, "").replace("通义千问 (阿里云百炼)", "").replace("中文", ""))]
    b.close()
for loc, items in out.items():
    print(f"## {loc}: {len(items)} 处")
    for x in dict.fromkeys(items): print("-", x)
