// 文案表 (js/i18n.js) 的机械闸: 两种语言逐条齐全、代码里用到的 key 都在表里、表里没有死 key、
// 语言规则、对访客的承诺 (key 隐私 / 本站记录什么) 的措辞。
// 规则 6-A: 每个从源码里"抽出来再比"的断言前面都有尺寸下限 —— 抽取正则失效时抽到 0 条, 没有下限就成了永真式。
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";

import { keys, entry, t, setLang, getLang, pickLang, LANGS, LINKS, RETENTION_DAYS } from "../js/i18n.js";
import { quotaText, refusalText, httpErrorView } from "../js/notices.js";

const WEBCHAT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const JS_FILES = ["app.js", ...readdirSync(join(WEBCHAT, "js")).map((f) => `js/${f}`)];
const src = (f) => readFileSync(join(WEBCHAT, f), "utf8");
// 去掉注释再扫: 注释里举例写的 t("…") / data-i18n 不算使用 (规则 5 表里的 #2: 裸词命中注释)。
const stripJs = (s) => s.replace(/\/\*[\s\S]*?\*\//g, "").replace(/^\s*\/\/.*$/gm, "").replace(/([^:"'`])\/\/ .*$/gm, "$1");
const stripHtml = (s) => s.replace(/<!--[\s\S]*?-->/g, "");
const placeholders = (s) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");
const CJK = /[぀-ヿ一-鿿]/;

test("每条文案: 中文、英文两格都有字; 占位符两边一致; 英文那格没有中日文字符", () => {
  const all = keys();
  assert.ok(all.length >= 130, `文案表只有 ${all.length} 条 —— 表被抽空了?`);
  for (const k of all) {
    const e = entry(k);
    assert.ok(Array.isArray(e) && e.length === 2, `${k}: 不是 [中文, English] 两格`);
    for (const [i, s] of e.entries()) assert.ok(typeof s === "string" && s.trim(), `${k}: 第 ${i + 1} 格是空的`);
    assert.equal(placeholders(e[0]), placeholders(e[1]), `${k}: 两种语言的占位符不一致`);
    // 「切换到中文」「中文」是给看不懂英文的人留的入口, 本来就该是中文; list.sep 的中文格是顿号。
    if (!["lang.other", "lang.switch"].includes(k)) assert.ok(!CJK.test(e[1]), `${k}: 英文格里有中日文字符: ${e[1]}`);
  }
});

test("t(): 按当前语言取; 占位符给了就换、没给保持原样; 不认识的 key 原样返回", () => {
  try {
    assert.equal(setLang("zh"), "zh");
    assert.equal(t("sources", { n: 3 }), "来源 (3)");
    assert.equal(t("sources"), "来源 ({n})");
    assert.equal(t("no.such.key"), "no.such.key");
    assert.equal(setLang("en"), "en");
    assert.equal(getLang(), "en");
    assert.equal(t("sources", { n: 3 }), "Sources (3)");
    assert.equal(setLang("fr"), "zh", "不认识的语言 ⇒ zh");
  } finally { setLang("zh"); }
});

test("语言规则: 选过的优先; 浏览器首选语言 中文⇒zh 英文⇒en; 其它语言 公开档⇒en 私有档⇒zh", () => {
  assert.deepEqual(LANGS, ["zh", "en"]);
  const cases = [
    // [saved, browser, tier, 期望]
    ["en", "zh-CN", "private", "en"], ["zh", "en-US", "public", "zh"],      // 选过的压过一切
    [null, "zh-CN", "public", "zh"], [null, "zh-TW", "private", "zh"], [null, "ZH", "public", "zh"],
    [null, "en-US", "private", "en"], [null, "en", "public", "en"], [null, "en-GB", "private", "en"],
    [null, "ja-JP", "public", "en"], [null, "ja-JP", "private", "zh"],      // 两档在这里分岔: 每边各钉绝对值 (规则 6-B2)
    [null, "de", "public", "en"], [null, "de", "private", "zh"], [null, "ja", undefined, "zh"],
    [null, "", "public", "zh"], [null, undefined, "public", "zh"],          // 拿不到浏览器语言 ⇒ 不猜
    ["fr", "ja", "public", "en"],                                            // 存了个不认识的值 ⇒ 当没存
  ];
  for (const [saved, browser, tier, want] of cases) {
    assert.equal(pickLang({ saved, browser, tier }), want, JSON.stringify({ saved, browser, tier }));
  }
});

test("代码和 index.html 里用到的每个文案 key 都在表里; 表里的每个 key 都有人用", () => {
  const used = new Set();
  let literal = 0;
  const dynamic = [];
  for (const f of JS_FILES) {
    if (f === "js/i18n.js") continue;
    const s = stripJs(src(f));
    for (const m of s.matchAll(/(?<![\w.$])t\(\s*"([^"]+)"/g)) { used.add(m[1]); literal++; }
    // 模板串拼出来的 key 这道闸查不了 ⇒ 不许有 (都写成字面量)
    for (const m of s.matchAll(/(?<![\w.$])t\(\s*`/g)) dynamic.push(`${f}@${m.index}`);
    // 三元选 key: t(cond ? "a" : "b")
    for (const m of s.matchAll(/(?<![\w.$])t\([^)\n]*?\?\s*"([^"]+)"\s*:\s*"([^"]+)"\s*\)/g)) { used.add(m[1]); used.add(m[2]); literal += 2; }
  }
  assert.ok(literal >= 80, `JS 里只抽到 ${literal} 处 t("…") —— 抽取正则失效?`);
  assert.deepEqual(dynamic, [], "t(`…`) 用模板串拼 key: 改成字面量, 否则「用到的 key 都在表里」查不到它");
  // render.js 里示例题用 { key: "ex.N" } 间接引用
  const ex = [...stripJs(src("js/render.js")).matchAll(/key:\s*"(ex\.\d)"/g)].map((m) => m[1]);
  assert.equal(ex.length, 4, "示例题应有 4 条 (3 条标准 + 1 条研究)");
  ex.forEach((k) => used.add(k));

  const html = stripHtml(src("index.html"));
  const attrs = [...html.matchAll(/data-i18n(?:-title|-placeholder|-aria-label)?="([^"]+)"/g)].map((m) => m[1]);
  assert.ok(attrs.length >= 25, `index.html 里只抽到 ${attrs.length} 处 data-i18n —— 抽取正则失效?`);
  attrs.forEach((k) => used.add(k));

  const table = new Set(keys());
  const missing = [...used].filter((k) => !table.has(k)).sort();
  assert.deepEqual(missing, [], "代码里用了、表里没有的 key (界面上会直接显示 key 本身)");
  const dead = [...table].filter((k) => !used.has(k)).sort();
  assert.deepEqual(dead, [], "表里有、没人用的 key");
});

test("index.html: 带 data-i18n 的元素里写的默认文字 = 表里的中文 (脚本没跑起来时看到的也是对的)", () => {
  const html = stripHtml(src("index.html"));
  const pairs = [...html.matchAll(/data-i18n="([^"]+)"[^>]*>([^<]*)</g)].map((m) => [m[1], m[2].trim()]);
  assert.ok(pairs.length >= 15, `只抽到 ${pairs.length} 对`);
  for (const [k, text] of pairs) {
    if (k === "lang.other") { assert.equal(text, "EN"); continue; }
    assert.equal(text, entry(k)[0], `index.html 里 ${k} 的默认文字与表里的中文不一致`);
  }
});

// ── 对访客的承诺: 措辞闸 ──
// 这些句子逐句对着代码核实过 (.work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md)。
// 改它们 = 改对访客的承诺: 先重新核实, 再更新这里的指纹和 checkpoint。
const PROMISE_KEYS = ["byok.hintPublic", "byok.hintPrivate", "about.byok.2pub", "about.byok.2priv",
  "about.byok.k1", "about.byok.k2pub", "about.byok.k2priv", "about.byok.k3", "about.byok.k4pub", "about.byok.k4priv",
  "about.records.1", "about.records.2", "about.records.3", "about.records.4", "about.records.5",
  "about.records.6", "about.records.7", "about.source.public", "notes.scope.p",
  "about.quota.1", "about.quota.reset", "about.quota.2", "about.quota.count", "about.quota.3", "about.quota.4",
  "notes.quota.p", "notes.byok.p", "about.what.p", "about.source.p", "model.warning", "model.warningOwnKey"];
const PROMISE_SHA = "7e7da940d1158b34637c4af389c3f276f545ef492516da8eeba27d680de89382";

test("承诺类文案: 该有的话在、不该有的话不在 (中英都查)", () => {
  // 2026-11-29 裁定: 写「只在内存中使用, 不写入磁盘、不写入日志」; 不写「只在本次请求里使用」, 不写多久之后清除。
  for (const k of ["byok.hintPublic", "byok.hintPrivate", "about.byok.k3"]) {
    const [zh, en] = entry(k);
    for (const must of ["只在内存中使用", "不写入磁盘", "不写入日志"]) assert.ok(zh.includes(must), `${k} 中文缺「${must}」: ${zh}`);
    for (const must of ["in memory only", "disk", "logs"]) assert.ok(en.includes(must), `${k} 英文缺 "${must}": ${en}`);
  }
  // 公开档的 key 说明必须说经过 Cloudflare; 私有档的不能说 (私有档不经)。两个方向都钉。
  for (const k of ["byok.hintPublic", "about.byok.k2pub", "about.records.6"]) for (const s of entry(k)) assert.ok(s.includes("Cloudflare"), `${k} 缺 Cloudflare`);
  for (const k of ["byok.hintPrivate", "about.byok.k2priv"]) for (const s of entry(k)) assert.ok(!s.includes("Cloudflare"), `${k} 不该提 Cloudflare`);
  // key 在浏览器里是明文存的, 要说出来。
  assert.ok(entry("about.byok.k1")[0].includes("未加密") && entry("about.byok.k1")[1].includes("unencrypted"));
  assert.ok(entry("byok.hintPublic")[0].includes("未加密") && entry("byok.hintPublic")[1].includes("unencrypted"));
  // 本站记录什么: 数字要在句子里 (100 个字符 / 保留天数走占位符)。
  assert.ok(entry("about.records.1")[0].includes("100 个字符") && entry("about.records.1")[1].includes("100 characters"));
  for (const s of entry("about.records.2")) assert.ok(s.includes("{days}") && /IP/.test(s) && /cookie/.test(s), s);
  // 私有档的 key 一节不说「地址不能改」(私有档服务端认自定义地址, 只是这个界面不提供); 公开档说。
  assert.ok(entry("about.byok.k4pub")[0].includes("不能改") && entry("about.byok.k4pub")[1].includes("cannot be changed"));
  assert.ok(!entry("about.byok.k4priv")[0].includes("不能改") && !/cannot/.test(entry("about.byok.k4priv")[1]));
  // Cloudflare 那一条只陈述事实 (加密在那里解开, 内容对它可见), 不替它承诺任何处理方式。
  assert.ok(entry("about.records.6")[0].includes("对它可见") && entry("about.records.6")[1].includes("visible to it"));
  assert.equal(RETENTION_DAYS, 14, "保留天数改了: 先核对 server/quota.py 的 quota_retention_days (另有 pytest 钉住两边相等)");
});

test("全表: 没有绝对化的词, 没有核实不了的承诺", () => {
  // 协调方 2026-11-29: 页面上不出现「绝不」「完全」这类词; 不承诺多久清除、不替服务商承诺。
  const banned = [/绝不/, /绝对/, /完全/, /永不/, /永远/, /百分之百/, /100%/, /保证/, /只在本次请求/, /本次请求内/, /立即清除/, /用完即/,
    /不会保存/, /不保存/, /不记录/, /不收集/,
    /\bnever\b/i, /\balways\b/i, /\bguarantee/i, /\bcompletely\b/i, /\babsolutely\b/i, /\bfully\b/i,
    /only for this request/i, /immediately/i, /do(es)? not (store|keep|record|collect)/i, /no data is/i];
  let checked = 0;
  for (const k of keys()) for (const s of entry(k)) {
    checked++;
    for (const re of banned) assert.ok(!re.test(s), `${k}: 出现了不该有的措辞 ${re}: ${s}`);
  }
  assert.ok(checked >= 260, `只查了 ${checked} 格`);
});

test("承诺类文案的指纹: 任何一个字变了都要先重新核实", () => {
  const h = createHash("sha256");
  for (const k of PROMISE_KEYS) { const e = entry(k); assert.ok(e, `承诺类 key 不见了: ${k}`); h.update(k + "\u0000" + e[0] + "\u0000" + e[1] + "\u0001"); }
  assert.equal(h.digest("hex"), PROMISE_SHA,
    "承诺类文案变了。先对着代码重新核实 (checkpoint p3_4c_productize.md 的核实表), 更新 checkpoint, 再把新指纹填进本测试。");
});

test("外链只有这五个, 都是 https", () => {
  assert.deepEqual(Object.keys(LINKS).sort(), ["cdisc", "pedia", "pediaIssues", "rag", "ragIssues"]);
  assert.equal(LINKS.pedia, "https://github.com/hakupao/sdtm-pedia");
  for (const u of Object.values(LINKS)) assert.ok(/^https:\/\/(github\.com\/hakupao\/sdtm-(rag|pedia)(\/issues)?|www\.cdisc\.org\/)$/.test(u), u);
});

test("notices 的文案跟界面当前语言: 额度徽标 / 拒绝 / 服务错误", () => {
  const q = { free_remaining: 3, free_per_day: 10, reset_at: "2026-11-30T00:00:00Z", byok: false };
  try {
    setLang("zh");
    assert.ok(quotaText(q).startsWith("今日免费 3/10 题"));
    assert.ok(refusalText({ code: "free_quota_exhausted" }).startsWith("今日免费额度已用完"));
    assert.equal(httpErrorView(500, null).text, "服务错误 500");
    assert.equal(httpErrorView(422, { detail: "bad" }).text, "服务错误 422: bad");
    setLang("en");
    assert.ok(quotaText(q).startsWith("Free today: 3/10"));
    assert.ok(refusalText({ code: "free_quota_exhausted" }).startsWith("Today's free questions are used up"));
    assert.equal(httpErrorView(500, null).text, "Server error 500");
    assert.equal(httpErrorView(422, { detail: "bad" }).text, "Server error 422: bad");
  } finally { setLang("zh"); }
});

// ── 3.4c 之前就在界面上的中文: 逐条钉住 (独立审查 M3) ──
// 浏览器基线只走了五个界面状态; 联网提示、续写提示、回退徽标、各种报错这些文案不在那五个状态里。
// zh_pre_3_4c.json = 这些 key 在 3.4c 之前的中文原文 (生成办法: 表里每条中文按占位符切开, 各段都能在提交 4fe4694 的
// webchat 源码里找到原文的才收)。私有档的中文界面要逐字不变, 所以这里是字面比较; 有意改某一句时连这个文件一起改。
test("3.4c 之前就有的中文文案一个字都没变", () => {
  const pinned = JSON.parse(readFileSync(join(WEBCHAT, "tests", "zh_pre_3_4c.json"), "utf8"));
  const pinnedKeys = Object.keys(pinned);
  assert.ok(pinnedKeys.length >= 75, `只钉了 ${pinnedKeys.length} 条`);
  // model.warning 原本在这份快照里; 2026-11-29 按协调方的裁定有意改写 (下面单独有一条测试钉新句), 所以拿了出来。
  assert.ok(!("model.warning" in pinned));
  for (const k of pinnedKeys) {
    assert.ok(entry(k), `原有的文案 key 不见了: ${k}`);
    assert.equal(entry(k)[0], pinned[k], `${k} 的中文变了`);
  }
  // 表里的每条要么在快照里, 要么属于 3.4c 新增的那几组 —— 防止把一条原有文案从快照里悄悄拿掉。
  // 2026-12 换皮新增: src.* (来源卡片) / site.* (公开档首屏、侧栏作者区)。
  const NEW = ["about.", "notes.", "lang.", "quota.rules", "byok.hint", "byok.more", "list.sep", "model.warning", "src.", "site."];
  const unaccounted = keys().filter((k) => !(k in pinned) && !NEW.some((p) => k.startsWith(p)));
  assert.deepEqual(unaccounted, []);
});

// ── 「未验证」那行提示的措辞 (2026-11-29 改写; 显示条件由 app_tier.test.mjs 的两个方向钉着, 没有动) ──
test("「未验证」提示: 只说核实得了的事 (还没有通过本站的抽检 + 请对照来源核实), 不定性、不用内部用语", () => {
  const [zh, en] = entry("model.warning");
  assert.equal(zh, "⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。");
  assert.equal(en, "⚠ This model has not yet passed this site's spot check; please check each answer against the “Sources” listed under it.");
  // 「来源 / Sources」就是回答下面那个折叠区的名字 (同一张表里的 sources): 提示里说的东西页面上找得到
  assert.ok(zh.includes(entry("sources")[0].replace(" ({n})", "")) && en.includes(entry("sources")[1].replace(" ({n})", "")));
  // 用自己的 key 时的那一句: 说的是「这一组模型没有逐个抽检过」, 不对某一个模型下结论 (自带 key 可选的模型里有本站验过的)。
  const [ozh, oen] = entry("model.warningOwnKey");
  assert.equal(ozh, "⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。");
  assert.equal(oen, "⚠ The models available with your own key have not each been spot-checked by this site; please check each answer against the “Sources” listed under it.");
  assert.ok(!ozh.includes("这个模型") && !/\bthis model\b/i.test(oen), "自带 key 那句不能说成「这个模型没通过」");
  assert.ok(ozh.includes("来源") && oen.includes("Sources"));
  for (const s of [zh, en, ozh, oen]) {
    for (const re of [/编造/, /捏造/, /幻觉/, /错误的/, /不可靠/, /不可信/, /边界/, /fabricat/i, /hallucinat/i, /unreliable/i, /untrust/i, /\bwrong\b/i, /make(s)? (things )?up/i]) {
      assert.ok(!re.test(s), `「未验证」提示里出现了定性 / 内部用语 ${re}: ${s}`);
    }
  }
  // index.html 里的默认文字 (脚本没跑起来时看到的) 也是新句
  assert.ok(stripHtml(src("index.html")).includes(`data-i18n="model.warning" hidden>${zh}</div>`));
});
