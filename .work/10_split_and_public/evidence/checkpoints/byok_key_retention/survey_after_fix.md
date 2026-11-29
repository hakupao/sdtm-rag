# 自带 key 留存复核 —— server/ 取自: 工作区 7f6999b; litellm 1.88.6, openai 2.41.0, Python 3.14.10; 服务自己的清扫: 有

各列的数字 = 仍持有那把 key 的对象个数 (0 = 找不到)。

| 形状 (litellm 模型串) | 路径 | 结局 | 调用方看到 | 上游被打次数 | key 放在请求的哪里 | litellm 客户端缓存 | 调用刚结束 | 服务自己清扫后 | 探针再完整回收后 |
|---|---|---|---|---|---|---|---|---|---|
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 成功 | ok | 1 | x-api-key | 0 | 5 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 28 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | x-api-key | 0 | 28 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 超时 | refusal:byok_provider_error | 2 | x-api-key | 0 | 26 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-api-key | 0 | 26 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 成功 | ok | 1 | x-api-key | 0 | 2 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 27 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | x-api-key | 0 | 27 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 超时 | refusal:byok_provider_error | 2 | x-api-key | 0 | 27 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-api-key | 0 | 27 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | x-api-key | 0 | 0 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 成功 | ok | 1 | x-api-key | 0 | 2 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 27 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 500 | InternalServerError | 2 | x-api-key | 0 | 28 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 开流超时 | Timeout | 2 | x-api-key | 0 | 26 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 中途断流 | ok | 1 | x-api-key | 0 | 2 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | x-api-key | 0 | 2 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 开流途中被取消 | cancelled | 1 | x-api-key | 0 | 0 | 0 | 0 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 读流途中被取消 | cancelled | 1 | x-api-key | 0 | 2 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 成功 | ok | 1 | authorization | 0 | 5 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 24 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 500 | refusal:byok_provider_error | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 超时 | refusal:byok_provider_error | 3 | authorization | 0 | 24 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 24 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 500 | refusal:byok_provider_error | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 超时 | refusal:byok_provider_error | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 0 | 24 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 23 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 500 | InternalServerError | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 开流超时 | Timeout | 3 | authorization | 0 | 26 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 中途断流 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 0 | 2 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| openai (`openai/gpt-5.5`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 4 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | x-goog-api-key | 0 | 33 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 33 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 超时 | ok | 1 | x-goog-api-key | 0 | 4 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 31 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | x-goog-api-key | 0 | 30 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 30 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 超时 | ok | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 28 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | x-goog-api-key | 0 | 0 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 401 | refusal:byok_key_invalid | 1 | x-goog-api-key | 0 | 8 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 500 | refusal:byok_provider_error | 1 | x-goog-api-key | 0 | 6 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 开流超时 | ok | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 中途断流 | ok | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 开流途中被取消 | cancelled | 1 | x-goog-api-key | 0 | 0 | 0 | 0 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 读流途中被取消 | cancelled | 1 | x-goog-api-key | 0 | 2 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 成功 | ok | 1 | authorization | 0 | 5 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 28 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | authorization | 0 | 28 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 超时 | refusal:byok_provider_error | 2 | authorization | 0 | 26 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 0 | 26 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 27 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 超时 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 25 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 500 | InternalServerError | 2 | authorization | 0 | 26 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 开流超时 | Timeout | 2 | authorization | 0 | 26 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 中途断流 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 0 | 2 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 0 | 2 | 0 | 0 |
| custom (`openai/<自定义>`) | 同步非流式 | 成功 | ok | 1 | authorization | 0 | 5 | 0 | 0 |
| custom (`openai/<自定义>`) | 同步非流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 14 | 0 | 0 |
| custom (`openai/<自定义>`) | 同步非流式 | 500 | refusal:byok_provider_error | 1 | authorization | 0 | 14 | 0 | 0 |
| custom (`openai/<自定义>`) | 同步非流式 | 超时 | refusal:byok_provider_error | 1 | authorization | 0 | 14 | 0 | 0 |
| custom (`openai/<自定义>`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 1 | authorization | 0 | 14 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 500 | refusal:byok_provider_error | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 超时 | refusal:byok_provider_error | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 成功 | ok | 1 | authorization | 0 | 2 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 14 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 500 | InternalServerError | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 开流超时 | Timeout | 1 | authorization | 0 | 15 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 中途断流 | refusal:byok_provider_error | 1 | authorization | 0 | 5 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 0 | 2 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 0 | 0 | 0 | 0 |
| custom (`openai/<自定义>`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 0 | 2 | 0 | 0 |

## 回收不掉的持有位置 (类型链, 不含 key; 每个场景至多 6 处)

(没有)
