# 自带 key 留存修正 attempt 1 — 验收不过 (2026-11-29)

- 输入: 分支 `hakupao/byok-key-retention` (基线 `4fe4694`); 复核出的两个留存点: litellm 客户端缓存 (OpenAI SDK 形)、
  `litellm.error_logs` (全部形状)。
- 产物 (未提交, 后被 attempt 2 / 3 取代): `server/providers.py` 里三层 ——
  ① OpenAI SDK 形每次调用自建客户端、用完关闭并抹掉 key; ② `litellm.error_logs` 换成写不进去的 dict;
  ③ 每次自带 key 的**调用**结束后排两轮完整垃圾回收。
- 技术判定: 出站层探针 (`byok_key_retention_survey.py`, 只到 `outbound.*`) 全矩阵 0 —— 但那一层没有请求上下文、没有真服务器。
  请求级测试 (`tests/test_byok_key_retention.py` 经 FastAPI 测试客户端) 一上来就红了 3 类:
  1. `Credentials <- RequestContext <- contextvars.Context <- asyncio.TimerHandle <- aiohttp TCPConnector._cleanup_handle <- litellm.module_level_aclient`
     —— 请求的上下文被 litellm 共用 aiohttp 客户端的连接池清理定时器抓住, 里面有 key 和整个请求的头。
  2. Anthropic / Gemini / DeepSeek 形, 访客断开 (流读一段后关 / 读流途中被取消): `aiohttp ClientResponse` (请求头含 key) 被还开着的上游连接吊着
     —— litellm 给这几种形状用的流迭代器没有 `aclose` / `close`, 共用 http 客户端上的连接不关, 直到上游发完或读超时。
     出站层探针当时用 1.5 秒的超时, 连接很快因读超时被关, 所以没看见; 测试用 20 秒才露出来。
  3. 客户端在 `resolve` 时创建、在调用里释放: 两者之间 `quota.reserve` 抛拒绝时没人释放 (独立复核意见, 未等到实测)。
- 中间试过、无效的一步: 关流时显式关闭 litellm 流包装里的 `streaming_response` 生成器 —— httpx 的 `aiter_raw` 不在 `finally` 里关响应,
  关掉生成器并不会关连接 (实测前后持有者数量不变)。已撤回。
- 业务判定: 「请求结束后找不到 key」在真实请求路径上不成立; 只看出站层的探针给了假通过。
- 下一 attempt 的输入: ① 所有自带 key 的调用都用自己的客户端 (SDK 形用 SDK 客户端, 其余三种用自建 http 客户端), 关客户端即关连接;
  ② 客户端挪进调用内部创建; ③ 请求结束时抹掉 `RequestContext` 上的 key 与请求对象; ④ 触发点从「调用结束」提到「请求结束」。
- 复现 (在 attempt 1 的代码上; 现在的代码上这些用例是绿的):
  `.venv/bin/python -m pytest tests/test_byok_key_retention.py -q -o addopts="" -k "public_tier or failed_and"`
