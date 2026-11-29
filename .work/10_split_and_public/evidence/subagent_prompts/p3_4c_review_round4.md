# 3.4c 第四轮: 「未验证」提示改写的窄范围复核 (只读; 不做变异)

审 `086c670..HEAD` 里与这行提示有关的改动 (`git diff 086c670..HEAD -- webchat tests deploy`)。不改文件、不提交、不 push、不发请求。
作者的核实表 (`p3_4c_productize.md`) 这一轮可以读它的 §5 和 §9 (记了协调方的裁定), 但结论要你自己对着代码下。

背景 (协调方 2026-11-29 的裁定): 输入框下那行提示原句是「⚠ 该模型的反捏造边界未在其上验证」(内部用语)。3.5 的抽检结果出来了: 公开站的免费模型
Haiku 5.5 的 5 题里 4 题通过, 预先登记的判据是 5 题全过, 不达标 ⇒ 这行提示**保留、显示条件不动**, 措辞改成访客看得懂的话,
意思限于核实得了的事实 (这个模型还没有通过本站的抽检; 回答请对照来源核实), 不写「可能编造」之类的定性, 不夸大。`verified` 字段的含义不动。
作者选了两档用同一句 (私有档的中文原句也跟着变)。

新句 (`webchat/js/i18n.js` `model.warning`, `webchat/index.html` 里的默认文字):
- 中文: 「⚠ 这个模型还没有通过本站的抽检, 请对照回答下面的「来源」核实。」
- 英文: "⚠ This model has not yet passed this site's spot check; please check each answer against the “Sources” listed under it."

## 给页面承诺核对者
1. 这句话里的每个事实是否属实: 它在哪些情形下显示 (`webchat/app.js` `syncWarning`、`refreshTierUI` 里自带 key 那一支), 每种情形下「还没有通过本站的抽检」是否都成立
   (没抽检过的本站模型 / 抽检了没达标的 / 自带 key 的模型; `server/config.py` `SelectableModel.verified` 的含义); 「回答下面的『来源』」页面上是否真的有、叫不叫这个名字、什么时候没有。
2. 有没有说过头或暗含定性; 中英是否同义; 英文是否自然。
3. 同一个意思在页面上还有两处短标签没有改 (模型下拉的后缀「⚠未验证 / ⚠ unverified」、回答下方徽标「模型: X ⚠未验证」): 与新句并存是否自相矛盾或误导。
4. `deploy/README.md`「公开实例」里新加的一行提醒: 点到的三个文案 key 是否就是界面上提到 Cloudflare 的全部 (有没有漏)。

## 给代码审查者
1. 显示条件确实没有变 (`git diff 086c670..HEAD -- webchat/app.js` 应为空; 两个方向的测试仍在)。
2. 私有档基线的比对口径 (`tests/test_webchat_i18n_browser.py` `_with_new_warning` / `_STATES_WITH_WARNING`): 有没有因为这次放宽而放过别的变化;
   「旧句恰好出现在那三个状态里各一次」的自查是否成立。
3. `webchat/tests/zh_pre_3_4c.json` 拿掉这一条、`i18n.test.mjs` 把 `model.warning` 加进豁免表并另立一条逐字测试: 保护有没有变弱。
4. 新测试 (`i18n.test.mjs` 末尾一条、`tests/test_webchat_page_claims.py::test_unverified_note_says_what_the_verified_flag_means`) 有没有牙 (读断言判断; 变异 M51–M55 的结果在 `p3_4c_mutations_output.txt`)。
5. 别处还有没有引用旧句的地方 (测试、文档、注释) 没有跟上。

输出: 逐条判定 + 新发现 + 总评 PASS / PASS-with-fixes / REVISE。全程中文, 结论直接写在回复里。
