# 审查任务书 —— 自带 key 留存修正 (安全审查, 规则 D)

> 审查者: `oh-my-claudecode:security-reviewer` (与实现者不同的 agent 类型、不同会话)。实现者: orca worker (本分支)。
> 第 1 轮派出时的原文如下 (后续轮次的补充问题追加在文末)。

你是独立的安全审查者。请用中文汇报。

## 被审对象

仓库检出: `<本分支的检出根目录>` (分支 `hakupao/byok-key-retention`; 派出时给的是本机的绝对路径, 入库时略去)。
基线提交 `4fe4694`, 被审提交 `eee2423` 和 `c3f2adb` (`git diff 4fe4694..c3f2adb -- server tests docs/design`)。

- 代码: `server/providers.py` (从 `def _byok_call` 到 `def _translate` 之间, 以及 `credentials_from`)、`server/request_context.py` (`_end`)、
  `server/auth.py` (`install_security` 末尾)。
- 测试: `tests/test_byok_key_retention.py`、公用件 `tests/key_retention_support.py` (全堆扫描)、假上游 `tests/fixtures/byok_stub_upstream.py`;
  被改的旧测试 `tests/test_p2_l1_providers.py`、`tests/test_p2_l2_integration.py`。
- 设计与取舍: `docs/design/BYOK_key_retention.md`。**请先自己读代码形成判断, 再读这份文档**, 然后指出文档里与代码或与你的判断不一致的地方。
- 已安装的依赖 (以它为准, 不要凭记忆): `.venv/lib/python3.14/site-packages/litellm` (1.88.6)、`openai`、`aiohttp`、`httpx`、`uvicorn`、`starlette`。

## 背景 (只给事实, 不给结论)

这是一个 FastAPI 服务。访客可以在请求头 `X-LLM-Api-Key` 里带自己的模型服务商 API key (BYOK); 服务端用它直接调 litellm
(`server/outbound.py` -> `providers.resolve` -> `_byok_call`), 不走 Router。服务对公众开放前要保证:

> 一次自带 key 的请求结束后 (成功、失败、被访客取消都算), 服务进程里不再有任何长期存活的对象持有那把 key。

另有一句已经对访客承诺的话, 修正前后都必须成立: 「服务器只在内存中使用 key, 不写入磁盘、不写入日志」。
服务端自己的 key (免费题) 那条路不应因为这次修正变慢或改变行为。生产环境: 容器里 `uvicorn server.main:app --workers 1`
(uvicorn[standard], 事件循环是 uvloop), Python 3.14。

## 请重点看

1. **还有没有别的留存点**: 请求结束后还可能有哪个进程级的东西拿着 key (或带 key 的请求头、带 key 的字符串)?
   litellm 的其它缓存 / 回调 / 日志对象 / 后台任务、openai / httpx / aiohttp / uvicorn / starlette 的对象、
   本仓 `server/` 下任何模块级 dict / `lru_cache` / 全局变量 / 被保存的异常。请实际去读相关源码, 不要只看这次改动的 diff。
2. **失败 / 取消路径上的清理**: 上游 401 / 5xx / 超时 / 中途断流、访客断开、任务被取消 (Starlette 用 anyio 取消域)、
   开流途中被取消、流开了没读就丢、`quota.reserve` 在 `resolve` 之后抛拒绝 —— 每条路上客户端是否被关、key 是否被放手。
3. **有没有把 key 带进新的日志或异常信息**: 新加的日志行、异常消息、`repr`、告警; 以及这次改动有没有削弱原有的日志脱敏
   (`_redact_processor` / `RedactFilter` 依赖 `request_context.current().credentials`)。
4. **修正本身引入的风险**: 关错客户端 (关掉别人还在用的共享对象)、重复关闭、并发 (同一把 key 的两个并发请求)、
   定时器 / 线程 / 事件循环之间的竞态、在非事件循环线程做垃圾回收的后果、最外层中间件对非 HTTP 作用域和流式响应的处理、
   不带 key 的请求是否真的原样通过、带 key 头的请求能否被用来拖慢服务 (每个这样的请求都会触发完整垃圾回收)。
5. **测试钉得住吗**: 有没有「拿掉某一层修正测试仍然全绿」的地方; 断言有没有恒真的; 全堆扫描 (`find_key_holders`) 有什么看不见的;
   各层修正之间会不会互相遮盖使某条断言失去分辨力。可以提出你认为该做的变异, 但**不要自己改仓库里的文件去做**。

## 约束 (必须遵守)

- **只读**。不要修改、新建、删除这个检出里的任何文件; 不要 `git stash` / `git checkout` / `git commit`; 不要运行
  `.work/10_split_and_public/evidence/checkpoints/byok_key_retention_mutations.py` (它会临时改写 `server/` 下的文件, 而另一个正在跑的任务在读它们)。
- 可以运行测试: `.venv/bin/python -m pytest tests/test_byok_key_retention.py -q -o addopts="" -p no:warnings` (约 50 秒)。
  想做小实验就把脚本写到 `/private/tmp/claude-501/byok-reviewer/` 下 (自己建), 用 `.venv/bin/python` 在检出根目录运行 (只读导入)。
- 只用假 key (运行时拼接) 和本机假上游; **不要向任何真实服务商发请求**。不要碰 `/Volumes/DevSSD/Project/sdtm-rag` (主仓)。
- 不要派子 agent。

## 交付

- 结论: PASS / PASS-with-fixes / FAIL。
- 发现清单, 每条: 严重度 (阻断 / 应修 / 建议)、位置 (文件 + 函数名, 不要行号)、会出什么事的具体场景、你是**实测**的还是只读代码推断的
  (实测的附可复跑命令)、建议怎么改。
- 你检查过并认为没有问题的项也列出来 (一行一条), 这样能看出覆盖面。
- 不确定的事明说不确定。

---

## 第 1 轮结论 (2026-11-29): PASS-with-fixes

应修 2 条: ① uvicorn 的连接对象在 keep-alive 连接空闲期间一直拿着带 key 的请求头 (活对象, 清扫管不到), 设计文档里「实测已经没有」不成立
(端到端脚本那次扫描其实发生在连接已被关掉之后); ② `_purge_client_cache` 按子串匹配, 一个字母的 key 会把缓存里全部客户端清掉。
建议 4 条: 流开了没读就被丢时客户端没关; 清扫可被任何带 key 头的请求触发 (要写进取舍); 上下文抹掉之后打出的日志只剩通用脱敏规则,
`sys.unraisablehook` 不经过脱敏; 文档与代码几处不一致。完整报告在实现者的会话里, 要点已写进 `checkpoints/byok_key_retention.md`。

## 第 2 轮派出的原文

第二轮复审: 请看 `git diff c3f2adb..1f57dc3 -- server tests docs/design .work/10_split_and_public/evidence/checkpoints/byok_key_retention_e2e.py`
(提交 `8677368`、`1f57dc3`)。约束与第一轮相同 (只读、不改文件、不跑变异脚本、只用假 key 和本机假上游、不派子 agent)。

针对你第一轮每一条做了什么 (请逐条核实是否真的解决, 不要只看我的说法):
- 应修 1: `ForgetKeyMiddleware` 在请求结束时把 key 头从头列表里原地拿掉。但照你的建议只清 `scope["headers"]` 在真应用上不够 ——
  端到端 (真 uvicorn / uvloop + 真应用) 两轮清扫后连接还开着时仍剩 1 处: Starlette 第一次读头时会把 `scope["headers"]` 换成一份拷贝,
  之后 scope 里的 list 已不是 uvicorn 连接对象上的那个。现在中间件进来时先记下服务器原来的 list, 结束时两个都清。
  新用例 `test_real_uvicorn_keep_alive_connection_does_not_keep_the_header` (接口里故意读了头)。端到端脚本改成在连接确实开着时量 (报告里写了当时开着几条连接)。
- 应修 2: 兜底清除改成匹配缓存键里整段的 `api_key=<key>` (按逗号拆) 或缓存对象的 `api_key` 完全相等; 新用例
  `test_purge_with_a_short_key_does_not_touch_other_entries`。没有在 `check_model` 加最小长度 (那是对外契约的变化, 记进待办)。
- 建议 1: `_forget_dropped` 把关闭客户端投回事件循环; 用例断言客户端已关。
- 建议 2 / 4: 写进了 `docs/design/BYOK_key_retention.md` 的取舍与「没有覆盖的」。建议 3 (unraisablehook) 没做, 记进待办。
- 第一轮之外的新改动 (请重点看): 流提前结束时显式关闭上游响应与读它的生成器 (`_provider_stream_parts` / `_close_provider_stream`)。
  起因是一条用例偶发红: 被弃的 OpenAI SDK 流要靠回收器的终结器链连着好几轮回收才放得掉, 两轮有时不够。它从 litellm 流包装的内部属性
  (`completion_stream`、`_iterator`、`streaming_response`) 和挂起生成器的帧里取对象 —— 请判断这样做有没有风险 (关错对象、重复关、对正常读完的流有没有副作用)。

请给出第二轮结论 (PASS / PASS-with-fixes / FAIL) 和新发现; 第一轮每条标「已解决 / 未解决 / 部分」。

## 第 2 轮结论 (2026-11-29): PASS

第 1 轮两条应修实测已解决; 新改动没查到问题; 建议 4 条 (A 取到的对象不验类型、B 屏蔽取消的关闭没有上限、C 关闭任务没留引用、D key 含逗号时缓存键匹配不上)。

## 第 3 轮派出的原文

第三轮 (小): 第 2 轮之后 `server/` 又改了一次, 就是你建议的 A、B、C 三条加固, 当时没有送审。请只看
`git diff 1f57dc3..HEAD -- server/` (提交 `7f6999b`; 之后的提交没有再动 `server/`), 以及钉它们的用例
(`test_provider_stream_parts_only_ever_returns_this_calls_own_response`、`test_closing_runs_to_the_end_inside_a_cancelled_anyio_scope`、
`test_closing_is_bounded_when_the_other_side_never_finishes`、`test_stream_opened_then_dropped_without_reading_still_forgets_the_key`)。
约束同前 (只读、不改文件、不跑变异脚本、只用假 key 和本机假上游、不派子 agent)。
要看的: ① 把 `anyio.CancelScope(shield=True)` 换成 `anyio.move_on_after(5, shield=True)` 之后, 超时到了会发生什么 —— 客户端没关完就往下走, key 还抹不抹、
会不会留下半关的连接、会不会把超时当成别的异常抛给调用方; ② `_close_in_background` 的任务集合会不会无限增长、任务里的异常是否都被接住;
③ `_provider_stream_parts` 的类型检查会不会把本来该关的对象也挡掉 (四种形状各自取到的还是不是 `(async_generator, httpx.Response)`)。
交付: 结论 PASS / PASS-with-fixes / FAIL 和发现 (实测 / 推断)。

## 第 3 轮结论 (2026-11-29): PASS

三条加固实测没有问题 (超时后 key 照样抹、不抛新的异常类型; 后台关闭任务有上限、异常都接住; 类型检查不误挡)。
建议 2 条: E 关生成器与关响应共用一个 5 秒上限; F 关闭超时不打日志。都记待办, 没有再改 `server/`。
