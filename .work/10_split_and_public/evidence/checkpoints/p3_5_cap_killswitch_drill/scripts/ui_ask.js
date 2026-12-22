// ui_ask.js —— 仓库之外的浏览器检查: 打开页面, 中文界面问一题, 截图, 输出回答位置的提示文字与按钮 (只读页面; 不写仓库)。
// 用法: node ui_ask.js <url> <问题> <截图路径> [locale=zh-CN]
// 入库时 (2026-12-22) 的改动: 演练当时下一行 require 的是本机 npx 缓存里 playwright-core 的绝对路径 (含本机账号名);
// 入库版改成从环境变量 PLAYWRIGHT_CORE 取 (没有设就按包名找)。其余与当时跑的逐字相同。
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
(async () => {
  const [url, q, shot, locale = 'zh-CN'] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale, viewport: { width: 1280, height: 900 }, timezoneId: 'Asia/Tokyo' });
  const pg = await ctx.newPage();
  const consoleErrs = []; pg.on('console', m => { if (m.type() === 'error') consoleErrs.push(m.text().slice(0, 160)); });
  const resp = [];
  pg.on('response', r => { if (r.url().includes('/api/ask')) resp.push({ status: r.status(), ct: r.headers()['content-type'] || '' }); });
  await pg.goto(url, { waitUntil: 'networkidle' }); await pg.waitForTimeout(600);
  const before = { title: await pg.title(), lang: await pg.evaluate(() => document.documentElement.lang),
    quotaBadge: await pg.evaluate(() => { const e = document.querySelector('#quota-badge'); return e && !e.hidden ? e.textContent.trim() : null; }) };
  await pg.fill('#input', q); await pg.press('#input', 'Enter');
  // 等到出现错误提示, 或出现来源卡片且发送按钮恢复 (正常作答), 最多 5 分钟
  await pg.waitForFunction(() => document.querySelector('.err') || (document.querySelector('.src') && !document.querySelector('#send')?.disabled), null, { timeout: 300000 });
  await pg.waitForTimeout(1500);
  const after = await pg.evaluate(() => ({
    errs: [...document.querySelectorAll('.err')].map(e => e.textContent.trim()),
    buttons: [...document.querySelectorAll('button.retry')].map(e => ({ cls: e.className, text: e.textContent.trim() })),
    sources: document.querySelectorAll('.src').length,
    answerChars: [...document.querySelectorAll('.turn')].slice(-1).map(e => e.textContent.length)[0] || 0,
    quotaBadge: (() => { const e = document.querySelector('#quota-badge'); return e && !e.hidden ? e.textContent.trim() : null; })(),
    quotaNote: (() => { const e = document.querySelector('#quota-note'); return e && !e.hidden ? e.textContent.trim() : null; })(),
  }));
  await pg.screenshot({ path: shot, fullPage: false });
  console.log(JSON.stringify({ url, locale, before, askResponses: resp, after, consoleErrs }, null, 1));
  await b.close();
})().catch(e => { console.log('UI_ASK_ERROR', e.name, String(e.message).slice(0, 200)); process.exit(2); });
