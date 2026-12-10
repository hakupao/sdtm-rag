// 首帧之前定主题: 在 <head> 里同步加载 (CSP 是 script-src 'self', 不能写内联脚本)。
// 只处理「用户手动选过浅色 / 深色」: 没选过 = 跟随系统, 那是纯 CSS (prefers-color-scheme), 不需要脚本。
// 键名与取值和 js/theme.js 的 THEME_LS / THEMES 一致 (tests/theme.test.mjs 钉住)。
(function () {
  try {
    var v = localStorage.getItem("sdtm_ui_theme");
    if (v === "light" || v === "dark") document.documentElement.setAttribute("data-theme", v);
  } catch (e) { /* 存储不可用 (隐私模式等): 跟随系统 */ }
})();
