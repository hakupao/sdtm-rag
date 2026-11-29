# 3.4c 深度 1 克隆里的全量 pytest — attempt 1 (失败, 2026-11-29)

**输入**: 提交 `ac4f8f2` (3.4c 实现)。`git clone --depth 1 --branch hakupao/public-productize file://<本工作区>` 到临时目录, `git submodule update --init --depth 1`,
`uv sync --extra dev` (独立 venv), 没有 `.env`、没有 `data/`。

**命令**: `LITELLM_MODE=PRODUCTION .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider`

**产物 (三轮, 同一个克隆)**:

| 轮 | 条件 | summary |
|---|---|---|
| A | 没有 playwright (CI 同款) | `1 failed, 3653 passed, 62 skipped, 3 deselected` |
| B | 装了 playwright (本机 Chrome) | `1 failed, 3676 passed, 59 skipped, 3 deselected` |
| C | 再放一份主仓 `.env` 的副本, 不设 `LITELLM_MODE` | `1 failed, 3676 passed, 59 skipped, 3 deselected` |

三轮红的是同一条: `tests/test_model_switching.py::test_badge_text_reads_the_fell_back_field`。前端 `node --test` 三轮都是 122 / 122。

**技术判定**: 这条是静态闸, 从 `webchat/js/render.js` 的 `modelBadgeText` 函数体里找字面量「已回退」当作「回退分支还在」的锚点。
3.4c 把界面文案搬进了 `webchat/js/i18n.js`, 函数体里只剩文案 key `badge.modelFellBack`, 锚点字面量不在了。行为没有变 (同文件的行为闸
`test_badge_lists_every_model_that_answered`、`test_archive_records_the_models_that_actually_answered` 都是绿的)。与克隆深度、`.env`、playwright 都无关。

**为什么在工作区里没先看到**: 实现阶段只跑了前端相关的那几个测试文件 (`test_webchat_*`、`test_sse_contract`), 没有跑全量; `test_model_switching.py` 文件名里没有 webchat, 被漏掉了。
同一个提交上 `test_sse_contract.py` 的两条同类静态闸是跑子集时就发现并处理了的 —— 说明「读前端源码的静态闸」不止在名字带 webchat 的文件里。

**业务判定**: 不是产品缺陷; 是提交 `ac4f8f2` 带着一条必红的测试。没有 push, 没有外部影响。

**下一 attempt 的输入**: 锚点拆成两半 —— 函数体里必须引用 `badge.modelFellBack`, 且文案表里这条的中文必须仍含「已回退」和 `{used}`。
两个变异自证 (删掉回退分支 / 把文案里的「已回退」删掉) 各红各的, 失败信息分别是「回退分支没了」和文案原文。之后在工作区和克隆里都重跑全量。
**以后**: 动 `webchat/**` 的改动, 提交前在工作区跑一次全量 pytest, 不按文件名挑子集。
