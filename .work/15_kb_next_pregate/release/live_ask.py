"""部署后核对 P6: 用浏览器在公开站真问 (每题用掉 1 道免费额度)。系统 Chrome, 新的浏览器上下文 (无缓存、无 cookie)。
(15: 从 13 复制, 等待条件加上「发送按钮退出停止状态」; 每次只问一题)
用法: .venv/bin/python live_ask.py <输出目录> <站点根 URL> [--dry] <题号=题面>...
  --dry: 只打开首页, 记标题与静态文件, 不提问 (部署前试工具用)。
每题记: 页面上的模型标签 (.chip)、来源卡片数与链接文字、答案正文 (innerText); 同时截下 /api/ask_stream 的原始事件流,
从里面取模型原始回答 (token 事件拼接)、sources 事件、done 事件 (model_used / verified / counting_correction / quota 等)。
输出: <输出目录>/<题号>_stream.json (原始回答 + sources + done)、<题号>_page.json、<题号>.png。不记 cookie 的值。"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
url = sys.argv[2].rstrip("/") + "/"
rest = sys.argv[3:]
dry = "--dry" in rest
qs = dict(a.split("=", 1) for a in rest if a != "--dry")


def parse_sse(text):
    evs = []
    for block in text.replace("\r\n", "\n").split("\n\n"):
        ev, data = "message", []
        for line in block.split("\n"):
            if line.startswith("event:"): ev = line[6:].strip()
            elif line.startswith("data:"): data.append(line[5:].lstrip())
        if data:
            try: evs.append((ev, json.loads("\n".join(data))))
            except Exception: evs.append((ev, {"_raw": "\n".join(data)[:200]}))
    return evs


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    ctx = b.new_context(locale="en-US", viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); errs = []; streams = []
    pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text[:200]))
    pg.on("pageerror", lambda x: errs.append("pageerror: " + str(x)[:200]))
    pg.on("response", lambda r: "/api/ask_stream" in r.url and streams.append(r))
    pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(600)
    print("首页:", pg.title(), "| lang", pg.evaluate("document.documentElement.lang"), "| 剩余额度区:", (pg.evaluate("(document.querySelector('#quota, .quota') || {}).innerText || ''") or "")[:60].replace("\n", " "), "| 错误", errs)
    if dry:
        print("dry: 没有提问"); b.close(); sys.exit(0)
    for n, (qid, q) in enumerate(qs.items()):
        if n:                                        # ⚠ 2026-12-22 实跑发现: 重新打开首页不是新会话 —— 页面会从本地存储恢复上一段对话, 第二题带着第一题的历史。下次用时改成每题一个新的浏览器上下文, 并等发送按钮退出「停止」状态再抓页面
            pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(600)
        turns0 = pg.evaluate("document.querySelectorAll('.turn').length"); n0 = len(streams)
        pg.fill("#input", q); pg.press("#input", "Enter")
        pg.wait_for_function(f"() => !document.querySelector('#send')?.disabled && !document.querySelector('#send')?.classList.contains('stop') && document.querySelectorAll('.turn').length >= {turns0 + 2}", timeout=300000)
        pg.wait_for_timeout(2000)
        page = pg.evaluate("""() => ({cards: document.querySelectorAll('.src').length,
            src_go: [...document.querySelectorAll('.src-go')].map(a => a.textContent),
            chips: [...document.querySelectorAll('.chip')].map(c => c.textContent),
            bubbles: document.querySelectorAll('.bubble').length,
            answer_text: ([...document.querySelectorAll('.bubble')].pop() || {}).innerText || ''})""")
        page["errors"] = list(errs)
        # 先把页面上看到的存下来 (题已经问了、额度已经花了): 事件流取不到时至少有页面这一份
        (out / f"{qid}_page.json").write_text(json.dumps(page, ensure_ascii=False, indent=1), encoding="utf-8")
        pg.screenshot(path=out / f"{qid}.png", full_page=True)
        rs = streams[n0:]
        rec = {"id": qid, "question": q, "n_stream_requests": len(rs)}
        try:
            r = rs[-1]; evs = parse_sse(r.text())
            kinds = {}
            for e, _ in evs: kinds[e] = kinds.get(e, 0) + 1
            rec.update(status=r.status, event_counts=kinds,
                       raw_answer="".join(d.get("text", "") for e, d in evs if e == "token"),        # server/router.py: sse("token", {"text": …})
                       others=[(e, d) for e, d in evs if e != "token"])                              # sources / continue / done / error …
        except Exception as x:
            rec["stream_error"] = f"{type(x).__name__}: {str(x)[:200]}"
        (out / f"{qid}_stream.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        print(qid, "| 流状态", rec.get("status"), rec.get("event_counts"), "| 页面: 卡片", page["cards"], "模型标签", page["chips"], "答案字数", len(page["answer_text"]), "| 原始回答字数", len(rec.get("raw_answer", "")), "| 错误", errs)
    b.close()
