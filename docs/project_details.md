# sdtm-rag: project details

[中文](project_details_CN.md) · [Back to README](../README.md)

This page keeps the detailed material that used to live in the README: the module-level feature list, the evaluation table with reproduce commands, deployment, the public-demo policy and the repository layout.

## What it is

sdtm-rag is a retrieval-augmented question-answering service for CDISC SDTM (Study Data Tabulation Model). Its corpus is the Markdown knowledge base in [hakupao/sdtm-pedia](https://github.com/hakupao/sdtm-pedia), which covers 63 domains, controlled terminology, model concepts and implementation-guide chapters. This repo pins that knowledge base as the git submodule `vendor/sdtm-pedia`, always at a KB release tag `kb-YYYY.MM.DD` (currently `kb-2026.12.23`), so every deployment maps to a named KB version.

On top of plain RAG it adds a structured knowledge graph built from the same knowledge base (`data/meta/meta.yaml`), deterministic lookups for query types that embeddings miss, and gates that check answers after generation. It can also serve a second, private study corpus (EDC forms and study documents) next to the CDISC corpus. That data never enters git.

## Features

Each feature below is implemented in the module named next to it.

- **Hybrid retrieval**: Chroma dense search (OpenAI `text-embedding-3-small`) plus BM25 (`bm25s`) over the same chunks, fused with RRF (`server/rag.py`).
- **Structured lookup**: deterministic hits from `meta.yaml` for CT-code, codelist and variable-to-domain questions (`server/structured_lookup.py`).
- **Federated corpus routing**: an LLM picks the corpus (CDISC, study, or both), corrected by deterministic signals; errors fall back to "both" (`server/federation.py`).
- **Answer guardrails**:
  - a counting gate that appends a correction when an answer contradicts the graph counts (`server/grounding.py`);
  - a study-dossier answer gate that checks OIDs and coverage and regenerates once on failure (`server/dossier_gate.py`);
  - an offline CT-code grounding checker (`eval/prod_wirein/check_code_grounding.py`).
- **Multi-model selection with honest fallback**: you pick the model in the UI; when a fallback model answers instead, the UI says so (`server/llm_config.py`, `selectable_models` in `server/config.py`).
- **Auto-continue**: when an answer hits the output-token limit, the server continues it automatically, and any truncation that remains is shown in the UI (`server/router.py`).
- **Web reference channel**: optional Tavily search as a model tool, with a bounded number of rounds and visible failure status (`server/web_search.py`).
- **Knowledge graph tools**:
  - an advisory cross-domain validator for uploaded study datasets (`server/graph_validator.py`, `POST /api/validate-study`);
  - an offline single-file KG viewer (`viewer/` → `viewer/dist/kg_viewer.html`).
- **Evaluation harness**: gold question sets with retrieval-only scoring (no LLM answer calls) and LLM-judge modes (`eval/run_eval.py`).
- **Public tier**: an instance switch that leaves out the study data and internal endpoints (`server/instance.py`), per-visitor and per-IP free quotas with a daily cap on server-key spending (`server/quota.py`), and bring-your-own-key for several answer-model providers (`server/providers.py`, `server/provider_registry.yaml`).
- **Sharing hardening**: an optional shared-password login gate and rate limit (off by default), plus security headers such as CSP (on by default) (`server/auth.py`).

## Evaluation

Every number below comes from an evidence file in this repo and has a command to reproduce it.

| Measure | Result | Reproduce |
|---|---|---|
| CDISC gold set, 140 questions, retrieval-only source recall | **0.9917** (below 1.0: q126, q38); re-run on 2026-12-10 with the same result | `.venv/bin/python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output <out.json>` |
| Private study gold set, 48 questions, retrieval-only source recall | **0.875** (needs the gitignored study data) | `.venv/bin/python -m eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup --collection study_st01 --kb-root data/study/st01/cards --output <out.json>` |
| Tests | Backend, in the same environment as CI (shallow submodule, no local `data/study`, no Chroma index, Playwright with headless Chromium installed; CI installs it since 2026-12-18 and fails if any browser test is skipped): 4,183 passed, 61 skipped, 3 deselected (`-m "not slow"`), measured in CI on 2026-12-23. The 61 skips, as listed by `-rs`: 54 need local study data, 5 need a local index, 1 needs a `kb-*` tag in the submodule, 1 needs zsh. Without Playwright the browser tests skip as well (on 2026-12-18, at the commit of that day: 3,750 passed, 63 skipped). Frontend: 166 passed (2026-12-23) | `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs`; `node --test webchat/tests/*.test.mjs` |

Evidence: The backend and frontend test counts are in [ci_run367_excerpt.txt](../.work/14_boot_isolation_probe/evidence/deploy/ci_run367_excerpt.txt) and [tests_cf48fe2.txt](../.work/14_boot_isolation_probe/evidence/deploy/tests_cf48fe2.txt). [p0_baseline.md](../.work/10_split_and_public/evidence/checkpoints/p0_baseline.md) is the frozen baseline from 2026-11-25. [r1_reorg.md](../.work/10_split_and_public/evidence/checkpoints/r1_reorg.md) records the re-run after the repo reorganization: identical per-question recall (its test count is older than the one above). Retrieval-only mode makes no LLM answer calls; it only needs the embedding key. q126 is a documented permanent limit ([s4_full_eval_closure.md](evidence/checkpoints/s4_full_eval_closure.md)).

Design notes, plans, retrospectives and the full evidence trail are under [docs/](./).

## Deployment

Production runs as a container (`deploy/container/`). On pushes to `main` that touch runtime paths, CI tests, builds, deploys and health-checks the service, and rolls it back automatically if the check fails. While the public deployment switch is on, the same run then deploys the public demo instance as well; once the live public container has been touched, a failure there stops the instance for manual handling instead of rolling back to the old image. Procedure and rollback: [deploy/README.md](../deploy/README.md).

## Status and roadmap

- **Public demo**: [https://sdtm.bojiang.org](https://sdtm.bojiang.org), open to everyone since 2026-11-30. It runs the same image as the private instance in its public tier, behind a Cloudflare Tunnel.
  - Free questions: 10 per visitor (browser) per day and 50 per IP address per day, reset at 00:00 UTC, and the site's own API spending is capped at 5 USD per day. Free questions are answered by Claude Haiku 5.5 and do not search the web.
  - Bring your own key (BYOK): enter an API key in Settings to ask with Anthropic, OpenAI, Google Gemini, DeepSeek, Qwen (Alibaba Cloud Model Studio), Kimi (Moonshot AI), Zhipu GLM or SiliconFlow. Those questions do not use the free quota and are billed to your provider account. The key is stored, unencrypted, in your browser's localStorage; the server uses it in memory only and does not write it to disk or to logs.
  - Content: only the CDISC corpus built from the publicly released standards (SDTM v2.0, SDTMIG v3.4, controlled terminology). The private study corpus is not on the demo.
  - Interface: Chinese, Japanese or English. The default follows the browser language and falls back to English; a manual choice is remembered. The light or dark theme follows the system setting and can be overridden in Settings. Questions may be asked in any language.
  - Not an official product: the demo is not affiliated with, sponsored by or endorsed by CDISC. Answers are model-generated and can be wrong; check the documents CDISC publishes.
- **Private instance**: the LAN-internal service with the study corpus keeps running next to the demo.
- The repo was split out of the sdtm-pedia monorepo in 2026-11; current status is in `docs/PROGRESS.md`.

## Repository layout

| Path | Contents |
|---|---|
| `server/` | FastAPI app: routing, retrieval, LLM config, gates, validators |
| `webchat/` | Chat UI (static, served by the API) |
| `ui/` | Streamlit debug UI |
| `scripts/` | Ingest, KG build, study pipeline, red-line scanner |
| `eval/` | Gold sets and evaluation harness |
| `tests/` | pytest suite |
| `viewer/` | KG viewer sources and generated `dist/kg_viewer.html` |
| `deploy/` | Container, compose, deploy runbook |
| `docs/` | Architecture, design, plans, retrospectives, evidence, history |
| `vendor/sdtm-pedia` | Knowledge base (git submodule) |
