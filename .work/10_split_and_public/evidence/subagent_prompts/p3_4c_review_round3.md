# 3.4c 第三轮确认 (只读; 这一轮**不要做变异**: 作者同时在用工作区里的文件拍截图)

审 `5d338c7..HEAD` (`git diff 5d338c7..HEAD`): 第二轮两位审查者的剩余发现的处置。可以读代码、跑测试; 不改文件、不提交、不 push; 不向 `http://localhost:8791` 发请求。
作者的核实表 (`p3_4c_productize.md`, 未跟踪) 仍然不用读。

## 给代码审查者
| 第二轮 | 处置 |
|---|---|
| M-a 流内 error 事件的拒绝换文案没有测试 | `app_tier.test.mjs` 末尾新增「流内 error 事件的拒绝…」; 变异 M45 |
| L-a 从「详细说明」打开关于, 关闭后焦点没处还 | `app.js` `#byok-more` 的处理里先把焦点挪到齿轮; 浏览器测试补一段; 变异 M49 |
| L-c 跨断点重算没有测试 | 抽屉测试里加: 抽屉开着把窗口拉到 1280, `main.inert` 回到 false; 变异 M47 |
| L-d 流式路径的服务商显示名没有测试 | 同 M-a 那条用例 (显示名故意与 id 不同); 变异 M46 |
| L-e 按钮和文案取自两个时刻 | `stream.js` 把 `rctx` 作为 `onError` 的第三个参数交出, `app.js` `fail(msg, detail, rctx)` 用它; 变异 M48 (取代原来的 M33) |
| L-f 注释歧义 | `style.css`、`DESIGN_chat_ui.md` 改了说法 |
| L-g 焦点测试把 body 也算过 | 没改判定, 加了说明 (背后不可达由 `#app.inert` 的断言守着) |
| L-b 拒绝文案中文表没有逐字快照 | 没有做 (私有档默认不计量, 看不到这些文案) |

请确认: 各项是否到位; `fail()` 改用 `rctx` 之后, 本地失败路径 (`onClose` / `onAbort` 不带 `rctx`) 的行为是否与之前相同; 新测试有没有牙 (读断言判断即可, 这一轮不做变异; 变异输出见 `p3_4c_mutations_output.txt`, 49 / 49)。
输出: 逐条「已解决 / 未解决」+ 新发现 + 总评 PASS / PASS-with-fixes / REVISE。

## 给页面承诺核对者
这一轮只改了三句话 (`git diff 5d338c7..HEAD -- webchat/js/i18n.js webchat/js/notices.js`):
- `about.quota.count`: 「…; 在开始作答之前就被拒绝的不算。」
- `about.quota.3`: 删掉了「回答下方会标明」, 只留「出错时可能改由备用模型作答」。
- `about.records.6`: 「请求内容」→「请求和回答的内容」。
- 英文: `site_cap_reached_byok`、`about.quota.3` 的润色。

没有改的 (第二轮你列的第 3–6 条): 「只在内存中使用」不补内存留存 (裁定); 临近 UTC 0 点的措辞; uvicorn 访问日志; 线上 `.env`。
请判定这三句是否属实、中英是否同义, 给出总评。
