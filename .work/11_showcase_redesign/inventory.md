# 现有能力盘点 (2026-12-10)

> 两个站一起盘点:
> - **A. 知识库站** https://sdtm.bojiangz.com (与 `sdtm-pedia.pages.dev` 的 HTML 逐行相同, 只多一段 Cloudflare 在自定义域上注入的脚本 —— 两个地址各 `curl -s …/zh/` 后 diff; 应是同一 Pages 项目的自定义域名, 未在 Cloudflare 后台核实) —— 源码在 sdtm-pedia 仓 `web/` (Astro 6 + React 19 + Tailwind 4, zh/en/ja)。主人 2026-12-10 指明「作品展示」主要指这个站。
> - **B. 问答演示站** https://sdtm.bojiang.org —— 本仓 `webchat/` (纯 JS) + `server/` 公开档。
>
> 所有数字都是当天查的, 每个数字后面附查法。截图见 `evidence/current/`。

---

## 1. 知识库 (sdtm-pedia `knowledge_base/`) 可以拿来展示的数字

| 项 | 数 | 口径 / 查法 |
|---|---|---|
| KB 版本 | `kb-2026.11.28` | 本仓 submodule: `git -C vendor/sdtm-pedia describe --tags` |
| 来源标准 | SDTM v2.0、SDTMIG v3.4、CDISC 受控术语 (2024 版) | sdtm-pedia `METHODOLOGY.md` §1 |
| 来源篇幅 | SDTMIG PDF 461 页 + SDTM Model PDF 74 页 | 同上 (声明值, 原 PDF 不在仓里) |
| 域 | **63** 个 (另有 DI 目录, 只有 assumptions, 不计入 63) | `data/meta/meta.yaml` 中 `counts_toward_63` 为真的 63 个; `ls vendor/sdtm-pedia/knowledge_base/domains \| wc -l` = 64 |
| 变量 | **1,917** (SDTMIG xlsx 全部变量行) / **1,523** (反向索引 VARIABLE_INDEX 收录的不重名变量: 24 通用 + 1,499 域专有) | `meta.yaml` 各域 `variables` 求和 = 1917; `VARIABLE_INDEX.md` 头部 |
| 受控术语 | **1,005** 个 codelist / **37,939** 个术语 | `meta.yaml` `codelists` 条数 与 `term_count` 求和 |
| Markdown 文件 | **296** (INDEX 写的 293 不含 ROUTING / VARIABLE_INDEX / DI 这类后加的文件; 对外建议写「近 300 个」或按 INDEX 口径写 293 并注明) | `find vendor/sdtm-pedia/knowledge_base -name '*.md' \| wc -l` |
| 体积 | 10 MB Markdown | `du -sh vendor/sdtm-pedia/knowledge_base` |
| 原子级逐字核验 | PDF 原子 12,487 / KB 原子 10,435; 覆盖率 **99.02%** (调整分母); HALLUCINATED **0**; 抽检内容误判率 3.3% (2/60); 遗留 437 条 UNSOURCED_MANUAL 未逐条裁定 | sdtm-pedia `METHODOLOGY.md` §2 末段、`archive/deep_verification/RETROSPECTIVE.md` 附表 |
| 公开不合格项记录 | NCR-001 (页码漂移)、NCR-002 (骨架内容被判 PASS), 均已关闭 | `METHODOLOGY.md` §4 |

**对外写数字的注意**: 63 / 1,005 / 37,939 三个数与 sdtm-pedia README 徽章一致, 可以直接用; 变量数要写明口径 (1,917 是规格表行, 1,523 是索引去重后); 「99.02%」必须带「原子级覆盖率、调整分母」的限定, 并链到 RETROSPECTIVE 里的遗留项, 不能写成「准确率 99%」。

## 2. 问答服务 (sdtm-rag) 可以拿来展示的数字

| 项 | 数 | 口径 / 查法 |
|---|---|---|
| 向量库切块 | **4,333** 条 (`sdtm_kb_v1`) | `.venv/bin/python -c "import chromadb;c=chromadb.PersistentClient('data/chroma');print(c.get_collection('sdtm_kb_v1').count())"`; 索引与 KB 同步: `.venv/bin/python -m scripts.check_index_freshness` → `OK … 477bac3ce565` |
| 评测: CDISC 140 题检索来源召回 | **99.2%** (138/140 题满分; 未满分 q38、q126, q126 是登记过的永久限制); 分类: 概念 97.3% / 跨域 99.0% / 混合 100% / 单域 100% | 2026-12-10 当场复跑: `.venv/bin/python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output <scratchpad>/cdisc140.json`。**只测检索 (正确的出处有没有被找回来), 不含模型答题**, 对外必须这样标 |
| 检索改造前后对比 | 纯向量 76.4% → 生产组合 97.5% (+21.1pt, 跨域题 53% → 95%) | `docs/evidence/checkpoints/s4_full_eval_closure.md` —— 2026-06 的配对实验, 用的是当时的题集和模型, 只能当「改造带来的增量」讲, 不能当现在的成绩 |
| 答题事实召回 82.6% | **不建议对外用**: 2026-06 旧模型配对、子串匹配指标有大量假阴性 (该文件自己说明了) | 同上 |
| 后端测试 | 3,781 个 (collected, 不是 passed; 另 3 个 slow 未选) | `.venv/bin/python -m pytest -m "not slow" --collect-only -q -o addopts=""` |
| 前端测试 | 130 个, 130 pass | `node --test webchat/tests/` |
| 后端规模 | `server/*.py` 13,166 行 | `wc -l server/*.py` |
| 项目历程 | 首个提交 2026-04-16 (monorepo 时代起算), 本仓 953 个提交 | `git log --reverse --format=%ci \| head -1`; `git rev-list --count HEAD` |
| 自带 key 服务商 | 8 家 (Anthropic、OpenAI、Gemini、DeepSeek、通义千问、Kimi、智谱 GLM、硅基流动) | `curl -s https://sdtm.bojiang.org/api/info` 的 `providers`; `server/provider_registry.yaml` |
| 公开额度 | 每浏览器每天 10 题, 每 IP 50 题, 服务端 key 每天封顶 5 USD; 免费题模型 Claude Haiku 5.5 | 本仓 README「Status and roadmap」; `/api/info` |

## 3. 后端已有、网页上没展示或藏得深的能力

「公开」列: ✅ 公开站可用 · ⛔ 公开档关闭或接口未注册 (`server/instance.py` `PUBLIC_API_PATHS` 只放行 health / info / ask / ask_stream / flag; `server/config.py` `PUBLIC_FORCED_OFF` = 联邦、study 直查、study 文档、研读包)。

| 能力 | 代码 | 公开 | 现在网页上的样子 | 展示价值 |
|---|---|---|---|---|
| 混合检索 (Chroma 向量 + BM25, RRF 融合) | `server/rag.py` | ✅ | 完全看不见 | 高: 架构图 + 评测数字的主角 |
| 结构化直查 (CT 码 / codelist / 变量→域, 来自 meta.yaml) | `server/structured_lookup.py` | ✅ | 看不见 | 高: 「embedding 漏掉的题用确定性查表补」是好故事 |
| 引用溯源 (每段写出处, 前端剥出处标记、底部列来源) | `server/rag.py` prompt + `webchat/js/citations.js` | ✅ | 「来源 (15)」默认折叠; 展开是原始 Markdown 切块 + `sim 0.600`, 不可点、不跳原文; 行内出处开关在设置里且标「调试用」 | **最高**: 这是和普通聊天机器人最大的区别, 现在藏着、长得像调试输出 |
| 计数闸 (回答里的数量与图谱计数矛盾时追加更正) | `server/grounding.py` | ✅ | 只在触发时追加一段文字, 没有任何说明 | 中: 适合在「怎么防胡说」一节讲 |
| 自动续写 (撞输出上限自动续, 剩余截断可见) | `server/router.py` | ✅ | 只有触发时的提示 | 低到中 |
| 多模型 + 诚实降级 (备用模型作答时界面写明) | `server/llm_config.py`, `webchat/js/notices.js` | ✅ | 免费档只有 1 个模型, 下拉只有一项; 首页常驻橙色警告「这个模型还没有通过本站的抽检」 | 中; 但**常驻警告对展示很伤**, 需要换说法或换位置 (见 proposal) |
| 自带 key, 8 家服务商, key 只在内存里用 | `server/providers.py`, `webchat/js/byok.js` | ✅ | 藏在齿轮设置里; 说明写得很细但在「关于」里很深 | 中: 可作为「隐私设计」卖点 |
| 额度与花费封顶 | `server/quota.py` | ✅ | 顶栏徽标 + 首页说明 | 低 (运维细节, 不是卖点) |
| 联网参考 (Tavily, 轮数有上限、失败可见) | `server/web_search.py` | ✅ 自带 key 时 / 免费题置灰 | `/api/info` 公开档 `web_search:false`, 现在根本不显示 | 低 |
| ⚑ 标记反馈 (问题+回答+备注落盘, 进 dogfood backlog) | `server/router.py /api/flag`, `webchat/js/flag.js` | ✅ | 每条回答下一个小按钮 | 低到中: 可讲「闭环改进」 |
| 中英界面 | `webchat/js/i18n.js` | ✅ | 顶栏 EN 按钮 | — (知识库站是三语, 两边不一致) |
| 联邦检索 (CDISC / 研究资料 / 两者, LLM 判库 + 确定性纠偏) | `server/federation.py` | ⛔ | 私有档才有 | 只能用文字 / 示意图讲, 不能放真实数据 |
| study 直查、研读包 (整本喂) + 答案闸 | `server/study_lookup.py`, `study_dossier.py`, `dossier_gate.py` | ⛔ | 私有档才有 | 同上; 红线: 研究 OID / 名称一律不出现 |
| PDF 画面通道 | `server/pdf_context.py` | ⛔ (私有档也默认关) | — | 不展示 |
| 多模型对比 + 裁判 `/api/ask_compare` | `server/compare.py` | ⛔ | — | 可在「工程」一节一句话带过 |
| 数据集校验 `/api/validate`、跨域图校验 `/api/validate-study` | `server/validator.py`, `graph_validator.py` | ⛔ | — | 同上 |
| 知识图谱查看器 (单文件离线 HTML, 244 KB) | `viewer/` → `viewer/dist/kg_viewer.html` | 未部署 | 只在仓里 | **高**: 只含 CDISC 公开标准的图谱就能做成一个可交互展示; 需先确认产物里没有研究数据 (它只读 meta.yaml) |
| 评测框架 (金标题集、只测检索模式、LLM 裁判) | `eval/` | — | 只在 README 表格 | 高: 「评测成绩」一节的依据 |

## 4. 现状的问题 (看截图得出)

### A. 知识库站 sdtm.bojiangz.com (`evidence/current/21–32_*`)
1. **主题错位**: 首屏标题「SDTM 知识库, 横跨四个 AI 平台」, 整页 5 段里 4 段讲 Claude / ChatGPT / Gemini / NotebookLM 的部署包和对比 —— 而多平台部署线 2026-06-15 已冻结 (sdtm-pedia `CLAUDE.md`「冻结线」)。真正在维护、最能体现能力的知识库本体和问答服务, 只有一个「在线试用 ↗」小按钮和页脚一行字。
2. **知识库本体在站上看不到**: 63 个域、术语表都不能浏览, 只有用户手册等 7 篇文档。访客无法「看一眼 AE 域长什么样」。
3. **陈旧/矛盾文字**: 首屏小标题「— V1.0 RELEASE」, 页脚写「v1.4」; 页脚「维护: … · 内部发布版」对公开作品站不合适。
4. **没有数字**: 63 域 / 37,939 术语 / 99.02% 核验覆盖率 / 140 题评测, 一个都没出现在首页。仓里已有 `CountUp` 组件 (`web/src/components/react/CountUp.tsx`) 但没有任何页面在用。
5. **没有方法论与作者**: 原子级核验、公开不合格项记录这些最「专业」的内容只在 METHODOLOGY 文档里; 没有作者介绍、联系方式。
6. 视觉: 米色纸底 + 衬线 + 等宽小字的编辑风, 统一但偏「文档」, 主人觉得老; 等宽 9–11px 小字在桌面上很难读; 手机首屏只放得下标题和按钮。

### B. 问答站 sdtm.bojiang.org (`evidence/current/01–15_*`)
1. 打开就是聊天框, 首屏只有一句话说明 + 3 道示例题 + 4 段规则说明 (额度、key), **规则说明占了首屏一半**。
2. 首页常驻橙色警告「这个模型还没有通过本站的抽检」—— 访客第一眼看到的是「不可信」。
3. 来源列表是原始 Markdown 切块 + 相似度, 像调试输出; 不能点到原文。
4. 「关于」是长条款式文字, 没有项目介绍、架构、成绩、作者。
5. 侧栏只有「新对话」, 宽屏下左侧 260px 基本是空的。
6. 小问题: favicon 404; Cloudflare 自动注入的统计脚本被本站 CSP 拦下, 控制台报错 (无功能影响, 但审阅者开控制台会看到)。
7. 视觉和 A 站是两套 (A: 衬线编辑风; B: 浅色 ChatGPT 风), 两站之间来回跳没有「同一个作品」的感觉。
