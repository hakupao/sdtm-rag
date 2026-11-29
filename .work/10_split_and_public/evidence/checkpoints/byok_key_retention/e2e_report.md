# 自带 key 端到端 —— 代码 7f6999b, litellm 1.88.6, uvicorn 0.49.0, 事件循环 uvloop, Python 3.14.10

真应用 (公开档) + 真 uvicorn + 真 litellm; 访客是单独的子进程; 服务商是本机假上游 (假 key 不出站)。
清扫间隔: 默认 2.0 秒 x 2 轮; 解释器自动回收: 关 (最坏情况 = 空闲的服务器, 只有服务自己的清扫在回收; 本脚本自己不做回收)。

| 服务商 | 接口 | 场景 | HTTP | 响应末尾 | 上游收到 (结局序列) | 上游收到的就是这把 key | 响应体含 key | 响应头含 key | 日志含 key | 日志含 key 前 14 位 | 数据目录含 key | 请求结束并清扫后进程里持有 key 的对象 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | /api/ask_stream | 上游 401 | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "anthropic"}` | e401,e401 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 成功 | 200 | `event: done | data: {"model_used": "claude-haiku-5-5", "models_used": ["claude-haiku-5-5"], "model_id": "claude-haiku-5-` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 上游 500 (开流失败, 带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "anthropic", "upstream_status":` | e500,e500,e500,e500 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 中途断流 | 200 | `event: done | data: {"model_used": "claude-haiku-5-5", "models_used": ["claude-haiku-5-5"], "model_id": "claude-haiku-5-` | cut | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 访客中途断开 | 200 | `(读了一点就断开)` | stall | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 上游 401 | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "qwen"}` | e401,e401 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 成功 | 200 | `event: done | data: {"model_used": "qwen3-max", "models_used": ["qwen3-max"], "model_id": "qwen3-max", "verified": null,` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 上游 500 (开流失败, 带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "qwen", "upstream_status": 500}` | e500,e500,e500,e500,e500,e500 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 中途断流 | 200 | `event: done | data: {"model_used": "qwen3-max", "models_used": ["qwen3-max"], "model_id": "qwen3-max", "verified": null,` | cut | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 访客中途断开 | 200 | `(读了一点就断开)` | stall | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 上游 401 | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "gemini"}` | e401 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 成功 | 200 | `event: done | data: {"model_used": "gemini-3.5-flash", "models_used": ["gemini-3.5-flash"], "model_id": "gemini-3.5-flas` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 上游 500 (开流失败, 带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "gemini", "upstream_status": 50` | e500 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 中途断流 | 200 | `event: done | data: {"model_used": "gemini-3.5-flash", "models_used": ["gemini-3.5-flash"], "model_id": "gemini-3.5-flas` | cut | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 访客中途断开 | 200 | `(读了一点就断开)` | stall | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask_stream | 上游 401 | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "deepseek"}` | e401,e401 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask_stream | 成功 | 200 | `event: done | data: {"model_used": "deepseek-v4-pro", "models_used": ["deepseek-v4-pro"], "model_id": "deepseek-v4-pro",` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask_stream | 上游 500 (开流失败, 带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "deepseek", "upstream_status": ` | e500,e500,e500,e500 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask_stream | 中途断流 | 200 | `event: done | data: {"model_used": "deepseek-v4-pro", "models_used": ["deepseek-v4-pro"], "model_id": "deepseek-v4-pro",` | cut | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask_stream | 访客中途断开 | 200 | `(读了一点就断开)` | stall | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 上游 500 且在报错里回显 key (带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "qwen", "upstream_status": 500}` | e500echo,e500echo,e500echo,e500echo,e500echo,e500echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask_stream | 上游 401 且在报错里回显 key | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "qwen"}` | e401echo,e401echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 上游 500 且在报错里回显 key (带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "anthropic", "upstream_status":` | e500echo,e500echo,e500echo,e500echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 上游 401 且在报错里回显 key | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "anthropic"}` | e401echo,e401echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 上游 500 且在报错里回显 key (带异常打日志) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "gemini", "upstream_status": 50` | e500echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 上游 401 且在报错里回显 key | 200 | `event: error | data: {"code": "byok_key_invalid", "message": "API key 无效或无权限", "provider": "gemini"}` | e401echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask | 续写轮失败且上游回显 key (非流式接口, 带异常打日志) | 200 | `{"answer":"hello world","sources":[{"chunk_id":"domains/AE/spec.md#8","source":"domains/AE/spec.md","domain":"AE","file_` | trunc,e500echo,e500echo,e500echo | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask_stream | 超时 (每次尝试 4 秒) | 200 | `event: error | data: {"code": "byok_provider_error", "message": "模型服务商返回错误", "provider": "anthropic", "upstream_status":` | hang,hang,hang,hang | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask | 超时 (非流式接口, 每次尝试 4 秒) | 502 | `{"detail":{"code":"byok_provider_error","message":"模型服务商返回错误","provider":"qwen","upstream_status":408}}` | hang,hang,hang | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask | 成功 (非流式接口) | 200 | `{"answer":"hello world","sources":[{"chunk_id":"domains/AE/spec.md#8","source":"domains/AE/spec.md","domain":"AE","file_` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask | 上游 401 (非流式接口) | 401 | `{"detail":{"code":"byok_key_invalid","message":"API key 无效或无权限","provider":"anthropic"}}` | e401,e401 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| deepseek | /api/ask | 续写轮失败 (非流式接口) | 200 | `{"answer":"hello world","sources":[{"chunk_id":"domains/AE/spec.md#8","source":"domains/AE/spec.md","domain":"AE","file_` | trunc,e500,e500 | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| anthropic | /api/ask | 请求体不合法 (422, 走不到接口) | 422 | `{"detail":[{"type":"string_type","loc":["body","question"],"msg":"Input should be a valid string","input":123},{"type":"` | — | — | 否 | 否 | 否 | 否 | 否 | 0 |
| gemini | /api/ask_stream | 成功, 之后连接不关 (keep-alive) | 200 | `event: done | data: {"model_used": "gemini-3.5-flash", "models_used": ["gemini-3.5-flash"], "model_id": "gemini-3.5-flas` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |
| qwen | /api/ask | 成功 (非流式接口), 之后连接不关 | 200 | `{"answer":"hello world","sources":[{"chunk_id":"domains/AE/spec.md#8","source":"domains/AE/spec.md","domain":"AE","file_` | ok | 是 | 否 | 否 | 否 | 否 | 否 | 0 |

## 连接空闲还开着时 (keep-alive)

- gemini 成功, 之后连接不关 (keep-alive): 响应发完 0.3 秒后: 3 处 (uvicorn 开着 1 条连接); 两轮清扫后: 0 处 (开着 1 条连接); 连接关掉之后: 0 处
- qwen 成功 (非流式接口), 之后连接不关: 响应发完 0.3 秒后: 6 处 (uvicorn 开着 1 条连接); 两轮清扫后: 0 处 (开着 1 条连接); 连接关掉之后: 0 处

## 日志里确实有这些场景的痕迹 (脱敏被考到了, 不是没打日志)

- 「Incorrect API key provided」(上游回显的那句) 出现 4 次, 其后紧跟脱敏占位 (`[REDACTED]`, 或 litellm 自己打的 `REDACTED`) 的 4 次
- 带异常栈的日志行 (Traceback) 8 处; `byok_upstream_error` 25 行; 超时 (Timeout) 字样 7 处

## 仍持有 key 的对象 (类型链, 不含 key)

(没有)

## 出站调用 (共 35 个请求)

- answer / acompletion / 访客的 key -> 本机假上游: 34 次
- answer / completion / 访客的 key -> 本机假上游: 6 次
- continue / completion / 访客的 key -> 本机假上游: 2 次
- embedding / embedding / 服务端 key -> 真实服务商: 34 次

## 完整回收一次的耗时 (本实例的堆)

- gc 跟踪的对象数: 556679
- gc.collect() 连续 5 次: 98.3, 90.2, 88.3, 86.1, 93.7 毫秒
- 每次自带 key 的请求结束后做 2 次 (间隔 2.0 秒), 期间整个进程停住这么久。

## 结论

35 个场景: 响应、日志、数据目录里都没有 key; 请求结束并清扫后服务进程里没有对象持有 key。
