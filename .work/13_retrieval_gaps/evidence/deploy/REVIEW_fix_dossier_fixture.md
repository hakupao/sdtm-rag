<!-- 规则 D 独立审查原文 (审查方 subagent_type = verifier, model = opus, 2026-12-22, 提交之前; 写改动的是另一类 agent / 另一 session)。
任务书: 同目录 review_fix_prompt.md (只给了 diff、CI 失败日志节选、复跑命令, 没有给写改动一方的结论)。存档时没有改动正文。
说明: 协调方要求「提交之前审」同时要求「对新的头提交跑 CI 同款全量」; 提交之前还没有新的头提交, 所以审查者是在 HEAD 53cb573 的干净克隆里打上待审 diff 跑的 (树与之后的提交相同; 提交后另核对 `git diff 53cb573 <新提交>` 就是这一行)。 -->

**结论：PASS。没有必须在提交前改的问题。** 置信度：高。阻塞项：0。

一处需留意：只改 `tests/` 的提交，push 后不会触发 CI。想拿到真正的绿色 CI，要另外手动派发（见「其他发现」）。

| 检查 | 结果 | 关键输出 |
|---|---|---|
| 改动范围 | 通过 | 1 个文件，1 增 1 删，与待审 diff 逐字一致 |
| 未打 diff 时的 3 条测试 | 重现 CI 失败 | `3 failed` |
| 打 diff 后的 3 条测试 | 通过 | `3 passed` |
| 接线变异（15 种） | 全部被抓到 | 没有一种 3 条全绿 |
| CI 同款全量（无本机数据） | 通过 | `4053 passed, 59 skipped, 3 deselected`，退出码 0 |
| ruff（改动文件，克隆内） | 通过 | `All checks passed!` |
| mypy、镜像构建 | 未跑 | 任务书没有要求，改动只涉及测试夹具 |

**环境说明**
- 克隆的 HEAD 是 `53cb57395ab933566a8e59cc4381c62dcf63065a`。
- 实验开始前和全量运行开始前各查过一次，`data/study`、`data/chroma`、`.env` 都不存在。
- 在克隆目录里 `import server` 得到 `<临时目录>/clone/server/__init__.py`。未打 diff 的失败信息里，数据目录也指向克隆。所以被测的是克隆里的代码，不是主检出的。
- 知识库换成软链后，克隆里不带参数的 `git status` 会报 `expected submodule path 'vendor/sdtm-pedia' not to be a symbolic link`。因此克隆里的 git 核对都加了 `--ignore-submodules=all`。这个软链是任务书规定的，也是克隆与 HEAD 之间除待审 diff 外唯一的人为差异。

---

## 一、改动的范围

**命令**（主检出，只读）
```
git --no-optional-locks status --short
git --no-optional-locks diff HEAD --stat
git --no-optional-locks diff HEAD | diff - <临时目录>/fix_dossier_fixture.diff
git --no-optional-locks diff --cached --stat
```

**关键输出**
```
 M tests/test_retrieval_gap_levers.py
 tests/test_retrieval_gap_levers.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)

-            "federation_enabled": False, "study_lookup_enabled": False, **overrides})
+            "federation_enabled": False, "study_lookup_enabled": False, "dossier_enabled": False, **overrides})
```
与待审 diff 文件比较没有差异。暂存区为空。

**判断：已证实。** 已跟踪文件的未提交改动只有这一处，内容就是在 `boot` 夹具里加了一项 `"dossier_enabled": False`，没有别的已跟踪文件被改。另有两项未跟踪内容在 `.work/13_retrieval_gaps/evidence/` 下，我没有读。

---

## 二、这 3 条测试还测不测得到接线

**做法**：用脚本对克隆里的 `server/main.py` 第 213、214 行做精确替换，替换前断言原文恰好出现一次。每次变异只跑这 3 条，跑完立刻还原，并断言克隆的 diff 与待审 diff 逐字相同。每次运行的命令：
```
<主检出>/.venv/bin/python -m pytest <3 条测试的 id> -q -o addopts= -rA -p no:cacheprovider -W ignore
```

**记号**
- 甲 = `spec_seat_by_ask`，乙 = `generic_var_usage_inject`
- T1 = `test_prod_engine_receives_both_levers_on_by_default`（甲开、乙开）
- T2 = `test_prod_engine_receives_each_lever_off_independently`（甲关、乙开）
- T3 = `test_prod_engine_receives_the_other_lever_off_independently`（甲开、乙关）

**任务书要求的 6 种**

| 变异 | 变红的测试 | 失败信息 |
|---|---|---|
| 对照（不变异） | 无，`3 passed` | 无 |
| 甲写死 `True` | T2 | `assert (True is False)` |
| 甲写死 `False` | T1、T3 | 两条都是 `assert (False is True)` |
| 甲整行删掉 | T1、T2、T3 | `KeyError: 'spec_seat_by_ask'` |
| 乙写死 `True` | T3 | `assert (True is True and True is False)` |
| 乙写死 `False` | T1、T2 | `assert (True is True and False is True)`；`assert (False is False and False is True)` |
| 乙整行删掉 | T1、T2、T3 | `KeyError: 'generic_var_usage_inject'` |

**我额外加的 9 种**

| 变异 | 变红的测试 |
|---|---|
| 甲乙的来源互换 | T2、T3 |
| 甲误接乙的设置 | T2、T3 |
| 乙误接甲的设置 | T2、T3 |
| 两个都写死 `True` | T2、T3 |
| 两个都写死 `False` | T1、T2、T3 |
| 两个都删掉 | T1、T2、T3 |
| 甲取反 | T1、T2、T3 |
| 乙取反 | T1、T2、T3 |
| 甲改读新建的默认设置，不读 `app.state.settings` | T2 |

全部做完后的输出：
```
ALL RESTORED
 tests/test_retrieval_gap_levers.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

**判断：已证实。**
- **有没有测不到的变异**：没有。15 种变异每一种都至少让 1 条变红。
- **断言有没有变成永真**：没有。3 条断言比较的是替身引擎实际收到的参数，T1、T2、T3 对同一变异的反应各不相同。
- **有没有绕开被测路径**：没有。两个开关在 `server/main.py` 第 197–219 行构造引擎时传入，替身当场记下参数。`maybe_build_dossier(s)` 到第 360 行才执行，关掉它只影响参数记录之后的步骤，与这两个开关没有数据依赖。
- **覆盖有没有减少**：这 3 条本来就不对研读包做任何断言。研读包的开、关、目录缺失、未知模型 id 等情形，另有 `tests/test_main_dossier_wiring.py` 专门测试，本次没有改它。

---

## 三、没有本机数据的环境里 CI 会不会过

### 3.1 未打 diff：重现 CI 失败

在刚建好、还没打 diff 的克隆里跑这 3 条，结果：
```
server/main.py:360: in lifespan
E   RuntimeError: dossier_enabled=true 但目录缺: docs=<临时目录>/clone/data/study/st01/docs cards=<临时目录>/clone/data/study/st01/cards
server/main.py:135: RuntimeError
3 failed, 5 warnings in 2.97s
```
失败的 3 条、异常类型、报错位置（`main.py:360` 到 `main.py:135`）和报错文字，都与 CI 日志一致，只有路径前缀不同。**克隆确实重现了 CI 的失败。**

原因是 `dossier_enabled` 默认为 `True`，而夹具没有关掉它。没有研究数据目录时，启动会按设计直接报错。

打上 diff 后，同样 3 条的结果是 `3 passed, 5 warnings in 2.07s`。

### 3.2 打了 diff：CI 同款全量

**命令**（在克隆目录里）
```
<主检出>/.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider
```

**最后一行汇总**
```
4053 passed, 59 skipped, 3 deselected, 16 warnings in 218.60s (0:03:38)
```
退出码 0，**没有 failed，也没有 error**。

**与 CI 那次运行对照**

| | failed | passed | skipped | deselected | 合计（不含 deselected） |
|---|---|---|---|---|---|
| CI（未打 diff） | 3 | 4049 | 60 | 3 | 4112 |
| 本次（打了 diff） | 0 | 4053 | 59 | 3 | 4112 |

- 总数一致。3 条由红转绿，passed 应为 4052，本次多 1 条通过、少 1 条跳过。
- 这 1 条差异最可能是 `tests/test_webchat_site_config.py` 里核对 `KB_REF` 的那条。它在知识库子模块没有 `kb-*` tag 时跳过，而 CI 用浅克隆，本机子模块带有 `kb-2026.11.25`、`kb-2026.11.28` 两个 tag。这是**推断**，CI 日志节选里没有跳过清单，我无法直接核对。它与本次改动无关。
- 59 条跳过的原因都是没有研究数据或没有本机索引。没有一条因缺 playwright 或 chromium 而跳过，所以 CI 里「浏览器闸被跳过即判失败」的条件在本次输出上不会触发。

**判断：已证实（限本机条件）。** 在没有本机数据的环境里，这行改动足以消除那 3 条失败，也没有带出新的失败。本机是 macOS + Python 3.14.10，CI 是 Linux + Python 3.12，所以这不等于 CI 已经跑绿。不过原失败只取决于数据目录在不在，与平台无关，因此平台差异的风险低。

---

## 其他发现

**必须改**：没有。

**建议**
1. **只提交这一行不会触发 CI。** `.gitea/workflows/sdtm-rag.yml` 的 push 路径过滤不含 `tests/`，文件里的注释也写明了。要在 CI 上确认变绿，需要手动派发工作流。只想验证、不想部署时，要取消勾选 `deploy`，它默认是勾选的。手动派发时 `tag` 要留空，否则测试步会被跳过。

**备注**
1. **本机全绿掩盖了这个问题。** 有研究数据的机器上，研读包能正常构建，这类夹具遗漏不会暴露。以后新增走 `lifespan` 的测试，提交前最好在没有 `data/`、没有 `.env` 的干净克隆里跑一遍。
2. **这个夹具是逐项关闭依赖研究数据的开关的。** 将来如果再加一个默认开启、又依赖研究数据的开关，同样的失败会重演。`tests/test_p2_l3_instance.py` 已有一份 `STUDY_SWITCHES` 清单，可以考虑复用。不影响本次提交。
3. **全量测试会在检出目录里生成 `data/chroma/chroma.sqlite3`。** 运行前克隆里没有这个目录，运行后出现了。它已被 gitignore，本次没有造成失败，也不是这个改动引入的。

---

## 收尾确认

- 克隆已删除。删除前先移除了知识库软链，主检出的知识库目录仍在。我生成的临时脚本和日志也已删除。
- 按文件修改时间查过，从实验开始到全量测试结束，主检出里（不含 `.git`）没有文件被写入。
- 没有读取或打印任何 `.env`，没有读 `.work/` 下的文件，没有 push、派发工作流或连接远程机器，没有派子 agent。
- 主检出的 HEAD 仍是 `53cb57395ab933566a8e59cc4381c62dcf63065a`，diff 仍与待审文件逐字一致。最后一次 `git status --short` 与开始时相同：

```
 M tests/test_retrieval_gap_levers.py
?? .work/13_retrieval_gaps/evidence/deploy/
?? .work/13_retrieval_gaps/evidence/failures/deploy_step3_build_only_attempt_1.md
```

**建议：批准提交（APPROVE）。** 改动只有一行，3 条测试仍能抓到全部 15 种接线变异，无本机数据环境下全量测试 0 失败。
