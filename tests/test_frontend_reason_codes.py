"""服务端发给界面的内部码, 前端必须都认得 (2026-12-18: 研读包挂上原因按 code 出三语)。
少一个 ⇒ 界面显示兜底句「其他（code）」—— 不出错但等于没翻译, 这条把两边钉在一起。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_attached_dossier_reason_has_frontend_text():
    src = (ROOT / "server" / "dossier_trigger.py").read_text(encoding="utf-8")
    attached = set(re.findall(r'DossierDecision\(True, "([^"]+)"', src))
    assert attached == {"forced_on", "auto:domain+scope"}, attached   # 新增挂上原因时: 前端 + 这里一起改
    js = (ROOT / "webchat" / "js" / "dossier.js").read_text(encoding="utf-8")
    table = js.split("const REASON_TEXT = {", 1)[1].split("};", 1)[0]
    for code in attached:
        assert re.search(rf'^\s*"?{re.escape(code)}"?:', table, re.M), code


def _server_refusal_codes() -> set[str]:
    codes = set()
    for f in (ROOT / "server").glob("*.py"):
        src = f.read_text(encoding="utf-8")
        codes |= set(re.findall(r'(?:ServiceRefusal|_refuse|_json_refusal)\(\s*\d+,\s*"([a-z_]+)"', src))
        codes |= set(re.findall(r'sse\("error", \{"code": "([a-z_]+)"', src))
    return codes


def test_every_server_refusal_code_has_text_in_all_three_languages():
    """服务端发的每个拒绝 / 错误 code, 前端拒绝表 (webchat/js/notices.js REFUSAL) 的中英日三份都要有 ——
    少一个 ⇒ 界面显示兜底句「请求被拒绝（code）」(2026-12-18 第三轮: 502 / 流内生成失败也改为 code)。"""
    codes = _server_refusal_codes()
    assert {"retrieval_unavailable", "llm_unavailable", "stream_failed", "question_empty", "site_busy"} <= codes, codes
    js = (ROOT / "webchat" / "js" / "notices.js").read_text(encoding="utf-8")
    table = js.split("export const REFUSAL = {", 1)[1].split("\n};", 1)[0]
    parts = re.split(r"^  (zh|en|ja): \{$", table, flags=re.M)
    langs = dict(zip(parts[1::2], parts[2::2], strict=True))
    assert set(langs) == {"zh", "en", "ja"}
    for lang, body in langs.items():
        keys = re.findall(r"^    ([a-z_]+):", body, re.M)
        # 对象字面量里重复的键后写者生效, 前一条成了死代码 (第三轮审查发现 site_busy 重复)
        assert len(keys) == len(set(keys)), f"{lang} 重复: {sorted(k for k in set(keys) if keys.count(k) > 1)}"
        have = set(keys)
        assert codes <= have, f"{lang} 缺: {sorted(codes - have)}"
