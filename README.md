<a id="top"></a>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/banner-en-dark.svg">
  <img src="docs/assets/brand/banner-en-light.svg" width="100%" alt="sdtm-rag: the multilingual, source-grounded Q&amp;A service of SDTM Pedia">
</picture>

<br>

[![Q&A site](https://img.shields.io/badge/Q%26A_site-sdtm.bojiang.org-4f46e5?style=flat-square)](https://sdtm.bojiang.org)
[![Knowledge base site](https://img.shields.io/badge/Knowledge_base-sdtm.bojiangz.com-0891b2?style=flat-square)](https://sdtm.bojiangz.com)
[![KB release](https://img.shields.io/badge/KB-kb--2026.11.28-0891b2?style=flat-square)](https://github.com/hakupao/sdtm-pedia/tree/kb-2026.11.28)
[![Python](https://img.shields.io/badge/Python-%E2%89%A53.11-0f172a?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Stack](https://img.shields.io/badge/Stack-FastAPI_%C2%B7_Chroma_%C2%B7_BM25-0f172a?style=flat-square&logo=fastapi&logoColor=white)](docs/architecture.md)
[![UI](https://img.shields.io/badge/UI-%E4%B8%AD%E6%96%87_%7C_English_%7C_%E6%97%A5%E6%9C%AC%E8%AA%9E-0f172a?style=flat-square)](https://sdtm.bojiang.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569?style=flat-square)](LICENSE)

**[Try the Q&A site](https://sdtm.bojiang.org)** · **[Browse the knowledge base](https://sdtm.bojiangz.com)** · [Architecture](docs/architecture.md) · [中文](README_CN.md)

</div>

---

## Overview

**sdtm-rag** is a retrieval-augmented question-answering service for CDISC SDTM (Study Data Tabulation Model). Questions may be asked in any language; answers are given in the same language, and every answer lists the knowledge-base sources it retrieved, each linked to the corresponding knowledge-base file.

Its corpus is [SDTM Pedia](https://github.com/hakupao/sdtm-pedia), a structured Markdown knowledge base built from SDTM v2.0, SDTMIG v3.4 and CDISC Controlled Terminology. This repository pins that knowledge base as the git submodule `vendor/sdtm-pedia` at a release tag (currently `kb-2026.11.28`), so every deployment maps to a named knowledge-base version.

## The problem

The CDISC SDTM documentation is extensive, and its authoritative versions are published in English only. Confirming which domain a variable belongs to, which codelist applies, or how a partial date is written usually means cross-referencing several PDFs and specification workbooks — a higher cost still for readers whose first language is not English. General-purpose chatbots answer such questions fluently, but rarely point to the passage of the standard on which an answer rests.

sdtm-rag answers from a knowledge base built from the standard and shows its sources, so every statement can be checked against the knowledge-base file it came from.

## Highlights

| | Figure | What it means |
|---|---|---|
| **Coverage** | **63** domains · **1,917** variable definitions across domains (1,523 unique names) · **1,005** codelists · **37,939** terms | The full SDTMIG v3.4 domain set and CDISC Controlled Terminology, indexed as **4,333** retrieval chunks |
| **Retrieval quality** | **99.2%** source recall on a 140-question gold set (138 of 140 fully recalled) | Retrieval-only measure: whether the correct sources are retrieved; it does not score the model's answer text |
| **Hybrid retrieval** | Dense (Chroma) + BM25, fused with RRF | Plus deterministic lookups from a knowledge graph for CT codes, codelists and variable-to-domain questions that embeddings miss |
| **Source-grounded answers** | Numbered sources under every answer, linked to the knowledge-base file | Post-answer checks append a correction when an answer contradicts the knowledge-graph counts |
| **Multilingual** | Interface in Chinese, Japanese and English; questions in any language | Language follows the browser; light and dark themes follow the system |
| **Open demo** | 10 free questions per day, or your own key for 8 model providers | Keys are stored in your browser and sent with each request; the server uses them in memory only and never writes them to disk or logs |
| **Engineering** | 4,183 backend tests passing (61 skipped in environments without local study data, indexes, KB tags or zsh) · 166 frontend tests passing | Container deployment with health checks; automatic rollback on the private instance, fail-stop on the public one |

Figures were checked on 2026-12-10, and the test counts on 2026-12-23 (backend in CI); commands and evidence are in [docs/project_details.md](docs/project_details.md#evaluation).

## Try it online

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/screenshots/qa-en-dark.png">
  <img src="docs/assets/screenshots/qa-en-light.png" width="100%" alt="The Q&amp;A site explaining the difference between AESER and AESEV, with numbered sources linked to the knowledge base">
</picture>

- **Q&A site: [sdtm.bojiang.org](https://sdtm.bojiang.org)** — open to everyone. Free questions are answered by Claude Haiku 5.5 (a fallback model may answer if it fails, and the answer then says so); with your own API key you can choose models from Anthropic, OpenAI, Google Gemini, DeepSeek, Qwen, Kimi, Zhipu GLM or SiliconFlow.
- **Knowledge base site: [sdtm.bojiangz.com](https://sdtm.bojiangz.com)** — the structured knowledge base that every answer cites.

The demo covers only the CDISC corpus built from the publicly released standards. Answers are generated by a model and can be wrong; the documents CDISC publishes are the authority. Usage limits and key handling: [docs/project_details.md](docs/project_details.md#status-and-roadmap).

## Architecture

```mermaid
flowchart TB
    U["Web chat<br/>(zh / en / ja)"] -->|SSE| API["FastAPI<br/>server/router.py"]
    API --> RET["Hybrid retrieval<br/>Chroma + BM25, RRF"]
    API --> KG["Structured lookup<br/>knowledge graph (meta.yaml)"]
    KB[("SDTM Pedia<br/>kb-2026.11.28")] -.->|ingest| RET
    KB -.->|build_meta| KG
    RET --> CTX["Context assembly"]
    KG --> CTX
    CTX --> LLM["LiteLLM Router<br/>selectable models, fallbacks"]
    LLM --> GATE["Post-answer checks"]
    GATE -->|"answer + numbered sources"| U
```

The full request flow, including corpus routing, auto-continue and the knowledge-graph validator, is described in [docs/architecture.md](docs/architecture.md).

## Quickstart

Requirements: Python ≥ 3.11, [uv](https://docs.astral.sh/uv/), an OpenAI API key for embeddings, and an Anthropic API key for the answer models (a DeepSeek key is optional and only used as the fallback; see `.env.example`).

```bash
git clone --recurse-submodules --shallow-submodules https://github.com/hakupao/sdtm-rag.git
cd sdtm-rag                      # in an existing clone: git submodule update --init --depth 1
uv sync --extra dev
cp .env.example .env             # fill OPENAI_API_KEY + ANTHROPIC_API_KEY (DEEPSEEK_API_KEY optional: fallback only)

# Build the Chroma index from the knowledge base (OpenAI embeddings, writes data/chroma/)
.venv/bin/python scripts/ingest.py

# Run the API + chat UI. The study corpus is private, so switch its features off:
SDTM_RAG_FEDERATION_ENABLED=false SDTM_RAG_DOSSIER_ENABLED=false \
  .venv/bin/uvicorn server.main:app --host 127.0.0.1 --port 8000
# open http://127.0.0.1:8000
```

Tests (CI runs the pytest command; the frontend tests run locally):

```bash
.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
node --test webchat/tests/*.test.mjs
```

## Related project

| Repository | Role | Site |
|---|---|---|
| **[hakupao/sdtm-pedia](https://github.com/hakupao/sdtm-pedia)** | The knowledge base: SDTM and SDTMIG converted to structured Markdown and verified against the source documents | [sdtm.bojiangz.com](https://sdtm.bojiangz.com) |
| **hakupao/sdtm-rag** (this repository) | The Q&A service built on that knowledge base | [sdtm.bojiang.org](https://sdtm.bojiang.org) |

Problems with retrieval, ranking or answer generation belong in [sdtm-rag issues](https://github.com/hakupao/sdtm-rag/issues); problems with the knowledge-base content belong in [sdtm-pedia issues](https://github.com/hakupao/sdtm-pedia/issues).

## Documentation

- [Project details](docs/project_details.md) — module-level feature list, evaluation with reproduce commands, deployment, demo policy, repository layout
- [Architecture](docs/architecture.md) — request flow, knowledge graph and validator
- [Deployment runbook](deploy/README.md) — container, CI, knowledge-base updates and rollback
- [docs/](docs/) — design notes, plans, retrospectives and the evidence trail

## Author and license

Developed by **Bojiang Zhang**, Clinical Data Engineer, Oncology · [bojiang.org](https://bojiang.org) · [GitHub @hakupao](https://github.com/hakupao)

Code is released under the [MIT License](LICENSE) © 2026 hakupao. The knowledge-base content has its own repository and terms: [hakupao/sdtm-pedia](https://github.com/hakupao/sdtm-pedia).

This is a personal open-source project. It is not affiliated with, sponsored by or endorsed by CDISC.

<div align="right"><a href="#top">Back to top ↑</a></div>
