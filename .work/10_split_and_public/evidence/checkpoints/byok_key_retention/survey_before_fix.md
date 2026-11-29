# 自带 key 留存复核 —— server/ 取自: SERVER_ROOT=<临时目录> (`git archive 4fe4694 server` 解出来的副本); litellm 1.88.6, openai 2.41.0, Python 3.14.10; 服务自己的清扫: 没有

各列的数字 = 仍持有那把 key 的对象个数 (0 = 找不到)。

| 形状 (litellm 模型串) | 路径 | 结局 | 调用方看到 | 上游被打次数 | key 放在请求的哪里 | litellm 客户端缓存 | 调用刚结束 | 服务自己清扫后 | 探针再完整回收后 |
|---|---|---|---|---|---|---|---|---|---|
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 成功 | ok | 1 | x-api-key | 0 | 8 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 28 | — | 28 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | x-api-key | 0 | 28 | — | 28 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 超时 | refusal:byok_provider_error | 2 | x-api-key | 0 | 26 | — | 26 |
| anthropic (`anthropic/claude-opus-5-5`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-api-key | 0 | 26 | — | 26 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 成功 | ok | 1 | x-api-key | 0 | 8 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 28 | — | 18 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | x-api-key | 0 | 28 | — | 18 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 超时 | refusal:byok_provider_error | 2 | x-api-key | 0 | 28 | — | 18 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-api-key | 0 | 28 | — | 18 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | x-api-key | 0 | 6 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 成功 | ok | 1 | x-api-key | 0 | 6 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | x-api-key | 0 | 28 | — | 18 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 500 | InternalServerError | 2 | x-api-key | 0 | 29 | — | 19 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 开流超时 | Timeout | 2 | x-api-key | 0 | 27 | — | 19 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 中途断流 | ok | 1 | x-api-key | 0 | 6 | — | 4 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | x-api-key | 0 | 6 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 开流途中被取消 | cancelled | 1 | x-api-key | 0 | 6 | — | 6 |
| anthropic (`anthropic/claude-opus-5-5`) | 异步流式 | 读流途中被取消 | cancelled | 1 | x-api-key | 0 | 6 | — | 5 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 成功 | ok | 1 | authorization | 4 | 11 | — | 9 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 8 | 31 | — | 31 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 500 | refusal:byok_provider_error | 3 | authorization | 8 | 33 | — | 31 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 超时 | refusal:byok_provider_error | 3 | authorization | 8 | 31 | — | 31 |
| openai (`openai/gpt-5.5`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 3 | authorization | 8 | 33 | — | 31 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 成功 | ok | 1 | authorization | 4 | 12 | — | 10 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 8 | 30 | — | 21 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 500 | refusal:byok_provider_error | 3 | authorization | 8 | 32 | — | 21 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 超时 | refusal:byok_provider_error | 3 | authorization | 8 | 32 | — | 22 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 8 | 30 | — | 21 |
| openai (`openai/gpt-5.5`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 4 | 9 | — | 9 |
| openai (`openai/gpt-5.5`) | 异步流式 | 成功 | ok | 1 | authorization | 4 | 11 | — | 9 |
| openai (`openai/gpt-5.5`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 8 | 30 | — | 21 |
| openai (`openai/gpt-5.5`) | 异步流式 | 500 | InternalServerError | 3 | authorization | 8 | 33 | — | 22 |
| openai (`openai/gpt-5.5`) | 异步流式 | 开流超时 | Timeout | 3 | authorization | 8 | 33 | — | 23 |
| openai (`openai/gpt-5.5`) | 异步流式 | 中途断流 | ok | 1 | authorization | 4 | 11 | — | 9 |
| openai (`openai/gpt-5.5`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 4 | 11 | — | 11 |
| openai (`openai/gpt-5.5`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 4 | 9 | — | 9 |
| openai (`openai/gpt-5.5`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 4 | 11 | — | 9 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | x-goog-api-key | 0 | 32 | — | 32 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 32 | — | 32 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 超时 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 29 | — | 29 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 30 | — | 30 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | x-goog-api-key | 0 | 29 | — | 17 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 29 | — | 17 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 超时 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 27 | — | 17 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | x-goog-api-key | 0 | 27 | — | 16 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | x-goog-api-key | 0 | 3 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 成功 | ok | 1 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 401 | refusal:byok_key_invalid | 1 | x-goog-api-key | 0 | 7 | — | 6 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 500 | refusal:byok_provider_error | 1 | x-goog-api-key | 0 | 6 | — | 6 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 开流超时 | ok | 1 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 中途断流 | ok | 1 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | x-goog-api-key | 0 | 5 | — | 4 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 开流途中被取消 | cancelled | 1 | x-goog-api-key | 0 | 3 | — | 3 |
| gemini (`gemini/gemini-3.1-pro-preview`) | 异步流式 | 读流途中被取消 | cancelled | 1 | x-goog-api-key | 0 | 5 | — | 4 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 成功 | ok | 1 | authorization | 0 | 8 | — | 6 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 29 | — | 29 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 500 | refusal:byok_provider_error | 2 | authorization | 0 | 29 | — | 29 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 超时 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | — | 27 |
| deepseek (`deepseek/deepseek-v4-pro`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | — | 27 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 成功 | ok | 1 | authorization | 0 | 8 | — | 6 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 27 | — | 17 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 500 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | — | 17 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 超时 | refusal:byok_provider_error | 2 | authorization | 0 | 27 | — | 17 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 2 | authorization | 0 | 28 | — | 18 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 0 | 5 | — | 5 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 成功 | ok | 1 | authorization | 0 | 6 | — | 4 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 401 | refusal:byok_key_invalid | 2 | authorization | 0 | 25 | — | 16 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 500 | InternalServerError | 2 | authorization | 0 | 26 | — | 17 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 开流超时 | Timeout | 2 | authorization | 0 | 26 | — | 17 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 中途断流 | ok | 1 | authorization | 0 | 6 | — | 4 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 0 | 6 | — | 5 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 0 | 5 | — | 5 |
| deepseek (`deepseek/deepseek-v4-pro`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 0 | 6 | — | 5 |
| custom (`openai/<自定义>`) | 同步非流式 | 成功 | ok | 1 | authorization | 0 | 8 | — | 6 |
| custom (`openai/<自定义>`) | 同步非流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 同步非流式 | 500 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 同步非流式 | 超时 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 同步非流式 | 回应没发完就断 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步非流式 | 成功 | ok | 1 | authorization | 0 | 9 | — | 7 |
| custom (`openai/<自定义>`) | 异步非流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步非流式 | 500 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步非流式 | 超时 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步非流式 | 回应没发完就断 | refusal:byok_provider_error | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步非流式 | 等回应时被取消 | cancelled | 1 | authorization | 0 | 6 | — | 6 |
| custom (`openai/<自定义>`) | 异步流式 | 成功 | ok | 1 | authorization | 0 | 8 | — | 6 |
| custom (`openai/<自定义>`) | 异步流式 | 401 | refusal:byok_key_invalid | 1 | authorization | 0 | 16 | — | 16 |
| custom (`openai/<自定义>`) | 异步流式 | 500 | InternalServerError | 1 | authorization | 0 | 17 | — | 17 |
| custom (`openai/<自定义>`) | 异步流式 | 开流超时 | Timeout | 1 | authorization | 0 | 17 | — | 17 |
| custom (`openai/<自定义>`) | 异步流式 | 中途断流 | refusal:byok_provider_error | 1 | authorization | 0 | 8 | — | 8 |
| custom (`openai/<自定义>`) | 异步流式 | 读一段后关流 (访客断开) | closed_early | 1 | authorization | 0 | 8 | — | 8 |
| custom (`openai/<自定义>`) | 异步流式 | 开流途中被取消 | cancelled | 1 | authorization | 0 | 6 | — | 6 |
| custom (`openai/<自定义>`) | 异步流式 | 读流途中被取消 | cancelled | 1 | authorization | 0 | 8 | — | 6 |

## 回收不掉的持有位置 (类型链, 不含 key; 提交时裁过: 每个场景只留缓存行和前 2 处, 链截到 420 字 —— 重跑探针可得完整输出)

### anthropic / 同步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 同步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 同步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 同步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 同步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步非流式 / 等回应时被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 开流超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 中途断流

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 读一段后关流 (访客断开)

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 开流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### anthropic / 异步流式 / 读流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[x-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### openai / 同步非流式 / 成功

- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: litellm.caching.llm_caching_handler.LLMClientCache.cache_dict <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 同步非流式 / 401

- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 同步非流式 / 500

- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 同步非流式 / 超时

- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 同步非流式 / 回应没发完就断

- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: cache_dict 的键 (值类型 OpenAI)
- 缓存: cache_dict 的值 OpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 成功

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 401

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 500

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 超时

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 回应没发完就断

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步非流式 / 等回应时被取消

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 成功

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 401

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 500

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 开流超时

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 中途断流

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 读一段后关流 (访客断开)

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 开流途中被取消

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### openai / 异步流式 / 读流途中被取消

- 缓存: cache_dict 的键 (值类型 AsyncOpenAI)
- 缓存: cache_dict 的值 AsyncOpenAI.api_key
- 缓存: ttl_dict 的键
- 缓存: expiration_heap 的键
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['cache_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']
- 探针再完整回收后: builtins.dict[键字符串里] 持有 键字符串 | 被引用: builtins.dict['ttl_dict'] <- litellm.caching.llm_caching_handler.LLMClientCache <- 模块 litellm 的全局变量['in_memory_llm_clients_cache']

### gemini / 同步非流式 / 成功

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 同步非流式 / 401

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 同步非流式 / 500

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 同步非流式 / 超时

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 同步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 成功

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 401

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 500

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 超时

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步非流式 / 等回应时被取消

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 成功

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 401

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 500

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 开流超时

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 中途断流

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 读一段后关流 (访客断开)

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 开流途中被取消

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### gemini / 异步流式 / 读流途中被取消

- 探针再完整回收后: builtins.dict[x-goog-api-key] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['litellm_params'] <- litellm.litellm_core_utils.litellm_logging.Logging <- builtins.dict['self'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 同步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 同步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 同步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 同步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 同步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步非流式 / 等回应时被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 开流超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 中途断流

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 读一段后关流 (访客断开)

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 开流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### deepseek / 异步流式 / 读流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 同步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 同步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 同步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 同步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 同步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 回应没发完就断

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步非流式 / 等回应时被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[Authorization] 持有 builtins.str | 被引用: builtins.dict['headers'] <- builtins.dict['additional_args'] <- builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 成功

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 401

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 500

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 开流超时

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 中途断流

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 读一段后关流 (访客断开)

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 开流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']

### custom / 异步流式 / 读流途中被取消

- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['POST_CALL'] <- 模块 litellm 的全局变量['error_logs']
- 探针再完整回收后: builtins.dict[api_key] 持有 builtins.str | 被引用: builtins.dict['PRE_CALL'] <- 模块 litellm 的全局变量['error_logs']
