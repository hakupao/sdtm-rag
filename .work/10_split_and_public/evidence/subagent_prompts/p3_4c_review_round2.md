# 3.4c 第二轮审查 (两位审查者各自只看自己那一半; 只读)

仓库同第一轮。第一轮被审的是 `ac4f8f2`; 这一轮审 `ac4f8f2..HEAD` (`git log --oneline ac4f8f2..HEAD`, `git diff ac4f8f2..HEAD`)。
规则不变: **只读**, 不改文件、不提交、不 push; 做变异要按原始字节还原, 结束时 `git status --short` 不能有已跟踪文件的改动; 不向 `http://localhost:8791` 发免费题。
作者的核实表 (`p3_4c_productize.md`) 还没有提交, 这一轮同样不用它; 对你第一轮每条发现的处置见下面的表, 结论仍要你自己对着代码下。

## 给代码审查者

第一轮总评 REVISE。请逐条确认处置是否到位, 并审这一轮新写的代码:

| 第一轮 | 作者的处置 | 请核对 |
|---|---|---|
| H1 `test_badge_text_reads_the_fell_back_field` 被弄红 | 锚点拆成两半 (函数体引用 `badge.modelFellBack` + 文案表中文含「已回退」和 `{used}`); 变异 M42 / M43 | 这条闸的原意 (docstring 里写的) 有没有被削弱; 全量 pytest 是否绿 |
| H2 两档 key 说明对调没有测试能抓 | `app_tier.test.mjs` 新增「key 的去向说明按档位选…」两个方向各钉绝对值; 变异 M28 / M29 | 断言是否真的有分辨力 |
| M1 641–880px 顶栏溢出 | 顶栏换成两行改为按**主区**宽度的容器查询 (`style.css`: `#main { container: main / inline-size }`; 没有额度徽标 ≤ 520px、有额度徽标 ≤ 900px); 一行时徽标可缩 (省略号)、标题不缩; 新测试 `test_topbar_keeps_everything_inside_at_medium_widths` (12 个宽度 × 4 种情形, 查「都在顶栏里 / 标题和徽标不被截断 / 不溢出」) 和 `test_a_very_long_model_name_shrinks_the_badge_not_the_title`; 变异 M24 / M35 / M44。中间走过一版按窗口宽度 900 切的写法, 被变异 M35 存活暴露 (`failures/p3_4c_mutation_M35_attempt_1.md`) | 自己再量几个宽度 (侧栏收起时、英文 + 自带 key、界线两侧); `container-type: inline-size` 给 `#main` 带来的布局 / 层叠副作用 (设置面板、回到底部钮、抽屉遮罩、关于面板的层级); 这个改动对**私有档**的影响 (主区 ≤ 520px 时徽标换到第二行; 4fe4694 同宽是一行) 是否可接受 |
| M2 私有档开了自带 key 时 key 说明变了、基线没覆盖 | 用 `4fe4694` 的前端文件补录了 `settings_own_key` 状态; 新测试 `test_private_tier_with_own_key_enabled_changes_only_the_key_note` 把「只有那一句换了 + 多一个链接」钉死; checkpoint 里写明这是有意的例外; 变异 M39 | 基线是不是真的从旧文件树录的 (`tests/fixtures/webchat_ui_probe.py` `Live(webchat=…)`), 比对口径有没有漏洞 |
| M3 私有档中文的 JS 文案大多没有回归闸 | `webchat/tests/zh_pre_3_4c.json` (80 条 3.4c 之前的中文原文) + `i18n.test.mjs` 末尾逐条字面比较, 并要求表里每条要么在快照里要么属于新增的几组; 变异 M30 | 快照里的原文是否真的等于 `4fe4694` 的界面文字 (抽几条到旧源码里对); 「新增的几组」前缀表有没有把原有文案放过去 |
| M4 测试结果取决于时区 | 改了那条断言 | `TZ=Asia/Riyadh`、`TZ=America/Sao_Paulo`、`TZ=Pacific/Kiritimati` 下 node 测试 |
| M5 抽屉的焦点 / Esc | `ui.js` `initSidebar`: 打开时焦点进抽屉、背后主区 `inert`、Esc 收起、收起后焦点回展开钮 (只在窄屏; 宽屏不动); 测试 `test_drawer_focus_escape_and_selecting_a_conversation`; 变异 M31 / M36 | 宽屏行为是否确实没变; `inert` 会不会在某条路径上留在 `true` (例如抽屉开着时把窗口拉宽) |
| M6 关于面板的 dialog | `about.js` `initAbout`: 打开时 `#app` 设 `inert`、关闭后焦点回到打开它的按钮; 测试 `test_about_dialog_traps_focus_and_returns_it`; 变异 M37 | 同上: 有没有路径让 `#app` 一直 `inert` (面板开着时切语言 / 生成结束重画 / 从设置里的「详细说明」打开) |
| L1 | 并进 M5 的测试 | — |
| L3 英文界面空会话改名 | `render.js` 里加了守卫; 测试 `test_untouched_rename_…`; 变异 M38 | 中文界面的行为是否与 `4fe4694` 相同 |
| L4 生成中 `/api/info` 才到且语言变了 | **没有改** (要在第一道题发出后 100 毫秒内才会发生), 记为已知局限 | 是否同意 |
| L5 | 没有补测试 (面板开着时遮罩盖住语言钮, 走不到) | 是否同意 |
| L6 `notices.pickLang` 死代码 | 删了函数和它的那条测试; 文件头注明两处文案来源 | — |
| L7 / L8 / L9 | 注释改准; 语言钮加 `lang` 属性 + 测试; 「UTC 0 点」由 `tests/test_webchat_page_claims.py::test_reset_is_utc_midnight_as_the_page_says` 钉到服务端 | — |

另外这一轮因为「页面承诺核对」的发现还改了 `notices.js` 的拒绝文案选择逻辑 (`variant()`: `site_cap_reached` 在自带 key 的请求上换一句; `rate_limited` 等待超过 120 秒时改说到几点; 服务商显示名; `ctx` 参数从 `stream.js` 传入) 和 `app.js` `fail()` (已在用自己的 key 时不再给「去填 key」按钮)。请当作新代码审: 正确性、旧调用方 (不传 `ctx`) 的行为是否与之前逐字相同、测试有没有牙。
变异脚本现在是 44 个 (`p3_4c_mutations.py`, 输出 `p3_4c_mutations_output.txt`); 请再自己做 3 个以上不在其中的变异。

输出: 逐条「已解决 / 未解决 / 部分」+ 新发现 (分级) + 你的变异表 + 总评 PASS / PASS-with-fixes / REVISE。

## 给页面承诺核对者

第一轮总评 PASS-with-fixes。请只核对这一轮**改过或新增的句子** (`git diff ac4f8f2..HEAD -- webchat/js/i18n.js webchat/js/notices.js`), 以及对你第一轮各条发现的处置:

| 第一轮 | 作者的处置 |
|---|---|
| 清单一 1 `site_cap_reached` 对自带 key 的访客说错 | 前端按「这次请求是否用了自己的 key」换一句 (`site_cap_reached_byok`), 也不再给「去填 key」按钮 |
| 清单一 2 `rate_limited` 借去报按天的上限 | 等待超过 120 秒 ⇒ 「已达今日上限, 请在 HH:MM 之后再试」 |
| 清单一 3 「只在内存中使用」没说调用后还留着 | **没有照改**: 协调方 2026-11-29 裁定不写任何关于多久之后清除的话 (服务端的修正另开会话在做, 与界面改动同一次部署)。你的异议已记入 checkpoint 和待裁清单 |
| 清单一 4 免费模型没提回退 | `about.quota.3` 补了「它出错时可能改由备用模型作答, 回答下方会标明」 |
| 清单一 5 「列出用到的来源」 | 改成「检索到的来源」 |
| 清单一 6 「保留 14 天」 | 改成「约 14 天」; 线上 `.env` 可改这一点记在 checkpoint |
| 清单一 7 私有档「不能改」 | `about.byok.k4` 拆成 `k4pub` / `k4priv` |
| 清单二 | 补了: ⚑ 标记存的还有时间、没有设自动删除、问题和备注的开头也进日志 (`about.records.3`); 开始处理就算一题 (`about.quota.count`); cookie 有效期一年、用自己的 key 时也计数 (`about.records.2`); 加密在 Cloudflare 解开、请求内容对它可见 (`about.records.6`)。没有补: uvicorn 访问日志 |
| 清单三 | 英文: 额度徽标 (自带 key)、`about.records.h`、`byok_key_invalid`、`about.source.p`、`site_cap_reached`、`about.quota.3`、`notes.quota.reset`、`about.source.public`、`REASON` 的缩写 |
| 清单四 | 服务商显示名、请求过大的单位 (字节); 「不含任何真实临床研究的数据」「所有请求都经 Cloudflare」保留原样 (前一句是任务书的原话且有启动自检支撑, 后一句是部署事实) |

请特别判断这几句新话是否属实、有没有说过头、中英是否同义:
`about.quota.count` (「被拒绝的不算」在每一种拒绝上都成立吗)、`about.quota.3` 的后半句、`about.records.2` / `.3` / `.6`、`site_cap_reached_byok`、`daily_limit` (120 秒这个界线会不会把某种不是按天的拒绝也说成「今日上限」)。

输出: 逐条判定 (属实 / 不属实 / 部分 / 核实不了 + 依据) + 仍然存在的问题 + 总评。
