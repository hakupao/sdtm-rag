"""13_retrieval_gaps 探针公共件: 照 server/main.py lifespan 的生产默认构型造 CDISC 引擎 + answerer。
只读 data/chroma; 查询嵌入调 OpenAI embedding (key 由 server.config 从 .env 读, 不打印)。
用法 (仓根): .venv/bin/python -m <probe 模块> 或 PYTHONPATH=. .venv/bin/python <probe 路径>
"""
from server.config import settings as s
from server.domain_expand import build_expander
from server.main import maybe_build_answerer
from server.rag import RAGEngine


def build_engine(**over):
    kw = dict(
        chroma_dir=s.chroma_dir, kb_root=s.kb_root, collection_name=s.collection_name,
        embedding_model=s.embedding_model, top_k=s.top_k,
        structured_lookup_enabled=s.structured_lookup_enabled,
        domain_definition_seat=s.domain_definition_seat_enabled,
        domain_expander=build_expander(s) if s.domain_expand_enabled else None,
        hybrid_enabled=s.hybrid_enabled, hybrid_fusion=s.hybrid_fusion,
        hybrid_alpha=s.hybrid_alpha, hybrid_pool=s.hybrid_pool,
        bm25_query_stopwords=s.bm25_query_stopwords_enabled,
    )
    # 2026-12-22 第二段: 产品代码有了新开关之后照 main.py 一并传 (旧提交的 RAGEngine 没有这两个参数)
    import inspect
    params = inspect.signature(RAGEngine.__init__).parameters
    if "spec_seat_by_ask" in params:
        kw.update(spec_seat_by_ask=s.spec_seat_by_ask_enabled,
                  generic_var_usage_inject=s.generic_var_usage_inject_enabled)
    kw.update(over)
    return RAGEngine(**kw)


def build_answerer():
    return maybe_build_answerer(s)
