"""私有档第 2 题「画面页：未附图」上方空白: 修前 / 修后截图 + 量间距 (2026-12-18 第二轮)。
用法 (仓根): .venv/bin/python .work/12_content_polish/evidence/copy_longtail/gap/gap_shot.py <webchat 目录> <输出前缀>
修前: git archive e62353e webchat | tar -x -C /tmp/webchat_e62 后传 /tmp/webchat_e62/webchat; 修后: 传 webchat。"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.fixtures import webchat_ui_probe as P

webchat, out = Path(sys.argv[1]), sys.argv[2]
res = {}
with P.Live(webchat) as srv, sync_playwright() as pw:
    b = P.launch(pw)
    for loc in ("zh-CN", "en-US", "ja-JP"):
        ctx = b.new_context(locale=loc, viewport={"width": 1280, "height": 1000}); page = ctx.new_page()
        P.private_rich_state(page, srv.url)
        t2 = page.locator(".turn.assistant").nth(1)
        t2.scroll_into_view_if_needed()
        gap = page.evaluate("""() => { const t = [...document.querySelectorAll('.turn.assistant')][1];
          const row = t.querySelector(':scope > .pdf-attach'); const prev = row.previousElementSibling;
          return { gap_px: Math.round(row.getBoundingClientRect().top - prev.getBoundingClientRect().bottom),
                   margin_top: getComputedStyle(row).marginTop, cls: row.className }; }""")
        res[loc] = gap
        t2.screenshot(path=f"{out}_{loc}.png")
        ctx.close()
print(json.dumps(res, ensure_ascii=False))
Path(f"{out}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
