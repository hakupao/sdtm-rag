# 问答站正文出处残渣 (2026-12-10)

## 现象与原因

后端 prompt (`server/rag.py`) 要求模型按原样写 `**[Source: path]**`，前端 `webchat/js/citations.js` 负责把它从正文剥掉
(出处只在来源卡片里看)。剥离只认 `[Source: …]` / `[Web: …]`，并且只清理删除点附近的空白和标点。
线上 Claude Haiku 5.5 的输出格式**每次都不一样**，有三种写法会留下残渣：

| # | 模型写法 | 旧版渲染结果 | 来源 |
|---|---|---|---|
| 1 | 单独一行 `Sources:`，出处写在下面几行 | 剩一行空的 `Sources:` | README 截图 `docs/assets/screenshots/qa-en-*.png` (原文按截图重建) |
| 2 | 把出处「翻译」成 `（来源：[VARIABLE_INDEX.md, AE 段]；[…]）`，方括号里没有 `Source:` | 原样留在正文，和来源卡片重复 | README 截图 `qa-zh-*.png` (原文按截图逐字抄出) |
| 3 | `**[Source: a]** · **[Source: b]** · **[Source: c]**` | 剩一行 `· ·` | 2026-12-10 公开站现场真问一题 (英文)，原文 `raw_live_en_dot_separator.json` |

结论：是模型输出格式的漂移 (系统提示词没有变；同一个问题中文再问一次就是标准的 `**[Source: …]**`，第 2 种是间歇出现)，
前端剥离只覆盖了标准格式。服务端没有任何代码解析正文里的出处 (答案闸、CT 码闸都不依赖它；`grep -rn "Source:" server/`)，
所以修在前端渲染层，存档和 ⚑ 上报仍然是原文；不改检索、不改答案闸、不改系统提示词，因此不需要跑评测。

## 修复 (`webchat/js/citations.js`)

- 连排出处的分隔符增加 `，;；·・` (不收 `|`，那是表格单元格边界；不收 `/`)。
- 「标签 + 冒号 + 一串出处」整体剥掉：标签 = Sources / References / Citations / 来源 / 出处 / 参考资料 / 出典 / 情報源 等
  (`参照`、`参考`、`引用元` 是普通词，不列入)；标签只在行首、左括号后、句读后才算 (`Resources:`、`数据来源：`、
  `Open the source: [x.md]` 不动)；出处项 = 标准 `[Source: …]`，或含 `.md` 的方括号 (知识库文件)，后面紧跟 `(` 或 `[` 的是链接，不动。
  没有标签的 `[x.md]` 不动。括号 (含全角) 和紧贴的空加粗一并清掉；流中半截的本地化出处先藏起来。
- 整行只剩出处标签 (含 `## Sources`、不带冒号的 `**Sources**`)、而下面 (可隔空行) 紧跟着被剥空的出处行时，标签行也清空；
  流式输出中标签是最后一行时先藏起来。
- 出处剥完只剩列表 / 引用记号 (`-`、`1.`、`>`) 的行：在列表 / 引用块内部 (上一行也是列表项或引用行) 整行删除，不把列表断开；
  第一项、或下一行是 `---` / `===` 时剥成空行 (留 `-` 会把上一段变成 setext 标题，删第一项会让 `2.` 并进段落)。
- 「显示正文行内出处 (调试用)」打开时不做新增的处理。

## 独立审阅 (Rule D)

审阅代理 (`oh-my-claudecode:code-reviewer`，与写代码的不同类型) 结论 REQUEST CHANGES，已逐条修并补测试：
HIGH 空加粗正则吃掉相邻两段加粗的边界 (`**A** [Source] **B**` → `**AB**`)；MEDIUM 标签无词边界 (`Resources:`)、
句中 / 日文正文 `参照：` 被剥；LOW 列表 / 引用块被断开、标题形态标签行、流中半截本地化出处闪烁、引用式链接 `[x.md][1]` 被剥。
复审 (同一代理，看提交 39820a0) 再指出：HIGH 流式尾部正则 `RE_TAIL_LABELED` 指数回溯 (24 项空格分隔的出处 5.6 s，
`（来源：` + 125 个 `[a] ` 超过 20 s) —— 分隔符与其后空白绑定消除二义性 (`RE_LABELED` 同改)，后行断言空白设上限，
补带时间上限的测试；LOW 删行后段落贴上 `---` 变标题、删有序列表第一项后列表并入段落、流中半截只剩列表记号时闪标题 —— 已修并补测试。
未修 (只记录)：原有正则 (`RE_GLUE_PUNCT` / `RE_LEFT`) 对 `x [Source: a.md]` + 2 万个空格约 0.16 s，与本次改动无关，模型真实输出碰不到；
`cites` 的顺序与原文不完全一致，目前没有调用方使用 `cites`。

## 截图

before / after 用同一份注入的会话 (`fixture_answers.json`)，在线上公开站页面里拍：before = 线上现有前端；
after = 用 Playwright 把 `/static/js/citations.js` 换成本分支的文件，其余不变。脚本：`shots_before.js` / `shots_after.js`
(Playwright MCP `browser_run_code_unsafe` 的 filename 参数，工作目录为仓根)。

- `before_en_label.png` / `after_en_label.png` — 问题 1
- `before_zh_paren.png` / `after_zh_paren.png` — 问题 2
- `before_en_dot.png` / `after_en_dot.png` — 问题 3
- `before_en_dot_separator_residue_live.png` — 问题 3 的现场真答 (红框为手工标注)

页面上的残渣自动检查 (脚本返回值)：before = `Sources:`、`（来源：[VARIABLE_INDEX.md, AE 段]；…）`、`· ·` 各 1 处；after = 0 处。

## 复跑命令

```bash
node --test webchat/tests/*.test.mjs
.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
# 变异验证: 用旧实现跑新测试, 新增的测试应有多条失败 (实测改动前版本 e63f09b: 新增测试里 8 条以上失败)
git show e63f09b:webchat/js/citations.js > /tmp/old.js && cp webchat/js/citations.js /tmp/new.js && cp /tmp/old.js webchat/js/citations.js \
  && node --test webchat/tests/citations.test.mjs; cp /tmp/new.js webchat/js/citations.js
```

## 未改：Cloudflare Web Analytics 注入被 CSP 拦下

公开站经 Cloudflare 代理时，Cloudflare 往 HTML 里注入 `https://static.cloudflareinsights.com/beacon.min.js/…`；
本站 CSP (`server/auth.py` `_CSP`) 是 `script-src 'self'; connect-src 'self'`，浏览器拦下它并在控制台报错。
现场每次加载页面都能看到这条报错 (`curl -sI https://sdtm.bojiang.org | grep -i content-security`)。方案对比写在汇报里，由主人决定。
