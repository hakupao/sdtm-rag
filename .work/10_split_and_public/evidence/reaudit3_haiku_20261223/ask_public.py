"""第三次规则 A 抽检: 用浏览器向公开站逐题提问 (预登记细则第 6 条)。题目只从冻结文件 questions.json 读。
每题一个全新的浏览器上下文 (没有上一题的 cookie / 本地存储 / 历史); 等发送按钮先进入、再退出「停止」状态,
并且事件流的响应收完, 才存。脚本自己不重问: 每题每次运行只问一次; 重问要人看过记录之后用 --attempt 2 --only <题号>。
同名输出已存在就拒绝运行 (不覆盖已问到的回答)。

用法 (仓根): .venv/bin/python <本文件> <输出目录> --base <站点根 URL> [--only q1,q2] [--attempt 2] [--live] [--timeout 300]
  本机地址 (127.0.0.1 / localhost) 可以直接跑; 其他地址必须带 --live, 并且冻结文件已提交、与提交内容相同、
  那个提交在两个远端的 main 上 (当场 ls-remote), 否则退出。
输出 (每题): <题号>_a<次>_raw.sse 原始事件流; _stream.json 请求体 + 状态 + 拼好的回答 + sources / done / 其他事件; _page.json 页面所见与浏览器存档; .png 截图。
结果分类 (outcome): complete = 200 且有 done 且没有 error; http_error = 非 200; stream_cut = 200 但没有 done 也没有 error;
  stream_error = 200 且有 error 事件。cookie 的值不记。"""
import argparse, datetime, json, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "questions.json"
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--base", required=True); ap.add_argument("--only", default="")
ap.add_argument("--attempt", type=int, default=1, choices=(1, 2)); ap.add_argument("--live", action="store_true"); ap.add_argument("--check-only", action="store_true", help="只跑线上保护的检查, 不打开浏览器")
ap.add_argument("--timeout", type=int, default=300); ap.add_argument("--questions", default=str(FROZEN))
a = ap.parse_args()
base = a.base.rstrip("/") + "/"
local = urlparse(base).hostname in ("127.0.0.1", "localhost")


def git(*x):
    r = subprocess.run(["git", *x], capture_output=True, text=True, cwd=HERE)
    return r.returncode, r.stdout.strip()


if not local:
    if not a.live: sys.exit("不是本机地址, 要带 --live")
    if Path(a.questions).resolve() != FROZEN: sys.exit("线上只能用冻结文件")
    top = git("rev-parse", "--show-toplevel")[1]; rel = str(FROZEN.relative_to(top))
    sha = git("log", "-1", "--format=%H", "--", f":/{rel}")[1]
    if not sha or git("diff", "--quiet", "HEAD", "--", f":/{rel}")[0] != 0: sys.exit("冻结文件没有提交, 或与提交的内容不同")
    urls = git("remote", "get-url", "--push", "--all", "origin")[1].split()
    if len(urls) != 2: sys.exit(f"origin 的推送地址应有 2 个, 实有 {len(urls)}")
    for i, u in enumerate(urls, 1):
        head = (git("ls-remote", u, "refs/heads/main")[1].split() or [""])[0]
        if not head or git("merge-base", "--is-ancestor", sha, head)[0] != 0: sys.exit(f"第 {i} 个远端的 main 不含冻结提交 {sha[:7]}, 不提问")
    print("冻结提交", sha, "在两个远端的 main 上", flush=True)
if a.check_only: sys.exit(0)

qs = json.loads(Path(a.questions).read_text(encoding="utf-8"))["questions"]
only = [x for x in a.only.split(",") if x]
if only:
    if set(only) - {q["id"] for q in qs}: sys.exit("没有这样的题号")
    qs = [q for q in qs if q["id"] in only]
if a.attempt == 2 and not only: sys.exit("重问必须用 --only 点名")
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
clash = [f.name for q in qs for f in out.glob(f"{q['id']}_a{a.attempt}*")]
if clash: sys.exit(f"已有输出, 不覆盖: {clash}")
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_sse(text):
    evs = []
    for block in text.replace("\r\n", "\n").split("\n\n"):
        ev, data = "message", []
        for line in block.split("\n"):
            if line.startswith("event:"): ev = line[6:].strip()
            elif line.startswith("data:"): data.append(line[5:].removeprefix(" "))
        if data:
            try: evs.append((ev, json.loads("\n".join(data))))
            except ValueError: evs.append((ev, {"_unparsed": "\n".join(data)[:300]}))
    return evs


stop_after = None
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for n, q in enumerate(qs):
        if n: time.sleep(5)
        stem = f"{q['id']}_a{a.attempt}"
        ctx = b.new_context(locale="zh-CN", viewport={"width": 1440, "height": 900})
        assert not ctx.cookies()
        pg = ctx.new_page(); errs, streams, infos = [], [], []
        pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text[:200]))
        pg.on("pageerror", lambda x: errs.append("pageerror: " + str(x)[:200]))
        pg.on("request", lambda r: r.url.endswith("/api/ask_stream") and streams.append(r))
        pg.on("response", lambda r: r.url.endswith("/api/info") and infos.append(r))
        pg.goto(base, wait_until="networkidle"); pg.wait_for_timeout(600)
        try:                # 页面没有准备好 (静态文件没到齐 / 模型表没取到) 就不提问: 没有花掉这一问, 也不算一次
            pg.wait_for_function("() => document.querySelector('#model-select').options.length > 0", timeout=20000)
            info = infos[-1].json()
        except Exception as x:
            print(f"⛔ {q['id']} 没有提问: 页面没有准备好 ({type(x).__name__}); 页面错误 {errs[:3]}"); sys.exit(3)
        assert pg.evaluate("document.querySelectorAll('.turn').length") == 0, "新上下文里不该有历史"
        rec = {"id": q["id"], "attempt": a.attempt, "question": q["question"], "base": base, "asked_at": now(), "info_before": info}
        pg.fill("#input", q["question"]); pg.press("#input", "Enter")
        waited = "ok"
        try:
            pg.wait_for_function("() => document.querySelector('#send').classList.contains('stop') || document.querySelectorAll('.turn').length >= 2", timeout=20000)
            pg.wait_for_function("() => !document.querySelector('#send').classList.contains('stop') && document.querySelectorAll('.turn').length >= 2", timeout=a.timeout * 1000)
        except Exception as x:
            waited = f"{type(x).__name__}: {str(x)[:200]}"
        rec["button_wait"] = waited
        raw = ""
        rec["n_stream_requests"] = len(streams)     # 应为 1; 0 = 请求没有发出去
        try:
            req = streams[-1]; rec["request_body"] = json.loads(req.post_data)
            r = req.response(); rec["status"] = r.status
            rec["request_failure"] = req.failure
            if waited == "ok":
                r.finished(); raw = r.body().decode("utf-8")
        except Exception as x:
            rec["capture_error"] = f"{type(x).__name__}: {str(x)[:200]}"
        rec["finished_at"] = now()
        (out / f"{stem}_raw.sse").write_text(raw, encoding="utf-8")
        evs = parse_sse(raw) if rec.get("status") == 200 else []
        kinds = {}
        for e, _ in evs: kinds[e] = kinds.get(e, 0) + 1
        rec["event_counts"] = kinds
        rec["answer"] = "".join(d.get("text", "") for e, d in evs if e == "token")
        rec["sources"] = next((d for e, d in evs if e == "sources"), None)
        rec["done"] = next((d for e, d in evs if e == "done"), None)
        rec["other_events"] = [[e, d] for e, d in evs if e not in ("token", "sources", "done")]
        if rec.get("status") != 200:
            rec["outcome"] = "http_error" if rec.get("status") else "stream_cut"; rec["error_body"] = raw[:2000]
        elif "error" in kinds: rec["outcome"] = "stream_error"
        elif "done" in kinds: rec["outcome"] = "complete"
        else: rec["outcome"] = "stream_cut"
        (out / f"{stem}_stream.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        pg.wait_for_timeout(1500)
        page = pg.evaluate("""() => ({title: document.title, lang: document.documentElement.lang,
            turns: document.querySelectorAll('.turn').length, cards: document.querySelectorAll('.src').length,
            chips: [...document.querySelectorAll('.chip')].map(c => c.textContent),
            answer_text: ([...document.querySelectorAll('.bubble')].pop() || {}).innerText || '',
            stored: JSON.parse(localStorage.getItem('sdtm_chat_v1') || 'null')})""")
        page["errors"] = errs
        (out / f"{stem}_page.json").write_text(json.dumps(page, ensure_ascii=False, indent=1), encoding="utf-8")
        pg.screenshot(path=out / f"{stem}.png", full_page=True)
        msgs = ((page["stored"] or {}).get("conversations") or [{}])[0].get("messages") or []
        same = bool(msgs) and msgs[-1].get("role") == "assistant" and msgs[-1].get("content") == rec["answer"]
        body = rec.get("request_body") or {}
        print(q["id"], rec["outcome"], "| HTTP", rec.get("status"), kinds, "| 请求: 题面相同", body.get("question") == q["question"], "历史", len(body.get("history") or []), "模型", body.get("model"),
              "| 答题模型", (rec["done"] or {}).get("model_used"), "截断", (rec["done"] or {}).get("truncated"), "| 回答", len(rec["answer"]), "字, 与页面存档相同", same,
              "| 来源", len((rec["sources"] or {}).get("sources") or []), "| 剩余额度", ((rec["done"] or {}).get("quota") or {}).get("free_remaining"), "| 页面错误", len(errs), flush=True)
        ctx.close()
        if rec["outcome"] != "complete":
            stop_after = q["id"]; break
    b.close()
if stop_after:
    print(f"⛔ {stop_after} 没有答完, 后面的题没有问。看过记录再决定: http_error / stream_cut 可以重问一次 (--attempt 2 --only {stop_after}); stream_error 先报协调方。"); sys.exit(1)
