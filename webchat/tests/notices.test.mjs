import test from "node:test";
import assert from "node:assert/strict";
import { refusalText, httpErrorView, downgradeLines, renderDowngrades, quotaText, DAILY_LIMIT_MIN_S } from "../js/notices.js";

const hhmm = (iso) => { const d = new Date(iso); return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`; };
const RESET = "2026-11-27T00:00:00Z";

// (3.4c: notices.pickLang 删掉了 —— 界面语言的规则搬到 js/i18n.js 的 pickLang, 由 i18n.test.mjs 钉住。)

test("§2.3 每个 code 都有 zh 与 en 文案, 且不是 code 原样回显", () => {
  const codes = ["free_quota_exhausted", "site_cap_reached", "free_tier_disabled", "rate_limited",
    "byok_key_invalid", "byok_provider_error", "model_not_allowed", "custom_base_not_allowed",
    "not_on_this_tier", "request_too_large", "provider_required", "byok_key_missing",
    "site_busy", "storage_full"];
  for (const lang of ["zh", "en"]) {
    for (const code of codes) {
      const t = refusalText({ code, message: "SERVER_MSG" }, lang);
      assert.ok(t && t !== code && !t.includes("SERVER_MSG"), `${lang}/${code}: ${t}`);
    }
  }
});

test("site_busy (v1.2) 带重试秒数, 且不算额度类拒绝 (重试按钮保留)", async () => {
  const { isQuotaRefusal } = await import("../js/notices.js");
  assert.ok(refusalText({ code: "site_busy", retry_after_s: 15 }, "zh").includes("15 秒"));
  assert.ok(refusalText({ code: "site_busy" }, "en", "15").includes("15 seconds"));
  assert.equal(isQuotaRefusal({ code: "site_busy" }), false);
  assert.equal(isQuotaRefusal({ code: "site_cap_reached" }), true);
});

test("429 文案带重置时间 / 重试秒数; Retry-After 头兜底", () => {
  const zh = refusalText({ code: "free_quota_exhausted", remaining: 0, reset_at: RESET }, "zh");
  assert.ok(zh.includes("今日免费额度已用完") && zh.includes(hhmm(RESET)) && zh.includes("API key"), zh);
  const en = refusalText({ code: "free_quota_exhausted", reset_at: RESET }, "en");
  assert.ok(en.includes("free questions") && en.includes(hhmm(RESET)), en);
  assert.ok(refusalText({ code: "rate_limited", retry_after_s: 7 }, "zh").includes("7 秒"));
  assert.ok(refusalText({ code: "rate_limited" }, "en", "12").includes("12 seconds"));
  assert.ok(refusalText({ code: "site_cap_reached", reset_at: RESET }, "zh").includes("本站今日的免费总额度"));
  assert.ok(refusalText({ code: "model_not_allowed", allowed: ["a", "b"] }, "zh").includes("a, b"));
  assert.ok(refusalText({ code: "byok_provider_error", provider: "deepseek", upstream_status: 500 }, "en").includes("HTTP 500"));
});

test("未知 code ⇒ 按界面语言的兜底句 (带 code), 不显示服务端 message; 畸形 detail 不抛", () => {
  assert.equal(refusalText({ code: "brand_new", message: "新拒绝" }, "zh"), "请求被拒绝（brand_new）。");
  assert.equal(refusalText({ code: "brand_new", message: "新拒绝" }, "en"), "The request was refused (brand_new).");
  assert.equal(refusalText({ code: "brand_new", message: "新拒绝" }, "ja"), "リクエストが拒否されました（brand_new）。");
  assert.equal(refusalText({ code: "toString" }, "en"), "The request was refused (toString).");
  assert.equal(refusalText({ message: "x" }, "en"), "The request was refused.");
  // 服务端 422 已改为带 code (2026-12-18 第二轮): 空问题 / 私有档未知模型
  assert.equal(refusalText({ code: "question_empty", message: "question must not be empty" }, "en"), "The question must not be empty.");
  // 第三轮: 502 与流内生成失败也带 code, 三语
  for (const [code, msg] of [["retrieval_unavailable", "Retrieval service temporarily unavailable."],
                             ["llm_unavailable", "LLM service temporarily unavailable."], ["stream_failed", "LLM stream failed"]]) {
    for (const lang of ["zh", "en", "ja"]) {
      const txt = refusalText({ code, message: msg }, lang);
      assert.ok(!txt.includes(msg) && !txt.includes(code), `${code}/${lang}: ${txt}`);
      if (lang !== "en") assert.ok(!/[A-Za-z]{4,}/.test(txt), `${code}/${lang}: ${txt}`);
    }
  }
  assert.equal(httpErrorView(502, { detail: { code: "retrieval_unavailable", message: "x" } }, null, "ja").text,
               "検索サービスが一時的に利用できません。しばらくしてからもう一度お試しください。");
  assert.ok(refusalText({ code: "model_not_allowed", allowed: ["opus-5"], message: "unknown model 'x'" }, "ja").includes("opus-5"));
  assert.equal(typeof refusalText(null, "zh"), "string");
  assert.equal(typeof refusalText({ code: "free_quota_exhausted", reset_at: "garbage" }, "zh"), "string");
});

test("httpErrorView: 对象 detail / 字符串 detail / 其它 三种形态", () => {
  const r = httpErrorView(429, { detail: { code: "free_quota_exhausted", reset_at: RESET } }, "3600", "zh");
  assert.ok(r.text.includes("今日免费额度已用完"));
  assert.equal(r.detail.code, "free_quota_exhausted");
  // 私有档未知模型 422 的旧形态: 字符串 detail 当文案
  assert.deepEqual(httpErrorView(422, { detail: "unknown model x" }), { text: "服务错误 422：unknown model x", detail: null });
  // FastAPI 校验错误数组 / 非 JSON / 无 body ⇒ 与改前逐字相同
  assert.deepEqual(httpErrorView(422, { detail: [{ loc: ["body"] }] }), { text: "服务错误 422", detail: null });
  assert.deepEqual(httpErrorView(502, null), { text: "服务错误 502", detail: null });
  assert.deepEqual(httpErrorView(500, "junk"), { text: "服务错误 500", detail: null });
});

test("downgradeLines: 已知按表出文案 (zh/en), 未知 reason / capability 原值照显", () => {
  const list = [{ capability: "web_tools", reason: "no_tool_calling" },
                { capability: "web_tools", reason: "free_tier_no_web" },
                { capability: "vision", reason: "no_vision" },
                { capability: "dossier_auto", reason: "context_too_small" },
                { capability: "web_tools", reason: "weird_reason" },
                { capability: "teleport", reason: "nope" }];
  const zh = downgradeLines(list, "zh");
  assert.equal(zh[0], "⚠ 本次未联网：所选模型不支持工具调用");
  assert.ok(zh[1].includes("免费提问不联网"));
  assert.equal(zh[2], "⚠ 未附 PDF 画面：所选模型不支持图像输入");
  assert.equal(zh[3], "⚠ 未自动载入研读包：所选模型的上下文长度不足");
  assert.equal(zh[4], "⚠ 本次未联网：weird_reason");
  assert.equal(zh[5], "⚠ teleport：nope");
  const en = downgradeLines(list, "en");
  assert.equal(en[0], "⚠ Web search off: the selected model does not support tool calling");
  assert.equal(en[2], "⚠ PDF page images not attached: the selected model does not accept images");
});

test("downgradeLines: 畸形输入 ⇒ [], 绝不抛", () => {
  for (const bad of [null, undefined, "x", 3, {}, [null, "s", 4, { reason: "r" }]]) {
    assert.deepEqual(downgradeLines(bad), []);
  }
});

// 最小 DOM: 只要 renderDowngrades 用到的那几样
class El {
  constructor(tag) { this.tagName = tag; this.children = []; this.parentNode = null; this.className = ""; this.textContent = ""; }
  appendChild(c) { c.parentNode = this; this.children.push(c); return c; }
  insertAdjacentElement(_pos, c) { const p = this.parentNode; c.parentNode = p; p.children.splice(p.children.indexOf(this) + 1, 0, c); return c; }
  remove() { const p = this.parentNode; if (p) p.children.splice(p.children.indexOf(this), 1); this.parentNode = null; }
  querySelector(sel) {
    const want = sel.replace(":scope >", "").trim().split(".").filter(Boolean);
    return this.children.find((c) => want.every((w) => c.className.split(" ").includes(w))) || null;
  }
}
globalThis.document = { createElement: (t) => new El(t) };

test("renderDowngrades: 没降级不建任何元素; 有降级挂在 .turn-meta 之后; 重画覆盖不叠加", () => {
  const turn = new El("article");
  const bubble = turn.appendChild(new El("div")); bubble.className = "bubble";
  const meta = turn.appendChild(new El("div")); meta.className = "turn-meta";
  turn.appendChild(new El("div")).className = "turn-tools";
  renderDowngrades(turn, null);
  renderDowngrades(turn, []);
  assert.equal(turn.children.length, 3);
  renderDowngrades(turn, [{ capability: "web_tools", reason: "no_tool_calling" }]);
  assert.equal(turn.children.length, 4);
  assert.equal(turn.children[2].className, "turn-note downgrade");
  assert.ok(turn.children[2].textContent.includes("本次未联网"));
  renderDowngrades(turn, [{ capability: "vision", reason: "no_vision" }]);
  assert.equal(turn.children.filter((c) => c.className === "turn-note downgrade").length, 1);
  assert.ok(turn.children[2].textContent.includes("PDF"));
});

test("quotaText: 缺失 = 不显示; 免费题显示剩余/总数/重置; BYOK 显示不占额度", () => {
  assert.equal(quotaText(undefined), null);
  assert.equal(quotaText({ free_remaining: "3" }), null);
  const q = { free_remaining: 3, free_per_day: 10, reset_at: RESET, byok: false };
  assert.equal(quotaText(q, false, "zh"), `今日免费剩余 3/10 次 · ${hhmm(RESET)} 重置`);
  assert.equal(quotaText(q, false, "en"), `Free questions left today: 3/10 · resets at ${hhmm(RESET)}`);
  assert.equal(quotaText({ ...q, reset_at: undefined }, false, "zh"), "今日免费剩余 3/10 次");
  assert.ok(quotaText(q, true, "zh").includes("不占用免费额度"));
  assert.ok(quotaText({ ...q, byok: true }, false, "zh").includes("不占用免费额度"));
});

// ── 3.4c 独立审查 (页面承诺核对) 指出的两处: 同一个 code 在两种情形下说的话不能一样 ──
test("site_cap_reached: 免费访客与自带 key 的访客看到的是两句话 (后者不再被劝「填自己的 key」)", () => {
  const d = { code: "site_cap_reached", reset_at: RESET };
  for (const lang of ["zh", "en"]) {
    const free = refusalText(d, lang, null, { byok: false });
    const own = refusalText(d, lang, null, { byok: true });
    assert.notEqual(free, own, lang);
    assert.equal(refusalText(d, lang), free, "不给 ctx = 按免费访客 (与 3.4c 之前相同)");
    assert.ok(own.includes(hhmm(RESET)), own);
  }
  assert.ok(refusalText(d, "zh", null, { byok: false }).includes("填写自己的 API key 仍可使用"));
  const zh = refusalText(d, "zh", null, { byok: true });
  assert.ok(zh.includes("自带 key") && !/填[入写]自己的 API key/.test(zh) && !zh.includes("免费"), zh);
  const en = refusalText(d, "en", null, { byok: true });
  assert.ok(en.includes("own-key") && !/still works|free budget/.test(en), en);
});

test("rate_limited: 等几十秒的说秒数; 等到下次重置的 (按天的上限) 说几点, 不说「太频繁」", () => {
  const at = (s) => { const t = new Date(Date.now() + s * 1000); return `${String(t.getHours()).padStart(2, "0")}:${String(t.getMinutes()).padStart(2, "0")}`; };
  assert.equal(DAILY_LIMIT_MIN_S, 120);
  // 边界两侧各钉一次
  assert.equal(refusalText({ code: "rate_limited", retry_after_s: 120 }, "zh"), "请求过于频繁，请 120 秒后再试。");
  const day = refusalText({ code: "rate_limited", retry_after_s: 121 }, "zh");
  assert.ok(!/太频繁|过于频繁/.test(day) && !day.includes("121") && day.includes("今日上限"), day);
  // 43210 秒 ≈ 12 小时: 3.4c 之前显示「请 43210 秒后再试」
  const far = 43210, want = at(far);
  const zh = refusalText({ code: "rate_limited", retry_after_s: far }, "zh");
  assert.ok(zh.includes(want) && !zh.includes(String(far)), zh);
  const en = refusalText({ code: "rate_limited", retry_after_s: far }, "en");
  assert.ok(en.includes(want) && en.startsWith("Today's limit has been reached") && !en.includes(String(far)), en);
  // Retry-After 头兜底的那条路也一样
  assert.ok(refusalText({ code: "rate_limited" }, "zh", String(far)).includes("今日上限"));
  assert.equal(refusalText({ code: "rate_limited" }, "en", "7"), "Too many requests. Please try again in 7 seconds.");
});

test("拒绝文案里的服务商: 知道显示名就用显示名, 不知道才用服务端给的 id", () => {
  const d = { code: "byok_provider_error", provider: "qwen", upstream_status: 500 };
  assert.ok(refusalText(d, "zh", null, { byok: true, providerLabel: "通义千问 (阿里云百炼)" }).startsWith("通义千问 (阿里云百炼) 返回错误"));
  assert.ok(refusalText(d, "zh").startsWith("qwen 返回错误"));
  assert.ok(refusalText({ code: "byok_key_invalid", provider: "qwen" }, "en", null, { providerLabel: "Qwen" }).includes("(Qwen)"));
});

test("额度徽标 (自带 key): 中英都说了「不占免费额度」", () => {
  const q = { free_remaining: 3, free_per_day: 10, reset_at: RESET, byok: true };
  assert.equal(quotaText(q, true, "zh"), "正在使用自己的 API key · 不占用免费额度");
  assert.equal(quotaText(q, true, "en"), "Using your own API key · free quota not used");
});

// ── 2026-12 第二轮: 日文表 ──
// 三张按 code 取的表各有中英日三份; 日文少一个 code 就会静默退回服务端的 message (通常是中文)。
import { REFUSAL, CAPABILITY, REASON } from "../js/notices.js";
test("notices 的三张表: 日文与中文 / 英文的 code 完全一致; 日文格里有假名, 没有绝对化用语", () => {
  const KANA_RE = /[぀-ヿ]/;
  const sample = { reset: "09:00", retry: "30", retryAt: "09:00", provider: "Anthropic", upstream: "500",
                   allowed: "a, b", feature: "x", limit: "100" };
  let n = 0;
  for (const [name, table] of [["REFUSAL", REFUSAL], ["CAPABILITY", CAPABILITY], ["REASON", REASON]]) {
    assert.deepEqual(Object.keys(table).sort(), ["en", "ja", "zh"], name);
    const zh = Object.keys(table.zh).sort();
    assert.ok(zh.length >= 3, `${name} 只有 ${zh.length} 个 code`);
    assert.deepEqual(Object.keys(table.ja).sort(), zh, `${name}: 日文的 code 与中文不一致`);
    assert.deepEqual(Object.keys(table.en).sort(), zh, `${name}: 英文的 code 与中文不一致`);
    for (const code of zh) {
      const v = table.ja[code];
      for (const s of typeof v === "function" ? [v(sample), v({})] : [v]) {
        n++;
        assert.ok(KANA_RE.test(s), `${name}.${code}: 日文里没有假名 —— 没译? ${s}`);
        assert.ok(!/絶対|決して|必ず|保証|一切|完全/.test(s), `${name}.${code}: ${s}`);
        // 日文词后面直接跟助词, 不留空格 (拉丁字母的专名后面留一个空格是全表的写法, 不算)
        assert.ok(!/[぀-ヿ一-鿿] (が|を|に|は)/.test(s), `${name}.${code}: 助词前多了空格: ${s}`);
      }
    }
  }
  assert.ok(n >= 35, `只查了 ${n} 条`);   // 16 条拒绝 × 2 种参数 + 3 + 4 = 39
  assert.equal(refusalText({ code: "byok_provider_error" }, "ja"), "プロバイダがエラーを返しました。しばらくしてからもう一度お試しください。");
  assert.ok(quotaText({ free_remaining: 2, free_per_day: 10, reset_at: null }, false, "ja").startsWith("本日の無料残り 2/10 問"));
  assert.equal(downgradeLines([{ capability: "web_tools", reason: "free_tier_no_web" }], "ja")[0],
    "⚠ 今回は Web 検索なし：無料の質問では Web を検索しません。自分の API キーを入力すると使えます");
});
