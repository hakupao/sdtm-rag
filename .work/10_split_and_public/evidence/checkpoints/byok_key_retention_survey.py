"""自带 key 留存复核: 每种服务商形状 x 每条调用路径 x 每种结局, 调用结束后进程里还有没有那把 key。

入口与线上相同: server.outbound.completion / acompletion -> providers.resolve -> litellm (不打补丁), 只把
注册表预设的官方地址换成本机假上游 (tests/fixtures/byok_stub_upstream.py, 单独进程)。不出站, 只用假 key。
每个场景一把新的假 key。全程关掉解释器的自动垃圾回收, 这样「谁清掉的」分得清, 每个场景看四样:
  1. litellm 客户端缓存 (cache_dict / ttl_dict / expiration_heap 三处)
  2. 调用刚结束、什么回收都没做时的全堆扫描
  3. 等服务自己的清扫 (providers._schedule_sweep) 跑完之后的全堆扫描 —— 探针不另做回收; 没有这个机制的代码版本此列为「—」
  4. 探针自己再做一次完整回收之后的全堆扫描
扫描方法及看不见的范围见 tests/key_retention_support.py。

运行 (检出根目录; 全量约 15 分钟):
  LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_survey.py [输出.md]
  可选: SHAPES=openai,anthropic  只跑部分形状
        SERVER_ROOT=<目录>       server/ 包从这个目录取 (用来在同一个探针下量修正前的代码:
                                 git archive <提交> server | tar -x -C <目录>)
"""
from __future__ import annotations

import asyncio
import gc
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
if os.environ.get("SERVER_ROOT"):
    sys.path.insert(0, os.environ["SERVER_ROOT"])
os.environ.setdefault("LITELLM_MODE", "PRODUCTION")

import litellm  # noqa: E402

import server  # noqa: E402
from server import providers  # noqa: E402
from tests import key_retention_support as ks  # noqa: E402

litellm.suppress_debug_info = True
HAS_SWEEP = hasattr(providers, "_schedule_sweep")
TIMEOUT_S = 1.5          # 假上游 slow 结局睡 6 秒 => 超时

# (路径, 结局名, 假上游结局, 额外参数)
SCENARIOS = [
    ("同步非流式", "成功", "ok", {}),
    ("同步非流式", "401", "e401", {}),
    ("同步非流式", "500", "e500", {}),
    ("同步非流式", "超时", "slow", {}),
    ("同步非流式", "回应没发完就断", "cut", {}),
    ("异步非流式", "成功", "ok", {}),
    ("异步非流式", "401", "e401", {}),
    ("异步非流式", "500", "e500", {}),
    ("异步非流式", "超时", "slow", {}),
    ("异步非流式", "回应没发完就断", "cut", {}),
    ("异步非流式", "等回应时被取消", "slow", {"cancel_after": 0.5}),
    ("异步流式", "成功", "ok", {}),
    ("异步流式", "401", "e401", {}),
    ("异步流式", "500", "e500", {}),
    ("异步流式", "开流超时", "slow", {}),
    ("异步流式", "中途断流", "cut", {}),
    ("异步流式", "读一段后关流 (访客断开)", "stall", {"read": 1}),
    ("异步流式", "开流途中被取消", "slow", {"cancel_after": 0.5}),
    ("异步流式", "读流途中被取消", "stall", {"cancel_after": 1.0}),
]


async def one(stub, shape: str, path: str, mode: str, extra: dict) -> dict:
    parts = ks.fresh_key_parts(shape)
    target = (ks.custom_target(stub, mode, timeout=TIMEOUT_S) if shape == "custom"
              else ks.target_for(shape, stub, mode, timeout=TIMEOUT_S))
    stub.reset()
    if HAS_SWEEP:
        ks.hold_sweep()
    t0 = time.monotonic()
    if path == "同步非流式":
        outcome = await asyncio.to_thread(ks.run_sync, parts, target, stub=stub)
    else:
        outcome = await ks.run_async(parts, target, stream=path == "异步流式", stub=stub, **extra)
    took = time.monotonic() - t0
    del target
    await ks.settle()
    stats = stub.stats()
    carried = sorted({h for r in stats for h, digest in r["creds"] if digest == ks.sha(parts)})
    cache = ks.litellm_client_cache_hits(parts)
    right_after = ks.find_key_holders(parts, collect=False, chains=False)
    swept = None
    if HAS_SWEEP:
        await ks.run_product_sweep()   # 真实的定时逻辑, 只是间隔调成 0.3 秒 (线上默认 2 秒)
        swept = ks.find_key_holders(parts, collect=False) if right_after else []
    left = swept if swept is not None else right_after
    final = ks.find_key_holders(parts, collect=True) if left else []
    gc.collect()
    return {"outcome": outcome, "took": took, "upstream_hits": len(stats), "carried": carried,
            "cache": cache, "right_after": right_after, "swept": swept, "final": final}


async def main() -> None:
    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    shapes = [*ks.registry_shapes(), "custom"]
    if os.environ.get("SHAPES"):
        shapes = [s for s in shapes if s in os.environ["SHAPES"].split(",")]
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                          cwd=ROOT).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "server"], capture_output=True, text=True,
                           cwd=ROOT).stdout.strip()
    import importlib.metadata as md

    src = Path(server.__file__).resolve().parent
    where = (f"工作区 {head}{' + 未提交的 server/ 改动' if dirty else ''}" if src == ROOT / "server"
             else "SERVER_ROOT 指的另一份 server/ (目录路径不写进输出)")
    lines = [f"# 自带 key 留存复核 —— server/ 取自: {where}; litellm {md.version('litellm')}, "
             f"openai {md.version('openai')}, Python {sys.version.split()[0]}; "
             f"服务自己的清扫: {'有' if HAS_SWEEP else '没有'}", "",
             "各列的数字 = 仍持有那把 key 的对象个数 (0 = 找不到)。", "",
             "| 形状 (litellm 模型串) | 路径 | 结局 | 调用方看到 | 上游被打次数 | key 放在请求的哪里 | "
             "litellm 客户端缓存 | 调用刚结束 | 服务自己清扫后 | 探针再完整回收后 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    details: list[str] = []
    stub = ks.Stub()
    gc.collect()
    gc.disable()
    try:
        for shape in shapes:
            model = "openai/<自定义>" if shape == "custom" else ks.registry_shapes()[shape][1].model
            for path, name, mode, extra in SCENARIOS:
                r = await one(stub, shape, path, mode, extra)
                swept = "—" if r["swept"] is None else str(len(r["swept"]))
                row = (f"| {shape} (`{model}`) | {path} | {name} | {r['outcome']} | {r['upstream_hits']} | "
                       f"{', '.join(r['carried']) or '—'} | {len(r['cache'])} | "
                       f"{len(r['right_after'])} | {swept} | {len(r['final'])} |")
                lines.append(row)
                print(row, f"({r['took']:.1f}s)", flush=True)
                if r["cache"] or r["swept"] or r["final"]:   # 只展开回收不掉的 (长期存活的) 持有者
                    details.append(f"\n### {shape} / {path} / {name}\n")
                    details += [f"- 缓存: {c}" for c in r["cache"]]
                    details += [f"- 服务自己清扫后: {h}" for h in (r["swept"] or [])[:6]]
                    details += [f"- 探针再完整回收后: {h}" for h in r["final"][:6]]
    finally:
        stub.close()
    text = "\n".join([*lines, "", "## 回收不掉的持有位置 (类型链, 不含 key; 每个场景至多 6 处)",
                      *(details or ["", "(没有)"])]) + "\n"
    if out_path:
        Path(out_path).write_text(text, encoding="utf-8")
    print("\n".join(details))


asyncio.run(main())
