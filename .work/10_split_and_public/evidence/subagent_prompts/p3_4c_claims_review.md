# 3.4c 页面承诺核对 (规则 D: 独立审查者, 只读)

你的任务只有一件: **核对公开站页面上写给访客的每一句话是不是真的**。仓库: `<本工作区>` (分支 `hakupao/public-productize`, HEAD `ac4f8f2`)。
**只读**: 不改任何文件、不提交、不 push、不部署、不碰主仓 `<主仓>`、不碰任何远程机器。可以跑只读命令和测试。全程用中文写结论。

背景: 这是一个 CDISC SDTM 标准的检索问答站 (FastAPI `server/` + 静态前端 `webchat/`)。公开档 (`SDTM_RAG_INSTANCE=public`) 准备对所有人开放: 访客每天有免费题, 也可以在设置里填自己的模型服务商 API key (代码里叫 BYOK)。线上公开站部署在 Cloudflare Tunnel 后面 (`deploy/container/compose.public.yml`、`compose.tunnel.yml`、`deploy/README.md`「公开实例与隧道」)。

## 要核对的文字
全部在 `webchat/js/i18n.js` (每条 = `[中文, English]`) 和 `webchat/js/notices.js` (拒绝 / 降级 / 额度徽标的文案)。哪一档显示哪几段由 `webchat/js/about.js` 和 `webchat/app.js` 决定。重点是这三组, 但别的句子里有事实陈述的也要看:
1. **自带 key 的保存和使用**: `byok.hintPublic` `byok.hintPrivate` `about.byok.*` `notes.byok.p`
2. **额度规则**: `notes.quota.*` `about.quota.*`, 以及 `notices.js` 里额度徽标和各条拒绝文案
3. **数据范围与本站会记录 / 发送什么**: `notes.ask.p` `notes.scope.p` `about.what.*` `about.source.*` `about.official.p` `about.records.*` `about.feedback.*`

## 怎么核对
对每一句: 拆成一个个可检验的事实断言 → 去代码里找它的出处 (**自己找**, 不要找作者写的核实表来照抄; 仓库里如果已经有 `p3_4c_productize.md` 也先不要读) → 判定:
- **属实** (给 文件 + 函数名 + 行号, 行号以 `ac4f8f2` 为准)
- **不属实 / 说过头了** (给反例)
- **部分属实** (说清哪一半不成立, 或在什么配置 / 什么情形下不成立)
- **核实不了** (说清为什么: 例如取决于线上 `.env`、取决于第三方)

必须亲自走到的地方 (不限于此):
- key 的路径: 浏览器里存在哪、什么时候发、发给哪个接口 (`webchat/js/byok.js` `stream.js` `flag.js` `app.js`) → 服务端从哪读 (`server/providers.py` `credentials_from`)、放在哪 (`server/request_context.py`)、用在哪些调用上 (`BYOK_PURPOSES`、`resolve`、`_byok_call`)、发到哪个地址 (`server/provider_registry.yaml` 的 `api_base`)、会不会进日志 (`_redact_processor` `RedactFilter` `install_log_redaction`, `server/main.py` 的日志配置, uvicorn 自己的日志)、会不会进磁盘 (`server/quota_store.py` 的表结构, `server/router.py` 的 `flag`, 全仓 `open(` / `write` / `sqlite3`)、会不会回给客户端 (`_translate`, SSE `error` 事件, `continue_error` / `regenerate_error`)、调用结束后还在不在内存里 (litellm 的客户端缓存: `.venv/lib/python3.14/site-packages/litellm/llms/openai/common_utils.py` 的 `get_openai_client_cache_key` / `set_cached_openai_client`, `litellm/constants.py` 的 `_DEFAULT_TTL_FOR_HTTPX_CLIENTS`)。页面上「服务器只在内存中使用, 不写入磁盘、不写入日志」这句话, 请专门判断它在现在的代码下是否成立、有没有哪条路径能让它不成立。
- 额度: `server/quota.py` (`_DEFAULTS`、`admit`、`_reset_at`、`_free_remaining`、`reserve`、`_maybe_prune`)。每天几题、按什么计 (cookie / IP)、什么时候重置、用完之后会怎样、自带 key 是否真的不占免费题、自带 key 是否还有别的限制、免费题是否真的不联网。页面写「每个浏览器每天」「同一 IP 另有合计上限」「全站每天还有总预算」「计数保留 N 天」—— 逐个核对, 包括一道题失败 / 被拒时算不算一题 (页面如果暗示了什么, 是否属实)。
- 数据范围: 公开档是否真的不可能带研究数据 (`server/instance.py` `check_startup` / `check_chroma` / `check_request`, `server/config.py`); 知识库版本 (`vendor/sdtm-pedia/README.md`); 「与 CDISC 没有隶属…」与 `vendor/sdtm-pedia/DISCLAIMER.md` 是否一致。
- 记录: 日志里到底记问题的多少个字符、还记了什么别的 (全仓 `log.` 调用里带 `question` / `body.` / `history` / `answer` 的); `/api/flag` 存哪些字段; 问题文本发给了哪些外部服务 (embedding、答题模型、联网搜索、还有没有别的, 例如判库、改写、rerank 在公开档是否会发生)。
- **有没有该说而没说的**: 页面没提、但访客会在意的数据去向或记录 (你查到的, 逐条列出, 并说明它在公开档是否真的会发生)。
- **中英文是否同义**: 逐条比对, 英文有没有多说 / 少说 / 说得更绝对; 英文本身是否自然、有没有语病。
- 措辞: 协调方的要求是不出现「绝不」「完全」这类绝对化的词, 不承诺核实不了的事 (不替 Cloudflare 或模型服务商承诺), 不写夸大的宣传话, 口气直白、不要像法律声明。

可以用的东西: 本机有一个公开档实例在 `http://localhost:8791/` (真实服务端, 提问会真的花钱调用模型: **免费题不要发**; 用**假 key** 走自带 key 的路径可以发, 不超过 5 次, 它的日志在 `<执行会话的临时目录>/pub/server_shots.log`, 数据目录在同级的 `pub/data`)。分支上有两个作者写的探测脚本 `.work/10_split_and_public/evidence/checkpoints/p3_4c_key_memory_probe.py` 和 `p3_4c_key_e2e.py`, 可以读、可以跑, 但请对它们的结论保持怀疑 (脚本本身有没有漏洞也在审查范围内)。

## 输出
一张逐句的核对表 (key | 断言 | 判定 | 依据 文件:函数:行 | 备注), 三组各一张; 然后:「不属实 / 说过头」清单 (按严重程度)、「该说没说」清单、「中英不同义」清单、措辞问题清单; 最后一行总评: PASS / PASS-with-fixes / REVISE。没有把握的写「核实不了」, 不要猜, 也不要因为作者的测试是绿的就判属实。

> 留档说明 (2026-11-29): 派出时任务书里写的是本机的绝对路径; 入库后把三处路径换成了占位符 (`<本工作区>` / `<执行会话的临时目录>` / `<主仓>`), 其余一字未动。
