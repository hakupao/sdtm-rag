// ui_ask2.js —— ui_ask.js 的修正版: 等到回答流真正结束再截图 (发送按钮先进入、再退出「停止」状态), 而不是来源卡片一出现就截。
// 用法: node ui_ask2.js <url> <问题> <截图路径> [locale=zh-CN]
// 入库时 (2026-12-22) 的改动: 演练当时下一行 require 的是本机 npx 缓存里 playwright-core 的绝对路径 (含本机账号名);
// 入库版改成从环境变量 PLAYWRIGHT_CORE 取 (没有设就按包名找)。其余与当时跑的逐字相同。
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
(async () => {
  const [url, q, shot, locale = 'zh-CN'] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale, viewport: { width: 1280, height: 900 }, timezoneId: 'Asia/Tokyo' });
  const pg = await ctx.newPage();
  const resp = []; let askResp = null;
  pg.on('response', r => { if (r.url().includes('/api/ask')) { resp.push({ status: r.status(), ct: r.headers()['content-type'] || '' }); askResp = r; } });
  await pg.goto(url, { waitUntil: 'networkidle' }); await pg.waitForTimeout(600);
  const badge = () => pg.evaluate(() => { const e = document.querySelector('#quota-badge'); return e && !e.hidden ? e.textContent.trim() : null; });
  const before = { title: await pg.title(), quotaBadge: await badge() };
  const t0 = Date.now();
  await pg.fill('#input', q); await pg.press('#input', 'Enter');
  // 第一步: 等到开始 (发送按钮进入「停止」状态) 或直接被拒 (出现错误提示)
  await pg.waitForFunction(() => document.querySelector('.err') || document.querySelector('#send')?.classList.contains('stop'), null, { timeout: 60000 });
  const sawStop = await pg.evaluate(() => !!document.querySelector('#send')?.classList.contains('stop'));
  // 第二步: 等到结束 (发送按钮退出「停止」状态), 最多 5 分钟
  await pg.waitForFunction(() => !document.querySelector('#send')?.classList.contains('stop'), null, { timeout: 300000 });
  let finishedErr = 'no-ask-response';
  if (askResp) finishedErr = await Promise.race([askResp.finished().then(e => (e ? String(e.message || e) : null)), new Promise(r => setTimeout(() => r('finished() 等待超时'), 15000))]);
  await pg.waitForTimeout(1500);
  const after = await pg.evaluate(() => ({
    errs: [...document.querySelectorAll('.err')].map(e => e.textContent.trim()),
    buttons: [...document.querySelectorAll('button.retry')].map(e => ({ cls: e.className, text: e.textContent.trim() })),
    sources: document.querySelectorAll('.src').length,
    lastTurnChars: [...document.querySelectorAll('.turn')].slice(-1).map(e => e.textContent.length)[0] || 0,
    sendStillStop: !!document.querySelector('#send')?.classList.contains('stop'),
  }));
  after.quotaBadge = await badge();
  await pg.screenshot({ path: shot, fullPage: false });
  console.log(JSON.stringify({ url, locale, before, sawStop, waitedMs: Date.now() - t0, askResponses: resp, responseFinishedError: finishedErr, after }, null, 1));
  await b.close();
})().catch(e => { console.log('UI_ASK_ERROR', e.name, String(e.message).slice(0, 200)); process.exit(2); });
