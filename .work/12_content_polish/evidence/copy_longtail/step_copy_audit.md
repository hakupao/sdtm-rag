# 文案改动独立审查 + 规则 A 抽检 (2026-12-18)

> 审查方: `oh-my-claudecode:critic` (独立 session, 只读; 撰写方为主 agent)。以下为审查报告原文; 唯一改动: 内部域名以 `<内部域名>` 代替 (红线: 不进 git)。撰写方处理见文末。

---

# 独立审查：界面文案长尾整理（工作区未提交改动，2026-12-18）

**VERDICT: PASS 有条件（ITERATE 级别的小修，没有阻断项）**

## 总结论

- **任务 A：抽检全部通过。** 15 条预登记样本和 40 条承诺句都是 PASS，通过率 100%。没有发现多说、少说或承诺范围变化，也没有新增绝对化用语。
- **任务 B：没有高级问题，有 2 条中级、7 条低级。** 研读包、确定性核验、画面页三组标签的状态逻辑都没改坏，`t()` 的占位符都传全了，未知规则（R9）仍不编造解释。两套测试全部通过。
- **两处补齐后可提交：**
  - 中 1：`grounding.js:55` 前端自己生成的中文原因，会显示在英文和日文界面里。
  - 中 2：日文格还剩两处半角括号，其中一处是承诺句，而且测试正则漏掉了它。
- **我做的完整性核对：**
  - 新旧文案表逐格比对，共 245 格改动，与 CHANGES.md 第二节的 245 行一致。
  - 承诺类 key 实际改动 40 格，与 p3_4c 末节对照表 40 行一一对应，没有漏登也没有多登。
  - `zh_reworded_2026_12_18.json` 共 109 条。其中 79 条是原有 key，`old` 与 HEAD 的中文格逐字相同；另外 30 条是新 key，`old` 与 HEAD 代码里原来写死的字串一致。

## 任务 A：规则 A 抽检

### A-1 CHANGES.md 第二节等距样本（15 条，只数以 "| `" 开头的数据行）

| 样本行号 | key | 格 | 判定 | 理由 |
|---|---|---|---|---|
| 1 | `settings.citations` | zh | PASS | 只改括号为全角。英日两格意思相同（for debugging / デバッグ用） |
| 17 | `model.warningOwnKey` | zh | PASS | 「没有逐个抽检过 → 未逐一抽检」意思相同，仍是「这组模型没逐个查」，没有变成针对单个模型的结论。与英文 have not each been spot-checked、日文 個別に…していません 一致 |
| 33 | `ex.4` | ja | PASS | 只改问号为全角。与中文、英文三格意思一致 |
| 49 | `sources` | zh | PASS | 只改括号，占位符 {n} 保留 |
| 65 | `web.r.unknown_tool` | ja | PASS | 只改括号。中文「已跳过」、英文 skipped 一致 |
| 81 | `about.source.p` | zh | PASS | 「把…整理成」改为「由…整理而成」，意思相同。附注：「由 CDISC…整理而成」有很弱的歧义，可能被读成 CDISC 做的整理（见低 8）。不算语义改动 |
| 97 | `about.byok.k1` | ja | PASS | 只改括号。localStorage、暗号化なし、キーを削除 都在 |
| 113 | `about.records.5` | ja | PASS | 只改括号。Tavily 仍在 |
| 129 | `about.what.home` | ja | PASS | 只改括号。域名与中英两格相同，不是 <内部域名> |
| 145 | `dossier.modeTitle` | en（新增） | PASS | 与旧代码里写死的中文意思相同：映射题整段载入；Opus 自动；其他模型由徽标提示，可以手动开。「仅 Opus」已核对 `server/config.py:332`（`dossier_auto_attach_models = ["opus-5"]`） |
| 161 | `dossier.forcedOff` | ja（新增） | PASS | 与中文「已手动关闭」、英文 turned off manually 一致 |
| 177 | `corpus.chip` | zh（新增） | PASS | 旧代码是 `判定: ${日文标签}`，现在改为全中文。英文 Routed to、日文 振り分け先 对应的都是 routed_corpus，意思相同 |
| 193 | `grounding.passed` | en（新增） | PASS | 与中文「通过确定性核验」一致。{lang} 已传 |
| 209 | `grounding.noteRegenFailed` | ja（新增） | PASS | 与中文「重答失败：{error}」一致，{error} 已传 |
| 225 | `pdf.leadNone` | zh（新增） | PASS | 与旧代码常量 `LEAD_NONE` 意思相同，只改标点。英日两格一致 |

**通过率 15/15。**

### A-2 承诺句全集（p3_4c_productize.md 第 503–542 行，40 行）

判定标准：(a) 新旧语义一致，(b) 三语一致，(c) 没有新增绝对化用语。日文格的改动全部只是括号或冒号改全角；英文格只改了 `about.quota.4` 一格。

| 行 | key | 格 | 判定 | 理由 |
|---|---|---|---|---|
| 503 | byok.hintPublic | zh | PASS | 你→您、点→点击、记在→计入、不占→不占用。未加密、经 Cloudflare、只在内存、不写磁盘和日志，这些要点都在 |
| 504 | byok.hintPublic | ja | PASS | 只改括号 |
| 505 | byok.hintPrivate | zh | PASS | 同 503，仍然不提 Cloudflare |
| 506 | byok.hintPrivate | ja | PASS | 只改括号 |
| 507 | about.byok.2pub | zh | PASS | 「也有→同样有每日上限」，范围不变 |
| 508 | about.byok.2priv | zh | PASS | 措辞书面化 |
| 509 | about.byok.k1 | zh | PASS | localStorage、未加密、两个删除条件都在 |
| 510 | about.byok.k1 | ja | PASS | 只改括号 |
| 511 | about.byok.k2pub | zh | PASS | 只有→仅在；到→到达。仍是请求头、经 Cloudflare |
| 512 | about.byok.k2priv | zh | PASS | 同上，不提 Cloudflare |
| 513 | about.byok.k3 | zh | PASS | 只改标点 |
| 514 | about.byok.k4pub | zh | PASS | 「不能改→不可更改」，意思相同，测试断言同步改了 |
| 515 | about.byok.k4priv | zh | PASS | 仍然不说地址不可改（私有档允许自定义地址） |
| 516 | about.records.1 | zh | PASS | 「100 个字符」仍在 |
| 517 | about.records.1 | ja | PASS | 只改括号 |
| 518 | about.records.2 | zh | PASS | IP、cookie、一年、{days} 都在 |
| 519 | about.records.2 | ja | PASS | 只改括号 |
| 520 | about.records.3 | zh | PASS | 「没有设→未设置自动删除」，存储项不变 |
| 521 | about.records.3 | ja | PASS | 只改括号 |
| 522 | about.records.4 | zh | PASS | OpenAI、最近几轮、所选服务商都在 |
| 523 | about.records.4 | ja | PASS | 只改括号 |
| 524 | about.records.5 | zh | PASS | 「写出的→生成的搜索词」，意思相同 |
| 525 | about.records.5 | ja | PASS | 只改括号 |
| 526 | about.records.6 | zh | PASS | 「解开→解除」，「对它可见」仍在 |
| 527 | about.records.6 | ja | PASS | 只改括号 |
| 528 | about.records.7 | zh | PASS | 「即删除→即可删除」 |
| 529 | about.source.public | zh | PASS | 「这些→上述」：`about.js:85-86` 中这一段紧接在 source.p 之后，指代成立。「任何」是旧句原有的 |
| 530 | notes.scope.p | zh | PASS | 「可能有错→可能存在错误」 |
| 531 | about.quota.reset | zh | PASS | 只改人称，UTC 0 点仍在 |
| 532 | about.quota.2 | zh | PASS | 「任何一个用完→任一额度用完后」，范围不变，还去掉了「任何」 |
| 533 | about.quota.count | zh | PASS | 「算一题→计为一次」，停止和出错仍计入，开始作答前被拒的仍不计入 |
| 534 | about.quota.3 | zh | PASS | 只改标点 |
| 535 | about.quota.4 | zh | PASS | 措辞书面化 |
| 536 | about.quota.4 | en | PASS | "When it runs out…keep asking" 改为 "When the quota runs out…to continue asking"，意思相同 |
| 537 | notes.quota.p | zh | PASS | 「还有→另有」「会暂停到→将暂停至」 |
| 538 | notes.byok.p | zh | PASS | 「这样提问→使用自己的 key 提问」，指代更明确 |
| 539 | about.what.p | zh | PASS | 只改标点 |
| 540 | about.source.p | zh | PASS | 同样本 81 |
| 541 | model.warning | zh | PASS | 「还没有→尚未」 |
| 542 | model.warningOwnKey | zh | PASS | 同样本 17 |

**通过率 40/40。**

### (c) 绝对化用语扫描

我逐格比较了新旧两版里这些词的出现次数：绝不 / 完全 / 保证 / 任何 / 所有 / 均 / 一切 / never / always / every / any / 必ず / すべて / 決して。

- 新增的命中只有 `scope.title`「均」、`grounding.title`「均 / every / すべて」（只是描述检查内容，旧代码原句是「是否都在」）、`pdf.hintNone`「任何」（旧句是「没有一页」）、`flag.placeholder` 英文 "any errors"。
- 都不是对访客的新承诺。`about.quota.2` 反而去掉了一个「任何」。
- notices.js 的新增行里没有命中。

### (d) 承诺句对照服务端代码复核（8 条）

| 承诺句 | 核实位置 | 结论 |
|---|---|---|
| 每日 UTC 0 点重置，按设备时区显示（about.quota.reset、quota.rules） | `server/quota.py:308-315`（`_day`、`_reset_at` 按 UTC 取下一个 0 点）；`webchat/js/notices.js:11-15`（`fmtTime` 用本地 `getHours`） | 属实 |
| 使用自己的 key 提问不占用免费额度 | `server/quota.py:420`（`if st.byok or not metered: return`，在扣免费额度之前） | 属实 |
| 问题开头最多 100 个字符写入日志；⚑ 备注开头也写入日志 | `server/router.py:543/912/1322/1410`（`question[:100]`）；`router.py:1322`（`note[:120]`） | 属实 |
| cookie 有效期一年；计数保留约 14 天 | `server/quota.py:79`（`visitor_cookie_max_age_s = 31_536_000`）、`auth.py:503`；`quota.py:88`（`quota_retention_days = 14`），与 `i18n.js` 的 `RETENTION_DAYS = 14` 一致 | 属实 |
| 公开档接口地址由本站预设，不可更改 | `server/instance.py:160`（400 `custom_base_not_allowed`） | 属实 |
| 开始作答前被拒绝的不计入，之后的计入 | `server/quota.py:623-627`（`refund = None if st.answered else st.taken`，然后 `untake`） | 属实 |
| 同一 IP 另有合计上限 | `server/quota.py:56`、`422`（`quota_free_per_ip_day = 50`，计入 limits） | 属实 |
| 徽标「剩余 N / 每日上限」 | `server/quota.py:337-348`：N = min(IP 剩余, 访客剩余)，分母是 `quota_free_per_day` | 属实（生产环境由中间件 `auth.py:340` 给每个请求分配 visitor） |

## 任务 B：代码与界面审查

### 状态逻辑核对结论（未发现问题）

- **研读包 dossier**（`webchat/js/dossier.js`）：`attached === true`、`forced_off`、`auto:paused`、其余返回 null，这几个分支与 HEAD 完全相同。`dossier.attached` 的 n、chars、reason、sha 四个占位符都传了。title 仍然只在真正附上时设置。
- **确定性核验 grounding**（`webchat/js/grounding.js:20-45`）：null 分支（附上时显示中性徽标，否则 null）、ok 和 regenerated 分支、regenerate_error 的 interrupted / budget / 其他字符串 / 空字符串几种情况，分支顺序与 HEAD 相同。所有 `t()` 的占位符（reasons、lang、note、error）都传全了。
- **画面页 pdf**（`webchat/js/pdfpages.js:17-18, 37-56`）：未知规则（R9）只显示「规则 R9」和通用提示，不编造解释。`hasOwnProperty` 防住了 `toString`、`__proto__` 这类原型链键，比旧写法 `PDF_RULE_HINT[rule]` 更稳。`pdf_pages.test.mjs` 仍断言 R9 没有说明。规则文案与 `server/pdf_trigger.py:97-106、155-185` 的判据一致。
- **库判定 corpus**（`webchat/js/render.js:15-17`）：同样用 `hasOwnProperty` 防护。未知值和 null 仍然不渲染。
- **`t()` 本身**（`webchat/js/i18n.js:705-711`）：用函数做替换，一次完成，不会把 `$&` 或参数里的 `{x}` 当成占位符二次替换。显示走 textContent，没有注入面。
- **静态文字**：`index.html` 新加的 `data-i18n-aria-label` 已由 `applyStatic`（`i18n.js:758`）支持。`#send`、`#web-opt` 的 title 由 `app.js:58`、`app.js:404` 按语言设置。
- **<内部域名>**：`webchat/` 全目录和 CHANGES.md 里都没有出现。`docs/assets/screenshots/qa-en-light.png` 我看过：徽标是 "Free questions left today: 9/10 · resets at 09:00"，画面里也没有 <内部域名>。

### 高

无。

### 中

**中 1：前端自己生成的中文原因，英文和日文界面会原样显示**
- 位置：`webchat/js/grounding.js:55`，`{ ok: false, reasons: ["首轮判定未收到"] }`。
- 问题：这个原因不是服务端下发的。重答中途断流、又没收到首轮判定时，`interruptedGrounding` 会生成它，它会写进存档，再经 `reasonsText` 显示到徽标上。在私有档英文或日文界面里就会冒出这句中文。`PRIVATE_RICH_ASKS`（`tests/fixtures/webchat_ui_probe.py`）没有覆盖 interrupted 这条路径，所以没测出来。
- 改法：
  1. 存一个与语言无关的哨兵值，比如 `reasons: []` 加 `missing_first: true`，或者存保留 code `"__first_verdict_missing__"`。
  2. 在 `reasonsText` 里识别它，改成 `t("grounding.reasonFirstMissing")`，并补三语文案。
  3. 旧存档里已有的「首轮判定未收到」也映射到同一个 key，保证兼容。
  4. 在 `PRIVATE_RICH_ASKS` 里加一题 interrupted。

**中 2：日文格还剩半角括号，而且测试正则漏掉了**
- 位置：`webchat/js/i18n.js:202`（`notes.quota.reset` 日文 `" (毎日 {time} にリセット)"`）和 `i18n.js:380`（`about.quota.reset` 日文 `" (毎日 {time} にリセット。…UTC 0 時に相当します)"`，这是承诺 key）。
- 问题：这违反了本轮自己定的「日文格括号用全角」。`webchat/tests/i18n.test.mjs:333` 的正则 `/[\u3040-\u30ff\u4e00-\u9fff] ?\([^)]*\)/` 要求括号前面是 CJK 字符，这两格以空格开头，所以漏过了。
- 改法：
  1. 两格改为 `"（毎日 {time} にリセット）"` 和 `"（毎日 {time} にリセット。端末のタイムゾーンで表示しており、UTC 0 時に相当します）"`，去掉前导空格。
  2. 重算 `PROMISE_SHA_JA`，并在 p3_4c 末节补登这一行。
  3. 正则改为检查括号里面有没有 CJK：`/\([^)]*[\u3040-\u30ff\u4e00-\u9fff][^)]*\)/`。

### 低

1. **英文格比中日两格少说了一点。**
   - `i18n.js:676-683`：`pdf.rule.R2`、`R3` 的英文没有触发词示例，R1 只举了 "visit"。
   - `i18n.js:666-667`：`pdf.hint` 的英文丢了答案里的字面标记「画面目視判読」，英文用户对不上答案里出现的日文出处标记。
   - 原因是「英文格禁止 CJK」的测试。建议给这两个字面标记加白名单，或者在 CHANGES 里写明这是有意取舍。
2. **时区说法三处不统一。**
   - `quota.rules` 中文（`i18n.js:212`）写的是「您所在时区」，`about.quota.reset` 中文是「您设备的时区」，日文是「端末のタイムゾーン」。`fmtTime` 用的是设备时区，建议中文统一为「设备的时区」。
   - 另外，自带 key 时徽标不显示时刻，但 title 仍在说「徽标显示的是…时刻」。影响很小，可以接受，或者 BYOK 时换一个 title。
3. **`quota.rules` 带了事实陈述（UTC 0 点）却不在 `PROMISE_KEYS` 里**（`webchat/tests/i18n.test.mjs:138-143`）。建议加进去，让它受指纹保护。
4. **私有档日文浏览器测试的检测很弱。** `tests/test_webchat_i18n_browser.py:999` 的 `_ZH_ONLY` 只是一组简体字，「标准」「两者」「规则」「画面页附图」「重答中断」都不会命中。实际风险由 node 测试「日文格真的译过」在文案表层面兜住，但浏览器层这道闸基本是摆设。建议私有档也用公开档那条 `_foreign_cells(table, d)`。
5. **测试标题说得比实际检查多。** `webchat/tests/i18n.test.mjs:320` 的标题写「旧句真的是改前的原文」，但实际只断言了 `old !== new`。我另外核对过，79 条原有 key 的 old 都与 HEAD 一致，所以这次没有出错，只是测试没有防住以后的偏差。建议把 old 和一份冻结快照比对，或者改标题。
6. **留痕文档有两处要补。**
   - `.work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md:139` 仍写旧徽标「今日免费 N/10 题」。
   - 同文件第 544 行引用的 `.work/12_content_polish/evidence/copy_longtail/step_copy_audit.md` 目前不存在，应把本审查存进这个文件。
7. **CHANGES.md 的生成脚本没有存档。** `.work/12_content_polish/evidence/copy_longtail/CHANGES.md:3` 写的是「`/tmp` 下的脚本」，不能复跑，不符合「实测附命令」。建议把脚本放进同一目录，并写上运行命令。
8. **措辞可选优化**：`about.source.p` 中文（`i18n.js:351`）的「由 CDISC 公开发布的…整理而成」，可以改成「根据 CDISC 公开发布的…整理而成」，避免被读成「由 CDISC 整理」，与免责声明的口径更稳。改它要重算 `PROMISE_SHA`，所以不强求。
9. **测试改动的评估**：
   - 改动都是跟着文案变化，没有发现被削弱的断言。
   - 否定断言反而放宽成了正则（`/填[入写]…/`、`/不能改|不可更改/`、`/太频繁|过于频繁/`），新旧两种说法都会拦下，是加强。
   - `zh_pre_3_4c.json` 从 75 条减到 41 条，门槛从 `>= 75` 改为 `>= 40`。移出的 34 条都由 `!(k in pinned)` 和 109 条逐句登记接住，`unaccounted` 检查也还在，所以不算削弱。

### 不阻塞、只备注

`ask_compare` 一次按多题计数（`server/quota.py:443-449`），而 `about.quota.count` 写的是「每道问题…计为一次」。这在旧句里就是这样，且 webchat 不走 compare，不属于本轮改动。

## 跑过的命令

```bash
cd <repo>
node --test webchat/tests/*.test.mjs                       # tests 163, pass 163, fail 0
.venv/bin/python -m pytest -q -o addopts="" -rs tests/test_webchat_i18n_browser.py \
  tests/test_webchat_stream_render.py tests/test_model_switching.py   # 190 passed
git diff HEAD -- webchat/ tests/
# 抽样: CHANGES.md 第二节按数据行等距抽 15 行
awk 'NR>=99 && NR<349 && /^\| `/{n++; if(n%16==1 && n<=225) print n": "$0}' .work/12_content_polish/evidence/copy_longtail/CHANGES.md
# 新旧文案表逐格比对 (245 格) / 登记表 old 核对 / 承诺句 40 格对齐 / 标点与语言串格扫描 / 绝对化用语差分
git show HEAD:webchat/js/i18n.js > /tmp/critic_cmp/i18n_old.mjs; cp webchat/js/i18n.js /tmp/critic_cmp/i18n_new.mjs
node /tmp/critic_cmp/cmp.mjs webchat/tests/zh_reworded_2026_12_18.json webchat/tests/zh_pre_3_4c.json
node /tmp/critic_cmp/pk.mjs .work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md
node /tmp/critic_cmp/scan.mjs; node /tmp/critic_cmp/abs.mjs
# 写死在代码里的 CJK 字串扫描 (排除注释、i18n.js 与 notices.js 的三语表)
for f in webchat/app.js webchat/js/*.js; do grep -nP '["`\x27][^"`\x27]*[\x{3040}-\x{30ff}\x{4e00}-\x{9fff}]' "$f"; done
grep -rn itms webchat .work/12_content_polish/evidence/copy_longtail/CHANGES.md
grep -n 'question\[:100\]' server/router.py; grep -n '_reset_at\|st.byok or not metered\|refund' server/quota.py
```

（`/tmp/critic_cmp/*.mjs` 是本次审查用的一次性比对脚本，不在仓库里。要复跑的话，按上面的生成方式从 `git show HEAD:webchat/js/i18n.js` 和工作区副本重建。）

## 判定依据

- 本审查按 THOROUGH 模式进行，没有升级到 ADVERSARIAL：没有 CRITICAL，MAJOR 级（中）只有 2 条，也没有看到系统性问题。
- Realist Check：
  - 中 1 只在「重答中途断流，且首轮判定也没收到」这种少见路径、并且只在私有档英日界面出现，所以定为中，不是高。
  - 中 2 是没改到位的标点，加上测试闸的漏洞，不影响语义，修起来很快，所以也定为中。
- 修完中 1 和中 2 之后可以升为 PASS。低 6（把本报告存成 `step_copy_audit.md`）建议一并完成。

## 待确认问题（不计分）

- 公开档上线后，如果关闭 `quota_free_web_enabled` 以外的开关，`quota.rules` 里的说法是否还要随之调整？本次没有读线上 `.env`。
- 私有档 `dossier.attached` 里的 `{reason}`（例如 `auto:mapping`）是服务端内部码，三语界面都原样显示。这算界面字还是内部码，需要主人定。

---

## 撰写方处理 (2026-12-18)

| 编号 | 处理 |
|---|---|
| 中 1 | 已修。中文格沿用原句「首轮判定未收到」(私有档中文零变化); `grounding.js` 合成原因改存语言无关的码 `first_verdict_missing` (`FIRST_VERDICT_MISSING`), `reasonsText` 显示时译成 `grounding.reasonFirstMissing` (三语); 旧存档里的「首轮判定未收到」同样映射。新增 node 测试「前端合成的「首轮判定未收到」…」逐语言断言 (含旧存档)。中断路径未加进 `PRIVATE_RICH_ASKS` (浏览器层), 由 node 测试覆盖。 |
| 中 2 | 已修。`notes.quota.reset`、`about.quota.reset` 日文格改全角括号、去前导空格; 日文括号正则改为「括号内含 CJK」; `finalize.py` 重算 `PROMISE_SHA_JA` 并在 p3_4c 末节补登。 |
| 低 1 | 不改, 有意取舍: 英文格禁 CJK 的测试保留; `pdf.hint` 英文写 “… p.NN”, R2/R3 的触发词是日文词, 英文界面不举例。记入 retro 缺口。 |
| 低 2 | 已修。`quota.rules` 中文「您所在时区」→「您设备所在时区」, 英文 "your time zone" → "your device's time zone", 与 `about.quota.reset` 口径一致。自带 key 时 title 仍提徽标时刻: 不改 (影响小)。 |
| 低 3 | 已修。`quota.rules` 加入 `PROMISE_KEYS`, 指纹重算, p3_4c 末节登记 3 行 (UTC 0 点重置的依据: `server/quota.py:308-315`, 见上文 (d))。 |
| 低 4 | 已修。私有档日文浏览器测试加 `_foreign_cells` 逐句比对; 自证测试加「中文界面至少报出 20 条」。 |
| 低 5 | 已修 (改标题): 测试标题改为「旧句与新句不同 (旧句与 HEAD 逐字核对见本文件)」。 |
| 低 6 | 已修。p3_4c 第 139 行徽标改注新说法; 本报告已存为本文件。 |
| 低 7 | 已修。脚本存进 `scripts/` 并附 `scripts/README.md` 复跑命令 (改前文案表由 `git show e62353e:webchat/js/i18n.js` 重建, 已核对与当时的 tables.json 逐格相同)。 |
| 低 8 | 不改: 承诺句, 改动需重算指纹且原句非本轮引入; 交主人定。 |
| 低 9 | 无需处理。 |
| 待确认 2 | `dossier.attached` 的 `{reason}` (如 `auto:mapping`) 为服务端内部码, 列入「需要主人拍板」。 |

---

## 确认复核 (同一审查方 `oh-my-claudecode:critic`, 2026-12-18; 原文, 仅仓库路径以 `<repo>` 代替)

**VERDICT: PASS**

## 复核结论

两条中级（中 1、中 2）和五条低级（低 2/3、4、5/6/7）都已修好。上次报告里其余结论不变。

复核范围：提交 069a432、7a3ed35，以及工作区里还没提交的 `webchat/js/i18n.js` 和 `webchat/tests/grounding.test.mjs` 各一处改动。

## 逐项结论

| 项 | 判定 | 依据 |
|---|---|---|
| 中 1：前端生成的中文原因 | PASS | 见下方第 1 节 |
| 中 2：日文半角括号 | PASS | 见下方第 2 节 |
| 低 2/3：`quota.rules` 承诺文本 | PASS | 见下方第 3 节 |
| 低 4：私有档日文浏览器测试 | PASS | 见下方第 4 节 |
| 低 5/6/7：留痕与脚本 | PASS | 见下方第 5 节 |

### 1. 中 1：前端生成的中文原因

- **存码，显示时再翻译。** `webchat/js/grounding.js:16-17` 定义了码 `"first_verdict_missing"`；第 61 行 `interruptedGrounding` 存的是这个码；第 19-24 行 `reasonsText` 把这个码和旧存档里的「首轮判定未收到」都换成 `t("grounding.reasonFirstMissing")`。
- **私有档中文界面不变。** 中文格沿用原句「首轮判定未收到」，界面上没有任何变化。英文是 "first-round verdict not received"，日文是「初回の判定を受信できず」。
- **测试覆盖到了。** 新测试对新码和旧存档两种形状、中英日三种语言都做了断言。
- **`test_grounding_payload_keys_match_the_frontend_shape_constant` 不受影响。** 这条测试只比对 `GROUNDING_KEYS` 的键名（`tests/test_router_dossier_gate.py:397-409`），而键名没有动。`server/` 和 `tests/` 里也都没有引用这句中文或这个码。
- **⚑ 存档行现在记码而不是中文，这可以接受。**
  - 这一行是给维护者看的内部记录，不显示在界面上。
  - 码与语言无关、含义明确，比按当前界面语言记录更稳。
  - 代价是旧记录写中文、新记录写码，两者并存。码的名字一看就懂，不影响排查。

### 2. 中 2：日文半角括号

- 两格都已改成全角括号，前导空格也去掉了：`webchat/js/i18n.js:202`（`notes.quota.reset`）和 `i18n.js:380`（`about.quota.reset`）。
- 新正则在 `webchat/tests/i18n.test.mjs:335`。我用它自测：旧写法 `" (毎日 {time} にリセット)"` 能被拦下；纯英文的 `"GitHub (hakupao)"` 不会被误拦。
- `about.quota.reset` 是承诺句，改动后 `PROMISE_SHA_JA` 已同步更新，node 测试通过。

### 3. 低 2/3：`quota.rules` 承诺文本

- **措辞已统一。** 中文是「您设备所在时区」（`i18n.js:212`），英文是 "your device's time zone"，日文是「端末のタイムゾーン」，三语一致。
- **说法与代码一致。**
  - UTC 0 点重置：对应 `server/quota.py:308-315`，`_day` 和 `_reset_at` 按 UTC 日计，重置点是下一个 UTC 0 点。
  - 按设备时区显示：对应 `webchat/js/notices.js:11-15`，`fmtTime` 用浏览器本地的 `getHours`，也就是设备时区。
- **已纳入承诺保护。** `quota.rules` 已加入 `PROMISE_KEYS`（`i18n.test.mjs:144`），指纹已重算。p3_4c_productize.md 第 544-546 行补登了三语。

### 4. 低 4：私有档日文浏览器测试

- 私有档日文测试现在也用 `_foreign_cells` 逐句比对文案表（`tests/test_webchat_i18n_browser.py:1027`）。
- 配套的自证测试要求在中文界面上至少报出 20 处（同文件第 1030-1035 行），证明这道检查真能抓到中文残留。

### 5. 低 5/6/7：留痕与脚本

- **测试标题已改准。** 现在写的是「旧句与新句不同」，并注明逐字核对见 step_copy_audit.md（`i18n.test.mjs:321`）。
- **p3_4c 第 139 行已补注新徽标说法**，并写明语义不变。
- **脚本已存档。** `.work/12_content_polish/evidence/copy_longtail/scripts/` 下有 `apply.py`、`changes.py`、`changes_md.py`、`dump_red.py`、`finalize.py` 和 `README.md`。

## 跑过的命令

```bash
cd <repo>
git diff e62353e -- webchat/js/grounding.js; git diff HEAD -- webchat/js/i18n.js webchat/tests/grounding.test.mjs
node --test webchat/tests/*.test.mjs        # tests 164, pass 164, fail 0
.venv/bin/python -m pytest -q -o addopts="" tests/test_webchat_i18n_browser.py -k private_tier tests/test_router_dossier_gate.py   # 7 passed, 126 deselected
.venv/bin/python -m pytest -q -o addopts="" tests/test_router_dossier_gate.py   # 22 passed
node -e 'const r=/\([^)]*[\u3040-\u30ff\u4e00-\u9fff][^)]*\)/; console.log(r.test(" (毎日 {time} にリセット)"), r.test("GitHub (hakupao)"))'   # true false
git grep -n '首轮判定未收到\|first_verdict_missing' -- server tests   # 无命中
```

**注意：** 协调方给的那条 pytest 命令里，`-k private_tier` 对两个文件都生效，会把 `test_router_dossier_gate.py` 整个跳过。所以我单独又跑了一次，22 条全部通过。

## 提交前的小提醒（不影响结论）

工作区里的两处小改（`webchat/js/i18n.js`、`webchat/tests/grounding.test.mjs`）和 `step_copy_audit.md` 还没提交。`i18n.js` 属于运行时路径，推上 main 就会触发部署，提交前请按惯例确认路径过滤和 Actions 状态。
