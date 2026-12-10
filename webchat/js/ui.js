// 与业务无关的交互原语。不 import 本地模块。
export const $ = (id) => document.getElementById(id);

// ── 复制: LAN http 下 navigator.clipboard 不存在 (非安全上下文), 退回 execCommand ──
export async function copyText(text) {
  try {
    if (navigator.clipboard?.writeText) { await navigator.clipboard.writeText(text); return true; }
  } catch (_) {}
  try {
    const ta = document.createElement("textarea");
    ta.value = text; ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;left:-9999px;top:0;opacity:0";
    document.body.appendChild(ta); ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    return ok;
  } catch (_) { return false; }
}

// 按钮短暂显示反馈文字后复原
export function flash(btn, text, ms = 1200) {
  const orig = btn.dataset.orig ?? btn.textContent;
  btn.dataset.orig = orig;
  btn.textContent = text;
  clearTimeout(btn._flashT);
  btn._flashT = setTimeout(() => { btn.textContent = orig; }, ms);
}

// ── 两步删除: 第一次点 → 变「确认删除」(danger), ms 内再点才真删, 超时复原 ──
export function armDelete(btn, onConfirm, { label = "确认删除", ms = 3000 } = {}) {
  // 确认后清掉复原定时器 (同 flash 的写法): onConfirm 常会重渲染这块 DOM,
  // 定时器再触发就是往一个已卸下的节点上写 textContent。
  if (btn.dataset.armed === "1") { clearTimeout(btn._armT); onConfirm(); return; }
  const orig = btn.textContent;
  btn.dataset.armed = "1"; btn.textContent = label; btn.classList.add("armed");
  btn._armT = setTimeout(() => {
    btn.dataset.armed = ""; btn.textContent = orig; btn.classList.remove("armed");
  }, ms);
}

// ── 行内重命名 ──
export function inlineRename(titleEl, currentTitle, onCommit) {
  if (titleEl.querySelector("input")) return;
  const input = document.createElement("input");
  input.type = "text"; input.value = currentTitle; input.className = "rename-input";
  input.maxLength = 60;
  let done = false;
  const finish = (commit) => {
    if (done) return; done = true;
    const v = input.value;
    input.remove();
    titleEl.textContent = currentTitle;
    if (commit) onCommit(v);
  };
  input.addEventListener("keydown", (e) => {
    if (e.isComposing || e.keyCode === 229) return; // IME 组字中的回车不算提交
    if (e.key === "Enter") { e.preventDefault(); finish(true); }
    else if (e.key === "Escape") { e.preventDefault(); finish(false); }
  });
  input.addEventListener("blur", () => finish(true));
  input.addEventListener("click", (e) => e.stopPropagation());
  titleEl.textContent = "";
  titleEl.appendChild(input);
  input.focus(); input.select();
}

// ── 滚动跟随: 用户上滚 > 80px 就停止自动到底, 出现「回到底部」; 滚回底部或点按钮恢复 ──
export function initScrollFollow(box, toBottomBtn) {
  let following = true;
  const distance = () => box.scrollHeight - box.scrollTop - box.clientHeight;
  const scrollToBottom = () => { box.scrollTop = box.scrollHeight; };
  const sync = () => { toBottomBtn.hidden = following; };
  box.addEventListener("scroll", () => {
    following = distance() < 80;
    sync();
  });
  toBottomBtn.addEventListener("click", () => { following = true; scrollToBottom(); sync(); });
  sync();
  return {
    isFollowing: () => following,
    follow: () => { following = true; scrollToBottom(); sync(); },
    scrollToBottom,
  };
}

// ── 弹层 (设置面板 / 语言菜单): 点按钮开关, 点面板外关闭, Esc 关闭。返回 { close } 供另一个弹层打开时收起它。
export function initSettings(btn, panel) {
  const close = () => { panel.hidden = true; btn.setAttribute("aria-expanded", "false"); };
  const open = () => { panel.hidden = false; btn.setAttribute("aria-expanded", "true"); };
  btn.addEventListener("click", (e) => { e.stopPropagation(); panel.hidden ? open() : close(); });
  panel.addEventListener("click", (e) => e.stopPropagation());
  document.addEventListener("click", () => { if (!panel.hidden) close(); });
  // Esc: 焦点在弹层里时还给打开它的按钮 (否则落到 <body>)。
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || panel.hidden) return;
    const inside = typeof panel.contains === "function" && panel.contains(document.activeElement);
    close();
    if (inside && typeof btn.focus === "function") btn.focus();
  });
  return { close };
}

// ── 侧栏折叠 ──
// 宽屏: 收起 / 展开记进 prefs (与 3.4c 之前相同)。
// 窄屏 (≤640px, 与 style.css 的断点同值): 侧栏是盖在内容上的抽屉, 每次打开页面都先收着, 开合**不**写 prefs
// (否则手机上点一下会把电脑上的偏好也改掉); 选了会话 / 新建对话 / 点遮罩都会收起。
export const NARROW_MQ = "(max-width: 640px)";
// 抽屉盖着内容时: 背后的主区设 inert (不进 tab 序、读屏不读), 焦点进抽屉; 收起后焦点回到「展开侧栏」钮; Esc 收起。
// 宽屏不动焦点、不设 inert (与 3.4c 之前相同)。
export function initSidebar({ sidebar, collapseBtn, expandBtn, backdrop, main, prefs, savePrefs }) {
  const mq = typeof globalThis.matchMedia === "function" ? globalThis.matchMedia(NARROW_MQ) : null;
  const narrow = () => !!(mq && mq.matches);
  let drawerOpen = false;
  const collapsed = () => (narrow() ? !drawerOpen : prefs.sidebarCollapsed);
  const overlaid = () => narrow() && drawerOpen;
  const apply = () => {
    sidebar.classList.toggle("collapsed", collapsed());
    expandBtn.hidden = !collapsed();
    if (backdrop) backdrop.hidden = !overlaid();
    if (main) main.inert = overlaid();
  };
  const set = (isCollapsed) => {
    const wasNarrow = narrow();
    if (wasNarrow) drawerOpen = !isCollapsed;
    else { prefs.sidebarCollapsed = isCollapsed; savePrefs(); }
    apply();
    if (wasNarrow) { const to = isCollapsed ? expandBtn : collapseBtn; if (typeof to.focus === "function") to.focus(); }
  };
  collapseBtn.addEventListener("click", () => set(true));
  expandBtn.addEventListener("click", () => set(false));
  if (backdrop) backdrop.addEventListener("click", () => set(true));
  if (typeof document !== "undefined" && typeof document.addEventListener === "function") {
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && overlaid()) set(true); });
  }
  // 旋转屏幕 / 拖窗口跨过断点: 抽屉回到收起, 宽屏回到 prefs 记的状态。
  if (mq && typeof mq.addEventListener === "function") mq.addEventListener("change", () => { drawerOpen = false; apply(); });
  apply();
  return { closeIfDrawer: () => { if (narrow() && drawerOpen) set(true); } };
}

// 检索范围 checkbox → 后端 corpus 字面量 (auto|cdisc|study|both)。
// 两个都不勾 = auto: 交给 LLM 判库 (federation.decide_corpus), 与改 checkbox 前的默认行为一致。
export function selectedCorpus() {
  const cdisc = $("scope-cdisc").checked, study = $("scope-study").checked;
  if (cdisc && study) return "both";
  if (cdisc) return "cdisc";
  if (study) return "study";
  return "auto";
}
// 联网是与 corpus 正交的第四维: 只决定挂不挂 web_search 工具, 不参与判库。
// 置灰 (公开档免费题不联网) 时一律 false: 用户看见的是"不可用", 请求里就不能是 true。
export function webEnabled() { const el = $("scope-web"); return !!el.checked && !el.disabled; }

// DM2 研读包的第五维: auto = 后端按域码+范围词自判, on/off = 用户强开/强关 (总闸关时 on 也不挂)。
// ⚠ 控件不在 (#scope 整块在 federation=false 时 hidden, 或旧页面缓存) 时返回 "auto" ——
// 与后端默认值同值, 所以"控件没渲染出来"不会静默变成一个用户没做过的选择。
export function dossierMode() { const el = $("scope-dossier"); return el ? el.value : "auto"; }

export function autoGrow(ta) { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 200) + "px"; }
