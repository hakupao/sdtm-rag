// DOM 渲染层: 侧栏 / 消息 / 元信息 chips / 来源 / 联网面板 / 空状态。
import { store, prefs, modelLabelById } from "./store.js";
import { renderMarkdown, highlightIn } from "./markdown.js";
import { copyText, flash, armDelete, inlineRename, $ } from "./ui.js";
import { flagButton } from "./flag.js";
import { pdfAttachView } from "./pdfpages.js";
import { renderDossierBadge } from "./dossier.js";
import { renderGroundingBadge, regenerateDividerLabel } from "./grounding.js";
import { renderDowngrades } from "./notices.js";
import { t, getLang, entry, LINKS, LANG_NAMES } from "./i18n.js";
import { AUTHOR, HOME_URL } from "./site.js";
import { publicNotes } from "./about.js";
import { sourceUrl, sourceKind, sourceDomain, sourceTitle, SOURCES_PREVIEW } from "./sources.js";

// Plan B 联邦: 库标签 (文案 corpus.* 在 i18n.js, 跟界面语言)。map 里没有的值 (null / 未知) 一律不渲染徽章 —— 联邦关时零变化。
const CORPUS_LABEL = { cdisc: () => t("corpus.cdisc"), study: () => t("corpus.study"), both: () => t("corpus.both") };
const corpusLabel = (c) => (Object.prototype.hasOwnProperty.call(CORPUS_LABEL, c) ? CORPUS_LABEL[c]() : null);

// 示例题的文案在 i18n.js (ex.1 … ex.4); 点了就按当前界面语言的那一句发出去。
const EXAMPLES = [
  { key: "ex.1", study: false },
  { key: "ex.2", study: false },
  { key: "ex.3", study: false },
  { key: "ex.4", study: true },
];

// 公开档首屏的示例题: 固定用各自的语言写 (不随界面翻译), 体现「用任何语言都可以问」。
// 文字取自文案表里同一道题的那一格 (ex.N 的 zh / en / ja), 不另写一份; 当前界面语言的那一道排第一。
const MULTI_EXAMPLES = [{ ex: "ex.1", lang: "zh" }, { ex: "ex.2", lang: "ja" }, { ex: "ex.3", lang: "en" }];
const LANG_COL = { zh: 0, en: 1, ja: 2 };
export function multiExamples(uiLang) {
  const list = MULTI_EXAMPLES.map((x) => ({ lang: x.lang, name: LANG_NAMES[x.lang], q: entry(x.ex)[LANG_COL[x.lang]] }));
  return [...list.filter((x) => x.lang === uiLang), ...list.filter((x) => x.lang !== uiLang)];
}

// 会话标题: 没起过名的会话存的是字面量「新对话」(store.js newConversation), 显示时换成当前语言。
const UNTITLED = "新对话";
function convTitle(c) { return c.title && c.title !== UNTITLED ? c.title : t("chat.untitled"); }

// ── 侧栏 ──
export function renderSidebar({ onSelect, onDelete, onRename }) {
  const ul = $("conv-list");
  ul.innerHTML = "";
  for (const c of store.conversations) {
    const li = document.createElement("li");
    if (c.id === store.currentId) li.className = "active";
    const title = document.createElement("span");
    title.className = "title";
    title.textContent = convTitle(c);
    title.title = t("chat.rename");
    // e.detail > 1 = 双击的第二/三下: 不切会话。否则第一下 onSelect → renderSidebar 重建 <li>,
    // dblclick 落在已脱离文档的 span 上 (input 建在 DOM 外, focus 无效果), 重命名静默失效。
    title.onclick = (e) => { if (e.detail > 1) return; onSelect(c.id); };
    // 没起过名的会话: 输入框里的初值是当前语言的「新对话 / New chat」。原样提交 (只是点进去又点出来) 不算改名 ——
    // 否则英文界面下会把 "New chat" 当成标题存下来, 切回中文后它就不再跟着语言变。
    title.ondblclick = (e) => { e.preventDefault(); inlineRename(title, convTitle(c), (v) => {
      if (convTitle(c) === t("chat.untitled") && String(v).trim() === t("chat.untitled")) return;
      onRename(c.id, v);
    }); };
    const del = document.createElement("button");
    del.className = "del"; del.type = "button"; del.textContent = "✕"; del.title = t("chat.delete");
    del.onclick = (e) => { e.stopPropagation(); armDelete(del, () => onDelete(c.id), { label: t("chat.deleteConfirm") }); };
    li.append(title, del);
    ul.appendChild(li);
  }
}

// ── 消息列表 ──
// publicView: 公开档时由 app.js 传 { quota, onAbout } (空状态多出四段说明); 私有档 / 档位还没拿到时不传。
export function renderMessages({ onPickExample, onRetry, publicView }) {
  const box = $("messages");
  box.innerHTML = "";
  const c = store.conversations.find((x) => x.id === store.currentId);
  if (!c) return;
  if (!c.messages.length) { box.appendChild(emptyState(onPickExample, publicView)); return; }
  let lastUserQ = "";
  for (const m of c.messages) {
    const el = messageEl(m);
    if (m.role === "user") lastUserQ = m.content;
    else if (m.role === "assistant") attachTools(el, lastUserQ, m);
    box.appendChild(el);
  }
  box.scrollTop = box.scrollHeight;
}

function emptyState(onPick, publicView) {
  const wrap = document.createElement("div");
  wrap.className = "empty";
  const h = document.createElement("h1"); h.textContent = t("app.title");
  const p = document.createElement("p");
  p.className = "lead";
  p.textContent = t("empty.lead");
  const grid = document.createElement("div"); grid.className = "examples";
  const federation = !$("scope").hidden;
  for (const ex of EXAMPLES) {
    if (ex.study && !federation) continue;
    const card = document.createElement("button");
    const q = t(ex.key);
    card.type = "button"; card.className = "example"; card.textContent = q;
    card.onclick = () => onPick(q);
    grid.appendChild(card);
  }
  // 公开档 (2026-12 第二轮, 宣传口径): 「公开演示」+ 标题 + 卖点一句 + 痛点与做法一段 + 三种语言的示例题;
  // 示例题下面是收起的额度 / key 说明, 再下面是知识库站 / GitHub / 作者。
  // 私有档只有 标题 + 一句说明 + 示例题 (DOM 与 3.4c 之前相同)。
  if (!publicView) { wrap.append(h, p, grid); return wrap; }
  wrap.classList.add("has-notes");
  const eb = document.createElement("span"); eb.className = "eyebrow"; eb.textContent = t("site.eyebrow");
  const tag = document.createElement("p"); tag.className = "tagline"; tag.textContent = t("site.tagline");
  p.textContent = t("site.lead");
  const label = document.createElement("p"); label.className = "ex-label"; label.textContent = t("site.examples");
  const multi = document.createElement("div"); multi.className = "examples multi";
  for (const ex of multiExamples(getLang())) {
    const card = document.createElement("button");
    card.type = "button"; card.className = "example"; card.setAttribute("lang", ex.lang);
    const lg = document.createElement("span"); lg.className = "ex-lang"; lg.textContent = ex.name;
    const q = document.createElement("span"); q.className = "ex-q"; q.textContent = ex.q;
    card.append(lg, q);
    card.onclick = () => onPick(ex.q);
    multi.appendChild(card);
  }
  wrap.append(eb, h, tag, p, label, multi, publicNotes(publicView), siteLinks());
  return wrap;
}

function siteLinks() {
  const row = document.createElement("p"); row.className = "site-links";
  const a = (label, href, cls) => {
    const x = document.createElement("a"); x.textContent = label; x.href = href; x.className = cls || "";
    x.target = "_blank"; x.rel = "noopener noreferrer"; return x;
  };
  const by = document.createElement("span"); by.className = "site-by";
  const byLabel = document.createElement("span"); byLabel.textContent = t("site.by");
  by.append(byLabel, a(AUTHOR.name[getLang()] || AUTHOR.name.en, AUTHOR.homepage));
  row.append(a(t("site.homeLong"), HOME_URL, "home"), a(t("site.github"), LINKS.rag), by);
  return row;
}

// 侧栏底部: 项目主页 + 作者 (只在公开档显示; 私有档保持 hidden, 界面与改版前相同)。
export function renderSideFoot(show) {
  const box = $("side-foot");
  if (!box) return;
  box.hidden = !show;
  box.textContent = "";
  if (!show) return;
  const a = (label, href, cls) => {
    const x = document.createElement("a"); x.textContent = label; x.href = href; x.className = cls || "";
    x.target = "_blank"; x.rel = "noopener noreferrer"; return x;
  };
  const lang = getLang();
  const who = document.createElement("div"); who.className = "side-author";
  const role = document.createElement("span"); role.textContent = AUTHOR.role[lang] || AUTHOR.role.en;
  const gh = a(t("site.github"), AUTHOR.github, "gh");
  who.append(a(AUTHOR.name[lang] || AUTHOR.name.en, AUTHOR.homepage, "name"), role, gh);
  box.append(a(t("site.home"), HOME_URL, "side-home"), who);
}

export function messageEl(m) {
  const turn = document.createElement("article");
  turn.className = "turn " + m.role;
  const b = document.createElement("div");
  b.className = "bubble" + (m.role === "assistant" ? " md" : "");
  if (m.role === "assistant") finalizeBubble(b, m.content);
  else b.textContent = m.content;
  turn.appendChild(b);
  // DM2 答案闸重答过: 没过核验的首轮折叠在最终答案上方, 中间一条分隔线 (content 只是最终轮)。
  if (m.role === "assistant") renderFirstAnswer(turn, m.firstAnswer, m.grounding && m.grounding.first);
  if (m.role === "assistant") {
    const meta = document.createElement("div"); meta.className = "turn-meta";
    const slot = document.createElement("div"); slot.className = "sources-slot";
    const tools = document.createElement("div"); tools.className = "turn-tools";
    turn.append(meta, slot, tools);
    setSources(turn, m.sources, m.routedCorpus);
    // 刷新/切会话后复原联网状态。不复原的话, 一个"已降级为未联网"的 KB-only 答案
    // 和正常联网答案长得一模一样 (spec §7 点名的最骗人的失败模式)。
    renderWebStatus(turn, m.webStatus, m.webSearchesOk);
    // 同一个坑, spec §6: 只做 UI 标注(下拉旁边那行提示)的话, 对话存下来后这条信息就没了。
    renderModelBadge(turn, m.modelId, m.verified, m.modelsUsed, m.fellBack);
    // 第三次同一个坑: 一条"写到上限被截断"的答案与一条完整答案在存档里必须长得不一样。
    renderContinuation(turn, m.continueRounds, m.truncated);
    // 第四次: 一条"看过画面 PDF 才答出来"的答案与纯卡片答案在存档里也必须长得不一样 ——
    // 正文里那句「画面目視判読 p.NN」指向哪几页, 只有这一行说得出来 (M3)。
    renderPdfPages(turn, m.pdfPages, m.pdfTrigger);
    // 第五次 (DM2): 一条"整段吃了研读包"的答案与一条普通检索答案在存档里也必须长得不一样;
    // 手动关掉研读包这件事同理 —— 它是答案为何变薄的唯一线索。
    renderDossierBadge(turn, m.dossier);
    // 第六次: 研读包答案过没过确定性核验 (重答过没有) 也必须活过刷新。
    renderGroundingBadge(turn, m.grounding, m.dossier);
    // 第七次 (P2 §2.4): "因模型能力不足而没联网 / 没看图"的答案也必须活过刷新。
    renderDowngrades(turn, m.downgrades);
  }
  return turn;
}

// DM2 答案闸: 没过核验的首轮 (折叠) + 分隔线, 插在最终答案气泡之前。firstAnswer 不是非空串时
// 两者都不画 (没重答 / 老存档) —— DOM 与本功能上线前相同。实时流 (onRegenerate / onDone) 与历史
// 重绘都调它, 先清掉旧的。
// firstVerdict = 首轮判定 ({reasons, reason_codes}); 数组 (老形态的 reasons) 也收。
export function renderFirstAnswer(turn, firstAnswer, firstVerdict) {
  turn.querySelectorAll(":scope > .first-answer, :scope > .regen-divider").forEach((e) => e.remove());
  if (typeof firstAnswer !== "string" || !firstAnswer) return;
  const det = document.createElement("details");
  det.className = "first-answer";
  const sum = document.createElement("summary");
  sum.textContent = t("grounding.firstAnswer");
  const body = document.createElement("div");
  body.className = "first-answer-body md";
  finalizeBubble(body, firstAnswer);
  det.append(sum, body);
  const hr = document.createElement("div");
  hr.className = "regen-divider";
  hr.textContent = regenerateDividerLabel(firstVerdict);
  const bubble = turn.querySelector(":scope > .bubble");
  turn.insertBefore(det, bubble);
  turn.insertBefore(hr, bubble);
}

// 完整渲染 (非流式): markdown + 高亮 + 代码块复制钮
export function finalizeBubble(bubble, content) {
  bubble.innerHTML = renderMarkdown(content, { streaming: false, showCitations: prefs.showCitations });
  highlightIn(bubble);
  decorateCodeBlocks(bubble);
}

function decorateCodeBlocks(bubble) {
  bubble.querySelectorAll("pre").forEach((pre) => {
    if (pre.querySelector(".code-copy")) return;
    const btn = document.createElement("button");
    btn.type = "button"; btn.className = "code-copy"; btn.textContent = t("copy");
    btn.onclick = async () => flash(btn, (await copyText(pre.querySelector("code")?.innerText ?? pre.innerText)) ? t("copied") : t("copyFailed"));
    pre.appendChild(btn);
  });
}

export function appendErr(bubble, msg) {
  const e = document.createElement("div"); e.className = "err"; e.textContent = "⚠ " + msg;
  bubble.appendChild(e);
}
export function appendRetry(turn, onClick) {
  const btn = document.createElement("button");
  btn.type = "button"; btn.className = "retry"; btn.textContent = t("retry");
  btn.onclick = onClick;
  turn.appendChild(btn);
}

// 工具条: 复制 Markdown (存档原文, 含出处) + ⚑
export function attachTools(turn, question, msgObj) {
  const tools = turn.querySelector(".turn-tools");
  if (!tools || tools.childElementCount) return;
  const copy = document.createElement("button");
  copy.type = "button"; copy.className = "tool-btn"; copy.textContent = t("copy");
  copy.onclick = async () => flash(copy, (await copyText(msgObj.content || "")) ? t("copied") : t("copyFailed"));
  tools.append(copy, flagButton(question, msgObj, tools));
}

// ── 元信息 chips ──
function chip(text, cls) {
  const s = document.createElement("span");
  s.className = "chip " + (cls || "");
  s.textContent = text;
  return s;
}
function metaBox(turn) { return turn.querySelector(":scope > .turn-meta"); }

// verified 三态不可混同 (spec §6): true 正常; false 是拿到确证的"验过且不通过";
// null (default 组不在 selectable_models 里, 没有 verified 概念) 一律显"未知",
// 绝不能落进 false 那支 (会把"没这个概念"误报成"验过且不通过")。
//
// 回退 (fellBack === true, 2026-09-02 spec §4.4) 优先于以上三态: 答案是**另一个(些)**
// 模型产的, 那么"用户选的那个验没验过"对这条消息不再成立 —— 拿 opus-5 的 verified: true
// 给一条 DeepSeek 答的消息背书, 就是终审 C-1 (⚑ 归错模型) 同族。琥珀色照挂: 回退是
// **已知的偏离**, 不是单纯的元数据缺失, 值得与"未验证模型"同级的视觉提示。
//
// modelsUsed 是**列表**: 联网多轮 / 流中途回退时一次回答可能有两个模型各写了一段,
// 只报一个就又变成半个真话了 (spec R6)。绝大多数情况长度为 1, 文案退化成单模型形态。
//
// ⚠ `fellBack === true` 用**全等**而非 truthy: 老后端不发这个字段 (StaticFiles 从工作树
// 现读 ⇒ 新前端会先于 Python 重启上线, spec §5 B1) 、老存档里也没有这个键, 两种情况都是
// undefined, 必须落回下面三态、文案与今天逐字相同。
export function modelBadgeText(modelId, verified, modelsUsed, fellBack) {
  const label = modelLabelById[modelId] || modelId;
  // ⚠ `Array.isArray` 不是洁癖: 只判 truthy + `.length` 挡不住**字符串** ("abc".length 是 3)
  // 也挡不住 array-like 对象 —— 两者都会走到 `.join` 上抛 TypeError, 而这一抛是在
  // `renderMessages` 里 ⇒ 死的不是一条徽章, 是**整段对话历史渲染不出来**。
  // 后端发回什么形状不由前端说了算 (onDone 是 `?? null`, 零形状校验), 所以这里必须自己挡。
  //
  // **容器级**契约到此为止, **元素级**的 (每个元素是非空串) 由后端保证:
  // `server/router.py` 收集处的 `if reported:` 只 append 真值串, 所以 `[null]` / `[""]`
  // 这类"说回退了却说不出回退到谁"的半个真话在生产上产不出来。
  // ⛔ 别在这里加 `filter(Boolean)` 之类的防御 —— 为不可达路径写防御, 下一个人会以为它可达。
  // 为什么容器级只需要这一个判断就够: 值必然经 JSON 往返 (localStorage / SSE), 到达时
  // 只可能是 null|bool|number|string|array|plain object 六种, `Array.isArray` 恰好把前五种
  // 全挡在外面 —— 这也是"`join` 被改写成别的东西"那类畸形同样不会抛的原因。
  if (fellBack === true && Array.isArray(modelsUsed) && modelsUsed.length) {
    return { text: t("badge.modelFellBack", { label, used: modelsUsed.join(t("list.sep")) }),
             unverified: true };
  }
  if (verified === true) return { text: t("badge.model", { label }), unverified: false };
  if (verified === false) return { text: t("badge.modelUnverified", { label }), unverified: true };
  return { text: t("badge.modelUnknown", { label }), unverified: false };
}

// 答案实际用的模型 (spec §6 产物自证)。modelId 为空 (生成中占位 / 未流完就中断 / 旧历史
// 记录没存这个字段) 时什么都不画 —— 比瞎猜一个模型名更诚实, 也避免占位阶段先画一个"未知"
// 徽章、done 后又叠一个真实徽章的重复渲染。
export function renderModelBadge(turn, modelId, verified, modelsUsed, fellBack) {
  if (!modelId) return;
  // 用户 turn 没有 .turn-meta 容器 —— 旧 app.js 靠 role !== "assistant" 分支不走到这里,
  // 拆成模块后调用方可能直接传进来, 缺容器时静默跳过而不是抛。
  const meta = metaBox(turn);
  if (!meta) return;
  const b = chip("", "model-meta");
  // 这四个值存进 dataset: /api/info 比首屏渲染慢一步是常态, label 表填好后
  // refreshModelBadgeLabels() 要能原地补字, 不能靠重建 DOM 拿到它们
  // (重建会抹掉正在生成、尚未进 c.messages 的那个气泡 —— 上一轮复审用 gate stub 复现过)。
  b.dataset.modelId = modelId;
  b.dataset.verified = String(verified); // "true" | "false" | "null"
  b.dataset.modelsUsed = JSON.stringify(modelsUsed || []);
  b.dataset.fellBack = String(fellBack);  // "true" | "false" | "null" | "undefined"(老存档)
  const { text, unverified } = modelBadgeText(modelId, verified, modelsUsed, fellBack);
  b.textContent = text;
  if (unverified) b.classList.add("unverified");
  meta.appendChild(b);
}

// loadModelName() 拿到 /api/info 的 label 表往往晚于首屏渲染, 此前画出的模型徽章只能显示
// 原始 id。这里只原地改文字, 不碰其余 DOM —— 尤其不能用 renderMessages() 整体重建: 一次
// 生成中的助手气泡是直接 appendChild 挂到 #messages 上的, 要等 onDone→persist() 之后才会
// 进 c.messages, 这个窗口内重建会把它整个抹掉(复审用 gate 住 /api/info + 卡流复现过)。
export function refreshModelBadgeLabels() {
  document.querySelectorAll(".model-meta").forEach((b) => {
    const modelId = b.dataset.modelId;
    if (!modelId) return;
    const verified = b.dataset.verified === "true" ? true : b.dataset.verified === "false" ? false : null;
    // 显式三路比较, 不用 truthy —— dataset 里存的是字符串, "false" 是 truthy 的
    const fellBack = b.dataset.fellBack === "true" ? true : b.dataset.fellBack === "false" ? false : null;
    let modelsUsed = [];
    // 坏数据不该让整条历史渲染崩掉 —— 拿不到就当"没有这个信息", 退回非回退文案
    try { modelsUsed = JSON.parse(b.dataset.modelsUsed || "[]"); } catch (_) { modelsUsed = []; }
    b.textContent = modelBadgeText(modelId, verified, modelsUsed, fellBack).text;
  });
}

// ── 输出触顶自动续写 (2026-09-08) ──
//
// 后端在模型报"被输出上限切断"时会自动回灌原文让它接着写, 所以正文本身是连续的, 用户
// **不需要**看到中间换过几次 API 调用。这里只呈现两件与答案成色有关的事:
//   continueRounds > 0 且没触顶 → 一枚安静的 chip (信息, 不是警告: 答案是完整的)
//   truncated === true          → 琥珀色警告行 (答案**可能不完整**, 这是必须说的)
// 两者互斥: 触顶时警告里已经含轮数, 再挂一枚 chip 是同一件事说两遍。
//
// ⚠ `truncated === true` 用全等而非 truthy, 与 `fellBack` 同一条理由: 老存档和老后端
// (StaticFiles 现读工作树 ⇒ 新前端会先于 Python 重启上线) 都没有这个键, undefined 必须
// 落回"什么都不画", 而不是被当成某种状态。
export function renderContinuation(turn, continueRounds, truncated) {
  const n = Number(continueRounds) || 0;
  if (truncated === true) {
    if (turn.querySelector(":scope > .turn-note.warn")) return;
    const note = document.createElement("div");
    note.className = "turn-note warn";
    note.textContent = t("cont.capped", { n });
    // 挂在气泡**正后方**而不是 turn 末尾: 警告说的是这段正文的成色, 隔着来源折叠区和
    // 工具条就读不出这层关系了。
    const bubble = turn.querySelector(":scope > .bubble");
    if (bubble) bubble.insertAdjacentElement("afterend", note);
    else turn.appendChild(note);
    return;
  }
  if (n <= 0) return;
  const meta = metaBox(turn);
  if (!meta || meta.querySelector(".chip.continue")) return;
  meta.appendChild(chip(t("cont.chip", { n }), "continue"));
}

// ── C2R 画面 PDF 旁路 (I2-4) ──
//
// 三态语义与"什么都不画"的边界全在 js/pdfpages.js 的 pdfAttachView 里, 这里只负责画。
// ⚠ view 为 null 时**在建任何元素之前**就返回: 通道关 (默认) 时这条渲染路径必须与本功能
// 上线前逐字节相同, 一个空 div 都不留 —— 有人靠"页面上有没有这一行"判断开关开没开。
export function renderPdfPages(turn, pdfPages, pdfTrigger) {
  const view = pdfAttachView(pdfPages, pdfTrigger);
  if (!view) return;
  if (turn.querySelector(":scope > .pdf-attach")) return; // 历史重绘 + onDone 各调一次
  const row = document.createElement("div");
  // class 只从白名单取, 不拼服务端字符串 (同 corpusBadge)
  // ⚠ 不用 "empty": 那是空状态页的类名 (style.css `.empty { margin: 12vh auto 0 }`), 撞上会在这一行上方空出一大块 (2026-12-18 修)。
  row.className = view.mode === "none" ? "pdf-attach no-pages" : "pdf-attach";
  const lead = document.createElement("span");
  lead.className = "pdf-lead";
  lead.textContent = view.lead;
  if (view.hint) lead.title = view.hint;
  row.appendChild(lead);
  for (const label of view.chips) row.appendChild(chip(label, "pdf-page"));
  if (view.rule) {
    const r = document.createElement("span");
    r.className = "pdf-rule";
    r.textContent = view.rule;
    if (view.hint) r.title = view.hint;
    row.appendChild(r);
  }
  // 紧跟 chips 行、在「来源」折叠区之前: 说的是这条答案的证据成色, 与 judgement/模型徽章同级。
  const meta = metaBox(turn);
  if (meta) meta.insertAdjacentElement("afterend", row);
  else turn.appendChild(row);   // 缺 .turn-meta 容器时不抛 (同 renderModelBadge)
}

// ── 来源 (SSE sources 事件) + 判定库 chip ──
export function setSources(turn, sources, routedCorpus) {
  const label = corpusLabel(routedCorpus);
  const meta = metaBox(turn);   // 同上: 缺 .turn-meta 时只跳过 chip, 来源该怎么处理还怎么处理
  if (label && meta) meta.appendChild(chip(t("corpus.chip", { label }), "corpus"));
  if (!sources || !sources.length) return;
  const slot = turn.querySelector(":scope > .sources-slot");
  slot.innerHTML = "";
  slot.appendChild(sourcesEl(sources));
}

// 每条来源前缀的库徽章; src.corpus 为空/未知 (单库路径) 时返 null, 来源行与联邦前一致。
function corpusBadge(corpus) {
  const label = corpusLabel(corpus);
  if (!label) return null;
  const b = document.createElement("span");
  // class 只从白名单取, 不拼服务端字符串
  b.className = corpus === "study" ? "corpus-badge study" : "corpus-badge";
  b.textContent = label;
  return b;
}

// 来源卡片: 编号 + 标题 (小节名) + 文件路径 · 种类 + 「原文 ↗」(只对 KB 公开文件) + 折叠的原始片段。
// 公开档默认展开、前 SOURCES_PREVIEW 条直接可见, 其余收进「其余 n 条」; 私有档整块默认折叠 (与改版前一致)。
// 片段只走 textContent, 不当 Markdown 渲染。
let sourcesOpenByDefault = false;
const KIND_TEXT = {
  spec: () => t("src.kind.spec"), assumptions: () => t("src.kind.assumptions"), examples: () => t("src.kind.examples"),
  domain: () => t("src.kind.domain"), ct: () => t("src.kind.ct"), chapter: () => t("src.kind.chapter"),
  model: () => t("src.kind.model"), varIndex: () => t("src.kind.varIndex"), index: () => t("src.kind.index"),
};
// 返回值有没有变 (变了调用方要重画已有的回答)。
export function setSourcesOpenByDefault(v) { const before = sourcesOpenByDefault; sourcesOpenByDefault = !!v; return before !== sourcesOpenByDefault; }

function sourceCard(src, i) {
  const card = document.createElement("div");
  card.className = "src";
  const n = document.createElement("span"); n.className = "src-n"; n.textContent = String(i + 1);
  const body = document.createElement("div"); body.className = "src-body";
  const head = document.createElement("div"); head.className = "src-head";
  const badge = corpusBadge(src.corpus);
  if (badge) head.appendChild(badge);
  const title = document.createElement("b"); title.className = "src-title"; title.textContent = sourceTitle(src);
  head.appendChild(title);
  const meta = document.createElement("div"); meta.className = "src-meta";
  const path = document.createElement("code"); path.textContent = src.source || "";
  meta.appendChild(path);
  const kind = KIND_TEXT[sourceKind(src.source)];
  const dom = sourceDomain(src);
  const tags = [dom, kind && kind()].filter(Boolean).join(" · ");
  if (tags) { const k = document.createElement("span"); k.className = "src-kind"; k.textContent = tags; meta.appendChild(k); }
  body.append(head, meta);
  if (src.text_preview) {
    const det = document.createElement("details"); det.className = "src-snippet";
    const sum = document.createElement("summary"); sum.textContent = t("src.snippet");
    const pre = document.createElement("div"); pre.className = "src-preview"; pre.textContent = src.text_preview;
    det.append(sum, pre);
    body.appendChild(det);
  }
  card.append(n, body);
  const url = sourceUrl(src);
  if (url) {
    const a = document.createElement("a");
    a.className = "src-go"; a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer";
    a.textContent = t("src.open");
    // 读屏区分多个「原文」: 用视觉隐藏的文字而不是 aria-label (属性会进私有档基线的抓取范围)。
    const sr = document.createElement("span"); sr.className = "sr-only"; sr.textContent = ` ${src.source}`;
    a.appendChild(sr);
    card.appendChild(a);
  }
  return card;
}

function sourcesEl(sources) {
  const d = document.createElement("details");
  d.className = "sources";
  if (sourcesOpenByDefault) d.open = true;
  const s = document.createElement("summary");
  s.textContent = t("sources", { n: sources.length });
  d.appendChild(s);
  const list = document.createElement("div"); list.className = "src-list";
  sources.slice(0, SOURCES_PREVIEW).forEach((src, i) => list.appendChild(sourceCard(src, i)));
  d.appendChild(list);
  if (sources.length > SOURCES_PREVIEW) {
    const more = document.createElement("details"); more.className = "src-more";
    const ms = document.createElement("summary");
    ms.textContent = t("src.more", { n: sources.length - SOURCES_PREVIEW });
    const rest = document.createElement("div"); rest.className = "src-list";
    sources.slice(SOURCES_PREVIEW).forEach((src, i) => rest.appendChild(sourceCard(src, i + SOURCES_PREVIEW)));
    more.append(ms, rest);
    d.appendChild(more);
  }
  return d;
}

// ── 联网搜索过程面板 ──
// 搜索过程条: 网页版那种「看得见它在搜什么」的观感。没有这层, 勾了联网只会
// 看到卡住半分钟然后蹦出一段话 —— 那是超时的感觉, 不是联网的感觉。
// ⚠ 挂在 turn (气泡外层) 而非 bubble: 流中会整体替换气泡 innerHTML。
function ensureWebPanel(turn) {
  let p = turn.querySelector(":scope > .web-panel");
  if (!p) {
    p = document.createElement("div");
    p.className = "web-panel";
    turn.prepend(p);   // 搜索过程显示在答案上方
  }
  return p;
}

export function onToolCallUI(turn, d) {
  const row = document.createElement("div");
  row.className = "web-row";
  row.dataset.callId = d.id || "";
  row.textContent = t("web.searching", { q: d.query || "" });
  ensureWebPanel(turn).appendChild(row);
}

export function onToolResultUI(turn, d) {
  const p = ensureWebPanel(turn);
  // CSS.escape: tool id 来自模型返回, 不保证是合法选择器
  const sel = `.web-row[data-call-id="${CSS.escape(d.id || "")}"]`;
  const row = p.querySelector(sel);
  const note = document.createElement("span");
  note.className = "web-note";
  // tool_result.status 有 6 个值, 其中 bad_query/unknown_tool 是**模型**出错不是联网出错,
  // 措辞必须区分 —— 把模型的失误显示成"联网失败"会让人去查网络而不是查模型。
  // ⚠ 下面这张表的写法 (对象字面量, 一行一个 status, 末尾按 d.status 取) 被 tests/test_sse_contract.py 当作
  // 「前端认得哪些 status」来抽取, 改写法要连那边一起改。(这条注释里故意不照抄那行代码: 抽取是按字面切的。)
  note.textContent = {
    ok: t("web.r.ok", { n: d.count }),
    failed: t("web.r.failed"),
    quota_exceeded: t("web.r.quota_exceeded"),
    disabled: t("web.r.disabled"),
    bad_query: t("web.r.bad_query"),
    unknown_tool: t("web.r.unknown_tool"),
  }[d.status] || ` — ${d.status}`;
  (row || p).appendChild(note);
}

// web_status 落在 done 上: 勾了联网却静默降级是最骗人的失败模式, 必须显式说出来。
// ⚠ 契约以 Task 4 实现为准 (计划初稿只列了 3 个状态, 实测收口后是 6 个 + 一个计数):
//   web_status ∈ {ok, partial, failed, quota_exceeded, disabled, off}
//   web_searches_ok: int  —— 真正拿到结果的搜索次数 (bad_query/unknown_tool/quota/failed 不计)
// 三种"看起来正常其实没搜到"的情形必须分开说, 否则用户无从判断答案的成色。
export function renderWebStatus(turn, status, searchesOk) {
  if (!status || status === "off") return;
  // ok + 0 次成功检索: 联网开着、一次网都没打成 (模型净吐畸形工具调用能耗光轮数)
  const msg = status === "ok"
    ? (searchesOk > 0 ? null : t("web.s.none"))
    : {
        partial: t("web.s.partial"),
        failed: t("web.s.failed"),
        quota_exceeded: t("web.s.quota_exceeded"),
        disabled: t("web.s.disabled"),
      }[status] || t("web.s.other", { status });
  if (!msg) return;
  const warn = document.createElement("div");
  warn.className = status === "ok" ? "web-note-block" : "web-warn";
  warn.textContent = msg;
  ensureWebPanel(turn).appendChild(warn);
}
