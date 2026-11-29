# 审查任务: 全堆扫描跳过 _asyncio 模块 (提交 7870e40, 只改 tests/)

你是独立审查者 (规则 D), 只读; 不改任何仓库文件; 要做实验就在你自己的临时副本里做 (`git clone --depth 1 file://<本仓> <临时目录>`), 用副本自带的 venv (`uv sync --extra dev`), 并设 `LITELLM_MODE=PRODUCTION` (否则 litellm 会从安装位置往上找 .env)。

## 背景
- CI (Gitea runner, 系统 Python 3.12.3, job 容器 2 GB 上限) 在 `tests/test_byok_key_retention.py` 的第一条被 OOM 杀掉 (run 223)。
- 根因 (执行者在 runner 镜像里复现): CPython 3.12 的 `_asyncio` 模块遍历函数会报出 FutureIter 空闲链表里的死对象; `gc.get_referents(_asyncio)` 给它们加引用、释放时又放回空闲链表, 链表成环, 第二次 `get_referents(_asyncio)` 停不下来。最小复现写在 `tests/key_retention_support.py` 的 `_unsafe_to_traverse` 注释里。
- 协调方裁定: 只改 tests/, 跳过条件写死为「Python < 3.13 且对象就是 _asyncio 模块本身」, 并加测试钉住。

## 看什么 (范围只有 `git show 7870e40`)
1. **检测能力有没有被改弱**: 「把 key 放进每一类持有者, 扫描器都能找到; 拿掉之后找不到」这件事, 在 3.14 (本机/线上) 和 3.12 (CI) 上是否仍成立。跳过 _asyncio 模块后, 有没有 key 可能只经由这个模块的状态可达而被漏掉。
2. 跳过条件是否确实只有「< 3.13 且是 _asyncio 模块本身」, 两处调用点 (`_any_holder`、`_slow_scan`) 是否一致; `_chain` 用的 `gc.get_referrers` 会不会也踩到同一缺陷。
3. 新增的两条用例是否真的钉住了它们声称钉住的东西 (条件放宽会不会红; 挂起的 asyncio 任务那条在 3.12 上是否真的走过「空闲链表有东西 + 连扫两次」的前提)。
4. 注释里的根因描述有没有说过头。

本机没有 Python 3.12 时, 第 3 条的 3.12 部分可以只读代码判断, 写明没有实测。

## 交回
结论 PASS / PASS-with-fixes / FAIL; 按 CRITICAL / HIGH / MEDIUM / LOW 列发现, 每条附依据 (行号、实验命令与输出)。不要输出任何密钥、.env 内容或本机绝对路径。
