# 日文译文抽检 (规则 A) — webchat 第二轮, 2026-12-10

- 审阅者: oh-my-claudecode:code-reviewer (opus), 与写作者不同 agent 类型、不同 session (规则 D)。审的是提交 7c7f3df。
- 预登记: 承诺类 31 条 (webchat/tests/i18n.test.mjs PROMISE_KEYS) 全量 + 其余条目按固定种子 20261210 抽 N=40 (抽样名单在审阅开始前生成, 原样写进审阅提示)。

## 承诺类 31 条 (全量)
未加密 / Cloudflare (公开档有、私有档无) / 只在内存中使用 / 不写磁盘与日志 / 100 字符 / cookie 一年 / 约 {days} 天 / UTC 0 点 / 备用模型 /
「开始作答前被拒绝的不算」/ Tavily / OpenAI / 地址不能改 (只公开档) / 未验证提示不定性: 全部与中英一致。
偏差 1 条: notes.scope.p、about.source.public 把「临床研究」译成「臨床試験」(范围变窄) → dbfec28 改为「臨床研究」, 日文指纹更新。
措辞 1 条: 「メモリ上でのみ使い、…に使います」两次「使」→ 改为「メモリ上でのみ扱い」。

## 抽样 40 条
36 OK, 1 有问题 (about.records.h 语法), 3 nit (about.official.p「推奨」→「承認」; app.title「ナレッジ」与全站用词; web.r.ok 少「找到」)。
处理: 全部在 dbfec28 改掉; 全站日文统一用「ナレッジベース」(与主人给的日文参考口径一致), app.title 因此不再与全站用词冲突。

## notices.js 日文表
16 条拒绝 + 3 条降级能力 + 4 条降级原因 + 额度徽标: 语义与中英一致; 补了中日英键集合闸 (webchat/tests/notices.test.mjs)。

## 业务判定
PASS (改后)。剩余: 私有档专用控件 (检索范围 / 研读模式 / 研读包与核验徽标) 沿用 2026-11-29 不译裁定, 交主人确认是否继续豁免。
