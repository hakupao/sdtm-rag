# 文案长尾改动清单 (2026-12-18)

生成: `scripts/` 下的脚本 (运行方法见 `scripts/README.md`) 对比 `git show HEAD:webchat/js/i18n.js` 与工作区的文案表 (逐格比对, 不是手抄); notices.js 的三张表见第三节。
标点规则: 中文格全角 (，；：（）「」), 日文格括号与冒号全角, 英文格半角; 「·」只作短标签之间的分隔。

## 一、私有档中文界面: 逐句「原文 → 新文」

私有档中文界面受基线保护 (`tests/fixtures/webchat_private_baseline.json`, 文件不重录)。下表 = `webchat/tests/zh_reworded_2026_12_18.json`,
浏览器测试 `_REWORDED_2026_12_18` 与 node 测试「2026-12-18 改写」共用这一份。「档位」= 这句在哪一档界面出现。

| # | key | 档位 | 原文 | 新文 |
|---|---|---|---|---|
| 1 | `settings.citations` | 两档 | 显示正文行内出处 (调试用) | 显示正文行内出处（调试用） |
| 2 | `settings.citationsHint` | 两档 | 关闭时出处只在底部「来源」里看; 生成中不可切换。 | 关闭时，出处仅在回答下方的「来源」中显示；生成过程中不可切换。 |
| 3 | `byok.heading` | 两档 | 自己的 API key (可选) | 自己的 API key（可选） |
| 4 | `byok.none` | 两档 | 不用 · 使用本站额度 | 不使用 · 使用本站额度 |
| 5 | `byok.keyPlaceholder` | 两档 | 粘贴 key | 请粘贴 key |
| 6 | `byok.hintPrivate` | 私有档 | key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。 | key 保存在您这台设备的浏览器中（未加密），点击「清除 key」即可删除。使用它提问时，key 随请求发送到本站服务器；服务器只在内存中使用，用于调用您所选的服务商，不写入磁盘、不写入日志。模型调用的费用计入您的服务商账户。 |
| 7 | `byok.more` | 两档 | key 的保存和使用 · 详细说明 | key 的保存与使用 · 详细说明 |
| 8 | `byok.statusNoKey` | 两档 | 未填 key · 仍使用本站额度 | 未填写 key · 仍使用本站额度 |
| 9 | `byok.badKey` | 两档 | key 含空格或非 ASCII 字符, 未保存 | key 含空格或非 ASCII 字符，未保存。 |
| 10 | `byok.openSettings` | 两档 | 在设置里填自己的 API key | 在设置中填写自己的 API key |
| 11 | `model.warningOwnKey` | 两档 | ⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。 | ⚠ 使用自己的 key 时可选的模型，本站未逐一抽检，请对照回答下方的「来源」核实。 |
| 12 | `model.warning` | 两档 | ⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。 | ⚠ 该模型尚未通过本站的抽检，请对照回答下方的「来源」核实。 |
| 13 | `web.title` | 两档 | 让模型自行决定是否搜索公开网络 (业界实践参考, 非标准依据) | 由模型自行决定是否搜索公开网络（用于参考业界实践，不作为标准依据） |
| 14 | `web.titleFree` | 两档 | 免费额度不联网; 在设置里填入自己的 API key 后可用 | 免费提问不联网检索；在设置中填写自己的 API key 后可用 |
| 15 | `send.title` | 两档 | 发送 (Enter) | 发送（Enter） |
| 16 | `footnote` | 两档 | Enter 发送 · Shift+Enter 换行 · 回答由模型生成, 请以 CDISC 标准原文为准。 | Enter 发送 · Shift+Enter 换行 · 回答由模型生成，请以 CDISC 标准原文为准。 |
| 17 | `ex.1` | 两档 | AE 域中 AESER 与 AESEV 的区别是什么? | AE 域中 AESER 与 AESEV 的区别是什么？ |
| 18 | `ex.2` | 两档 | SUPPQUAL 什么情况下使用? 举一个 AE 的例子 | SUPPQUAL 在什么情况下使用？请举一个 AE 的例子。 |
| 19 | `ex.3` | 两档 | --DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写? | --DTC 变量中，ISO 8601 的部分日期（仅知年月）应如何书写？ |
| 20 | `ex.4` | 私有档 | 本研究 ST01 的 VS 域有哪些测试项? | 本研究 ST01 的 VS 域包含哪些测试项？ |
| 21 | `answer.empty` | 两档 | (无内容) | （无内容） |
| 22 | `err.noConnect` | 两档 | 无法连接服务 | 无法连接到服务 |
| 23 | `err.serverDetail` | 两档 | 服务错误 {status}: {detail} | 服务错误 {status}：{detail} |
| 24 | `sources` | 两档 | 来源 ({n}) | 来源（{n}） |
| 25 | `badge.model` | 两档 | 模型: {label} | 模型：{label} |
| 26 | `badge.modelUnverified` | 两档 | 模型: {label} ⚠未验证 | 模型：{label} ⚠未验证 |
| 27 | `badge.modelUnknown` | 两档 | 模型: {label} · 验证状态未知 | 模型：{label} · 验证状态未知 |
| 28 | `badge.modelFellBack` | 两档 | 模型: {label} → 实际 {used}（已回退）· 验证状态未知 | 模型：{label} → 实际为 {used}（已回退）· 验证状态未知 |
| 29 | `cont.capped` | 两档 | ⚠ 已达自动续写上限 ({n} 轮), 回答可能不完整 | ⚠ 已达到自动续写上限（{n} 轮），回答可能不完整 |
| 30 | `web.searching` | 两档 | 🔍 搜索 "{q}" | 🔍 搜索「{q}」 |
| 31 | `web.r.bad_query` | 两档 |  — 跳过 (模型给出的查询无效) |  — 已跳过（模型给出的查询无效） |
| 32 | `web.r.unknown_tool` | 两档 |  — 跳过 (模型调用了不存在的工具) |  — 已跳过（模型调用了不存在的工具） |
| 33 | `web.s.none` | 两档 | ℹ 已开启联网, 但本次未实际检索到内容, 以下回答基于知识库 | ℹ 已开启联网，但本次未检索到内容，以下回答基于知识库 |
| 34 | `web.s.partial` | 两档 | ⚠ 部分搜索失败, 联网参考可能不完整 (逐条状态见上方搜索过程) | ⚠ 部分搜索失败，联网参考可能不完整（各条状态见上方搜索过程） |
| 35 | `web.s.failed` | 两档 | ⚠ 本次未联网: 搜索请求失败, 以下回答仅基于知识库 | ⚠ 本次未联网：搜索请求失败，以下回答仅基于知识库 |
| 36 | `web.s.quota_exceeded` | 两档 | ⚠ 本次未联网: 已达搜索配额上限, 以下回答仅基于知识库 | ⚠ 本次未联网：已达搜索配额上限，以下回答仅基于知识库 |
| 37 | `web.s.disabled` | 两档 | ⚠ 本次未联网: 服务端未启用联网, 以下回答仅基于知识库 | ⚠ 本次未联网：服务端未启用联网，以下回答仅基于知识库 |
| 38 | `web.s.other` | 两档 | ⚠ 本次未联网 ({status}) | ⚠ 本次未联网（{status}） |
| 39 | `about.what.p` | 两档 | 针对 CDISC SDTM 标准的检索增强问答: 先从知识库里检索相关段落, 再由大语言模型据此作答, 并列出检索到的来源。 | 针对 CDISC SDTM 标准的检索增强问答：先从知识库中检索相关段落，再由大语言模型据此作答，并列出检索到的来源。 |
| 40 | `about.what.code` | 两档 | 源代码 (sdtm-rag) | 源代码（sdtm-rag） |
| 41 | `about.source.p` | 两档 | 知识库来自 sdtm-pedia: 把 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 和受控术语整理成的 Markdown 文档。 | 知识库来自 sdtm-pedia：由 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 与受控术语整理而成的 Markdown 文档。 |
| 42 | `about.source.link` | 两档 | sdtm-pedia (知识库) | sdtm-pedia（知识库） |
| 43 | `about.official.p` | 两档 | 本站与 CDISC 没有隶属、赞助或背书关系。SDTM、SDTMIG 和受控术语是 CDISC 的标准, 正式依据请查 CDISC 发布的原文。回答由模型生成, 可能有错或遗漏, 不能代替标准原文。 | 本站与 CDISC 没有隶属、赞助或背书关系。SDTM、SDTMIG 和受控术语是 CDISC 的标准，正式依据请查阅 CDISC 发布的原文。回答由模型生成，可能存在错误或遗漏，不能代替标准原文。 |
| 44 | `about.byok.1` | 两档 | 在设置里选一家服务商、填你自己的 API key 就可以用它提问。现在可选: {providers}。 | 在设置中选择服务商并填写您自己的 API key，即可使用该 key 提问。当前可选：{providers}。 |
| 45 | `about.byok.2priv` | 私有档 | 模型调用的费用记在你的服务商账户上。检索等辅助调用用的是本站自己的 key。 | 模型调用的费用计入您的服务商账户。检索等辅助调用使用本站自己的 key。 |
| 46 | `about.byok.k1` | 两档 | key 保存在你这台设备的浏览器里 (localStorage, 未加密), 直到你点「清除 key」或清除本站的浏览器数据。 | key 保存在您这台设备的浏览器中（localStorage，未加密），直到您点击「清除 key」或清除本站的浏览器数据。 |
| 47 | `about.byok.k2priv` | 私有档 | 只有用它提问时才会发出: key 放在那次提问的请求头里, 发到本站服务器。 | 仅在使用它提问时才会发送：key 放在该次提问的请求头中，发送到本站服务器。 |
| 48 | `about.byok.k3` | 两档 | 服务器只在内存中使用它, 不写入磁盘, 不写入日志。 | 服务器只在内存中使用它，不写入磁盘，不写入日志。 |
| 49 | `about.byok.k4priv` | 私有档 | 它只用来向你选的那家服务商请求生成回答。 | 它仅用于向您所选的服务商请求生成回答。 |
| 50 | `about.feedback.p` | 两档 | 某条回答有错：点它下面的「⚑ 标记」，写上哪里不对。其他问题与建议请在 GitHub 提交： | 如某条回答有误，请点击其下方的「⚑ 标记」，并写明错误之处。其他问题与建议请在 GitHub 提交： |
| 51 | `about.feedback.rag` | 两档 | 检索或回答的问题 (sdtm-rag issues) | 检索或回答的问题（sdtm-rag issues） |
| 52 | `about.feedback.pedia` | 两档 | 知识库内容的问题 (sdtm-pedia issues) | 知识库内容的问题（sdtm-pedia issues） |
| 53 | `site.homeLong` | 两档 | 知识库站 (sdtm-pedia) | 知识库站（sdtm-pedia） |
| 54 | `scope.title` | 私有档 | 検索範囲 (未選択 = 自動判定) | 检索范围（均不勾选时自动判定） |
| 55 | `scope.cdisc` | 私有档 | CDISC 標準 | CDISC 标准 |
| 56 | `scope.study` | 私有档 | 本研究 (ST01) | 本研究（ST01） |
| 57 | `dossier.modeTitle` | 私有档 | 研读模式: 域级映射题整段喂入 PRT 章节 + EDC 全项目一览。Claude Opus 5 下映射题自动挂载; 其他模型命中时徽章提示, 需要时选「研读:开」 | 研读模式：域级映射类问题将整段载入 PRT 章节与 EDC 全项目一览。使用 Claude Opus 5 时，映射类问题自动载入；使用其他模型时，命中后由徽标提示，如需载入请选择「研读：开」。 |
| 58 | `dossier.auto` | 私有档 | 研读 · 自动 | 研读：自动 |
| 59 | `dossier.on` | 私有档 | 研读 · 开 | 研读：开 |
| 60 | `dossier.off` | 私有档 | 研读 · 关 | 研读：关 |
| 61 | `dossier.paused` | 私有档 | 📖 研读包 · 当前模型未启用自动挂载（本题命中；需要时选「研读:开」） | 📖 研读包 · 当前模型未启用自动载入（本题命中；如需载入，请选择「研读：开」） |
| 62 | `dossier.attachedTitle` | 私有档 | 本题跳过了 study 侧检索, 整段喂入 PRT 章节 + EDC 全项目一览 | 本题跳过了 study 侧检索，整段载入 PRT 章节与 EDC 全项目一览 |
| 63 | `corpus.cdisc` | 私有档 | 標準 | 标准 |
| 64 | `corpus.both` | 私有档 | 両方 | 两者 |
| 65 | `corpus.chip` | 私有档 | 判定: {label} | 判定：{label} |
| 66 | `grounding.title` | 私有档 | 研读包答案的确定性核验: 引用的 EDC OID 是否都在一览中、答题语言是否与问句一致 | 研读包答案的确定性核验：引用的 EDC OID 是否均在一览中、回答语言是否与提问语言一致 |
| 67 | `grounding.langUnknown` | 私有档 | （语言未判） | （语言未判定） |
| 68 | `grounding.passedAfterRegen` | 私有档 | ✓ 重答后通过确定性核验 (首次未过: {reasons}){lang} | ✓ 重答后通过确定性核验（首次未通过：{reasons}）{lang} |
| 69 | `grounding.passed` | 私有档 | ✓ 确定性核验通过{lang} | ✓ 通过确定性核验{lang} |
| 70 | `grounding.failed` | 私有档 | ⚠ 未过确定性核验{note}: {reasons}{lang} | ⚠ 未通过确定性核验{note}：{reasons}{lang} |
| 71 | `grounding.noteRegenerated` | 私有档 |  (已重答 1 次) | （已重答 1 次） |
| 72 | `grounding.noteInterrupted` | 私有档 |  (重答中断) | （重答中断） |
| 73 | `grounding.noteBudget` | 私有档 |  (时间不足, 未重答) | （时间不足，未重答） |
| 74 | `grounding.noteRegenFailed` | 私有档 |  (重答失败: {error}) | （重答失败：{error}） |
| 75 | `grounding.reasonSep` | 私有档 | ;  | ； |
| 76 | `grounding.divider` | 私有档 | ⟳ 首次答案未过确定性核验: {reasons} · 以下为重答 | ⟳ 首次答案未通过确定性核验：{reasons} · 以下为重答 |
| 77 | `grounding.firstAnswer` | 私有档 | 首次答案 (未过确定性核验, 已折叠; 不进入后续对话上下文) | 首次答案（未通过确定性核验，已折叠；不纳入后续对话上下文） |
| 78 | `pdf.leadNone` | 私有档 | 画面页: 未附图 (渲染失败) | 画面页：未附图（渲染失败） |
| 79 | `pdf.hint` | 私有档 | 答案里「画面目視判読 p.NN」的出处就是以下页。 | 答案中「画面目視判読 p.NN」的出处即为以下页面。 |
| 80 | `pdf.hintNone` | 私有档 | 触发规则命中, 但没有一页渲染成功, 本次答案不含画面判读依据。 | 触发规则已命中，但没有任何页面渲染成功，本次回答不含画面判读依据。 |
| 81 | `pdf.rule.R1` | 私有档 | R1: 命中卡片含 ≥2 个非显示活动 × 提问带时点/差异类词 (visit / 時点 / 違い …) | R1：命中卡片含 ≥2 个非显示活动，且提问含时点 / 差异类词（visit / 時点 / 違い …） |
| 82 | `pdf.rule.R2` | 私有档 | R2: 命中卡片含条件式来自别处的项目 × 提问带条件/显示类词 (条件 / いつ / 表示 …) | R2：命中卡片含条件来自其他位置的项目，且提问含条件 / 显示类词（条件 / いつ / 表示 …） |
| 83 | `pdf.rule.R3` | 私有档 | R3: 提问带画面/布局类词 (画面 / レイアウト / 並び …) × 命中卡片过关联性下限 | R3：提问含画面 / 布局类词（画面 / レイアウト / 並び …），且命中卡片达到关联性下限 |

私有档可见的中文改动共 83 句 (另有公开档专用的中文改动见第二节)。

## 二、三语对照 (文案表全部改动 / 新增)

| key | 档位 | 格 | 原文 | 新文 |
|---|---|---|---|---|
| `settings.citations` | 两档 | zh | 显示正文行内出处 (调试用) | 显示正文行内出处（调试用） |
| `settings.citations` | 两档 | ja | 回答本文に出典タグを表示 (デバッグ用) | 回答本文に出典タグを表示（デバッグ用） |
| `settings.citationsHint` | 两档 | zh | 关闭时出处只在底部「来源」里看; 生成中不可切换。 | 关闭时，出处仅在回答下方的「来源」中显示；生成过程中不可切换。 |
| `byok.heading` | 两档 | zh | 自己的 API key (可选) | 自己的 API key（可选） |
| `byok.heading` | 两档 | ja | 自分の API キー (任意) | 自分の API キー（任意） |
| `byok.none` | 两档 | zh | 不用 · 使用本站额度 | 不使用 · 使用本站额度 |
| `byok.keyPlaceholder` | 两档 | zh | 粘贴 key | 请粘贴 key |
| `byok.hintPublic` | 公开档 | zh | key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求经 Cloudflare 发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。用自己的 key 提问不占免费额度, 模型调用的费用记在你的服务商账户上。 | key 保存在您这台设备的浏览器中（未加密），点击「清除 key」即可删除。使用它提问时，key 随请求经 Cloudflare 发送到本站服务器；服务器只在内存中使用，用于调用您所选的服务商，不写入磁盘、不写入日志。使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。 |
| `byok.hintPublic` | 公开档 | ja | キーはこの端末のブラウザに保存されます (暗号化なし)。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に Cloudflare を経由して本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。自分のキーでの質問は無料枠を使いません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 | キーはこの端末のブラウザに保存されます（暗号化なし）。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に Cloudflare を経由して本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。自分のキーでの質問は無料枠を使いません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 |
| `byok.hintPrivate` | 私有档 | zh | key 保存在你这台设备的浏览器里 (未加密), 点「清除 key」即删除。用它提问时, key 随请求发到本站服务器; 服务器只在内存中使用, 用来调用你所选的服务商, 不写入磁盘、不写入日志。模型调用的费用记在你的服务商账户上。 | key 保存在您这台设备的浏览器中（未加密），点击「清除 key」即可删除。使用它提问时，key 随请求发送到本站服务器；服务器只在内存中使用，用于调用您所选的服务商，不写入磁盘、不写入日志。模型调用的费用计入您的服务商账户。 |
| `byok.hintPrivate` | 私有档 | ja | キーはこの端末のブラウザに保存されます (暗号化なし)。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 | キーはこの端末のブラウザに保存されます（暗号化なし）。「キーを削除」で消えます。そのキーで質問すると、キーはリクエストと一緒に本サイトのサーバーへ送られます。サーバーはキーをメモリ上でのみ扱い、選んだプロバイダの呼び出しに使います。ディスクにもログにも書き込みません。モデル呼び出しの料金はあなたのプロバイダのアカウントに請求されます。 |
| `byok.more` | 两档 | zh | key 的保存和使用 · 详细说明 | key 的保存与使用 · 详细说明 |
| `byok.statusNoKey` | 两档 | zh | 未填 key · 仍使用本站额度 | 未填写 key · 仍使用本站额度 |
| `byok.badKey` | 两档 | zh | key 含空格或非 ASCII 字符, 未保存 | key 含空格或非 ASCII 字符，未保存。 |
| `byok.badKey` | 两档 | en | The key contains spaces or non-ASCII characters; it was not saved | The key contains spaces or non-ASCII characters and was not saved. |
| `byok.openSettings` | 两档 | zh | 在设置里填自己的 API key | 在设置中填写自己的 API key |
| `model.warningOwnKey` | 两档 | zh | ⚠ 用自己的 key 时可选的模型, 本站没有逐个抽检过, 请对照回答下面的「来源」核实。 | ⚠ 使用自己的 key 时可选的模型，本站未逐一抽检，请对照回答下方的「来源」核实。 |
| `model.warning` | 两档 | zh | ⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。 | ⚠ 该模型尚未通过本站的抽检，请对照回答下方的「来源」核实。 |
| `web.title` | 两档 | zh | 让模型自行决定是否搜索公开网络 (业界实践参考, 非标准依据) | 由模型自行决定是否搜索公开网络（用于参考业界实践，不作为标准依据） |
| `web.title` | 两档 | en | Let the model decide whether to search the public web (industry practice for reference, not a standards source) | Let the model decide whether to search the public web (for reference on industry practice, not as a standards source) |
| `web.title` | 两档 | ja | 公開 Web を検索するかどうかをモデルに任せます (業界の実務の参考で、標準の根拠ではありません) | 公開 Web を検索するかどうかをモデルに任せます（業界の実務の参考であり、標準の根拠ではありません） |
| `web.titleFree` | 两档 | zh | 免费额度不联网; 在设置里填入自己的 API key 后可用 | 免费提问不联网检索；在设置中填写自己的 API key 后可用 |
| `send.title` | 两档 | zh | 发送 (Enter) | 发送（Enter） |
| `send.title` | 两档 | ja | 送信 (Enter) | 送信（Enter） |
| `footnote` | 两档 | zh | Enter 发送 · Shift+Enter 换行 · 回答由模型生成, 请以 CDISC 标准原文为准。 | Enter 发送 · Shift+Enter 换行 · 回答由模型生成，请以 CDISC 标准原文为准。 |
| `ex.1` | 两档 | zh | AE 域中 AESER 与 AESEV 的区别是什么? | AE 域中 AESER 与 AESEV 的区别是什么？ |
| `ex.1` | 两档 | ja | AE ドメインの AESER と AESEV の違いは? | AE ドメインの AESER と AESEV の違いは何ですか？ |
| `ex.2` | 两档 | zh | SUPPQUAL 什么情况下使用? 举一个 AE 的例子 | SUPPQUAL 在什么情况下使用？请举一个 AE 的例子。 |
| `ex.2` | 两档 | ja | SUPPQUAL はどんなときに使いますか? AE の例を挙げてください | SUPPQUAL はどのような場合に使いますか？AE の例を挙げてください。 |
| `ex.3` | 两档 | zh | --DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写? | --DTC 变量中，ISO 8601 的部分日期（仅知年月）应如何书写？ |
| `ex.3` | 两档 | ja | --DTC 変数で ISO 8601 の部分日付 (年月のみ判明) はどう書きますか? | --DTC 変数で、ISO 8601 の部分日付（年月のみ判明）はどのように書きますか？ |
| `ex.4` | 私有档 | zh | 本研究 ST01 的 VS 域有哪些测试项? | 本研究 ST01 的 VS 域包含哪些测试项？ |
| `ex.4` | 私有档 | ja | 本試験 ST01 の VS ドメインにはどの検査項目がありますか? | 本試験 ST01 の VS ドメインにはどの検査項目がありますか？ |
| `notes.ask.p` | 公开档 | zh | CDISC SDTM 标准里的内容: 域和变量的定义、受控术语、实施指南的规则和举例。 | CDISC SDTM 标准中的内容：域与变量的定义、受控术语，以及实施指南中的规则与示例。 |
| `notes.ask.p` | 公开档 | ja | CDISC SDTM 標準に書かれていること: ドメインと変数の定義、統制用語、実装ガイドのルールと例。 | CDISC SDTM 標準に書かれている内容：ドメインと変数の定義、統制用語、実装ガイドのルールと例。 |
| `notes.scope.p` | 公开档 | zh | 只收录 CDISC 公开发布的标准内容, 不含任何真实临床研究的数据。回答由模型生成, 可能有错, 请以标准原文为准。 | 仅收录 CDISC 公开发布的标准内容，不含任何真实临床研究的数据。回答由模型生成，可能存在错误，请以标准原文为准。 |
| `notes.quota.p` | 公开档 | zh | 每个浏览器每日可免费提问 {n} 次{reset}。同一 IP 另有合计上限，全站每天还有总预算；任一用完，免费提问会暂停到重置。 | 每个浏览器每日可免费提问 {n} 次{reset}。同一 IP 另有合计上限，全站每日另有总预算；任一额度用完后，免费提问将暂停至重置。 |
| `notes.quota.reset` | 公开档 | ja |  (毎日 {time} にリセット) | （毎日 {time} にリセット） |
| `notes.byok.p` | 公开档 | zh | 额度用完或想换个模型时, 可以在设置里选一家服务商、填自己的 API key。这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。 | 额度用完或希望换用其他模型时，可在设置中选择服务商并填写自己的 API key。使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。 |
| `notes.more` | 公开档 | zh | 关于本站 · 本站会记录什么 · key 怎么保存 | 关于本站 · 本站记录的内容 · key 的保存方式 |
| `quota.rules` | 公开档 | zh | 额度规则 | 额度规则：每日 UTC 0 点重置，徽标显示的是您设备所在时区的时刻（点击查看详情） |
| `quota.rules` | 公开档 | en | Quota rules | Quota rules: resets daily at 00:00 UTC; the badge shows the time in your device's time zone (click for details) |
| `quota.rules` | 公开档 | ja | 無料枠のルール | 無料枠のルール：毎日 UTC 0 時にリセット。バッジの時刻は端末のタイムゾーンで表示（クリックで詳細） |
| `answer.empty` | 两档 | zh | (无内容) | （无内容） |
| `answer.empty` | 两档 | ja | (内容なし) | （内容なし） |
| `err.interruptedKept` | 两档 | ja | 接続が切れました (生成済みの内容は残しています) | 接続が切れました（生成済みの内容は残しています） |
| `err.noConnect` | 两档 | zh | 无法连接服务 | 无法连接到服务 |
| `err.serverDetail` | 两档 | zh | 服务错误 {status}: {detail} | 服务错误 {status}：{detail} |
| `err.serverDetail` | 两档 | ja | サーバーエラー {status}: {detail} | サーバーエラー {status}：{detail} |
| `sources` | 两档 | zh | 来源 ({n}) | 来源（{n}） |
| `sources` | 两档 | ja | 出典 ({n}) | 出典（{n}） |
| `badge.model` | 两档 | zh | 模型: {label} | 模型：{label} |
| `badge.model` | 两档 | ja | モデル: {label} | モデル：{label} |
| `badge.modelUnverified` | 两档 | zh | 模型: {label} ⚠未验证 | 模型：{label} ⚠未验证 |
| `badge.modelUnverified` | 两档 | ja | モデル: {label} ⚠未検証 | モデル：{label} ⚠未検証 |
| `badge.modelUnknown` | 两档 | zh | 模型: {label} · 验证状态未知 | 模型：{label} · 验证状态未知 |
| `badge.modelUnknown` | 两档 | ja | モデル: {label} · 検証状態は不明 | モデル：{label} · 検証状態は不明 |
| `badge.modelFellBack` | 两档 | zh | 模型: {label} → 实际 {used}（已回退）· 验证状态未知 | 模型：{label} → 实际为 {used}（已回退）· 验证状态未知 |
| `badge.modelFellBack` | 两档 | ja | モデル: {label} → 実際は {used} (代替) · 検証状態は不明 | モデル：{label} → 実際は {used}（代替）· 検証状態は不明 |
| `cont.capped` | 两档 | zh | ⚠ 已达自动续写上限 ({n} 轮), 回答可能不完整 | ⚠ 已达到自动续写上限（{n} 轮），回答可能不完整 |
| `cont.capped` | 两档 | ja | ⚠ 自動続行の上限 ({n} 回) に達しました。回答が途中までの可能性があります | ⚠ 自動続行の上限（{n} 回）に達しました。回答が途中までの可能性があります |
| `web.searching` | 两档 | zh | 🔍 搜索 "{q}" | 🔍 搜索「{q}」 |
| `web.r.bad_query` | 两档 | zh |  — 跳过 (模型给出的查询无效) |  — 已跳过（模型给出的查询无效） |
| `web.r.bad_query` | 两档 | ja |  — スキップ (モデルの検索語が無効) |  — スキップ（モデルの検索語が無効） |
| `web.r.unknown_tool` | 两档 | zh |  — 跳过 (模型调用了不存在的工具) |  — 已跳过（模型调用了不存在的工具） |
| `web.r.unknown_tool` | 两档 | ja |  — スキップ (モデルが存在しないツールを呼び出した) |  — スキップ（モデルが存在しないツールを呼び出した） |
| `web.s.none` | 两档 | zh | ℹ 已开启联网, 但本次未实际检索到内容, 以下回答基于知识库 | ℹ 已开启联网，但本次未检索到内容，以下回答基于知识库 |
| `web.s.partial` | 两档 | zh | ⚠ 部分搜索失败, 联网参考可能不完整 (逐条状态见上方搜索过程) | ⚠ 部分搜索失败，联网参考可能不完整（各条状态见上方搜索过程） |
| `web.s.partial` | 两档 | ja | ⚠ 一部の検索に失敗したため、Web 参照に欠けがある可能性があります (個別の状態は上の検索経過を参照) | ⚠ 一部の検索に失敗したため、Web 参照に欠けがある可能性があります（個別の状態は上の検索経過を参照） |
| `web.s.failed` | 两档 | zh | ⚠ 本次未联网: 搜索请求失败, 以下回答仅基于知识库 | ⚠ 本次未联网：搜索请求失败，以下回答仅基于知识库 |
| `web.s.failed` | 两档 | ja | ⚠ 今回は Web を検索していません: 検索リクエストに失敗しました。以下の回答はナレッジベースのみに基づきます | ⚠ 今回は Web を検索していません：検索リクエストに失敗しました。以下の回答はナレッジベースのみに基づきます |
| `web.s.quota_exceeded` | 两档 | zh | ⚠ 本次未联网: 已达搜索配额上限, 以下回答仅基于知识库 | ⚠ 本次未联网：已达搜索配额上限，以下回答仅基于知识库 |
| `web.s.quota_exceeded` | 两档 | ja | ⚠ 今回は Web を検索していません: 検索の上限に達しました。以下の回答はナレッジベースのみに基づきます | ⚠ 今回は Web を検索していません：検索の上限に達しました。以下の回答はナレッジベースのみに基づきます |
| `web.s.disabled` | 两档 | zh | ⚠ 本次未联网: 服务端未启用联网, 以下回答仅基于知识库 | ⚠ 本次未联网：服务端未启用联网，以下回答仅基于知识库 |
| `web.s.disabled` | 两档 | ja | ⚠ 今回は Web を検索していません: サーバーで Web 検索が有効になっていません。以下の回答はナレッジベースのみに基づきます | ⚠ 今回は Web を検索していません：サーバーで Web 検索が有効になっていません。以下の回答はナレッジベースのみに基づきます |
| `web.s.other` | 两档 | zh | ⚠ 本次未联网 ({status}) | ⚠ 本次未联网（{status}） |
| `web.s.other` | 两档 | ja | ⚠ 今回は Web を検索していません ({status}) | ⚠ 今回は Web を検索していません（{status}） |
| `flag.placeholder` | 两档 | en | What is wrong or weak in this answer? What did you expect? (optional) | Describe any errors or gaps in this answer and what you expected (optional) |
| `about.what.p` | 两档 | zh | 针对 CDISC SDTM 标准的检索增强问答: 先从知识库里检索相关段落, 再由大语言模型据此作答, 并列出检索到的来源。 | 针对 CDISC SDTM 标准的检索增强问答：先从知识库中检索相关段落，再由大语言模型据此作答，并列出检索到的来源。 |
| `about.what.code` | 两档 | zh | 源代码 (sdtm-rag) | 源代码（sdtm-rag） |
| `about.what.code` | 两档 | ja | ソースコード (sdtm-rag) | ソースコード（sdtm-rag） |
| `about.source.p` | 两档 | zh | 知识库来自 sdtm-pedia: 把 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 和受控术语整理成的 Markdown 文档。 | 知识库来自 sdtm-pedia：由 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 与受控术语整理而成的 Markdown 文档。 |
| `about.source.public` | 公开档 | zh | 本站只收录这些公开标准的内容, 不含任何真实临床研究的数据。 | 本站仅收录上述公开标准的内容，不含任何真实临床研究的数据。 |
| `about.source.link` | 两档 | zh | sdtm-pedia (知识库) | sdtm-pedia（知识库） |
| `about.source.link` | 两档 | ja | sdtm-pedia (ナレッジベース) | sdtm-pedia（ナレッジベース） |
| `about.official.p` | 两档 | zh | 本站与 CDISC 没有隶属、赞助或背书关系。SDTM、SDTMIG 和受控术语是 CDISC 的标准, 正式依据请查 CDISC 发布的原文。回答由模型生成, 可能有错或遗漏, 不能代替标准原文。 | 本站与 CDISC 没有隶属、赞助或背书关系。SDTM、SDTMIG 和受控术语是 CDISC 的标准，正式依据请查阅 CDISC 发布的原文。回答由模型生成，可能存在错误或遗漏，不能代替标准原文。 |
| `about.quota.reset` | 公开档 | zh | ，每天 {time} 重置（按你设备的时区显示，即 UTC 0 点） | ，每天 {time} 重置（按您设备的时区显示，即 UTC 0 点） |
| `about.quota.reset` | 公开档 | ja |  (毎日 {time} にリセット。端末のタイムゾーンで表示しており、UTC 0 時に相当します) | （毎日 {time} にリセット。端末のタイムゾーンで表示しており、UTC 0 時に相当します） |
| `about.quota.2` | 公开档 | zh | 同一 IP 下的访客另有一个合计上限; 全站每天还有一个总预算。任何一个用完, 免费提问都会暂停到下一次重置。 | 同一 IP 下的访客另有合计上限；全站每日另有总预算。任一额度用完后，免费提问将暂停至下一次重置。 |
| `about.quota.count` | 公开档 | zh | 一道题一旦开始处理就算一题: 中途出错或你点了停止也算; 在开始作答之前就被拒绝的不算。 | 每道问题自开始处理起即计为一次：中途出错或被您停止的也计入；在开始作答前即被拒绝的不计入。 |
| `about.quota.3` | 公开档 | zh | 免费提问使用的模型: {models}; 出错时可能改由备用模型作答。免费提问不联网检索。 | 免费提问使用的模型：{models}；出错时可能改由备用模型作答。免费提问不联网检索。 |
| `about.quota.4` | 公开档 | zh | 用完之后可以等重置, 或者在设置里填自己的 API key 继续提问。 | 额度用完后，可以等待重置，或在设置中填写自己的 API key 继续提问。 |
| `about.quota.4` | 公开档 | en | When it runs out you can wait for the reset, or add your own API key in Settings and keep asking. | When the quota runs out, you can wait for the reset or add your own API key in Settings to continue asking. |
| `about.byok.1` | 两档 | zh | 在设置里选一家服务商、填你自己的 API key 就可以用它提问。现在可选: {providers}。 | 在设置中选择服务商并填写您自己的 API key，即可使用该 key 提问。当前可选：{providers}。 |
| `about.byok.1` | 两档 | ja | 設定でプロバイダを選び、自分の API キーを入力すると、そのキーで質問できます。現在選べるプロバイダ: {providers}。 | 設定でプロバイダを選び、自分の API キーを入力すると、そのキーで質問できます。現在選べるプロバイダ：{providers}。 |
| `about.byok.2pub` | 公开档 | zh | 这样提问不占免费额度, 模型调用的费用记在你的服务商账户上。仍有频率限制; 检索等辅助调用用的是本站自己的 key, 也有每日上限。 | 使用自己的 key 提问不占用免费额度，模型调用的费用计入您的服务商账户。仍有频率限制；检索等辅助调用使用本站自己的 key，同样有每日上限。 |
| `about.byok.2priv` | 私有档 | zh | 模型调用的费用记在你的服务商账户上。检索等辅助调用用的是本站自己的 key。 | 模型调用的费用计入您的服务商账户。检索等辅助调用使用本站自己的 key。 |
| `about.byok.k1` | 两档 | zh | key 保存在你这台设备的浏览器里 (localStorage, 未加密), 直到你点「清除 key」或清除本站的浏览器数据。 | key 保存在您这台设备的浏览器中（localStorage，未加密），直到您点击「清除 key」或清除本站的浏览器数据。 |
| `about.byok.k1` | 两档 | ja | キーはこの端末のブラウザ (localStorage、暗号化なし) に保存され、「キーを削除」を押すか本サイトのブラウザデータを消すまで残ります。 | キーはこの端末のブラウザ（localStorage、暗号化なし）に保存され、「キーを削除」を押すか本サイトのブラウザデータを消すまで残ります。 |
| `about.byok.k2pub` | 公开档 | zh | 只有用它提问时才会发出: key 放在那次提问的请求头里, 经 Cloudflare 再到本站服务器。 | 仅在使用它提问时才会发送：key 放在该次提问的请求头中，经 Cloudflare 再到达本站服务器。 |
| `about.byok.k2priv` | 私有档 | zh | 只有用它提问时才会发出: key 放在那次提问的请求头里, 发到本站服务器。 | 仅在使用它提问时才会发送：key 放在该次提问的请求头中，发送到本站服务器。 |
| `about.byok.k3` | 两档 | zh | 服务器只在内存中使用它, 不写入磁盘, 不写入日志。 | 服务器只在内存中使用它，不写入磁盘，不写入日志。 |
| `about.byok.k4pub` | 公开档 | zh | 它只用来向你选的那家服务商请求生成回答, 接口地址是本站预设的, 不能改。 | 它仅用于向您所选的服务商请求生成回答，接口地址由本站预设，不可更改。 |
| `about.byok.k4priv` | 私有档 | zh | 它只用来向你选的那家服务商请求生成回答。 | 它仅用于向您所选的服务商请求生成回答。 |
| `about.records.h` | 公开档 | zh | 本站会记录什么、会发送给谁 | 本站记录的内容与发送对象 |
| `about.records.1` | 公开档 | zh | 问题的开头 (最多 100 个字符) 会写进服务器日志, 用来排查问题。 | 问题的开头（最多 100 个字符）会写入服务器日志，用于排查问题。 |
| `about.records.1` | 公开档 | ja | 質問の冒頭 (最大 100 文字) を、障害調査のためにサーバーのログに書き込みます。 | 質問の冒頭（最大 100 文字）を、障害調査のためにサーバーのログに書き込みます。 |
| `about.records.2` | 公开档 | zh | 为了计算额度和各项每日上限, 本站按你的 IP 地址和一个匿名的浏览器标识 (cookie, 有效期一年) 计数, 用自己的 key 时也一样; 计数保留约 {days} 天。 | 为了计算额度和各项每日上限，本站按您的 IP 地址和一个匿名的浏览器标识（cookie，有效期一年）计数，使用自己的 key 时也一样；计数保留约 {days} 天。 |
| `about.records.2` | 公开档 | ja | 無料枠と 1 日の上限を数えるため、本サイトはあなたの IP アドレスと匿名のブラウザ識別子 (cookie、有効期間 1 年) ごとにカウンターを持ちます。自分のキーを使うときも同じです。カウンターは約 {days} 日間保持します。 | 無料枠と 1 日の上限を数えるため、本サイトはあなたの IP アドレスと匿名のブラウザ識別子（cookie、有効期間 1 年）ごとにカウンターを持ちます。自分のキーを使うときも同じです。カウンターは約 {days} 日間保持します。 |
| `about.records.3` | 公开档 | zh | 点回答下面的「⚑ 标记」时, 那一条的问题、回答、你写的备注、模型名和时间会存到服务器上 (没有设自动删除); 问题和备注的开头也会写进服务器日志。 | 点击回答下方的「⚑ 标记」时，该条的问题、回答、您填写的备注、模型名和时间会保存到服务器上（未设置自动删除）；问题和备注的开头也会写入服务器日志。 |
| `about.records.3` | 公开档 | ja | 回答の下の「⚑ 報告」を押すと、その質問、回答、あなたのメモ、モデル名、時刻がサーバーに保存されます (自動削除は設定していません)。質問とメモの冒頭はサーバーのログにも書き込まれます。 | 回答の下の「⚑ 報告」を押すと、その質問、回答、あなたのメモ、モデル名、時刻がサーバーに保存されます（自動削除は設定していません）。質問とメモの冒頭はサーバーのログにも書き込まれます。 |
| `about.records.4` | 公开档 | zh | 为了检索和作答, 你的问题会发给 embedding 服务 (OpenAI), 问题和这次对话最近的几轮会发给答题模型的服务商; 用自己的 key 时就是你选的那家。 | 为了检索和作答，您的问题会发送给 embedding 服务（OpenAI），问题和本次对话最近的几轮会发送给答题模型的服务商；使用自己的 key 时即为您所选的服务商。 |
| `about.records.4` | 公开档 | ja | 検索と回答のため、質問は埋め込み (embedding) サービス (OpenAI) に送られ、質問と会話の直近のやり取りは回答モデルのプロバイダに送られます。自分のキーを使うときは、選んだプロバイダです。 | 検索と回答のため、質問は埋め込み（embedding）サービス（OpenAI）に送られ、質問と会話の直近のやり取りは回答モデルのプロバイダに送られます。自分のキーを使うときは、選んだプロバイダです。 |
| `about.records.5` | 公开档 | zh | 勾了「联网参考」时, 模型写出的搜索词会发给搜索服务 (Tavily)。 | 勾选「联网参考」时，模型生成的搜索词会发送给搜索服务（Tavily）。 |
| `about.records.5` | 公开档 | ja | 「Web 参照」をオンにすると、モデルが作った検索語が検索サービス (Tavily) に送られます。 | 「Web 参照」をオンにすると、モデルが作った検索語が検索サービス（Tavily）に送られます。 |
| `about.records.6` | 公开档 | zh | 所有请求都经 Cloudflare 转发到本站; 加密在 Cloudflare 那里解开, 请求和回答的内容 (包括你的问题和自带的 key) 对它可见。 | 所有请求都经 Cloudflare 转发到本站；加密在 Cloudflare 处解除，请求和回答的内容（包括您的问题和自带的 key）对它可见。 |
| `about.records.6` | 公开档 | ja | すべてのリクエストは Cloudflare を経由して本サイトに届きます。暗号化は Cloudflare で解かれるため、リクエストと回答の内容 (質問や自分のキーを含む) は Cloudflare から見える状態です。 | すべてのリクエストは Cloudflare を経由して本サイトに届きます。暗号化は Cloudflare で解かれるため、リクエストと回答の内容（質問や自分のキーを含む）は Cloudflare から見える状態です。 |
| `about.records.7` | 公开档 | zh | 对话记录保存在你这台设备的浏览器里, 清除本站的浏览器数据即删除。 | 对话记录保存在您这台设备的浏览器中，清除本站的浏览器数据即可删除。 |
| `about.feedback.p` | 两档 | zh | 某条回答有错：点它下面的「⚑ 标记」，写上哪里不对。其他问题与建议请在 GitHub 提交： | 如某条回答有误，请点击其下方的「⚑ 标记」，并写明错误之处。其他问题与建议请在 GitHub 提交： |
| `about.feedback.p` | 两档 | en | If an answer is wrong, click “⚑ Flag” under it and say what is wrong. Other problems and suggestions can go to GitHub: | If an answer is wrong, click “⚑ Flag” under it and describe the error. Please report other problems and suggestions on GitHub: |
| `about.feedback.p` | 两档 | ja | 回答に誤りがあれば、その下の「⚑ 報告」を押して、どこが違うかを書いてください。その他の問題やご提案は GitHub でお知らせください: | 回答に誤りがある場合は、その下の「⚑ 報告」を押して、誤りの内容を記入してください。その他の問題やご提案は GitHub でお知らせください： |
| `about.feedback.rag` | 两档 | zh | 检索或回答的问题 (sdtm-rag issues) | 检索或回答的问题（sdtm-rag issues） |
| `about.feedback.rag` | 两档 | ja | 検索や回答の問題 (sdtm-rag issues) | 検索や回答の問題（sdtm-rag issues） |
| `about.feedback.pedia` | 两档 | zh | 知识库内容的问题 (sdtm-pedia issues) | 知识库内容的问题（sdtm-pedia issues） |
| `about.feedback.pedia` | 两档 | ja | ナレッジベースの内容の問題 (sdtm-pedia issues) | ナレッジベースの内容の問題（sdtm-pedia issues） |
| `site.homeLong` | 两档 | zh | 知识库站 (sdtm-pedia) | 知识库站（sdtm-pedia） |
| `site.homeLong` | 两档 | ja | ナレッジベースサイト (sdtm-pedia) | ナレッジベースサイト（sdtm-pedia） |
| `site.notesQuota` | 公开档 | zh | 每天免费 {n} 题 | 每日可免费提问 {n} 次 |
| `site.notesQuota` | 公开档 | en | {n} free questions a day | {n} free questions per day |
| `about.what.home` | 公开档 | zh | 知识库站 (sdtm.bojiangz.com) | 知识库站（sdtm.bojiangz.com） |
| `about.what.home` | 公开档 | ja | ナレッジベースサイト (sdtm.bojiangz.com) | ナレッジベースサイト（sdtm.bojiangz.com） |
| `site.examples` | 两档 | ja | 任意の言語で質問できます。例: | 任意の言語で質問できます。例： |
| `about.pitch.split` | 两档 | ja | プロジェクト構成: SDTM Pedia は標準を体系的なナレッジベースとして整理したもので、ナレッジベースサイトで閲覧できます (推奨の入口)。sdtm-rag (本サイト) は、このナレッジベースに基づく Q&A サービスです。 | プロジェクト構成：SDTM Pedia は標準を体系的なナレッジベースとして整理したもので、ナレッジベースサイトで閲覧できます（推奨の入口）。sdtm-rag（本サイト）は、このナレッジベースに基づく Q&A サービスです。 |
| `scope.title` | 私有档 | zh | 検索範囲 (未選択 = 自動判定) | 检索范围（均不勾选时自动判定） |
| `scope.title` | 私有档 | en | (新 key) | Search scope (when neither is ticked, it is chosen automatically) |
| `scope.title` | 私有档 | ja | (新 key) | 検索範囲（未選択の場合は自動判定） |
| `scope.cdisc` | 私有档 | zh | CDISC 標準 | CDISC 标准 |
| `scope.cdisc` | 私有档 | en | (新 key) | CDISC standards |
| `scope.cdisc` | 私有档 | ja | (新 key) | CDISC 標準 |
| `scope.study` | 私有档 | zh | 本研究 (ST01) | 本研究（ST01） |
| `scope.study` | 私有档 | en | (新 key) | This study (ST01) |
| `scope.study` | 私有档 | ja | (新 key) | 本試験（ST01） |
| `dossier.mode` | 私有档 | zh | (新 key, 与旧硬编码相同) | 研读模式 |
| `dossier.mode` | 私有档 | en | (新 key) | Study dossier mode |
| `dossier.mode` | 私有档 | ja | (新 key) | スタディ資料パックモード |
| `dossier.modeTitle` | 私有档 | zh | 研读模式: 域级映射题整段喂入 PRT 章节 + EDC 全项目一览。Claude Opus 5 下映射题自动挂载; 其他模型命中时徽章提示, 需要时选「研读:开」 | 研读模式：域级映射类问题将整段载入 PRT 章节与 EDC 全项目一览。使用 Claude Opus 5 时，映射类问题自动载入；使用其他模型时，命中后由徽标提示，如需载入请选择「研读：开」。 |
| `dossier.modeTitle` | 私有档 | en | (新 key) | Study dossier mode: for domain-mapping questions, the PRT sections and the full EDC item list are supplied in full. With Claude Opus 5, mapping questions receive the dossier automatically; with other models, a badge indicates a match, and you can choose “Dossier: on” when needed. |
| `dossier.modeTitle` | 私有档 | ja | (新 key) | スタディ資料パックモード：ドメインのマッピングに関する質問では、PRT の該当章と EDC の全項目一覧をまとめて渡します。Claude Opus 5 ではマッピングの質問に自動で添付し、ほかのモデルでは該当した場合にバッジでお知らせします。必要な場合は「資料パック：オン」を選んでください。 |
| `dossier.auto` | 私有档 | zh | 研读 · 自动 | 研读：自动 |
| `dossier.auto` | 私有档 | en | (新 key) | Dossier: auto |
| `dossier.auto` | 私有档 | ja | (新 key) | 資料パック：自動 |
| `dossier.on` | 私有档 | zh | 研读 · 开 | 研读：开 |
| `dossier.on` | 私有档 | en | (新 key) | Dossier: on |
| `dossier.on` | 私有档 | ja | (新 key) | 資料パック：オン |
| `dossier.off` | 私有档 | zh | 研读 · 关 | 研读：关 |
| `dossier.off` | 私有档 | en | (新 key) | Dossier: off |
| `dossier.off` | 私有档 | ja | (新 key) | 資料パック：オフ |
| `dossier.attached` | 私有档 | zh | (新 key, 与旧硬编码相同) | 📖 研读包 · {n} 章 · {chars} 字 · {reason} · {sha} |
| `dossier.attached` | 私有档 | en | (新 key) | 📖 Study dossier · {n} sections · {chars} characters · {reason} · {sha} |
| `dossier.attached` | 私有档 | ja | (新 key) | 📖 スタディ資料パック · {n} 章 · {chars} 文字 · {reason} · {sha} |
| `dossier.forcedOff` | 私有档 | zh | (新 key, 与旧硬编码相同) | 📖 研读包 · 已手动关闭 |
| `dossier.forcedOff` | 私有档 | en | (新 key) | 📖 Study dossier · turned off manually |
| `dossier.forcedOff` | 私有档 | ja | (新 key) | 📖 スタディ資料パック · 手動でオフ |
| `dossier.paused` | 私有档 | zh | 📖 研读包 · 当前模型未启用自动挂载（本题命中；需要时选「研读:开」） | 📖 研读包 · 当前模型未启用自动载入（本题命中；如需载入，请选择「研读：开」） |
| `dossier.paused` | 私有档 | en | (新 key) | 📖 Study dossier · not attached automatically for the current model (this question matched; choose “Dossier: on” if needed) |
| `dossier.paused` | 私有档 | ja | (新 key) | 📖 スタディ資料パック · 現在のモデルでは自動で添付しません（この質問は該当。必要な場合は「資料パック：オン」を選択） |
| `dossier.attachedTitle` | 私有档 | zh | 本题跳过了 study 侧检索, 整段喂入 PRT 章节 + EDC 全项目一览 | 本题跳过了 study 侧检索，整段载入 PRT 章节与 EDC 全项目一览 |
| `dossier.attachedTitle` | 私有档 | en | (新 key) | Study-side retrieval was skipped for this question; the PRT sections and the full EDC item list were supplied in full |
| `dossier.attachedTitle` | 私有档 | ja | (新 key) | この質問では study 側の検索を行わず、PRT の該当章と EDC の全項目一覧をまとめて渡しました |
| `corpus.cdisc` | 私有档 | zh | 標準 | 标准 |
| `corpus.cdisc` | 私有档 | en | (新 key) | Standards |
| `corpus.cdisc` | 私有档 | ja | (新 key) | 標準 |
| `corpus.study` | 私有档 | zh | (新 key, 与旧硬编码相同) | 本研究 |
| `corpus.study` | 私有档 | en | (新 key) | This study |
| `corpus.study` | 私有档 | ja | (新 key) | 本試験 |
| `corpus.both` | 私有档 | zh | 両方 | 两者 |
| `corpus.both` | 私有档 | en | (新 key) | Both |
| `corpus.both` | 私有档 | ja | (新 key) | 両方 |
| `corpus.chip` | 私有档 | zh | 判定: {label} | 判定：{label} |
| `corpus.chip` | 私有档 | en | (新 key) | Routed to: {label} |
| `corpus.chip` | 私有档 | ja | (新 key) | 振り分け先：{label} |
| `grounding.title` | 私有档 | zh | 研读包答案的确定性核验: 引用的 EDC OID 是否都在一览中、答题语言是否与问句一致 | 研读包答案的确定性核验：引用的 EDC OID 是否均在一览中、回答语言是否与提问语言一致 |
| `grounding.title` | 私有档 | en | (新 key) | Deterministic check of dossier answers: whether every cited EDC OID is in the item list, and whether the answer is in the language of the question |
| `grounding.title` | 私有档 | ja | (新 key) | 資料パック回答の確定的検証：引用した EDC OID がすべて一覧にあるか、回答の言語が質問の言語と一致しているか |
| `grounding.notRun` | 私有档 | zh | (新 key, 与旧硬编码相同) | · 确定性核验未运行 |
| `grounding.notRun` | 私有档 | en | (新 key) | · Deterministic check not run |
| `grounding.notRun` | 私有档 | ja | (新 key) | · 確定的検証は未実行 |
| `grounding.langUnknown` | 私有档 | zh | （语言未判） | （语言未判定） |
| `grounding.langUnknown` | 私有档 | en | (新 key) |  (language not determined) |
| `grounding.langUnknown` | 私有档 | ja | (新 key) | （言語は未判定） |
| `grounding.passedAfterRegen` | 私有档 | zh | ✓ 重答后通过确定性核验 (首次未过: {reasons}){lang} | ✓ 重答后通过确定性核验（首次未通过：{reasons}）{lang} |
| `grounding.passedAfterRegen` | 私有档 | en | (新 key) | ✓ Passed the deterministic check after regeneration (first attempt failed: {reasons}){lang} |
| `grounding.passedAfterRegen` | 私有档 | ja | (新 key) | ✓ 再回答後に確定的検証に合格（初回は不合格：{reasons}）{lang} |
| `grounding.passed` | 私有档 | zh | ✓ 确定性核验通过{lang} | ✓ 通过确定性核验{lang} |
| `grounding.passed` | 私有档 | en | (新 key) | ✓ Passed the deterministic check{lang} |
| `grounding.passed` | 私有档 | ja | (新 key) | ✓ 確定的検証に合格{lang} |
| `grounding.failed` | 私有档 | zh | ⚠ 未过确定性核验{note}: {reasons}{lang} | ⚠ 未通过确定性核验{note}：{reasons}{lang} |
| `grounding.failed` | 私有档 | en | (新 key) | ⚠ Failed the deterministic check{note}: {reasons}{lang} |
| `grounding.failed` | 私有档 | ja | (新 key) | ⚠ 確定的検証に不合格{note}：{reasons}{lang} |
| `grounding.noteRegenerated` | 私有档 | zh |  (已重答 1 次) | （已重答 1 次） |
| `grounding.noteRegenerated` | 私有档 | en | (新 key) |  (regenerated once) |
| `grounding.noteRegenerated` | 私有档 | ja | (新 key) | （再回答 1 回） |
| `grounding.noteInterrupted` | 私有档 | zh |  (重答中断) | （重答中断） |
| `grounding.noteInterrupted` | 私有档 | en | (新 key) |  (regeneration interrupted) |
| `grounding.noteInterrupted` | 私有档 | ja | (新 key) | （再回答が中断） |
| `grounding.noteBudget` | 私有档 | zh |  (时间不足, 未重答) | （时间不足，未重答） |
| `grounding.noteBudget` | 私有档 | en | (新 key) |  (not regenerated: insufficient time) |
| `grounding.noteBudget` | 私有档 | ja | (新 key) | （時間不足のため再回答なし） |
| `grounding.noteRegenFailed` | 私有档 | zh |  (重答失败: {error}) | （重答失败：{error}） |
| `grounding.noteRegenFailed` | 私有档 | en | (新 key) |  (regeneration failed: {error}) |
| `grounding.noteRegenFailed` | 私有档 | ja | (新 key) | （再回答に失敗：{error}） |
| `grounding.reasonUnknown` | 私有档 | zh | (新 key, 与旧硬编码相同) | 原因未知 |
| `grounding.reasonUnknown` | 私有档 | en | (新 key) | reason unknown |
| `grounding.reasonUnknown` | 私有档 | ja | (新 key) | 原因不明 |
| `grounding.reasonFirstMissing` | 私有档 | zh | (新 key, 与旧硬编码相同) | 未收到首轮判定 |
| `grounding.reasonFirstMissing` | 私有档 | en | (新 key) | first-round verdict not received |
| `grounding.reasonFirstMissing` | 私有档 | ja | (新 key) | 初回の判定を受信できず |
| `grounding.reasonSep` | 私有档 | zh | ;  | ； |
| `grounding.reasonSep` | 私有档 | en | (新 key) | ;  |
| `grounding.reasonSep` | 私有档 | ja | (新 key) | ； |
| `grounding.divider` | 私有档 | zh | ⟳ 首次答案未过确定性核验: {reasons} · 以下为重答 | ⟳ 首次答案未通过确定性核验：{reasons} · 以下为重答 |
| `grounding.divider` | 私有档 | en | (新 key) | ⟳ The first answer failed the deterministic check: {reasons} · regenerated answer below |
| `grounding.divider` | 私有档 | ja | (新 key) | ⟳ 初回の回答は確定的検証に不合格：{reasons} · 以下は再回答 |
| `grounding.firstAnswer` | 私有档 | zh | 首次答案 (未过确定性核验, 已折叠; 不进入后续对话上下文) | 首次答案（未通过确定性核验，已折叠；不纳入后续对话上下文） |
| `grounding.firstAnswer` | 私有档 | en | (新 key) | First answer (failed the deterministic check; collapsed and not included in the conversation context) |
| `grounding.firstAnswer` | 私有档 | ja | (新 key) | 初回の回答（確定的検証に不合格。折りたたんで表示し、以降の会話の文脈には含めません） |
| `pdf.lead` | 私有档 | zh | (新 key, 与旧硬编码相同) | 画面页附图 |
| `pdf.lead` | 私有档 | en | (新 key) | Screen pages attached |
| `pdf.lead` | 私有档 | ja | (新 key) | 画面ページの画像を添付 |
| `pdf.leadNone` | 私有档 | zh | 画面页: 未附图 (渲染失败) | 画面页：未附图（渲染失败） |
| `pdf.leadNone` | 私有档 | en | (新 key) | Screen pages: none attached (rendering failed) |
| `pdf.leadNone` | 私有档 | ja | (新 key) | 画面ページ：添付なし（描画に失敗） |
| `pdf.hint` | 私有档 | zh | 答案里「画面目視判読 p.NN」的出处就是以下页。 | 答案中「画面目視判読 p.NN」的出处即为以下页面。 |
| `pdf.hint` | 私有档 | en | (新 key) | Screen-reading citations in the answer (“… p.NN”) refer to the pages below. |
| `pdf.hint` | 私有档 | ja | (新 key) | 回答中の「画面目視判読 p.NN」の出典は以下のページです。 |
| `pdf.hintNone` | 私有档 | zh | 触发规则命中, 但没有一页渲染成功, 本次答案不含画面判读依据。 | 触发规则已命中，但没有任何页面渲染成功，本次回答不含画面判读依据。 |
| `pdf.hintNone` | 私有档 | en | (新 key) | A trigger rule matched, but no page could be rendered; this answer has no screen-reading evidence. |
| `pdf.hintNone` | 私有档 | ja | (新 key) | トリガー規則に該当しましたが、描画できたページがないため、この回答には画面判読の根拠が含まれません。 |
| `pdf.rule` | 私有档 | zh | (新 key, 与旧硬编码相同) | 规则 {rule} |
| `pdf.rule` | 私有档 | en | (新 key) | Rule {rule} |
| `pdf.rule` | 私有档 | ja | (新 key) | 規則 {rule} |
| `pdf.rule.R1` | 私有档 | zh | R1: 命中卡片含 ≥2 个非显示活动 × 提问带时点/差异类词 (visit / 時点 / 違い …) | R1：命中卡片含 ≥2 个非显示活动，且提问含时点 / 差异类词（visit / 時点 / 違い …） |
| `pdf.rule.R1` | 私有档 | en | (新 key) | R1: the matched cards contain at least two non-displayed activities, and the question contains a time-point or difference term (such as “visit”) |
| `pdf.rule.R1` | 私有档 | ja | (新 key) | R1：ヒットしたカードに非表示の活動が 2 件以上あり、質問に時点・差異を表す語（visit / 時点 / 違い …）が含まれる |
| `pdf.rule.R2` | 私有档 | zh | R2: 命中卡片含条件式来自别处的项目 × 提问带条件/显示类词 (条件 / いつ / 表示 …) | R2：命中卡片含条件来自其他位置的项目，且提问含条件 / 显示类词（条件 / いつ / 表示 …） |
| `pdf.rule.R2` | 私有档 | en | (新 key) | R2: the matched cards contain items whose conditions come from elsewhere, and the question contains a condition or display term |
| `pdf.rule.R2` | 私有档 | ja | (新 key) | R2：ヒットしたカードに条件が別の箇所に由来する項目があり、質問に条件・表示を表す語（条件 / いつ / 表示 …）が含まれる |
| `pdf.rule.R3` | 私有档 | zh | R3: 提问带画面/布局类词 (画面 / レイアウト / 並び …) × 命中卡片过关联性下限 | R3：提问含画面 / 布局类词（画面 / レイアウト / 並び …），且命中卡片达到关联性下限 |
| `pdf.rule.R3` | 私有档 | en | (新 key) | R3: the question contains a screen or layout term, and the matched cards meet the relevance threshold |
| `pdf.rule.R3` | 私有档 | ja | (新 key) | R3：質問に画面・レイアウトを表す語（画面 / レイアウト / 並び …）が含まれ、ヒットしたカードが関連性の下限を満たす |

## 三、notices.js (拒绝 / 降级 / 额度徽标, 按服务端 code 取文案, 三语各一张表)

```diff
diff --git a/webchat/js/notices.js b/webchat/js/notices.js
index e5e260e..126b040 100644
--- a/webchat/js/notices.js
+++ b/webchat/js/notices.js
@@ -20,2 +20,2 @@ export const REFUSAL = {
-    free_quota_exhausted: (d) => `今日免费额度已用完${d.reset ? ` (${d.reset} 重置)` : ""}。可在设置里填入自己的 API key 继续提问。`,
-    site_cap_reached: (d) => `本站今日免费总额度已用完, 免费提问暂停${d.reset ? ` (${d.reset} 恢复)` : ""}; 填入自己的 API key 仍可使用。`,
+    free_quota_exhausted: (d) => `今日免费额度已用完${d.reset ? `（${d.reset} 重置）` : ""}。可在设置中填写自己的 API key 继续提问。`,
+    site_cap_reached: (d) => `本站今日的免费总额度已用完，免费提问暂停${d.reset ? `（${d.reset} 恢复）` : ""}；填写自己的 API key 仍可使用。`,
@@ -24,3 +24,3 @@ export const REFUSAL = {
-    site_cap_reached_byok: (d) => `本站今日留给自带 key 提问的辅助调用额度 (检索等) 已用完${d.reset ? `, ${d.reset} 恢复` : ""}。`,
-    free_tier_disabled: () => "免费提问暂时关闭; 填入自己的 API key 仍可使用。",
-    rate_limited: (d) => `请求太频繁, 请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
+    site_cap_reached_byok: (d) => `本站今日为自带 key 提问预留的辅助调用额度（检索等）已用完${d.reset ? `，${d.reset} 恢复` : ""}。`,
+    free_tier_disabled: () => "免费提问暂时关闭；填写自己的 API key 仍可使用。",
+    rate_limited: (d) => `请求过于频繁，请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
@@ -29,4 +29,4 @@ export const REFUSAL = {
-    daily_limit: (d) => `已达今日上限, 请在 ${d.retryAt} 之后再试。`,
-    byok_key_invalid: (d) => `API key 无效或无权限${d.provider ? ` (${d.provider})` : ""}。请在设置里检查或清除 key。`,
-    byok_provider_error: (d) => `${d.provider || "服务商"} 返回错误${d.upstream ? ` (HTTP ${d.upstream})` : ""}, 请稍后再试。`,
-    model_not_allowed: (d) => `所选模型不可用${d.allowed ? `。可选: ${d.allowed}` : ""}`,
+    daily_limit: (d) => `已达今日上限，请在 ${d.retryAt} 之后再试。`,
+    byok_key_invalid: (d) => `API key 无效或无权限${d.provider ? `（${d.provider}）` : ""}。请在设置中检查或清除 key。`,
+    byok_provider_error: (d) => `${d.provider ? `${d.provider} ` : "服务商"}返回错误${d.upstream ? `（HTTP ${d.upstream}）` : ""}，请稍后再试。`,
+    model_not_allowed: (d) => `所选模型不可用${d.allowed ? `。可选：${d.allowed}` : ""}。`,
@@ -34,6 +34,6 @@ export const REFUSAL = {
-    not_on_this_tier: (d) => `本站不提供该功能${d.feature ? ` (${d.feature})` : ""}。`,
-    request_too_large: (d) => `请求过大${d.limit ? ` (上限 ${d.limit} 字节)` : ""}, 请缩短问题或新开对话。`,
-    provider_required: () => "请在设置里选择这个 API key 对应的服务商。",
-    byok_key_missing: (d) => `已选服务商${d.provider ? ` ${d.provider}` : ""}, 但没有填 API key。`,
-    site_busy: (d) => `当前提问的人较多, 请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
-    storage_full: () => "反馈记录已满, 暂时无法提交。",
+    not_on_this_tier: (d) => `本站不提供该功能${d.feature ? `（${d.feature}）` : ""}。`,
+    request_too_large: (d) => `请求过大${d.limit ? `（上限 ${d.limit} 字节）` : ""}，请缩短问题或新建对话。`,
+    provider_required: () => "请在设置中选择该 API key 对应的服务商。",
+    byok_key_missing: (d) => `已选择服务商${d.provider ? ` ${d.provider}` : ""}，但未填写 API key。`,
+    site_busy: (d) => `当前提问人数较多，请${d.retry ? ` ${d.retry} 秒后` : "稍后"}再试。`,
+    storage_full: () => "反馈记录已满，暂时无法提交。",
@@ -42 +42 @@ export const REFUSAL = {
-    free_quota_exhausted: (d) => `Today's free questions are used up${d.reset ? ` (resets at ${d.reset})` : ""}. Add your own API key in Settings to keep going.`,
+    free_quota_exhausted: (d) => `Today's free questions are used up${d.reset ? ` (resets at ${d.reset})` : ""}. Add your own API key in Settings to continue.`,
@@ -46,5 +46,5 @@ export const REFUSAL = {
-    rate_limited: (d) => `Too many requests — please retry${d.retry ? ` in ${d.retry}s` : " shortly"}.`,
-    daily_limit: (d) => `Today's limit has been reached; please retry after ${d.retryAt}.`,
-    byok_key_invalid: (d) => `API key invalid or not authorized${d.provider ? ` (${d.provider})` : ""}. Check or clear it in Settings.`,
-    byok_provider_error: (d) => `${d.provider || "The provider"} returned an error${d.upstream ? ` (HTTP ${d.upstream})` : ""}; please retry later.`,
-    model_not_allowed: (d) => `That model is not available${d.allowed ? `. Allowed: ${d.allowed}` : ""}`,
+    rate_limited: (d) => `Too many requests. Please try again${d.retry ? ` in ${d.retry} seconds` : " shortly"}.`,
+    daily_limit: (d) => `Today's limit has been reached. Please try again after ${d.retryAt}.`,
+    byok_key_invalid: (d) => `The API key is invalid or not authorized${d.provider ? ` (${d.provider})` : ""}. Check or clear it in Settings.`,
+    byok_provider_error: (d) => `${d.provider || "The provider"} returned an error${d.upstream ? ` (HTTP ${d.upstream})` : ""}. Please try again later.`,
+    model_not_allowed: (d) => `The selected model is not available${d.allowed ? `. Available models: ${d.allowed}` : ""}.`,
@@ -53,5 +53,5 @@ export const REFUSAL = {
-    request_too_large: (d) => `Request too large${d.limit ? ` (limit ${d.limit} bytes)` : ""}; shorten it or start a new chat.`,
-    provider_required: () => "Pick the provider this API key belongs to in Settings.",
-    byok_key_missing: (d) => `Provider${d.provider ? ` ${d.provider}` : ""} selected but no API key entered.`,
-    site_busy: (d) => `The site is busy right now — please retry${d.retry ? ` in ${d.retry}s` : " shortly"}.`,
-    storage_full: () => "The feedback log is full; flags cannot be saved right now.",
+    request_too_large: (d) => `The request is too large${d.limit ? ` (limit: ${d.limit} bytes)` : ""}. Shorten the question or start a new chat.`,
+    provider_required: () => "In Settings, select the provider that this API key belongs to.",
+    byok_key_missing: (d) => `A provider${d.provider ? ` (${d.provider})` : ""} is selected, but no API key has been entered.`,
+    site_busy: (d) => `The site is busy. Please try again${d.retry ? ` in ${d.retry} seconds` : " shortly"}.`,
+    storage_full: () => "The feedback log is full; flags cannot be saved at the moment.",
@@ -60,3 +60,3 @@ export const REFUSAL = {
-    free_quota_exhausted: (d) => `本日の無料枠を使い切りました${d.reset ? ` (${d.reset} にリセット)` : ""}。設定で自分の API キーを入力すると質問を続けられます。`,
-    site_cap_reached: (d) => `本サイトの本日の無料予算を使い切ったため、無料の質問を停止しています${d.reset ? ` (${d.reset} に再開)` : ""}。自分の API キーなら引き続き使えます。`,
-    site_cap_reached_byok: (d) => `自分のキーでの質問を支える補助的な呼び出し (検索など) の本日の予算を使い切りました${d.reset ? `。${d.reset} に再開します` : ""}。`,
+    free_quota_exhausted: (d) => `本日の無料枠を使い切りました${d.reset ? `（${d.reset} にリセット）` : ""}。設定で自分の API キーを入力すると質問を続けられます。`,
+    site_cap_reached: (d) => `本サイトの本日の無料予算を使い切ったため、無料の質問を停止しています${d.reset ? `（${d.reset} に再開）` : ""}。自分の API キーなら引き続き使えます。`,
+    site_cap_reached_byok: (d) => `自分のキーでの質問を支える補助的な呼び出し（検索など）の本日の予算を使い切りました${d.reset ? `。${d.reset} に再開します` : ""}。`,
@@ -66,3 +66,3 @@ export const REFUSAL = {
-    byok_key_invalid: (d) => `API キーが無効か、権限がありません${d.provider ? ` (${d.provider})` : ""}。設定でキーを確認または削除してください。`,
-    byok_provider_error: (d) => `${d.provider ? `${d.provider} ` : "プロバイダ"}がエラーを返しました${d.upstream ? ` (HTTP ${d.upstream})` : ""}。しばらくしてからもう一度お試しください。`,
-    model_not_allowed: (d) => `選んだモデルは使えません${d.allowed ? `。選べるモデル: ${d.allowed}` : ""}`,
+    byok_key_invalid: (d) => `API キーが無効か、権限がありません${d.provider ? `（${d.provider}）` : ""}。設定でキーを確認または削除してください。`,
+    byok_provider_error: (d) => `${d.provider ? `${d.provider} ` : "プロバイダ"}がエラーを返しました${d.upstream ? `（HTTP ${d.upstream}）` : ""}。しばらくしてからもう一度お試しください。`,
+    model_not_allowed: (d) => `選んだモデルは使えません${d.allowed ? `。選べるモデル：${d.allowed}` : ""}。`,
@@ -70,2 +70,2 @@ export const REFUSAL = {
-    not_on_this_tier: (d) => `本サイトではこの機能を提供していません${d.feature ? ` (${d.feature})` : ""}。`,
-    request_too_large: (d) => `リクエストが大きすぎます${d.limit ? ` (上限 ${d.limit} バイト)` : ""}。質問を短くするか、新しいチャットを始めてください。`,
+    not_on_this_tier: (d) => `本サイトではこの機能を提供していません${d.feature ? `（${d.feature}）` : ""}。`,
+    request_too_large: (d) => `リクエストが大きすぎます${d.limit ? `（上限 ${d.limit} バイト）` : ""}。質問を短くするか、新しいチャットを始めてください。`,
@@ -73 +73 @@ export const REFUSAL = {
-    byok_key_missing: (d) => `プロバイダ${d.provider ? ` ${d.provider}` : ""}を選びましたが、API キーが入力されていません。`,
+    byok_key_missing: (d) => `プロバイダ${d.provider ? `（${d.provider}）` : ""}を選びましたが、API キーが入力されていません。`,
@@ -134 +134 @@ export const CAPABILITY = {
-  zh: { web_tools: "本次未联网", vision: "未附 PDF 画面", dossier_auto: "未自动挂载研读包" },
+  zh: { web_tools: "本次未联网", vision: "未附 PDF 画面", dossier_auto: "未自动载入研读包" },
@@ -139,4 +139,4 @@ export const REASON = {
-  zh: { no_tool_calling: "所选模型不支持工具调用", no_vision: "所选模型不支持看图",
-        context_too_small: "所选模型上下文太短", free_tier_no_web: "免费额度不联网, 填入自己的 API key 后可用" },
-  en: { no_tool_calling: "the model has no tool calling", no_vision: "the model has no vision",
-        context_too_small: "the model's context window is too small", free_tier_no_web: "free questions do not search the web; add your own API key" },
+  zh: { no_tool_calling: "所选模型不支持工具调用", no_vision: "所选模型不支持图像输入",
+        context_too_small: "所选模型的上下文长度不足", free_tier_no_web: "免费提问不联网检索，填写自己的 API key 后可用" },
+  en: { no_tool_calling: "the selected model does not support tool calling", no_vision: "the selected model does not accept images",
+        context_too_small: "the selected model's context window is too small", free_tier_no_web: "free questions do not search the web; add your own API key to enable it" },
@@ -155 +155 @@ export function downgradeLines(list, lang = uiLang()) {
-      return `⚠ ${caps[d.capability] || d.capability}${why ? `: ${why}` : ""}`;
+      return `⚠ ${caps[d.capability] || d.capability}${why ? `${lang === "en" ? ": " : "："}${why}` : ""}`;
@@ -178 +178 @@ export function quotaText(q, byokActive = false, lang = uiLang()) {
-      || "使用自己的 API key · 不占免费额度";
+      || "正在使用自己的 API key · 不占用免费额度";
@@ -181,3 +181,5 @@ export function quotaText(q, byokActive = false, lang = uiLang()) {
-  if (lang === "en") return `Free today: ${q.free_remaining}/${q.free_per_day}${reset ? ` · resets ${reset}` : ""}`;
-  if (lang === "ja") return `本日の無料 ${q.free_remaining}/${q.free_per_day} 問${reset ? ` · ${reset} にリセット` : ""}`;
-  return `今日免费 ${q.free_remaining}/${q.free_per_day} 题${reset ? ` · ${reset} 重置` : ""}`;
+  // 2026-12-18 用词: 写明「剩余 / 每日上限」(剩余数/上限), 单位与说明区一致 (次 / 問 / questions);
+  // 重置时刻按设备时区显示, 「每日 UTC 0 点」写在徽标的 title (quota.rules) 里。
+  if (lang === "en") return `Free questions left today: ${q.free_remaining}/${q.free_per_day}${reset ? ` · resets at ${reset}` : ""}`;
+  if (lang === "ja") return `本日の無料残り ${q.free_remaining}/${q.free_per_day} 問${reset ? ` · ${reset} にリセット` : ""}`;
+  return `今日免费剩余 ${q.free_remaining}/${q.free_per_day} 次${reset ? ` · ${reset} 重置` : ""}`;
```
