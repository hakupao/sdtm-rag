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
