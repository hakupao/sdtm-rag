# P3 3.4c 产品化展示 (rag 侧) — checkpoint

> 2026-11-29。分支 `hakupao/public-productize` (从本地 main `4fe4694` 拉出), **没有 push、没有合并、没有部署、没有碰线上站和虚拟机**。
> 授权: 协调方 (bot) 按主人 2026-11-27 的授权派单; 文案和交互取舍由执行会话提出、协调方受托代裁 (见 §9);
> **成品由主人看截图点头** (PLAN 3.4c 的验收是「用户审一版截图」) —— 这一步还没有发生。
> 行号以 `a186c7b` 为准 (服务端文件自 `4fe4694` 起没有动过); 行号会随代码移动, 认函数名。
> **第二次派单 (同日, `task_136ed1d85f75`)**: 协调方看过截图、裁了 §9 的 12 条; 按裁定改了「未验证」那行提示 (§5) 并在 `deploy/README.md` 加了一行提醒。
> 代码终版因此从 `a186c7b` 变成 `d45bb16`; 新的测试数字、审查轮次、截图见 §12。§1–§4、§6–§8 记的是第一次交付时的情况 (§4 的逐句对照仍然有效, 那些句子没有再动)。

范围 (PLAN 3.4c 原文): 「公开站首页/空状态说明 (能问什么、示例题、额度规则、key 隐私说明: 不落盘不记日志)、中英界面、关于页链接回 sdtm-pedia」。
A 仓 README 和网站加「在线试用」入口不在这次范围 (开放之后的事)。

## 1. 盘点 (改动前, 用本机起的公开档实例看的)

本机公开档实例: `p3_4c_local_public.sh` (真实服务端 + 真实 `/api/info`; 与线上的差别写在脚本头)。改动前的截图和文字抓取: `docs/evidence/screenshots/p3_4c/before/`。

| 3.4c 要求 | 改动前已有 | 改动前缺 |
|---|---|---|
| 能问什么 | 一句「基于 CDISC SDTM IG / Model / 术语表的检索增强问答。回答附来源, 请以标准原文为准。」 | 没说不能问什么; 没说只含公开标准、不含研究数据 |
| 示例题 | 三道 (中文) | 英文版 |
| 额度规则 | 顶栏徽标「今日免费 N/10 题 · HH:MM 重置」; 用完后发一题才看到拒绝文案和「在设置里填自己的 API key」 | 没有任何地方解释规则: 按什么计、同一 IP 的合计上限、全站总预算、用完之后怎样、自带 key 是什么意思; 额度用完后再打开页面, 不发题就看不出来 |
| key 隐私说明 | 设置面板里一句「key 只存在本浏览器 (独立存储项), 只随请求头经本站转给所选服务商; 服务端不落盘、不写日志。用自己的 key 不占免费额度。」 | 没说浏览器里是明文存的; 没说经过 Cloudflare; 「只…经本站转给」容易读成不经第三方; 没说服务器内存里会不会留 (核实结果见 §3) |
| 中英界面 | 只有 `notices.js` 的拒绝 / 降级 / 额度文案有英文表, 但 `<html lang>` 固定是 `zh`, 英文表实际走不到; 英文浏览器看到的全是中文 | 英文界面; 切换入口; 记住选择 |
| 关于页链接回 sdtm-pedia | 没有关于; 页面上没有任何外链 | 关于入口; 数据来源与链接; 不是官方产品; 反馈入口 |
| (待办) 窄屏 | — | 390px 宽: 页面横向溢出 (`scrollWidth` 532 > 390), 侧栏占 260px 不收起, 标题被徽标挤到 46px 宽 (折成两个字一行)、设置面板一半在屏幕外 (`before/before_mobile_zh_settings.png`) |

复跑 (改动前的状态要检出 `4fe4694` 的 `webchat/`): 见 `docs/evidence/screenshots/p3_4c/before/before_public_dump.json` 里的 `mobile_overflow` / `en_browser_lang`。

## 2. 改了什么

| 文件 | 改动 | 在部署路径过滤里? |
|---|---|---|
| `webchat/js/i18n.js` (新) | 文案表 (每条 `[中文, English]`)、语言规则、`t()`、静态元素填字 | 是 (`webchat/**`) |
| `webchat/js/about.js` (新) | 公开档空状态四段说明 + 关于面板的内容 (按档位决定显示哪几节) | 是 |
| `webchat/index.html` | `data-i18n*` 标记; 语言切换钮、关于钮、关于面板、窄屏遮罩、额度用完提示行; 额度徽标改成按钮; key 说明改由 JS 按档位填 | 是 |
| `webchat/app.js` | 接线: 语言切换、关于、公开档空状态、额度用完提示; 模型下拉的「未验证」后缀跟语言 | 是 |
| `webchat/js/render.js` `flag.js` `stream.js` | 展示文案改成 `t("key")`; `stream.js` 把「这次请求是否用了自己的 key、选的哪家」交给拒绝文案 | 是 |
| `webchat/js/notices.js` | 语言来源改成界面当前语言; 拒绝文案: 全站预算用完对自带 key 的访客换一句、按天的上限说到几点 (不再是「请 4 万秒后再试」)、服务商用显示名、请求过大带单位; 英文补齐; 删掉没人用的 `pickLang` | 是 |
| `webchat/js/ui.js` | `initSidebar`: 窄屏抽屉 (开合不写偏好; 焦点、Esc、背后主区 `inert`) | 是 |
| `webchat/style.css` | 关于面板、空状态说明、语言 / 链接按钮; 窄屏 media 块 (抽屉); 顶栏按主区宽度换成两行 (容器查询) | 是 |
| `webchat/tests/i18n.test.mjs` (新) `zh_pre_3_4c.json` (新), `app_tier.test.mjs` (+8 条), `notices.test.mjs` (+4 条, −1 条) | 文案表的机械闸; 原有中文逐条钉住; 接线; 拒绝文案 | 是 (随 `webchat/**`; 不进答题逻辑) |
| `tests/test_webchat_i18n_browser.py` `tests/test_webchat_page_claims.py` `tests/fixtures/webchat_ui_probe.py` `tests/fixtures/webchat_private_baseline.json` (新) | 真浏览器闸; 页面事实与代码对照; 私有档基线 | 否 (`tests/` 不在过滤里) |
| `tests/test_model_switching.py` | 一条读前端源码的静态闸跟着文案搬家改了锚点 (§6「失败与归档」) | 否 |
| `deploy/README.md` (第二次派单) | 「公开实例」小节加一行: 公开档界面上「经 Cloudflare」的三句是按本站的部署写的 | 否 (过滤里是 `deploy/container/**`) |
| `docs/design/DESIGN_chat_ui.md` §11 | 设计说明 | 否 |
| `.work/…/checkpoints/p3_4c_*`、`docs/evidence/screenshots/p3_4c/` | 证据、脚本、截图 | 否 |

**服务端 (`server/**`) 一行没动**; `/api/info` 契约没动; 检索 / 答题 / 限额逻辑没动。
提交全部带 `[skip ci]`。⚠ 合并到 main 时: 这批改动命中 `webchat/**`, 头提交不带 `[skip ci]` 的 push 会触发构建 + 私有部署 + (开关开着) 公开部署。

## 3. key 隐私: 路径核实

key 从浏览器到服务商这条路, 逐段看「在哪存、存多久、会不会写出去」。

| 段 | 事实 | 依据 |
|---|---|---|
| 浏览器 · 存 | `localStorage` 键 `sdtm_byok_key_v1`, 值 `{provider, key}`, 明文; 与 provider 绑定 (换服务商后旧 key 不显示也不发) | `webchat/js/byok.js` `saveKey` (54 行) / `loadKey`; `BYOK_KEY_LS` (8 行) |
| 浏览器 · 删 | 点「清除 key」、把服务商改回「不用」、输入框清空、输入非法字符, 都会 `removeItem`; 此外只有清浏览器数据 | `byok.js` `clearKey` (61 行)、`saveKey` 的两个早退分支 |
| 浏览器 · 不进别处 | 会话存档 (`sdtm_chat_v1`)、偏好 (`sdtm_ui_prefs`) 的代码不认识 key; ⚑ 标记的请求体只有 question / answer / note / model | `webchat/js/store.js` 全文无 `byok`; `flag.js` `postFlag`; 测试 `test_key_leaves_the_browser_only_in_the_ask_stream_header` |
| 浏览器 → 本站 | 只在「用自己的 key 提问」时, 放在 `POST /api/ask_stream` 的请求头 `X-LLM-Api-Key` 里。`/api/info`、`/api/flag`、静态文件的请求不带 | `webchat/js/stream.js` (`Object.assign(headers, byok.headers)`, 35 行; 全前端只有三处 `fetch`) |
| 途中 | 线上公开站在 Cloudflare Tunnel 后面: 访客的 TLS 在 Cloudflare 边缘终止, 请求经连接器 (`cloudflared`, http2) 以明文 HTTP 进公开容器 ⇒ 请求头会经过 Cloudflare 和连接器 | `deploy/container/compose.tunnel.yml` (连接器镜像 17 行; `TUNNEL_TRANSPORT_PROTOCOL: http2`); `deploy/README.md`「公开实例与隧道」。Cloudflare 一侧怎么处理不是本仓代码能核实的 |
| 服务端 · 读 | 只有开了自带 key 的实例才读这个头; 读出来放进 `Credentials` (repr / str 打码) 挂在本次请求的上下文上 | `server/providers.py` `credentials_from` (97 行); `server/request_context.py` `Credentials` (24 行) |
| 服务端 · 用 | 只用于答题调用 (`answer` / `continue` / `regen`), 直接调 litellm, 不经带回退的 Router; 地址永远取预设 (`out["api_base"] = t["api_base"]`); 上游报错不回退到本站的 key。检索 (embedding)、联网搜索用本站自己的 key | `providers.py` `BYOK_PURPOSES` (31 行)、`resolve`、`_byok_call` (218 行起; 地址 224 行); 测试 `tests/test_p2_l1_byok_wire.py` |
| 服务端 · 地址 | 八家都是 `server/provider_registry.yaml` 里写定的 `api_base`; 公开档带自定义地址请求头 ⇒ 400 | `server/instance.py` `check_request` (`custom_base_not_allowed`, 160 行附近) |
| 服务端 · 磁盘 | 服务进程写盘的地方只有三处: 额度库 (三张表: 计数 / 花费 / 预留, 列里没有放文字的地方; 计数的键是 `v:<访客标识>` `ip:<IP>` 及其带前缀的变体)、⚑ 标记文件 (只写请求体里的四个字段)、画面 PDF 缓存 (私有档才有)。都不碰 key | `server/quota_store.py` `_SCHEMA` (17 行); `server/quota.py` `_keys` (333 行); `server/router.py` `flag` (1292 行); `grep -n "open(\|\.write(\|sqlite3" server/*.py` |
| 服务端 · 日志 | structlog 链里有脱敏处理器 (先把异常渲染成文本, 再把「本次请求的 key 原文」和几种通用 key 形状换成 `[REDACTED]`); 标准库 logging 的处理器上挂同款过滤; rich traceback 关了局部变量; 公开档把 litellm / httpx 等第三方 logger 压到 WARNING | `providers.py` `_redact_processor` (413 行)、`RedactFilter` (429 行)、`install_log_redaction` (455 行); `server/main.py` (`show_locals=False` 41 行; 459 行安装) |
| 服务端 → 访客 | 上游报错回给访客的只有拒绝码 + 固定文案 (不带上游原文); 续写 / 重答失败回的是拒绝码或异常类名 | `providers.py` `_translate` (281 行); `server/router.py` `continue_error` 的两处赋值 |
| 服务端 · 内存 | **调用结束后 key 仍可能留在进程内存里** —— 见下 | `p3_4c_key_memory_probe.py` |

### 实测

1. **走真实链路找写出** (`p3_4c_key_e2e.py`): 四把假 key (Anthropic 形、Gemini 形、DeepSeek 形、一把没有任何已知形状的) 经本机公开档实例发出, 真的到了服务商、拿到 401。
   结果: 四家的 SSE 响应体和响应头、服务日志、数据目录 (`quota.sqlite` 及 wal) 里都搜不到 key, 也搜不到 key 的前 14 位; 访客拿到的是 `byok_key_invalid` + 固定文案。
   `quota.sqlite` 里新增的只有两个按 IP 的计数 (`bs:` 附加调用份额、`bk:` 错 key 次数)。
   ```bash
   # 先起本机公开档实例 (见 p3_4c_local_public.sh 文件头), 再:
   LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_key_e2e.py \
     http://127.0.0.1:8791 <数据根> <服务日志>
   ```
2. **调用结束后还在不在内存里** (`p3_4c_key_memory_probe.py`, 假上游在 127.0.0.1, 不出站; litellm 1.88.6):
   模型串是 `openai/` 前缀的调用 (注册表里 OpenAI、通义、Kimi、智谱、硅基流动五家) 结束后, litellm 的进程内客户端缓存 (`litellm.in_memory_llm_clients_cache`) 里多出一项:
   值是带着明文 key 的 `AsyncOpenAI` 客户端, **缓存键字符串里也有明文 key** (键里既有 `hashed_api_key=…`, 又把客户端初始化参数逐个拼了进去, 其中有 `api_key`)。
   有效期 `_DEFAULT_TTL_FOR_HTTPX_CLIENTS = 3600` 秒 (`litellm/constants.py`); 过期项只在下一次有新项写入缓存时才被清掉, 缓存最多 200 项 ⇒ 上界是「到服务进程重启」。
   `anthropic/`、`deepseek/`、`gemini/` 前缀的调用不进这个缓存 (key 逐次放请求头, 缓存里只有不带 key 的 HTTP 处理器)。
   ⚠ **更正**: 2026-11-29 报给协调方的那条消息里把 DeepSeek 也列进了受影响的服务商, 是错的 —— 当时只测了 `openai/` 和 `anthropic/` 两种前缀, DeepSeek 是按「OpenAI 兼容」推断的。
   独立审查者扩展了探测 (加 `deepseek/`、`gemini/`), 我用脚本的临时副本复核过 (原脚本没有改): 这两种前缀缓存的也是不带 key 的 HTTP 处理器。
   ```bash
   LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_key_memory_probe.py
   ```

### 结论与处置

- 「服务端不落盘、不写日志」: 目前的代码下成立 (没有找到能让它不成立的路径; 残余见下)。
- 「只在本次请求里使用」: **不成立** (内存里会留, 上界到进程重启)。已于 2026-11-29 报协调方。裁定 (Q1 = A): 本分支只改文案 ——
  写「服务器只在内存中使用, 不写入磁盘、不写入日志」, 不写「只在本次请求里使用」, 也不写任何关于多久之后清除的话; 服务端的修法由协调方另开会话做
  (那个会话会读本分支的两个探测脚本复现和验收, **这两个脚本的路径不要改**), 与界面改动放进同一次部署。
- 残余 (记入 `todo_later`, 这次不改): uvicorn 自己的日志处理器 (`uvicorn` / `uvicorn.error` / `uvicorn.access`, 各有自己的 handler、不向 root 传播) 没有挂脱敏过滤。
  查过的路径: 访问日志只有请求行 (方法、路径、状态码), 不含请求头; `/api/ask` 和 `/api/ask_stream` 里自带 key 的调用失败都被 `_translate` 换成拒绝或被端点自己的 `except` 接住并经 structlog (已脱敏) 记录;
  流打开之后的异常在生成器里被接住、以 `error` 事件收尾。没有找到能把带 key 的异常文本送到 uvicorn 日志的路径; 只有「端点里出现未被接住的异常、且异常文本里带 key」时才会发生。
- 核实不了的: Cloudflare 一侧对请求头的处理; 各服务商收到 key 之后的处理; 线上公开站 `.env` 是否改过相关默认值 (这次没有读线上配置)。页面上没有就这些做任何承诺。

## 4. 页面上的每一句承诺: 逐句对照

文案全文在 `webchat/js/i18n.js`; 下表按 key 列中文版的断言 (英文版同义, 独立审查者逐条比过, 见 §8)。数字和名字凡是 `/api/info` 给得出的都在运行时取, 不写死。

### 4.1 自带 key (`byok.hintPublic` / `byok.hintPrivate` / `about.byok.*` / `notes.byok.p`)

| 页面上的话 | 判定 | 依据 |
|---|---|---|
| key 保存在你这台设备的浏览器里 (localStorage, 未加密) | 属实 | §3 浏览器 · 存 |
| 直到你点「清除 key」或清除本站的浏览器数据 / 点「清除 key」即删除 | 属实 (另有三种情形也会删: 改回「不用」、清空输入框、输入非法字符 —— 都是用户自己的动作, 页面没有逐一列) | §3 浏览器 · 删 |
| 只有用它提问时才会发出: key 放在那次提问的请求头里 | 属实 | §3 浏览器 → 本站 |
| 经 Cloudflare 再到本站服务器 (公开档) | 属实 —— 就线上公开站的部署而言。别人用公开档部署这份代码、不走 Cloudflare 时, 这句要改 | §3 途中 |
| (私有档版本不提 Cloudflare) | 属实 (私有站不经隧道) | `deploy/README.md` |
| 服务器只在内存中使用它, 不写入磁盘, 不写入日志 | 属实 (2026-11-29 裁定的措辞; 修之前、修之后都成立) | §3 磁盘 / 日志 / 内存 + 两个实测 |
| 它只用来向你选的那家服务商请求生成回答 | 属实 | §3 服务端 · 用 |
| 接口地址是本站预设的, 不能改 (**只在公开档显示**, `about.byok.k4pub`) | 属实 (公开档带自定义地址 ⇒ 400) | §3 服务端 · 地址 |
| (私有档版本 `about.byok.k4priv` 只说「只用来向你选的那家服务商请求生成回答」) | 属实。不写「不能改」: 私有档服务端认 `custom` 服务商的自定义地址, 只是这个界面不提供 (独立审查指出) | `providers.py` `_custom_target`; `byok.js` `normalizeInfo` 滤掉 `base_fixed === false` |
| 这样提问不占免费额度 | 属实 | `server/quota.py` `admit`: `if st.byok or not metered: return` 在扣免费题之前 (420 行); 测试 `test_byok_on_public_charges_the_byok_pool_not_the_free_count` |
| 模型调用的费用记在你的服务商账户上 | 属实 (答题调用用的是你的 key) | §3 服务端 · 用 |
| 仍有频率限制 | 属实 | `quota.py` `admit` 里的限流在 `st.byok` 判断之前 (每访客每分钟 6、每 IP 每分钟 20, 默认值) |
| 检索等辅助调用用的是本站自己的 key, 也有每日上限 | 属实 | `quota.py` `reserve`: 自带 key 请求的服务端调用走 `byok` 池 + 每 IP 每日份额 (`quota_byok_side_per_ip_usd`); 联网另有每日次数 |
| 现在可选: (服务商名单) | 运行时取自 `/api/info.providers` | `about.js` `aboutSections` |

### 4.2 额度 (`notes.quota.*` / `about.quota.*` / 顶栏徽标 / 拒绝文案)

| 页面上的话 | 判定 | 依据 |
|---|---|---|
| 每个浏览器每天可以免费问 {n} 题 | 属实。n 取自 `/api/info.quota.free_per_day`; 「每个浏览器」= 签名 cookie `sdtm_visitor` (HttpOnly, 一年) | `quota.py` `admit` / `_free_remaining`; `server/auth.py` `VisitorMiddleware` |
| 每天 {time} 重置 (按你设备的时区显示, 即 UTC 0 点) | 属实。服务端按 UTC 日计, `reset_at` = 下一个 UTC 0 点; 页面用设备时区显示 | `quota.py` `_day` / `_reset_at` (312 行); `notices.js` `fmtTime` |
| 同一 IP 下的访客另有一个合计上限 | 属实 (默认 50 题 / IP / 天; 页面没写数字, `/api/info` 不带) | `quota.py` `_DEFAULTS["quota_free_per_ip_day"]`、`admit` 的 `limits` |
| 全站每天还有一个总预算 | 属实 (默认 $5 封顶, 其中免费题用 $3) | `quota.py` `_pool_caps`、`admit` 的 `site_cap_reached` |
| 任何一个用完, 免费提问都会暂停到下一次重置 | 属实 (429 `free_quota_exhausted` / `site_cap_reached`, 带 `reset_at`) | 同上 |
| 一道题一旦开始处理就算一题: 中途出错或你点了停止也算; 在开始作答之前就被拒绝的不算 | 属实。计数在 `admit` (检索之前); 退回只有一处: `reserve` 在这道题开始作答之前被全站预算拒掉。格式 / 模型 / 档位类拒绝发生在 `admit` 之前, 限流和额度用完在计数之前就返回。「在开始作答之前」这个限定是独立审查第二轮要求加的: 作答开始之后 (续写 / 重答那一轮) 撞上全站预算的不退 (`st.answered`) | `quota.py` `admit` (378 行起)、`reserve` 的 `refund`; 测试 `test_a_question_counts_once_processing_starts_…`、`test_l3_and_l1_refusals_do_not_consume_a_free_question` |
| 免费提问使用的模型: {models} | 运行时取自 `/api/info.selectable_models` 的 label | `about.js` |
| 出错时可能改由备用模型作答 | 属实。每个可选模型在 Router 里有一条到 `default-fallback` 的回退。备用模型是哪家取决于线上 `.env` (没有读)。**页面不写「回答下方会标明」**: 回退徽标靠服务商在流式片段里报模型名来判断, 这一点没有在真实服务商上实测过 (`llm_config.fell_back` 的说明自己写着), 第一版写了、独立审查第二轮指出后删掉; 测试钉住这句不许再出现 | `server/llm_config.py` `_fallback_map`; 测试 `test_free_questions_can_fall_back` |
| 免费提问不联网检索 | 属实 —— 在默认配置下 (`quota_free_web_enabled` 默认 False; 线上若打开这个开关, 这句和输入框旁那个置灰的勾选框都要改) | `quota.py` `free_web_allowed`; `providers.py` `capability("web_tools")`; `byok.js` `webState` |
| 用完之后可以等重置, 或者在设置里填自己的 API key 继续提问 | 属实 | 4.1 |
| 徽标「今日免费 N/10 题 · HH:MM 重置」(2026-12-18 起为「今日免费剩余 N/10 次 · HH:MM 重置」, 语义不变) | 属实。N = min(访客剩余, IP 剩余) | `quota.py` `_free_remaining` (337 行) |

页面没有说的 (不是承诺, 记在这里备查): 一道题在什么情况下算一题 —— 题在进入检索之前就计数; 之后在开始作答之前被全站预算拒掉的会退回, 作答开始之后失败的不退 (`quota.py` `reserve` 的 `refund`)。

### 4.3 数据范围、本站记录什么、发给谁

| 页面上的话 | 判定 | 依据 |
|---|---|---|
| 知识库来自 sdtm-pedia: … SDTM v2.0、SDTMIG v3.4 和受控术语整理成的 Markdown 文档 | 属实 (版本取自 `vendor/sdtm-pedia/README.md` 的徽章; 测试钉住, KB 升版本时会红) | `test_kb_versions_on_the_about_page_match_the_knowledge_base` |
| 本站只收录这些公开标准的内容, 不含任何真实临床研究的数据 (公开档) | 属实。公开档启动自检: 发现研究开关开着、数据根下有研究数据、chroma 里有 `study*` 集合, 任一成立就拒绝启动; 请求里指定研究库 / 研读包 ⇒ 403 | `server/instance.py` `check_startup` (29 行) / `check_chroma` (124 行) / `check_request` |
| 本实例另外接入了内部研究资料 (私有档且联邦检索开着时才显示) | 属实 | `about.js` (`!pub && federation`) |
| 这里是一个个人开源项目的公开演示站 | 属实 (两仓公开, MIT; `README.md`) | `README.md`、`LICENSE` |
| 本站与 CDISC 没有隶属、赞助或背书关系 … | 与 `vendor/sdtm-pedia/DISCLAIMER.md` 同义 | DISCLAIMER 「NOT an official CDISC product, nor … affiliated with, endorsed by, or sponsored by CDISC」 |
| 回答由模型生成, 可能有错或遗漏, 不能代替标准原文 | 属实 (陈述事实, 不是承诺) | — |
| 问题的开头 (最多 100 个字符) 会写进服务器日志, 用来排查问题 | 属实。`/api/ask_stream` 的日志行还带检索到的片段编号和条数 (不是访客的内容); 答案不进日志 | `server/router.py` 四处 `question=body.question[:100]` (543 / 912 / 1322 / 1410 行); 测试钉住 |
| 为了计算额度和各项每日上限, 本站按你的 IP 地址和一个匿名的浏览器标识 (cookie, 有效期一年) 计数, 用自己的 key 时也一样; 计数保留约 14 天 | 属实 —— 14 和一年都是代码默认值 (`quota_retention_days`、`visitor_cookie_max_age_s`); 线上 `.env` 若改过则不同 (这次没有读线上配置)。清理按 UTC 日、每天至多一次、要有访问才触发, 所以写「约」(实际 14–15 天)。用自己的 key 时留的是按 IP 的附加调用份额、错 key 次数、联网次数。IPv6 按 /64 前缀计 | `quota.py` `_keys` (333 行)、`_maybe_prune` (209 行)、`_DEFAULTS` (88 行); `auth.py` `secrets.token_urlsafe(16)` (338 行); 测试钉住 |
| 点「⚑ 标记」时, 那一条的问题、回答、你写的备注、模型名和时间会存到服务器上 (没有设自动删除); 问题和备注的开头也会写进服务器日志 | 属实。文件只追加; 服务端碰它的只有追加写和读大小 (有 64MB 的上限, 满了拒收, 不轮转); 日志行记问题前 100 个字符 + 备注前 120 个字符 | `router.py` `flag` (1292 行; 日志 1322 行); `quota.py` `admit_flag`; 测试 `test_flag_stores_question_answer_note_model_and_time` |
| 你的问题会发给 embedding 服务 (OpenAI) | 属实 —— 检索时把问题做向量化, 模型是 `text-embedding-3-small`; 公开档要求 embedding 模型在固定价格表里, 表里只有这一个 | `server/rag.py` (`outbound.embedding`, 761 行); `server/config.py` (124 行); `server/cost.py` `_PRICES` |
| 问题和这次对话最近的几轮会发给答题模型的服务商; 用自己的 key 时就是你选的那家 | 属实 (前端带最近 10 条, 服务端再裁到 8 条 / 2 万字; 一并发出的还有检索到的知识库片段, 那是公开内容) | `webchat/js/store.js` `HISTORY_TURNS`; `quota.py` `trim_history` |
| 勾了「联网参考」时, 模型写出的搜索词会发给搜索服务 (Tavily) (只在联网勾选框可见时显示这一条) | 属实 | `server/web_search.py` `_API_URL` (23 行) |
| 所有请求都经 Cloudflare 转发到本站 (公开档) | 属实 —— 就线上公开站的部署而言 (公开容器不发布端口, 只有隧道一条路) | `deploy/container/compose.public.yml` / `compose.tunnel.yml` |
| 加密在 Cloudflare 那里解开, 请求和回答的内容 (包括你的问题和自带的 key) 对它可见 | 属实 —— 这是这种部署方式的结构: 公开容器从连接器收到的是明文 HTTP (应用自己不做 TLS), 所以访客的 HTTPS 是在 Cloudflare 一侧解开的。只陈述「可见」, 没有就 Cloudflare 怎么处理做任何承诺。**这半句是独立审查建议加的, 不在协调方 2026-11-29 的裁定原文里 (§9 待裁)** | 同上; 仓库里没有一处文档明说「TLS 在 Cloudflare 终止」, 依据是 compose 的结构 + Cloudflare Tunnel 的工作方式 |
| 对话记录保存在你这台设备的浏览器里, 清除本站的浏览器数据即删除 | 属实 | `webchat/js/store.js` (`LS_KEY`) |

公开档上不会发生、所以页面没提的外发: 判库 (联邦检索在公开档强制关)、查询改写 (生产关)、rerank (公开档开着会拒绝启动)、研读包。
页面没提、确实会发生的: uvicorn 访问日志记时间、路径、状态码 (记到的对端是连接器, 不是访客; 没有访客的内容)。

### 4.4 拒绝文案里的两处 (独立审查查出来的, `notices.js`)

| 情形 | 3.4c 之前 / 第一版 | 现在 | 依据 |
|---|---|---|---|
| 正在用自己的 key 的访客, 遇到 `site_cap_reached` | 「本站今日免费总额度已用完, 免费提问暂停; 填入自己的 API key 仍可使用。」+「去填 key」按钮 —— 可他正在用自己的 key | 「本站今日留给自带 key 提问的辅助调用额度 (检索等) 已用完, HH:MM 恢复。」, 不给按钮 | 服务端对免费池和自带 key 的辅助池用完都发同一个 code (`quota.py` `admit` / `reserve`, `pool = "byok" if st.byok else "free"`); 前端按「这次请求是否带了自己的 key」换一句 (`stream.js` 的 `rctx` → `notices.js` `variant`) |
| `rate_limited` 且等待时间是「到下次重置」 (自带 key 的辅助调用每 IP 份额用完、错 key 次数过多) | 「请求太频繁, 请 43210 秒后再试。」 | 等待超过 120 秒 ⇒ 「已达今日上限, 请在 HH:MM 之后再试。」 | 每分钟那一类限流最多等几十秒 (令牌桶), 同时进行数的限流固定 5 秒; 等待以 `reset_s` 计的才会上百秒 (`quota.py` 里四处 `_refuse(429, "rate_limited", …, reset_s, …)`) |

## 5. 「该模型的反捏造边界未在其上验证」这行提示

- **什么时候显示** (这次没有动): ① 所选的本站模型在 `/api/info.selectable_models` 里 `verified` 不为 `true`; 或 ② 正在用自己的 key (自带 key 的模型一律算没验过)。
  位置: `webchat/app.js` `loadModelName` 里的 `syncWarning`, 和 `refreshTierUI` 里 `byok` 那一支。两个方向都有测试钉住, 变异 M10–M12 都红。
- **`verified` 是什么**: 配置项 (`server/config.py` `SelectableModel.verified`), 含义写死为「该模型跑过反捏造抽检并通过」。
- **对公开站访客意味着什么**: 本机近似配置下免费模型是 `verified: false`, 所以这行字对每个访客**常驻**; 用自己的 key 时也常驻。它现在的措辞是内部用语 (「反捏造边界」「在其上验证」), 访客读不懂, 而且因为永远都在, 起不到「这次要小心」的提示作用。
- 第一次交付时的建议是等 3.5 的抽检结果再定 (当时没有改, 英文按中文原意直译)。

**2026-11-29 第二次派单的处置** (协调方的裁定见 §9 P2):
- 3.5 的抽检结果: Haiku 5.5 的 5 题里 4 题通过, 预先登记的判据是 5 题全过 ⇒ 不达标 ⇒ 这行提示保留, 显示条件、`verified` 字段的含义都不动 (线上那个模型的 `verified` 维持 `false`)。
- 措辞改成两句, 按**显示它的那一支**取 (显示条件本身没有动, 只是每一支各配一句):
  - 所选的本站模型 `verified` 不为 true 时 (`model.warning`):
    中文「⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。」
    英文 "⚠ This model has not yet passed this site's spot check; please check each answer against the “Sources” listed under it."
  - 在用自己的 key 时 (`model.warningOwnKey`):
    中文「⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。」
    英文 "⚠ The models available with your own key have not each been spot-checked by this site; please check each answer against the “Sources” listed under it."
  - 为什么要两句: 第一版两支用的是同一句, 页面承诺核对者第四轮指出 —— 自带 key 可选的模型里有本站模型验过的 (Anthropic 的 Claude Opus 5; 本站的 `opus-5` 是 `verified=True`),
    对它说「这个模型还没有通过本站的抽检」不准。准的说法是「这一组模型本站没有逐个抽检过」: 前端对自带 key 一律显示这行提示, 没有按服务商 / 模型区分的标记。
- 这两句话里的事实都核实得了:
  - 「还没有通过本站的抽检」= `verified` 不为 true。`verified` 的含义写死在 `server/config.py` `SelectableModel` 上 (⟺ 该模型跑过抽检并通过), 所以它对两种情形都成立:
    没抽检过的本站模型; 抽检了没达标的 (公开站的免费模型)。
  - 「用自己的 key 时可选的模型, 本站没有逐个抽检过」: 自带 key 的服务商注册表里有 16 个模型 (`server/provider_registry.yaml`), 没有任何一处记录它们各自的抽检结果; 3.5 的抽检是按服务商抽题, 不是逐个模型。
  - 「回答下面的『来源』」= 每条回答下面那个折叠区的名字 (文案表里的 `sources`), 测试钉住提示里的词与它一致。
  - 没有写「可能编造」「不可靠」之类的定性: 抽检没达标不等于这道题答错了。测试列了一组不许出现的词 (编造 / 捏造 / 幻觉 / 不可靠 / fabricat / hallucinat / unreliable …)。
- **两档用同一套文案** (协调方的倾向, 也是我的判断): 私有档里这行提示在选了没验过的模型时同样出现, 原句对私有档的用户也是内部用语; 维护两套没有好处。
  ⇒ 这是「私有档中文界面逐字不变」的**第二个有意例外** (第一个是 P5 的 key 说明)。落实方式: 基线文件不动, 浏览器比对时把基线里的旧句换成新句
  (`tests/test_webchat_i18n_browser.py` `_with_new_warning`, 并自查旧句恰好出现在选了没验过的模型之后的那三个状态里各一次);
  `zh_pre_3_4c.json` 里把这一条拿掉 (它不再是「3.4c 之前的原文」), 测试里注明。
- 没有动的: 模型下拉里的后缀「⚠未验证」和回答下方徽标「模型: X ⚠未验证」(派单只点了输入框下这一行; 这两处是标签不是句子, 「未验证」与新句的「还没有通过本站的抽检」同义)。
- 自带 key 的各家要按服务商区分「验没验过」仍需要给服务商注册表加标记, 那是之后的单元。

## 6. 测试

基线 (`4fe4694`, 本工作区当时没有 `data/study`; 装了 playwright): `node --test webchat/tests/*.test.mjs` 107 通过;
`.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs` 3650 passed / 59 skipped。

现在 (代码终版 `a186c7b`; 之后的提交只有文档、截图和进度登记):

| 在哪跑 | 条件 | 前端 `node --test webchat/tests/*.test.mjs` | `pytest -m "not slow"` |
|---|---|---|---|
| 深度 1 克隆 + 独立 venv | 没有 `.env`、没有 `data/`、没有 playwright (CI 同款) | 129 通过 / 0 失败 | 3657 passed / 62 skipped (多出来的 3 条 skip 是三个浏览器测试文件, 可见地 skip) / 0 failed |
| 同一个克隆 | 装了 playwright (本机 Chrome) | — | 3735 passed / 59 skipped / 0 failed |
| 同一个克隆 | 再放一份主仓 `.env` 的副本, 不设 `LITELLM_MODE` | 129 通过 / 0 失败 | 3735 passed / 59 skipped / 0 failed |
| 本工作区 | 有 `data/study` 的副本; 索引用主仓 `data/chroma` 的副本 (`SDTM_RAG_CHROMA_DIR_OVERRIDE`) | 129 通过 / 0 失败 | 3794 passed / 0 skipped / 0 failed |

```bash
# 克隆里 (三轮同一条命令; 第三轮先 cp <主仓>/.env .env, 且不设 LITELLM_MODE):
git clone --depth 1 --branch hakupao/public-productize file://<本工作区> <临时目录> && cd <临时目录>
git submodule update --init --depth 1 && uv sync --extra dev
LITELLM_MODE=PRODUCTION .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rf -p no:cacheprovider
node --test webchat/tests/*.test.mjs
# 本工作区:
SDTM_RAG_CHROMA_DIR_OVERRIDE=<主仓 data/chroma 的副本> .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider
```
本工作区不设那个变量时全量是 1 failed (`test_validate_study_endpoint::test_create_app_boots_through_lifespan`: 工作区里有研究数据副本、没有索引, `Collection [sdtm_kb_v1] does not exist`) —— 环境问题, 与改动无关, 两位审查者各自也撞到并判为环境。

相对基线: 前端 107 → 129 (+22 条: `i18n.test.mjs` 11、`app_tier.test.mjs` 8、`notices.test.mjs` +4 −1); pytest 新增 `test_webchat_i18n_browser.py` 73 条、`test_webchat_page_claims.py` 12 条。

### 失败与归档 (规则 B)

| 归档 | 是什么 |
|---|---|
| `failures/p3_4c_clone_pytest_attempt_1.md` | `ac4f8f2` 在深度 1 克隆的全量里 1 failed: 文案搬进 `i18n.js` 之后, `tests/test_model_switching.py` 里一条从 `render.js` 函数体找字面量「已回退」的静态闸找不到了。实现阶段只跑了前端相关的子集, 没看到 |
| `failures/p3_4c_mutation_M35_attempt_1.md` | 第二轮的变异 M35 存活: 测试少查了「徽标上的字读不读得全」; 补上后发现按窗口宽度 900 切断点本身不对, 改成按主区宽度的容器查询 |

新增的闸 (条数是终版的):
- `webchat/tests/i18n.test.mjs` (11 条): 两种语言逐条齐全、占位符一致、英文格没有中文; 代码和 `index.html` 用到的 key 都在表里、表里没有死 key (不许用模板串拼 key);
  语言规则 (16 组输入); 承诺类文案必须有的话 / 不许有的话 / 整组指纹; 全表没有绝对化的词; 外链只有五个;
  3.4c 之前就有的 80 条中文逐条字面比较 (`zh_pre_3_4c.json`)。
- `webchat/tests/app_tier.test.mjs` (+8 条): 公开档空状态四段说明 (数字取自接口, 用 7 而不是默认的 10 来分辨写死的实现); 「未验证」提示的显示条件 (两个方向 × 本站模型 / 自带 key);
  语言切换 (记住、从第一帧生效、生成中不许换); 额度用完提示 (两个方向); 关于的分节 (公开七节、私有四节); key 说明按档位选 (两个方向各钉绝对值);
  全站预算拒绝对免费访客 / 自带 key 的访客两种文案和按钮; 流内 error 事件的拒绝走同样的选择、服务商用显示名。
- `webchat/tests/notices.test.mjs` (+4 条, −1 条): 上面两种拒绝文案的选择、120 秒界线两侧、服务商显示名、额度徽标的中英; 删掉的一条是 `pickLang` (函数没了)。
- `tests/test_webchat_i18n_browser.py` (73 条, 真浏览器): 私有档中文界面 = 改动前的基线 + 两个入口 (zh-CN / ja-JP 各五个状态逐字比), 外加开了自带 key 的设置面板 (只换了那一句);
  语言默认值 (两档 × 四种浏览器语言, 各钉绝对值); 选择跨刷新保持; 英文界面六个状态里没有漏翻 (配一条自证: 同样的扫描在中文界面上报得出东西);
  390px 布局 (不溢出、标题不被截断、徽标在第二行、抽屉不挤主区、开合不写偏好、设置面板和关于都在屏幕里);
  中等宽度 (12 个宽度 × 4 种情形: 都在顶栏里、标题和徽标不被截断); 超长模型名时缩徽标不缩标题; 抽屉与关于面板的焦点、Esc、`inert`、跨断点; 宽屏侧栏行为不变。
- `tests/test_webchat_page_claims.py` (12 条): 把文案里写死的事实钉到代码上 (§4 表里标了测试名的那些)。

变异 (规则 5): `p3_4c_mutations.py`, 输出 `p3_4c_mutations_output.txt`。最终一轮 (`a186c7b` 的代码): **49 个变异, 49 个按期望变红**; 变异前后各跑一遍四组测试都是全绿。
49 个 = 第一版 27 个 + 独立代码审查两轮做出来的存活变异 7 个 (都先补测试再收进脚本) + 审查之后新增行为的 15 个。
中间两次没有全中, 都归档了: 第二轮第一次 42 / 43 (M35 存活 → 查出按窗口宽度切断点本身不对, `failures/p3_4c_mutation_M35_attempt_1.md`);
改完后 43 / 44 (M44 存活: 「标题不缩」的兜底在已测的名字长度下用不到 → 补了一条用超长名字逼出兜底的测试)。
每个变异读回确认打上、按原始字节还原并比对 sha、记 summary 行和失败信息。

「现有测试拦住了自己的失误」一例: 接线时误删了 `applyTierInfo` 末尾的一次 `refreshTierUI()`, `app_tier.test.mjs` 的两条旧用例当场变红 (额度徽标没显示)。

## 7. 截图 (给主人看的)

目录 `docs/evidence/screenshots/p3_4c/` (清单 `manifest.json`, 由 `p3_4c_shots.py` 生成, 不是手截)。公开档的图来自本机公开档实例 (真实接口、真答题、真实的 429), 不是线上站。
生成时的代码: `a186c7b` (webchat 没有未提交改动); 脚本自检: 30 张都没有横向溢出、没有页面脚本报错。共约 10 MB (2 倍像素密度)。
本机实例返回的配置: 每天 10 题; 免费模型 Claude Haiku 5.5; 可选服务商 8 家。
额度用完那几张走的是真实路径: 答了 1 题后又发了 9 次开流即断的请求, 下一次得到 429 free_quota_exhausted。
28–30 是私有档对照 (真静态文件 + 浏览器侧假 `/api/info`), 其余 27 张都来自本机公开档实例。带 `_full` 的 4 张是为了通读关于页全文把窗口临时拉高截的, 不是访客看到的比例。

| 文件 | 内容 |
|---|---|
| `01_desktop_zh_empty.png` | 公开档 · 桌面 · 中文 · 空状态 (第一次打开看到的) |
| `02_desktop_zh_about.png` | 公开档 · 桌面 · 中文 · 关于 (打开时的第一屏) |
| `03_desktop_zh_about_full.png` | 公开档 · 桌面 · 中文 · 关于 —— 全文 (窗口临时拉高到能放下整段) |
| `04_desktop_zh_settings.png` | 公开档 · 桌面 · 中文 · 设置面板 (没选服务商 = 用本站额度) |
| `05_desktop_zh_settings_own_key.png` | 公开档 · 桌面 · 中文 · 设置面板 · 填了自己的 key (假 key, 没有发出去) |
| `06_desktop_zh_answered.png` | 公开档 · 桌面 · 中文 · 答完一题 (真答题; 徽标变成 9/10) |
| `07_desktop_zh_answered_sources.png` | 公开档 · 桌面 · 中文 · 同一题, 展开来源 |
| `08_desktop_zh_exhausted_empty.png` | 公开档 · 桌面 · 中文 · 额度用完后再打开 (徽标 0/10 + 输入框下的提示) |
| `09_desktop_zh_exhausted_refused.png` | 公开档 · 桌面 · 中文 · 额度用完后再问一题 (服务端真实返回 429) |
| `10_desktop_zh_quota_rules.png` | 公开档 · 桌面 · 中文 · 点额度徽标 → 关于里的「免费额度」一节 |
| `11_mobile_zh_exhausted.png` | 公开档 · 手机 390px · 中文 · 额度用完 (上一题被拒的会话) |
| `12_mobile_en_exhausted.png` | 公开档 · 手机 390px · 英文 · 额度用完 (同一个会话, 切到英文) |
| `13_desktop_en_empty.png` | 公开档 · 桌面 · 英文 · 空状态 (英文浏览器第一次打开) |
| `14_desktop_en_about.png` | 公开档 · 桌面 · 英文 · 关于 (第一屏) |
| `15_desktop_en_about_full.png` | 公开档 · 桌面 · 英文 · 关于 —— 全文 (窗口临时拉高到能放下整段) |
| `16_desktop_en_settings.png` | 公开档 · 桌面 · 英文 · 设置面板 (选了服务商, 还没填 key) |
| `17_desktop_en_answered.png` | 公开档 · 桌面 · 英文 · 答完一题 (真答题, 英文示例题) |
| `18_mobile_zh_empty.png` | 公开档 · 手机 390px · 中文 · 空状态 |
| `19_mobile_zh_empty_scrolled.png` | 公开档 · 手机 390px · 中文 · 空状态往下滑 (四段说明) |
| `20_mobile_zh_sidebar.png` | 公开档 · 手机 390px · 中文 · 侧栏 (抽屉, 盖在内容上) |
| `21_mobile_zh_settings.png` | 公开档 · 手机 390px · 中文 · 设置面板 |
| `22_mobile_zh_about_key.png` | 公开档 · 手机 390px · 中文 · 关于 · 从设置里点「详细说明」→ key 一节 |
| `23_mobile_zh_about_full.png` | 公开档 · 手机 390px · 中文 · 关于 —— 全文 (窗口临时拉高到能放下整段) |
| `24_mobile_zh_answered.png` | 公开档 · 手机 390px · 中文 · 答完一题 (真答题) |
| `25_mobile_en_empty.png` | 公开档 · 手机 390px · 英文 · 空状态 |
| `26_mobile_en_empty_scrolled.png` | 公开档 · 手机 390px · 英文 · 空状态往下滑 (四段说明) |
| `27_mobile_en_about_full.png` | 公开档 · 手机 390px · 英文 · 关于 —— 全文 (窗口临时拉高到能放下整段) |
| `28_private_stub_desktop_zh_empty.png` | 私有档对照 · 桌面 · 中文 · 空状态 (只多了右上角的 EN 和关于两个入口) |
| `29_private_stub_desktop_zh_about.png` | 私有档对照 · 桌面 · 中文 · 关于 (没有额度 / key / 记录三节) |
| `30_private_stub_mobile_ja-browser_empty.png` | 私有档对照 · 手机 390px · 日文浏览器 (维持中文) · 空状态 |

改动前的对照: `before/before_desktop_zh_empty.png`、`before_mobile_zh_empty.png`、`before_mobile_zh_settings.png`、`before_desktop_zh_settings.png`、`before_desktop_en-browser_empty.png` (提交 `4fe4694` 的界面)。

复跑: 见 `p3_4c_shots.py` 文件头 (先起本机公开档实例; 会发 3 道真答题)。

## 8. 独立审查 (规则 D)

任务书留档: `evidence/subagent_prompts/p3_4c_code_review.md`、`p3_4c_claims_review.md`、`p3_4c_review_round2.md`、`p3_4c_review_round3.md`。
两位审查者都只读、与执行会话不同类型、都没有读过本文件 (任务书里要求独立得出结论)。

| 审查者 | 类型 (模型) | 第一轮 (`ac4f8f2`) | 第二轮 (`5d338c7`) | 第三轮 (`a186c7b`) |
|---|---|---|---|---|
| 代码审查 | `oh-my-claudecode:code-reviewer` (opus) | **REVISE** | **PASS-with-fixes** | **PASS** |
| 页面承诺核对 | `oh-my-claudecode:verifier` (opus) | **PASS-with-fixes** | **PASS-with-fixes** | **PASS** |

### 代码审查

第一轮 (REVISE): 安全面没有发现问题 (新增 DOM 全部 `textContent` / `createElement`; 外链 5 个固定地址, 带 `noopener noreferrer`; 新入口不发请求, 没有新的 key 外带路径)。
- **H1** `ac4f8f2` 把 `tests/test_model_switching.py::test_badge_text_reads_the_fell_back_field` 弄红了 → 已修 (§6「失败与归档」)。
- **H2** 「key 说明按档位选文案」没有测试能抓住两档对调 (两句开头相同, 只断了开头) → 加两个方向各钉绝对值的用例; 变异 M28 / M29。
- **M1** 641–880px 公开档顶栏溢出 → 顶栏换行改成按主区宽度的容器查询 (中间一版按窗口宽度 900 切, 被变异 M35 存活暴露, §6)。
- **M2** 私有档开了自带 key 时 key 说明变了、基线没覆盖 → 补录基线 + 测试; 作为**有意的例外**写进 §9 请主人确认。
- **M3** 私有档中文的 JS 文案大多没有回归闸 → `zh_pre_3_4c.json` 逐条钉住 80 条。
- **M4** 一条 node 测试的结果取决于机器时区 → 改断言 (审查者第二轮在四个时区复核)。
- **M5 / M6** 抽屉和关于面板的焦点、Esc、背后内容仍可 Tab 到 → 加 `inert`、焦点进出、Esc。
- LOW: 选会话收抽屉没有测试 (补); 英文界面空会话改名会把 "New chat" 存成标题 (修); `notices.pickLang` 死代码 (删); 注释不准 (改); 语言钮缺 `lang` (加); 「UTC 0 点」写死 (pytest 钉到服务端)。
  **没有改的**: 生成中 `/api/info` 才到且语言变了时侧栏和历史消息留在旧语言 (要在第一道题发出后约 100 毫秒内才会发生; 审查者第二轮同意记为已知局限);
  换语言后重画关于面板没有测试 (面板开着时遮罩盖住语言钮, 走不到; 审查者同意)。
- 审查者自己做的 8 个变异里 4 个存活 → 对应的缺口都补了, 并进了 `p3_4c_mutations.py` (M28–M31)。

第二轮 (PASS-with-fixes): 第一轮各项逐条判「已解决」(M6 判「部分」)。新发现没有 HIGH:
- **M-a** 流打开之后才到的额度拒绝 (SSE `error` 事件) 换文案的逻辑没有测试 → 补用例; 变异 M45。
- LOW: 从设置里的「详细说明」打开关于, 关闭后焦点没处还 (修: 先把焦点挪到齿轮); 跨断点重算抽屉状态没有测试 (补: 抽屉开着把窗口拉宽, 主区不能留在 `inert`); 流式路径的服务商显示名没有测试 (补);
  「是否用了自己的 key」按钮和文案取自两个时刻 (统一成发请求那一刻的值); 注释里「在用自己的 key」的说法有歧义 (改); 关于面板焦点测试把落在 `body` 也算过 (留着, 加了说明: 背后不可达由 `#app.inert` 的断言守着)。
  **没有改的**: `notices.js` 的拒绝文案中文表没有进逐字快照 (私有档默认不计量, 看不到这些文案; `request_too_large` 这次有意加了「字节」)。
- 审查者第二轮的 6 个变异里 3 个存活 (1 个它自己判为等价变异) → 补了测试, 并进了脚本 (M45–M47)。
- 它确认的事: 四个时区下 node 测试全绿; 容器查询让 `#main` 成为包含块和层叠上下文, 但 `#main` 里没有 `position: fixed` 的后代, 没有副作用;
  `settings_own_key` 基线它用旧文件树自己重录了一遍, 逐项相等; `zh_pre_3_4c.json` 的 80 条它逐条到 `4fe4694` 的源码里对过。

### 页面承诺核对

第一轮 (PASS-with-fixes): 三组承诺的核心句子独立判定成立, 包括「服务器只在内存中使用, 不写入磁盘、不写入日志」(它另用三把假 key 走了本机实例, 查了全文、前后 10 位、URL 编码形式; 自己扩展了内存探测脚本, 加了 DeepSeek / Gemini)。指出:
- 两条拒绝文案在特定情形下说错 (§4.4) → 已修。
- 「只在内存中使用」没说调用结束后 key 还留在进程内存里, 建议补半句 → **没有照改** (协调方 Q1 裁定不写任何关于多久清除的话; 服务端修正另开会话, 同一次部署)。这条异议留在 §9。
  它的补充实测: `deepseek/`、`gemini/` 前缀与 `anthropic/` 一样只缓存不带 key 的 HTTP 处理器; 进缓存的是 `openai/` 前缀的五家 (OpenAI、通义、Kimi、智谱、硅基流动)。**这比 §3 里我的说法更准: DeepSeek 不在其中。**
- 说过头的四处 → 改准: 「列出用到的来源」→「检索到的来源」; 「保留 14 天」→「约 14 天」; 私有档不写「地址不能改」; 免费模型补「出错时可能改由备用模型作答」。
- 该说没说的 → 补: ⚑ 标记存的还有时间、没有设自动删除、问题和备注的开头也进日志; 开始处理就算一题; cookie 有效期一年、用自己的 key 时也计数; 加密在 Cloudflare 解开。
- 中英不同义 5 处 + 英文语病 4 处 → 改。
- 它对两个探测脚本的评价 (脚本没有改, 另一个会话要按原路径读): `p3_4c_key_e2e.py` 只走了 401 路径, 那条路径上服务端本来就只记异常类型, **没有真正考到脱敏本身** (脱敏由 `tests/test_p2_l1_byok_wire.py` 里上游报错带 key 的用例考); 只搜了一个日志文件; 成功路径、续写、重答、联网工具循环没有实测 (需要真 key)。`p3_4c_key_memory_probe.py` 结论对, 只测了两种前缀、只搜 4 层、没有考察过期之后的清理。

第二轮 (PASS-with-fixes): 新句子逐条判定, 大多属实; 120 秒那条界线它逐个限流源核过, 不会把不是按天的拒绝说成「今日上限」。剩两处:
- `about.quota.count`「被拒绝的不算」是全称, 反例 = 作答开始之后续写 / 重答那一轮撞上全站预算 → 改成「在开始作答之前就被拒绝的不算」。
- `about.quota.3`「回答下方会标明」依赖服务商在流式片段里报模型名, 没有在真实服务商上实测 → 删掉这半句, 测试钉住不许再出现。
- 另: Cloudflare 那句只说了「请求内容」, 回答同样经过 → 改成「请求和回答的内容」; 两处英文润色。
- **没有改的**: 临近 UTC 0 点 (剩余不到 120 秒) 时按天的上限仍显示成「请 N 秒后再试」(N 是准的); uvicorn 访问日志没在页面上说明 (没有访客的内容)。

### 第三轮 (`5d338c7..a186c7b`, 两位都是 PASS)

- 代码审查: 第二轮各项逐条「已解决」(L-g、L-b 同意不改 / 不做); 确认 `fail()` 改用发请求那一刻的上下文之后, 本地失败路径 (连接中断 / 停止 / 无法连接) 的行为与之前逐字相同; 没有新发现。它那边 node 129 通过, 相关 pytest 175 通过。
- 页面承诺核对: 这一轮改的三句 (`about.quota.count`、`about.quota.3`、`about.records.6`) 都判属实、中英同义。它留下的四点都是已裁定不在这一轮改的 (§9 P4、P7, 以及临近 UTC 0 点的措辞、uvicorn 访问日志)。
- 这一轮没有让审查者做变异 (作者同时在用工作区里的文件拍截图); `a186c7b` 之后的提交只有文档、截图和进度登记, 没有再动代码。

## 9. 裁定与待裁

已裁 (协调方受托代裁, 2026-11-29, 消息 `msg_bb25aa4d9f70`):
- Q1 内存缓存 = A: 本分支只改文案 (措辞见 §3), 服务端修法另开会话, 同一次部署。
- Q2 = 关于页如实列出本站会记录 / 发送的东西, 写短, 用「本站会记录 / 会发送」的直白说法, 不替别人承诺。
- Q3 = 语言默认值照建议; 私有档专属的研读包 / 核验 / 画面页徽标这次不译。
- uvicorn 日志处理器没有挂脱敏过滤: 记入 `todo_later`, 这次不改。页面上不出现「绝不」「完全」这类词。

**第二批裁定** (协调方受托代裁, 2026-11-29 第二次派单 `task_136ed1d85f75`; 协调方已看过截图, 会转给主人审 —— **主人点头仍未发生**):

| # | 事项 | 裁定 | 落实 |
|---|---|---|---|
| P1 | 截图由主人点头 (PLAN 3.4c 的验收) | 协调方看过, 转主人审 | 待主人 |
| P2 | 「未验证」那行提示 | 3.5 的抽检结果: 公开站的免费模型 Haiku 5.5 的 5 题里 4 题通过, 按预先登记的判据 (5 题全过) 不达标 ⇒ **保留、显示条件不动**; 措辞改成访客看得懂的话, 只说核实得了的事实, 不写「可能编造」之类的定性 | 已改 (§5); 两档用同一句 |
| P3 | 关于页写「加密在 Cloudflare 那里解开, 请求和回答的内容对它可见」 | 保留 | 无需改 |
| P4 | 页面上是否补「调用结束后 key 可能在内存里保留一段时间」 | 不补; 界面改动与服务端 key 留存的修正**同一次部署**; 部署时用 `p3_4c_key_memory_probe.py` 复验 | 无需改 (部署时的动作) |
| P5 | 私有档开了自带 key 时那句 key 说明换成核实过的版本 + 多一个链接 | 接受 | — |
| P6 | 私有档主区 ≤ 520px 时顶栏两行 | 接受 | — |
| P7 | 页面上按代码默认值写的几个数 | **协调方已只读核对线上公开站实际生效的值, 与页面一致**: 计数保留 14 天; cookie 有效期 31536000 秒 (一年); 免费提问不联网 (`quota_free_web_enabled = False`, 且 `web_search_enabled = False`); embedding 是 `text-embedding-3-small`; 每访客每天 10 题; 每 IP 每天 50 题 | 无需改页面。线上 `web_search_enabled = False` ⇒ `/api/info.web_search` 为假 ⇒ 线上不显示「联网参考」勾选框, 关于页也不显示搜索服务 (Tavily) 那一条 (`about.js` 按 `view.webVisible` 决定)。第一次交付的截图是按代码默认值 (联网开) 起的实例, 图里有这两样; **这次重拍时本机实例改成与线上一致 (联网关)**, 新截图里没有了 |
| P8 | 公开档文案里的「经 Cloudflare」是按本站的部署写的 | 在 `deploy/README.md`「公开实例」里加一行提醒 | 已加 (只这一行) |
| P9 | 私有档专属的几处控件 / 徽标没有英文 | 接受现状 | — |
| P10 | 额度用完时气泡里和输入框下各有一句同样的话 | 接受现状 | — |
| P11 | 截图里的免费模型名 | 线上 `selectable_models` 就是 `haiku-5-5 / Claude Haiku 5.5`, 与截图一致 | — |
| P12 | `README.md`「Status and roadmap」 | 开放时再改 | — |
| — | 合并方式 | 这条分支合并时**压成一个提交** (squash): 早期三个提交 (`ac4f8f2` / `5d338c7` / `a186c7b`) 的留档文件里带含系统用户名的本机路径。不改写分支历史 | 分支头的核对结果见 §10 末尾 |

## 10. 发现 / 没做的

发现:
1. **key 在服务端进程内存里的留存** (§3) —— 比文案要紧, 已报协调方, 另一个会话在修。补充 (独立审查实测): 进缓存的是 `openai/` 前缀的五家, DeepSeek / Gemini / Anthropic 不进。
2. **uvicorn 自己的日志处理器没有挂脱敏过滤** (§3 残余; 独立审查实测确认 `uvicorn`、`uvicorn.access` 的 handler 上没有 `RedactFilter`) —— 已记入 `todo_later`, 这次不改。
3. **两条拒绝文案原本就说错** (§4.4): 不是这次引入的, P2 起就在; 这次修的是展示文案, 服务端仍然用同一个 code 报两种情形 (要彻底分开得加 code, 那是契约改动)。
4. **`llm_config.fell_back` 没有在真实服务商的流上实测过** (它的说明自己写着): 回退发生时徽标能不能标出来没有把握。私有站也受影响 (不是这次的范围)。
5. 页面没有 favicon (`/favicon.ico` 404, 浏览器控制台每次打开报一条) —— 改动前就这样, 没有处理。
6. `/api/flag` 的 `storage_full` (507) 在界面上显示不出来 (`flag.js` 只看 `r.ok`, 显示「记录失败」) —— 改动前就这样。
7. 审查者指出 `p3_4c_key_e2e.py` 没有真正考到脱敏 (见 §8) —— 脚本按协调方要求保持原样、原路径; 结论里已经照此收窄 (§3 的日志一行靠的是代码 + 既有测试, e2e 只证明了「401 路径上没有写出」)。

没做的 / 没验证的:
- 主人还没有看截图 (验收本身)。
- 没有在线上站、真机、真手机上看过; 截图是 Chrome 无头模式下 390px 宽的窗口, 不是真手机 (没有测过 iOS Safari 的 `100dvh`、软键盘弹起时的布局)。
- 没有测过 Firefox / Safari (容器查询、`:has()`、`inert` 都是 2023 年前后各家才齐的特性; 旧浏览器上的退化: 顶栏不换行、徽标用省略号; 抽屉和关于面板背后的内容仍可 Tab 到)。
- 英文文案没有请母语者看过 (独立审查者逐条比了同义和语病)。
- 自带 key 的**成功**路径 (真 key 答题、续写、联网) 上的日志和内存行为没有实测 (需要真 key; 3.5 的冒烟会走到)。
- 线上 `.env` 的取值 (P7)。
- 合并: 这条分支从本地 main `4fe4694` 拉出; 另一个会话在改 `server/providers.py`, 与本分支改的文件不重叠 (`webchat/**`、`tests/`、`docs/design/`、`.work/`), 但两边都会动 `_progress.json` 和 `trace.jsonl` (追加型)。按 PLAN §6, 合并前把两条分支试合到一起, 在深度 1 克隆 + 独立 venv 里跑一遍全量。

## 11. 复盘 (规则 C)

**保留下来的做法**
- 动手之前先用本机公开档实例截「改动前」的图、把私有档界面文字录成基线: 「私有档逐字不变」因此能逐字比, 不是凭印象; 后来审查者质疑基线来源时, 也能用旧文件树重录来对。
- 页面上的事实分两类处理: 接口给得出的运行时取 (用 7 而不是默认的 10 来测, 写死的实现会露馅); 给不出的写在文案里, 但每一条都有一个测试把它钉到服务端代码上。
- 承诺类文案三道闸: 必须有的话、不许有的话、整组指纹。指纹看着笨, 但它是唯一能抓住「关键词都没碰、只改了一个词」的。
- 审查者做出来的每个存活变异都补测试并收进变异脚本, 脚本从 27 个长到 49 个。
- 核实表在审查者派出之后才提交, 任务书里写明不要读: 两位审查者都是自己走到代码里去的, 其中一位把我的一处说法 (DeepSeek 进缓存) 纠正了。

**必须补上的缺口**
- **提交前没有跑全量 pytest** (只按文件名挑了前端相关的几个), `ac4f8f2` 带着一条必红的测试; 是深度 1 克隆里的全量跑抓到的 (`failures/p3_4c_clone_pytest_attempt_1.md`)。读前端源码的静态闸散在名字不带 webchat 的文件里。⇒ 动 `webchat/**` 一律跑全量。
- **第一版把布局断点设在窗口宽度上**, 只测了 390 和 1280 两个宽度; 审查者量出 641–880px 溢出。改成 900 之后又被自己的变异 M35 存活证明不对 (`failures/p3_4c_mutation_M35_attempt_1.md`): 测试少查了一个维度 (徽标上的字读不读得全)。⇒ 布局类改动先问「它取决于什么」(这里是主区宽度和文字长度), 测试要扫界线两侧, 断言要覆盖「看得全」而不只是「没掉出去」。
- **第一版文案里有两句没有逐字核到底**: 「被拒绝的不算」(全称, 有反例) 和「回答下方会标明」(依赖一个没实测过的字段)。都是第二轮审查抓的。⇒ 写「都 / 不 / 会」这类全称句时, 先自己找一次反例。
- 「该说没说」这一类我自己只列了五条, 审查者又找出四条 (⚑ 的备注进日志、标记文件不自动删除、cookie 有效期、失败的题照样计数)。⇒ 盘「本站记录什么」要从写入点 (日志调用、文件、库) 反着列, 不要从页面想说什么正着列。

**关键决策复盘**
- 内存缓存的发现先报、再继续 (任务书的要求): 协调方因此能把服务端修正并进同一次部署。如果当时只改了文案措辞绕过去, 这件事就留在了线上。
- 语言默认值只看浏览器**首选**语言: 日文浏览器的候选列表里通常有英文, 往后看会把私有档的日文用户切成英文。这是录 ja-JP 基线时想到的, 不是事先设计的。
- 顶栏换行最后用了容器查询 + `:has()`: 比按窗口宽度的写法多依赖两项较新的浏览器特性, 换来的是不用为每种 (档位 × 语言 × 是否自带 key × 侧栏开合) 组合找一个窗口宽度。旧浏览器的退化是「不换行 + 省略号」, 可以接受。
- 没有翻私有档专属的那几处 (裁定): 省了约 30 条文案和三组钉着中文原文的旧测试的改动, 代价是英文浏览器的私有档用户会看到混排。

## 12. 第二次派单之后 (2026-11-29, `task_136ed1d85f75`)

**改了什么** (两个提交: `31bb9d5`、`d45bb16`; 都带 `[skip ci]`)
- 「未验证」那行提示: 措辞改写, 按显示它的那一支各配一句 (§5); 显示条件没有动 (`webchat/app.js` 里两处 `hidden` 的赋值与 `4fe4694` 相同, 只各加了一行设文字)。
- `deploy/README.md`「公开实例」加一行提醒 (§9 P8)。
- 本机截图实例的联网开关改成与线上一致 (关; `p3_4c_local_public.sh`, 想看联网勾选框时 `WEB_SEARCH=true`)。
- 服务端仍然一行没动。

**测试** (代码终版 `d45bb16`)

| 在哪跑 | 条件 | 前端 node | `pytest -m "not slow"` |
|---|---|---|---|
| 深度 1 克隆 + 独立 venv | 没有 `.env` / `data/` / playwright (CI 同款) | 130 通过 / 0 失败 | 3658 passed / 62 skipped / 0 failed |
| 同一个克隆 | 装了 playwright + 主仓 `.env` 的副本, 不设 `LITELLM_MODE` | 130 通过 / 0 失败 | 3736 passed / 59 skipped / 0 failed |
| 本工作区 | 研究数据副本 + 索引副本 | 130 通过 / 0 失败 | 3795 passed / 0 skipped / 0 failed |

新增: `i18n.test.mjs` +1 条 (两句的逐字断言、提示里的「来源」与回答下方折叠区同名、一组不许出现的定性词、`index.html` 的默认文字);
`app_tier.test.mjs` 那条「显示条件没有变」里加了文字断言和一段公开档线上现状 (两句随是否在用自己的 key 来回换、换语言后不被静态文案盖回去);
`tests/test_webchat_page_claims.py` +1 条 (把「还没有通过本站的抽检」钉到 `server/config.py` 里 `verified` 的含义上; 前端判的是「不为 true」)。
变异: **56 / 56** (新增 M51–M57: 写回旧句 / 加定性词 / 英文说过头 / 私有档仍是旧句 / `verified` 的含义被改 / 用自己的 key 时显示本站模型那句 / 清掉 key 后不换回)。

**独立审查** (同两位审查者, 窄范围; 任务书 `subagent_prompts/p3_4c_review_round4.md`, 第五轮的任务在消息里, 内容记在下面)

| 审查者 | 第四轮 (`31bb9d5`) | 第五轮 (`d45bb16`) |
|---|---|---|
| 代码审查 (`oh-my-claudecode:code-reviewer`, opus) | **PASS** | **PASS** |
| 页面承诺核对 (`oh-my-claudecode:verifier`, opus) | **PASS-with-fixes** | **PASS** |

- 第四轮 · 页面承诺核对: 新句对本站模型那一支属实、没有定性、中英同义; `deploy/README.md` 点到的三个文案 key 就是界面上提到 Cloudflare 的全部。
  指出一处: 用自己的 key 时固定显示同一句, 而自带 key 可选的模型里有本站模型验过的 (Claude Opus 5), 对它说「这个模型还没有通过本站的抽检」不准 →
  这一支改成另一句 (`d45bb16`)。另记: 检索 0 条时页面上没有「来源」区域而提示仍让人对照来源 (极少见, 没有改);
  下拉后缀和回答下方徽标的「未验证」对「抽检过但没达标」的模型字面上不严格 (没有改, 派单只点了输入框下这一行)。
- 第四轮 · 代码审查: 显示条件没有变; 私有档基线的比对口径没有放过别的变化 (只换完全相同的那一行, 并自查旧句恰好在三个状态里各一次);
  快照拿掉这一条后保护没有变弱 (逐字断言 + 指纹 + 断言快照里确实没有它)。LOW: `app.js` 一行内部注释还是旧说法 (变异 M12 拿它当定位串, 维持原样)。
- 第五轮: 两位都 PASS。页面承诺核对者确认新句对自带 key 可选的每个模型都属实 (说的是「这一组没有逐个抽检过」, 不对某一个模型下结论), 第四轮那条算解决;
  代码审查者确认两处显示条件一字未动、换语言时 (`applyStatic()` 之后的 `refreshTierUI()`) 不会被 `index.html` 上的默认句盖回去, 并看了启动时接口没回来 / 接口失败 / 自带 key 时下拉禁用三条边缘路径。
  留下的 LOW (没有改): `i18n.test.mjs` 豁免表里 `model.warning` 这个前缀顺带豁免了 `model.warningOwnKey` (结果是对的); 访客读到「这一组没有逐个抽检过」时不知道自己选的那个有没有被抽检过 —— 前端没有按服务商 / 模型区分的标记, 这是现在能给出的最准的说法。

**截图** (30 张全部重拍, `manifest.json` 里的提交 = `d45bb16`; 脚本自检无横向溢出、无页面脚本报错)
- 与第一次交付的图的差别: ① 输入框下那行提示是新句 (本站模型那句: 01、06–09、11–13、17–19、24–26 等所有带输入框的公开档图; 用自己的 key 那句: 05);
  ② 本机实例的联网开关与线上一致 (关), 所以公开档的图里没有「联网参考」勾选框, 关于页没有搜索服务那一条 (03、15、23、27);
  ③ 私有档对照图 28、30 的可见内容没有变 (选的是验过的模型, 那行提示不显示), 29 也没有变。
- 协调方点名的 01、13、18、25 都在其中。文件名和内容说明同 §7 的表。

**分支头有没有带系统用户名的本机路径** (协调方要求核对; 合并方式已裁定为压成一个提交)
- 本分支新增或改过的文件 (`git diff --name-only 4fe4694..HEAD`, 含截图清单、留档的任务书、变异输出): **0 个**含这类路径。
- 分支头整棵树里含这类路径的文件有 60 个, **全部是基线 `4fe4694` (本地 main) 里原本就有的**, 本分支一个都没有碰:
  `docs/evidence/` 38 个、`docs/plans/` 16 个、`.work/10_split_and_public/` 3 个、`eval/prod_wirein/` 2 个、`docs/history/` 1 个。
  ⇒ 压成一个提交能去掉的是早期三个提交 (`ac4f8f2` / `5d338c7` / `a186c7b`) 留档文件里的那几处; main 上原有的 60 个文件不在这次的范围里, 压提交也不会改变它们。
  ```bash
  U=$(whoami)
  git grep -l "$U" HEAD | wc -l                                   # 60
  comm -12 <(git grep -l "$U" HEAD | sed 's/^HEAD://' | sort) <(git grep -l "$U" 4fe4694 | sed 's/^4fe4694://' | sort) | wc -l   # 60
  comm -12 <(git grep -l "$U" HEAD | sed 's/^HEAD://' | sort) <(git diff --name-only 4fe4694..HEAD | sort) | wc -l               # 0
  ```

**仍然没有发生的**: 主人看截图点头; 合并; 部署 (界面改动须与服务端 key 留存的修正同一次部署, 部署时用 `p3_4c_key_memory_probe.py` 复验)。

## 补记 (2026-12-10): 承诺类文案 `notes.quota.p` 中文格改书面语

对外内容审查 R-6 (`sdtm-pedia/.work/12_content_polish/AUDIT.md`) 把首句「每个浏览器每天可以免费问 {n} 题」改为「每个浏览器每日可免费提问 {n} 次」, 并把句内半角标点换成全角; 英文、日文格不变。
对着代码重核: 按访客 (浏览器 cookie) 每日计数 `quota_free_per_day`、同一 IP 合计上限 `quota_free_per_ip_day`、全站每日花费上限, 任一用完即拒 (`server/quota.py` 第 50-60 行默认值与 `_keys`)。同一轮把「关于」页的 `about.quota.1` 改成同样的「每日可免费提问 {n} 次」、`about.quota.reset` 换全角标点 (独立复核指出两处口径不一)。
说的事没有变, 只是措辞; 指纹已更新 (`webchat/tests/i18n.test.mjs` `PROMISE_SHA`)。

## 补记 (2026-12-18): 承诺类文案标点统一 + 书面化 (文案长尾)

范围: `.work/12_content_polish` 第二轮 (问答站文案长尾)。原则: 只换标点 (中文全角、日文括号与冒号全角)、口语改书面语 (你→您、里→中、点→点击、记在→计入、占→占用、这样提问→使用自己的 key 提问 …),
**说的事不变** —— 不加、不减任何一项承诺; 必含词 (只在内存中使用 / 不写入磁盘 / 不写入日志 / 未加密 / 100 个字符 / 对它可见 / Cloudflare 有无) 照旧由 `i18n.test.mjs` 钉住;
唯一的措辞闸变化: `about.byok.k4pub`「不能改」→「不可更改」, 断言同步改为查「不可更改」(私有档那句仍断言不出现)。
对着代码重核的依据与 2026-11-29 核实表相同。逐句如下 (只列有变化的格):

**第二轮 (同日, bot 受托代裁) 两处措辞改动, 不止标点**: `about.source.p` 改写主语 (原句「由 CDISC…整理而成」可能被读成 CDISC 本身做的整理; 新句写明是 sdtm-pedia 项目据 CDISC 公开标准整理, 与 `vendor/sdtm-pedia/DISCLAIMER.md`「independent … NOT an official CDISC product」一致, 未新增承诺); 新增 `quota.rulesByok`: 自带 key 时徽标不显示重置时刻, title 换成这句, 不再说「徽标显示的时刻」; 「自带 key 不占用免费额度」依据 `server/quota.py` 第 420 行 (`if st.byok or not metered: return`), UTC 0 点重置同 `quota.rules`。

| key | 格 | 原文 | 新文 |
|---|---|---|---|
| `byok.hintPublic` | zh | key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求经 Cloudflare 发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。用自己的 key 提问不占免费额度, 模型调用的费用记在你的服务商账户上。 | key 保存在您这台设备的浏览器中（未加密），点击「清除 key」即可删除。使用它提问时，key 随请求经 Cloudflare 发送到本站服务器；服务器只在内存中使用，用于调用您所选的服务商，不写入磁盘、不写入日志。使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。 |
| `byok.hintPublic` | ja | キーはこの端末のブラウザに保存されます (暗号化なし)。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に Cloudflare を経由して本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。自分のキーでの質問は無料枠を使いません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 | キーはこの端末のブラウザに保存されます（暗号化なし）。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に Cloudflare を経由して本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。自分のキーでの質問は無料枠を使いません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 |
| `byok.hintPrivate` | zh | key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。 | key 保存在您这台设备的浏览器中（未加密），点击「清除 key」即可删除。使用它提问时，key 随请求发送到本站服务器；服务器只在内存中使用，用于调用您所选的服务商，不写入磁盘、不写入日志。模型调用的费用计入您的服务商账户。 |
| `byok.hintPrivate` | ja | キーはこの端末のブラウザに保存されます (暗号化なし)。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 | キーはこの端末のブラウザに保存されます（暗号化なし）。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 |
| `about.byok.2pub` | zh | 这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。仍有频率限制; 检索等辅助调用用的是本站自己的 key, 也有每日上限。 | 使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。仍有频率限制；检索等辅助调用使用本站自己的 key，同样有每日上限。 |
| `about.byok.2priv` | zh | 模型调用的费用记在你的服务商账户上。检索等辅助调用用的是本站自己的 key。 | 模型调用的费用计入您的服务商账户。检索等辅助调用使用本站自己的 key。 |
| `about.byok.k1` | zh | key 保存在你这台设备的浏览器里 (localStorage, 未加密), 直到你点「清除 key」或清除本站的浏览器数据。 | key 保存在您这台设备的浏览器中（localStorage，未加密），直到您点击「清除 key」或清除本站的浏览器数据。 |
| `about.byok.k1` | ja | キーはこの端末のブラウザ (localStorage、暗号化なし) に保存され、「キーを削除」を押すか本サイトのブラウザデータを消すまで残ります。 | キーはこの端末のブラウザ（localStorage、暗号化なし）に保存され、「キーを削除」を押すか本サイトのブラウザデータを消すまで残ります。 |
| `about.byok.k2pub` | zh | 只有用它提问时才会发出: key 放在那次提问的请求头里, 经 Cloudflare 再到本站服务器。 | 仅在使用它提问时才会发送：key 放在该次提问的请求头中，经 Cloudflare 再到达本站服务器。 |
| `about.byok.k2priv` | zh | 只有用它提问时才会发出: key 放在那次提问的请求头里, 发到本站服务器。 | 仅在使用它提问时才会发送：key 放在该次提问的请求头中，发送到本站服务器。 |
| `about.byok.k3` | zh | 服务器只在内存中使用它, 不写入磁盘, 不写入日志。 | 服务器只在内存中使用它，不写入磁盘，不写入日志。 |
| `about.byok.k4pub` | zh | 它只用来向你选的那家服务商请求生成回答, 接口地址是本站预设的, 不能改。 | 它仅用于向您所选的服务商请求生成回答，接口地址由本站预设，不可更改。 |
| `about.byok.k4priv` | zh | 它只用来向你选的那家服务商请求生成回答。 | 它仅用于向您所选的服务商请求生成回答。 |
| `about.records.1` | zh | 问题的开头 (最多 100 个字符) 会写进服务器日志, 用来排查问题。 | 问题的开头（最多 100 个字符）会写入服务器日志，用于排查问题。 |
| `about.records.1` | ja | 質問の冒頭 (最大 100 文字) を、障害調査のためにサーバーのログに書き込みます。 | 質問の冒頭（最大 100 文字）を、障害調査のためにサーバーのログに書き込みます。 |
| `about.records.2` | zh | 为了计算额度和各项每日上限, 本站按你的 IP 地址和一个匿名的浏览器标识 (cookie, 有效期一年) 计数, 用自己的 key 时也一样; 计数保留约 {days} 天。 | 为了计算额度和各项每日上限，本站按您的 IP 地址和一个匿名的浏览器标识（cookie，有效期一年）计数，使用自己的 key 时也一样；计数保留约 {days} 天。 |
| `about.records.2` | ja | 無料枠と 1 日の上限を数えるため、本サイトはあなたの IP アドレスと匿名のブラウザ識別子 (cookie、有効期間 1 年) ごとにカウンターを持ちます。自分のキーを使うときも同じです。カウンターは約 {days} 日間保持します。 | 無料枠と 1 日の上限を数えるため、本サイトはあなたの IP アドレスと匿名のブラウザ識別子（cookie、有効期間 1 年）ごとにカウンターを持ちます。自分のキーを使うときも同じです。カウンターは約 {days} 日間保持します。 |
| `about.records.3` | zh | 点回答下面的「⚑ 标记」时, 那一条的问题、回答、你写的备注、模型名和时间会存到服务器上 (没有设自动删除); 问题和备注的开头也会写进服务器日志。 | 点击回答下方的「⚑ 标记」时，该条的问题、回答、您填写的备注、模型名和时间会保存到服务器上（未设置自动删除）；问题和备注的开头也会写入服务器日志。 |
| `about.records.3` | ja | 回答の下の「⚑ 報告」を押すと、その質問、回答、あなたのメモ、モデル名、時刻がサーバーに保存されます (自動削除は設定していません)。質問とメモの冒頭はサーバーのログにも書き込まれます。 | 回答の下の「⚑ 報告」を押すと、その質問、回答、あなたのメモ、モデル名、時刻がサーバーに保存されます（自動削除は設定していません）。質問とメモの冒頭はサーバーのログにも書き込まれます。 |
| `about.records.4` | zh | 为了检索和作答, 你的问题会发给 embedding 服务 (OpenAI), 问题和这次对话最近的几轮会发给答题模型的服务商; 用自己的 key 时就是你选的那家。 | 为了检索和作答，您的问题会发送给 embedding 服务（OpenAI），问题和本次对话最近的几轮会发送给答题模型的服务商；使用自己的 key 时即为您所选的服务商。 |
| `about.records.4` | ja | 検索と回答のため、質問は埋め込み (embedding) サービス (OpenAI) に送られ、質問と会話の直近のやり取りは回答モデルのプロバイダに送られます。自分のキーを使うときは、選んだプロバイダです。 | 検索と回答のため、質問は埋め込み（embedding）サービス（OpenAI）に送られ、質問と会話の直近のやり取りは回答モデルのプロバイダに送られます。自分のキーを使うときは、選んだプロバイダです。 |
| `about.records.5` | zh | 勾了「联网参考」时, 模型写出的搜索词会发给搜索服务 (Tavily)。 | 勾选「联网参考」时，模型生成的搜索词会发送给搜索服务（Tavily）。 |
| `about.records.5` | ja | 「Web 参照」をオンにすると、モデルが作った検索語が検索サービス (Tavily) に送られます。 | 「Web 参照」をオンにすると、モデルが作った検索語が検索サービス（Tavily）に送られます。 |
| `about.records.6` | zh | 所有请求都经 Cloudflare 转发到本站; 加密在 Cloudflare 那里解开, 请求和回答的内容 (包括你的问题和自带的 key) 对它可见。 | 所有请求都经 Cloudflare 转发到本站；加密在 Cloudflare 处解除，请求和回答的内容（包括您的问题和自带的 key）对它可见。 |
| `about.records.6` | ja | すべてのリクエストは Cloudflare を経由して本サイトに届きます。暗号化は Cloudflare で解かれるため、リクエストと回答の内容 (質問や自分のキーを含む) は Cloudflare から見える状態です。 | すべてのリクエストは Cloudflare を経由して本サイトに届きます。暗号化は Cloudflare で解かれるため、リクエストと回答の内容（質問や自分のキーを含む）は Cloudflare から見える状態です。 |
| `about.records.7` | zh | 对话记录保存在你这台设备的浏览器里, 清除本站的浏览器数据即删除。 | 对话记录保存在您这台设备的浏览器中，清除本站的浏览器数据即可删除。 |
| `about.source.public` | zh | 本站只收录这些公开标准的内容, 不含任何真实临床研究的数据。 | 本站仅收录上述公开标准的内容，不含任何真实临床研究的数据。 |
| `notes.scope.p` | zh | 只收录 CDISC 公开发布的标准内容, 不含任何真实临床研究的数据。回答由模型生成, 可能有错, 请以标准原文为准。 | 仅收录 CDISC 公开发布的标准内容，不含任何真实临床研究的数据。回答由模型生成，可能存在错误，请以标准原文为准。 |
| `about.quota.reset` | zh | ，每天 {time} 重置（按你设备的时区显示，即 UTC 0 点） | ，每天 {time} 重置（按您设备的时区显示，即 UTC 0 点） |
| `about.quota.reset` | ja |  (毎日 {time} にリセット。端末のタイムゾーンで表示しており、UTC 0 時に相当します) | （毎日 {time} にリセット。端末のタイムゾーンで表示しており、UTC 0 時に相当します） |
| `about.quota.2` | zh | 同一 IP 下的访客另有一个合计上限; 全站每天还有一个总预算。任何一个用完, 免费提问都会暂停到下一次重置。 | 同一 IP 下的访客另有合计上限；全站每日另有总预算。任一额度用完后，免费提问将暂停至下一次重置。 |
| `about.quota.count` | zh | 一道题一旦开始处理就算一题: 中途出错或你点了停止也算; 在开始作答之前就被拒绝的不算。 | 每道问题自开始处理起即计为一次：中途出错或被您停止的也计入；在开始作答前即被拒绝的不计入。 |
| `about.quota.3` | zh | 免费提问使用的模型: {models}; 出错时可能改由备用模型作答。免费提问不联网检索。 | 免费提问使用的模型：{models}；出错时可能改由备用模型作答。免费提问不联网检索。 |
| `about.quota.4` | zh | 用完之后可以等重置, 或者在设置里填自己的 API key 继续提问。 | 额度用完后，可以等待重置，或在设置中填写自己的 API key 继续提问。 |
| `about.quota.4` | en | When it runs out you can wait for the reset, or add your own API key in Settings and keep asking. | When the quota runs out, you can wait for the reset or add your own API key in Settings to continue asking. |
| `notes.quota.p` | zh | 每个浏览器每日可免费提问 {n} 次{reset}。同一 IP 另有合计上限，全站每天还有总预算；任一用完，免费提问会暂停到重置。 | 每个浏览器每日可免费提问 {n} 次{reset}。同一 IP 另有合计上限，全站每日另有总预算；任一额度用完后，免费提问将暂停至重置。 |
| `notes.byok.p` | zh | 额度用完或想换个模型时, 可以在设置里选一家服务商、填自己的 API key。这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。 | 额度用完或希望换用其他模型时，可在设置中选择服务商并填写自己的 API key。使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。 |
| `about.what.p` | zh | 针对 CDISC SDTM 标准的检索增强问答: 先从知识库里检索相关段落, 再由大语言模型据此作答, 并列出检索到的来源。 | 针对 CDISC SDTM 标准的检索增强问答：先从知识库中检索相关段落，再由大语言模型据此作答，并列出检索到的来源。 |
| `about.source.p` | zh | 知识库来自 sdtm-pedia: 把 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 和受控术语整理成的 Markdown 文档。 | 知识库来自 sdtm-pedia：该项目以 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 与受控术语为依据，整理成 Markdown 文档。 |
| `about.source.p` | en | The knowledge base is sdtm-pedia: the SDTM v2.0, SDTMIG v3.4 and controlled terminology that CDISC has publicly released, restructured into Markdown. | The knowledge base is sdtm-pedia, a project that restructures the SDTM v2.0, SDTMIG v3.4 and controlled terminology publicly released by CDISC into Markdown. |
| `about.source.p` | ja | ナレッジベースは sdtm-pedia です。CDISC が公開している SDTM v2.0、SDTMIG v3.4 と統制用語を Markdown に整理したものです。 | ナレッジベースは sdtm-pedia です。このプロジェクトが、CDISC の公開している SDTM v2.0、SDTMIG v3.4 と統制用語をもとに Markdown に整理しました。 |
| `model.warning` | zh | ⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。 | ⚠ 该模型尚未通过本站的抽检，请对照回答下方的「来源」核实。 |
| `model.warningOwnKey` | zh | ⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。 | ⚠ 使用自己的 key 时可选的模型，本站未逐一抽检，请对照回答下方的「来源」核实。 |
| `quota.rules` | zh | 额度规则 | 额度规则：每日 UTC 0 点重置，徽标显示的是您设备所在时区的时刻（点击查看详情） |
| `quota.rules` | en | Quota rules | Quota rules: resets daily at 00:00 UTC; the badge shows the time in your device's time zone (click for details) |
| `quota.rules` | ja | 無料枠のルール | 無料枠のルール：毎日 UTC 0 時にリセット。バッジの時刻は端末のタイムゾーンで表示（クリックで詳細） |
| `quota.rulesByok` | zh | (新增) | 额度规则：使用自己的 key 提问不占用免费额度；免费额度每日 UTC 0 点重置（点击查看详情） |
| `quota.rulesByok` | en | (新增) | Quota rules: questions asked with your own key do not use the free quota; the free quota resets daily at 00:00 UTC (click for details) |
| `quota.rulesByok` | ja | (新增) | 無料枠のルール：自分のキーでの質問は無料枠を使いません。無料枠は毎日 UTC 0 時にリセット（クリックで詳細） |

独立复核 (规则 D) 与规则 A 抽检结论见 `.work/12_content_polish/evidence/copy_longtail/step_copy_audit.md`; 两个指纹 (`PROMISE_SHA`、`PROMISE_SHA_JA`) 已按新句更新。
