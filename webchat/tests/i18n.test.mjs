// 文案表 (js/i18n.js) 的机械闸: 两种语言逐条齐全、代码里用到的 key 都在表里、表里没有死 key、
// 语言规则、对访客的承诺 (key 隐私 / 本站记录什么) 的措辞。
// 规则 6-A: 每个从源码里"抽出来再比"的断言前面都有尺寸下限 —— 抽取正则失效时抽到 0 条, 没有下限就成了永真式。
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";

import { keys, entry, t, setLang, getLang, pickLang, chooseLang, langChoice, LANGS, LANG_NAMES, LINKS, RETENTION_DAYS } from "../js/i18n.js";
import { quotaText, refusalText, httpErrorView } from "../js/notices.js";

const WEBCHAT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const JS_FILES = ["app.js", ...readdirSync(join(WEBCHAT, "js")).map((f) => `js/${f}`)];
const src = (f) => readFileSync(join(WEBCHAT, f), "utf8");
// 去掉注释再扫: 注释里举例写的 t("…") / data-i18n 不算使用 (规则 5 表里的 #2: 裸词命中注释)。
const stripJs = (s) => s.replace(/\/\*[\s\S]*?\*\//g, "").replace(/^\s*\/\/.*$/gm, "").replace(/([^:"'`])\/\/ .*$/gm, "$1");
const stripHtml = (s) => s.replace(/<!--[\s\S]*?-->/g, "");
const placeholders = (s) => [...s.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");
const CJK = /[぀-ヿ一-鿿]/;

// 日文格与中文格 / 英文格一字不差也说得通的 (专名、同形的汉字词); 其余逐条都要真的译过 (防止把中文原样抄进日文格)。
// app.title: 站名 (2026-12-10 统一为 SDTM Pedia Q&A, 英日同名)。
const JA_SAME_OK = ["app.title", "list.sep", "grounding.reasonSep", "send.stopAria", "src.open", "site.github", "site.by", "about.author.h", "about.author.github"];
const KANA = /[぀-ヿ]/;
test("每条文案: 中文、英文、日文三格都有字; 占位符三格一致; 英文格没有中日文字符; 日文格真的译过", () => {
  const all = keys();
  assert.ok(all.length >= 160, `文案表只有 ${all.length} 条 —— 表被抽空了?`);
  let withKana = 0;
  for (const k of all) {
    const e = entry(k);
    assert.ok(Array.isArray(e) && e.length === 3, `${k}: 不是 [中文, English, 日本語] 三格`);
    for (const [i, s] of e.entries()) assert.ok(typeof s === "string" && s.trim(), `${k}: 第 ${i + 1} 格是空的`);
    assert.equal(placeholders(e[0]), placeholders(e[1]), `${k}: 中英的占位符不一致`);
    assert.equal(placeholders(e[0]), placeholders(e[2]), `${k}: 中日的占位符不一致`);
    assert.ok(!CJK.test(e[1]), `${k}: 英文格里有中日文字符: ${e[1]}`);
    if (!JA_SAME_OK.includes(k)) assert.ok(e[2] !== e[0] && e[2] !== e[1], `${k}: 日文格与中文 / 英文格相同, 没译? ${e[2]}`);
    if (KANA.test(e[2])) withKana++;
  }
  // 大部分日文句子里总有假名; 只有少数纯汉字词 (例 / 前提 / 削除 …)。比例掉下来 = 日文格被填成了中文。
  assert.ok(withKana >= all.length * 0.75, `只有 ${withKana}/${all.length} 条日文格里有假名`);
  // 语言名不进文案表: 各用自己的文字写
  assert.deepEqual(LANG_NAMES, { zh: "中文", en: "English", ja: "日本語" });
});

test("t(): 按当前语言取; 占位符给了就换、没给保持原样; 不认识的 key 原样返回", () => {
  try {
    assert.equal(setLang("zh"), "zh");
    assert.equal(t("sources", { n: 3 }), "来源（3）");
    assert.equal(t("sources"), "来源（{n}）");
    assert.equal(t("no.such.key"), "no.such.key");
    assert.equal(setLang("en"), "en");
    assert.equal(getLang(), "en");
    assert.equal(t("sources", { n: 3 }), "Sources (3)");
    assert.equal(setLang("ja"), "ja");
    assert.equal(t("sources", { n: 3 }), "出典（3）");
    assert.equal(setLang("fr"), "zh", "不认识的语言 ⇒ zh");
  } finally { setLang("zh"); }
});

test("语言规则 (2026-12-10, 两档相同): 选过的优先; 浏览器首选语言 中文⇒zh 日文⇒ja 英文⇒en; 其它语言⇒en", () => {
  assert.deepEqual(LANGS, ["zh", "en", "ja"]);
  const cases = [
    // [saved, browser, 期望]
    ["en", "zh-CN", "en"], ["zh", "en-US", "zh"], ["ja", "de-DE", "ja"], ["zh", "ja-JP", "zh"],   // 选过的压过一切
    [null, "zh-CN", "zh"], [null, "zh-TW", "zh"], [null, "ZH", "zh"],
    [null, "ja-JP", "ja"], [null, "ja", "ja"], [null, "JA-jp", "ja"],
    [null, "en-US", "en"], [null, "en", "en"], [null, "en-GB", "en"],
    [null, "de", "en"], [null, "fr-FR", "en"], [null, "ko-KR", "en"],      // 匹配不到 ⇒ 英文
    [null, "", "zh"], [null, undefined, "zh"],                              // 拿不到浏览器语言 (只在 node 里) ⇒ 不猜
    ["fr", "ja", "ja"], ["fr", "de", "en"],                                 // 存了个不认识的值 ⇒ 当没存
  ];
  for (const [saved, browser, want] of cases) {
    assert.equal(pickLang({ saved, browser }), want, JSON.stringify({ saved, browser }));
  }
  // 与档位无关: 旧规则的 tier 参数不再起作用
  assert.equal(pickLang({ browser: "de", tier: "private" }), "en");
  assert.equal(pickLang({ browser: "ja-JP", tier: "private" }), "ja");
});

test("语言菜单: 选某种语言 ⇒ 记住; 选「跟随系统」⇒ 删掉记录 (没选过 = 不写)", () => {
  const mem = new Map();
  const old = globalThis.localStorage;
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  try {
    assert.equal(langChoice(), "auto");
    assert.equal(chooseLang("ja"), "ja"); assert.equal(mem.get("sdtm_ui_lang"), "ja"); assert.equal(langChoice(), "ja");
    assert.equal(chooseLang("auto"), "zh", "node 里拿不到浏览器语言 ⇒ zh"); assert.equal(mem.has("sdtm_ui_lang"), false);
    assert.equal(langChoice(), "auto");
  } finally { globalThis.localStorage = old; setLang("zh"); }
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
  "notes.quota.p", "notes.byok.p", "about.what.p", "about.source.p", "model.warning", "model.warningOwnKey",
  "quota.rules", "quota.rulesByok"];
const PROMISE_SHA = "f0d7215fd4a7dea913f06619a334aceb247d6bd51483810b6c59f400aaef262d"; // 2026-12-18 中文格全角标点 + 书面化, 语义未变 (见 p3_4c_productize.md 末节「补记 (2026-12-18)」)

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
  // 私有档的 key 一节不说「地址不能改」(私有档服务端认自定义地址, 只是这个界面不提供); 公开档说。(2026-12-18 中文改为「不可更改」)
  assert.ok(entry("about.byok.k4pub")[0].includes("不可更改") && entry("about.byok.k4pub")[1].includes("cannot be changed"));
  assert.ok(!/不可更改|不能改/.test(entry("about.byok.k4priv")[0]) && !/cannot/.test(entry("about.byok.k4priv")[1]));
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

// 日文格 (2026-12 第二轮补): 同一组承诺, 逐句按中英原句的意思译 —— 该有的话在、不该有的话不在。
test("承诺类文案 (日文格): 该有的话在、不该有的话不在", () => {
  const ja = (k) => entry(k)[2];
  for (const k of ["byok.hintPublic", "byok.hintPrivate", "about.byok.k3"]) {
    for (const must of ["メモリ上でのみ", "ディスク", "ログ", "書き込みません"]) assert.ok(ja(k).includes(must), `${k} 日文缺「${must}」: ${ja(k)}`);
  }
  for (const k of ["byok.hintPublic", "about.byok.k2pub", "about.records.6"]) assert.ok(ja(k).includes("Cloudflare"), `${k} 缺 Cloudflare`);
  for (const k of ["byok.hintPrivate", "about.byok.k2priv"]) assert.ok(!ja(k).includes("Cloudflare"), `${k} 不该提 Cloudflare`);
  assert.ok(ja("about.byok.k1").includes("暗号化なし") && ja("byok.hintPublic").includes("暗号化なし"));
  assert.ok(ja("about.records.1").includes("最大 100 文字"));
  assert.ok(ja("about.records.2").includes("{days}") && /IP/.test(ja("about.records.2")) && /cookie/.test(ja("about.records.2")));
  assert.ok(ja("about.byok.k4pub").includes("変更できません") && !ja("about.byok.k4priv").includes("変更できません"));
  assert.ok(ja("about.records.6").includes("見える"));
  assert.ok(ja("about.records.4").includes("OpenAI") && ja("about.records.5").includes("Tavily"));
  assert.ok(ja("about.quota.reset").includes("UTC 0 時"));
  assert.ok(ja("about.quota.3").includes("代替モデル"));
  assert.ok(ja("about.quota.count").includes("回答の開始前に拒否されたものは数えません"));
  assert.ok(ja("notes.scope.p").includes("臨床研究のデータは含みません") && ja("about.source.public").includes("臨床研究のデータは含みません"));
  for (const s of [ja("model.warning"), ja("model.warningOwnKey")]) assert.ok(s.includes("出典") && !/捏造|幻覚|信頼でき/.test(s), s);
  assert.ok(!ja("model.warningOwnKey").includes("このモデル"), "自带 key 那句不能说成「这个模型没通过」");
  // 日文的绝对化用语 / 核实不了的承诺
  const banned = [/絶対/, /決して/, /必ず/, /保証/, /一切/, /永久/, /完全/, /直ちに/, /すぐに削除/,
    /保存しません(?!でした)/, /記録しません/, /収集しません/, /このリクエストでのみ/];
  let checked = 0;
  for (const k of keys()) { checked++; for (const re of banned) assert.ok(!re.test(ja(k)), `${k}: 日文格出现了不该有的措辞 ${re}: ${ja(k)}`); }
  assert.ok(checked >= 160);
});

// 日文承诺句的指纹 (与中英的分开: 中英那份 2026-11-29 核实过、一个字没动; 日文是 2026-12-10 新加的)。
const PROMISE_SHA_JA = "3597e35df3463351e04645c82c80a59851bd82722ea749479d10baa13285c380"; // 2026-12-18 日文格括号 / 冒号改全角 (p3_4c_productize.md 末节)
test("承诺类文案的指纹 (日文格): 任何一个字变了都要先重新核实", () => {
  const h = createHash("sha256");
  for (const k of PROMISE_KEYS) h.update(k + "\u0000" + entry(k)[2] + "\u0001");
  assert.equal(h.digest("hex"), PROMISE_SHA_JA, "日文承诺句变了: 先对照中英原句与 checkpoint 重新核实, 再更新指纹。");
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
    assert.ok(quotaText(q).startsWith("今日免费剩余 3/10 次"));
    assert.ok(refusalText({ code: "free_quota_exhausted" }).startsWith("今日免费额度已用完"));
    assert.equal(httpErrorView(500, null).text, "服务错误 500");
    assert.equal(httpErrorView(422, { detail: "bad" }).text, "服务错误 422：bad");
    setLang("en");
    assert.ok(quotaText(q).startsWith("Free questions left today: 3/10"));
    assert.ok(refusalText({ code: "free_quota_exhausted" }).startsWith("Today's free questions are used up"));
    assert.equal(httpErrorView(500, null).text, "Server error 500");
    assert.equal(httpErrorView(422, { detail: "bad" }).text, "Server error 422: bad");
  } finally { setLang("zh"); }
});

// ── 3.4c 之前就在界面上的中文: 逐条钉住 (独立审查 M3) ──
// 浏览器基线只走了五个界面状态; 联网提示、续写提示、回退徽标、各种报错这些文案不在那五个状态里。
// zh_pre_3_4c.json = 这些 key 在 3.4c 之前的中文原文 (生成办法: 表里每条中文按占位符切开, 各段都能在提交 4fe4694 的
// webchat 源码里找到原文的才收)。私有档的中文界面要逐字不变, 所以这里是字面比较; 有意改某一句时连这个文件一起改。
const REWORDED_2026_12_10 = ["app.title", "input.placeholder", "empty.lead", "flag.placeholder"];
// 2026-12-18 文案长尾 (全角标点、书面语、私有档标签补译): 逐句「原文 → 新文」在 zh_reworded_2026_12_18.json, 由下面「2026-12-18 改写」测试钉住。
const REWORDED_2026_12_18 = JSON.parse(readFileSync(join(WEBCHAT, "tests", "zh_reworded_2026_12_18.json"), "utf8"));
test("3.4c 之前就有的中文文案一个字都没变", () => {
  const pinned = JSON.parse(readFileSync(join(WEBCHAT, "tests", "zh_pre_3_4c.json"), "utf8"));
  const pinnedKeys = Object.keys(pinned);
  assert.ok(pinnedKeys.length >= 40, `只钉了 ${pinnedKeys.length} 条`);   // 2026-12-18 拿出 34 条 (改写, 见 REWORDED_2026_12_18)
  // model.warning 原本在这份快照里; 2026-11-29 按协调方的裁定有意改写 (下面单独有一条测试钉新句), 所以拿了出来。
  assert.ok(!("model.warning" in pinned));
  // 2026-12-10 对外内容审查 (R-3 站名、R-6 书面化) 有意改写的四条, 同样拿了出来, 由下面「2026-12-10 改写」那条测试钉新句。
  for (const k of REWORDED_2026_12_10) assert.ok(!(k in pinned), k);
  for (const k of Object.keys(REWORDED_2026_12_18)) assert.ok(!(k in pinned), k);
  for (const k of pinnedKeys) {
    assert.ok(entry(k), `原有的文案 key 不见了: ${k}`);
    assert.equal(entry(k)[0], pinned[k], `${k} 的中文变了`);
  }
  // 表里的每条要么在快照里, 要么属于 3.4c 新增的那几组 —— 防止把一条原有文案从快照里悄悄拿掉。
  // 2026-12 换皮新增: src.* (来源卡片) / site.* (公开档首屏、侧栏作者区)。
  // 2026-12 第二轮新增: theme.* (主题切换)。
  // 2026-12-18 新增: scope. / dossier. / corpus. / grounding. / pdf. (私有档标签从代码搬进表)。
  const NEW = ["about.", "notes.", "lang.", "quota.rules", "byok.hint", "byok.more", "list.sep", "model.warning", "src.", "site.", "theme.",
    "scope.", "dossier.", "corpus.", "grounding.", "pdf."];
  const unaccounted = keys().filter((k) => !(k in pinned) && !REWORDED_2026_12_10.includes(k) && !(k in REWORDED_2026_12_18)
    && !NEW.some((p) => k.startsWith(p)));
  assert.deepEqual(unaccounted, []);
});

// ── 「未验证」那行提示的措辞 (2026-11-29 改写; 显示条件由 app_tier.test.mjs 的两个方向钉着, 没有动) ──
test("「未验证」提示: 只说核实得了的事 (还没有通过本站的抽检 + 请对照来源核实), 不定性、不用内部用语", () => {
  const [zh, en] = entry("model.warning");
  assert.equal(zh, "⚠ 该模型尚未通过本站的抽检，请对照回答下方的「来源」核实。");   // 2026-12-18 书面化
  assert.equal(en, "⚠ This model has not yet passed this site's spot check; please check each answer against the “Sources” listed under it.");
  // 「来源 / Sources」就是回答下面那个折叠区的名字 (同一张表里的 sources): 提示里说的东西页面上找得到
  assert.ok(zh.includes(entry("sources")[0].replace("（{n}）", "")) && en.includes(entry("sources")[1].replace(" ({n})", "")));
  // 用自己的 key 时的那一句: 说的是「这一组模型没有逐个抽检过」, 不对某一个模型下结论 (自带 key 可选的模型里有本站验过的)。
  const [ozh, oen] = entry("model.warningOwnKey");
  assert.equal(ozh, "⚠ 使用自己的 key 时可选的模型，本站未逐一抽检，请对照回答下方的「来源」核实。");
  assert.equal(oen, "⚠ The models available with your own key have not each been spot-checked by this site; please check each answer against the “Sources” listed under it.");
  assert.ok(!/这个模型|该模型/.test(ozh) && !/\bthis model\b/i.test(oen), "自带 key 那句不能说成「这个模型没通过」");
  assert.ok(ozh.includes("来源") && oen.includes("Sources"));
  for (const s of [zh, en, ozh, oen]) {
    for (const re of [/编造/, /捏造/, /幻觉/, /错误的/, /不可靠/, /不可信/, /边界/, /fabricat/i, /hallucinat/i, /unreliable/i, /untrust/i, /\bwrong\b/i, /make(s)? (things )?up/i]) {
      assert.ok(!re.test(s), `「未验证」提示里出现了定性 / 内部用语 ${re}: ${s}`);
    }
  }
  // index.html 里的默认文字 (脚本没跑起来时看到的) 也是新句
  assert.ok(stripHtml(src("index.html")).includes(`data-i18n="model.warning" hidden>${zh}</div>`));
});

// ── 2026-12-10 对外内容审查有意改写的中文 (站名统一为「SDTM Pedia 问答」、口语改书面语) ──
// 私有档中文界面也跟着变; 浏览器基线 (tests/test_webchat_i18n_browser.py) 用同一张新旧对照表换句比对。
test("2026-12-10 改写: 站名与书面化的几句", () => {
  assert.deepEqual(entry("app.title"), ["SDTM Pedia 问答", "SDTM Pedia Q&A", "SDTM Pedia Q&A"]);
  assert.equal(entry("input.placeholder")[0], "请输入与 SDTM 相关的问题……");
  assert.equal(entry("empty.lead")[0], "基于 CDISC SDTMIG、SDTM 模型与受控术语的检索增强问答。回答附来源，请以标准原文为准。");
  assert.equal(entry("flag.placeholder")[0], "请说明回答中的错误或不足，以及期望的内容（可留空）");
  assert.deepEqual(entry("src.open"), ["知识库文件 ↗", "KB file ↗", "KB ファイル ↗"]);
  // 「SDTM IG」统一写成「SDTMIG」
  for (const k of keys()) for (const s of entry(k)) assert.ok(!s.includes("SDTM IG"), `${k}: ${s}`);
  // index.html 里的默认文字 (脚本没跑起来时看到的) 与表一致
  const html = src("index.html");
  assert.ok(html.includes("<title>SDTM Pedia 问答</title>"));
  assert.ok(html.includes('placeholder="请输入与 SDTM 相关的问题……"'));
});

// ── 2026-12-18 文案长尾: 中文格全角标点 + 书面语; 私有档标签 (检索范围 / 研读包 / 库判定 / 确定性核验 / 画面页) 补齐三语 ──
// 私有档中文界面跟着变; 浏览器基线 (tests/test_webchat_i18n_browser.py) 用同一份 zh_reworded_2026_12_18.json 换句比对。
test("2026-12-18 改写: 逐句钉住新句; 旧句与新句不同 (旧句与 HEAD 逐字核对见 step_copy_audit.md); 中文格没有半角逗号 / 分号 / 括号", () => {
  const ks = Object.keys(REWORDED_2026_12_18);
  assert.ok(ks.length >= 100, `只登记了 ${ks.length} 条`);
  for (const k of ks) {
    const { old, new: nw } = REWORDED_2026_12_18[k];
    assert.ok(entry(k), `登记的 key 不在表里: ${k}`);
    assert.equal(entry(k)[0], nw, `${k} 的中文与登记的新句不一致`);
    assert.notEqual(old, nw, k);
  }
  // 中文格: 句中不再用半角逗号、分号、冒号 + 空格、半角括号 (占位符、ASCII 专名里的除外)
  const zhBad = /[\u4e00-\u9fff」）][,;] |[\u4e00-\u9fff]: | \([^)]*[\u4e00-\u9fff][^)]*\)/;
  const skip = new Set(["list.sep"]);
  for (const k of keys()) if (!skip.has(k)) assert.ok(!zhBad.test(entry(k)[0]), `${k}: 中文格还有半角标点: ${entry(k)[0]}`);
  // 日文格: 括号用全角 (ASCII 专名在括号里也一样)
  for (const k of keys()) assert.ok(!/\([^)]*[\u3040-\u30ff\u4e00-\u9fff][^)]*\)/.test(entry(k)[2]), `${k}: 日文格还有半角括号: ${entry(k)[2]}`);
  // 私有档标签: 中文格是中文 (不再是日文的「標準」「両方」「検索範囲」)
  for (const k of ["scope.title", "scope.cdisc", "corpus.cdisc", "corpus.both"]) assert.ok(!/[標両検]/.test(entry(k)[0]), k);
  // index.html 里的默认文字 (脚本没跑起来时看到的) 与表一致
  const html = src("index.html");
  for (const k of ["scope.cdisc", "scope.study", "dossier.auto", "dossier.on", "dossier.off", "footnote", "model.warning"]) {
    assert.ok(html.includes(`>${entry(k)[0]}<`), `index.html 里 ${k} 的默认文字不是新句`);
  }
  for (const k of ["scope.title", "dossier.modeTitle", "web.title", "send.title"]) assert.ok(html.includes(`title="${entry(k)[0]}"`), k);
});

test("额度徽标 (2026-12-18 用词): 写明剩余数 / 每日上限; 单位与说明区一致; title 说明 UTC 0 点重置", () => {
  const q = { free_remaining: 9, free_per_day: 10, reset_at: "2026-11-30T00:00:00Z", byok: false };
  try {
    setLang("zh");
    assert.match(quotaText(q), /^今日免费剩余 9\/10 次 · \d\d:\d\d 重置$/);
    assert.equal(t("site.notesQuota", { n: 10 }), "每日可免费提问 10 次");
    assert.ok(t("notes.quota.p").includes("次") && !/[题題]/.test(t("notes.quota.p") + t("site.notesQuota")));
    assert.ok(t("quota.rules").includes("UTC 0 点"));
    setLang("en");
    assert.match(quotaText(q), /^Free questions left today: 9\/10 · resets at \d\d:\d\d$/);
    assert.ok(t("quota.rules").includes("00:00 UTC"));
    setLang("ja");
    assert.match(quotaText(q), /^本日の無料残り 9\/10 問 · \d\d:\d\d にリセット$/);
    assert.ok(t("quota.rules").includes("UTC 0 時"));
  } finally { setLang("zh"); }
  assert.ok(src("index.html").includes('id="quota-badge" class="topbar-model" type="button" data-i18n-title="quota.rules"'));
});
