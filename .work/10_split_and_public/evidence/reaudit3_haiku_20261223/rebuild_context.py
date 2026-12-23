"""第三次规则 A 抽检: 本机按公开档复原每题送给答题模型的 messages, 与线上返回的来源逐个比对。不调答题模型。
做法同 2026-12-10 (../probes/p3_5_reaudit_context.py): 照 server/router.py ask_stream() 的公开档路径 (联邦 / 研读包 / study / 联网 / PDF 都关)
rag.retrieve → answerer.resolve → format_context → augment_context → build_messages; 引擎参数照 server/main.py lifespan (含 2026-12-22 上线的三个开关)。
读本机仓根 .env, 只取 OPENAI_API_KEY 这一行, 用途是算这 7 个题面的检索向量; 取值只放进本进程, 不打印、不写文件。
第三个参数是仓外的数据根, 里面只有 chroma/ 与 meta/ 两个副本 (chromadb 打开库会写文件; 公开档的启动自检看到 data/study 会拒绝启动, 第一次运行就停在那里, 见 context_compare_failed_1.txt)。
用法 (仓根): .venv/bin/python <本文件> <线上输出目录> <输出目录> <数据根副本>"""
import json, os, sys
from pathlib import Path

live, out, data = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]).resolve()
assert data != Path("data").resolve() and not (data / "study").exists(), "要用不带 study 的副本"
key = [l.split("=", 1)[1].strip().strip("'\"") for l in open(".env", encoding="utf-8") if l.startswith("OPENAI_API_KEY=")][-1]
M = "anthropic/claude-haiku-5-5"
for k in [k for k in os.environ if k.upper().startswith("SDTM_RAG_")]: del os.environ[k]
os.environ.update({"OPENAI_API_KEY": key, "LITELLM_MODE": "PRODUCTION", "SDTM_RAG_INSTANCE": "public", "SDTM_RAG_WEB_SEARCH_ENABLED": "false",
                   "SDTM_RAG_DATA_DIR_OVERRIDE": str(data), "SDTM_RAG_CHROMA_DIR_OVERRIDE": str(data / "chroma"), "SDTM_RAG_VISITOR_SECRET": "local-context-rebuild-only", "SDTM_RAG_QUOTA_TRUSTED_PROXIES": "127.0.0.2",
                   "SDTM_RAG_SELECTABLE_MODELS": json.dumps([{"id": "haiku-5-5", "label": "Claude Haiku 5.5", "model": M, "verified": False, "max_output_tokens": 16000}]),
                   **{f"SDTM_RAG_{t}_MODEL": M for t in ("DEFAULT", "HARD", "LIGHT", "FALLBACK")}, **{f"SDTM_RAG_{t}_MAX_OUTPUT_TOKENS": "16000" for t in ("DEFAULT", "HARD", "LIGHT", "FALLBACK")}})
# server/config.py 会把整份 .env 装进环境; 这里不要那些 (公开站不用它), 先把 load_dotenv 换成空操作
import dotenv
dotenv.load_dotenv = lambda *a, **k: False
sys.path.insert(0, os.getcwd())
from server.config import Settings  # noqa: E402
s = Settings(_env_file=None)
assert s.instance == "public" and not (s.federation_enabled or s.dossier_enabled or s.web_search_enabled or s.study_lookup_enabled)
levers = {k: getattr(s, k) for k in ("domain_attribute_facts_enabled", "spec_seat_by_ask_enabled", "generic_var_usage_inject_enabled")}
assert all(levers.values()), levers
from server.domain_expand import build_expander  # noqa: E402
from server.main import maybe_build_answerer  # noqa: E402
from server.rag import RAGEngine  # noqa: E402
from server.structured_answer import augment_context  # noqa: E402

rag = RAGEngine(chroma_dir=s.chroma_dir, kb_root=s.kb_root, collection_name=s.collection_name, embedding_model=s.embedding_model, top_k=s.top_k,
                structured_lookup_enabled=s.structured_lookup_enabled, domain_definition_seat=s.domain_definition_seat_enabled,
                domain_expander=build_expander(s) if s.domain_expand_enabled else None, hybrid_enabled=s.hybrid_enabled, hybrid_fusion=s.hybrid_fusion,
                hybrid_alpha=s.hybrid_alpha, hybrid_pool=s.hybrid_pool, bm25_query_stopwords=s.bm25_query_stopwords_enabled,
                spec_seat_by_ask=s.spec_seat_by_ask_enabled, generic_var_usage_inject=s.generic_var_usage_inject_enabled,
                prompt_guardrail_enabled=s.prompt_guardrail_enabled, web_search_enabled=s.web_search_enabled)
answerer = maybe_build_answerer(s)
out.mkdir(parents=True, exist_ok=True)
print("开关", levers, "| 集合", s.collection_name, rag.collection.count(), "条 | top_k", s.top_k)
for f in sorted(live.glob("*_a?_stream.json")):
    rec = json.loads(f.read_text(encoding="utf-8"))
    if rec["outcome"] != "complete": continue
    q, web = rec["question"], rec["sources"]["sources"]
    chunks = rag.retrieve(q, domain=None, file_type=None, top_k=None)
    facts = answerer.resolve(q) if answerer else None
    context = rag.format_context(chunks)
    if facts is not None: context = augment_context(facts, context)
    messages = rag.build_messages(q, context, None)
    a, b = [c.chunk_id for c in chunks], [x["chunk_id"] for x in web]
    text = {c.chunk_id: c.text[:300] for c in chunks}
    diff_prev = [x["chunk_id"] for x in web if x["chunk_id"] in text and x["text_preview"] != text[x["chunk_id"]]]
    (out / f"{rec['id']}_messages.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / f"{rec['id']}_chunks.json").write_text(json.dumps([{"chunk_id": c.chunk_id, "source": c.source, "section": c.section, "text": c.text} for c in chunks], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(rec["id"], "编号与顺序相同", a == b, "| 编号集合相同", set(a) == set(b), f"| 本机 {len(a)} 线上 {len(b)} | 前 300 字不同的块 {diff_prev} | 事实段", "有" if facts is not None else "无",
          "| 只在本机", sorted(set(a) - set(b)), "| 只在线上", sorted(set(b) - set(a)))
