// 入口: 事件绑定 + 生成流程编排。渲染在 render.js, 存储在 store.js。
import { store, save, current, newConversation, deleteConversation, renameConversation,
         prefs, savePrefs, modelLabelById, HISTORY_TURNS } from "./js/store.js";
import { renderSidebar, renderMessages, messageEl, finalizeBubble, appendErr, appendRetry,
         attachTools, setSources, renderWebStatus, renderModelBadge, refreshModelBadgeLabels,
         renderContinuation, renderPdfPages, renderFirstAnswer, setSourcesOpenByDefault, renderSideFoot,
         onToolCallUI, onToolResultUI } from "./js/render.js";
import { renderMarkdown } from "./js/markdown.js";
import { streamAsk } from "./js/stream.js";
import { renderDossierBadge } from "./js/dossier.js";
import { renderGroundingBadge, settleAnswer, historyFromMessages } from "./js/grounding.js";
import { $, initScrollFollow, initSettings, initSidebar, selectedCorpus, webEnabled,
         dossierMode, autoGrow } from "./js/ui.js";
import { normalizeInfo, validQuota, byokRequest, webState, loadKey, saveKey, clearKey,
         loadSelection, saveSelection, requestModel } from "./js/byok.js";
import { quotaText, renderDowngrades, isQuotaRefusal, refusalText } from "./js/notices.js";
import { t, initLang, chooseLang, getLang, langChoice, applyStatic, LANG_NAMES } from "./js/i18n.js";
import { savedTheme, chooseTheme, applyTheme, THEMES } from "./js/theme.js";
import { aboutSections, initAbout } from "./js/about.js";

// 界面语言先定下来再画第一帧 (规则只看用户的选择和浏览器语言, 与档位无关; 见 js/i18n.js pickLang)。
initLang();
applyStatic();
applyTheme(savedTheme());   // 首帧已由 js/theme-boot.js 定好; 这里再对一次 (同一个键)

// ── 渲染回调 (侧栏/消息需要的动作) ──
const sidebarHandlers = {
  onSelect: (id) => { store.currentId = id; save(); paintAll(); sidebarUI.closeIfDrawer(); },
  onDelete: (id) => {
    // 删的正是在途那条 ⇒ 先掐流: 落点马上要被丢掉, 让 LLM 继续吐完只是白烧 token。
    if (busy && id === store.currentId) stop();
    deleteConversation(id);
    // 删到一条不剩 ⇒ 补一个空会话, 否则右边是块什么都没有的白板 (与启动时同一条规则)。
    if (!store.conversations.length) newConversation();
    paintAll();
  },
  onRename: (id, title) => { if (renameConversation(id, title)) renderSidebar(sidebarHandlers); },
};
const messageHandlers = {
  onPickExample: (q) => send(q),
  onRetry: (c) => retry(c),
  // 公开档的空状态多四段说明 (js/about.js publicNotes); 私有档 / 档位还没拿到 ⇒ null ⇒ 空状态与 3.4c 之前相同。
  get publicView() {
    return tierView.tier === "public" ? { quota: quotaState, onAbout: () => about.open() } : null;
  },
};
function paintAll() { renderSidebar(sidebarHandlers); renderMessages(messageHandlers); }

const scroller = initScrollFollow($("messages"), $("to-bottom"));

// ── 发送 / 停止 / 重试 ──
let busy = false;
let currentAbort = null; // AbortController for the in-flight stream

function setSending(on) {
  const b = $("send");
  b.classList.toggle("stop", on);
  b.title = on ? t("send.stopTitle") : t("send.title"); b.setAttribute("aria-label", on ? t("send.stopAria") : t("send.aria"));
  b.disabled = false; // stay clickable while streaming so it can Stop
  $("show-citations").disabled = on; // 生成中切换会触发整体重渲染, 抹掉在途气泡 (spec §5)
  $("lang-btn").disabled = on;       // 同上: 换语言也要整体重画
  if (on) langMenu.close();   // 菜单开着时开始生成 (键盘回车发送): 收起, 免得留下一排点不动的选项
}
function stop() { if (currentAbort) currentAbort.abort(); }

async function send(text) {
  if (busy || !text.trim()) return;
  const c = current();
  c.messages.push({ role: "user", content: text });
  if (c.messages.length === 1) c.title = text.slice(0, 30);
  save(); paintAll();
  scroller.follow();
  await runGeneration(c);
}

// Re-run generation for the conversation's last user message (drops any failed/partial
// assistant turn first), without appending a duplicate user message.
function retry(c) {
  if (busy) return;
  while (c.messages.length && c.messages[c.messages.length - 1].role === "assistant") {
    c.messages.pop();
  }
  save(); renderMessages(messageHandlers);
  if (c.messages.some((m) => m.role === "user")) runGeneration(c);
}

async function runGeneration(c) {
  const lastUserIdx = c.messages.map((m) => m.role).lastIndexOf("user");
  if (lastUserIdx === -1) return;
  const text = c.messages[lastUserIdx].content;
  busy = true; setSending(true);

  const box = $("messages");
  const turn = messageEl({ role: "assistant", content: "" });
  box.appendChild(turn); scroller.scrollToBottom();
  const bubble = turn.querySelector(":scope > .bubble");

  // History = everything BEFORE the current question (excludes the last user msg), capped.
  // 只取 content: 答案闸重答过的消息, 没过核验的首轮存在 firstAnswer, 不进模型上下文。
  const history = historyFromMessages(c.messages, lastUserIdx, HISTORY_TURNS);

  let acc = "";
  let gotSources = null;
  let gotRouted = null;
  let gotWebStatus = null;
  let gotWebSearchesOk = null;
  let gotModelId = null;
  let gotVerified = null;
  let gotModelsUsed = null;
  let gotFellBack = null;
  let gotContinueRounds = null;
  let gotTruncated = null;
  let gotPdfPages = null;
  let gotPdfTrigger = null;
  let gotDossier = null;
  let gotGrounding = null;
  let gotDowngrades = null;  // P2 §2.4: sources 先给一份, done 汇总后覆盖
  let firstAnswer = null;    // 答案闸 regenerate 时的首轮原文 (acc 随后从空开始装最终轮)
  let regenReasons = null;
  let lastVerdict = null;    // 最后一份 grounding 事件 (中断时合成「重答中断」判定用)
  let countFix = "";         // done.counting_correction: 重答失败还原首轮时要拼回去的计数闸修正
  let saved = false;
  let savedMsg = null;

  // ── 流式渲染: rAF 节流, 每帧最多一次全量 markdown 解析 (spec §4) ──
  // 旧版流中只 textContent 追加、done 后才渲染 —— 用户全程看裸 md 语法。全量重解析在
  // < 10 KB 文本上单次 < 2 ms, 不做增量 diff (YAGNI)。高亮只在 finalize 时跑一次 (流中会闪)。
  let dirty = false, rafId = 0;
  const paint = () => {
    rafId = 0;
    if (!dirty) return;
    dirty = false;
    try {
      bubble.innerHTML = renderMarkdown(acc, { streaming: true, showCitations: prefs.showCitations });
    } catch (_) {
      bubble.textContent = acc; // marked 理论上不抛; 真抛了也不能让流断掉
    }
    if (scroller.isFollowing()) scroller.scrollToBottom();
  };
  const renderFinal = (content) => {
    if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
    dirty = false;
    finalizeBubble(bubble, content);
    if (scroller.isFollowing()) scroller.scrollToBottom();
  };
  const persist = (content) => {
    if (saved) return;
    saved = true;
    savedMsg = { role: "assistant", content, sources: gotSources || [], routedCorpus: gotRouted,
                 webStatus: gotWebStatus, webSearchesOk: gotWebSearchesOk,
                 modelId: gotModelId, verified: gotVerified,
                 // 产物自证 (spec §6 / 2026-09-02 R5): 回退这件事必须活过刷新, 否则
                 // 存档里一条 DeepSeek 答的消息与 Opus 5 答的长得一模一样。
                 modelsUsed: gotModelsUsed, fellBack: gotFellBack,
                 // 同上: 被截断这件事必须活过刷新, 否则存档里半句话的答案与完整答案一样。
                 continueRounds: gotContinueRounds, truncated: gotTruncated,
                 // 同上 (C2R I2-4): 答案里「画面目視判読 p.NN」指的是哪几页, 只有这里记着;
                 // 不落盘的话刷新后那句出处就成了无从核对的孤证, ⚑ 也带不上页码上下文。
                 pdfPages: gotPdfPages, pdfTrigger: gotPdfTrigger,
                 // 第五次同一个坑 (DM2): 一条"整段吃了研读包"的答案与一条普通检索答案在
                 // 存档里必须长得不一样 —— 吃的是哪一版 (sha) 也只有这里记着。
                 dossier: gotDossier,
                 // 第六次: 研读包答案过没过确定性核验、重答过没有 (DM2 答案闸)。
                 grounding: gotGrounding,
                 // content 是最终轮; 没过核验的首轮单独存, 折叠展示且不进 history。
                 firstAnswer,
                 // P2 §2.4 降级 (没联网 / 没看图 …) 也得活过刷新; 没降级时键都不加 ⇒ 存档形状与改前一致。
                 ...(gotDowngrades ? { downgrades: gotDowngrades } : {}) };
    c.messages.push(savedMsg);
    save(); renderSidebar(sidebarHandlers);
  };
  // 流结束时定下「这条消息的答案」: 重答失败 / 被中断 ⇒ 半截重答不作数, 还原首轮 (settleAnswer)。
  const settle = (interrupted) => {
    const r = settleAnswer({ acc, firstAnswer, grounding: gotGrounding, interrupted, lastVerdict,
                             correction: countFix });
    firstAnswer = r.firstAnswer;
    if (r.grounding !== gotGrounding) {   // 重答中断: 未过核验的首轮以「重答中断」琥珀徽章存档
      gotGrounding = r.grounding;
      renderGroundingBadge(turn, gotGrounding, gotDossier);
    }
    renderFirstAnswer(turn, firstAnswer, regenReasons);
    return r.content;
  };
  // rctx = stream.js 给的 { byok }: **这次请求**是否用了访客自己的 key (发请求那一刻定的)。文案也按它选, 两边同一个来源:
  // 请求在途时访客改了设置, 按钮和文案也不会对不上。没给 (连接中断 / 停止 这些本地情形) 时不是额度类拒绝, 用不到。
  const fail = (msg, detail, rctx) => {
    appendErr(bubble, msg);
    // 额度类拒绝: 不给"重试" (照样被拒), 给"去设置填 key"。
    if (!isQuotaRefusal(detail)) appendRetry(turn, () => retry(c));
    // 这次请求已经在用自己的 key (被拒的是自带 key 那一份预算): 不再劝他去填 key。
    else if (tierView.providers.length && !(rctx && rctx.byok)) appendOpenSettings(turn);
  };

  const ctrl = new AbortController();
  currentAbort = ctrl;
  try {
    await streamAsk({ question: text, history, corpus: selectedCorpus(), web: webEnabled(),
                      model: requestModel(tierView, $("model-select").value), dossier: dossierMode(),
                      byok: currentByok() }, {
      // sources 事件先到 (done 之前), 研读包信息两处都发 —— 先收下这份, done 再覆盖:
      // 流被中断 (停止 / 连接断) 时 done 永远不来, 但答案已经吃过研读包了, 存档得说得出来。
      onSources: (s, routed, ev) => { gotSources = s; gotRouted = routed;
                                      gotDossier = (ev || {}).dossier ?? null;
                                      gotDowngrades = (ev || {}).downgrades ?? null;
                                      setSources(turn, s, routed);
                                      renderDowngrades(turn, gotDowngrades); },
      onToken: (tok) => { acc += tok; dirty = true; if (!rafId) rafId = requestAnimationFrame(paint); },
      onToolCall: (d) => onToolCallUI(turn, d),
      onToolResult: (d) => onToolResultUI(turn, d),
      // 自动续写是服务端行为, 正文照旧从 token 事件流进同一个气泡 ⇒ 流中不画任何东西。
      // 留一条 debug 日志是为了排障时能看出"这条答案续写过", 而不是靠猜。
      onContinue: (d) => console.debug("auto-continue round", (d || {}).round),
      // 研读包答案闸: 每轮一个结论。记下最后一份 (重答中断时以它合成「重答中断」判定); 徽章等 done 汇总再画。
      onGrounding: (d) => { lastVerdict = d; console.debug("dossier grounding", d); },
      // 首轮已流完且没过核验: 挪进折叠区 + 分隔线, 气泡从空开始接第二轮。
      onRegenerate: (d) => { firstAnswer = acc; regenReasons = (d || {}).grounding ?? ((d || {}).reasons ? { reasons: d.reasons } : null); acc = "";
                             renderFirstAnswer(turn, firstAnswer, regenReasons);
                             dirty = true; if (!rafId) rafId = requestAnimationFrame(paint); },
      onDone: (data) => {
        gotWebStatus = (data || {}).web_status; gotWebSearchesOk = (data || {}).web_searches_ok;
        // ?? 只在 null/undefined 时取右值, false 会原样保留 —— 与 renderModelBadge 的
        // 三态语义 (spec §6) 保持一致: verified 缺失时按"未知"收, 不会误当成 false。
        gotModelId = (data || {}).model_id ?? null;
        gotVerified = (data || {}).verified ?? null;
        // 同一条 ?? 的理由: fell_back 的 false 是**确证没回退**, 不能被当成缺失塌成 null。
        // ⚠ 这两个字段原样收下、不做形状校验 —— 形状由 modelBadgeText 的 Array.isArray
        // 挡 (后端发个裸串就能让整段历史渲染不出来, 见那里的注释)。
        gotModelsUsed = (data || {}).models_used ?? null;
        gotFellBack = (data || {}).fell_back ?? null;
        renderWebStatus(turn, gotWebStatus, gotWebSearchesOk);
        gotContinueRounds = (data || {}).continue_rounds ?? null;
        gotTruncated = (data || {}).truncated ?? null;
        // C2R 画面 PDF 旁路: 两个字段同源同义, `?? null` 的理由同上 —— 但这里 null 与
        // 空数组**不能**混同 ("通道没动" vs "触发了却一页都没画出来", 后端 M4 裁定)。
        gotPdfPages = (data || {}).pdf_pages ?? null;
        gotPdfTrigger = (data || {}).pdf_trigger ?? null;
        // `?? gotDossier` 而不是 `?? null`: 老后端的 done 事件没这个键, 塌成 null 会把
        // sources 事件里已经收到的那份抹掉 (前端先于 Python 重启上线是常态)。
        gotDossier = (data || {}).dossier ?? gotDossier;
        // 研读包没挂时 done 里没有这个键 ⇒ null ⇒ 徽章不画。
        gotGrounding = (data || {}).grounding ?? null;
        countFix = (data || {}).counting_correction ?? "";
        // `?? gotDowngrades`: 同 dossier 的理由 —— 老后端 done 没这个键时不抹掉 sources 那份。
        gotDowngrades = (data || {}).downgrades ?? gotDowngrades;
        renderDowngrades(turn, gotDowngrades);
        if (validQuota((data || {}).quota)) setQuota(data.quota);
        renderModelBadge(turn, gotModelId, gotVerified, gotModelsUsed, gotFellBack);
        renderContinuation(turn, gotContinueRounds, gotTruncated);
        renderPdfPages(turn, gotPdfPages, gotPdfTrigger);
        renderDossierBadge(turn, gotDossier);
        renderGroundingBadge(turn, gotGrounding, gotDossier);
        const settled = settle(false);
        const content = settled.trim() ? settled : t("answer.empty"); renderFinal(content); persist(content);
      },
      onError: (msg, detail, rctx) => {
        // 免费题用完 (§2.3): 额度徽章跟着归零, 不必等下一次 /api/info。
        if (detail && detail.code === "free_quota_exhausted" && quotaState) {
          setQuota({ ...quotaState, free_remaining: 0, reset_at: detail.reset_at ?? quotaState.reset_at });
        }
        const kept = settle(true); if (kept) { renderFinal(kept); persist(kept); } fail(msg, detail, rctx);
      },
      // 干净 EOF 但无 done/error: 内容已在屏上, 落盘防刷新丢失 (规则 D HIGH 修复)。
      onClose: () => { const kept = settle(true); if (kept) { renderFinal(kept); persist(kept); fail(t("err.interruptedKept")); } else fail(t("err.interrupted")); },
      // 用户点「停止」: 保留已生成部分, 不报错样式, 给重试入口。
      onAbort: () => { const kept = settle(true); if (kept) { renderFinal(kept); persist(kept); } fail(t("err.stopped")); },
      signal: ctrl.signal,
    });
  } finally {
    busy = false; setSending(false); currentAbort = null;
    // attach the tools (复制 / ⚑) once the answer is final + persisted (skip if nothing saved)
    if (savedMsg) attachTools(turn, text, savedMsg);
  }
}

// ── topbar/设置: 显示后端真实 default_model + 联邦开关 + 模型下拉 (读 /api/info) ──
async function loadModelName() {
  try {
    const r = await fetch("/api/info");
    if (!r.ok) return; // not logged in / info unavailable -> keep static label, 选择器保持隐藏
    const info = await r.json();
    const m = (info.default_model || "").split("/").pop();
    const tm = $("topbar-model");
    if (m) { tm.dataset.defaultModel = m; tm.textContent = m; }
    // 联邦未构建时后端会静默忽略 corpus, 别留个无效控件在界面上
    $("scope").hidden = !info.federation;
    // 下拉从 /api/info 的模型表渲染 —— 与 Router 组同源, 故不可能提供后端没有的模型。
    const sel = $("model-select");
    (info.selectable_models || []).forEach((m) => {
      const o = document.createElement("option");
      o.value = m.id;
      // 未验证的在文字上标出来: 用户选之前就该看见, 而不是选完才知道
      o.dataset.label = m.label;
      o.dataset.verified = String(m.verified);
      o.textContent = modelOptionText(o);
      sel.appendChild(o);
      modelLabelById[m.id] = m.label; // 供 renderModelBadge 查表, 把历史消息里的原始 id 换成人话
    });
    // 刷新保留 —— 终审 I-E (联网状态过不了刷新) 的同款, 不重犯
    const saved = localStorage.getItem("sdtm_model");
    if (saved && [...sel.options].some((o) => o.value === saved)) sel.value = saved;
    const syncWarning = () => {
      const o = sel.selectedOptions[0];
      // 公开档 (2026-12 换皮): 输入框下不常驻; 「未验证」落在下拉选项文字和每条回答的模型徽标上 (proposal §2.3)。
      $("model-warning").hidden = !o || o.dataset.verified === "true" || tierView.tier === "public";
      $("model-warning").textContent = t("model.warning");
      if (o) tm.textContent = modelLabelById[o.value] || o.value; // 顶栏显示当前所选模型
    };
    sel.addEventListener("change", () => {
      localStorage.setItem("sdtm_model", sel.value);
      syncWarning();
    });
    syncWarning();
    syncServerModelUI = syncWarning;   // BYOK 关掉时还原顶栏 / 警告 (refreshTierUI)
    refreshModelBadgeLabels(); // 原地补字, 不重建 #messages (理由见函数注释)
    // 空状态的示例卡依赖 federation 才知道要不要显示 ST01 那张; 只在空会话时重画
    const c = store.conversations.find((x) => x.id === store.currentId);
    if (c && !c.messages.length && !busy) renderMessages(messageHandlers);
    // P2 新增的一切放在既有逻辑**之后**、单独兜底: 这里抛了也不能拖垮上面的模型表 / 徽章补字。
    try { applyTierInfo(info); } catch (e) { console.debug("tier info", e); }
  } catch (_) {}
}

// 下拉里一项的文字, 跟界面语言。标「未验证」的条件: verified 不是布尔 true (与下面 syncWarning 同一个判据;
// 3.4c 之前这里写的是真值判断 `m.verified ? …`, 服务端发的一直是布尔值, 两种写法在布尔值上等价)。
function modelOptionText(o) {
  const label = o.dataset.label || o.value;
  return o.dataset.verified === "true" ? label : t("model.unverifiedOption", { label });
}

// ── 3.4c: 界面语言 / 关于 (2026-12 第二轮: 中 / 英 / 日 + 跟随系统) ──
// 换语言 = 静态文字重填 + 所有由 JS 生成的文字重画。生成中不许换 (语言按钮此时是 disabled): 重画会抹掉在途气泡。
// 语言钮显示当前语言的名字 (用那种语言自己的文字写, 并标上 lang, 读屏按对的发音读); 菜单里打勾的是用户的选择 (没选过 = 跟随系统)。
const LANG_OPTS = [["lang-opt-auto", "auto"], ["lang-opt-zh", "zh"], ["lang-opt-en", "en"], ["lang-opt-ja", "ja"]];
const LANG_SHORT = { zh: "ZH", en: "EN", ja: "JA" };   // 窄屏只显示代码 (与菜单里的代码一致)
function syncLangBtn() {
  const l = getLang(), btn = $("lang-btn");
  $("lang-name").textContent = LANG_NAMES[l];
  $("lang-name").setAttribute("lang", l);
  $("lang-short").textContent = LANG_SHORT[l];
  btn.setAttribute("aria-label", `${t("lang.label")}: ${LANG_NAMES[l]}`);
  const choice = langChoice();
  for (const [id, v] of LANG_OPTS) $(id).setAttribute("aria-pressed", String(v === choice));
}
function syncThemeBtns(choice) {
  for (const v of THEMES) $(`theme-${v}`).setAttribute("aria-pressed", String(v === choice));
}
function applyLang() {
  applyStatic();
  syncLangBtn();
  [...($("model-select").options || [])].forEach((o) => { o.textContent = modelOptionText(o); });
  setSending(busy);
  refreshTierUI();
  renderSideFoot(tierView.tier === "public");
  if (!busy) paintAll();
  about.refresh();
}
const about = initAbout({
  modal: $("about"), body: $("about-body"), closeBtn: $("about-close"), inertRoot: $("app"),
  build: () => aboutSections({
    view: tierView, quota: quotaState, federation: !$("scope").hidden,
    modelLabels: tierView.selectable.map((id) => modelLabelById[id] || id),
  }),
});

// ── P2: 实例档位 / BYOK / 剩余额度 (契约 docs/design/P2_request_context.md §2) ──
// /api/info 缺 tier/providers/quota/web_search 时 (私有档 / 旧服务端) 界面与 P2 前一致。
let tierView = normalizeInfo(null);
let quotaState = null;
let syncServerModelUI = () => {};

function currentByok() {
  const sel = loadSelection();
  return byokRequest(tierView, sel, loadKey(sel.provider));
}
function appendOpenSettings(turn) {
  const btn = document.createElement("button");
  btn.type = "button"; btn.className = "retry open-settings"; btn.textContent = t("byok.openSettings");
  btn.onclick = (e) => {
    if (e && e.stopPropagation) e.stopPropagation();   // 否则冒泡到 document 的"点外面关面板"
    $("settings-panel").hidden = false; $("settings-btn").setAttribute("aria-expanded", "true");
  };
  turn.appendChild(btn);
}
function setQuota(q) {
  quotaState = validQuota(q) ? q : null;
  const byok = !!currentByok();
  const el = $("quota-badge"), text = quotaText(quotaState, byok);
  el.hidden = !text; el.textContent = text || "";
  // 用自己的 key 时徽标不显示重置时刻 ⇒ title 也不提「徽标显示的时刻」(quota.rulesByok)。
  const ownKey = byok || (quotaState && quotaState.byok === true);
  el.setAttribute("data-i18n-title", ownKey ? "quota.rulesByok" : "quota.rules");
  el.title = ownKey ? t("quota.rulesByok") : t("quota.rules");
  // 今日免费题已用完、又没在用自己的 key: 输入框下常驻一行 (不必等发一题被拒才知道)。文案与拒绝时的那句同一条。
  const out = !!quotaState && tierView.tier === "public" && !byok && quotaState.free_remaining <= 0;
  const note = $("quota-note");
  note.hidden = !out;
  note.textContent = out ? refusalText({ code: "free_quota_exhausted", reset_at: quotaState.reset_at }) : "";
  el.classList.toggle("exhausted", out);
}
function refreshTierUI() {
  const byok = currentByok();
  const w = webState(tierView, !!byok);
  const web = $("scope-web"), opt = $("web-opt");
  opt.hidden = !w.visible;
  web.disabled = w.disabled;
  if (w.disabled) web.checked = false;
  opt.classList.toggle("disabled", w.disabled);
  opt.title = w.disabled ? t("web.titleFree") : t("web.title");
  // BYOK 时答题模型由设置面板决定, 输入框旁的本站模型下拉不生效 ⇒ 置灰, 顶栏写实际用的。
  const sel = $("model-select");
  sel.disabled = !!byok;
  if (byok) {
    $("topbar-model").textContent = `${byok.providerLabel} · ${byok.modelLabel}`;
    $("model-warning").hidden = false;   // BYOK 模型的反捏造边界未在本站验证
    $("model-warning").textContent = t("model.warningOwnKey");   // 自带 key 时是另一句 (见 i18n.js); 显示条件同上一行, 没有动
  } else syncServerModelUI();
  setQuota(quotaState);
  const st = $("byok-status"), p = loadSelection().provider;
  st.textContent = byok ? t("byok.statusOn") : (p ? t("byok.statusNoKey") : "");
  // key 的去向说明: 公开档的请求经 Cloudflare, 私有档 (实例开了自带 key 时) 不经。
  $("byok-hint").textContent = t(tierView.tier === "public" ? "byok.hintPublic" : "byok.hintPrivate");
}
function fillModels(providerId) {
  const msel = $("byok-model");
  msel.innerHTML = "";
  const p = tierView.providers.find((x) => x.id === providerId);
  (p ? p.models : []).forEach((m) => {
    const o = document.createElement("option"); o.value = m.id; o.textContent = m.label; msel.appendChild(o);
  });
  msel.disabled = !p;
  const saved = loadSelection().model;
  if (p) msel.value = p.models.some((m) => m.id === saved) ? saved : p.models[0].id;
}
function applyTierInfo(info) {
  tierView = normalizeInfo(info);
  quotaState = tierView.quota;
  const pub = tierView.tier === "public";
  // 首帧在 /api/info 回来之前画: 公开档的历史回答要按「来源默认展开」重画一次 (下面的重画条件管不到有消息的会话)。
  const sourcesChanged = setSourcesOpenByDefault(pub);
  renderSideFoot(pub);
  const section = $("byok-section");
  section.hidden = !tierView.providers.length;
  if (tierView.providers.length && !section.dataset.wired) {
    section.dataset.wired = "1";
    const psel = $("byok-provider"), msel = $("byok-model"), key = $("byok-key");
    tierView.providers.forEach((p) => {
      const o = document.createElement("option"); o.value = p.id; o.textContent = p.label; psel.appendChild(o);
    });
    const saved = loadSelection().provider;
    psel.value = tierView.providers.some((p) => p.id === saved) ? saved : "";
    fillModels(psel.value);
    key.value = loadKey(psel.value);
    key.disabled = !psel.value;
    psel.addEventListener("change", () => {
      fillModels(psel.value);
      saveSelection({ provider: psel.value, model: msel.value });
      key.value = loadKey(psel.value);   // key 绑 provider: 换家后旧 key 不显示也不发
      key.disabled = !psel.value;
      refreshTierUI();
    });
    msel.addEventListener("change", () => { saveSelection({ provider: psel.value, model: msel.value }); refreshTierUI(); });
    key.addEventListener("input", () => {
      const ok = saveKey(psel.value, key.value);
      refreshTierUI();
      if (!ok) $("byok-status").textContent = t("byok.badKey");
    });
    $("byok-clear").addEventListener("click", () => {
      clearKey(); key.value = ""; refreshTierUI();
      $("byok-status").textContent = t("byok.cleared");
    });
  }
  refreshTierUI();
  // 档位到手: 公开档的空状态要补画出来 (loadModelName 那次重画发生在 tierView 还是默认值的时候)。
  // 语言与档位无关 (2026-12 第二轮起), 这里不再重算语言。
  const c = store.conversations.find((x) => x.id === store.currentId);
  if (!busy && c && ((tierView.tier === "public" && !c.messages.length) || (sourcesChanged && c.messages.length))) renderMessages(messageHandlers);
}

// ── 事件绑定 ──
// 语言菜单: 开合同设置面板 (initSettings); 打开一个就收起另一个。
for (const [id, v] of LANG_OPTS) {
  $(id).addEventListener("click", () => {
    if (busy) return;
    langMenu.close();
    if (typeof $("lang-btn").focus === "function") $("lang-btn").focus();
    chooseLang(v);
    applyLang();
  });
}
for (const v of THEMES) $(`theme-${v}`).addEventListener("click", () => syncThemeBtns(chooseTheme(v)));
$("about-btn").addEventListener("click", () => about.open());
// 额度徽标: 点开「关于」里对应的一节 (在用自己的 key ⇒ key 那一节, 否则额度那一节)。
$("quota-badge").addEventListener("click", () => about.open(currentByok() ? "byok" : "quota"));
$("byok-more").addEventListener("click", () => {
  $("settings-panel").hidden = true; $("settings-btn").setAttribute("aria-expanded", "false");
  // 先把焦点挪到齿轮上: 关于面板关闭后要把焦点还给「打开它的东西」, 而这个链接随设置面板一起藏起来了。
  if (typeof $("settings-btn").focus === "function") $("settings-btn").focus();
  about.open("byok");
});
$("new-chat").onclick = () => { newConversation(); paintAll(); sidebarUI.closeIfDrawer(); $("input").focus(); };
$("composer").onsubmit = (e) => {
  e.preventDefault();
  if (busy) { stop(); return; } // button is in "停止" mode while streaming
  const v = $("input").value; $("input").value = ""; autoGrow($("input")); send(v);
};
$("input").addEventListener("keydown", (e) => {
  // IME 组字中 (中文拼音/日文假名等) 的回车是「上屏候选/确认」, 不能当发送。
  // isComposing 覆盖现代浏览器; keyCode===229 是组字态的传统兜底 (个别浏览器不置 isComposing)。
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) {
    e.preventDefault();
    if (busy) return; // 生成中不用 Enter 触发停止 (避免误触); 停止请点按钮
    $("composer").requestSubmit();
  }
});
$("input").addEventListener("input", (e) => autoGrow(e.target));

const settingsMenu = initSettings($("settings-btn"), $("settings-panel"));
const langMenu = initSettings($("lang-btn"), $("lang-menu"));
$("lang-btn").addEventListener("click", () => settingsMenu.close());
$("settings-btn").addEventListener("click", () => langMenu.close());
syncThemeBtns(savedTheme());
const sidebarUI = initSidebar({ sidebar: $("sidebar"), collapseBtn: $("collapse-side"), expandBtn: $("expand-side"),
                                backdrop: $("side-backdrop"), main: $("main"), prefs, savePrefs });
$("show-citations").checked = prefs.showCitations;
$("show-citations").addEventListener("change", (e) => {
  prefs.showCitations = e.target.checked; savePrefs();
  if (!busy) renderMessages(messageHandlers); // busy 时控件是 disabled 的, 到不了这里
});

// ── 启动 ──
syncLangBtn();
setSending(false);   // 发送钮的 title / aria-label 按当前语言填 (index.html 里写的是中文默认值)
if (!store.conversations.length) newConversation();
paintAll();
loadModelName();
