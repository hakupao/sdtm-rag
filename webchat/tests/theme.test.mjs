// 主题 (2026-12 第二轮): 默认跟随系统, 可手动选浅色 / 深色。颜色只在 style.css 的 token 块里定义。
// 规则 6-A: 从源码里抽东西再比的断言都带尺寸下限。
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve, join } from "node:path";

import { THEMES, THEME_LS, savedTheme, chooseTheme, applyTheme } from "../js/theme.js";

const WEBCHAT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const css = readFileSync(join(WEBCHAT, "style.css"), "utf8");
const boot = readFileSync(join(WEBCHAT, "js", "theme-boot.js"), "utf8");
const html = readFileSync(join(WEBCHAT, "index.html"), "utf8");

const block = (sel) => {
  const i = css.indexOf(sel);
  assert.ok(i >= 0, `style.css 里找不到 ${sel}`);
  const open = css.indexOf("{", i), close = css.indexOf("}", open);
  return css.slice(open + 1, close);
};
const decls = (body) => Object.fromEntries([...body.matchAll(/(--[\w-]+|color-scheme):\s*([^;]+);/g)].map((m) => [m[1], m[2].trim()]));

test("暗色 token 两处 (跟随系统的 media query / 手动选深色) 一字不差, 且覆盖亮色的每个颜色 token", () => {
  const light = decls(block(":root {"));
  const sys = decls(block(':root:not([data-theme="light"])'));
  const manual = decls(block(':root[data-theme="dark"]'));
  assert.ok(Object.keys(sys).length >= 30, `暗色只抽到 ${Object.keys(sys).length} 个 token`);
  assert.deepEqual(sys, manual);
  assert.equal(sys["color-scheme"], "dark");
  assert.equal(light["color-scheme"], "light");
  // 亮色里每个颜色类 token 暗色都要重新给值 (漏一个 = 暗色下出现一块亮色)
  const colorish = Object.entries(light).filter(([k, v]) => k !== "color-scheme" && /#|rgba?\(|url\(|var\(--accent/.test(v)
    && k !== "--mark-ink").map(([k]) => k);
  assert.ok(colorish.length >= 30, `亮色只抽到 ${colorish.length} 个颜色 token`);
  assert.deepEqual(colorish.filter((k) => !(k in sys)), [], "暗色缺这些 token");
  // 关键几样与知识库站的暗色一致 (web/src/styles/global.css, 2026-12-10)
  assert.equal(sys["--bg"], "#0b1120"); assert.equal(sys["--accent"], "#818cf8"); assert.equal(sys["--ink"], "#e5e7eb");
  assert.equal(light["--bg"], "#ffffff"); assert.equal(light["--accent"], "#4f46e5"); assert.equal(light["--ink-3"], "#5b6b82");
});

test("token 块以外不写死颜色 (否则暗色下那一处不变)", () => {
  const tokenEnd = css.indexOf("}", css.indexOf(':root[data-theme="dark"]'));
  const rules = css.slice(tokenEnd + 1).replace(/\/\*[\s\S]*?\*\//g, "");
  assert.ok(rules.length > 10000, "抽到的规则太短");
  const hits = [...rules.matchAll(/#[0-9a-fA-F]{3,8}\b|rgba?\(/g)].map((m) => rules.slice(Math.max(0, m.index - 40), m.index + 12));
  assert.deepEqual(hits, []);
});

test("首帧脚本: 与 theme.js 同一个键、同两个取值; 在样式表之前同步加载", () => {
  assert.ok(boot.includes(`"${THEME_LS}"`));
  assert.ok(boot.includes('v === "light" || v === "dark"'));
  assert.deepEqual(THEMES, ["system", "light", "dark"]);
  const iBoot = html.indexOf('<script src="/static/js/theme-boot.js"></script>');
  assert.ok(iBoot > 0 && iBoot < html.indexOf('/static/style.css'), "theme-boot.js 要在 <head> 里、样式表之前, 不带 defer / module");
});

test("theme.js: 跟随系统 = 删记录、去掉 data-theme; 浅色 / 深色 = 记住并设 data-theme; 没有 document 也不炸", () => {
  const mem = new Map();
  const attrs = {};
  const old = { ls: globalThis.localStorage, doc: globalThis.document };
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  try {
    applyTheme("dark");                                      // 没有 document: 什么都不做
    globalThis.document = { documentElement: { setAttribute: (k, v) => { attrs[k] = v; }, removeAttribute: (k) => { delete attrs[k]; } } };
    assert.equal(savedTheme(), "system");
    assert.equal(chooseTheme("dark"), "dark"); assert.equal(mem.get(THEME_LS), "dark"); assert.equal(attrs["data-theme"], "dark");
    assert.equal(chooseTheme("light"), "light"); assert.equal(attrs["data-theme"], "light");
    assert.equal(chooseTheme("system"), "system"); assert.equal(mem.has(THEME_LS), false); assert.equal("data-theme" in attrs, false);
    assert.equal(chooseTheme("neon"), "system");
    mem.set(THEME_LS, "neon"); assert.equal(savedTheme(), "system", "存了个不认识的值 ⇒ 当没存");
  } finally { globalThis.localStorage = old.ls; globalThis.document = old.doc; }
});
