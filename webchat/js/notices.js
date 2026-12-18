// 拒绝 (§2.3) / 降级 (§2.4) / 剩余额度 (§2.5) 的文案 (zh + en + ja) + 降级提示的一行渲染。
// 语言: 跟界面当前语言走 (js/i18n.js, 3.4c 起可切换; 默认 zh)。
// ⚠ 界面文案有两处: 这里的三张表 (REFUSAL / CAPABILITY / REASON, 按服务端的 code 查, 中英日各一份) 和 js/i18n.js 的文案表
// (其余全部)。这里的没有搬过去, 是因为它们按 code 取、带各自的拼接逻辑; 两处都跟同一个当前语言。
// ⚠ 形状校验全在这里: 字段经 SSE / localStorage 往返到达, 一抛异常死的是整段历史渲染。
import { getLang, t } from "./i18n.js";

export function uiLang() { return getLang(); }

// 重置时刻按访客设备的时区显示 (服务端给的是 UTC 时刻)。
export const fmtTime = (iso) => {
  const d = new Date(iso);
  if (!iso || Number.isNaN(d.getTime())) return "";
  return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
};
const str = (v) => (v === undefined || v === null ? "" : String(v));

export const REFUSAL = {
  zh: {
    free_quota_exhausted: (d) => `今日免费额度已用完${d.reset ? `（${d.reset} 重置）` : ""}。可在设置中填写自己的 API key 继续提问。`,
    site_cap_reached: (d) => `本站今日的免费总额度已用完，免费提问暂停${d.reset ? `（${d.reset} 恢复）` : ""}；填写自己的 API key 仍可使用。`,
    // 同一个 code, 但这次请求用的是访客自己的 key: 用完的是「自带 key 提问的辅助调用」那一份预算 (server/quota.py 的 byok 池)。
    // 不能再劝他「填自己的 key」。
    site_cap_reached_byok: (d) => `本站今日为自带 key 提问预留的辅助调用额度（检索等）已用完${d.reset ? `，${d.reset} 恢复` : ""}。`,
    free_tier_disabled: () => "免费提问暂时关闭；填写自己的 API key 仍可使用。",
    rate_limited: (d) => `请求过于频繁，请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
    // 服务端把几种「按天」的上限也用 rate_limited 报 (自带 key 的辅助调用份额、错 key 次数), 等待时间是到下次重置的秒数:
    // 那时不说「太频繁」, 说到几点。
    daily_limit: (d) => `已达今日上限，请在 ${d.retryAt} 之后再试。`,
    byok_key_invalid: (d) => `API key 无效或无权限${d.provider ? `（${d.provider}）` : ""}。请在设置中检查或清除 key。`,
    byok_provider_error: (d) => `${d.provider ? `${d.provider} ` : "服务商"}返回错误${d.upstream ? `（HTTP ${d.upstream}）` : ""}，请稍后再试。`,
    model_not_allowed: (d) => `所选模型不可用${d.allowed ? `。可选：${d.allowed}` : ""}。`,
    custom_base_not_allowed: () => "本站不支持自定义 API 地址。",
    not_on_this_tier: (d) => `本站不提供该功能${d.feature ? `（${d.feature}）` : ""}。`,
    question_empty: () => "问题不能为空。",
    retrieval_unavailable: () => "检索服务暂时不可用，请稍后重试。",
    llm_unavailable: () => "模型服务暂时不可用，请稍后重试。",
    stream_failed: () => "生成过程中出错，请重试。",
    request_too_large: (d) => `请求过大${d.limit ? `（上限 ${d.limit} 字节）` : ""}，请缩短问题或新建对话。`,
    provider_required: () => "请在设置中选择该 API key 对应的服务商。",
    byok_key_missing: (d) => `已选择服务商${d.provider ? ` ${d.provider}` : ""}，但未填写 API key。`,
    site_busy: (d) => `当前提问人数较多，请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
    storage_full: () => "反馈记录已满，暂时无法提交。",
  },
  en: {
    free_quota_exhausted: (d) => `Today's free questions are used up${d.reset ? ` (resets at ${d.reset})` : ""}. Add your own API key in Settings to continue.`,
    site_cap_reached: (d) => `The site's free budget for today is used up, so free questions are paused${d.reset ? ` (back at ${d.reset})` : ""}; your own API key still works.`,
    site_cap_reached_byok: (d) => `Today's budget for the supporting calls (such as retrieval) behind own-key questions is used up${d.reset ? `; back at ${d.reset}` : ""}.`,
    free_tier_disabled: () => "Free questions are temporarily off; your own API key still works.",
    rate_limited: (d) => `Too many requests. Please try again${d.retry ? ` in ${d.retry} seconds` : " shortly"}.`,
    daily_limit: (d) => `Today's limit has been reached. Please try again after ${d.retryAt}.`,
    byok_key_invalid: (d) => `The API key is invalid or not authorized${d.provider ? ` (${d.provider})` : ""}. Check or clear it in Settings.`,
    byok_provider_error: (d) => `${d.provider || "The provider"} returned an error${d.upstream ? ` (HTTP ${d.upstream})` : ""}. Please try again later.`,
    model_not_allowed: (d) => `The selected model is not available${d.allowed ? `. Available models: ${d.allowed}` : ""}.`,
    custom_base_not_allowed: () => "Custom API base URLs are not supported on this site.",
    not_on_this_tier: (d) => `This feature is not available on this site${d.feature ? ` (${d.feature})` : ""}.`,
    question_empty: () => "The question must not be empty.",
    retrieval_unavailable: () => "The retrieval service is temporarily unavailable. Please try again later.",
    llm_unavailable: () => "The model service is temporarily unavailable. Please try again later.",
    stream_failed: () => "An error occurred while generating the answer. Please try again.",
    request_too_large: (d) => `The request is too large${d.limit ? ` (limit: ${d.limit} bytes)` : ""}. Shorten the question or start a new chat.`,
    provider_required: () => "In Settings, select the provider that this API key belongs to.",
    byok_key_missing: (d) => `A provider${d.provider ? ` (${d.provider})` : ""} is selected, but no API key has been entered.`,
    site_busy: (d) => `The site is busy. Please try again${d.retry ? ` in ${d.retry} seconds` : " shortly"}.`,
    storage_full: () => "The feedback log is full; flags cannot be saved at the moment.",
  },
  ja: {
    free_quota_exhausted: (d) => `本日の無料枠を使い切りました${d.reset ? `（${d.reset} にリセット）` : ""}。設定で自分の API キーを入力すると質問を続けられます。`,
    site_cap_reached: (d) => `本サイトの本日の無料予算を使い切ったため、無料の質問を停止しています${d.reset ? `（${d.reset} に再開）` : ""}。自分の API キーなら引き続き使えます。`,
    site_cap_reached_byok: (d) => `自分のキーでの質問を支える補助的な呼び出し（検索など）の本日の予算を使い切りました${d.reset ? `。${d.reset} に再開します` : ""}。`,
    free_tier_disabled: () => "無料の質問は一時的に停止しています。自分の API キーなら使えます。",
    rate_limited: (d) => `リクエストが多すぎます。${d.retry ? `${d.retry} 秒後に` : "しばらくしてから"}もう一度お試しください。`,
    daily_limit: (d) => `本日の上限に達しました。${d.retryAt} 以降にもう一度お試しください。`,
    byok_key_invalid: (d) => `API キーが無効か、権限がありません${d.provider ? `（${d.provider}）` : ""}。設定でキーを確認または削除してください。`,
    byok_provider_error: (d) => `${d.provider ? `${d.provider} ` : "プロバイダ"}がエラーを返しました${d.upstream ? `（HTTP ${d.upstream}）` : ""}。しばらくしてからもう一度お試しください。`,
    model_not_allowed: (d) => `選んだモデルは使えません${d.allowed ? `。選べるモデル：${d.allowed}` : ""}。`,
    custom_base_not_allowed: () => "本サイトでは独自の API アドレスは使えません。",
    not_on_this_tier: (d) => `本サイトではこの機能を提供していません${d.feature ? `（${d.feature}）` : ""}。`,
    question_empty: () => "質問を入力してください。",
    retrieval_unavailable: () => "検索サービスが一時的に利用できません。しばらくしてからもう一度お試しください。",
    llm_unavailable: () => "モデルのサービスが一時的に利用できません。しばらくしてからもう一度お試しください。",
    stream_failed: () => "回答の生成中にエラーが発生しました。もう一度お試しください。",
    request_too_large: (d) => `リクエストが大きすぎます${d.limit ? `（上限 ${d.limit} バイト）` : ""}。質問を短くするか、新しいチャットを始めてください。`,
    provider_required: () => "設定で、この API キーのプロバイダを選んでください。",
    byok_key_missing: (d) => `プロバイダ${d.provider ? `（${d.provider}）` : ""}を選びましたが、API キーが入力されていません。`,
    site_busy: (d) => `ただいま混み合っています。${d.retry ? `${d.retry} 秒後に` : "しばらくしてから"}もう一度お試しください。`,
    storage_full: () => "報告の記録がいっぱいのため、今は送信できません。",
  },
};

// 额度类拒绝: "重试"没用 (再发一次还是拒), 该做的是去设置里填自己的 key。
// ⚠ site_busy 不在内: 它是瞬时的 (进行中的预留占满额度), 重试按钮要留着。
export const QUOTA_CODES = new Set(["free_quota_exhausted", "site_cap_reached", "free_tier_disabled"]);
export function isQuotaRefusal(detail) {
  return !!detail && typeof detail === "object" && QUOTA_CODES.has(detail.code);
}

// 等待时间超过这么多秒的 rate_limited 不是「每分钟」那一类 (那类最多等几十秒), 是按天的上限 ⇒ 说到几点。
export const DAILY_LIMIT_MIN_S = 120;

// 同一个 code 在两种情形下要说不同的话时, 换成表里的另一条。ctx.byok = 这次请求用的是访客自己的 key。
function variant(code, d, ctx, retry) {
  if (code === "site_cap_reached" && ctx.byok) return "site_cap_reached_byok";
  if (code === "rate_limited" && Number(retry) > DAILY_LIMIT_MIN_S) return "daily_limit";
  return code;
}

// 不认识的 code: 不显示服务端的 message (它是给维护者的中文 / 英文原句, 不跟界面语言), 用兜底句带上 code 便于排查。
const REFUSAL_FALLBACK = {
  zh: (c) => (c ? `请求被拒绝（${c}）。` : "请求被拒绝。"),
  en: (c) => (c ? `The request was refused (${c}).` : "The request was refused."),
  ja: (c) => (c ? `リクエストが拒否されました（${c}）。` : "リクエストが拒否されました。"),
};

// detail = §2.3 的 {code, message, ...}。未知 code ⇒ 兜底句 (按语言, 带 code)。
// ctx (可选) = { byok: 这次请求是否用了访客自己的 key, providerLabel: 所选服务商的显示名 }: 由发请求的一方给 (js/stream.js)。
export function refusalText(detail, lang = uiLang(), retryAfter = null, ctx = null) {
  const d = detail && typeof detail === "object" ? detail : {};
  const c = ctx && typeof ctx === "object" ? ctx : {};
  const raw = typeof d.code === "string" ? d.code : "";
  const retry = str(d.retry_after_s ?? retryAfter);
  const code = variant(raw, d, c, retry);
  const table = REFUSAL[lang] || REFUSAL.zh;
  const fn = Object.prototype.hasOwnProperty.call(table, code) ? table[code] : null;
  if (!fn) return (REFUSAL_FALLBACK[lang] || REFUSAL_FALLBACK.zh)(raw);
  return fn({
    reset: fmtTime(d.reset_at),
    retry,
    retryAt: fmtTime(new Date(Date.now() + (Number(retry) || 0) * 1000).toISOString()),
    // 服务端给的是服务商的 id (qwen); 知道显示名就用显示名 (通义千问 …)
    provider: str(c.providerLabel || d.provider),
    upstream: str(d.upstream_status),
    allowed: Array.isArray(d.allowed) ? d.allowed.join(", ") : "",
    feature: str(d.feature),
    limit: str(d.limit),
  });
}

// 开流前的非 2xx 响应 → {text, detail}。detail 只在 §2.3 对象形态时非 null。
//   对象 + code   → 按表出文案
//   字符串 detail → 「服务错误 N: <detail>」(私有档未知模型 422 的旧形态)
//   其它 (FastAPI 校验错误数组 / 非 JSON) → 与 P2 前逐字相同的「服务错误 N」
export function httpErrorView(status, body, retryAfter = null, lang = uiLang(), ctx = null) {
  const det = body && typeof body === "object" ? body.detail : undefined;
  if (det && typeof det === "object" && !Array.isArray(det) && typeof det.code === "string") {
    return { text: refusalText(det, lang, retryAfter, ctx), detail: det };
  }
  // 这两条的 lang 形参只管上面按表出的文案; 「服务错误」跟界面当前语言 (t)。
  if (typeof det === "string" && det) return { text: t("err.serverDetail", { status, detail: det }), detail: null };
  return { text: t("err.server", { status }), detail: null };
}

export const CAPABILITY = {
  zh: { web_tools: "本次未联网", vision: "未附 PDF 画面", dossier_auto: "未自动载入研读包" },
  en: { web_tools: "Web search off", vision: "PDF page images not attached", dossier_auto: "Study dossier not auto-attached" },
  ja: { web_tools: "今回は Web 検索なし", vision: "PDF の画面は添付なし", dossier_auto: "スタディ資料パックの自動添付なし" },
};
export const REASON = {
  zh: { no_tool_calling: "所选模型不支持工具调用", no_vision: "所选模型不支持图像输入",
        context_too_small: "所选模型的上下文长度不足", free_tier_no_web: "免费提问不联网检索，填写自己的 API key 后可用" },
  en: { no_tool_calling: "the selected model does not support tool calling", no_vision: "the selected model does not accept images",
        context_too_small: "the selected model's context window is too small", free_tier_no_web: "free questions do not search the web; add your own API key to enable it" },
  ja: { no_tool_calling: "選んだモデルはツール呼び出しに対応していません", no_vision: "選んだモデルは画像を扱えません",
        context_too_small: "選んだモデルのコンテキストが短すぎます", free_tier_no_web: "無料の質問では Web を検索しません。自分の API キーを入力すると使えます" },
};

// 未知 capability / reason ⇒ 原值照显 (契约: 未知 reason 显示原值)。
export function downgradeLines(list, lang = uiLang()) {
  if (!Array.isArray(list)) return [];
  const caps = CAPABILITY[lang] || CAPABILITY.zh, reasons = REASON[lang] || REASON.zh;
  return list.filter((d) => d && typeof d === "object" && typeof d.capability === "string")
    .map((d) => {
      const r = typeof d.reason === "string" ? d.reason : "";
      const why = reasons[r] || r;
      return `⚠ ${caps[d.capability] || d.capability}${why ? `${lang === "en" ? ": " : "："}${why}` : ""}`;
    });
}

// 文案为空时在建任何元素之前返回 (同 renderDossierBadge): 没降级时 DOM 与 P2 前逐字节相同。
export function renderDowngrades(turn, list) {
  const old = turn.querySelector(":scope > .turn-note.downgrade");
  if (old) old.remove();   // sources 先画一次, done 汇总后覆盖
  const lines = downgradeLines(list);
  if (!lines.length) return;
  const el = document.createElement("div");
  el.className = "turn-note downgrade";
  el.textContent = lines.join(" · ");
  const meta = turn.querySelector(":scope > .turn-meta");
  if (meta) meta.insertAdjacentElement("afterend", el);
  else turn.appendChild(el);
}

// §2.5 剩余额度。缺失 / 形状坏 ⇒ null (= 不显示; 私有档无限额)。
export function quotaText(q, byokActive = false, lang = uiLang()) {
  if (!q || typeof q !== "object" || !Number.isFinite(q.free_remaining) || !Number.isFinite(q.free_per_day)) return null;
  if (byokActive || q.byok === true) {
    return { en: "Using your own API key · free quota not used", ja: "自分の API キーを使用中 · 無料枠は使いません" }[lang]
      || "正在使用自己的 API key · 不占用免费额度";
  }
  const reset = fmtTime(q.reset_at);
  // 2026-12-18 用词: 写明「剩余 / 每日上限」(剩余数/上限), 单位与说明区一致 (次 / 問 / questions);
  // 重置时刻按设备时区显示, 「每日 UTC 0 点」写在徽标的 title (quota.rules) 里。
  if (lang === "en") return `Free questions left today: ${q.free_remaining}/${q.free_per_day}${reset ? ` · resets at ${reset}` : ""}`;
  if (lang === "ja") return `本日の無料残り ${q.free_remaining}/${q.free_per_day} 問${reset ? ` · ${reset} にリセット` : ""}`;
  return `今日免费剩余 ${q.free_remaining}/${q.free_per_day} 次${reset ? ` · ${reset} 重置` : ""}`;
}
