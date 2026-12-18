import test from "node:test";
import assert from "node:assert/strict";
import { groundingBadgeView, regenerateDividerLabel, groundingFlagLine, settleAnswer, historyFromMessages,
         interruptedGrounding, GROUNDING_KEYS } from "../js/grounding.js";

// ⛔ 只用虚构 OID。
const OK = { ok: true, unknown_oids: [], lang_expected: "zh", lang_observed: "zh", reasons: [] };
const BAD = { ok: false, unknown_oids: ["ITEM_Z9"], lang_expected: "zh", lang_observed: "ja",
              reasons: ["一览中不存在的 OID 1 个: ITEM_Z9", "答题语言 ja ≠ 问句语言 zh"] };

// ── 徽章: 过 / 重答后过 / 未过 + 原因 ──

test("null / 缺键 = 闸没跑 ⇒ 不画 (研读包没挂时 DOM 与上线前逐字节同)", () => {
  assert.equal(groundingBadgeView(null), null);
  assert.equal(groundingBadgeView(undefined), null);
});

test("首轮就过", () => {
  assert.deepEqual(groundingBadgeView({ final: OK, first: null, regenerated: false }),
                   { text: "✓ 通过确定性核验", level: "ok" });
});

test("重答后过: 首轮原因要说出来 (否则看不出这条答案重答过)", () => {
  assert.deepEqual(groundingBadgeView({ final: OK, first: BAD, regenerated: true }),
                   { text: "✓ 重答后通过确定性核验（首次未通过：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh）",
                     level: "ok" });
});

test("未过 (已重答仍不过) ⇒ 琥珀色 + 原因", () => {
  assert.deepEqual(groundingBadgeView({ final: BAD, first: BAD, regenerated: true }),
                   { text: "⚠ 未通过确定性核验（已重答 1 次）：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh",
                     level: "warn" });
});

test("重答调用失败 ⇒ 未过 + 失败类名", () => {
  assert.deepEqual(groundingBadgeView({ final: BAD, first: null, regenerated: false,
                                        regenerate_error: "TimeoutError" }),
                   { text: "⚠ 未通过确定性核验（重答失败：TimeoutError）：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh",
                     level: "warn" });
});

test("畸形输入 ⇒ null 或降级, 绝不抛", () => {
  for (const g of ["junk", ["a"], 42, {}, { final: null }, { final: "x" }]) {
    assert.equal(groundingBadgeView(g), null);
  }
  assert.deepEqual(groundingBadgeView({ final: { ok: false, reasons: "nope" } }),
                   { text: "⚠ 未通过确定性核验：原因未知", level: "warn" });
  // ok 必须是真 true (JSON 往返后的 "true" 不算过)
  assert.equal(groundingBadgeView({ final: { ok: "true" } }).level, "warn");
});

// ── B2: 研读包挂了、闸却没跑 ⇒ 中性徽章 (不说的话「闸没跑」与「没挂研读包」长得一样) ──

test("挂上但 grounding 缺 ⇒ 核验未运行", () => {
  assert.deepEqual(groundingBadgeView(null, { attached: true }),
                   { text: "· 确定性核验未运行", level: "neutral" });
  assert.deepEqual(groundingBadgeView(undefined, { attached: true, reason: "forced_on" }),
                   { text: "· 确定性核验未运行", level: "neutral" });
  assert.equal(groundingBadgeView(null, { attached: false }), null);
  assert.equal(groundingBadgeView(null, { attached: "true" }), null);
  assert.equal(groundingBadgeView(null, null), null);
});

// ── B3: 首轮与最终轮分开存; 分隔线标签 ──

test("分隔线标签带原因; 缺失/畸形也照画", () => {
  assert.equal(regenerateDividerLabel(BAD.reasons),
               "⟳ 首次答案未通过确定性核验：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh · 以下为重答");
  assert.ok(regenerateDividerLabel(null).includes("原因未知"));
  assert.ok(regenerateDividerLabel([1, null]).includes("原因未知"));
});

test("settleAnswer: 没重答 ⇒ content = acc, 无 firstAnswer, grounding 原样", () => {
  assert.deepEqual(settleAnswer({ acc: "A", firstAnswer: null, grounding: null }),
                   { content: "A", firstAnswer: null, grounding: null });
  // 没重答时被中断: 与本功能之前一样, 保留已生成部分
  assert.deepEqual(settleAnswer({ acc: "A", firstAnswer: null, grounding: null, interrupted: true }),
                   { content: "A", firstAnswer: null, grounding: null });
});

test("settleAnswer: 重答成功 ⇒ content = 最终轮, firstAnswer = 首轮", () => {
  const g = { final: OK, first: BAD, regenerated: true };
  assert.deepEqual(settleAnswer({ acc: "B", firstAnswer: "A", grounding: g }),
                   { content: "B", firstAnswer: "A", grounding: g });
});

test("settleAnswer: 后端报重答失败 ⇒ 还原首轮 + 带上计数闸修正", () => {
  const g = { final: BAD, first: null, regenerated: false, regenerate_error: "RuntimeError" };
  assert.deepEqual(settleAnswer({ acc: "半截", firstAnswer: "A", grounding: g, correction: "〔修正〕" }),
                   { content: "A〔修正〕", firstAnswer: null, grounding: g });
  assert.deepEqual(settleAnswer({ acc: "半截", firstAnswer: "A", grounding: g }),
                   { content: "A", firstAnswer: null, grounding: g });
});

test("settleAnswer: 重答中停止/断流 ⇒ 还原首轮, 合成「重答中断」判定 (不是「核验未运行」)", () => {
  const r = settleAnswer({ acc: "半截", firstAnswer: "A", grounding: null, interrupted: true,
                           lastVerdict: BAD });
  assert.equal(r.content, "A");
  assert.equal(r.firstAnswer, null);
  assert.deepEqual(r.grounding, { final: BAD, first: null, regenerated: false,
                                  regenerate_error: "interrupted" });
  assert.deepEqual(groundingBadgeView(r.grounding, { attached: true }),
                   { text: "⚠ 未通过确定性核验（重答中断）：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh",
                     level: "warn" });
});

test("interruptedGrounding 的形状 = 后端 GateRun.payload() 的键 (Python 测试读 GROUNDING_KEYS 对钉)", () => {
  assert.deepEqual(Object.keys(interruptedGrounding(BAD)).sort(), [...GROUNDING_KEYS].sort());
  // 没收到过判定 (极端: regenerate 之前就断了) ⇒ final 为未知原因的未过, 仍不是「未运行」
  assert.equal(groundingBadgeView(interruptedGrounding(null), { attached: true }).level, "warn");
});

test("语言未判 ⇒ 徽章加后缀", () => {
  const f = { ...OK, lang_observed: null };
  assert.equal(groundingBadgeView({ final: f, first: null, regenerated: false }).text,
               "✓ 通过确定性核验（语言未判定）");
  assert.equal(groundingBadgeView({ final: { ...BAD, lang_observed: null, reasons: ["x"] },
                                    first: null, regenerated: true }).text,
               "⚠ 未通过确定性核验（已重答 1 次）：x（语言未判定）");
});

test("时间预算不足 ⇒ 说清楚没重答的原因", () => {
  assert.equal(groundingBadgeView({ final: BAD, first: null, regenerated: false,
                                    regenerate_error: "budget" }).text,
               "⚠ 未通过确定性核验（时间不足，未重答）：一览中不存在的 OID 1 个: ITEM_Z9；答题语言 ja ≠ 问句语言 zh");
});

test("history 只取 content: 没过闸的首轮不进下一问的上下文", () => {
  const msgs = [
    { role: "user", content: "q1" },
    { role: "assistant", content: "B", firstAnswer: "A 带 ITEM_Z9", grounding: {} },
    { role: "user", content: "q2" },
  ];
  assert.deepEqual(historyFromMessages(msgs, 2, 10),
                   [{ role: "user", content: "q1" }, { role: "assistant", content: "B" }]);
  assert.deepEqual(historyFromMessages(msgs, 2, 1), [{ role: "assistant", content: "B" }]);
});

// ── ⚑ 存档行 ──

test("存档行只留 ok/regenerated/reasons", () => {
  assert.equal(groundingFlagLine({ final: BAD, first: BAD, regenerated: true }),
               `grounding: ${JSON.stringify({ ok: false, regenerated: true, reasons: BAD.reasons })}`);
  assert.equal(groundingFlagLine(null), "");
  assert.equal(groundingFlagLine({ final: null }), "");
});

globalThis.localStorage = { getItem: () => null, setItem: () => {}, removeItem: () => {} };
const { flagNote } = await import("../js/flag.js");

test("⚑ note 带 grounding 行 (在 dossier 行之后)", () => {
  const msg = { dossier: { attached: true, reason: "forced_on", sha: "abc" },
                grounding: { final: OK, first: null, regenerated: false } };
  assert.equal(flagNote("答弱了", msg),
               '答弱了\ndossier: {"attached":true,"reason":"forced_on","sha":"abc"}\n'
               + 'grounding: {"ok":true,"regenerated":false,"reasons":[]}');
  assert.equal(flagNote("x", {}), "x");
});

test("前端合成的「首轮判定未收到」存语言无关的码, 按界面语言显示 (旧存档的中文原句同样译出)", async () => {
  const { setLang } = await import("../js/i18n.js");
  const { FIRST_VERDICT_MISSING } = await import("../js/grounding.js");
  const g = interruptedGrounding(null);
  assert.deepEqual(g.final.reasons, [FIRST_VERDICT_MISSING]);
  const legacy = { final: { ok: false, reasons: ["首轮判定未收到"] }, first: null, regenerated: false,
                   regenerate_error: "interrupted" };
  try {
    for (const [l, want] of [["zh", "首轮判定未收到"], ["en", "first-round verdict not received"], ["ja", "初回の判定を受信できず"]]) {
      setLang(l);
      for (const x of [g, legacy]) {
        const text = groundingBadgeView(x, { attached: true }).text;
        assert.ok(text.endsWith(want), `${l}: ${text}`);
        if (l !== "zh") assert.ok(!/首轮/.test(text), `${l}: ${text}`);
      }
    }
  } finally { setLang("zh"); }
});

test("核验原因按 reason_codes 出三语; 不认识的 code 用兜底句; 没有 reason_codes 的老存档退回 reasons 原句", async () => {
  const { setLang } = await import("../js/i18n.js");
  const coded = { ok: false, lang_observed: "ja", reasons: ["(服务端中文句, 界面不用)"],
    reason_codes: [{ code: "empty_answer" }, { code: "unknown_oids", count: 2, oids: ["ITEM_Z9", "ITEM_Z8"] },
                   { code: "lang_mismatch", observed: "ja", expected: "zh" }, { code: "brand_new_check" }] };
  const want = {
    zh: "答案为空；一览中不存在的 OID 2 个：ITEM_Z9, ITEM_Z8；答题语言 ja ≠ 问句语言 zh；未识别的原因（brand_new_check）",
    en: "the answer is empty; 2 OID(s) not found in the item list: ITEM_Z9, ITEM_Z8; answer language ja ≠ question language zh; unrecognized reason (brand_new_check)",
    ja: "回答が空；一覧にない OID 2 件：ITEM_Z9, ITEM_Z8；回答の言語 ja ≠ 質問の言語 zh；不明な理由（brand_new_check）",
  };
  try {
    for (const [l, w] of Object.entries(want)) {
      setLang(l);
      assert.ok(groundingBadgeView({ final: coded, first: null, regenerated: false }).text.endsWith(w), l);
      assert.ok(regenerateDividerLabel(coded).includes(w), l);
    }
    setLang("en");
    // 老存档: 没有 reason_codes ⇒ reasons 原句照旧显示
    assert.ok(regenerateDividerLabel(BAD).includes("一览中不存在的 OID 1 个: ITEM_Z9"));
    assert.ok(regenerateDividerLabel(BAD.reasons).includes("ITEM_Z9"));
    // 原型链上的键不当成已知 code
    const { reasonCodeText } = await import("../js/grounding.js");
    assert.equal(reasonCodeText({ code: "toString" }), "unrecognized reason (toString)");
    assert.equal(reasonCodeText(null), "unrecognized reason (?)");
  } finally { setLang("zh"); }
});
