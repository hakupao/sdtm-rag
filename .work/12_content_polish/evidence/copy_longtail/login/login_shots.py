"""私有档登录页三语截图 (2026-12-18 第二轮)。用 TestClient 取真实 /login 响应 (按 Accept-Language), 再交给浏览器渲染。
用法 (仓根): .venv/bin/python .work/12_content_polish/evidence/copy_longtail/login/login_shots.py"""
import sys
from pathlib import Path
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
sys.path.insert(0, ".")
from tests.test_phase3_security import _app, _auth_settings
from tests.fixtures import webchat_ui_probe as P

OUT = Path(__file__).parent
with sync_playwright() as pw:
    b = P.launch(pw)
    for header, name in (("zh-CN,zh;q=0.9", "zh"), ("en-US,en;q=0.9", "en"), ("ja-JP,ja;q=0.9", "ja"), ("fr-FR", "fr_falls_back_to_en")):
        c = TestClient(_app(_auth_settings()), follow_redirects=False)
        for err in (False, True):
            r = c.post("/login", data={"password": "nope"}, headers={"Accept-Language": header}) if err \
                else c.get("/login", headers={"Accept-Language": header})
            page = b.new_page(viewport={"width": 520, "height": 420})
            page.set_content(r.text)
            page.screenshot(path=OUT / f"login_{name}{'_error' if err else ''}.png")
            page.close()
    b.close()
print("ok")
