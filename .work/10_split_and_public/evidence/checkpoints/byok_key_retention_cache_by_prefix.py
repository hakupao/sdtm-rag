"""litellm 客户端缓存里, 每个服务商各放进去什么 (直接调 litellm, 不经过本仓的修正)。

对注册表里**每个服务商**的第一条预设: 用假 key 各调一次同步 / 异步 (地址换成本机假上游), 列出缓存里新增的项 ——
值是什么类型、键字符串里有没有明文 key、值对象里有没有明文 key。

运行 (检出根目录):
  LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_cache_by_prefix.py
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITELLM_MODE", "PRODUCTION")

import litellm  # noqa: E402

from server import provider_registry  # noqa: E402
from tests import key_retention_support as ks  # noqa: E402

litellm.suppress_debug_info = True


async def main() -> None:
    stub = ks.Stub()
    cache = litellm.in_memory_llm_clients_cache
    print("| 服务商 (注册表 id) | litellm 模型串 | 调用 | 缓存新增项的值类型 | 键字符串含明文 key | 值对象含明文 key |")
    print("|---|---|---|---|---|---|")
    try:
        for p in provider_registry.load().providers:
            if p.api_base is None or not p.models:
                continue
            m = p.models[0]
            base = f"{stub.base}/ok{urlsplit(p.api_base).path.rstrip('/')}"
            for label, is_async in (("同步", False), ("异步", True)):
                parts = ks.fresh_key_parts(p.id)
                before = set(cache.cache_dict)
                kw = dict(model=m.model, api_key=ks.join(parts), api_base=base, max_tokens=8, num_retries=0,
                          timeout=10, messages=[{"role": "user", "content": "hi"}])
                if is_async:
                    await litellm.acompletion(**kw)
                else:
                    await asyncio.to_thread(litellm.completion, **kw)
                del kw
                new = [k for k in cache.cache_dict if k not in before]
                types = sorted({type(cache.cache_dict[k]).__name__ for k in new}) or ["(没有新增: 复用已有的)"]
                in_key = any(ks.join(parts) in k for k in cache.cache_dict if isinstance(k, str))
                in_val = any(getattr(v, "api_key", None) == ks.join(parts) for v in cache.cache_dict.values())
                print(f"| {p.label} (`{p.id}`) | `{m.model}` | {label} | {', '.join(types)} | "
                      f"{'是' if in_key else '否'} | {'是' if in_val else '否'} |", flush=True)
    finally:
        stub.close()


asyncio.run(main())
