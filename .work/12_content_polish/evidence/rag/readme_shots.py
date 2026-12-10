"""README 首图重拍 (2026-12-10): 公开站真答 (live_answers_readme.json, Claude Haiku 5.5) 用本分支前端回放。
真 uvicorn + 真 webchat/, /api/* 用 page.route 截走; 回答原文、来源、模型字段都来自线上那次真答, 不改一字。
用法 (仓根): .venv/bin/python .work/12_content_polish/evidence/rag/readme_shots.py <输出目录>"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.fixtures import webchat_ui_probe as P

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
CAP = json.loads((Path(__file__).parent / "live_answers_readme.json").read_text(encoding="utf-8"))
Q = {"zh": "AE 域中 AESER 与 AESEV 的区别是什么？", "en": "What is the difference between AESER and AESEV in the AE domain?"}
LOC = {"zh": "zh-CN", "en": "en-US"}
H = {"zh": 1480, "en": 1480}  # 两张都露出来源卡片 (复核指出 zh 原高度只到正文中段)
INFO = {**P.PUBLIC_INFO, "quota": {**P.PUBLIC_INFO["quota"], "free_remaining": 9, "reset_at": "2026-12-11T00:00:00Z"}}


def frames(m):
    return [("sources", {"sources": m["sources"], "routed_corpus": m.get("routedCorpus")}),
            ("token", {"text": m["content"]}),
            ("done", {"model_id": m["modelId"], "verified": m["verified"], "web_status": m.get("webStatus") or "off",
                      "web_searches_ok": 0, "models_used": m["modelsUsed"], "fell_back": m["fellBack"],
                      "continue_rounds": m.get("continueRounds") or 0, "truncated": False})]


errs, residue = [], {}
with P.Live() as srv, sync_playwright() as pw:
    b = P.launch(pw)
    for lang in ("en", "zh"):
        for scheme in ("light", "dark"):
            ctx = b.new_context(locale=LOC[lang], color_scheme=scheme, viewport={"width": 1280, "height": H[lang]})
            pg = ctx.new_page()
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            P.stub(pg, INFO, ask=frames(CAP[lang])); P.ready(pg, srv.url)
            P.ask(pg, Q[lang]); pg.wait_for_selector(".turn-tools .flag-btn"); pg.wait_for_timeout(300)
            pg.evaluate("(() => { const m = document.getElementById('messages'); m.scrollTop = 0; })()"); pg.wait_for_timeout(300)
            # 画面高度按来源区定: 露出「来源 (15)」与前三张卡片, 再留出输入框与页脚
            top = pg.evaluate("document.querySelector('.turn.assistant .sources').getBoundingClientRect().top")
            pg.set_viewport_size({"width": 1280, "height": int(top) + 300 + 150}); pg.wait_for_timeout(300)
            pg.evaluate("(() => { const m = document.getElementById('messages'); m.scrollTop = 0; })()"); pg.wait_for_timeout(200)
            # 「回到底部」是滚动时才出现的临时按钮, 会压住正文; 截图时藏起来 (不改页面代码)
            pg.evaluate("document.getElementById('to-bottom').hidden = true"); pg.wait_for_timeout(100)
            name = f"qa-{lang}-{scheme}.png"
            pg.screenshot(path=OUT / name)
            residue[name] = pg.evaluate("""() => [...document.querySelectorAll('.turn.assistant .bubble p, .turn.assistant .bubble li')]
                .map(p => p.textContent.trim()).filter(t => /^(Sources?:|·)|[（(](来源|Source)[：:]|\\[Source:/.test(t))""")
            ctx.close()
print(json.dumps({"console_errors": errs, "residue": residue}, ensure_ascii=False))
