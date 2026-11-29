# 独立审查任务书: 界面 + 自带 key 留存修正两条分支合并进 main 的结果 (2026-11-29)

你是独立审查者 (规则 D: 做合并的人和审的人不是同一个)。**只读**: 不改主仓任何文件, 不提交, 不 push, 不碰部署机, 不触发 workflow。
主仓 = 你的工作目录 (分支 main, 未 push)。下面的路径都是仓内相对路径。请自己读 diff 和代码得出结论; 文档里「已核对 / 已验证」之类的话**不要采信**, 只当线索。

## 背景 (事实)

- 两条分支都从 `4fe4694` 拉出; 之后本地 main 又多了 3 个只有文档的提交, 到 `9480a90`。
- 本地 main 上新增两个提交 (都没有 push):
  1. `9281c2b` = `hakupao/byok-key-retention` (HEAD `2bb093e`) 的 squash。服务端: `server/providers.py`、`server/request_context.py`、`server/auth.py` + 测试 + 文档。
  2. `8f0c689` = `hakupao/public-productize` (HEAD `7b6d78d`) 的 squash。前端: `webchat/**` + 测试 + 文档 + 截图; 服务端一行没动。
- 两条分支各自的内容已经各过了三轮以上独立审查, **不用重审**。这次只审合并本身。
- 工作区里另有三个还没提交的新文件 (做合并的人写的, 一并看):
  `.work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_{json3way,seam_probe,prepush_scan}.py`。

## 要审的三件事

### 1. 冲突的处理, squash 是否忠实

- 文本冲突只出在 `.work/10_split_and_public/_progress.json` 和 `.work/10_split_and_public/evidence/trace.jsonl` (三方都往里追加)。
  处理办法: 不手改冲突标记, 用 `p3_ui_byok_merge_json3way.py` 按 JSON 结构做三方合并 (基点 `4fe4694`)。请判断:
  - 脚本的规则有没有会**悄悄丢内容或悄悄选边**的路径 (它声称规则之外的情形一律报错);
  - 合并后的两个文件: 主干、两条分支各自相对基点的新增是否**全部**都在, 有没有多出谁都没写过的内容, JSON 是否合法,
    `trace.jsonl` 每行是否合法; 界面分支对一条已有 `todo_later` 的改写是否保留。
  - 对照用: `git diff 4fe4694 9480a90 -- <文件>`、`git diff 4fe4694 hakupao/byok-key-retention -- <文件>`、`git diff 4fe4694 hakupao/public-productize -- <文件>`、`git diff 4fe4694 HEAD -- <文件>`。
- 除这两个文件外, 两个 squash 带进来的每个文件是否与各自分支头逐字节相同; `git diff --name-only 9480a90 HEAD` 是否正好等于两条分支改动路径的并集;
  有没有夹带分支上没有的改动。
- 两条分支都新增了 `.work/10_split_and_public/evidence/checkpoints/p3_4c_key_e2e.py`、`p3_4c_key_memory_probe.py`: 两边是否相同。
- 代码或测试文件上有没有冲突被悄悄解决 (预期: 没有任何代码 / 测试文件被两条分支同时改)。两条分支有没有改到同一个测试文件、同一个夹具、同一个 conftest。

### 2. 两条线的接缝

界面写的是「服务器只在内存中使用, 不写入磁盘、不写入日志」(`webchat/js/i18n.js` 里与 key 有关的文案; 关于页), 服务端修正管的是「在内存里留多久」。请核对:

- 合并后的服务端代码下, 界面上关于 key 的每一句承诺是否仍然属实 —— 尤其是这次服务端**新加的**代码有没有新的写盘 / 写日志路径会带出 key
  (`git diff 4fe4694 HEAD -- server/`)。
- 界面有没有引用服务端不存在的字段 / 请求头 / 接口 (`/api/info` 的键、`X-LLM-Api-Key`、拒绝码); 界面分支是对着 `4fe4694` 的服务端开发的。
- 服务端新加的最外层中间件 `ForgetKeyMiddleware` (`server/providers.py`, 由 `server/auth.py` 的 `install_security` 安装) 对**前端要用的请求**有没有影响:
  静态文件、首页、`/api/info`、`/api/flag`、`/api/ask_stream` (SSE 流式响应: 中间件的 `finally` 在流结束前还是结束后执行? 会不会截断流、拖慢首字节、
  在流还开着时把请求头拿掉而影响后面还要读头的代码?)。
- `p3_ui_byok_merge_seam_probe.py` 这个探针: 它的判据够不够、有没有永真的断言 (规则 5: 测试自己不会报告自己没在测东西)。欢迎自己做变异。
- 界面分支的 `tests/test_webchat_page_claims.py` 会把 `server/*.py` 当文本读、并对 `server/providers.py` 的源码做字面断言; 它在分支上只对着 `4fe4694` 的服务端跑过。
  这些断言在合并后的服务端源码上**含义有没有变** (例如: 字面串还在, 但现在出现在另一条不相干的路径上; 「服务端碰这个文件的只有 N 处」之类的计数被新代码改变)。

### 3. 合并后有没有哪条测试的含义被改变

- 自带 key 分支改了两个旧测试文件 (`tests/test_p2_l1_providers.py`、`tests/test_p2_l2_integration.py`), 界面分支改了一个 (`tests/test_model_switching.py`)。
  有没有哪条**没被改**的测试, 在另一条分支的改动合进来之后变成永真 / 空集 / 不再覆盖原来要抓的东西
  (例如: 按中间件栈的位置或个数做断言的测试; 起真 uvicorn + 真 `create_app()` 的浏览器测试夹具 `tests/fixtures/webchat_ui_probe.py`;
  会清环境变量或改 `litellm` 全局状态的夹具与自带 key 测试之间的相互影响; `tests/test_byok_key_retention.py` 的全堆扫描在全量运行里
  会不会被别的测试留下的对象影响, 或反过来它关掉自动回收 / 换掉 `litellm.error_logs` 之后没有还原、影响后面的测试)。
- 测试顺序: 全量运行时这些文件按文件名顺序跑; 有没有只在某种顺序下才成立的假设。

## 怎么做实验

- 要跑代码, 请在**你自己的副本**里做 (例如 `git clone --depth 1 --no-tags file://<主仓> <你的临时目录>` + `git submodule update --init --depth 1` + `uv sync --extra dev --frozen`),
  用副本自己的 venv, 并设 `LITELLM_MODE=PRODUCTION` (litellm 导入时会从安装位置往上找 `.env`; 用主仓的 venv 去跑副本会把主仓的 `.env` 带进去)。
- 不要读主仓的 `.env` 和 `data/study/`; 输出里不要出现任何 key、口令、本机账号名。
- 主仓另有全量测试在跑 (含对时间敏感的用例): 不要在主仓目录里跑 pytest, 副本里的实验尽量只跑相关文件, 不要并行开多个。
- 变异请按 `docs/RULES.md` 规则 5: 改完先确认变异真的打上了, 记 summary 行和失败信息, 用保存的原始字节还原。

## 请这样回报

结论一行: **PASS / PASS-with-fixes / FAIL**。然后按 CRITICAL / HIGH / MEDIUM / LOW 列发现, 每条写: 在哪 (文件:行)、是什么、你怎么确认的 (命令或变异)、建议。
另列两段: 「确认过没有问题的」(附你用的命令) 和「下不了结论的」。不要复述本任务书。
