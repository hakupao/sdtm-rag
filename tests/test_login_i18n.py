"""私有档登录页三语 (2026-12-18): 语言规则与主界面 pickLang 相同 —— 跟随系统, zh* / ja* 各自, 其余英文。"""
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.auth import _LOGIN_TEXT, login_lang
from tests.test_phase3_security import _app, _auth_settings

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(("header", "want"), [
    ("zh-CN,zh;q=0.9,en;q=0.8", "zh"), ("zh-TW", "zh"), ("ja-JP,ja;q=0.9", "ja"), ("ja", "ja"),
    ("en-US,en;q=0.9", "en"), ("fr-FR,fr;q=0.9", "en"), ("de", "en"), ("ko-KR,ja;q=0.5", "en"),
    ("en;q=0.5,ja;q=0.9", "ja"),          # 按 q 取首选
    ("en;Q=0.5,ja;Q=0.9", "ja"),          # 参数名大小写不敏感
    ("zh;q=0,ja", "ja"),                  # q=0 = 不接受
    ("*", "zh"), ("", "zh"), (None, "zh"),  # 没有可用的语言 (非浏览器客户端): 同 pickLang 的空值
])
def test_login_lang_follows_the_same_rule_as_the_main_ui(header, want):
    assert login_lang(header) == want


def test_main_ui_rule_is_the_one_mirrored_here():
    js = (ROOT / "webchat" / "js" / "i18n.js").read_text(encoding="utf-8")
    body = js.split("export function pickLang", 1)[1].split("\n}\n", 1)[0]
    assert 'if (!b) return "zh";' in body and 'b.startsWith("zh")) return "zh"' in body
    assert 'b.startsWith("ja")) return "ja"' in body and 'return "en";' in body


@pytest.mark.parametrize(("header", "lang"), [("zh-CN", "zh"), ("en-US", "en"), ("ja-JP", "ja"), ("fr", "en")])
def test_login_page_and_error_in_each_language(header, lang):
    tx = _LOGIN_TEXT[lang]
    c = TestClient(_app(_auth_settings()), follow_redirects=False)
    r = c.get("/login", headers={"Accept-Language": header})
    assert r.status_code == 200 and f'<html lang="{lang}">' in r.text
    for k in ("title", "heading", "placeholder", "submit"):
        assert tx[k].replace("&", "&amp;") in r.text, k
    assert "Accept-Language" in r.headers.get("vary", "")
    bad = c.post("/login", data={"password": "nope"}, headers={"Accept-Language": header})
    assert bad.status_code == 401 and tx["error"] in bad.text
    if lang == "en":
        assert not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", r.text), "英文登录页里有中日文"
    if lang != "zh":
        assert "登录" not in r.text and "口令" not in r.text


def test_throttled_message_in_each_language():
    for header, lang in (("en-US", "en"), ("ja-JP", "ja"), ("zh-CN", "zh")):
        c = TestClient(_app(_auth_settings()), follow_redirects=False)
        r = None
        for _ in range(12):
            r = c.post("/login", data={"password": "nope"}, headers={"Accept-Language": header})
            if r.status_code == 429:
                break
        assert r.status_code == 429 and r.text == _LOGIN_TEXT[lang]["throttled"]


def test_site_name_matches_the_main_ui():
    js = (ROOT / "webchat" / "js" / "i18n.js").read_text(encoding="utf-8")
    zh, en, ja = re.search(r'"app\.title": \["([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\]', js).groups()
    assert (_LOGIN_TEXT["zh"]["heading"], _LOGIN_TEXT["en"]["heading"], _LOGIN_TEXT["ja"]["heading"]) == (zh, en, ja)
