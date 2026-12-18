"""错误提示三语截图 (2026-12-18 第三轮): 开流前 502 (检索 / 模型不可用) 与流内生成失败。
桩里给的是新后端的真实形态 ({code, message}); 断言界面显示三语文案、不出现服务端英文 message。
用法 (仓根): .venv/bin/python .work/12_content_polish/evidence/copy_longtail/errors/error_shots.py"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.fixtures import webchat_ui_probe as P

OUT = Path(__file__).parent
CASES = {
    "retrieval_502": (502, {"detail": {"code": "retrieval_unavailable", "message": "Retrieval service temporarily unavailable."}}),
    "llm_502": (502, {"detail": {"code": "llm_unavailable", "message": "LLM service temporarily unavailable."}}),
    "stream_failed": [("sources", {"sources": [], "routed_corpus": "cdisc", "dossier": None}),
                      ("token", {"text": "Half "}),
                      ("error", {"code": "stream_failed", "message": "LLM stream failed"})],
}
res = {}
with P.Live() as srv, sync_playwright() as pw:
    b = P.launch(pw)
    for loc in ("zh-CN", "en-US", "ja-JP"):
        for name, ask in CASES.items():
            ctx = b.new_context(locale=loc, viewport={"width": 1100, "height": 700}); page = ctx.new_page()
            P.stub(page, P.PUBLIC_INFO, ask=ask)
            P.ready(page, srv.url)
            P.ask(page, "q")
            page.wait_for_selector(".err")
            page.wait_for_timeout(200)
            txt = page.inner_text(".err")
            bad = [m for m in ("Retrieval service temporarily unavailable.", "LLM service temporarily unavailable.", "LLM stream failed") if m in txt]
            res[f"{loc}/{name}"] = {"text": txt, "server_message_shown": bad, "retry_button": page.locator(".retry").count() > 0}
            page.screenshot(path=OUT / f"{name}_{loc}.png")
            ctx.close()
    b.close()
Path(OUT / "errors.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(res, ensure_ascii=False, indent=1))
assert all(not v["server_message_shown"] and v["retry_button"] for v in res.values())
