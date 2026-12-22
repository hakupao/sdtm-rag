"""eval.run_eval 的外包装: 把查询嵌入缓存到磁盘, 让两趟 (或改动前后) 用**逐位相同**的查询向量。
目的: (1) 验证 study / CDISC top5 趟间波动是否来自 embedding API 的非确定性 (todo_later 第 10 条, 机制未查清);
(2) 改动前后对比时扣除这部分噪声。只包 RAGEngine._embed_query, 不改任何产品代码, 不改检索逻辑。
缓存键 = sha256(model + "\\n" + text); 缓存文件放 gitignored 的 data/study/st01/eval/runs/ 下 (study 问句不进 git)。

用法: .venv/bin/python .work/13_retrieval_gaps/evidence/eval_cached.py <cache.json> <eval.run_eval 的全部参数...>
"""
import hashlib
import json
import sys
from pathlib import Path

from server.rag import RAGEngine

cache_path = Path(sys.argv[1])
cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
_orig = RAGEngine._embed_query
stats = {"hit": 0, "miss": 0}


def _cached(self, text):
    key = hashlib.sha256(f"{self.embedding_model}\n{text}".encode()).hexdigest()
    if key in cache:
        stats["hit"] += 1
        return cache[key]
    stats["miss"] += 1
    cache[key] = _orig(self, text)
    return cache[key]


RAGEngine._embed_query = _cached
from eval.run_eval import main  # noqa: E402

rc = main(sys.argv[2:])
cache_path.parent.mkdir(parents=True, exist_ok=True)
cache_path.write_text(json.dumps(cache))
print(f"[eval_cached] embed cache hit={stats['hit']} miss={stats['miss']} size={len(cache)}", file=sys.stderr)
sys.exit(rc)
