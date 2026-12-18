# 第二轮改动独立审查 (2026-12-18)

> 审查方: `oh-my-claudecode:code-reviewer` (独立 session, 只读; 与第一轮的 verifier / critic 不同 subagent_type)。以下为原文, 仅仓库路径以 `<repo>` 代替。撰写方处理见文末。

---

**VERDICT: PASS 有条件**。审查中没有发现经核实的「高」级问题。条件只有一条：R1 的 CI 改动还没在 runner 镜像里真正跑过一次。工作流只在 main 上执行，第一次跑就是 push 之后。它出错时是拦下部署 (fail-closed)，不会带病上线，但会挡住所有部署。建议 push 前先在 `docker.gitea.com/runner-images:ubuntu-latest` 里把「测试」步的脚本跑一遍。

| # | 结论 | 文件:行 | 理由 / 建议 |
|---|---|---|---|
| 1 R1 CI | PASS | `.gitea/workflows/sdtm-rag.yml:68-85` | **没变的部分**: `git diff` 只动了「测试」这一步。on / paths / workflow_dispatch inputs、job 的 if、`deploy_public` 和部署相关的开关都没变。<br>**判失败逻辑**: 我在 /tmp 用真实的跳过原因构造了用例实测: `-q -rs` 输出的跳过行顶格以 `SKIPPED [n] …` 开头，长原因不截断。importorskip 的原因含 "playwright"，launch 失败的原因含 "chromium/chrome"，都能被 grep 命中；local_data 的跳过不命中。命中时 grep 返回 0，于是 `exit 1`；没命中时返回 1，if 不成立，不会误判。<br>**pipefail**: 有了它，pytest 自身失败也不会被 tee 吞掉。<br>**参数**: playwright 1.66.0 的 `install --help` 里确实有 `--with-deps` 和 `--only-shell`。<br>**安装失败**: 在 `-e` 下这一步直接失败，等于拦下。<br>**测试集**: 浏览器测试没有 slow 标记，会在 `-m "not slow"` 下真跑。 |
| 1a | 中 (风险，不是缺陷) | 同上 :79 | 没看到在 runner 镜像里跑过的证据。CHANGES 和 evidence 里都没有安装耗时；PLAN 的 R1 要求「安装超过约 2 分钟要说明并建议缓存」，也没落实。建议在 runner 镜像里跑一次，记下耗时；耗时长就考虑缓存 `~/.cache/ms-playwright`。 |
| 1b | 低 | `tests/test_workflow_conditions.py:522-529` | 守卫只查到 `"exit 1"`、`"set -o pipefail"` 这两个字串在脚本里，没钉住 grep 的正则和 `\| tee`。如果有人把正则改成永远匹配不到，或者删掉 tee，测试照样过。建议直接断言那条 grep 行原文和 `\| tee /tmp/pytest_ci.txt` 都在。 |
| 2 R2 服务端改为下发 code | PASS | `server/dossier_gate.py:138-146,308-319`<br>`server/router.py:532,824,1391`<br>`server/providers.py:200` | `reason_codes` 和 `reasons` 同序、一一对应，有测试钉住。<br>三个空问题入口都改成了 `ServiceRefusal`。我实测 `/api/ask` 和 `/api/ask_stream` 都返回 `{"code":"question_empty",…}`。<br>`model_not_allowed` 带了 `allowed`。<br>其他消费方: `ui/streamlit_app.py` 只做 `raise_for_status`；eval/ 和 scripts/ 里没有对旧字串的依赖。`p2_seam_characterization.json` 里没有 422 或空问题的样本，不受影响。 |
| 2a | PASS | `webchat/js/grounding.js:14-89`<br>`webchat/app.js:216`<br>`webchat/js/render.js:167,199-212` | **老存档兼容**: 没有 `reason_codes` 时退回原来的 reasons 原句；reasons 是数组的老形态也照收 (`Array.isArray`)；regenerate 事件的老形态 `{reasons}` 被包成 `{reasons}`；first 为 null 时显示「原因未知」，和改动前一致。<br>**占位符**: count、oids、observed、expected 都传了。`t()` 用函数做替换，单遍、不二次展开。<br>**XSS**: 所有输出都走 textContent。 |
| 2b | PASS | `webchat/js/notices.js:99-116`<br>`webchat/js/dossier.js:20-29` | 两处都用了 hasOwnProperty；不认识的 code 走兜底句并带上 code，不再显示服务端的 message。变异验证: 去掉 notices 的 hasOwnProperty，或把 dossier 改回原值，node 测试都会失败。 |
| 2c | 低 | `webchat/js/grounding.js:31` | grounding 这边的原型链键没有测试。我把 hasOwnProperty 换成 `REASON_TEXT[code]` 后，166 条测试全过，`{code:"toString"}` 会显示成 `[object Object]` 之类。实现本身是对的。建议照 dossier 的写法补一条 `reasonCodeText({code:"toString"})`。 |
| 2d | 低 | `tests/test_ask_stream.py:57` | 空问题的测试只断言状态码 422，没钉住 `detail.code == "question_empty"`；`/api/ask_compare` 这个入口没有测试。 |
| 2e | 低 | `server/dossier_gate.py:131,140` | `GateResult` 是 `frozen=True`，现在里面有一个元素为 dict 的 tuple，一旦对它 `hash()` 就会 TypeError。目前没有地方这样用，只是提示一下。 |
| 3 R3 登录页 | PASS | `server/auth.py:578-623,634-655` | **规则**: 和 `pickLang` 一致 (zh* → 中文，ja* → 日文，其余 → 英文，空 → 中文)，有源码对钉测试。<br>**Accept-Language 解析**: q 能解析，q=0、`*`、畸形 q (按 0 处理，nan 也被丢弃) 都会被忽略。<br>**HTML 转义**: 所有插值都做了 escape；`lang` 只能来自白名单。<br>**Vary**: 200、401、429 三种响应都带 `Vary: Accept-Language`。<br>**原有安全行为**: `_safe_next` 防 open redirect 和节流逻辑都没动，test_phase3_security 通过。 |
| 3a | 低 | `server/auth.py:616` | 默认参数是 `lang="zh"`，但 `.get()` 的兜底是 `"en"`，两者不一致。走不到这条路径，属于整洁问题。另外 q 键是按大小写敏感匹配的 (RFC 要求不敏感)，影响可以忽略。 |
| 4 R4/R5 文案 | PASS | `webchat/js/i18n.js:314-316,354-356,600-608,666-677` | **`about.source.p`**: 三语的主语都改成 sdtm-pedia 项目，和 `DISCLAIMER.md` 里「independent … NOT an official CDISC product」一致，没有新增承诺。<br>**`quota.rulesByok`**: 依据 `server/quota.py:420` 的 `if st.byok or not metered: return`。它只说「不占用免费额度」，没说不限流 (限流在 :400-407，仍然适用)，表述准确。<br>**新增 key**: 三语齐全，标点合规 (中文全角、日文括号和冒号全角、英文半角)。<br>**承诺指纹**: `PROMISE_KEYS` 加了 `quota.rulesByok`，两个指纹已重算，和 `p3_4c_productize.md` 末节的逐句表同步 (三语都列了)。 |
| 4a | 低 | `webchat/js/i18n.js:672` | 语言不一致这条原因里，`{observed}` 和 `{expected}` 显示的是原始代码 (ja、en)，没有翻成语言名。可以接受，记一笔。 |
| 5 R6 类名 | PASS | `webchat/js/render.js:386-387`<br>`webchat/style.css:474` | 全仓 grep 过，`.empty` 只剩空状态页 (`render.js:88`、`style.css:261-397`) 和 node 测试在用；没有地方用 `.pdf-attach.empty` 选择器，也没有 JS 按 `.empty` 查询或删除元素。修前修后的证据 `gap/before.json` 和 `after.json` 显示间距从 120px 变成 8px。新测试同时断言类名、`marginTop == 8px` 和间距 ≤ 12，改回 `empty` 一定会失败，能拦住回归。 |
| 6 测试质量 | PASS (另见 1b、2c、2d) | — | **被改的断言是跟着行为改的，不算削弱**: `test_private_unknown_model_*` 从「字串」改为「code + allowed」，比原来更严；notices 测试改成兜底句并补了 toString、无 code 两种情况；dossier 测试的期望值改成译文。<br>**断言用的数据有独立来源，不是拿实现测实现**: browser 探针用服务端同形的中文 reasons，再断言英文界面没有中日文、能看到具体英文句；`test_frontend_reason_codes` 从服务端源码里抽取挂上原因，和前端对钉。 |
| 7 红线 | PASS (有限) | 整个 diff 和新文件 | grep 过 diff 和新增的测试，没有以 itms 开头的域名、密钥或口令字面量；样本都是合成数据 (X1、ITEM_Z9、FORM_Q)。<br>**未完成**: `scripts/oidscan_evidence.py` 没跑成。这个 worktree 里没有 `data/study/st01/catalog.json`，脚本按 fail-closed 拒绝给结论，所以 OID 闸要靠提交时的 pre-commit 在有数据的 clone 里把关。截图 (png) 我没有逐张看。 |

**跑过的命令**
```bash
cd <repo>
node --test webchat/tests/*.test.mjs                                   # 166 pass / 0 fail
.venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider tests/test_dossier_gate.py tests/test_router_dossier_gate.py tests/test_p2_l3_instance.py tests/test_login_i18n.py tests/test_phase3_security.py tests/test_workflow_conditions.py tests/test_frontend_reason_codes.py tests/test_dm2_e2e_run.py   # 364 passed
.venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider tests/test_webchat_i18n_browser.py -rs   # 115 passed
.venv/bin/python -m playwright install --help | grep -n "only-shell\|with-deps"   # 1.66.0 两个参数都有
# 跳过检测 grep 语义: 在 /tmp/rv_skip 构造 importorskip / chromium 失败 / local_data 三种跳过, 管道接 tee 后 grep -> 前两条命中, rc=0
# 空问题 422: .venv/bin/python /tmp/rv_empty_q.py -> 两个入口都返回 {"code":"question_empty",...}
# 变异 (在 /tmp/rv_mut/webchat 副本里改): 去掉 reason_codes 分支 -> 1 fail; 去掉 notices 的 hasOwnProperty -> 1 fail; 去掉 dossierReasonText -> 2 fail; 去掉 grounding 的 hasOwnProperty -> 0 fail (见 2c)
.venv/bin/python scripts/oidscan_evidence.py <改动文件>   # ABORT: 这个 worktree 没有 catalog, 未出结论
```

---

## 撰写方处理 (2026-12-18)

| 编号 | 处理 |
|---|---|
| 1a | 未能在 runner 镜像里实跑: 开发机没有 docker, runner 在 mini VM 上。本机实测替代: `PLAYWRIGHT_BROWSERS_PATH=/tmp/pw_time .venv/bin/python -m playwright install chromium` 全新下载 chromium + headless shell 用时 42.6 s (约 240 MB; CI 只下 headless shell, 约 103 MB); Linux 侧 `--with-deps` 的 apt 依赖未实测。浏览器测试使全量 pytest 多约 46 s (149.98 s → 195.96 s)。工作流里已打印安装耗时; 上线前建议在 runner 镜像先跑一次「测试」步 (或第一次 push 后看这行耗时), 超过 ~2 分钟再加 `~/.cache/ms-playwright` 缓存。列入 REPORT「上线注意」。 |
| 1b | 已修: 守卫断言 `\| tee /tmp/pytest_ci.txt` 那行与 grep 判定行原文都在。 |
| 2c | 已修: `reasonCodeText({code:"toString"})` / `reasonCodeText(null)` 断言兜底句; 变异验证 (把 hasOwnProperty 换成 `REASON_TEXT[code] \|\| null`) → grounding 测试 1 fail, 还原后 0 fail。 |
| 2d | 已修 (流式入口): `test_ask_stream_empty_question_422` 断言 `detail.code == "question_empty"`。`/api/ask_compare` 不在 webchat 路径上, 未补测试。 |
| 2e | 不改 (无 hash 用法), 记录。 |
| 3a | 已修: 兜底改为与默认值一致的 zh; q 参数名大小写不敏感 + 测试用例。 |
| 4a | 接受: 语言代码 (ja / en / zh) 原样显示, 与改前中文句一致。 |
| 7 | OID 闸: 提交时 pre-commit 在临时软链本机真实数据下扫描 (见提交输出)。 |
