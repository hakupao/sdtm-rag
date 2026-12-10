# 对外内容审查 sdtm-rag 部分的处理 (2026-12-10)

清单: `sdtm-pedia/.work/12_content_polish/AUDIT.md` (审查基线 sdtm-rag `e63f09b`)。本文件逐条记录本仓的处理结果。

| 条目 | 处理 | 位置 |
|---|---|---|
| R-1 README 首图孤立「Sources:」/ 行内「（来源：…）」 | 先修剥离 (提交 `39820a0`、`2da303c`, 见同目录 `README.md`), 再重拍四张截图: 公开站真答 (Claude Haiku 5.5, 中英同一题, 原文与来源存于 `live_answers_readme.json`) 用本分支前端回放, 正文残渣自动检查 0 处、控制台错误 0 条; 画面高度按来源区自动定 (露出「来源 (15)」与前三张「知识库文件 ↗」卡片), 截图时藏起滚动中才出现的「回到底部」按钮 | `docs/assets/screenshots/qa-{en,zh}-{light,dark}.png`; 脚本 `readme_shots.py`; 改前 / 改后 `readme_before/`、`readme_after/` |
| R-2 「原文 ↗」指向知识库文件 | 按钮改为 zh「知识库文件 ↗」/ en「KB file ↗」/ ja「KB ファイル ↗」; README 中英「依据标准原文作答」改为清单原文 | `webchat/js/i18n.js` `src.open`; `README{,_CN}.md`「解决的问题」段 |
| R-3 站名不一 + 无分享摘要 | 按主人裁定 `app.title` = zh「SDTM Pedia 问答」/ en、ja「SDTM Pedia Q&A」, 侧栏品牌保留「SDTM Pedia」; `<title>`、顶栏默认字、私有档登录页同步; 补 `meta description` 与 `og:type/og:title/og:description` (英文, 取 `site.tagline` + `site.lead`)。未加 `og:image`: 站内没有可公开引用的预览图文件, 需另定 | `webchat/js/i18n.js`; `webchat/index.html`; `server/auth.py` 登录页 |
| R-4 「无法说明答案的出处」以偏概全 | 采用清单原文 | `README{,_CN}.md`「The problem / 解决的问题」 |
| R-5 「自动回滚」只对私有实例成立 | 亮点表采用清单原文; `docs/project_details{,_CN}.md` 部署段补一句公开实例失败即停机 | 同左 |
| R-6 中文口语化 | 清单表格里的 10 条全部采用 (含 ja 3 条、en 3 条); 「SDTM IG」统一为「SDTMIG」; 所改各句内的半角标点改全角 (`notes.quota.p`、`notes.quota.reset`、`about.feedback.p`); 复核后把「关于」页同义的 `about.quota.1` / `about.quota.reset` 一并改成「每日可免费提问 {n} 次」与全角标点。顶栏额度徽标「今日免费 9/10 题」仍用「题」(紧凑标签, 未在清单内)。**长尾未做**: 清单只给了「全角标点 + 书面语」的模式、没给逐句原文, 其余几十条中文 (多数受私有档基线与承诺指纹保护) 留待单独一轮 | `webchat/js/i18n.js` |
| R-7 STYLE.md | 「横幅」节末加清单原句 | `docs/assets/brand/STYLE.md` |
| R-8 横幅 alt | 采用清单的 alt 改法 (标语本身两仓共用, 不改) | `README{,_CN}.md` 第 7 行 |
| X-3 变量数口径 | 亮点表: en "1,917 variable definitions across domains (1,523 unique names)"; zh「1,917 条变量定义（按域计；去重后 1,523 个）」 | `README{,_CN}.md` |
| X-5 域 / 码表 | README_CN 与 project_details_CN 正文统一「域」「码表」, 首次出现括注英文 | `README_CN.md`; `docs/project_details_CN.md` |
| X-1 / X-2 / X-4 | 本仓 README 与问答站已是收紧后的口径 (`site.lead`), 不写 99.02%、不写「幻觉原子」, 无需改 | — |
| P-2 (跨仓) | 本仓前端测试数现为 161 (本分支新增出处剥离与措辞测试), README 与 project_details 已更新; 知识库站引用时应取 161 | `README{,_CN}.md`; `docs/project_details{,_CN}.md` |
| P-7 (跨仓) | 链接目标 `docs/project_details.md#evaluation` 存在, q38、q126 已写明 | — |
| 不做 | 免费模型「未验证」标记 (另有 worker); Cloudflare 统计 (方案 B, 后台处理) | — |

## 私有档基线 (站名牵动)

私有档与公开档共用一份文案表, 站名与几句书面化会改变私有档中文界面。处理方式与此前两次有意例外相同 —— 基线文件不重录,
比对时用新旧对照表换句:
- `tests/test_webchat_i18n_browser.py` `_REWORDED_2026_12_10`: 「SDTM 知识库助手」、输入框占位、空状态说明、⚑ 标记框占位四句。
- `webchat/tests/zh_pre_3_4c.json` 拿掉这四个 key, 由 `i18n.test.mjs`「2026-12-10 改写」测试钉新句。
- 承诺类指纹 `PROMISE_SHA` 因 `notes.quota.p`、`about.quota.1` 中文格改措辞而更新; 对照代码重核语义未变, 记在
  `.work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md` 末节。

## 复跑命令

```bash
node --test webchat/tests/*.test.mjs
.venv/bin/python -m pytest -q -o addopts="" tests/test_webchat_*.py tests/test_rate_limit_static_exempt.py   # 需 playwright
.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
.venv/bin/python .work/12_content_polish/evidence/rag/readme_shots.py <输出目录>                            # 重拍 README 首图
```

## 独立复核 (规则 D)

`oh-my-claudecode:verifier` 复核提交 `0303c8e`: PASS (有条件)。指出并已修: 「关于」页额度句与空状态说法不一; zh 截图未露出来源区、「回到底部」浮层压住正文。
未修 (记录): R-6 长尾 (页脚、模型提示等句内半角逗号) 需单独一轮; `docs/design/DESIGN_chat_ui.md` 是设计期文档, 保留旧站名作历史记录。
