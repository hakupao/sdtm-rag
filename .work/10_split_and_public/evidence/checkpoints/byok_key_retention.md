# 自带 key 留存: 复核与修正 (2026-11-29)

> 分支 `hakupao/byok-key-retention` (基线 `4fe4694`); **未 push、未合并、未部署**。受托代裁 (协调方按主人 2026-11-27 的授权派出;
> 「在对所有人开放之前修掉」是协调方代裁)。设计与取舍: `docs/design/BYOK_key_retention.md`。复盘: `docs/retrospectives/RETROSPECTIVE_byok_key_retention.md`。
> 没过的两次尝试: `../failures/byok_key_retention_attempt_{1,2}.md`。审查任务书: `../subagent_prompts/step_byok_key_retention_reviewer.md`。
> 环境: litellm 1.88.6、openai 2.41.0、uvicorn 0.49.0 (uvloop 0.22.1)、Python 3.14.10 (本机; 线上镜像是 3.14.4)。

## 1. 复核结论

派单时的现象属实 (探针 `p3_4c_key_memory_probe.py` 原样复跑: OpenAI 兼容形新增 1 项缓存, 键和值都含明文 key), 但范围不止于此。

### 1.0 派单给的两个原脚本

两个脚本原样 (逐字节相同) 复制进了本分支: `p3_4c_key_memory_probe.py`、`p3_4c_key_e2e.py`, 来源是分支 `hakupao/public-productize` 的提交 `fcd8613`
(复制时那条分支的头是 `7b6d78d`, 这两个文件自 `fcd8613` 起没有变过)。没有加头注, 是为了两条分支合并时这两个文件不冲突。

- **原探针 `p3_4c_key_memory_probe.py`: 用来复核现象, 不能用来验收修正。** 它直接调 `litellm.acompletion`, 不经过 `server/providers.py`,
  所以修正前后跑出来的结果一样 (OpenAI 兼容形新增 1 项缓存, 键和值都含明文 key; Anthropic 形新增 1 项, 不含 key)。**合并后再跑它仍会报「缓存里有 key」, 这不表示修正失效。**
  验收用的是走真实入口 (`server.outbound`) 的探针矩阵 (§1.3) 和测试 (§3)。
  `LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/p3_4c_key_memory_probe.py`
  (基线 `4fe4694` 与修正后的 `fec83f9` 各跑过一次, 输出相同: 「调用全部结束后, 缓存里仍含明文 key 的项数: 1」)
- **原端到端 `p3_4c_key_e2e.py`: 没有原样跑。** 它把假 key 发给真实服务商 (所以只走得到 401), 与这次任务「不向任何真实服务商发带 key 的请求」的约束冲突。
  它的四项检查 (响应体、响应头、日志、数据目录) 和四把假 key 的形状都搬进了 `byok_key_retention_e2e.py`, 上游换成本机假上游 (§4)。

### 1.1 litellm 客户端缓存里, 每个服务商放进去的是什么

`LITELLM_MODE=PRODUCTION .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_cache_by_prefix.py`
(直接调 litellm, 不经过本仓的修正; 注册表里 8 个预设服务商各取第一条)

| 服务商 (注册表 id) | litellm 模型串 | 调用 | 缓存新增项的值类型 | 键字符串含明文 key | 值对象含明文 key |
|---|---|---|---|---|---|
| Anthropic (`anthropic`) | `anthropic/claude-opus-5-5` | 同步 / 异步 | HTTPHandler / AsyncHTTPHandler | 否 | 否 |
| OpenAI (`openai`) | `openai/gpt-5.5` | 同步 / 异步 | OpenAI / AsyncOpenAI | 是 | 是 |
| Google Gemini (`gemini`) | `gemini/gemini-3.1-pro-preview` | 同步 / 异步 | HTTPHandler / AsyncHTTPHandler | 否 | 否 |
| DeepSeek (`deepseek`) | `deepseek/deepseek-v4-pro` | 同步 / 异步 | HTTPHandler / AsyncHTTPHandler | 否 | 否 |
| 通义千问 (`qwen`) | `openai/qwen3-max` | 同步 / 异步 | OpenAI / AsyncOpenAI | 是 | 是 |
| Kimi (`kimi`) | `openai/kimi-k3` | 同步 / 异步 | OpenAI / AsyncOpenAI | 是 | 是 |
| 智谱 GLM (`glm`) | `openai/glm-5.1` | 同步 / 异步 | OpenAI / AsyncOpenAI | 是 | 是 |
| 硅基流动 (`siliconflow`) | `openai/deepseek-ai/DeepSeek-V3.2` | 同步 / 异步 | OpenAI / AsyncOpenAI | 是 | 是 |

即: 模型串是 `openai/` 前缀的五家, 缓存的是带 key 的 SDK 客户端 (键字符串里也有明文 key, `cache_dict` / `ttl_dict` / `expiration_heap` 三处);
`anthropic/`、`gemini/`、`deepseek/` 缓存的是不带 key 的 http 处理器。**派单里「DeepSeek 进缓存」不成立。**
「自定义地址」(私有档) 传的是自建客户端, 不进缓存。

### 1.2 但客户端缓存只是留存点之一

「不进客户端缓存」不等于「不留」。用全堆扫描 (见 §3) 逐个场景量, 修正前 95 个场景**全部**有回收不掉的持有者, Anthropic / Gemini / DeepSeek 也不例外。
六个留存点 (细节和各自留多久见设计文档的表):

1. litellm 客户端缓存 —— 只有 `openai/` 前缀。
2. 模块全局变量 `litellm.error_logs` (每次调用都把调用前 / 调用后两个函数的全部局部变量存进去) —— **四种前缀全中**。派单里「Anthropic 形不留」不成立。
3. 访客中途断开时, 共用 http 客户端上被弃的上游连接不关 (连接对象里有请求头) —— `anthropic/`、`gemini/`、`deepseek/`。
4. 请求的 `contextvars.Context` (里面是带着 key 和请求头的 `RequestContext`) 被 litellm 共用 aiohttp 客户端的连接池清理定时器抓住 —— 与前缀无关。
5. 只靠循环引用吊着的对象 (异常 ↔ 调用栈 ↔ 局部变量; uvicorn 的请求对象 ↔ 中间件闭包) 在空闲服务器上不被回收 —— 全部, 包括走不到接口的请求。
6. uvicorn 的连接对象在 keep-alive 连接空闲期间留着上一个请求的头 (独立审查发现) —— 与前缀无关。

没有变的: key 没有被写出去 (响应、日志、数据目录), 见 §4。

### 1.3 形状 × 路径 × 结局 的留存表 (修正前 / 修正后, 同一个探针)

探针 `byok_key_retention_survey.py`: 入口是 `server.outbound.completion / acompletion` (与线上相同, 不打补丁), 上游是本机假上游, 每个场景一把新的假 key,
全程关掉解释器的自动回收。5 种形状 (注册表的 4 种 litellm 前缀 + 自定义地址) × 19 个场景 (同步非流式 5、异步非流式 6、异步流式 8) = 95。
完整的逐场景表: `byok_key_retention/survey_before_fix.md`、`byok_key_retention/survey_after_fix.md`。

```bash
# 修正前 (server/ 取自基线 4fe4694, 探针和假上游是现在的)
git archive 4fe4694 server | tar -x -C <目录>
SERVER_ROOT=<目录> .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_survey.py <输出.md>
# 修正后
.venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_survey.py <输出.md>
```

**修正前** (`4fe4694` 的 server/)

| 形状 | 结局类别 | 场景数 | key 放在请求的哪里 | litellm 客户端缓存 (最多) | 调用刚结束 (最多) | 服务自己清扫后 (最多) | 再完整回收后 (最多) |
|---|---|---|---|---|---|---|---|
| anthropic | 成功 | 3 | x-api-key | 0 | 8 | — | 6 |
| anthropic | 上游报错 (401 / 500 / 超时 / 断流) | 12 | x-api-key | 0 | 29 | — | 28 |
| anthropic | 访客断开 / 被取消 | 4 | x-api-key | 0 | 6 | — | 6 |
| openai | 成功 | 3 | authorization | 4 | 12 | — | 10 |
| openai | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 8 | 33 | — | 31 |
| openai | 访客断开 / 被取消 | 4 | authorization | 4 | 11 | — | 11 |
| gemini | 成功 | 3 | x-goog-api-key | 0 | 5 | — | 3 |
| gemini | 上游报错 (401 / 500 / 超时 / 断流) | 12 | x-goog-api-key | 0 | 32 | — | 32 |
| gemini | 访客断开 / 被取消 | 4 | x-goog-api-key | 0 | 5 | — | 4 |
| deepseek | 成功 | 3 | authorization | 0 | 8 | — | 6 |
| deepseek | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 0 | 29 | — | 29 |
| deepseek | 访客断开 / 被取消 | 4 | authorization | 0 | 6 | — | 5 |
| custom | 成功 | 3 | authorization | 0 | 9 | — | 7 |
| custom | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 0 | 17 | — | 17 |
| custom | 访客断开 / 被取消 | 4 | authorization | 0 | 8 | — | 8 |

有残留的场景数: 客户端缓存 19 / 调用刚结束 95 / 清扫后 0 / 完整回收后 95 (共 95)

**修正后** (`1f57dc3`)

| 形状 | 结局类别 | 场景数 | key 放在请求的哪里 | litellm 客户端缓存 (最多) | 调用刚结束 (最多) | 服务自己清扫后 (最多) | 再完整回收后 (最多) |
|---|---|---|---|---|---|---|---|
| anthropic | 成功 | 3 | x-api-key | 0 | 5 | 0 | 0 |
| anthropic | 上游报错 (401 / 500 / 超时 / 断流) | 12 | x-api-key | 0 | 28 | 0 | 0 |
| anthropic | 访客断开 / 被取消 | 4 | x-api-key | 0 | 2 | 0 | 0 |
| openai | 成功 | 3 | authorization | 0 | 5 | 0 | 0 |
| openai | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 0 | 26 | 0 | 0 |
| openai | 访客断开 / 被取消 | 4 | authorization | 0 | 2 | 0 | 0 |
| gemini | 成功 | 3 | x-goog-api-key | 0 | 4 | 0 | 0 |
| gemini | 上游报错 (401 / 500 / 超时 / 断流) | 12 | x-goog-api-key | 0 | 33 | 0 | 0 |
| gemini | 访客断开 / 被取消 | 4 | x-goog-api-key | 0 | 2 | 0 | 0 |
| deepseek | 成功 | 3 | authorization | 0 | 5 | 0 | 0 |
| deepseek | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 0 | 28 | 0 | 0 |
| deepseek | 访客断开 / 被取消 | 4 | authorization | 0 | 2 | 0 | 0 |
| custom | 成功 | 3 | authorization | 0 | 5 | 0 | 0 |
| custom | 上游报错 (401 / 500 / 超时 / 断流) | 12 | authorization | 0 | 15 | 0 | 0 |
| custom | 访客断开 / 被取消 | 4 | authorization | 0 | 2 | 0 | 0 |

有残留的场景数: 客户端缓存 0 / 调用刚结束 85 / 清扫后 0 / 完整回收后 0 (共 95)

读表: 数字是仍持有那把 key 的对象个数。「调用刚结束」含只靠循环引用吊着的对象; 「再完整回收后」还剩的才是回收不掉的 (长期存活的)。
出站层没有请求上下文和服务器, 留存点 4、5 的后半、6 在这一层看不到 —— 它们由请求级测试和端到端覆盖。

顺带量到的两件与留存无关的事 (修正前后都一样, 没有动):
- Gemini 形流式调用不受 `timeout` 约束 (假上游 6 秒后才回应、超时设 1.5 秒, 调用照样成功)。
- 上游返回 401 时 litellm 仍会重试一次 (`byok_num_retries: 1`): 一把错 key 打上游 2 次。

## 2. 修法

见设计文档。一句话: 每次自带 key 的调用用自己的客户端并在调用内关闭 (不进缓存、不共用连接); `litellm.error_logs` 换成写不进去的 dict;
流提前结束时显式关上游响应; 请求结束时把 key 头从连接的头列表里拿掉, 稍后把请求上下文上的 key 抹掉, 并做两轮完整垃圾回收。

改动的文件:

| 文件 | 改了什么 | 在部署路径过滤里吗 |
|---|---|---|
| `server/providers.py` | 修正主体 | **是** (`server/**`) |
| `server/request_context.py` | 请求结束处加钩子 `providers.request_ended` (契约 v1.3) | **是** |
| `server/auth.py` | `install_security` 最外层装 `ForgetKeyMiddleware` (所有实例) | **是** |
| `tests/test_byok_key_retention.py`、`tests/key_retention_support.py`、`tests/fixtures/byok_stub_upstream.py` | 新增 | 否 |
| `tests/test_p2_l1_providers.py` | 两条旧用例的观察点 (客户端改在调用内部创建) | 否 |
| `tests/test_p2_l2_integration.py` | 一条旧用例的期望 (私有档默认多一个最外层中间件) | 否 |
| `docs/design/BYOK_key_retention.md` (新)、`docs/design/P2_request_context.md` (v1.3) | 文档 | 否 |
| `.work/10_split_and_public/**`、`docs/retrospectives/**` | 证据、脚本、复盘 | 否 |

分支上每个提交都带 `[skip ci]`。合并后 push 不会触发部署; 要上线得手动派发 (只构建 → 测试端口 → 部署), 见 §8。

## 3. 测试

`tests/test_byok_key_retention.py`: 61 条。真 litellm → 本机假上游 (单独进程); 调用结束后扫整个进程的堆 (`tests/key_retention_support.py`:
所有被跟踪对象引用的 str / bytes、每个 dict 的键、各线程栈上的局部变量), 外加探针那种查法 (litellm 客户端缓存三处)。每条用例都关掉解释器的自动回收。

| 钉的是什么 | 用例 |
|---|---|
| 扫描器自己: 七种藏法都扫得出来, 拿掉后为空 | `test_scanner_finds_planted_key_…` |
| 每种形状 × 三条调用路径, 成功 | `test_success_on_every_call_path_leaves_no_holder[5 形状]` |
| 每种形状: 401 / 500 / 中途断流 / 读一段后关流 / 读流途中被取消 / 开流途中被取消 / 等回应时被取消 (9 个场景); 上游被打次数与修正前相同 (字面值) | `test_failed_and_cancelled_calls_leave_no_holder[5 形状]` |
| 超时 | `test_timeout_leaves_no_holder_and_retries_as_before[2]` |
| Starlette 式取消 (anyio 取消域) 下客户端仍关得掉 | `test_cancelled_the_way_starlette_cancels_…[2]` |
| 流开了没读就丢 | `test_stream_opened_then_dropped_…` |
| 被弃的流由我们显式关掉, 只给一轮清扫也干净, aiohttp 不报没关的连接 | `test_abandoned_stream_is_closed_for_good_…[5 形状]` |
| 没有清扫就有残留 (扫描器在真实链路上的阳性对照) | `test_without_the_sweep_a_failed_call_leaves_garbage_…` |
| 兜底清除: 注册表外、走 SDK 的前缀 (`moonshot/`); 三处都清; 短 key 不误删 | `test_backstop_…`、`test_purge_…` (8 条) |
| 服务端 key 的调用: litellm 照旧缓存、照旧写 `error_logs`, 不排清扫、不建自建客户端 | `test_server_key_call_keeps_litellm_defaults_…` |
| 清扫的定时逻辑 (两轮、一串合并、投回事件循环、刚结束的请求不提前抹) | 7 条 |
| 请求级 (真路由 + 真 litellm + 线上的日志处理链): 被拒的请求、`/api/ask` 成功、公开档 `/api/ask_stream` 成功、上游 401、续写轮失败 (两个接口)、窄重试、被长寿对象抓住的上下文 | 7 条, 每条同时检查日志文本里没有 key |
| **服务端 key (免费题) 两档各一条**: 回答照旧走 Router, 不触发任何一层 | `test_server_key_request_engages_none_of_this_on_either_tier[private / public]` |
| 最外层中间件: 200 / 404 / 500、完整的公开档应用栈上的 422、每种实例配置下都在最外层 | 5 条 |
| 真 uvicorn + 不关的连接: 响应一收完请求头里就没有 key | `test_real_uvicorn_keep_alive_connection_…` |

### 变异验证

脚本 `byok_key_retention_mutations.py` (每条变异: 先比对 sha256 → 原文恰好出现一次才替换 → 读回确认 → 跑测试 → 用保存的原始字节还原 → 再比对 sha256)。
在深度 1 的干净克隆里跑。完整的表 (summary 行、红的用例、第一条失败信息): `byok_key_retention/mutations.md`。

| 编号 | 拿掉了什么 | pytest summary | 被打红 | 第一条失败信息 |
|---|---|---|---|---|
| M01 | 不给 OpenAI SDK 形用自建客户端 (回到 litellm 自己建并缓存) | `6 failed, 129 passed in 67.74s (0:01:07)` | 是 | AssertionError: [1, 1, 1] |
| M02 | 不给 Anthropic / Gemini / DeepSeek 形用自建 http 客户端 (回到 litellm 共用的) | `16 failed, 119 passed in 145.45s (0:02:25)` | 是 | AssertionError: 预期每次调用建一个自建客户端, 共 3 个, 实际 0 |
| M03 | litellm.error_logs 照旧存 (不换成不存的 dict) | `32 failed, 103 passed in 96.68s (0:01:36)` | 是 | AssertionError: 调用结束并清扫后仍有对象持有 key: |
| M04 | 关闭后不抹掉 SDK 客户端里的 key | `12 failed, 123 passed in 111.18s (0:01:51)` | 是 | AssertionError: 调用结束并清扫后仍有对象持有 key: |
| M05 | 同步路径用完不关客户端 | `12 failed, 123 passed in 53.44s` | 是 | AssertionError: HTTPHandler 用完没关 |
| M06 | 异步路径用完不关客户端 | `18 failed, 117 passed in 53.61s` | 是 | AssertionError: AsyncHTTPHandler 用完没关 |
| M07 | 异步关闭不屏蔽取消 (anyio 取消域里关不掉) | `2 failed, 137 passed in 54.91s` | 是 | AssertionError: 被取消的请求里, 关闭步骤没做完 |
| M08 | 兜底清除什么都不做 | `8 failed, 127 passed in 52.65s` | 是 | AssertionError: 兜底清除没有命中: [0, 0] (前提变了: 该前缀不再进缓存?) |
| M09 | 清扫到点了但不回收 | `35 failed, 100 passed in 183.20s (0:03:03)` | 是 | AssertionError: 调用结束并清扫后仍有对象持有 key: |
| M10 | 清扫只做一轮 (第二轮是余量: 实测场景一轮已够, 所以只有钉定时逻辑的用例会红) | `6 failed, 129 passed in 57.02s` | 是 | assert 1 == 2 |
| M11 | 清扫时不抹请求上下文 | `3 failed, 132 passed in 50.70s` | 是 | AssertionError: assert (Credentials(api_key=***, api_base=None) is None) |
| M12 | 刚结束的请求在最近一轮就被抹 (不等满一个间隔) | `1 failed, 134 passed in 49.24s` | 是 | AssertionError: 刚结束 0.05 秒就被抹了 |
| M13 | 请求结束时不通知 providers (request_context._end) | `7 failed, 128 passed in 44.26s` | 是 | AssertionError: 带 key 的请求结束后没有排清扫 |
| M14 | request_ended 登记了但不排清扫 | `9 failed, 126 passed in 42.82s` | 是 | AssertionError: assert (Credentials(api_key=***, api_base=None) is None) |
| M15 | 中间件: 带 key 头的请求结束后不排清扫 | `4 failed, 131 passed in 48.92s` | 是 | AssertionError: 带 key 头的 200 请求结束后没有排清扫 |
| M16 | install_security 不装这个中间件 | `3 failed, 132 passed in 48.70s` | 是 | AssertionError: {}: 最外层是 SecurityHeadersMiddleware |
| M17 | 开了流却没读就丢掉时不兜底 | `1 failed, 134 passed in 53.16s` | 是 | AssertionError: AsyncOpenAI 用完没关 |
| M18 | 非流式 / 开流失败 / 开流途中被取消时不释放客户端 | `12 failed, 123 passed in 75.33s (0:01:15)` | 是 | AssertionError: [0, 0] |
| M19 | 带 key 的请求进来时不先装「不存」(只在 BYOK 调用时装) | `1 failed, 134 passed in 51.35s` | 是 | AssertionError: 带 key 的请求进来后 error_logs 仍会存 |
| M20 | BYOK 调用时不装「不存」(只在请求进来时装) | `22 failed, 113 passed in 81.43s (0:01:21)` | 是 | AssertionError: 调用结束并清扫后仍有对象持有 key: |
| M21 | 中间件不装「不存」 | `3 failed, 132 passed in 50.73s` | 是 | AssertionError: assert <class 'dict'> is <class 'server.providers._NoStore'> |
| M22 | 流提前结束时不显式关响应和生成器 (留给回收器的终结器链) | `5 failed, 130 passed in 54.48s` | 是 | AssertionError: 事件循环收到了没关干净的报告: ['Unclosed connection', 'Unclosed connection'] |
| M23 | 中间件不把 key 头从连接的头列表里拿掉 | `1 failed, 134 passed in 52.38s` | 是 | AssertionError: 连接还开着, 请求头里的 key 还在: |
| M24 | 兜底清除按子串匹配 (不是整段 api_key=<key>) | `6 failed, 133 passed in 52.71s` | 是 | AssertionError: 应当只清掉它自己的那一项, 实际清掉 8 项 |
| M25 | 被丢掉的流只抹 key、不关客户端 | `1 failed, 134 passed in 49.21s` | 是 | AssertionError: AsyncOpenAI 用完没关 |
| M26 | Gemini 形: 第一次读到数据后不再去找响应对象 | `1 failed, 134 passed in 52.52s` | 是 | AssertionError: 事件循环收到了没关干净的报告: ['Unclosed connection', 'Unclosed connection'] |
| M27 | 中间件只清 scope 里现在的头列表, 不清服务器原来的那个 (Starlette 读头后两者不是同一个) | `1 failed, 134 passed in 52.51s` | 是 | AssertionError: 连接还开着, 请求头里的 key 还在: |
| M28 | 从流包装里取到的对象不验类型就关 (可能关到共用的 http 客户端) | `1 failed, 134 passed in 53.04s` | 是 | AssertionError: assert [('NoneType',...eType', None)] == [('NoneType',...eType', None)] |
| M29 | 关上游响应那一步不屏蔽取消 | `2 failed, 137 passed in 54.13s` | 是 | AssertionError: 被取消的请求里, 关闭步骤没做完 |
| M30 | 关闭客户端屏蔽取消但没有时间上限 | `1 failed, 138 passed in 53.65s` | 是 | asyncio.exceptions.CancelledError |

30 条变异, 最终 30 条被打红。

第一次运行 (代码 `7f6999b`) 28 条里 27 条被打红, **M07 存活**: 「关闭客户端时不屏蔽取消」拿掉以后原来的用例照样绿 —— 真客户端在当前依赖版本下关闭时不会挂起,
用真链路分辨不出有没有屏蔽。补了用「关闭时一定挂起」的假对象钉这一条的用例 (连同关闭的时间上限), 在代码 `71df58b` (只比 `7f6999b` 多测试) 上补跑 M07 / M24 / M29 / M30, 都被打红。
上表每条取的是最后一次运行的结果。

## 4. 端到端 (没有写出 + 真服务器上的堆)

`byok_key_retention_e2e.py`: 真应用 (`server.main:app`, 公开档) + 真 uvicorn (uvloop, 与本进程同进程) + 真 litellm; 访客是单独的子进程; 服务商是本机假上游。
检查项与 `p3_4c_key_e2e.py` (分支 `hakupao/public-productize`, 提交 `fcd8613`) 相同 —— 响应体、响应头、日志、数据目录里找假 key ——
另加服务进程的全堆扫描 (解释器的自动回收关着 = 空闲服务器的最坏情况)。

与原脚本的差别: 原脚本把假 key 发给了真实服务商, 所以只走得到 401; 这里注册表的官方地址在进程内改指本机假上游 (只换主机),
所以成功 / 401 / 500 / 中途断流 / 访客中途断开 / 上游在报错里回显 key / 超时 / 续写轮失败 / 422 / 连接不关 都走到了。四把假 key 的形状与原脚本相同
(通义那把没有任何已知形状, 脱敏只能靠精确匹配)。

完整报告: `byok_key_retention/e2e_report.md`。

```bash
# 数据根 = 主仓 data/chroma 的副本 (删掉 study* 集合), 放在检出目录之外; 服务端 key 只读自主仓的 .env (两个键)
PORT=8793 .venv/bin/python .work/10_split_and_public/evidence/checkpoints/byok_key_retention_e2e.py <数据根> <报告.md> <日志文件>
```

结果 (代码 `7f6999b`, 事件循环 uvloop): **35 个场景, 响应体、响应头、日志、日志里 key 的前 14 位、数据目录五项全部为「否」; 请求结束并清扫后服务进程里持有 key 的对象全部为 0。**

| 场景 | 服务商 × 接口 | 条数 |
|---|---|---|
| 上游 401 / 成功 / 上游 500 (开流失败, 带异常打日志) / 中途断流 / 访客中途断开 | anthropic、qwen、gemini、deepseek × `/api/ask_stream` | 20 |
| 上游 500 且在报错里回显 key (带异常打日志) / 上游 401 且回显 key | qwen、anthropic、gemini × `/api/ask_stream` | 6 |
| 续写轮失败且上游回显 key (带异常打日志); 续写轮失败; 成功; 上游 401; 超时 | `/api/ask` (非流式) | 5 |
| 超时 | anthropic × `/api/ask_stream` | 1 |
| 请求体不合法 (422, 走不到接口) | `/api/ask` | 1 |
| 成功, 之后连接不关 (keep-alive) | gemini × `/api/ask_stream`、qwen × `/api/ask` | 2 |

- 脱敏确实被考到了: 日志里上游回显的那句「Incorrect API key provided: …」出现 4 次, 4 次后面都是脱敏占位; 带异常栈的日志 8 处; 整份日志里搜不到任何一把假 key 的片段。
- keep-alive: 响应发完 0.3 秒后堆里有 3 处 / 6 处 (清扫还没到); 两轮清扫后 0 处, **此时 uvicorn 仍开着这条连接** (报告里写了连接数); 连接关掉后 0 处。
- 出站调用: 访客的 key → 本机假上游 42 次; 服务端 key → 真实服务商只有检索用的 embedding 34 次 (与 `p3_4c_local_public.sh` 相同的做法; 没有服务端 key 的答题调用)。
  整个任务期间端到端共跑了 5 遍 (另 4 遍是修正过程中的), embedding 调用合计约 150 次。
- 回收一次的耗时 (这个实例的堆, 约 55.7 万个被跟踪对象): 86–98 毫秒 (机器同时在跑别的任务); 机器空闲时量到 57–66 毫秒。

## 5. 独立审查 (规则 D)

审查者 `oh-my-claudecode:security-reviewer` (opus), 与实现者不同的 agent 类型和会话; 只读, 自己写实验脚本复现。

| 轮次 | 被审提交 | 结论 | 发现 | 处置 |
|---|---|---|---|---|
| 第 1 轮 | `eee2423`、`c3f2adb` | **PASS-with-fixes** (阻断 0、应修 2、建议 4) | 应修 1: keep-alive 连接空闲期间 uvicorn 的连接对象一直拿着带 key 的请求头 (活对象, 清扫管不到); 设计文档里「实测已经没有」不成立 —— 端到端脚本那次扫描其实发生在连接已被关掉之后。应修 2: 兜底清除按子串匹配, 一个字母的 key 会把缓存里全部客户端 (含服务端 key 的) 清掉。建议: 流开了没读就丢时客户端没关; 清扫可被任何带 key 头的请求触发; 上下文抹掉后打出的日志只剩通用脱敏规则, `sys.unraisablehook` 不经过脱敏; 文档几处不准 | 两条应修都改了 (`8677368`、`1f57dc3`); 建议 1、2、4 改了; 建议 3 记待办 |
| 第 2 轮 | `8677368`、`1f57dc3` | **PASS** (阻断 0、应修 0、建议 4) | 第 1 轮两条应修实测已解决 (keep-alive: 直接检查 5/5 → 0/5, httptools 与 h11、普通与流式响应都量了, 管线化下不会清到下一个请求的头; 短 key: 服务端缓存 5 项 → 5 项)。新改动 (显式关闭上游响应) 没查到关错对象 / 重复关出错 / 拖累正常读完的流 / 取消时卡住。建议 A: 取到的对象没验类型, 以后可能关到共用客户端; B: 屏蔽取消的关闭没有超时上限; C: 关闭任务没留引用; D: key 含逗号时缓存键那部分匹配不上 (靠对象上的 key 相等兜住) | A、B、C 改了 (`7f6999b`, 各有用例 / 变异); D 与「key 最小长度」一起记待办 (要改 `check_model` 的对外行为) |

| 第 3 轮 | `7f6999b` (只看 `server/` 的这次改动) | **PASS** (阻断 0、应修 0、建议 2) | 三条加固实测: 关闭超时到了 key 照样抹、不会变成别的异常抛给调用方; 后台关闭任务的集合有上限、异常都接住; 类型检查没有挡掉该关的对象 (四种形状取到的仍是本次调用自己的生成器与响应), 也挡住了共用客户端。建议 E: 5 秒上限是关生成器与关响应两步共用的; F: 关闭超时目前不打日志 | 都没做, 记待办 (之后 `server/` 没有再改) |

`7f6999b` 之后的提交没有再动 `server/`, 所以三轮审查覆盖了 `server/` 的全部改动。

第 1 轮的应修 1 照审查者建议的改法 (只清 `scope["headers"]`) 在真应用上不够, 是端到端量出来的: Starlette 第一次读请求头时会把 scope 里的 list 换成拷贝。
现在中间件进来时先记下服务器原来的 list, 结束时两个都清; 审查者在第 2 轮用自己的实验确认了。

## 6. 两种检出 + 干净克隆

| 检出 | 命令 | 结果 |
|---|---|---|
| 工作区 (没有 `.env`、没有 `data/study`), 代码 `7f6999b` | `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs` | 3702 passed, 61 skipped (都是 `local_data`) |
| **深度 1 克隆 + 独立 venv** (`git clone --depth 1` + `git submodule update --init --depth 1` + `uv sync --extra dev`; 没有 `.env`、没有 `data/`), 代码 `71df58b` | 同上 (环境里去掉了 `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`) | **3706 passed, 61 skipped, 0 failed** |
| 同一个克隆, 放一个指向主仓 `.env` 的符号链接 (只读), 跑完拿掉 | `pytest tests/test_byok_key_retention.py tests/test_p2_l1_providers.py tests/test_p2_l2_integration.py tests/test_p2_l1_byok_wire.py tests/test_p2_seam_characterization.py tests/test_p2_9_fixes.py tests/test_p2_9_public_e2e.py tests/test_p2_l2_quota.py -q -o addopts=""` | 258 passed |
| 同一个克隆, 没有 `.env` | 上面全量里已包含这 8 个文件 | 通过 |

基线 `4fe4694` 上没有单独跑过全量; 按 3706 − 新增的 61 条推算是 3645 passed。新测试文件单独跑约 50 秒 (实测), 即全量多出这么多。

端到端与探针是在 `7f6999b` 上跑的; 之后的提交没有再动 `server/` (`git diff 7f6999b..HEAD -- server` 为空), 只动了测试、脚本和文档。
修正过程中这条新测试文件出现过一次偶发红 (克隆里 6 次红 2 次): 根因是被弃的流要靠回收器连着几轮回收才放得掉 —— 已改成显式关闭;
之后这个文件完整跑过 12 次 (工作区 8 次、克隆 4 次: 两次变异基线、全量、带 `.env` 的一组), 没有再红。

`node --test webchat/tests/*.test.mjs` 没有跑: 这次没有碰 `webchat/`。两条检索闸没有跑: 没有碰检索。

## 7. 仍未验证 / 没有覆盖

- 线上容器里没有量过 (不许碰): 回收一次的耗时是在本机起的公开档实例上量的 (堆的大小应当接近, 但 CPU 不同)。
- 已释放内存里的残留字节、C 扩展内部的缓冲 (TLS、uvloop 的读缓冲、http 解析器): 扫描看不到, 语言层面也清不了。
- 没有向真实服务商发过带 key 的请求 (任务约束): 各服务商真实的报错文本、真实的流结束方式没有走过; 假上游的回应格式是照 litellm 能解析的最小形状写的。
- `gemini/` 形在「开了流、第一段还没读到就被取消」时拿不到响应对象去显式关闭: 不留 key, 但 aiohttp 会打一行「Unclosed connection」(不含 key)。
- 清扫期间由 asyncio / aiohttp 打出来的告警只经过按形状匹配的脱敏; `sys.unraisablehook` 不经过脱敏。没有观察到这些消息里出现 key。已记待办。
- 注册表之外的前缀 (运营方换注册表): 走 SDK 的由兜底清除负责 (实测 `moonshot/`); 不走 SDK 的其它 http 形状仍用共用客户端, 访客断开时连接留到上游发完或读超时。
- README 里「自带 key 尚未实现」的说法过时了, 没有动 (文案由另一个会话负责)。
- 本分支较早的两个提交 (`8677368`、`68a639d`) 里各有一行带本机用户名的绝对路径 (审查任务书里的检出路径、探针输出里的临时目录); 头提交里已经改掉, 但历史里还在。
  主干上本来就有 58 个文件含同样前缀的路径, 所以不是新的一类暴露; 要不要在合并时压成一个提交由协调方定 (改写历史会让文档里引用的提交号失效, 没有自行改写)。

## 8. 上线时要知道的

- 三个 `server/` 文件都在部署路径过滤里。分支提交都带 `[skip ci]`; 合并提交也要带, 之后手动派发。
- **界面那条分支 (`hakupao/public-productize`, 页面写着「服务器只在内存中使用, 不写入磁盘、不写入日志」) 要和这次修正在同一次部署里上线** (两位审查者的要求, 协调方转达)。
  那句话修正前后都成立; 修正管的是「在内存里留多久」。
- 这次改动也会进私有站: 最外层多一个中间件 (没带 key 头的请求原样通过); 私有站没开自带 key, 其余代码走不到。
- 每个带 key 头的请求结束后, 进程会停两次, 每次约 60–100 毫秒 (本机实例上量的)。
- 升级 litellm / openai / aiohttp 之后重跑三样: 测试、探针、端到端 (命令在设计文档末尾)。
