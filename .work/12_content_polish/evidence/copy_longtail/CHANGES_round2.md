# 第二轮文案改动 (2026-12-18, bot 受托代裁)

第一轮的逐句清单见 `CHANGES.md` (已随第二轮重新生成, 含 `about.source.p` 与 `quota.rulesByok`)。本文件只列第二轮新增 / 改动的三语文案, 以及私有档中文界面上「原文 → 新文」的变化。

## 一、私有档中文界面: 原文 → 新文

| 位置 | 原文 (服务端下发 / 内部码, 原样显示) | 新文 (界面按 code 出) |
|---|---|---|
| 核验徽标 / 分隔线原因: 答案为空 | 答案为空 | 答案为空 (不变) |
| 核验原因: OID 不在一览 | 一览中不存在的 OID 1 个: X1 | 一览中不存在的 OID 1 个：X1 (冒号改全角) |
| 核验原因: 语言不符 | 答题语言 ja ≠ 问句语言 zh | 答题语言 ja ≠ 问句语言 zh (不变) |
| 核验原因: 前端不认识的新 code | (服务端原句) | 未识别的原因（code） |
| 研读包徽标 `{reason}` | auto:domain+scope | 自动载入（映射类问题） |
| 研读包徽标 `{reason}` | forced_on | 手动开启 |
| 研读包徽标 `{reason}`: 不认识的码 | (原码) | 其他（code） |
| 空问题 422 | 服务错误 422：question must not be empty | 问题不能为空。 |
| 私有档未知模型 422 | 服务错误 422：unknown model 'x'; known: [...] | 所选模型不可用。可选：… |
| 不认识的拒绝 code | (服务端 message, 中文或英文) | 请求被拒绝（code）。 |
| 登录页 | (只有中文) | 中文不变; 英 / 日系统显示英 / 日 (见 `login/`) |
| 额度徽标 title (自带 key 时, 公开档) | 额度规则：每日 UTC 0 点重置，徽标显示的是您设备所在时区的时刻（点击查看详情） | 额度规则：使用自己的 key 提问不占用免费额度；免费额度每日 UTC 0 点重置（点击查看详情） |

## 二、`about.source.p` (承诺句, 指纹已重算)

| 格 | 原文 | 新文 |
|---|---|---|
| zh | 知识库来自 sdtm-pedia：由 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 与受控术语整理而成的 Markdown 文档。 | 知识库来自 sdtm-pedia：该项目以 CDISC 公开发布的 SDTM v2.0、SDTMIG v3.4 与受控术语为依据，整理成 Markdown 文档。 |
| en | The knowledge base is sdtm-pedia: the SDTM v2.0, SDTMIG v3.4 and controlled terminology that CDISC has publicly released, restructured into Markdown. | The knowledge base is sdtm-pedia, a project that restructures the SDTM v2.0, SDTMIG v3.4 and controlled terminology publicly released by CDISC into Markdown. |
| ja | ナレッジベースは sdtm-pedia です。CDISC が公開している SDTM v2.0、SDTMIG v3.4 と統制用語を Markdown に整理したものです。 | ナレッジベースは sdtm-pedia です。このプロジェクトが、CDISC の公開している SDTM v2.0、SDTMIG v3.4 と統制用語をもとに Markdown に整理しました。 |

## 三、第二轮新增 key 三语对照

| key | 中文 | English | 日本語 |
|---|---|---|---|
| `grounding.reason.empty_answer` | 答案为空 | the answer is empty | 回答が空 |
| `grounding.reason.unknown_oids` | 一览中不存在的 OID {count} 个：{oids} | {count} OID(s) not found in the item list: {oids} | 一覧にない OID {count} 件：{oids} |
| `grounding.reason.lang_mismatch` | 答题语言 {observed} ≠ 问句语言 {expected} | answer language {observed} ≠ question language {expected} | 回答の言語 {observed} ≠ 質問の言語 {expected} |
| `grounding.reason.other` | 未识别的原因（{code}） | unrecognized reason ({code}) | 不明な理由（{code}） |
| `dossier.reason.forced_on` | 手动开启 | turned on manually | 手動で有効 |
| `dossier.reason.auto` | 自动载入（映射类问题） | auto (mapping question) | 自動（マッピング系の質問） |
| `dossier.reason.other` | 其他（{code}） | other ({code}) | その他（{code}） |
| `quota.rulesByok` | 额度规则：使用自己的 key 提问不占用免费额度；免费额度每日 UTC 0 点重置（点击查看详情） | Quota rules: questions asked with your own key do not use the free quota; the free quota resets daily at 00:00 UTC (click for details) | 無料枠のルール：自分のキーでの質問は無料枠を使いません。無料枠は毎日 UTC 0 時にリセット（クリックで詳細） |

`notices.js` 拒绝表新增 `question_empty`: 「问题不能为空。」/ "The question must not be empty." /「質問を入力してください。」; 不认识的 code 兜底: 「请求被拒绝（code）。」/ "The request was refused (code)." /「リクエストが拒否されました（code）。」。
登录页 (`server/auth.py` `_LOGIN_TEXT`): 标题 / 口令框 / 按钮 / 错误 / 节流 429 三语, 见 `login/` 截图。
