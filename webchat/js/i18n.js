// 界面文字的中文 / 英文两套 + 当前语言。只管"界面上的字" (按钮、提示、报错的展示文案), 不管答案、不管检索。
// 不碰业务状态; DOM 只在 applyStatic / setLang 里碰, 且都容忍没有 document (node 测试)。
//
// 每条 = [中文, English], 两格都必须有字 (tests/i18n.test.mjs 钉住)。中文那一格是 3.4c 之前界面上的原文,
// 一个字都不要顺手改: 私有档中文界面逐字不变由 tests/test_webchat_i18n_browser.py 的基线守着。
// ⚠ 「本站会记录 / 会发送」「key 怎么保存和使用」这几段是对访客的承诺, 每一句都对着代码核实过
// (.work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md); 改服务端行为时要回来改这里。
// 没翻的 (只在私有档出现, 2026-11-29 裁定这次不译): 检索范围那一组控件、研读包 / 确定性核验 / 画面页的徽标。

export const LANGS = ["zh", "en"];
export const LANG_LS = "sdtm_ui_lang";   // 用户点过语言切换才写; 没有 = 跟浏览器
export const TIER_LS = "sdtm_ui_tier";   // 上次 /api/info 的档位, 只用来避免「其它语言」的访客每次打开都闪一下

const M = {
  // ── 骨架 ──
  "app.title": ["SDTM 知识库助手", "SDTM Knowledge Assistant"],
  "side.collapse": ["收起侧栏", "Collapse sidebar"],
  "side.expand": ["展开侧栏", "Expand sidebar"],
  "side.new": ["＋ 新对话", "＋ New chat"],
  "chat.untitled": ["新对话", "New chat"],
  "chat.rename": ["双击重命名", "Double-click to rename"],
  "chat.delete": ["删除", "Delete"],
  "chat.deleteConfirm": ["确认删除", "Confirm delete"],
  "lang.other": ["EN", "中文"],
  "lang.switch": ["Switch to English", "切换到中文"],
  "about.open": ["关于", "About"],
  "about.close": ["关闭", "Close"],
  "toBottom": ["↓ 回到底部", "↓ Back to bottom"],
  "list.sep": ["、", ", "],

  // ── 设置面板 ──
  "settings.title": ["设置", "Settings"],
  "settings.display": ["显示", "Display"],
  "settings.citations": ["显示正文行内出处 (调试用)", "Show inline source tags in answers (for debugging)"],
  "settings.citationsHint": ["关闭时出处只在底部「来源」里看; 生成中不可切换。",
    "When off, sources are listed only under “Sources” below each answer. Cannot be changed while an answer is being generated."],
  "byok.heading": ["自己的 API key (可选)", "Your own API key (optional)"],
  "byok.provider": ["服务商", "Provider"],
  "byok.none": ["不用 · 使用本站额度", "None · use the site's quota"],
  "byok.model": ["模型", "Model"],
  "byok.key": ["API key", "API key"],
  "byok.keyPlaceholder": ["粘贴 key", "Paste your key"],
  "byok.clear": ["清除 key", "Clear key"],
  "byok.hintPublic": [
    "key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求经 Cloudflare 发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。用自己的 key 提问不占免费额度, 模型调用的费用记在你的服务商账户上。",
    "The key is stored in this device's browser (unencrypted); “Clear key” deletes it. When you ask with it, the key travels with the request through Cloudflare to this site's server; the server uses it in memory only, to call the provider you chose, and does not write it to disk or to logs. Questions asked with your own key do not use the free quota; the model calls are billed to your provider account."],
  "byok.hintPrivate": [
    "key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。",
    "The key is stored in this device's browser (unencrypted); “Clear key” deletes it. When you ask with it, the key travels with the request to this site's server; the server uses it in memory only, to call the provider you chose, and does not write it to disk or to logs. The model calls are billed to your provider account."],
  "byok.more": ["key 的保存和使用 · 详细说明", "How the key is stored and used · details"],
  "byok.statusOn": ["已启用自己的 key", "Using your own key"],
  "byok.statusNoKey": ["未填 key · 仍使用本站额度", "No key entered · still using the site's quota"],
  "byok.badKey": ["key 含空格或非 ASCII 字符, 未保存", "The key contains spaces or non-ASCII characters; it was not saved"],
  "byok.cleared": ["已清除 key", "Key cleared"],
  "byok.openSettings": ["在设置里填自己的 API key", "Add your own API key in Settings"],

  // ── 输入区 ──
  "input.placeholder": ["问点关于 SDTM 的……", "Ask something about SDTM…"],
  "model.select": ["答题模型", "Answering model"],
  "model.unverifiedOption": ["{label} ⚠未验证", "{label} ⚠ unverified"],
  // 「未验证」提示。显示条件在 app.js (syncWarning / refreshTierUI); 2026-12 换皮起公开档的本站模型不在输入框下常驻 (由下拉选项文字和回答徽标标出), 其余同 3.4c: 所选本站模型的 verified 不为 true, 或在用自己的 key。
  // 措辞 2026-11-29 改过 (原句「该模型的反捏造边界未在其上验证」是内部用语, 访客读不懂); 两档用同一句。
  // 只说核实得了的事: verified ⟺ 该模型跑过本站的抽检并通过 (server/config.py SelectableModel); 不为 true = 没抽检过, 或抽检了没达标
  // (公开站的免费模型: 3.5 抽检 5 题过 4 题, 判据是 5 题全过)。⛔ 不写「可能编造」之类的定性, 不夸大。
  // 在用自己的 key 时显示的是另一句 (model.warningOwnKey): 自带 key 可选的模型里有本站模型验过的 (例如 Claude Opus 5),
  // 对它说「这个模型还没有通过抽检」不准 (独立审查第四轮指出); 准的是「这一组模型本站没有逐个抽检过」——
  // 前端对自带 key 一律显示这行提示, 没有按服务商 / 模型区分的标记。
  "model.warningOwnKey": ["⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。",
    "⚠ The models available with your own key have not each been spot-checked by this site; please check each answer against the “Sources” listed under it."],
  "model.warning": ["⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。", "⚠ This model has not yet passed this site's spot check; please check each answer against the “Sources” listed under it."],
  "web.label": ["联网参考", "Web reference"],
  "web.title": ["让模型自行决定是否搜索公开网络 (业界实践参考, 非标准依据)",
    "Let the model decide whether to search the public web (industry practice for reference, not a standards source)"],
  "web.titleFree": ["免费额度不联网; 在设置里填入自己的 API key 后可用",
    "Free questions do not search the web; available once you add your own API key in Settings"],
  "send.title": ["发送 (Enter)", "Send (Enter)"],
  "send.aria": ["发送", "Send"],
  "send.stopTitle": ["停止生成", "Stop generating"],
  "send.stopAria": ["停止", "Stop"],
  "footnote": ["Enter 发送 · Shift+Enter 换行 · 回答由模型生成, 请以 CDISC 标准原文为准。",
    "Enter to send · Shift+Enter for a new line · Answers are generated by a model; the CDISC standards are the authority."],

  // ── 空状态 ──
  "empty.lead": ["基于 CDISC SDTM IG / Model / 术语表的检索增强问答。回答附来源, 请以标准原文为准。",
    "Retrieval-augmented Q&A over the CDISC SDTM IG, the SDTM model and controlled terminology. Answers list their sources; the standards themselves are the authority."],
  "ex.1": ["AE 域中 AESER 与 AESEV 的区别是什么?", "What is the difference between AESER and AESEV in the AE domain?"],
  "ex.2": ["SUPPQUAL 什么情况下使用? 举一个 AE 的例子", "When is SUPPQUAL used? Give an example for AE."],
  "ex.3": ["--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?",
    "How is a partial ISO 8601 date (only year and month known) written in a --DTC variable?"],
  "ex.4": ["本研究 ST01 的 VS 域有哪些测试项?", "Which tests does the VS domain of this study (ST01) contain?"],
  // 公开档才有的四段说明 (空状态, 示例题下方)
  "notes.ask.h": ["能问什么", "What you can ask"],
  "notes.ask.p": ["CDISC SDTM 标准里的内容: 域和变量的定义、受控术语、实施指南的规则和举例。",
    "What the CDISC SDTM standards say: domain and variable definitions, controlled terminology, and the rules and examples of the implementation guide."],
  "notes.scope.h": ["不包含什么", "What is not here"],
  "notes.scope.p": ["只收录 CDISC 公开发布的标准内容, 不含任何真实临床研究的数据。回答由模型生成, 可能有错, 请以标准原文为准。",
    "Only content from the standards that CDISC has published; no data from any real clinical study. Answers are generated by a model and can be wrong; the standards themselves are the authority."],
  "notes.quota.h": ["免费额度", "Free quota"],
  "notes.quota.p": ["每个浏览器每天可以免费问 {n} 题{reset}。同一 IP 另有合计上限, 全站每天还有总预算; 任一用完, 免费提问会暂停到重置。",
    "Each browser can ask {n} free questions per day{reset}. There is also a combined limit per IP address and a daily budget for the whole site; when any of them runs out, free questions pause until the reset."],
  "notes.quota.reset": [", 每天 {time} 重置", ", resetting at {time}"],
  "notes.byok.h": ["用自己的 API key", "Using your own API key"],
  "notes.byok.p": ["额度用完或想换个模型时, 可以在设置里选一家服务商、填自己的 API key。这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。",
    "When the quota runs out, or to try another model, pick a provider in Settings and enter your own API key. Those questions do not use the free quota; the model calls are billed to your provider account."],
  "notes.more": ["关于本站 · 本站会记录什么 · key 怎么保存", "About this site · what it records · how your key is handled"],
  "quota.rules": ["额度规则", "Quota rules"],

  // ── 消息 ──
  "answer.empty": ["(无内容)", "(no content)"],
  "err.interruptedKept": ["连接中断（已保留已生成内容）", "Connection lost (the text generated so far was kept)"],
  "err.interrupted": ["连接中断", "Connection lost"],
  "err.stopped": ["已停止", "Stopped"],
  "err.noConnect": ["无法连接服务", "Cannot reach the service"],
  "err.genFailed": ["生成失败", "Generation failed"],
  "err.server": ["服务错误 {status}", "Server error {status}"],
  "err.serverDetail": ["服务错误 {status}: {detail}", "Server error {status}: {detail}"],
  "retry": ["重试", "Retry"],
  "copy": ["复制", "Copy"],
  "copied": ["已复制", "Copied"],
  "copyFailed": ["复制失败", "Copy failed"],
  "sources": ["来源 ({n})", "Sources ({n})"],
  "badge.model": ["模型: {label}", "Model: {label}"],
  "badge.modelUnverified": ["模型: {label} ⚠未验证", "Model: {label} ⚠ unverified"],
  "badge.modelUnknown": ["模型: {label} · 验证状态未知", "Model: {label} · verification status unknown"],
  "badge.modelFellBack": ["模型: {label} → 实际 {used}（已回退）· 验证状态未知",
    "Model: {label} → actually {used} (fell back) · verification status unknown"],
  "cont.capped": ["⚠ 已达自动续写上限 ({n} 轮), 回答可能不完整",
    "⚠ Auto-continue limit reached ({n} rounds); the answer may be incomplete"],
  "cont.chip": ["自动续写 ×{n}", "Auto-continued ×{n}"],
  "web.searching": ["🔍 搜索 \"{q}\"", "🔍 Searching \"{q}\""],
  "web.r.ok": [" — 找到 {n} 个来源", " — {n} sources found"],
  "web.r.failed": [" — 搜索失败", " — search failed"],
  "web.r.quota_exceeded": [" — 已达搜索次数上限", " — search limit reached"],
  "web.r.disabled": [" — 服务端未启用联网", " — web search is not enabled on the server"],
  "web.r.bad_query": [" — 跳过 (模型给出的查询无效)", " — skipped (the model gave an invalid query)"],
  "web.r.unknown_tool": [" — 跳过 (模型调用了不存在的工具)", " — skipped (the model called a tool that does not exist)"],
  "web.s.none": ["ℹ 已开启联网, 但本次未实际检索到内容, 以下回答基于知识库",
    "ℹ Web reference was on, but nothing was actually retrieved this time; the answer below is based on the knowledge base"],
  "web.s.partial": ["⚠ 部分搜索失败, 联网参考可能不完整 (逐条状态见上方搜索过程)",
    "⚠ Some searches failed; the web reference may be incomplete (see the per-search status above)"],
  "web.s.failed": ["⚠ 本次未联网: 搜索请求失败, 以下回答仅基于知识库",
    "⚠ No web search this time: the search request failed; the answer below is based on the knowledge base only"],
  "web.s.quota_exceeded": ["⚠ 本次未联网: 已达搜索配额上限, 以下回答仅基于知识库",
    "⚠ No web search this time: the search quota is used up; the answer below is based on the knowledge base only"],
  "web.s.disabled": ["⚠ 本次未联网: 服务端未启用联网, 以下回答仅基于知识库",
    "⚠ No web search this time: web search is not enabled on the server; the answer below is based on the knowledge base only"],
  "web.s.other": ["⚠ 本次未联网 ({status})", "⚠ No web search this time ({status})"],
  "flag.btn": ["⚑ 标记", "⚑ Flag"],
  "flag.done": ["✓ 已记录", "✓ Recorded"],
  "flag.placeholder": ["哪里答错/答弱? 期望是什么? (可留空)", "What is wrong or weak in this answer? What did you expect? (optional)"],
  "flag.send": ["记录", "Submit"],
  "flag.cancel": ["取消", "Cancel"],
  "flag.failed": [" 记录失败", " Could not be saved"],

  // ── 关于 ──
  "about.title": ["关于本站", "About this site"],
  "about.what.h": ["这是什么", "What this is"],
  "about.what.p": ["针对 CDISC SDTM 标准的检索增强问答: 先从知识库里检索相关段落, 再由大语言模型据此作答, 并列出检索到的来源。",
    "Retrieval-augmented Q&A for the CDISC SDTM standards: relevant passages are retrieved from a knowledge base, a large language model answers from them, and the retrieved passages are listed as sources."],
  "about.what.public": ["这里是一个个人开源项目的公开演示站。", "This is the public demo of a personal open-source project."],
  "about.what.code": ["源代码 (sdtm-rag)", "Source code (sdtm-rag)"],
  "about.source.h": ["数据来源", "Where the content comes from"],
  "about.source.p": ["知识库来自 sdtm-pedia: 把 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 和受控术语整理成的 Markdown 文档。",
    "The knowledge base is sdtm-pedia: the SDTM v2.0, SDTMIG v3.4 and controlled terminology that CDISC has publicly released, restructured into Markdown."],
  "about.source.public": ["本站只收录这些公开标准的内容, 不含任何真实临床研究的数据。",
    "This site holds only content from those published standards; it contains no data from any real clinical study."],
  "about.source.study": ["本实例另外接入了内部研究资料。", "This instance is also connected to internal study material."],
  "about.source.link": ["sdtm-pedia (知识库)", "sdtm-pedia (the knowledge base)"],
  "about.official.h": ["不是官方产品", "Not an official product"],
  "about.official.p": ["本站与 CDISC 没有隶属、赞助或背书关系。SDTM、SDTMIG 和受控术语是 CDISC 的标准, 正式依据请查 CDISC 发布的原文。回答由模型生成, 可能有错或遗漏, 不能代替标准原文。",
    "This site is not affiliated with, sponsored by or endorsed by CDISC. SDTM, SDTMIG and the controlled terminology are CDISC standards; for anything official, consult the documents CDISC publishes. Answers are generated by a model, can be wrong or incomplete, and are no substitute for the standards."],
  "about.official.link": ["CDISC 官网", "CDISC website"],
  "about.quota.h": ["免费额度", "Free quota"],
  "about.quota.1": ["每个浏览器每天可以免费问 {n} 题{reset}。", "Each browser can ask {n} free questions per day{reset}."],
  "about.quota.reset": [", 每天 {time} 重置 (按你设备的时区显示, 即 UTC 0 点)", ", resetting at {time} (shown in your device's time zone; 00:00 UTC)"],
  "about.quota.2": ["同一 IP 下的访客另有一个合计上限; 全站每天还有一个总预算。任何一个用完, 免费提问都会暂停到下一次重置。",
    "Visitors behind the same IP address share a combined limit, and the whole site has a daily budget. When any of these runs out, free questions pause until the next reset."],
  "about.quota.count": ["一道题一旦开始处理就算一题: 中途出错或你点了停止也算; 在开始作答之前就被拒绝的不算。",
    "A question counts once processing starts: one that fails midway or that you stop still counts; one refused before answering starts does not."],
  "about.quota.3": ["免费提问使用的模型: {models}; 出错时可能改由备用模型作答。免费提问不联网检索。",
    "Free questions are answered by {models}; on an error, a fallback model may answer instead. Free questions do not search the web."],
  "about.quota.4": ["用完之后可以等重置, 或者在设置里填自己的 API key 继续提问。",
    "When it runs out you can wait for the reset, or add your own API key in Settings and keep asking."],
  "about.byok.h": ["用自己的 API key", "Using your own API key"],
  "about.byok.1": ["在设置里选一家服务商、填你自己的 API key 就可以用它提问。现在可选: {providers}。",
    "In Settings, pick a provider and enter your own API key to ask with it. Available now: {providers}."],
  "about.byok.2pub": ["这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。仍有频率限制; 检索等辅助调用用的是本站自己的 key, 也有每日上限。",
    "Those questions do not use the free quota; the model calls are billed to your provider account. Rate limits still apply; supporting calls such as retrieval run on this site's own key and also have a daily limit."],
  "about.byok.2priv": ["模型调用的费用记在你的服务商账户上。检索等辅助调用用的是本站自己的 key。",
    "The model calls are billed to your provider account. Supporting calls such as retrieval run on this site's own key."],
  "about.byok.k1": ["key 保存在你这台设备的浏览器里 (localStorage, 未加密), 直到你点「清除 key」或清除本站的浏览器数据。",
    "The key is stored in this device's browser (localStorage, unencrypted) until you click “Clear key” or clear this site's browser data."],
  "about.byok.k2pub": ["只有用它提问时才会发出: key 放在那次提问的请求头里, 经 Cloudflare 再到本站服务器。",
    "It is sent only when you ask with it: the key goes in that request's header, through Cloudflare and then to this site's server."],
  "about.byok.k2priv": ["只有用它提问时才会发出: key 放在那次提问的请求头里, 发到本站服务器。",
    "It is sent only when you ask with it: the key goes in that request's header to this site's server."],
  "about.byok.k3": ["服务器只在内存中使用它, 不写入磁盘, 不写入日志。", "The server uses it in memory only; it is not written to disk or to logs."],
  "about.byok.k4pub": ["它只用来向你选的那家服务商请求生成回答, 接口地址是本站预设的, 不能改。",
    "It is used only to request the answer from the provider you chose, at an endpoint address preset by this site that cannot be changed."],
  "about.byok.k4priv": ["它只用来向你选的那家服务商请求生成回答。", "It is used only to request the answer from the provider you chose."],
  "about.records.h": ["本站会记录什么、会发送给谁", "What this site records and what it sends to whom"],
  "about.records.1": ["问题的开头 (最多 100 个字符) 会写进服务器日志, 用来排查问题。",
    "The beginning of each question (up to 100 characters) is written to the server log, for troubleshooting."],
  "about.records.2": ["为了计算额度和各项每日上限, 本站按你的 IP 地址和一个匿名的浏览器标识 (cookie, 有效期一年) 计数, 用自己的 key 时也一样; 计数保留约 {days} 天。",
    "To count the quota and the daily limits, this site keeps counters by your IP address and by an anonymous browser identifier (a cookie valid for one year), also when you use your own key; the counters are kept for about {days} days."],
  "about.records.3": ["点回答下面的「⚑ 标记」时, 那一条的问题、回答、你写的备注、模型名和时间会存到服务器上 (没有设自动删除); 问题和备注的开头也会写进服务器日志。",
    "When you click “⚑ Flag” under an answer, that question, the answer, your note, the model name and the time are saved on the server (no automatic deletion is set up); the beginning of the question and of the note is also written to the server log."],
  "about.records.4": ["为了检索和作答, 你的问题会发给 embedding 服务 (OpenAI), 问题和这次对话最近的几轮会发给答题模型的服务商; 用自己的 key 时就是你选的那家。",
    "To retrieve and to answer, your question is sent to an embedding service (OpenAI), and the question with the most recent turns of the conversation is sent to the provider of the answering model; with your own key, that is the provider you chose."],
  "about.records.5": ["勾了「联网参考」时, 模型写出的搜索词会发给搜索服务 (Tavily)。",
    "With “Web reference” ticked, the search queries the model writes are sent to a search service (Tavily)."],
  "about.records.6": ["所有请求都经 Cloudflare 转发到本站; 加密在 Cloudflare 那里解开, 请求和回答的内容 (包括你的问题和自带的 key) 对它可见。",
    "All requests reach this site through Cloudflare; the encryption ends at Cloudflare, so the contents of requests and answers (including your question and your own key) are visible to it."],
  "about.records.7": ["对话记录保存在你这台设备的浏览器里, 清除本站的浏览器数据即删除。",
    "The conversation history is stored in this device's browser; clearing this site's browser data deletes it."],
  "about.feedback.h": ["反馈", "Feedback"],
  "about.feedback.p": ["某条回答有错: 点它下面的「⚑ 标记」, 写上哪里不对。其它问题和建议可以在 GitHub 上提:",
    "If an answer is wrong, click “⚑ Flag” under it and say what is wrong. Other problems and suggestions can go to GitHub:"],
  "about.feedback.rag": ["检索或回答的问题 (sdtm-rag issues)", "Retrieval or answer problems (sdtm-rag issues)"],
  "about.feedback.pedia": ["知识库内容的问题 (sdtm-pedia issues)", "Problems in the knowledge base content (sdtm-pedia issues)"],

  // ── 2026-12 换皮 (11_showcase_redesign): 来源卡片 / 公开档首屏 / 作者 ──
  "src.open": ["原文 ↗", "Original ↗"],
  "src.snippet": ["检索到的片段", "Retrieved passage"],
  "src.more": ["其余 {n} 条", "{n} more"],
  "src.kind.spec": ["变量规格", "Variable spec"],
  "src.kind.assumptions": ["假设", "Assumptions"],
  "src.kind.examples": ["示例", "Examples"],
  "src.kind.domain": ["域文件", "Domain file"],
  "src.kind.ct": ["受控术语", "Controlled terminology"],
  "src.kind.chapter": ["实施指南章节", "Implementation guide chapter"],
  "src.kind.model": ["SDTM 模型", "SDTM model"],
  "src.kind.varIndex": ["变量索引", "Variable index"],
  "src.kind.index": ["知识库索引", "Knowledge base index"],
  "site.eyebrow": ["公开演示 · 个人开源项目", "Public demo · personal open-source project"],
  "site.tagline": ["把 CDISC SDTM 标准变成有出处的回答", "CDISC SDTM standards, answered with sources"],
  "site.home": ["← 项目主页", "← Project home"],
  "site.homeLong": ["项目主页 · 知识库", "Project home · knowledge base"],
  "site.github": ["GitHub", "GitHub"],
  "site.by": ["作者", "Author"],
  "site.notes": ["免费额度、自己的 key 与收录范围", "Free quota, your own key and what is covered"],
  "site.notesQuota": ["每天免费 {n} 题", "{n} free questions a day"],
  "about.author.h": ["作者", "Author"],
  "about.author.home": ["个人主页", "Homepage"],
  "about.author.github": ["GitHub (hakupao)", "GitHub (hakupao)"],
  "about.what.home": ["项目主页 (知识库站)", "Project home (knowledge base site)"],
};

// 关于页的外链。全部取自仓库里已有的文件 (README.md / vendor/sdtm-pedia/README.md / DISCLAIMER.md), 不是新编的。
export const LINKS = {
  rag: "https://github.com/hakupao/sdtm-rag",
  pedia: "https://github.com/hakupao/sdtm-pedia",
  ragIssues: "https://github.com/hakupao/sdtm-rag/issues",
  pediaIssues: "https://github.com/hakupao/sdtm-pedia/issues",
  cdisc: "https://www.cdisc.org/",
};
// 额度计数的保留天数 = server/quota.py `_DEFAULTS["quota_retention_days"]` (测试钉住两边相等; /api/info 不带这个值)。
export const RETENTION_DAYS = 14;

let lang = "zh";

export function getLang() { return lang; }
export function keys() { return Object.keys(M); }
export function entry(key) { return M[key] || null; }

// 取文案。key 不在表里 ⇒ 原样返回 key (测试扫描保证代码里用到的 key 都在表里)。
// {name} 占位: 给了就换, 没给保持原样 (漏传参数时看得见, 不会悄悄变成 undefined)。
export function t(key, params) {
  const e = M[key];
  if (!e) return key;
  const s = e[lang === "en" ? 1 : 0];
  if (!params) return s;
  return s.replace(/\{(\w+)\}/g, (m, k) => (Object.prototype.hasOwnProperty.call(params, k) ? String(params[k]) : m));
}

// 语言规则 (2026-11-29 裁定): 用户选过 ⇒ 用选的; 否则看浏览器**首选**语言: 中文 ⇒ zh, 英文 ⇒ en;
// 其它语言 (如日文): 公开档 ⇒ en, 私有档 ⇒ zh (私有档与 3.4c 之前一致)。
// 只看首选语言, 不往后看候选列表: 日文浏览器的列表通常是 ja, en-US, en —— 往后看会把私有档的日文用户切成英文。
export function pickLang({ saved, browser, tier } = {}) {
  if (LANGS.includes(saved)) return saved;
  const b = String(browser || "").toLowerCase();
  if (!b) return "zh";                    // 拿不到浏览器语言 (node 测试 / 极旧浏览器): 不猜, 维持中文
  if (b.startsWith("zh")) return "zh";
  if (b.startsWith("en")) return "en";
  return tier === "public" ? "en" : "zh";
}

function ls(fn) { try { return fn(globalThis.localStorage); } catch (_) { return null; } }
export function savedLang() { const v = ls((s) => s.getItem(LANG_LS)); return LANGS.includes(v) ? v : null; }
// 只在真浏览器里读 navigator: node (测试) 也有全局 navigator, language 固定是 en-US, 不是任何用户的选择。
export function browserLang() {
  try { return globalThis.document?.documentElement ? String(globalThis.navigator?.language || "") : ""; }
  catch (_) { return ""; }
}

export function setLang(l) {
  lang = l === "en" ? "en" : "zh";
  try { if (globalThis.document?.documentElement) globalThis.document.documentElement.lang = lang; } catch (_) {}
  return lang;
}
// 启动时 (还不知道档位): 档位用上次记下的; 第一次来、又是「其它语言」的访客先按私有档 (中文) 画, /api/info 回来后由 noteTier 纠正。
export function initLang() {
  return setLang(pickLang({ saved: savedLang(), browser: browserLang(), tier: ls((s) => s.getItem(TIER_LS)) }));
}
// /api/info 回来后调: 记下档位, 按规则重算。返回语言有没有变 (变了调用方要重画)。
export function noteTier(tier) {
  const v = tier === "public" ? "public" : "private";
  ls((s) => s.setItem(TIER_LS, v));
  const before = lang;
  return setLang(pickLang({ saved: savedLang(), browser: browserLang(), tier: v })) !== before;
}
// 用户点了切换: 记住并切过去。
export function chooseLang(l) {
  const v = l === "en" ? "en" : "zh";
  ls((s) => s.setItem(LANG_LS, v));
  return setLang(v);
}

// index.html 里带 data-i18n* 的静态元素按当前语言填字。属性写法:
//   data-i18n="key"                 → textContent
//   data-i18n-title / -placeholder / -aria-label="key" → 对应属性
const ATTRS = [["data-i18n-title", "title"], ["data-i18n-placeholder", "placeholder"], ["data-i18n-aria-label", "aria-label"]];
export function applyStatic(root = globalThis.document) {
  if (!root || typeof root.querySelectorAll !== "function") return;
  root.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.getAttribute("data-i18n")); });
  for (const [from, to] of ATTRS) {
    root.querySelectorAll(`[${from}]`).forEach((el) => { el.setAttribute(to, t(el.getAttribute(from))); });
  }
  try { if (root === globalThis.document && "title" in root) root.title = t("app.title"); } catch (_) {}
}
