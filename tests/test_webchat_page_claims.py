"""公开站页面上写给访客的事实 (webchat/js/i18n.js) 与代码对得上 (3.4c)。

页面上的数字和名字有两种来源: 能从 /api/info 拿到的 (每天几题、重置时刻、模型名、服务商名) 在运行时取;
拿不到的 (日志里记问题的前多少个字符、额度计数保留几天、知识库是哪两个版本、embedding 和搜索用的是谁家)
只能写在文案里 —— 这个文件把它们逐条钉到代码上: 服务端改了而文案没跟, 这里会红。

每条从源码里抽东西的断言都带尺寸下限 (docs/RULES.md 规则 6-A)。核实表: .work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md
"""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from server import quota
from server.config import Settings
from server.main import create_app

ROOT = Path(__file__).resolve().parents[1]
WEBCHAT = ROOT / "webchat"
I18N = (WEBCHAT / "js" / "i18n.js").read_text(encoding="utf-8")


def _entry(key: str) -> tuple[str, str, str]:
    """i18n.js 里一条文案的 (中文, English, 日本語)。只认 `"key": ["…", "…", "…"]` 这个形状 (可跨行)。"""
    m = re.search(r'^\s*"' + re.escape(key) + r'":\s*\[\s*"((?:[^"\\]|\\.)*)",\s*"((?:[^"\\]|\\.)*)",\s*"((?:[^"\\]|\\.)*)"\s*\]',
                  I18N, re.M)
    assert m, f"i18n.js 里找不到 {key} (或形状变了)"
    return m.group(1), m.group(2), m.group(3)


def _strip_js(src: str) -> str:
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"^\s*//.*$", "", src, flags=re.M)
    return re.sub(r"(?<=[;{}),\s])//\s.*$", "", src, flags=re.M)


def test_question_prefix_length_in_the_log_matches_the_page():
    """关于页: 「问题的开头 (最多 100 个字符) 会写进服务器日志」。"""
    router = (ROOT / "server" / "router.py").read_text(encoding="utf-8")
    cuts = re.findall(r"question=body\.question\[:(\d+)\]", router)
    assert len(cuts) >= 3, f"抽取失效: 只找到 {cuts}"          # ask / ask_stream / flag (/ ask_compare)
    assert set(cuts) == {"100"}, cuts
    # 记问题的日志行只有这一种写法: 没有哪一行把整个问题写进日志
    assert not re.findall(r"log\.\w+\([^)]*question=body\.question\s*[,)]", router)
    zh, en, ja = _entry("about.records.1")
    assert "最多 100 个字符" in zh and "up to 100 characters" in en and "最大 100 文字" in ja


def test_counter_retention_days_match_the_page():
    """关于页: 「计数保留约 {days} 天」, days = i18n.js 的 RETENTION_DAYS = 服务端默认的 quota_retention_days。
    「约」: 清理按 UTC 日、每天至多一次、要有访问才触发 (quota._maybe_prune), 所以实际是 14–15 天。
    同一句里的「cookie 有效期一年」= visitor_cookie_max_age_s 的默认值。"""
    m = re.search(r"^export const RETENTION_DAYS = (\d+);", I18N, re.M)
    assert m, "i18n.js 里找不到 RETENTION_DAYS"
    assert int(m.group(1)) == quota._DEFAULTS["quota_retention_days"] == 14
    assert quota._DEFAULTS["visitor_cookie_max_age_s"] == 365 * 24 * 3600
    zh, en, ja = _entry("about.records.2")
    assert "保留约 {days} 天" in zh and "有效期一年" in zh
    assert "about {days} days" in en and "valid for one year" in en
    assert "約 {days} 日間" in ja and "有効期間 1 年" in ja


def test_reset_is_utc_midnight_as_the_page_says():
    """关于页: 重置时刻「即 UTC 0 点」(时刻本身取自接口; 这半句是写死的, 钉到服务端)。"""
    reset_at, secs = quota._reset_at()
    assert reset_at.endswith("T00:00:00Z") and 0 < secs <= 86400
    zh, en, ja = _entry("about.quota.reset")
    assert "UTC 0 点" in zh and "00:00 UTC" in en and "UTC 0 時" in ja


def test_a_question_counts_once_processing_starts_and_is_refunded_only_on_cap_refusal():
    """关于页: 「一道题一旦开始处理就算一题: 中途出错或你点了停止也算, 被拒绝的不算」。
    计数在 admit (检索之前); 退回只有一处: reserve 在这道题开始作答之前被全站预算拒掉。行为由
    tests/test_p2_l2_integration.py / test_p2_9_public_e2e.py 钉着, 这里钉「退回只有这一处」。"""
    src = (ROOT / "server" / "quota.py").read_text(encoding="utf-8")
    assert src.count("store.untake(*refund)") == 1
    assert "refund = None if st.answered else st.taken" in src
    admit = src.split("def admit(ctx, body) -> None:", 1)[1].split("\ndef ", 1)[0]
    assert "store.take(limits, st.day, n)" in admit and "untake" not in admit
    zh, en, ja = _entry("about.quota.count")
    assert "回答の開始前に拒否されたものは数えません" in ja
    # 「被拒绝的不算」只对开始作答之前的拒绝成立: 作答开始之后 (续写 / 重答那一轮) 撞上全站预算的不退 (st.answered)。
    assert "在开始作答之前就被拒绝的不算" in zh and "refused before answering starts" in en


def test_free_questions_can_fall_back():
    """关于页: 「出错时可能改由备用模型作答」。页面**不**写「回答下方会标明」: 回退徽标靠服务商在流式片段里报模型名,
    这一点没有在真实服务商上实测过 (llm_config.fell_back 的说明; 独立审查第二轮指出)。"""
    from server.config import SelectableModel
    from server.llm_config import _fallback_map

    s = Settings(selectable_models=[SelectableModel(id="m1", label="M1", model="anthropic/claude-haiku-5-5",
                                                    verified=False, max_output_tokens=16000)])
    assert {"m1": ["default-fallback"]} in _fallback_map(s)
    zh, en, ja = _entry("about.quota.3")
    assert "备用模型" in zh and "fallback model" in en and "代替モデル" in ja
    assert "标明" not in zh and "shown" not in en and "says so" not in en and "明示" not in ja


def test_counters_are_keyed_by_ip_and_visitor_cookie_and_hold_no_question_text():
    """关于页: 「按你的 IP 地址和一个匿名的浏览器标识 (cookie) 计数」。额度库的三张表里没有放文字内容的列。"""
    st = quota._ReqState(visitor="abc", ip="203.0.113.7", byok=False, day="2026-11-29")
    assert quota._keys(st) == ["v:abc", "ip:203.0.113.7"]
    assert quota._keys(quota._ReqState(visitor=None, ip="203.0.113.7", byok=False, day="d")) == ["ip:203.0.113.7"]
    from server import quota_store

    cols = re.findall(r"CREATE TABLE IF NOT EXISTS (\w+) \(([^;]+?)\);", quota_store._SCHEMA, re.S)
    assert [t for t, _ in cols] == ["counters", "spend", "reservations"]
    names = {t: re.findall(r"(?:^|,)\s*(\w+)\s+(?:TEXT|INTEGER|REAL)", body) for t, body in cols}
    assert names == {"counters": ["key", "day", "n"], "spend": ["day", "pool", "usd"],
                     "reservations": ["id", "day", "pool", "usd", "status", "created"]}


def test_flag_stores_question_answer_note_model_and_time(tmp_path):
    """关于页: 「点 ⚑ 标记时, 那一条的问题、回答、你写的备注、模型名和时间会存到服务器上 (没有设自动删除);
    问题和备注的开头也会写进服务器日志」。"""
    log = tmp_path / "flags.md"
    s = Settings(instance="private", auth_enabled=False, rate_limit_enabled=False, dogfood_log_override=str(log),
                 federation_enabled=False, study_lookup_enabled=False, study_docs_enabled=False)
    client = TestClient(create_app(s))          # 不进 with: 不跑 lifespan (用不着检索引擎)
    r = client.post("/api/flag", json={"question": "QQQ-what", "answer": "AAA-because", "note": "NNN-wrong",
                                       "model": "MMM-model"})
    assert r.status_code == 200, r.text
    text = log.read_text(encoding="utf-8")
    for needle in ("QQQ-what", "AAA-because", "NNN-wrong", "MMM-model"):
        assert needle in text, needle
    assert re.search(r"^## \d{4}-\d{2}-\d{2} \d{2}:\d{2} · MMM-model$", text, re.M), "条目标题 = 时间 + 模型名"
    zh, en, ja = _entry("about.records.3")
    assert all(w in ja for w in ("質問", "回答", "メモ", "モデル名", "時刻", "自動削除は設定していません", "サーバーのログ"))
    assert all(w in zh for w in ("问题", "回答", "备注", "模型名", "时间", "没有设自动删除", "服务器日志"))
    assert all(w in en for w in ("question", "answer", "note", "model name", "time", "no automatic deletion", "server log"))
    # 日志行: 问题前 100 个字符 + 备注前 120 个字符
    router = (ROOT / "server" / "router.py").read_text(encoding="utf-8")
    assert 'log.info("flag", question=body.question[:100], note=note[:120], path=str(path))' in router
    # 「没有设自动删除」: 服务端碰这个文件的只有两处 —— 追加写 (router.flag) 和读大小 (quota.admit_flag); 没有删、没有覆盖写
    server_src = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "server").glob("*.py")}
    assert len(server_src) >= 30
    users = sorted(n for n, s in server_src.items() if "dogfood_log_path" in s)
    assert users == ["config.py", "instance.py", "quota.py", "router.py"], users
    assert 'path.open("a", encoding="utf-8")' in server_src["router.py"]
    for name in users:
        assert not re.search(r"(unlink|truncate|rmtree|os\.remove|write_text)\(", server_src[name]), name
    # 浏览器发给 /api/flag 的就是这四个字段 (flag.js postFlag)
    flag_js = _strip_js((WEBCHAT / "js" / "flag.js").read_text(encoding="utf-8"))
    assert re.search(r"JSON\.stringify\(\{\s*question,\s*answer,\s*note:\s*flagNote\(note, msgObj\),\s*model\s*\}\)", flag_js)


def test_kb_versions_on_the_about_page_match_the_knowledge_base():
    """关于页: 「SDTM v2.0、SDTMIG v3.4」—— 与 vendor/sdtm-pedia 的 README 徽章一致 (KB 升版本时这里会红)。"""
    readme = (ROOT / "vendor" / "sdtm-pedia" / "README.md").read_text(encoding="utf-8")
    ig = re.search(r"badge/SDTM_IG-(v[\d.]+)-", readme)
    model = re.search(r"badge/SDTM-(v[\d.]+)-", readme)
    assert ig and model, "sdtm-pedia README 的版本徽章找不到了"
    for s in _entry("about.source.p"):
        assert f"SDTMIG {ig.group(1)}" in s and f"SDTM {model.group(1)}" in s, s
    assert (ig.group(1), model.group(1)) == ("v3.4", "v2.0")


def test_about_links_are_the_ones_already_in_the_repo():
    """关于页的五个外链都取自仓库里已有的文件, 不是新编的。"""
    links = dict(re.findall(r'^\s*(\w+): "(https://[^"]+)",', I18N.split("export const LINKS = {", 1)[1].split("};", 1)[0], re.M))
    assert sorted(links) == ["cdisc", "pedia", "pediaIssues", "rag", "ragIssues"]
    sources = "\n".join((ROOT / p).read_text(encoding="utf-8") for p in (
        "README.md", "vendor/sdtm-pedia/README.md", "vendor/sdtm-pedia/DISCLAIMER.md"))
    for name, url in links.items():
        assert url in sources, f"{name}: {url} 不在 README / sdtm-pedia README / DISCLAIMER 里"


def test_embedding_and_search_services_named_on_the_page():
    """关于页: 「问题会发给 embedding 服务 (OpenAI)」「搜索词会发给搜索服务 (Tavily)」「免费提问不联网」。"""
    from server import cost, web_search

    # 看类上的默认值, 不实例化: 本机 .env 里可以有 SDTM_RAG_EMBEDDING_MODEL, 那是那台机器的事
    assert Settings.model_fields["embedding_model"].default == "text-embedding-3-small"   # OpenAI 的 embedding 模型
    # 公开档启动自检要求 embedding 模型有固定价格; 固定价格表里的 embedding 模型只有这一个 ⇒ 公开档换不成别家而不改代码
    assert [k for k in cost._PRICES if "embedding" in k] == ["text-embedding-3-small"]
    assert "api.tavily.com" in web_search._API_URL
    assert quota._DEFAULTS["quota_free_web_enabled"] is False
    for s in _entry("about.records.4"):
        assert "OpenAI" in s
    for s in _entry("about.records.5"):
        assert "Tavily" in s


def test_key_leaves_the_browser_only_in_the_ask_stream_header():
    """关于页: 「只有用它提问时才会发出: key 放在那次提问的请求头里」; key 只存在浏览器的一个独立存储项里。"""
    files = {p.relative_to(WEBCHAT).as_posix(): _strip_js(p.read_text(encoding="utf-8"))
             for p in [WEBCHAT / "app.js", *sorted((WEBCHAT / "js").glob("*.js"))]}
    assert len(files) >= 14, sorted(files)
    # 存 key 的那个 localStorage 键只在 byok.js 里出现
    assert [f for f, s in files.items() if "sdtm_byok_key_v1" in s or "BYOK_KEY_LS" in s] == ["js/byok.js"]
    # 请求头的名字只在 byok.js 里出现; 带 key 的 headers 对象只在 stream.js 里被并进请求
    assert [f for f, s in files.items() if "X-LLM-Api-Key" in s or "KEY_HEADER" in s] == ["js/byok.js"]
    assert [f for f, s in files.items() if "byok.headers" in s] == ["js/stream.js"]
    # 全前端只有三处 fetch: /api/info (不带任何头)、/api/flag (只有 Content-Type)、/api/ask_stream
    fetches = sorted((f, m) for f, s in files.items() for m in re.findall(r'fetch\(\s*"([^"]+)"', s))
    assert fetches == [("app.js", "/api/info"), ("js/flag.js", "/api/flag"), ("js/stream.js", "/api/ask_stream")]
    assert re.search(r'fetch\("/api/info"\)', files["app.js"])
    assert re.search(r'fetch\("/api/flag",\s*\{\s*method: "POST", headers: \{ "Content-Type": "application/json" \},',
                     files["js/flag.js"])
    # 存档 (会话) 与偏好里不放 key: store.js 不认识这两个名字
    assert "byok" not in files["js/store.js"].lower()


def test_user_key_is_used_for_answer_rounds_only_and_at_the_preset_address():
    """关于页: 「它只用来向你选的那家服务商请求生成回答, 接口地址是本站预设的, 不能改」。"""
    from server import providers

    assert providers.BYOK_PURPOSES == ("answer", "continue", "regen")
    src = (ROOT / "server" / "providers.py").read_text(encoding="utf-8")
    # 自带 key 的调用: 地址永远取预设的 (不取请求里的、不取环境变量的)
    assert 'out["api_base"] = t["api_base"]' in src
    # 公开档带自定义地址的请求头 ⇒ 拒绝 (instance.check_request)
    inst = (ROOT / "server" / "instance.py").read_text(encoding="utf-8")
    assert re.search(r'if request\.headers\.get\(BYOK_BASE_HEADER\) is not None:\s*\n\s*_refuse\(400, "custom_base_not_allowed"', inst)


def test_unverified_note_says_what_the_verified_flag_means():
    """输入框下那行提示: 「这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实」。
    它在 verified 不为 true 时显示 (显示条件由 webchat/tests/app_tier.test.mjs 钉着); verified 的含义写死在配置模型上:
    ⟺ 该模型跑过抽检并通过。所以「还没有通过」对「没抽检过」和「抽检了没达标」两种情形都成立。"""
    config = (ROOT / "server" / "config.py").read_text(encoding="utf-8")
    assert re.search(r"verified: bool\s+# ⟺ 该模型跑过反捏造抽检 .*并通过", config), "verified 的含义变了: 这行提示要跟着核对"
    zh, en, ja = _entry("model.warning")
    assert "还没有通过本站的抽检" in zh and "has not yet passed this site's spot check" in en
    assert "抜き取り検査にまだ合格していません" in ja
    # 前端判的是「verified 不为 true」(两处, 同一个判据), 不是「verified 为 false」
    app = _strip_js((WEBCHAT / "app.js").read_text(encoding="utf-8"))
    assert app.count('o.dataset.verified === "true"') == 2
