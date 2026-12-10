// 公开档空状态的四段说明 + 「关于」面板的内容。只建 DOM (textContent / 固定外链), 不读存储、不发请求。
// 文案全在 i18n.js; 这里只决定**哪一档显示哪几段**:
//   公开档: 项目简介 / 内容来源 / 不是官方产品 / 免费额度 / 自己的 key / 本站会记录什么 / 反馈
//   私有档: 项目简介 / 内容来源 / 不是官方产品 / (实例开了自带 key 才有) 自己的 key / 反馈
// 额度数字、重置时间、模型名、服务商名都来自 /api/info (view / quota), 不写死。
import { t, getLang, LINKS, RETENTION_DAYS } from "./i18n.js";
import { AUTHOR, HOME_URL } from "./site.js";
import { fmtTime } from "./notices.js";

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function link(label, href) {
  const a = el("a", "ext", label);
  a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer";
  return a;
}
function section(id, heading, nodes) {
  const s = el("section", "about-sec");
  s.dataset.sec = id;
  s.appendChild(el("h3", "", heading));
  nodes.filter(Boolean).forEach((n) => s.appendChild(n));
  return s;
}
function list(items) {
  const ul = el("ul");
  items.filter(Boolean).forEach((x) => ul.appendChild(el("li", "", x)));
  return ul;
}
function links(pairs) {
  const p = el("p", "about-links");
  pairs.forEach(([label, href]) => p.appendChild(link(label, href)));
  return p;
}

// {n, reset}: 额度数字与本地时间的重置时刻; 没有额度信息 (私有档) ⇒ null。
export function quotaFacts(quota) {
  if (!quota || !Number.isFinite(quota.free_per_day)) return null;
  return { n: quota.free_per_day, time: fmtTime(quota.reset_at) };
}

// 公开档空状态: 示例题下面的四段说明 + 通往「关于」的入口。私有档不调用。
export function publicNotes({ quota, onAbout }) {
  const wrap = el("div", "notes");
  const q = quotaFacts(quota);
  const rows = [
    ["ask", t("notes.ask.h"), t("notes.ask.p")],
    ["scope", t("notes.scope.h"), t("notes.scope.p")],
    q && ["quota", t("notes.quota.h"),
          t("notes.quota.p", { n: q.n, reset: q.time ? t("notes.quota.reset", { time: q.time }) : "" })],
    ["byok", t("notes.byok.h"), t("notes.byok.p")],
  ].filter(Boolean);
  for (const [id, h, p] of rows) {
    const d = el("div", "note");
    d.dataset.note = id;
    d.append(el("h2", "", h), el("p", "", p));
    wrap.appendChild(d);
  }
  const more = el("button", "notes-more", t("notes.more"));
  more.type = "button";
  more.onclick = (e) => { if (e && e.stopPropagation) e.stopPropagation(); onAbout(); };
  // 首屏只留一行: 四段说明收在折叠里 (点开才展开), 「关于」入口常驻。
  const det = el("details", "notes-fold");
  const sum = el("summary", "", q ? `${t("site.notesQuota", { n: q.n })} · ${t("site.notes")}` : t("site.notes"));
  det.append(sum, wrap);
  const box = el("div", "notes-wrap");
  box.append(det, more);
  return box;
}

// view = byok.js normalizeInfo() 的结果; federation = 联邦检索开着 (私有档接了研究资料); modelLabels = 免费题可选模型的 label。
export function aboutSections({ view, quota, federation, modelLabels }) {
  const pub = view.tier === "public";
  const out = [];
  // 公开档 (2026-12 第二轮, 宣传口径): 痛点 → 卖点 → 怎么做的 → 两个项目的分工 → 这是个人开源项目的演示站。私有档同 3.4c。
  out.push(section("what", t("about.what.h"), pub ? [
    el("p", "", t("about.pitch.pain")), el("p", "", t("about.pitch.value")), el("p", "", t("about.what.p")),
    el("p", "", t("about.pitch.split")), el("p", "", t("about.what.public")),
    links([[t("about.what.home"), HOME_URL], [t("about.what.code"), LINKS.rag]]),
  ] : [el("p", "", t("about.what.p")), links([[t("about.what.code"), LINKS.rag]])]));
  out.push(section("source", t("about.source.h"), [
    el("p", "", t("about.source.p")),
    pub ? el("p", "", t("about.source.public")) : null,
    !pub && federation ? el("p", "", t("about.source.study")) : null,
    links([[t("about.source.link"), LINKS.pedia]]),
  ]));
  out.push(section("official", t("about.official.h"), [
    el("p", "", t("about.official.p")), links([[t("about.official.link"), LINKS.cdisc]]),
  ]));
  const q = pub ? quotaFacts(quota) : null;
  if (q) {
    out.push(section("quota", t("about.quota.h"), [list([
      t("about.quota.1", { n: q.n, reset: q.time ? t("about.quota.reset", { time: q.time }) : "" }),
      t("about.quota.2"),
      t("about.quota.count"),
      modelLabels.length ? t("about.quota.3", { models: modelLabels.join(t("list.sep")) }) : null,
      t("about.quota.4"),
    ])]));
  }
  if (view.providers.length) {
    out.push(section("byok", t("about.byok.h"), [
      el("p", "", t("about.byok.1", { providers: view.providers.map((p) => p.label).join(t("list.sep")) })),
      el("p", "", t(pub ? "about.byok.2pub" : "about.byok.2priv")),
      list([t("about.byok.k1"), t(pub ? "about.byok.k2pub" : "about.byok.k2priv"), t("about.byok.k3"),
            t(pub ? "about.byok.k4pub" : "about.byok.k4priv")]),
    ]));
  }
  if (pub) {
    out.push(section("records", t("about.records.h"), [list([
      t("about.records.1"), t("about.records.2", { days: RETENTION_DAYS }), t("about.records.3"),
      t("about.records.4"), view.webVisible ? t("about.records.5") : null, t("about.records.6"), t("about.records.7"),
    ])]));
  }
  if (pub) {
    const lang = getLang();
    out.push(section("author", t("about.author.h"), [
      el("p", "", `${AUTHOR.name[lang] || AUTHOR.name.en} · ${AUTHOR.role[lang] || AUTHOR.role.en}`),
      links([[t("about.author.home"), AUTHOR.homepage], [t("about.author.github"), AUTHOR.github]]),
    ]));
  }
  out.push(section("feedback", t("about.feedback.h"), [
    el("p", "", t("about.feedback.p")),
    links([[t("about.feedback.rag"), LINKS.ragIssues], [t("about.feedback.pedia"), LINKS.pediaIssues]]),
  ]));
  return out;
}

// 面板: 点入口打开, 点遮罩 / 关闭钮 / Esc 关闭。内容在每次打开时按当时的档位、额度、语言重建。
// 打开期间背后的页面 (inertRoot = #app, 面板在它外面) 设 inert: Tab 只在面板里走; 关闭后焦点回到打开它的那个按钮。
export function initAbout({ modal, body, closeBtn, build, inertRoot }) {
  let opener = null;
  const close = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    if (inertRoot) inertRoot.inert = false;
    if (opener && typeof opener.focus === "function") opener.focus();
    opener = null;
  };
  const render = () => { body.textContent = ""; build().forEach((s) => body.appendChild(s)); };
  const open = (secId) => {
    render();
    if (modal.hidden !== false) opener = (typeof document !== "undefined" && document.activeElement) || null;
    modal.hidden = false;
    if (inertRoot) inertRoot.inert = true;
    const target = secId && typeof body.querySelector === "function" ? body.querySelector(`[data-sec="${secId}"]`) : null;
    if (target && typeof target.scrollIntoView === "function") target.scrollIntoView({ block: "start" });
    else body.scrollTop = 0;
    if (typeof closeBtn.focus === "function") closeBtn.focus();
  };
  closeBtn.addEventListener("click", close);
  modal.addEventListener("click", (e) => { if (e.target === modal) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !modal.hidden) close(); });
  return { open, close, refresh: () => { if (!modal.hidden) render(); } };
}
