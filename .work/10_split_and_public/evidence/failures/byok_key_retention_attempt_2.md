# 自带 key 留存修正 attempt 2 — 端到端不过 (2026-11-29)

- 输入: attempt 1 的下一步 —— 全部形状自建客户端 + 请求结束抹上下文 (`providers.request_ended`) + 清扫;
  触发点: `credentials_from` (请求开始)、每次调用结束、`request_ended`。
- 产物: 工作区未提交状态; 测试 42 条全绿。
- 技术判定: 端到端 (`byok_key_retention_e2e.py`: 真应用公开档 + 真 uvicorn / uvloop + 假上游) 24 个场景里 21 个流式场景全干净,
  3 个非流式场景各剩 1 处:
  `list(请求头) <- uvicorn RequestResponseCycle.scope <- RequestResponseCycle.send <- ServerErrorMiddleware / SecurityHeadersMiddleware / VisitorMiddleware 的闭包 (循环引用)`。
  原因有两层: (a) 脚本给 `/api/ask` 发了它不认的字段, 三个请求都是 422 —— 请求体校验失败, 根本没走到接口函数, 也就没走到
  `credentials_from` 和 `request_ended`, 没有任何清扫被排; (b) 这暴露了真问题: **带了 key 头却走不到接口的请求** (422 / 404 / 被限流 / 被登录门拦下)
  的头留在 uvicorn 请求对象与中间件闭包的循环引用里, 等解释器哪天自己回收。FastAPI 测试客户端不经过 uvicorn, pytest 里看不到这个循环。
- 同一次运行量到的: 完整回收一次 61–99 毫秒 (55.6 万个被跟踪对象) —— 每次调用结束都排一串清扫的做法, 多轮续写的请求会多停好几次。
- 业务判定: 「带 key 的请求」的边界应该划在 HTTP 层 (凡是带了这个头的请求), 不是划在「走到了我们的接口」。
- 下一 attempt 的输入: ① 最外层加一个纯 ASGI 中间件, 凡带 key 头的 HTTP 请求结束时排清扫; ② 去掉「请求开始」和「每次调用结束」两个触发点
  (前者被中间件取代, 后者对「请求结束后」的保证没有贡献, 只会多停几次); ③ 端到端脚本修正 `/api/ask` 的请求体, 另加一个故意 422 的场景,
  并关掉解释器的自动回收 (最坏情况 = 空闲服务器)。
- 结果: attempt 3 = 提交 `eee2423`; 端到端 25 个场景全干净 (见 `checkpoints/byok_key_retention.md`)。
