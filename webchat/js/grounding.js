// DM2 研读包答案的确定性核验 (server/dossier_gate.py): done 事件的 `grounding` / regenerate 事件
// → 徽章文案 + 分隔线文字 + 首轮/最终轮归属 + history + ⚑ 存档行。纯文案与 DOM 分开 (同 js/dossier.js 的分工), 文案层才测得动。
//
// 后端三态:
//   键不在 / null            → 闸没跑。研读包没挂 ⇒ **什么都不画**; 研读包挂了 (index 缺 / 老后端)
//                              ⇒ 中性徽章「核验未运行」—— 不说的话它与「过了」之外的沉默分不开。
//   {final.ok:true, …}       → 过 (regenerated=true 时是重答后过, 首轮原因要说出来)。
//   {final.ok:false, …}      → 未过 (已重答仍不过 / 重答调用失败), 琥珀色 + 原因。
// 界面文案在 js/i18n.js (grounding.*), 跟界面当前语言; 原因 (reasons) 是服务端给的字, 原样显示。
// ⚠ 形状校验全在这里: onDone 是 `?? null` 零校验, 这里一抛异常死的是整段对话历史的渲染。

import { t } from "./i18n.js";

// 原因按服务端的 reason_codes ({code, 参数}) 出三语文案; 不认识的 code 用兜底句 (带上 code 便于排查)。
// 没有 reason_codes 的老存档 / 老后端: 退回 reasons 原句 (服务端当时给的中文)。
// 前端中断时自己合成的原因同样存码; 老存档里的中文原句「首轮判定未收到」一并译出。
export const FIRST_VERDICT_MISSING = "first_verdict_missing";
const LEGACY_FIRST_MISSING = "首轮判定未收到";
const str = (v) => (v == null ? "" : String(v));
const REASON_TEXT = {
  empty_answer: () => t("grounding.reason.empty_answer"),
  unknown_oids: (c) => t("grounding.reason.unknown_oids", {
    count: str(c.count ?? (Array.isArray(c.oids) ? c.oids.length : "?")),
    oids: Array.isArray(c.oids) ? c.oids.map(str).join(", ") : "" }),
  lang_mismatch: (c) => t("grounding.reason.lang_mismatch", { observed: str(c.observed) || "?", expected: str(c.expected) || "?" }),
  [FIRST_VERDICT_MISSING]: () => t("grounding.reasonFirstMissing"),
};

export function reasonCodeText(c) {
  const code = c && typeof c === "object" && typeof c.code === "string" ? c.code : "";
  const fn = Object.prototype.hasOwnProperty.call(REASON_TEXT, code) ? REASON_TEXT[code] : null;
  return fn ? fn(c) : t("grounding.reason.other", { code: code || "?" });
}

function reasonsText(result) {
  const codes = result && Array.isArray(result.reason_codes) ? result.reason_codes : [];
  if (codes.length) return codes.map(reasonCodeText).join(t("grounding.reasonSep"));
  const rs = result && Array.isArray(result.reasons)
    ? result.reasons.filter((r) => typeof r === "string" && r)
      .map((r) => (r === FIRST_VERDICT_MISSING || r === LEGACY_FIRST_MISSING ? t("grounding.reasonFirstMissing") : r))
    : [];
  return rs.length ? rs.join(t("grounding.reasonSep")) : t("grounding.reasonUnknown");
}

export function groundingBadgeView(g, dossier) {
  if (g == null) {
    return dossier && dossier.attached === true
      ? { text: t("grounding.notRun"), level: "neutral" } : null;
  }
  if (typeof g !== "object" || Array.isArray(g)) return null;
  const f = g.final;
  if (!f || typeof f !== "object" || Array.isArray(f)) return null;
  // 全等 true: 值经 JSON 往返 (localStorage / SSE) 到达, 字符串 "true" 不算过。
  // 正文太短, 语言没判 (后端 lang_observed=null): 说出来, 否则「过」看起来包含了语言核验。
  const langNote = f.lang_observed === null ? t("grounding.langUnknown") : "";
  if (f.ok === true) {
    if (g.regenerated === true) {
      return { text: t("grounding.passedAfterRegen", { reasons: reasonsText(g.first), lang: langNote }), level: "ok" };
    }
    return { text: t("grounding.passed", { lang: langNote }), level: "ok" };
  }
  let note = "";
  if (g.regenerated === true) note = t("grounding.noteRegenerated");
  else if (g.regenerate_error === "interrupted") note = t("grounding.noteInterrupted");
  else if (g.regenerate_error === "budget") note = t("grounding.noteBudget");
  else if (typeof g.regenerate_error === "string" && g.regenerate_error) {
    note = t("grounding.noteRegenFailed", { error: g.regenerate_error });
  }
  return { text: t("grounding.failed", { note, reasons: reasonsText(f), lang: langNote }), level: "warn" };
}

// 后端 GateRun.payload() 的键 (重答失败时的完整形状)。前端中断时自己合成同形状的 grounding;
// tests/test_router_dossier_gate.py 读这一行与后端对钉, 两边改一边就红。
export const GROUNDING_KEYS = ["final", "first", "regenerated", "regenerate_error"];

// 重答中途用户停止 / 断流: done 永远不来。首轮已判过 (grounding 事件), 以它为 final 合成与后端
// 重答失败同形状的 payload —— 存档与徽章都得说「未过 + 重答中断」, 不能退成「核验未运行」。
export function interruptedGrounding(lastVerdict) {
  const final = lastVerdict && typeof lastVerdict === "object" && !Array.isArray(lastVerdict)
    ? lastVerdict : { ok: false, reasons: [FIRST_VERDICT_MISSING], reason_codes: [{ code: FIRST_VERDICT_MISSING }] };
  return { final, first: null, regenerated: false, regenerate_error: "interrupted" };
}

// 首轮与最终轮之间那条可见分隔线的文字。首轮折叠在线上方 (render.js renderFirstAnswer)。
// result = 首轮判定 ({reasons, reason_codes}); 老调用方给的是 reasons 数组, 照收。
export function regenerateDividerLabel(result) {
  const r = Array.isArray(result) ? { reasons: result } : result;
  return t("grounding.divider", { reasons: reasonsText(r) });
}

// 流结束时, 哪一篇算「这条消息的答案」(content, 也是下一问 history 唯一会带上的东西):
//   没重答            → acc;
//   重答完成          → acc (最终轮), 首轮另存 firstAnswer (折叠展示, 不进 history);
//   后端报重答失败    → 半截的重答不作数, content 还原成首轮 + 计数闸修正 (done.counting_correction);
//   重答中停止 / 断流 → 同上还原首轮, grounding 用 interruptedGrounding(最后一份判定) 合成。
// ⚠ 后两种里未过核验的首轮会进 history —— 它是唯一可用的答案, 带琥珀徽章, 属有意 (spec §3)。
export function settleAnswer({ acc, firstAnswer, grounding, interrupted = false,
                               lastVerdict = null, correction = "" }) {
  if (firstAnswer == null) return { content: acc, firstAnswer: null, grounding };
  const backendFailed = grounding && typeof grounding === "object"
    && typeof grounding.regenerate_error === "string" && grounding.regenerate_error;
  if (backendFailed) {
    return { content: firstAnswer + (typeof correction === "string" ? correction : ""),
             firstAnswer: null, grounding };
  }
  if (interrupted) {
    return { content: firstAnswer, firstAnswer: null, grounding: interruptedGrounding(lastVerdict) };
  }
  return { content: acc, firstAnswer, grounding };
}

// 下一问的 history: 当前问题之前的消息, 只取 role + content —— firstAnswer (没过闸的首轮, 可能带
// 捏造 OID) 绝不进模型上下文。
export function historyFromMessages(messages, lastUserIdx, maxTurns) {
  return messages.slice(0, lastUserIdx)
    .filter((m) => m.role === "user" || m.role === "assistant")
    .slice(-maxTurns)
    .map((m) => ({ role: m.role, content: m.content }));
}

// ⚑ note 行。只留 ok / regenerated / reasons (服务端原句, 给维护者看) —— note 有 2000 上限, 额度优先留给用户原话。
export function groundingFlagLine(g) {
  if (!g || typeof g !== "object" || Array.isArray(g)) return "";
  const f = g.final;
  if (!f || typeof f !== "object" || Array.isArray(f)) return "";
  return `grounding: ${JSON.stringify({ ok: f.ok, regenerated: g.regenerated, reasons: f.reasons })}`;
}

// ⚠ 文案为 null 时在建任何元素之前就返回 (同 renderDossierBadge): 闸没跑时 DOM 一个空 div 都不留。
export function renderGroundingBadge(turn, g, dossier) {
  const old = turn.querySelector(":scope > .grounding-badge");
  if (old) old.remove();   // 历史重绘 + onDone 各调一次
  const view = groundingBadgeView(g, dossier);
  if (!view) return;
  const el = document.createElement("div");
  el.className = `grounding-badge ${view.level}`;
  el.title = t("grounding.title");
  el.textContent = view.text;
  // 紧跟研读包徽章 (说的是同一件事的成色); 没有就挂在 .turn-meta 之后。
  const anchor = turn.querySelector(":scope > .dossier-badge") || turn.querySelector(":scope > .turn-meta");
  if (anchor) anchor.insertAdjacentElement("afterend", el);
  else turn.appendChild(el);
}
