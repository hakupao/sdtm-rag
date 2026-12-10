"""3.5 抽检重跑 (2026-12-10): 本机按公开档复原 /api/ask 送给答题模型的 messages, 不调答题模型.

照 server/router.py ask() 的公开档路径 (federation / dossier / study 关, PDF 通道默认关):
rag.retrieve -> answerer.resolve -> rag.format_context -> augment_context -> rag.build_messages.
RAGEngine / answerer 的构造照 server/main.py lifespan. 只读 chroma 副本 (由 SDTM_RAG_CHROMA_DIR_OVERRIDE 指定).
查询嵌入要调 OpenAI embedding (key 从环境变量读, 不打印).

用法 (仓根): 先导出 OPENAI_API_KEY 与公开档那组设置 (SDTM_RAG_INSTANCE=public、SDTM_RAG_WEB_SEARCH_ENABLED=false、
SDTM_RAG_CHROMA_DIR_OVERRIDE=<副本>、VISITOR_SECRET / QUOTA_TRUSTED_PROXIES / SELECTABLE_MODELS / 四档模型与输出上限,
取值照 .work/11_showcase_redesign/evidence/deploy/ui_instances.sh 的公开档; import server.main 时会跑公开档启动自检), 再
  .venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_reaudit_context.py <线上响应目录> <输出目录>
线上响应目录里是 q1_req.json .. q5_req.json (问题) 与 q1_resp.json .. q5_resp.json (线上返回);
输出 qN_messages.json (送模型的 messages) 与比对摘要 (stdout).
"""
import json
import sys
from pathlib import Path

from server.config import Settings
from server.main import maybe_build_answerer
from server.rag import RAGEngine
from server.domain_expand import build_expander  # noqa: F401  (与 main 同一构造入口)


def build(s):
    expander = build_expander(s) if s.domain_expand_enabled else None
    rag = RAGEngine(
        chroma_dir=s.chroma_dir, kb_root=s.kb_root, collection_name=s.collection_name,
        embedding_model=s.embedding_model, top_k=s.top_k,
        structured_lookup_enabled=s.structured_lookup_enabled,
        domain_definition_seat=s.domain_definition_seat_enabled, domain_expander=expander,
        hybrid_enabled=s.hybrid_enabled, hybrid_fusion=s.hybrid_fusion, hybrid_alpha=s.hybrid_alpha,
        hybrid_pool=s.hybrid_pool, bm25_query_stopwords=s.bm25_query_stopwords_enabled,
        prompt_guardrail_enabled=s.prompt_guardrail_enabled, web_search_enabled=s.web_search_enabled,
    )
    if s.structured_lookup_enabled:
        rag._vi_section_map()
    return rag, maybe_build_answerer(s)


def main(live_dir: Path, out_dir: Path):
    s = Settings()
    assert s.instance == "public", s.instance
    assert not (s.federation_enabled or s.dossier_enabled or s.web_search_enabled)
    out_dir.mkdir(parents=True, exist_ok=True)
    rag, answerer = build(s)
    from server.structured_answer import augment_context
    for i in range(1, 6):
        q = json.loads((live_dir / f"q{i}_req.json").read_text())["question"]
        live = [x["chunk_id"] for x in json.loads((live_dir / f"q{i}_resp.json").read_text())["sources"]]
        chunks = rag.retrieve(q, domain=None, file_type=None, top_k=None)
        facts = answerer.resolve(q) if answerer else None
        context = rag.format_context(chunks)
        if facts is not None:
            context = augment_context(facts, context)
        messages = rag.build_messages(q, context, None)
        (out_dir / f"q{i}_messages.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1))
        local = [c.chunk_id for c in chunks]
        print(f"Q{i} same_order={local == live} same_set={set(local) == set(live)} "
              f"n={len(local)} facts={'yes' if facts is not None else 'no'} "
              f"only_local={sorted(set(local) - set(live))} only_live={sorted(set(live) - set(local))}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
