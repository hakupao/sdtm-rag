"""3.4c 给主人看的截图: 全部由这个脚本生成, 不手截。

公开档的图来自**本机起的真实公开档实例** (p3_4c_local_public.sh; 真实的 /api/info、真实的答题、真实的 429),
不是线上站; 私有档的三张对照图用的是测试里那套「真静态文件 + 浏览器侧假 /api/info」(文件名带 private_stub)。

先起实例 (另一个终端; 数据根的准备见 p3_4c_local_public.sh 文件头):
  rm -f <数据根>/quota.sqlite*            # 额度从 10/10 开始
  RATE_PER_MIN=600 sh .work/10_split_and_public/evidence/checkpoints/p3_4c_local_public.sh <数据根> 8791 <日志>
再跑 (检出根目录, 约 2 分钟; 会发 3 道真答题 + 9 次开流即断的请求把一个访客的 10 题用完):
  LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_shots.py \
      http://localhost:8791/ docs/evidence/screenshots/p3_4c

用 localhost 而不是 127.0.0.1: 公开档的访客 cookie 带 Secure, Chromium 只对 localhost 的 http 放行。
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from tests.fixtures import webchat_ui_probe as P  # noqa: E402

BASE = sys.argv[1]
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
DESKTOP, MOBILE = (1280, 800), (390, 844)
manifest: list[dict] = []
problems: list[str] = []


def shot(page, name: str, what: str, *, real: bool = True):
    page.wait_for_timeout(250)                       # 侧栏 / 面板的过渡动画
    page.screenshot(path=str(OUT / f"{name}.png"))
    sw, iw = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
    if sw > iw:
        problems.append(f"{name}: 横向溢出 scrollWidth {sw} > {iw}")
    manifest.append({"file": f"{name}.png", "what": what, "viewport": f"{iw}px 宽",
                     "source": "本机公开档实例 (真实接口)" if real else "私有档对照: 真静态文件 + 浏览器侧假 /api/info"})
    print("  ", name)


def full_about(page, name: str, what: str, *, real: bool = True):
    """关于面板一屏放不下: 把窗口临时拉高, 让整段文字落在一张图里 (只为了方便通读, 不是访客看到的比例)。"""
    vp = page.viewport_size
    page.set_viewport_size({"width": vp["width"], "height": 3000})
    page.wait_for_timeout(150)
    box = page.locator("#about .modal-card").bounding_box()
    m = 16                                           # 只裁面板本身 + 一圈边
    page.screenshot(path=str(OUT / f"{name}.png"),
                    clip={"x": max(0, box["x"] - m), "y": max(0, box["y"] - m),
                          "width": min(vp["width"], box["width"] + 2 * m), "height": min(3000, box["height"] + 2 * m)})
    manifest.append({"file": f"{name}.png", "what": what + " —— 全文 (窗口临时拉高到能放下整段)", "viewport": f"{vp['width']}px 宽",
                     "source": "本机公开档实例 (真实接口)" if real else "私有档对照: 真静态文件 + 浏览器侧假 /api/info"})
    page.set_viewport_size(vp)
    print("  ", name)


def new_page(browser, locale, size, storage=None):
    ctx = browser.new_context(locale=locale, viewport={"width": size[0], "height": size[1]}, device_scale_factor=2,
                              storage_state=storage)
    page = ctx.new_page()
    page.on("pageerror", lambda e: problems.append(f"页面脚本报错: {e}"))
    page.on("console", lambda m: problems.append(f"console.error: {m.text}")
            if m.type == "error" and "favicon" not in m.text and "404" not in m.text and "429" not in m.text else None)
    return ctx, page


def reopen(page):
    """重新打开页面, 不要求落在空状态 (P.ready 等的是空状态的标题)。"""
    page.goto(BASE)
    page.wait_for_selector("#model-select option", state="attached")
    page.wait_for_timeout(300)


def open_about(page):
    page.click("#about-btn")
    page.wait_for_selector("#about:not([hidden])")


def open_settings(page):
    page.click("#settings-btn")
    page.wait_for_selector("#settings-panel:not([hidden])")


def answer(page, timeout_s=180):
    """点第一道示例题, 等真答案流完。"""
    page.click(".examples .example >> nth=0")
    page.wait_for_selector(".turn-tools .flag-btn", state="attached", timeout=timeout_s * 1000)
    page.hover(".turn.assistant")


_BURN = """async (n) => {
  const out = [];
  for (let i = 0; i < n; i++) {
    const c = new AbortController();
    const r = await fetch('/api/ask_stream', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: 'ping ' + i, history: [], corpus: 'auto', web: false, dossier: 'auto', model: 'haiku-5-5' }),
      signal: c.signal });
    let code = null;
    if (!r.ok) { try { code = (await r.json()).detail.code; } catch (_) {} }
    out.push([r.status, code]);
    c.abort();                       // 开流即断: 题已经计数, 不必等答案
    if (!r.ok) break;
  }
  return out;
}"""


def main():
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "webchat"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    with sync_playwright() as pw:
        browser = P.launch(pw)

        print("桌面 · 中文")
        ctx, page = new_page(browser, "zh-CN", DESKTOP)
        P.ready(page, BASE)
        info = page.evaluate("fetch('/api/info').then(r => r.json())")
        assert info.get("tier") == "public", f"这不是公开档实例: {info.get('tier')}"
        shot(page, "01_desktop_zh_empty", "公开档 · 桌面 · 中文 · 空状态 (第一次打开看到的)")
        open_about(page)
        shot(page, "02_desktop_zh_about", "公开档 · 桌面 · 中文 · 关于 (打开时的第一屏)")
        full_about(page, "03_desktop_zh_about_full", "公开档 · 桌面 · 中文 · 关于")
        page.keyboard.press("Escape")
        open_settings(page)
        shot(page, "04_desktop_zh_settings", "公开档 · 桌面 · 中文 · 设置面板 (没选服务商 = 用本站额度)")
        page.select_option("#byok-provider", "anthropic")
        page.fill("#byok-key", "sk-" + "ant-demo-not-a-real-key-000")       # 演示用的假 key, 只进这个浏览器上下文, 不发请求
        shot(page, "05_desktop_zh_settings_own_key", "公开档 · 桌面 · 中文 · 设置面板 · 填了自己的 key (假 key, 没有发出去)")
        page.click("#byok-clear")
        page.select_option("#byok-provider", "")
        page.keyboard.press("Escape")
        answer(page)
        shot(page, "06_desktop_zh_answered", "公开档 · 桌面 · 中文 · 答完一题 (真答题; 徽标变成 9/10)")
        page.click(".sources summary")
        page.evaluate("document.getElementById('messages').scrollTop = 1e9")
        shot(page, "07_desktop_zh_answered_sources", "公开档 · 桌面 · 中文 · 同一题, 展开来源")

        print("  把这个访客的 10 题用完 (开流即断)")
        burned = page.evaluate(_BURN, 12)
        codes = [c for _s, c in burned if c]
        assert codes == ["free_quota_exhausted"], f"没有走到真实的额度拒绝: {burned}"
        used_before_refusal = len(burned) - 1
        page.click("#new-chat")
        P.ready(page, BASE)
        shot(page, "08_desktop_zh_exhausted_empty", "公开档 · 桌面 · 中文 · 额度用完后再打开 (徽标 0/10 + 输入框下的提示)")
        page.fill("#input", "LB 域里 LBORRES 和 LBSTRESC 有什么区别?")
        page.press("#input", "Enter")
        page.wait_for_selector(".open-settings", timeout=30000)
        shot(page, "09_desktop_zh_exhausted_refused", "公开档 · 桌面 · 中文 · 额度用完后再问一题 (服务端真实返回 429)")
        page.click("#quota-badge")
        page.wait_for_selector("#about:not([hidden])")
        shot(page, "10_desktop_zh_quota_rules", "公开档 · 桌面 · 中文 · 点额度徽标 → 关于里的「免费额度」一节")
        page.keyboard.press("Escape")
        exhausted_state = ctx.storage_state()
        ctx.close()

        print("手机 · 额度用完 (沿用上面那个访客)")
        ctx, page = new_page(browser, "zh-CN", MOBILE, exhausted_state)
        reopen(page)
        shot(page, "11_mobile_zh_exhausted", "公开档 · 手机 390px · 中文 · 额度用完 (上一题被拒的会话)")
        page.click("#lang-btn")
        shot(page, "12_mobile_en_exhausted", "公开档 · 手机 390px · 英文 · 额度用完 (同一个会话, 切到英文)")
        ctx.close()

        print("桌面 · 英文")
        ctx, page = new_page(browser, "en-US", DESKTOP)
        P.ready(page, BASE)
        shot(page, "13_desktop_en_empty", "公开档 · 桌面 · 英文 · 空状态 (英文浏览器第一次打开)")
        open_about(page)
        shot(page, "14_desktop_en_about", "公开档 · 桌面 · 英文 · 关于 (第一屏)")
        full_about(page, "15_desktop_en_about_full", "公开档 · 桌面 · 英文 · 关于")
        page.keyboard.press("Escape")
        open_settings(page)
        page.select_option("#byok-provider", "openai")
        shot(page, "16_desktop_en_settings", "公开档 · 桌面 · 英文 · 设置面板 (选了服务商, 还没填 key)")
        page.select_option("#byok-provider", "")
        page.keyboard.press("Escape")
        answer(page)
        shot(page, "17_desktop_en_answered", "公开档 · 桌面 · 英文 · 答完一题 (真答题, 英文示例题)")
        ctx.close()

        print("手机 · 中文")
        ctx, page = new_page(browser, "zh-CN", MOBILE)
        P.ready(page, BASE)
        shot(page, "18_mobile_zh_empty", "公开档 · 手机 390px · 中文 · 空状态")
        page.evaluate("document.getElementById('messages').scrollTop = 1e9")
        shot(page, "19_mobile_zh_empty_scrolled", "公开档 · 手机 390px · 中文 · 空状态往下滑 (四段说明)")
        page.click("#expand-side")
        shot(page, "20_mobile_zh_sidebar", "公开档 · 手机 390px · 中文 · 侧栏 (抽屉, 盖在内容上)")
        page.click("#side-backdrop", position={"x": 370, "y": 500})
        open_settings(page)
        page.select_option("#byok-provider", "deepseek")
        shot(page, "21_mobile_zh_settings", "公开档 · 手机 390px · 中文 · 设置面板")
        page.click("#byok-more")
        page.wait_for_selector("#about:not([hidden])")
        shot(page, "22_mobile_zh_about_key", "公开档 · 手机 390px · 中文 · 关于 · 从设置里点「详细说明」→ key 一节")
        full_about(page, "23_mobile_zh_about_full", "公开档 · 手机 390px · 中文 · 关于")
        page.keyboard.press("Escape")
        open_settings(page)
        page.select_option("#byok-provider", "")
        page.keyboard.press("Escape")
        answer(page)
        shot(page, "24_mobile_zh_answered", "公开档 · 手机 390px · 中文 · 答完一题 (真答题)")
        ctx.close()

        print("手机 · 英文")
        ctx, page = new_page(browser, "en-US", MOBILE)
        P.ready(page, BASE)
        shot(page, "25_mobile_en_empty", "公开档 · 手机 390px · 英文 · 空状态")
        page.evaluate("document.getElementById('messages').scrollTop = 1e9")
        shot(page, "26_mobile_en_empty_scrolled", "公开档 · 手机 390px · 英文 · 空状态往下滑 (四段说明)")
        open_about(page)
        full_about(page, "27_mobile_en_about_full", "公开档 · 手机 390px · 英文 · 关于")
        ctx.close()

        print("私有档对照 (假 /api/info)")
        with P.Live() as live:
            ctx, page = new_page(browser, "zh-CN", DESKTOP)
            P.stub(page, P.PRIVATE_INFO)
            P.ready(page, live.url)
            shot(page, "28_private_stub_desktop_zh_empty", "私有档对照 · 桌面 · 中文 · 空状态 (只多了右上角的 EN 和关于两个入口)", real=False)
            open_about(page)
            shot(page, "29_private_stub_desktop_zh_about", "私有档对照 · 桌面 · 中文 · 关于 (没有额度 / key / 记录三节)", real=False)
            ctx.close()
            ctx, page = new_page(browser, "ja-JP", MOBILE)
            P.stub(page, P.PRIVATE_INFO)
            P.ready(page, live.url)
            shot(page, "30_private_stub_mobile_ja-browser_empty", "私有档对照 · 手机 390px · 日文浏览器 (维持中文) · 空状态", real=False)
            ctx.close()
        browser.close()

    meta = {"commit": head, "webchat_dirty": bool(dirty), "base": BASE,
            "free_per_day": info["quota"]["free_per_day"], "free_model": [m["label"] for m in info["selectable_models"]],
            "providers": [p["label"] for p in info["providers"]],
            "burn": f"答了 1 题后又发了 {used_before_refusal} 次开流即断的请求, 下一次得到 429 free_quota_exhausted",
            "problems": problems, "shots": manifest}
    (OUT / "manifest.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\n{len(manifest)} 张; 提交 {head}{' (webchat 有未提交改动)' if dirty else ''}; 问题: {problems or '无'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
