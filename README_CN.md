<a id="top"></a>

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/banner-zh-dark.svg">
  <img src="docs/assets/brand/banner-zh-light.svg" width="100%" alt="sdtm-rag：SDTM Pedia 的多语言可溯源问答服务">
</picture>

<br>

[![Q&A site](https://img.shields.io/badge/Q%26A_site-sdtm.bojiang.org-4f46e5?style=flat-square)](https://sdtm.bojiang.org)
[![Knowledge base site](https://img.shields.io/badge/Knowledge_base-sdtm.bojiangz.com-0891b2?style=flat-square)](https://sdtm.bojiangz.com)
[![KB release](https://img.shields.io/badge/KB-kb--2026.12.23-0891b2?style=flat-square)](https://github.com/hakupao/sdtm-pedia/tree/kb-2026.12.23)
[![Python](https://img.shields.io/badge/Python-%E2%89%A53.11-0f172a?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Stack](https://img.shields.io/badge/Stack-FastAPI_%C2%B7_Chroma_%C2%B7_BM25-0f172a?style=flat-square&logo=fastapi&logoColor=white)](docs/architecture.md)
[![UI](https://img.shields.io/badge/UI-%E4%B8%AD%E6%96%87_%7C_English_%7C_%E6%97%A5%E6%9C%AC%E8%AA%9E-0f172a?style=flat-square)](https://sdtm.bojiang.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-475569?style=flat-square)](LICENSE)

**[在线问答](https://sdtm.bojiang.org)** · **[浏览知识库](https://sdtm.bojiangz.com)** · [架构说明](docs/architecture.md) · [English](README.md)

</div>

---

## 概述

**sdtm-rag** 是面向 CDISC SDTM（Study Data Tabulation Model，研究数据制表模型）的检索增强问答（RAG）服务。提问语言不限，回答使用与提问相同的语言；每条回答均列出所检索的知识库来源，并可打开对应的知识库文件。

语料为 [SDTM Pedia](https://github.com/hakupao/sdtm-pedia)：依据 SDTM v2.0、SDTMIG v3.4 与 CDISC 受控术语整理的结构化 Markdown 知识库。本仓库以 git submodule `vendor/sdtm-pedia` 固定引用该知识库的发布 tag（当前为 `kb-2026.12.23`），每次部署均对应一个明确的知识库版本。

## 解决的问题

CDISC SDTM 标准文档篇幅浩繁，且权威版本仅以英文发布。确认某个变量属于哪个域、适用哪个码表、不完整日期如何填写，通常需要在多份 PDF 与规格表之间反复对照；对母语不是英语的读者而言，成本更高。通用聊天机器人可以流畅作答，但通常无法指出答案依据的是标准中的哪一处。

sdtm-rag 依据由标准整理而成的知识库作答并列出来源，每一处陈述都可以回到对应的知识库文件核对。

## 亮点

| | 数据 | 说明 |
|---|---|---|
| **覆盖范围** | **63** 个域（domain）· **1,917** 条变量定义（按域计；去重后 1,523 个）· **1,005** 个码表（codelist） · **37,939** 个术语 | 涵盖 SDTMIG v3.4 全部域与 CDISC 受控术语，切分为 **4,333** 个检索片段 |
| **检索质量** | 140 题标准题集的来源召回率 **99.2%**（138 题全部召回） | 仅评检索：衡量正确的出处是否被检索到，不评价模型回答的文字 |
| **混合检索** | 向量检索（Chroma）+ BM25，经 RRF 融合 | 对向量检索容易遗漏的 CT 编码、码表、变量与域的对应关系等问题，另由知识图谱确定性查找补充 |
| **可溯源回答** | 每条回答下列出编号来源，可打开对应的知识库文件 | 回答生成后再做校验：数量与知识图谱计数不符时，在回答后追加更正 |
| **多语言** | 界面提供中文、日文、英文；提问语言不限 | 界面语言跟随浏览器，深浅色跟随系统 |
| **公开演示** | 每天 10 题免费提问，或使用自己的 key 调用 8 家模型服务商 | key 保存在浏览器中、随每次提问发送；服务器仅在内存中使用，不写入磁盘或日志 |
| **工程质量** | 后端 4,183 个测试通过（无本地研究数据、索引、KB tag 或 zsh 的环境下跳过 61 个）· 前端 166 个测试全部通过 | 容器化部署，带健康检查；私有实例失败自动回滚，公开实例失败即停机待人工处理 |

以上数据于 2026-12-10 核对，其中测试数为 2026-12-23 实测（后端取自 CI），命令与证据见 [docs/project_details_CN.md](docs/project_details_CN.md#评测)。

## 在线体验

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/screenshots/qa-zh-dark.png">
  <img src="docs/assets/screenshots/qa-zh-light.png" width="100%" alt="问答站回答 AE 域中 AESER 与 AESEV 的区别，回答下方列出编号来源，可打开对应的知识库文件">
</picture>

- **问答站：[sdtm.bojiang.org](https://sdtm.bojiang.org)**，对所有人开放。免费提问由 Claude Haiku 5.5 作答（出错时可能改由备用模型作答，回答中会注明）；填入自己的 API key 后，可选用 Anthropic、OpenAI、Google Gemini、DeepSeek、通义千问、Kimi、智谱 GLM 或硅基流动的模型。
- **知识库站：[sdtm.bojiangz.com](https://sdtm.bojiangz.com)**，即每条回答所引用的结构化知识库。

演示站只包含依据 CDISC 公开发布的标准整理的语料。回答由模型生成，可能有误，请以 CDISC 发布的原文为准。额度与 key 的处理方式见 [docs/project_details_CN.md](docs/project_details_CN.md#现状与计划)。

## 架构

```mermaid
flowchart TB
    U["聊天界面<br/>(中 / 英 / 日)"] -->|SSE| API["FastAPI<br/>server/router.py"]
    API --> RET["混合检索<br/>Chroma + BM25, RRF"]
    API --> KG["结构化直查<br/>知识图谱 (meta.yaml)"]
    KB[("SDTM Pedia<br/>kb-2026.12.23")] -.->|ingest| RET
    KB -.->|build_meta| KG
    RET --> CTX["组装上下文"]
    KG --> CTX
    CTX --> LLM["LiteLLM Router<br/>可选模型与回退"]
    LLM --> GATE["答后校验"]
    GATE -->|"回答 + 编号来源"| U
```

完整的请求流程（含语料路由、自动续写和知识图谱校验器）见 [docs/architecture.md](docs/architecture.md)（英文）。

## 快速开始

需要：Python 3.11 及以上、[uv](https://docs.astral.sh/uv/)、一个 OpenAI API key（用于生成向量），以及回答模型用的 Anthropic API key（DeepSeek key 可选，仅作回退，见 `.env.example`）。

```bash
git clone --recurse-submodules --shallow-submodules https://github.com/hakupao/sdtm-rag.git
cd sdtm-rag                      # 已有 clone 的话: git submodule update --init --depth 1
uv sync --extra dev
cp .env.example .env             # 填 OPENAI_API_KEY 和 ANTHROPIC_API_KEY (DEEPSEEK_API_KEY 可选, 仅作回退)

# 用知识库建 Chroma 索引 (调用 OpenAI 生成向量, 写到 data/chroma/)
.venv/bin/python scripts/ingest.py

# 启动 API 和聊天界面。研究语料是私有数据, 需要把相关功能关掉:
SDTM_RAG_FEDERATION_ENABLED=false SDTM_RAG_DOSSIER_ENABLED=false \
  .venv/bin/uvicorn server.main:app --host 127.0.0.1 --port 8000
# 浏览器打开 http://127.0.0.1:8000
```

测试（CI 运行其中的 pytest 命令，前端测试在本地运行）：

```bash
.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
node --test webchat/tests/*.test.mjs
```

## 相关项目

| 仓库 | 定位 | 站点 |
|---|---|---|
| **[hakupao/sdtm-pedia](https://github.com/hakupao/sdtm-pedia)** | 知识库：将 SDTM 与 SDTMIG 转换为结构化 Markdown，并与原始文档核对 | [sdtm.bojiangz.com](https://sdtm.bojiangz.com) |
| **hakupao/sdtm-rag**（本仓库） | 基于该知识库的问答服务 | [sdtm.bojiang.org](https://sdtm.bojiang.org) |

检索、排序或回答生成方面的问题请提交到 [sdtm-rag issues](https://github.com/hakupao/sdtm-rag/issues)；知识库内容方面的问题请提交到 [sdtm-pedia issues](https://github.com/hakupao/sdtm-pedia/issues)。

## 文档

- [项目详情](docs/project_details_CN.md)：按模块列出的功能、附复现命令的评测、部署、演示站规则、目录结构
- [架构说明](docs/architecture.md)（英文）：请求流程、知识图谱与校验器
- [部署手册](deploy/README.md)：容器、CI、知识库更新与回滚
- [docs/](docs/)：设计文档、计划、复盘与证据

## 作者与许可证

作者：**Bojiang Zhang**，Clinical Data Engineer, Oncology · [bojiang.org](https://bojiang.org) · [GitHub @hakupao](https://github.com/hakupao)

代码以 [MIT 许可证](LICENSE) 发布 © 2026 hakupao。知识库内容另有仓库和使用条款：[hakupao/sdtm-pedia](https://github.com/hakupao/sdtm-pedia)。

本项目为个人开源项目，与 CDISC 无隶属、赞助或背书关系。

<div align="right"><a href="#top">返回顶部 ↑</a></div>
