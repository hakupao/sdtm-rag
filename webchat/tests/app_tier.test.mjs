// app.js 接线闸: 在 node 里真的跑 webchat 入口 (app.js + js/*.js), 驱动设置面板 → 发送 → 拒绝,
// 断言**实际发出去的** fetch 头与请求体、额度徽章、降级行、联网勾选框。纯函数各有单测
// (byok / notices / stream), 这里钉的是"它们被接上了" —— 接线断了纯函数照样全绿。
// 加载方式同 tests/fixtures/flag_attribution_probe.mjs: 每个场景一份磁盘副本 + 一次 import
// (store.js 在求值时读 localStorage, ESM 注册表按 URL 缓存)。
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, copyFileSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, resolve, join } from "node:path";

const WEBCHAT = process.env.PROBE_WEBCHAT_DIR || resolve(dirname(fileURLToPath(import.meta.url)), "..");
const KEY_LS = "sdtm_byok_key_v1";
const SEL_LS = "sdtm_byok_sel_v1";
// 假 key 运行时拼出来: 源码里不留完整的密钥形状, 免得公开仓库的密钥扫描器报警 (拼出来的串与原来写死的逐字相同)。
const FAKE_KEY = "sk-" + "abc123";

class El {
  constructor(tag) {
    this.tagName = tag; this.children = []; this.parentNode = null; this._text = ""; this._html = "";
    this._classes = new Set(); this.dataset = {}; this.style = {}; this.hidden = false; this.disabled = false;
    this.checked = false; this._value = ""; this._listeners = {}; this.scrollTop = 0; this.scrollHeight = 0;
    this.clientHeight = 0; this.title = "";
    const self = this;
    this.classList = {
      add: (c) => self._classes.add(c), remove: (c) => self._classes.delete(c), contains: (c) => self._classes.has(c),
      toggle: (c, f) => { const on = f === undefined ? !self._classes.has(c) : !!f; if (on) self._classes.add(c); else self._classes.delete(c); return on; },
    };
  }
  get options() { return this.children.filter((c) => c.tagName === "option"); }
  get value() {
    if (this.tagName !== "select") return this._value;
    const o = this.options; if (!o.length) return "";
    return o.some((x) => x._value === this._value) ? this._value : o[0]._value;
  }
  set value(v) { this._value = String(v); }
  get selectedOptions() { return this.options.filter((o) => o._value === this.value); }
  get className() { return [...this._classes].join(" "); }
  set className(v) { this._classes = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get innerHTML() { return this._html; }
  set innerHTML(v) { this._html = v; this.children = []; }
  get textContent() { return this._text || this.children.map((c) => c.textContent).join(""); }
  set textContent(v) { this._text = String(v); this.children = []; }
  get childElementCount() { return this.children.length; }
  appendChild(c) { c.parentNode = this; this.children.push(c); return c; }
  append(...cs) { cs.forEach((c) => this.appendChild(c)); }
  prepend(c) { c.parentNode = this; this.children.unshift(c); return c; }
  insertAdjacentElement(_p, c) { const p = this.parentNode; c.parentNode = p; p.children.splice(p.children.indexOf(this) + 1, 0, c); return c; }
  remove() { const p = this.parentNode; if (p) { const i = p.children.indexOf(this); if (i >= 0) p.children.splice(i, 1); } this.parentNode = null; }
  addEventListener(t, fn) { (this._listeners[t] ||= []).push(fn); }
  fire(t) { (this._listeners[t] || []).forEach((fn) => fn({ target: this, stopPropagation() {}, preventDefault() {} })); }
  focus() {} select() {}
  setAttribute(k, v) { (this._attrs ||= {})[k] = String(v); }
  getAttribute(k) { return this._attrs && k in this._attrs ? this._attrs[k] : null; }
  querySelectorAll(sel) {
    const scoped = sel.startsWith(":scope >");
    const s = (scoped ? sel.slice(":scope >".length) : sel).trim();
    if (!s.startsWith(".")) return [];
    const want = s.slice(1).split(".");
    const hit = (c) => want.every((w) => c._classes.has(w));
    const out = [];
    if (scoped) { this.children.forEach((c) => { if (hit(c)) out.push(c); }); return out; }
    const walk = (n) => n.children.forEach((c) => { if (hit(c)) out.push(c); walk(c); });
    walk(this); return out;
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}

const flush = () => new Promise((r) => setTimeout(r, 0));
const SELECTS = new Set(["model-select", "byok-provider", "byok-model", "scope-dossier"]);

function fakeStream(frames) {
  const enc = new TextEncoder(); let i = 0;
  return { ok: true, body: { getReader: () => ({ read: async () => (i < frames.length
    ? { value: enc.encode(frames[i++]), done: false } : { value: undefined, done: true }) }) } };
}

// info: /api/info 应答; stored: 预置 localStorage; askResp: (opts) => 响应
async function boot({ info, stored = {}, askResp }) {
  const byId = new Map(); const root = new El("body"); const calls = [];
  const document = {
    getElementById(id) {
      if (!byId.has(id)) {
        const el = new El(SELECTS.has(id) ? "select" : (id === "byok-key" ? "input" : "div"));
        // index.html 里这几个默认 hidden; 不预置的话 "没被打开" 与 "没被关上" 分不出来
        if (["byok-section", "quota-badge", "web-opt", "model-warning"].includes(id)) el.hidden = true;
        byId.set(id, el); root.appendChild(el);
      }
      return byId.get(id);
    },
    createElement: (t) => new El(t), querySelectorAll: (s) => root.querySelectorAll(s), addEventListener() {},
  };
  const mem = new Map(Object.entries(stored));
  Object.assign(globalThis, {
    document,
    localStorage: { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) },
    DOMPurify: { sanitize: (s) => s }, marked: { parse: (s) => s || "" }, hljs: { highlightElement() {} },
    requestAnimationFrame: (fn) => setTimeout(fn, 0), cancelAnimationFrame: (id) => clearTimeout(id),
    async fetch(url, opts) {
      if (String(url).includes("/api/info")) { await flush(); return { ok: true, json: async () => info }; }
      if (String(url).includes("/api/ask_stream")) { calls.push(opts); return askResp(opts); }
      return { ok: true };
    },
  });
  const dir = mkdtempSync(join(tmpdir(), "webchat-tier-"));
  mkdirSync(join(dir, "js"));
  copyFileSync(join(WEBCHAT, "app.js"), join(dir, "app.js"));
  for (const f of readdirSync(join(WEBCHAT, "js"))) copyFileSync(join(WEBCHAT, "js", f), join(dir, "js", f));
  await import(pathToFileURL(join(dir, "app.js")).href);
  await flush(); await flush(); await flush();
  const $ = (id) => document.getElementById(id);
  const send = async (q) => {
    $("input").value = q;
    $("composer").onsubmit({ preventDefault() {} });
    for (let i = 0; i < 8; i++) await flush();
  };
  return { $, mem, calls, send, root, cleanup: () => rmSync(dir, { recursive: true, force: true }) };
}

const PUBLIC_INFO = {
  default_model: "deepseek/deepseek-v4-pro", federation: false, tier: "public", web_search: true,
  selectable_models: [{ id: "free-ds", label: "DeepSeek v4 Pro (free)", verified: false }],
  quota: { free_remaining: 3, free_per_day: 10, reset_at: "2026-11-27T00:00:00Z", byok: false },
  providers: [
    { id: "deepseek", label: "DeepSeek", byok: true, base_fixed: true,
      models: [{ id: "deepseek-v4-pro", label: "DeepSeek v4 Pro", capabilities: { tools: true } }] },
    { id: "anthropic", label: "Anthropic", byok: true, base_fixed: true,
      models: [{ id: "claude-sonnet-5-5", label: "Claude Sonnet 5.5", capabilities: { tools: true } }] },
  ],
};
const DONE_OK = 'event: done\ndata: {"model_id":"deepseek-v4-pro","quota":{"free_remaining":2,"free_per_day":10,"reset_at":"2026-11-27T00:00:00Z","byok":false}}\n\n';

test("公开档: 面板 / 额度 / 联网置灰 → 填 key → 请求带头 + provider → 清除 key → 请求回到服务器 key", async () => {
  const app = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([
    'event: sources\ndata: {"sources":[],"downgrades":[{"capability":"web_tools","reason":"no_tool_calling"}]}\n\n',
    'event: token\ndata: {"text":"答"}\n\n', DONE_OK]) });
  const { $ } = app;
  try {
    assert.equal($("byok-section").hidden, false, "有 providers 时 BYOK 面板要出来");
    assert.deepEqual($("byok-provider").options.map((o) => o.value), ["deepseek", "anthropic"]);
    assert.equal($("quota-badge").hidden, false);
    assert.ok($("quota-badge").textContent.startsWith("今日免费剩余 3/10 次"), $("quota-badge").textContent);
    assert.equal($("web-opt").hidden, false, "web_search=true ⇒ 联网勾选框可见 (即使 federation=false)");
    assert.equal($("scope-web").disabled, true, "公开档免费题: 联网置灰");

    // 填 key
    $("byok-provider").value = "deepseek"; $("byok-provider").fire("change");
    $("byok-key").value = "sk-SECRET-1"; $("byok-key").fire("input");
    assert.deepEqual(JSON.parse(app.mem.get(KEY_LS)), { provider: "deepseek", key: "sk-SECRET-1" });
    assert.equal($("scope-web").disabled, false, "BYOK ⇒ 联网可用");
    assert.ok($("quota-badge").textContent.includes("不占用免费额度"));
    assert.ok($("topbar-model").textContent.includes("DeepSeek"));
    assert.equal($("model-select").disabled, true);

    await app.send("问题一");
    assert.equal(app.calls.length, 1);
    const h = app.calls[0].headers, body = JSON.parse(app.calls[0].body);
    assert.equal(h["X-LLM-Api-Key"], "sk-SECRET-1");
    assert.equal(body.provider, "deepseek");
    assert.equal(body.model, "deepseek-v4-pro");
    assert.ok(!app.calls[0].body.includes("sk-SECRET"), "key 进了请求体");
    // key 不进会话存档 / 偏好 / 选择
    for (const [k, v] of app.mem) if (k !== KEY_LS) assert.ok(!v.includes("sk-SECRET"), `key 漏进了 ${k}`);
    // 降级行画出来且落盘
    const note = app.$("messages").querySelector(".turn-note.downgrade");
    assert.ok(note && note.textContent.includes("本次未联网"), "降级行没画");
    const saved = JSON.parse(app.mem.get("sdtm_chat_v1")).conversations[0].messages[1];
    assert.equal(saved.downgrades[0].reason, "no_tool_calling");

    // 换家: 旧 key 不显示也不发
    $("byok-provider").value = "anthropic"; $("byok-provider").fire("change");
    assert.equal($("byok-key").value, "");
    // 清除 key
    $("byok-provider").value = "deepseek"; $("byok-provider").fire("change");
    assert.equal($("byok-key").value, "sk-SECRET-1");
    $("byok-clear").fire("click");
    assert.equal(app.mem.has(KEY_LS), false, "清除 key 后 localStorage 还留着");
    assert.equal($("byok-key").value, "");
    assert.equal($("scope-web").disabled, true);
    $("scope-web").checked = true;   // 置灰的框哪怕残留勾选, 请求里也不能是 web=true
    await app.send("问题二");
    assert.equal(app.calls.length, 2);
    assert.ok(!("X-LLM-Api-Key" in app.calls[1].headers), "清除后仍发 key 头");
    assert.ok(!("provider" in JSON.parse(app.calls[1].body)));
    assert.equal(JSON.parse(app.calls[1].body).web, false);
    // L3: 公开档服务端默认是内部组 "default" ⇒ 422; 非 BYOK 也必须发公开模型 id
    assert.equal(JSON.parse(app.calls[1].body).model, "free-ds");
    // done.quota 更新徽章
    assert.ok($("quota-badge").textContent.startsWith("今日免费剩余 2/10 次"), $("quota-badge").textContent);
  } finally { app.cleanup(); }
});

test("429 free_quota_exhausted: 气泡出拒绝文案, 额度徽章归零", async () => {
  const app = await boot({ info: PUBLIC_INFO, askResp: () => ({ ok: false, status: 429,
    headers: { get: (k) => (k === "Retry-After" ? "3600" : null) },
    json: async () => ({ detail: { code: "free_quota_exhausted", message: "x", remaining: 0, reset_at: "2026-11-27T00:00:00Z" } }) }) });
  try {
    await app.send("第 11 题");
    const err = app.$("messages").querySelector(".err");
    assert.ok(err && err.textContent.includes("今日免费额度已用完"), err && err.textContent);
    assert.ok(app.$("quota-badge").textContent.startsWith("今日免费剩余 0/10 次"), app.$("quota-badge").textContent);
    // 额度类拒绝: 不给"重试" (照样被拒), 给"去设置填 key", 点了打开设置面板
    const btns = app.$("messages").querySelectorAll(".retry");
    assert.equal(btns.filter((b) => !b.classList.contains("open-settings")).length, 0, "额度拒绝不该有重试");
    const open = app.$("messages").querySelector(".open-settings");
    assert.ok(open, "缺「去设置」按钮");
    app.$("settings-panel").hidden = true;
    open.onclick({ stopPropagation() {} });
    assert.equal(app.$("settings-panel").hidden, false);
  } finally { app.cleanup(); }
});

test("私有档 / 旧服务端 (/api/info 无新键): 无面板无额度, 联网随 federation, 存着的旧 key 也不发", async () => {
  const app = await boot({
    info: { default_model: "anthropic/claude-opus-5", federation: true,
            selectable_models: [{ id: "opus-5", label: "Claude Opus 5", verified: true }] },
    stored: { [KEY_LS]: JSON.stringify({ provider: "deepseek", key: "sk-STALE" }),
              [SEL_LS]: JSON.stringify({ provider: "deepseek", model: "deepseek-v4-pro" }) },
    askResp: () => fakeStream(['event: done\ndata: {"model_id":"opus-5"}\n\n']) });
  try {
    assert.equal(app.$("byok-section").hidden, true);
    assert.equal(app.$("quota-badge").hidden, true);
    assert.equal(app.$("web-opt").hidden, false, "federation=true 且无 web_search 键 ⇒ 同改前: 可见");
    assert.equal(app.$("scope-web").disabled, false);
    assert.equal(app.$("model-select").disabled, false);
    await app.send("q");
    assert.deepEqual(app.calls[0].headers, { "Content-Type": "application/json" });
    const body = JSON.parse(app.calls[0].body);
    assert.ok(!("provider" in body));
    assert.equal(body.model, "opus-5");
    const saved = JSON.parse(app.mem.get("sdtm_chat_v1")).conversations[0].messages[1];
    assert.ok(!("downgrades" in saved), "没降级时存档形状要与改前一致");
    assert.equal(app.$("messages").querySelector(".turn-note.downgrade"), null);
  } finally { app.cleanup(); }
});

test("federation=false 且无 web_search 键 ⇒ 联网勾选框与改前一样隐藏", async () => {
  const app = await boot({ info: { default_model: "x/y", federation: false, selectable_models: [] },
                           askResp: () => fakeStream([]) });
  try { assert.equal(app.$("web-opt").hidden, true); } finally { app.cleanup(); }
});

test("federation=true 但 web_search=false ⇒ 联网勾选框隐藏 (新规则: 有 web_search 键时只看它)", async () => {
  const app = await boot({ info: { default_model: "x/y", federation: true, web_search: false, selectable_models: [] },
                           askResp: () => fakeStream([]) });
  try { assert.equal(app.$("web-opt").hidden, true); } finally { app.cleanup(); }
});

test("XSS: 降级 reason 与未知拒绝 code 里的 HTML 按字面显示, 不生成子元素", async () => {
  const XSS = "<img src=x onerror=alert(1)>";
  const a = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([
    `event: sources\ndata: ${JSON.stringify({ sources: [], downgrades: [{ capability: "web_tools", reason: XSS }] })}\n\n`,
    DONE_OK]) });
  try {
    await a.send("q");
    const note = a.$("messages").querySelector(".turn-note.downgrade");
    assert.ok(note.textContent.includes(XSS), note.textContent);
    assert.equal(note.children.length, 0);
    assert.equal(note.innerHTML, "");
  } finally { a.cleanup(); }
  const b = await boot({ info: PUBLIC_INFO, askResp: () => ({ ok: false, status: 403, headers: { get: () => null },
    json: async () => ({ detail: { code: XSS, message: XSS } }) }) });   // 未知 code 会原样带进兜底句
  try {
    await b.send("q");
    const err = b.$("messages").querySelector(".err");
    assert.ok(err.textContent.includes(XSS), err.textContent);
    assert.equal(err.children.length, 0);
    assert.equal(err.innerHTML, "");
    // 非额度类拒绝照常给重试
    assert.ok(b.$("messages").querySelector(".retry"));
  } finally { b.cleanup(); }
});

test("非法 key (含空格 / 全角) ⇒ 不保存, 出提示, 请求不带 key 头", async () => {
  const app = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    app.$("byok-provider").value = "deepseek"; app.$("byok-provider").fire("change");
    app.$("byok-key").value = "sk-有 空格"; app.$("byok-key").fire("input");
    assert.equal(app.mem.has(KEY_LS), false);
    assert.ok(app.$("byok-status").textContent.includes("未保存"), app.$("byok-status").textContent);
    await app.send("q");
    assert.ok(!("X-LLM-Api-Key" in app.calls[0].headers));
  } finally { app.cleanup(); }
});

// ── 3.4c: 公开档空状态说明 / 「未验证」提示的显示条件 / 语言切换 / 额度用完提示 / 关于 ──
const LANG_LS = "sdtm_ui_lang";
const PRIVATE_INFO = { default_model: "anthropic/claude-opus-5", federation: false,
  selectable_models: [{ id: "opus-5", label: "Claude Opus 5", verified: true },
                      { id: "sonnet-5-5", label: "Claude Sonnet 5.5", verified: false }] };
const texts = (root, cls) => root.querySelectorAll(cls).map((e) => e.textContent);

test("空状态: 公开档多四段说明 (额度数字取自 /api/info, 不是写死的); 私有档一段都没有", async () => {
  // 7 题 / 天: 故意不用默认的 10 —— 文案里写死 10 的实现在这组数据上会露馅 (规则 6-D)
  const pub = await boot({ info: { ...PUBLIC_INFO, quota: { ...PUBLIC_INFO.quota, free_per_day: 7 } },
                           askResp: () => fakeStream([DONE_OK]) });
  try {
    const notes = pub.root.querySelectorAll(".note");
    assert.deepEqual(notes.map((n) => n.dataset.note), ["ask", "scope", "quota", "byok"]);
    const quota = notes[2].textContent;
    assert.ok(quota.includes("免费提问 7 次"), quota);
    assert.ok(!quota.includes("10 次"), quota);
    assert.ok(/每天 \d\d:\d\d 重置/.test(quota), quota);
    assert.ok(notes[1].textContent.includes("不含任何真实临床研究的数据"), notes[1].textContent);
    assert.equal(pub.root.querySelectorAll(".notes-more").length, 1);
    assert.equal(pub.root.querySelectorAll(".example").length, 3, "公开档没有研究那道示例题");
  } finally { pub.cleanup(); }
  const priv = await boot({ info: { ...PRIVATE_INFO, federation: true }, askResp: () => fakeStream([DONE_OK]) });
  try {
    assert.equal(priv.root.querySelectorAll(".note").length, 0);
    assert.equal(priv.root.querySelectorAll(".notes-more").length, 0);
    assert.equal(priv.root.querySelectorAll(".example").length, 4);
    assert.equal(priv.root.querySelectorAll(".empty")[0].children.length, 3, "私有档空状态 = 标题 + 一句说明 + 示例题, 与 3.4c 之前相同");
  } finally { priv.cleanup(); }
});

test("「未验证」提示的显示条件没有变: 所选模型 verified 不为 true 或在用自己的 key 时显示, 否则隐藏 (两个方向)", async () => {
  const priv = await boot({ info: PRIVATE_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    const sel = priv.$("model-select"), warn = priv.$("model-warning");
    assert.equal(sel.value, "opus-5");
    assert.equal(warn.hidden, true, "验过的模型: 不显示");
    sel.value = "sonnet-5-5"; sel.fire("change");
    assert.equal(warn.hidden, false, "没验过的模型: 显示");
    assert.equal(warn.textContent, "⚠ 该模型尚未通过本站的抽检，请对照回答下方的「来源」核实。");
    sel.value = "opus-5"; sel.fire("change");
    assert.equal(warn.hidden, true, "换回验过的: 收起");
    assert.deepEqual(sel.options.map((o) => o.textContent), ["Claude Opus 5", "Claude Sonnet 5.5 ⚠未验证"]);
  } finally { priv.cleanup(); }
  // 公开档, 本站模型是验过的: 不用自己的 key ⇒ 隐藏; 用自己的 key ⇒ 显示 (自带 key 的模型没有在本站验过)
  const info = { ...PUBLIC_INFO, selectable_models: [{ id: "free-ds", label: "DeepSeek v4 Pro (free)", verified: true }] };
  const pub = await boot({ info, askResp: () => fakeStream([DONE_OK]) });
  try {
    const warn = pub.$("model-warning");
    assert.equal(warn.hidden, true);
    pub.$("byok-provider").value = "deepseek"; pub.$("byok-provider").fire("change");
    assert.equal(warn.hidden, true, "选了服务商但没填 key: 还是本站模型");
    pub.$("byok-key").value = FAKE_KEY; pub.$("byok-key").fire("input");
    assert.equal(warn.hidden, false);
    // 用自己的 key 时是另一句: 不对「这个模型」下结论 (自带 key 可选的模型里有本站验过的)
    assert.equal(warn.textContent, "⚠ 使用自己的 key 时可选的模型，本站未逐一抽检，请对照回答下方的「来源」核实。");
    pub.$("byok-clear").fire("click");
    assert.equal(warn.hidden, true);
  } finally { pub.cleanup(); }
  // 公开档, 本站模型没验过 (线上现状): 2026-12 换皮起输入框下不常驻 (proposal §2.3, 协调方受托代裁) ——
  // 「未验证」由下拉选项文字和每条回答的模型徽标承担; 用自己的 key 时那一句照旧显示。
  const live = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    const warn = live.$("model-warning");
    assert.equal(warn.hidden, true, "公开档本站模型: 输入框下不常驻");
    assert.deepEqual(live.$("model-select").options.map((o) => o.textContent), ["DeepSeek v4 Pro (free) ⚠未验证"]);
    live.$("byok-provider").value = "deepseek"; live.$("byok-provider").fire("change");
    live.$("byok-key").value = FAKE_KEY; live.$("byok-key").fire("input");
    assert.ok(warn.textContent.startsWith("⚠ 使用自己的 key 时可选的模型"), warn.textContent);
    live.$("lang-opt-en").fire("click");                    // 换语言: 仍是自带 key 那一句的英文, 不被静态文案盖回去
    assert.ok(warn.textContent.startsWith("⚠ The models available with your own key"), warn.textContent);
    live.$("lang-opt-ja").fire("click");
    assert.ok(warn.textContent.startsWith("⚠ 自分のキーで選べるモデル"), warn.textContent);
    live.$("lang-opt-zh").fire("click");
    assert.equal(warn.hidden, false, "用自己的 key: 显示");
    live.$("byok-clear").fire("click");
    assert.equal(warn.hidden, true, "清掉 key 回到本站模型: 收起");
  } finally { live.cleanup(); }
});

test("语言菜单: 选英文 / 日文并记住, 选「跟随系统」忘掉; 存过的选择从第一帧起生效; 生成中不许换", async () => {
  const app = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    const { $, root, mem } = app;
    const h1 = () => root.querySelectorAll(".empty")[0].children.find((c) => c.tagName === "h1").textContent;
    assert.equal(mem.has(LANG_LS), false, "没点过切换 ⇒ 不写选择");
    assert.equal(h1(), "SDTM Pedia 问答");
    assert.equal($("lang-opt-auto").getAttribute("aria-pressed"), "true");
    assert.equal($("lang-name").textContent, "中文");
    $("lang-opt-en").fire("click");
    assert.equal(mem.get(LANG_LS), "en");
    assert.equal($("lang-opt-en").getAttribute("aria-pressed"), "true");
    assert.equal($("lang-opt-auto").getAttribute("aria-pressed"), "false");
    assert.equal($("lang-name").textContent, "English");
    assert.equal($("lang-btn").getAttribute("aria-label"), "Language: English");
    assert.equal(root.querySelectorAll(".empty")[0].children.find((c) => c.tagName === "h1").textContent, "SDTM Pedia Q&A");
    assert.ok($("quota-badge").textContent.startsWith("Free questions left today: 3/10"), $("quota-badge").textContent);
    assert.equal($("send").title, "Send (Enter)");
    assert.equal($("model-select").options[0].textContent, "DeepSeek v4 Pro (free) ⚠ unverified");
    // 说明里写的是每天的总数 (10), 不是剩余数 (3)。不查「不含 3」: 重置时刻按本机时区显示, 里面可以有任何数字。
    assert.ok(/ask 10 free questions per day/.test(texts(root, ".note")[2]) && !/ask 3 free/.test(texts(root, ".note")[2]), texts(root, ".note")[2]);
    assert.ok($("byok-hint").textContent.startsWith("The key is stored in this device's browser"), $("byok-hint").textContent);
    $("lang-opt-ja").fire("click");
    assert.equal(mem.get(LANG_LS), "ja");
    assert.equal(h1(), "SDTM Pedia Q&A");
    assert.ok($("quota-badge").textContent.startsWith("本日の無料残り 3/10 問"), $("quota-badge").textContent);
    assert.equal($("send").title, "送信（Enter）");
    assert.ok(/1 日 10 問まで無料/.test(texts(root, ".note")[2]), texts(root, ".note")[2]);
    assert.ok($("byok-hint").textContent.startsWith("キーはこの端末のブラウザに保存されます"), $("byok-hint").textContent);
    $("lang-opt-zh").fire("click");
    assert.equal(mem.get(LANG_LS), "zh");
    assert.ok($("quota-badge").textContent.startsWith("今日免费剩余 3/10 次"));
    assert.equal($("send").title, "发送（Enter）");
    $("lang-opt-auto").fire("click");                       // 跟随系统: 删掉记录 (node 里拿不到浏览器语言 ⇒ 中文)
    assert.equal(mem.has(LANG_LS), false);
    assert.equal($("lang-opt-auto").getAttribute("aria-pressed"), "true");
  } finally { app.cleanup(); }
  const saved = await boot({ info: PUBLIC_INFO, stored: { [LANG_LS]: "en" }, askResp: () => new Promise(() => {}) });
  try {
    assert.equal(saved.root.querySelectorAll(".empty")[0].children.find((c) => c.tagName === "h1").textContent, "SDTM Pedia Q&A");
    await saved.send("q");                       // 流永远不回来 ⇒ 一直在生成中
    assert.equal(saved.$("lang-btn").disabled, true);
    saved.$("lang-opt-zh").fire("click");
    assert.equal(saved.mem.get(LANG_LS), "en", "生成中点切换: 不换");
    assert.equal(saved.$("send").title, "Stop generating");
  } finally { saved.cleanup(); }
});

test("额度用完提示: 公开档、剩余 0、没在用自己的 key 时常驻一行; 其余情形都不显示 (两个方向)", async () => {
  const zero = { ...PUBLIC_INFO, quota: { ...PUBLIC_INFO.quota, free_remaining: 0 } };
  const out = await boot({ info: zero, askResp: () => fakeStream([DONE_OK]) });
  try {
    const note = out.$("quota-note");
    assert.equal(note.hidden, false);
    assert.ok(note.textContent.startsWith("今日免费额度已用完"), note.textContent);
    assert.ok(out.$("quota-badge").classList.contains("exhausted"));
    // 填了自己的 key ⇒ 这行收起 (额度用完不妨碍用自己的 key 提问)
    out.$("byok-provider").value = "deepseek"; out.$("byok-provider").fire("change");
    out.$("byok-key").value = FAKE_KEY; out.$("byok-key").fire("input");
    assert.equal(note.hidden, true);
    assert.equal(out.$("quota-badge").classList.contains("exhausted"), false);
  } finally { out.cleanup(); }
  const some = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try { assert.equal(some.$("quota-note").hidden, true, "还有剩余: 不显示"); } finally { some.cleanup(); }
  const priv = await boot({ info: PRIVATE_INFO, askResp: () => fakeStream([DONE_OK]) });
  try { assert.equal(priv.$("quota-note").hidden, true, "私有档: 不显示"); } finally { priv.cleanup(); }
});

test("关于: 公开档七节 (含额度 / 自己的 key / 本站记录什么), 私有档四节; 链接回 sdtm-pedia; 数字与名字取自 /api/info", async () => {
  const secs = (app) => app.$("about-body").children.map((s) => s.dataset.sec);
  const hrefs = (app) => app.$("about-body").querySelectorAll(".ext").map((a) => a.href);
  const pub = await boot({ info: { ...PUBLIC_INFO, quota: { ...PUBLIC_INFO.quota, free_per_day: 7 } },
                           askResp: () => fakeStream([DONE_OK]) });
  try {
    pub.$("about").hidden = true;            // index.html 里它带 hidden 属性; 这里的假 DOM 没有读 HTML
    pub.$("about-btn").fire("click");
    assert.equal(pub.$("about").hidden, false);
    assert.deepEqual(secs(pub), ["what", "source", "official", "quota", "byok", "records", "author", "feedback"]);
    assert.ok(hrefs(pub).includes("https://sdtm.bojiangz.com") && hrefs(pub).includes("https://bojiang.org")
              && hrefs(pub).includes("https://github.com/hakupao"), hrefs(pub).join(" "));
    assert.ok(hrefs(pub).includes("https://github.com/hakupao/sdtm-pedia"), hrefs(pub).join(" "));
    assert.ok(hrefs(pub).includes("https://github.com/hakupao/sdtm-rag/issues"));
    const body = pub.$("about-body").children;
    assert.ok(body[3].textContent.includes("免费提问 7 次"), body[3].textContent);
    assert.ok(body[3].textContent.includes("DeepSeek v4 Pro (free)"), "免费题用的模型名取自 selectable_models");
    assert.ok(body[4].textContent.includes("DeepSeek、Anthropic"), "可选服务商取自 providers");
    assert.ok(body[5].textContent.includes("计数保留约 14 天"), body[5].textContent);
    assert.ok(body[3].textContent.includes("中途出错或被您停止的也计入"), body[3].textContent);
    assert.ok(body[5].textContent.includes("最多 100 个字符"));
    pub.$("about-close").fire("click");
    assert.equal(pub.$("about").hidden, true);
    // 额度徽标也是入口
    pub.$("quota-badge").fire("click");
    assert.equal(pub.$("about").hidden, false);
  } finally { pub.cleanup(); }
  const priv = await boot({ info: PRIVATE_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    priv.$("about-btn").fire("click");
    assert.deepEqual(secs(priv), ["what", "source", "official", "feedback"]);
    assert.ok(hrefs(priv).includes("https://github.com/hakupao/sdtm-pedia"));
    const all = priv.$("about-body").textContent;
    for (const s of ["免费", "Cloudflare", "公开演示站", "不含任何真实临床研究的数据"]) assert.ok(!all.includes(s), `私有档的关于里不该有「${s}」`);
  } finally { priv.cleanup(); }
});

// 独立审查 H2: 两档的 key 说明开头相同, 只断开头分不出「两档对调」(规则 6-D)。两个方向各钉绝对值。
test("key 的去向说明按档位选: 公开档说经 Cloudflare, 私有档 (开了自带 key) 不说; 关于里同理", async () => {
  const pub = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    const hint = pub.$("byok-hint").textContent;
    assert.ok(hint.includes("经 Cloudflare 发送到本站服务器"), hint);
    assert.ok(hint.includes("不占用免费额度"), "公开档的说明要讲额度");
    pub.$("about-btn").fire("click");
    const byok = pub.$("about-body").children.find((s) => s.dataset.sec === "byok").textContent;
    assert.ok(byok.includes("经 Cloudflare 再到达本站服务器") && byok.includes("不可更改"), byok);
  } finally { pub.cleanup(); }
  // 私有档实例开了自带 key: /api/info 有 providers, 没有 tier / quota
  const priv = await boot({ info: { ...PRIVATE_INFO, providers: PUBLIC_INFO.providers }, askResp: () => fakeStream([DONE_OK]) });
  try {
    assert.equal(priv.$("byok-section").hidden, false);
    const hint = priv.$("byok-hint").textContent;
    assert.ok(hint.startsWith("key 保存在您这台设备的浏览器中"), hint);
    assert.ok(!hint.includes("Cloudflare") && !hint.includes("免费额度"), hint);
    assert.ok(hint.includes("只在内存中使用") && hint.includes("不写入磁盘、不写入日志"), hint);
    priv.$("about-btn").fire("click");
    assert.deepEqual(priv.$("about-body").children.map((s) => s.dataset.sec), ["what", "source", "official", "byok", "feedback"]);
    const byok = priv.$("about-body").children[3].textContent;
    assert.ok(!byok.includes("Cloudflare") && !/不能改|不可更改/.test(byok) && !byok.includes("免费"), byok);
  } finally { priv.cleanup(); }
});

// 承诺核对指出: 全站预算用完的拒绝, 对已经在用自己的 key 的访客不能再给「去填 key」的按钮和文案。
test("site_cap_reached: 免费访客给「去填 key」; 已在用自己的 key 的访客不给, 文案也换一句", async () => {
  const refuse = () => ({ ok: false, status: 429, headers: { get: () => null },
    json: async () => ({ detail: { code: "site_cap_reached", message: "x", reset_at: "2026-11-27T00:00:00Z" } }) });
  const free = await boot({ info: PUBLIC_INFO, askResp: refuse });
  try {
    await free.send("q");
    assert.ok(free.$("messages").querySelector(".err").textContent.includes("填写自己的 API key 仍可使用"));
    assert.equal(free.root.querySelectorAll(".open-settings").length, 1);
    assert.equal(free.root.querySelectorAll(".retry").length, 1, "只有「去填 key」这一个按钮 (它带 retry 样式)");
  } finally { free.cleanup(); }
  const own = await boot({ info: PUBLIC_INFO, askResp: refuse,
    stored: { [KEY_LS]: JSON.stringify({ provider: "deepseek", key: FAKE_KEY }),
              [SEL_LS]: JSON.stringify({ provider: "deepseek", model: "deepseek-v4-pro" }) } });
  try {
    await own.send("q");
    assert.ok("X-LLM-Api-Key" in own.calls[0].headers, "前提: 这次请求用的是自己的 key");
    const err = own.$("messages").querySelector(".err").textContent;
    assert.ok(err.includes("自带 key") && !/填[入写]自己的 API key/.test(err), err);
    assert.equal(own.root.querySelectorAll(".open-settings").length, 0);
    assert.equal(own.root.querySelectorAll(".retry").length, 0, "额度类拒绝: 也不给重试");
  } finally { own.cleanup(); }
});

// 独立审查第二轮 M-a / L-d: 拒绝也会在**流打开之后**以 error 事件到达 (服务端在预留额度时才发现预算用完);
// 那条路径同样要知道这次请求是不是用了自己的 key、选的是哪家。
test("流内 error 事件的拒绝: 同样按「这次请求是否用了自己的 key」选文案和按钮; 服务商用显示名", async () => {
  const own = { [KEY_LS]: JSON.stringify({ provider: "deepseek", key: FAKE_KEY }),
                [SEL_LS]: JSON.stringify({ provider: "deepseek", model: "deepseek-v4-pro" }) };
  const sse = (data) => () => fakeStream([`event: error\ndata: ${JSON.stringify(data)}\n\n`]);
  const cap = { code: "site_cap_reached", message: "x", reset_at: "2026-11-27T00:00:00Z" };
  const a = await boot({ info: PUBLIC_INFO, stored: own, askResp: sse(cap) });
  try {
    await a.send("q");
    const err = a.$("messages").querySelector(".err").textContent;
    assert.ok(err.includes("自带 key") && !/填[入写]自己的 API key/.test(err), err);
    assert.equal(a.root.querySelectorAll(".open-settings").length, 0);
  } finally { a.cleanup(); }
  const b = await boot({ info: PUBLIC_INFO, askResp: sse(cap) });        // 免费访客走同一条路径: 还是原来那句 + 按钮
  try {
    await b.send("q");
    assert.ok(b.$("messages").querySelector(".err").textContent.includes("填写自己的 API key 仍可使用"));
    assert.equal(b.root.querySelectorAll(".open-settings").length, 1);
  } finally { b.cleanup(); }
  // 服务端给的是 id ("deepseek"), 界面上说显示名 —— 这里把显示名改得与 id 不同, 才分得出用的是哪个 (规则 6-D)
  const info = { ...PUBLIC_INFO, providers: [{ ...PUBLIC_INFO.providers[0], label: "深度求索 DS" }, PUBLIC_INFO.providers[1]] };
  const c = await boot({ info, stored: own, askResp: sse({ code: "byok_key_invalid", message: "x", provider: "deepseek" }) });
  try {
    await c.send("q");
    const err = c.$("messages").querySelector(".err").textContent;
    assert.ok(err.includes("（深度求索 DS）") && !err.includes("(deepseek)"), err);
  } finally { c.cleanup(); }
  const d = await boot({ info, stored: own, askResp: () => ({ ok: false, status: 502, headers: { get: () => null },
    json: async () => ({ detail: { code: "byok_provider_error", message: "x", provider: "deepseek", upstream_status: 500 } }) }) });
  try {
    await d.send("q");
    assert.ok(d.$("messages").querySelector(".err").textContent.startsWith("⚠ 深度求索 DS 返回错误"), d.$("messages").querySelector(".err").textContent);
  } finally { d.cleanup(); }
});

test("主题: 默认跟随系统 (不写存储); 选浅色 / 深色记住并标在按钮上; 再选跟随系统删掉记录", async () => {
  const app = await boot({ info: PUBLIC_INFO, askResp: () => fakeStream([DONE_OK]) });
  try {
    const { $, mem } = app;
    assert.equal(mem.has("sdtm_ui_theme"), false);
    assert.equal($("theme-system").getAttribute("aria-pressed"), "true");
    $("theme-dark").fire("click");
    assert.equal(mem.get("sdtm_ui_theme"), "dark");
    assert.deepEqual(["system", "light", "dark"].map((v) => $(`theme-${v}`).getAttribute("aria-pressed")), ["false", "false", "true"]);
    $("theme-light").fire("click");
    assert.equal(mem.get("sdtm_ui_theme"), "light");
    $("theme-system").fire("click");
    assert.equal(mem.has("sdtm_ui_theme"), false);
    assert.equal($("theme-system").getAttribute("aria-pressed"), "true");
  } finally { app.cleanup(); }
  const saved = await boot({ info: PUBLIC_INFO, stored: { sdtm_ui_theme: "dark" }, askResp: () => fakeStream([DONE_OK]) });
  try { assert.equal(saved.$("theme-dark").getAttribute("aria-pressed"), "true", "存过的选择从启动起标出"); }
  finally { saved.cleanup(); }
});
