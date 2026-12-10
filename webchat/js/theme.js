// 主题: 跟随系统 (默认) / 浅色 / 深色。颜色全在 style.css 的 token 里; 这里只管 <html data-theme> 和记住选择。
// 首帧由 js/theme-boot.js 定 (同一个键); 这里负责之后的切换。容忍没有 document / localStorage (node 测试)。
export const THEMES = ["system", "light", "dark"];
export const THEME_LS = "sdtm_ui_theme";   // 只在选了浅色 / 深色时写; 跟随系统 = 删掉

function ls(fn) { try { return fn(globalThis.localStorage); } catch (_) { return null; } }

export function savedTheme() {
  const v = ls((s) => s.getItem(THEME_LS));
  return v === "light" || v === "dark" ? v : "system";
}

export function applyTheme(choice) {
  const root = globalThis.document?.documentElement;
  if (!root || typeof root.setAttribute !== "function") return;
  if (choice === "light" || choice === "dark") root.setAttribute("data-theme", choice);
  else root.removeAttribute("data-theme");
}

export function chooseTheme(choice) {
  const v = THEMES.includes(choice) ? choice : "system";
  if (v === "system") ls((s) => s.removeItem(THEME_LS));
  else ls((s) => s.setItem(THEME_LS, v));
  applyTheme(v);
  return v;
}
