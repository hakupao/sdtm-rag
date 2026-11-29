"""3.4c 变异验证 (docs/RULES.md 规则 5): 把承诺措辞 / 「未验证」提示的显示条件 / 语言规则 / 窄屏布局 / 页面数字逐个改坏,
看对应的测试是不是真的变红、红的是不是该红的那几条。M28 起是第二轮: 独立代码审查做出来的存活变异, 和审查之后新增的行为。

自证 (规则 5 的几种栽法):
  - 每个变异先断言 old 在文件里恰好出现 1 次, 写盘后**读回**确认 new 在、sha256 变了 (变异真的打上了);
  - 原始字节在动手前读进内存, 每个变异单独一份, 还原 = 把那份字节写回 (不用 git checkout), 放在 finally 里;
  - 还原后比 sha256, 不等就立刻停;
  - 开头先在没有变异的代码上跑一遍三组测试, 必须全绿 (否则后面的「红」说明不了什么);
  - 记录的是 summary 行 + 变红的测试名 + 第一条失败信息, 不只是条数; 「期望变红的测试」不在实际变红的里面 ⇒ 判 SURVIVED。

运行 (检出根目录, 约 8 分钟; 浏览器那组需要 playwright):
  .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_mutations.py | tee .work/10_split_and_public/evidence/checkpoints/p3_4c_mutations_output.txt
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = str(ROOT / ".venv" / "bin" / "python")

NODE = ["node", "--test", *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "webchat" / "tests").glob("*.test.mjs"))]
CLAIMS = [PY, "-m", "pytest", "tests/test_webchat_page_claims.py", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "-rf"]
BROWSER = [PY, "-m", "pytest", "tests/test_webchat_i18n_browser.py", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "-rf"]
MODEL = [PY, "-m", "pytest", "tests/test_model_switching.py", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "-rf"]


def _no_abs(text: str) -> str:
    """失败信息里会带出检出根目录的绝对路径 (node 的调用栈、pytest 的文件名): 留档前换成占位符。"""
    return text.replace(str(ROOT), "<检出根>")


def run(cmd):
    """-> (summary 行, 变红的测试名列表, 第一条失败信息)。"""
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    out = p.stdout + p.stderr
    if cmd[0] == "node":
        tests = re.search(r"^ℹ tests (\d+)", out, re.M)
        fail = re.search(r"^ℹ fail (\d+)", out, re.M)
        summary = f"node: tests {tests.group(1) if tests else '?'} fail {fail.group(1) if fail else '?'} (exit {p.returncode})"
        tail = out.split("failing tests:", 1)[1] if "failing tests:" in out else ""
        red = [m.group(1).strip() for m in re.finditer(r"^✖ (.+?) \(\d", tail, re.M)]
        msg = re.search(r"AssertionError[^\n]*\n?[^\n]*", tail)
        return summary, red, (_no_abs(msg.group(0).replace("\n", " "))[:260] if msg else "")
    last = [ln for ln in out.strip().splitlines() if ln.strip()][-1]
    red = [m.group(1) for m in re.finditer(r"^FAILED \S+::(\S+)", out, re.M)]
    red += [m.group(1) for m in re.finditer(r"^ERROR (\S+)", out, re.M)]
    msg = re.search(r"^E\s+(.+)$", out, re.M)
    return f"pytest: {last} (exit {p.returncode})", red, (_no_abs(msg.group(1))[:260] if msg else "")


# (编号, 文件, old, new, 跑哪组, 期望变红的测试名里应含的片段)
M = [
    ("M01 承诺: 删掉「不写入日志」", "webchat/js/i18n.js",
     '"about.byok.k3": ["服务器只在内存中使用它, 不写入磁盘, 不写入日志。"', '"about.byok.k3": ["服务器只在内存中使用它, 不写入磁盘。"',
     NODE, ["承诺类文案: 该有的话在", "承诺类文案的指纹"]),
    ("M02 承诺: 加一句「只在本次请求里使用」", "webchat/js/i18n.js",
     "服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。用自己的 key 提问不占免费额度",
     "服务器只在本次请求里使用, 只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。用自己的 key 提问不占免费额度",
     NODE, ["全表: 没有绝对化的词", "承诺类文案的指纹"]),
    ("M03 承诺: 关键词都不碰, 只改一个词 (服务商 → 第三方)", "webchat/js/i18n.js",
     "问题和这次对话最近的几轮会发给答题模型的服务商; 用自己的 key 时就是你选的那家。", "问题和这次对话最近的几轮会发给答题模型的第三方; 用自己的 key 时就是你选的那家。",
     NODE, ["承诺类文案的指纹"]),
    ("M04 承诺: 私有档的说明也写上经 Cloudflare", "webchat/js/i18n.js",
     "用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用", "用它提问时, key 随请求经 Cloudflare 发到本站服务器; 服务器只在内存中使用",
     NODE, ["承诺类文案: 该有的话在"]),
    ("M05 英文版删掉 unencrypted", "webchat/js/i18n.js",
     '"The key is stored in this device\'s browser (localStorage, unencrypted) until', '"The key is stored in this device\'s browser (localStorage) until',
     NODE, ["承诺类文案: 该有的话在"]),
    ("M06 保留天数: 页面写 30 天", "webchat/js/i18n.js", "export const RETENTION_DAYS = 14;", "export const RETENTION_DAYS = 30;",
     CLAIMS, ["test_counter_retention_days_match_the_page"]),
    ("M07 保留天数: 服务端默认改成 7 天", "server/quota.py", '"quota_retention_days": 14,', '"quota_retention_days": 7,',
     CLAIMS, ["test_counter_retention_days_match_the_page"]),
    ("M08 日志: ask_stream 记问题的前 200 个字符", "server/router.py",
     '"ask_stream", question=body.question[:100], corpus=routed,', '"ask_stream", question=body.question[:200], corpus=routed,',
     CLAIMS, ["test_question_prefix_length_in_the_log_matches_the_page"]),
    ("M09 key: ⚑ 标记的请求也带上 key 头", "webchat/js/flag.js",
     'method: "POST", headers: { "Content-Type": "application/json" },', 'method: "POST", headers: { "Content-Type": "application/json", "X-LLM-Api-Key": "x" },',
     CLAIMS, ["test_key_leaves_the_browser_only_in_the_ask_stream_header"]),
    ("M10 「未验证」提示: 本站模型一律不显示", "webchat/app.js",
     '$("model-warning").hidden = !o || o.dataset.verified === "true";', '$("model-warning").hidden = true;',
     NODE, ["「未验证」提示的显示条件没有变"]),
    ("M11 「未验证」提示: 本站模型一律显示", "webchat/app.js",
     '$("model-warning").hidden = !o || o.dataset.verified === "true";', '$("model-warning").hidden = false;',
     NODE, ["「未验证」提示的显示条件没有变"]),
    ("M12 「未验证」提示: 用自己的 key 时不显示", "webchat/app.js",
     '$("model-warning").hidden = false;   // BYOK 模型的反捏造边界未在本站验证', '$("model-warning").hidden = true;   // BYOK 模型的反捏造边界未在本站验证',
     NODE, ["「未验证」提示的显示条件没有变"]),
    ("M13 语言: 其它语言在私有档也给英文", "webchat/js/i18n.js", 'return tier === "public" ? "en" : "zh";', 'return "en";',
     NODE, ["语言规则"]),
    ("M14 语言: 其它语言在公开档也给中文", "webchat/js/i18n.js", 'return tier === "public" ? "en" : "zh";', 'return "zh";',
     NODE, ["语言规则"]),
    ("M15 语言 (浏览器里): 其它语言在私有档也给英文", "webchat/js/i18n.js", 'return tier === "public" ? "en" : "zh";', 'return "en";',
     BROWSER, ["test_private_tier_chinese_ui_is_the_baseline_plus_two_entry_points[ja-JP]",
               "test_default_language_follows_the_browser_and_the_tier[private-ja-JP-zh]"]),
    ("M16 文案表: 删掉一条在用的", "webchat/js/i18n.js", '  "retry": ["重试", "Retry"],\n', "",
     NODE, ["代码和 index.html 里用到的每个文案 key 都在表里"]),
    ("M17 文案表: 英文格留空", "webchat/js/i18n.js", '"copied": ["已复制", "Copied"],', '"copied": ["已复制", ""],',
     NODE, ["每条文案: 中文、英文两格都有字"]),
    ("M18 额度数字写死成 10", "webchat/js/i18n.js",
     '"notes.quota.p": ["每个浏览器每天可以免费问 {n} 题{reset}。', '"notes.quota.p": ["每个浏览器每天可以免费问 10 题{reset}。',
     NODE, ["空状态: 公开档多四段说明"]),
    ("M19 私有档空状态也加四段说明", "webchat/app.js",
     'return tierView.tier === "public" ? { quota: quotaState, onAbout: () => about.open() } : null;',
     'return { quota: quotaState, onAbout: () => about.open() };',
     NODE, ["空状态: 公开档多四段说明"]),
    ("M20 私有档的关于也列「本站会记录什么」", "webchat/js/about.js", "  if (pub) {\n    out.push(section(\"records\"", "  if (true) {\n    out.push(section(\"records\"",
     NODE, ["关于: 公开档七节"]),
    ("M21 额度用完提示: 用自己的 key 时也显示", "webchat/app.js",
     'const out = !!quotaState && tierView.tier === "public" && !byok && quotaState.free_remaining <= 0;',
     'const out = !!quotaState && tierView.tier === "public" && quotaState.free_remaining <= 0;',
     NODE, ["额度用完提示"]),
    ("M22 生成中也允许换语言", "webchat/app.js", '  if (busy) return;\n  chooseLang(', '  chooseLang(',
     NODE, ["语言切换"]),
    ("M23 窄屏: 侧栏不再是抽屉", "webchat/style.css",
     "  #sidebar { position: fixed; top: 0; bottom: 0; left: 0; z-index: 40;", "  #sidebar-off { position: fixed; top: 0; bottom: 0; left: 0; z-index: 40;",
     BROWSER, ["test_narrow_screen_layout[zh-CN]", "test_narrow_screen_layout[en-US]"]),
    ("M24 主区很窄时 (没有额度徽标的那条规则) 徽标不换到第二行", "webchat/style.css",
     "  .topbar-badges { order: 3; flex: 1 0 100%; flex-wrap: wrap; gap: 6px; }", "  .topbar-badges { flex-wrap: wrap; gap: 6px; }",
     BROWSER, ["test_topbar_keeps_everything_inside_at_medium_widths[private-zh-CN-False-641]"]),
    ("M25 窄屏: 抽屉开合写进偏好", "webchat/js/ui.js", "    if (wasNarrow) drawerOpen = !isCollapsed;\n    else {", "    if (wasNarrow) drawerOpen = !isCollapsed;\n    {",
     BROWSER, ["test_narrow_screen_layout[zh-CN]"]),
    ("M26 英文界面漏翻一处 (发送钮的提示)", "webchat/app.js",
     'setSending(false);   // 发送钮的 title / aria-label 按当前语言填', '// setSending(false);   // 发送钮的 title / aria-label 按当前语言填',
     BROWSER, ["test_english_ui_has_no_chinese_left_in_any_public_state"]),
    ("M27 私有档中文界面改一个字 (重试 → 再试)", "webchat/js/i18n.js", '"retry": ["重试", "Retry"],', '"retry": ["再试", "Retry"],',
     BROWSER, ["test_private_tier_chinese_ui_is_the_baseline_plus_two_entry_points[zh-CN]"]),
    # ── 第二轮: 独立审查做出来的存活变异 (R2 / R5 / R8) 和审查后新增的行为 ──
    ("M28 两档的 key 说明对调 (审查 R8, 第一轮存活)", "webchat/app.js",
     't(tierView.tier === "public" ? "byok.hintPublic" : "byok.hintPrivate")', 't(tierView.tier === "public" ? "byok.hintPrivate" : "byok.hintPublic")',
     NODE, ["key 的去向说明按档位选"]),
    ("M29 私有档的 key 说明也用公开档那句 (审查 R1, 第一轮红错了原因)", "webchat/app.js",
     't(tierView.tier === "public" ? "byok.hintPublic" : "byok.hintPrivate")', 't(tierView.tier === "public" ? "byok.hintPublic" : "byok.hintPublic")',
     NODE, ["key 的去向说明按档位选"]),
    ("M30 不在浏览器基线里的原有中文改一个字 (审查 R2, 第一轮存活)", "webchat/js/i18n.js",
     '"web.s.failed": ["⚠ 本次未联网: 搜索请求失败, 以下回答仅基于知识库"', '"web.s.failed": ["⚠ 本次未联网: 搜索请求失败, 以下回答只基于知识库"',
     NODE, ["3.4c 之前就有的中文文案一个字都没变"]),
    ("M31 选了会话不收抽屉 (审查 R5, 第一轮存活)", "webchat/app.js",
     "onSelect: (id) => { store.currentId = id; save(); paintAll(); sidebarUI.closeIfDrawer(); },", "onSelect: (id) => { store.currentId = id; save(); paintAll(); },",
     BROWSER, ["test_drawer_focus_escape_and_selecting_a_conversation"]),
    ("M32 全站预算拒绝: 自带 key 的访客也看免费访客那句", "webchat/js/notices.js",
     'if (code === "site_cap_reached" && ctx.byok) return "site_cap_reached_byok";', 'if (code === "site_cap_reached" && false) return "site_cap_reached_byok";',
     NODE, ["site_cap_reached: 免费访客与自带 key 的访客看到的是两句话", "site_cap_reached: 免费访客给「去填 key」"]),
    ("M34 按天的上限仍然说「请 N 秒后再试」", "webchat/js/notices.js",
     'if (code === "rate_limited" && Number(retry) > DAILY_LIMIT_MIN_S) return "daily_limit";', "",
     NODE, ["rate_limited: 等几十秒的说秒数"]),
    # 这一条在第二轮的第一次运行里**存活**了 (当时的写法是 @media 900px, 测试没有查徽标是否被截断): 查出按窗口宽度切本身不对,
    # 改成按主区宽度的容器查询, 测试补了「徽标上的字不被截断」。现在的变异 = 把「有额度徽标」的界线从 900 收到 520。
    ("M35 有额度徽标时顶栏换行的界线从主区 900px 收到 520px", "webchat/style.css",
     "@container main (max-width: 900px) {", "@container main (max-width: 520px) {",
     BROWSER, ["test_topbar_keeps_everything_inside_at_medium_widths[public-en-US-False-901]",
               "test_topbar_keeps_everything_inside_at_medium_widths[public-en-US-True-1024]"]),
    # 这一条第一次跑也**存活**了: 「标题不缩」是一行放不下时的兜底, 而当时的测试用的名字都放得下。补了一条用超长名字逼出兜底的测试。
    ("M44 顶栏一行时让标题也能缩 (第一版的写法)", "webchat/style.css",
     "text-overflow: ellipsis; min-width: 0; flex: 0 0 auto; }", "text-overflow: ellipsis; min-width: 0; }",
     BROWSER, ["test_a_very_long_model_name_shrinks_the_badge_not_the_title"]),
    ("M36 抽屉打开时不把背后的主区设 inert", "webchat/js/ui.js", "    if (main) main.inert = overlaid();\n", "",
     BROWSER, ["test_drawer_focus_escape_and_selecting_a_conversation"]),
    ("M37 关于面板关闭后不还焦点", "webchat/js/about.js", '    if (opener && typeof opener.focus === "function") opener.focus();\n', "",
     BROWSER, ["test_about_dialog_traps_focus_and_returns_it"]),
    ("M38 没改名就失焦也照存标题", "webchat/js/render.js",
     '      if (convTitle(c) === t("chat.untitled") && String(v).trim() === t("chat.untitled")) return;\n', "",
     BROWSER, ["test_untouched_rename_of_an_untitled_chat_does_not_freeze_its_title"]),
    ("M39 私有档 (开了自带 key) 的 key 说明写回旧句", "webchat/js/i18n.js",
     '"key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。",',
     '"key 只存在本浏览器 (独立存储项), 只随请求头经本站转给所选服务商; 服务端不落盘、不写日志。用自己的 key 不占免费额度。",',
     BROWSER, ["test_private_tier_with_own_key_enabled_changes_only_the_key_note[zh-CN]"]),
    ("M40 ⚑ 标记的日志行多记备注 (前 500 个字符)", "server/router.py",
     'log.info("flag", question=body.question[:100], note=note[:120], path=str(path))', 'log.info("flag", question=body.question[:100], note=note[:500], path=str(path))',
     CLAIMS, ["test_flag_stores_question_answer_note_model_and_time"]),
    ("M41 重置时刻改成 UTC 8 点", "server/quota.py",
     "nxt = datetime.datetime.combine(now.date() + datetime.timedelta(days=1), datetime.time(),", "nxt = datetime.datetime.combine(now.date() + datetime.timedelta(days=1), datetime.time(8),",
     CLAIMS, ["test_reset_is_utc_midnight_as_the_page_says"]),
    ("M42 回退徽标文案里的「已回退」删掉 (旧静态闸的新锚点)", "webchat/js/i18n.js",
     '"badge.modelFellBack": ["模型: {label} → 实际 {used}（已回退）· 验证状态未知"', '"badge.modelFellBack": ["模型: {label} → 实际 {used} · 验证状态未知"',
     MODEL, ["test_badge_text_reads_the_fell_back_field"]),
    ("M43 回退分支删掉 (旧静态闸的另一半锚点)", "webchat/js/render.js",
     't("badge.modelFellBack", { label, used: modelsUsed.join(t("list.sep")) })', 't("badge.modelUnknown", { label })',
     MODEL, ["test_badge_text_reads_the_fell_back_field"]),
    # ── 第三轮: 独立代码审查第二轮做出来的存活变异 (N1 / N2 / N4) ──
    ("M45 流内 error 事件的拒绝文案不带「是否用了自己的 key」(审查 N4, 存活过)", "webchat/js/stream.js",
     "onError(refusalText(d, undefined, null, rctx), d, rctx);", "onError(refusalText(d), d, rctx);",
     NODE, ["流内 error 事件的拒绝"]),
    ("M46 拒绝文案里的服务商显示名传空 (审查 N1, 存活过)", "webchat/js/stream.js",
     'providerLabel: usedByok ? byok.providerLabel : "" };', 'providerLabel: "" };',
     NODE, ["流内 error 事件的拒绝"]),
    ("M47 跨过窄屏断点时不重算抽屉状态 (审查 N2, 存活过)", "webchat/js/ui.js",
     'mq.addEventListener("change", () => { drawerOpen = false; apply(); });', 'mq.addEventListener("change", () => { drawerOpen = false; });',
     BROWSER, ["test_drawer_focus_escape_and_selecting_a_conversation"]),
    ("M48 「去填 key」按钮看的是失败那一刻的设置, 不是这次请求", "webchat/app.js",
     "else if (tierView.providers.length && !(rctx && rctx.byok)) appendOpenSettings(turn);", "else if (tierView.providers.length) appendOpenSettings(turn);",
     NODE, ["site_cap_reached: 免费访客给「去填 key」", "流内 error 事件的拒绝"]),
    ("M49 从设置里的「详细说明」打开关于前不挪焦点", "webchat/app.js",
     '  if (typeof $("settings-btn").focus === "function") $("settings-btn").focus();\n', "",
     BROWSER, ["test_about_dialog_traps_focus_and_returns_it"]),
    ("M50 关于页重新写上「回答下方会标明」(没有实测依据的话)", "webchat/js/i18n.js",
     "出错时可能改由备用模型作答。免费提问不联网检索。", "出错时可能改由备用模型作答, 回答下方会标明。免费提问不联网检索。",
     CLAIMS, ["test_free_questions_can_fall_back"]),
    # ── 「未验证」提示改写之后 (2026-11-29) ──
    ("M51 「未验证」提示写回原来的内部用语", "webchat/js/i18n.js",
     '"model.warning": ["⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。",', '"model.warning": ["⚠ 该模型的反捏造边界未在其上验证",',
     NODE, ["「未验证」提示: 只说核实得了的事", "承诺类文案的指纹"]),
    ("M52 「未验证」提示加一句定性 (可能编造)", "webchat/js/i18n.js",
     "这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。\",", "这个模型还没有通过本站的抽检, 回答可能编造, 请对照回答下面的「来源」核实。\",",
     NODE, ["「未验证」提示: 只说核实得了的事"]),
    ("M53 「未验证」提示的英文说过头 (unreliable)", "webchat/js/i18n.js",
     "This model has not yet passed this site's spot check;", "This model is unreliable and has not yet passed this site's spot check;",
     NODE, ["「未验证」提示: 只说核实得了的事"]),
    ("M54 私有档里这行提示还是旧句 (index.html 的默认文字不算, 看的是浏览器里实际显示的)", "webchat/js/i18n.js",
     '"model.warning": ["⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。",', '"model.warning": ["⚠ 该模型的反捏造边界未在其上验证",',
     BROWSER, ["test_private_tier_chinese_ui_is_the_baseline_plus_two_entry_points[zh-CN]"]),
    ("M55 verified 的含义在配置里被改了 (提示要跟着核对)", "server/config.py",
     "verified: bool   # ⟺ 该模型跑过反捏造抽检 (Rule 9 + 答题侧 guardrail) 并通过", "verified: bool   # ⟺ 该模型在可选清单里",
     CLAIMS, ["test_unverified_note_says_what_the_verified_flag_means"]),
    ("M56 用自己的 key 时也显示「这个模型还没有通过…」那一句 (独立审查第四轮指出的不准之处)", "webchat/app.js",
     '$("model-warning").textContent = t("model.warningOwnKey");', '$("model-warning").textContent = t("model.warning");',
     NODE, ["「未验证」提示的显示条件没有变"]),
    ("M57 清掉 key 之后提示不换回本站模型那一句", "webchat/app.js",
     '      $("model-warning").textContent = t("model.warning");   // 只换字, 上一行的显示条件没有动\n', "",
     NODE, ["「未验证」提示的显示条件没有变"]),
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:12]


def main() -> int:
    print("== 没有变异时 (三组都必须全绿) ==")
    for name, cmd in (("node", NODE), ("claims", CLAIMS), ("browser", BROWSER), ("model", MODEL)):
        summary, red, _ = run(cmd)
        print(f"  {name}: {summary}")
        if red or "fail 0" not in summary and "passed" not in summary or " failed" in summary:
            print("  基线不绿, 停。", red)
            return 2
    survived = []
    print("\n== 变异 ==")
    for label, rel, old, new, cmd, expect in M:
        path = ROOT / rel
        orig = path.read_bytes()
        text = orig.decode("utf-8")
        n = text.count(old)
        if n != 1:
            print(f"{label}: 定位失败 (old 出现 {n} 次) —— 没有跑")
            survived.append(label + " [没打上]")
            continue
        try:
            path.write_bytes(text.replace(old, new).encode("utf-8"))
            back = path.read_bytes()
            assert sha(back) != sha(orig), "写盘后 sha 没变"
            assert (new in back.decode("utf-8")) if new else (old not in back.decode("utf-8")), "读回来没看到变异"
            summary, red, msg = run(cmd)
        finally:
            path.write_bytes(orig)
        assert sha(path.read_bytes()) == sha(orig), f"{rel} 没有还原干净"
        hit = [e for e in expect if any(e in r for r in red)]
        verdict = "RED (对)" if len(hit) == len(expect) else ("RED (但不是期望的那几条)" if red else "SURVIVED")
        if verdict != "RED (对)":
            survived.append(label)
        print(f"{label}\n   {rel}  sha {sha(orig)} → {sha(back)} → {sha(path.read_bytes())} (已还原)")
        print(f"   {summary}\n   变红: {red}\n   第一条失败信息: {msg}\n   期望变红: {expect}\n   判定: {verdict}")
    print(f"\n== 合计 {len(M)} 个变异, 判 RED (对) {len(M) - len(survived)} 个 ==")
    if survived:
        print("没有按期望变红的:", survived)
    print("\n== 还原之后再跑一遍 (必须回到全绿) ==")
    for name, cmd in (("node", NODE), ("claims", CLAIMS), ("browser", BROWSER), ("model", MODEL)):
        print(f"  {name}: {run(cmd)[0]}")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main())
