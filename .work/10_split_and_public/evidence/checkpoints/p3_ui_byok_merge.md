# 界面 (3.4c) + 自带 key 留存修正两条分支合进本地 main —— 第一段 (2026-11-29)

这一段只做: 合并、本机验收、独立审查、推送前检查。**没有 push、没有构建、没有部署**, 没有动虚拟机、线上站、Gitea 变量。
先例: `p3_tunnel_leg_merge_deploy.md` (两条分支各自全绿、合并后红 5 条)、`p3_stageDE_second_attempt.md` (守卫用例只在有本机 `.env` 的检出里红)。

## 授权

**主人的选择** (2026-11-29 在协调方的待办项上亲自选的; **经待办项转达**, 执行会话没有直接听到, 照派单登记):
- 问:「可以合并这两条分支、构建新镜像并部署到私有站和公开站吗？」→「可以」。选项说明里的顺序: 合并两条分支 (各压成一个提交) → 推送 → 只构建 → 测试端口验证 → 正式部署 (私有站换新镜像; 公开站第一次在运行中的状态下部署)。
- 界面分支的验收 (PLAN 3.4c「用户审一版截图」): 主人看过截图后回答「可以」。
- 这一段只用到其中的「合并」。

**协调方 (bot) 受托代裁** (不是主人逐条裁定):
- 两条都用 squash 各压成一个提交: 各自早期提交的留档文件里有带系统用户名的本机绝对路径 (分支头已是占位写法)。主干原有的含同类路径的旧文件不在这次范围内。
- squash 提交和之后的提交都带 `[skip ci]` (公开部署开关开着)。
- 留档文件的冲突「两边的新增都保留」; 代码或测试文件有冲突就停。
- 仓库根 `README.md` 里「自带 key 尚未实现」的过时说法这次不改 (README 在部署路径过滤里, 留到开放时一起改)。
- 两条分支各自的受托代裁: `_progress.json` 的 `decisions_2026_11_27_delegated.byok_key_retention_2026_11_29`、`.p3_4c`。

## 第 0 步: 起点

| 项 | 结果 |
|---|---|
| 本仓 | main = `9480a90`, 领先 origin/main (`af076ba`) 5 个提交, 工作区干净 |
| 分支 HEAD | `hakupao/byok-key-retention` = `2bb093e`, `hakupao/public-productize` = `7b6d78d`, 与派单一致; 两条的 merge-base 都是 `4fe4694` |
| 两条分支都改的文件 | 4 个, 都在 `.work/` 下: `_progress.json`、`trace.jsonl`、`p3_4c_key_e2e.py`、`p3_4c_key_memory_probe.py` (后两个两边 blob 相同: `156a55c`、`d49ea0a`) |
| 同一个测试文件 / 夹具 / conftest | **没有**。服务端分支改 `tests/test_p2_l1_providers.py`、`tests/test_p2_l2_integration.py`, 新增 `tests/test_byok_key_retention.py`、`tests/key_retention_support.py`、`tests/fixtures/byok_stub_upstream.py`; 界面分支改 `tests/test_model_switching.py`, 新增 `tests/test_webchat_{i18n_browser,page_claims}.py`、`tests/fixtures/webchat_{ui_probe.py,private_baseline.json}`; 两边都没有动 conftest |
| 主干在基点之后的 3 个提交 | 只有文档 (3.5 抽检), 与两条分支重叠的只有 `_progress.json`、`trace.jsonl` |

## 第 1 步: 合并 (两个提交, 都带 `[skip ci]`)

| 提交 | 内容 | 核对 |
|---|---|---|
| `9281c2b` | `hakupao/byok-key-retention` 的 squash (27 个文件) | 除两个留档文件外 25 个文件的 blob 与分支头相同; 红线闸 CLEAN |
| `8f0c689` | `hakupao/public-productize` 的 squash (72 个文件; 两个 key 探针上一个提交已带入, 内容相同) | 除两个留档文件外 72 个文件的 blob 与分支头相同; 红线闸 CLEAN (37 个文本文件) |

- 提交信息自己写的, 没有用 git 预填的 squash 信息 (里面有原分支全部提交的标题)。
- `git diff --name-only 9480a90 HEAD` 正好等于两条分支改动路径的并集 (97 个文件)。
- **冲突**: 两次都只有 `_progress.json` 和 `trace.jsonl` (三方都往里追加)。**代码和测试文件没有冲突。**
  - 没有手改冲突标记, 用 `p3_ui_byok_merge_json3way.py` 按 JSON 结构做三方合并 (基点 `4fe4694`): dict 逐键合并; 列表里基点已有的项只许一边改、两边追加的项 ours 在前 theirs 在后; 规则之外的情形报错。
  - `trace.jsonl`: 基点 51 行 + 主干 2 + 服务端分支 1 + 界面分支 2 = 56 行, 每行合法 JSON。没有按 ts 重排 (原文件本来就不是按 ts 有序的)。
  - 机械核对: 每一方相对基点的新增行都在合并结果里 (`diff` 基点与各方的新增行数 —— 第一次: `_progress.json` ours 57 / theirs 26, `trace.jsonl` 2 / 1; 第二次: 82 / 67, 3 / 2; 合并结果里缺的都是 0); 合并结果相对 ours 被删的行只有「补了行尾逗号」和界面分支自己改写的那一条 `todo_later` (窄屏一条标成已处理)。
- **带用户名的路径**: 两次 squash 的暂存新增行里含本机账号名的 0 行, `/Users/<名>`、`/home/<名>` 形状的 0 行 (提交之前查的)。

## 第 2 步: 两条线的接缝

界面写「服务器只在内存中使用, 不写入磁盘、不写入日志」; 服务端修正管的是「在内存里留多久」。核对结果:

| 看的是什么 | 结果 | 依据 |
|---|---|---|
| 服务端新增代码有没有新的写盘 / 写日志路径会带出 key | 没有。新增 5 条 `log.warning`, 只带类型名或条数; 没有写文件 | `git diff -U0 4fe4694 HEAD -- server/` 的新增行 |
| 请求头名 | 两边都是 `X-LLM-Api-Key` | `server/providers.py:32`、`webchat/js/byok.js:10` |
| 界面读的 `/api/info` 字段服务端有没有 | 都有。`server/router.py`、`quota.py`、`instance.py`、`main.py` 自基点没有变; `webchat/js/byok.js` (归一化 `/api/info` 的那一段) 界面分支也没有改 | `git diff --stat 4fe4694 HEAD -- <文件>` 为空 |
| 新加的最外层中间件 `ForgetKeyMiddleware` 对前端的请求 | 不带 key 头的请求原样通过、不排清扫; 前端只在 `POST /api/ask_stream` 带 key 头 (全前端 3 处 `fetch`: `/api/info`、`/api/flag`、`/api/ask_stream`) | 探针 (下) |
| `tests/test_webchat_page_claims.py` 对 `server/*.py` 的字面断言 | 合并后的服务端源码上全部通过; 其中一条的证明力变弱 (审查 LOW-3, 下) | 三趟全量 + 审查者的变异 |

**探针** `p3_ui_byok_merge_seam_probe.py` (深度 1 克隆里跑, 两档各一个子进程, 最小环境): 私有档、公开档各 8 个路径 (首页、5 个静态文件、`/api/info`、`/api/health`) × 不带 / 带一个假 key 头 ——
状态码、正文、响应头相同, 最外层是 `ForgetKeyMiddleware`, 带头的请求各排 1 次清扫、不带头 0 次; 前端要的 `/api/info` 字段都在 (公开档 7 个键, 私有档 19 个键)。结果 PASS。
- 唯一的差异: 公开档 `/api/info` 带 key 头时 `quota.byok` 是 true (随之 content-length 差 1)。这是 `server/quota.py` `info_fields` 原有的行为 (基点就有), 不是中间件带来的; 前端请求 `/api/info` 时不带 key 头。探针把它写成「只允许这一处差异」。
- 探针自己的变异 (`p3_ui_byok_merge_seam_probe_mutations.py`, 在克隆里): **5 / 5 被打红** —— 不装中间件 / 带头不排清扫 / 不带头也排清扫 / 进应用前就把头拿掉 / 带头的静态文件请求回 404; 基线与还原后都 PASS。
- 审查之后我删掉了探针里一条永真的断言、改了文件头说明 (第 4 步 LOW-2); **改完的、已提交的版本又在克隆里跑了一遍**: 探针 PASS, 变异 5 / 5 被打红, 跑完克隆 `git status` 干净。
- 探针没有覆盖 `/api/ask_stream` (SSE) 和 `/api/flag`: 流式那一路由 `tests/test_byok_key_retention.py` 的 `test_ask_stream_*_leaves_no_holder` 钉着; 审查者另用真 uvicorn 实测 (下)。

**发现: 两条线的记录对不上一处** —— 3.4c 的裁定 P4 写「部署时用 `p3_4c_key_memory_probe.py` 复验」; 服务端 checkpoint (`byok_key_retention.md` §1) 写明这个探针**不能用来验收修正**: 它直接调 `litellm.acompletion`, 不经过 `server/providers.py`, 修正前后输出相同, 合并后再跑仍会报「缓存里有 key」。
验收要用 `byok_key_retention_e2e.py` 或 `byok_key_retention_survey.py`。已记入 `todo_later`, 口径由协调方改。**这一段没有跑这两个脚本** (e2e 要一份删掉 study* 集合的 chroma 副本, 检索的 embedding 会带服务端的真 key 出站; 不在这一段的范围里), 跑的是测试和变异。

## 第 3 步: 本机验收 (都在 `8f0c689` 上)

| 条件 | `pytest -m "not slow"` | 说明 |
|---|---|---|
| 主仓文件夹 (本机 `.env` 18 个 `SDTM_RAG_` 键 + 数据; 没有 playwright) | **3778 passed / 0 failed / 3 skipped** | 3 个 skip 都是要 playwright 的浏览器测试文件 (整文件 skip) |
| 深度 1 克隆 + 独立 venv (没有 `.env` / 研究数据 / 索引 / playwright; = CI 的条件) | **3719 passed / 0 failed / 62 skipped** | skip = 本机数据类 59 + 浏览器文件 3 |
| 同一个克隆, 装 playwright + 一行 `.env` (`SDTM_RAG_AUTH_ENABLED=false`) | **3797 passed / 0 failed / 59 skipped** | playwright 类 skip 0: 浏览器用例真的在跑 (静态文件经过真 uvicorn + 真 `create_app()` + 新中间件) |
| 前端 `node --test webchat/tests/*.test.mjs` (node v26) | **130 通过 / 0 失败** | |
| 主仓文件夹, 登记提交之后再跑一趟 (`6060aeb`: 本文件补这几行之前的那个版本; 之后只改了本文件, 见「结束状态」) | **3778 passed / 0 failed / 3 skipped** | 同第一行 |

数字对得上各自的记录: 主仓 3704 (合并前; `_progress.json` log 里 `P3-tunnel-http2-pin` 一条的记录) + 61 + 13 = 3778; 克隆 3658 (界面分支) + 61 = 3719 = 3706 (服务端分支) + 13; 带 playwright 3736 + 61 = 3797。

- 接缝相关的 5 个文件先单独跑过 (主仓): `tests/test_webchat_page_claims.py tests/test_byok_key_retention.py tests/test_p2_l2_integration.py tests/test_model_switching.py tests/test_p2_l1_providers.py` → 228 passed。
- **合并后重跑的变异** (都在克隆副本里, 副本自己的 venv, 跑完 `git status` 干净):
  - 服务端, 与中间件 / 请求结束钩子有关的 6 条 (M13 / M15 / M16 / M21 / M23 / M27): **6 / 6 被打红**, 红的用例与分支上的表相同。
  - 界面全套 (`p3_4c_mutations.py`, 含页面承诺核对那一组): **56 / 56 判 RED (对)**; 变异前后四组测试都全绿 (node 130、claims 13、browser 73、model 76)。
- 主仓 `data/`: 跑之前、之后各记一次 2090 个文件的大小与修改时间, 以及备份目录之外 1725 个文件的 sha256。**只有 `data/chroma` 下 9 个文件的修改时间变了**, 其中 `chroma.sqlite3` 和 2 个 `data_level0.bin` 内容有变、大小不变 (chromadb 打开索引时自己改写, 与前两次合并记的现象相同); `data/study`、`data/meta` 0 变化; `check_index_freshness` OK (`477bac3ce565…`)。全部跑完之后 (主仓共两趟全量、一趟 5 个文件、两次 freshness) 又拿最初的记录比了一次: 结果相同 —— 仍只有那 9 个文件的修改时间变了, 0 个文件大小变化, 内容有变的仍是那 3 个。

## 第 4 步: 独立审查 (规则 D)

`oh-my-claudecode:code-reviewer` (opus), 只读, 实验在它自己的克隆里做; 任务书 `../subagent_prompts/review_ui_byok_merge.md`。范围只有合并本身: 冲突处理与 squash 是否忠实 / 两条线的接缝 / 合并后有没有哪条测试的含义被改变。

结论 **PASS**: CRITICAL 0 / HIGH 0 / MEDIUM 0 / LOW 4。

| # | 意见 | 处置 |
|---|---|---|
| LOW-1 | 三方合并脚本有两条路径会悄悄合并不报错 (基点是标量而两边改成不同的 dict; 一边删一项再补一项时按位置合并会挂错记录)。这次的产物没走到这两条路径 | **已改** (dict 分支要求基点是 dict 或没有这个键; 列表里两边都改了基点已有的同一项 → 报错)。改后的脚本重做两次合并, 输出与 `9281c2b`、`8f0c689` 里的两个文件逐字节相同; 审查者的两个反例现在都报错 |
| LOW-2 | 接缝探针没有覆盖 `/api/ask_stream` (SSE) 和 `/api/flag`; 有一条断言基本永真 | 永真的断言**已删**, 没覆盖的范围写进探针文件头。没有补流式用例: 审查者自己用真 uvicorn 实测了 (流不被截断; 中间件的收尾在最后一个分块发出之后; 流开着时路由里读得到 key 头; 同一条长连接的下一个请求看不到; 首字节时间与不带头时相同), 走完整中间件栈的 SSE 用例也通过。记入 `todo_later` |
| LOW-3 | `tests/test_webchat_page_claims.py` 里「接口地址是本站预设的」那条字面断言合并后证明力变弱: 把 `_own_openai_client` 的 `base_url=t["api_base"]` 改成 `None`, 这条仍绿, 是 `test_p2_l1_providers.py::test_operator_env_base_cannot_redirect_user_key` 红 5 条 | **没有改** (测试文件属于分支内容, 这一段不夹带改动); 承诺本身有行为测试守着。记入 `todo_later` |
| LOW-4 | 推送前检查脚本: PNG 按净差异取文件名并从工作区读; 文件路径本身不参与扫描 | **已改** (PNG 逐提交用 `git show` 读; 路径也扫) |

审查者确认过没有问题的 (摘要): 改动集合 = 两条分支路径的并集; 除两个留档文件外逐字节一致 (含文件模式); 没有被两边同时改的代码 / 测试 / 夹具 / conftest; 它自己另写的三方核对脚本对两个留档文件报 0 问题; 服务端新增代码没有新的写盘 / 写日志路径; 界面引用的字段、请求头、拒绝码服务端都有; 按中间件位置做断言的只有 `test_p2_l2_integration.py` 一处, 服务端分支已同步改过; `test_byok_key_retention.py` 每条用例前都还原 `error_logs`、恢复自动回收、取消清扫定时; 几种文件顺序下相关测试都通过。
审查者下不了结论的: 真浏览器闸 (它的副本没装 playwright —— 这一项我在第 3 步的第三种条件里跑了); 线上两档的真实配置; 推送前检查脚本的实际输出 (它没有运行, 因为脚本会读主仓 `.env`)。

## 第 5 步: 推送前检查

脚本 `p3_ui_byok_merge_prepush_scan.py`: 逐提交扫 `git log -p` 的新增行和提交信息; 本机账号名、全名、提交者邮箱、`.env` 里的取值在运行时读取, 不写在脚本里、不打印。输出见本文件末尾「推送前检查的输出」(最终范围, 含本提交)。

- **阳性对照**: 在临时仓里放入每个口径应命中的内容 (含路径里带账号名的目录), 每一项都数到了, 退出码 1。第一次对照时 `.env` 取值那一项是 0 —— 我写的排除条件把 40 个字符以内的纯字母数字值都排除了 (短口令类会漏比对); 改成按键名 (KEY / SECRET / TOKEN / PASS 等) 加长度判断后数到。
- 改完后在真实范围里 `.env` 取值一度命中 6 行: 是 `.env` 里三个模型名配置 (「服务商/模型名」形状的公开标识) 出现在 `tests/fixtures/webchat_ui_probe.py`。这类值不是密钥, 已从比对里排除; 参与比对的是 8 个密钥类取值 (服务商 key、口令类、会话密钥), **0 命中**。
- **只计数、不由我放行的**: 完整密钥形状 7 行, 3 种假值 ——
  ① `p3_4c_shots.py` 里截图时填进 key 框的演示值 (`sk-` + `ant-` 开头, 共 30 个字符, 以 `not-a-real-key-000` 结尾), 1 行; ② `tests/test_webchat_i18n_browser.py` 里的 `sk-` + `test-0000`, 1 行;
  ③ `webchat/tests/app_tier.test.mjs` 里的 `sk-` + `abc123`, 5 行。都不是真 key (这里拆开写, 是为了不让本文件自己再多出完整形状)。公开仓库的扫描器以前对假值报过警 (`p3_tunnel_leg_merge_deploy.md`「收尾阶段的一处测试改写」), 要不要改成运行时拼接由协调方定。
  服务端分支的假 key 都是运行时拼的 (源码里没有完整形状)。
- **截图 PNG 35 张**: 数据块只有 IHDR / IDAT / IEND, 没有 tEXt / iTXt / zTXt / eXIf 等元数据块, IEND 之后没有多余字节, 原始字节里没有本机标识。
  画面内容: 我目视看了 7 张 —— 05 (设置面板带自己的 key: key 框是打码圆点)、07 (展开来源: 来源是知识库相对路径)、15 (英文关于页全文)、22 (手机关于页)、24 (手机已回答)、29 (私有档桩的关于页)、`before/before_desktop_zh_settings` ——
  都没有本机路径或邮箱; **其余 28 张没有逐张看** (公开档的图来自本机起的公开档实例, 私有档对照图用的是浏览器侧的桩数据; 主人已审过全部截图)。所以「拦截项 0」对截图画面只覆盖到这 7 张。
- 不拦截的: 不含用户名的机器路径 (如 `p3_4c_local_public.sh` 里主仓 `.env` 的默认位置)、本仓早已公开的内网地址。

## 待推送的提交 (下一个会话 push 前请再跑一遍第 5 步的脚本)

| 提交 | `[skip ci]` | 命中部署路径过滤的文件 |
|---|---|---|
| `45c63d7` 隧道演练第 6 步 (文档) | 是 | 0 |
| `4fe4694` 连接器固定用 http2 | 是 | 1: `deploy/container/compose.tunnel.yml` |
| `5ccffa8`、`6e2f9be`、`9480a90` 3.5 抽检 (文档) | 是 | 0 |
| `9281c2b` 服务端 squash | 是 | 3: `server/auth.py`、`server/providers.py`、`server/request_context.py` |
| `8f0c689` 界面 squash | 是 | 14: `webchat/app.js`、`index.html`、`style.css`、`js/{about,flag,i18n,notices,render,stream,ui}.js`、`tests/{app_tier,i18n,notices}.test.mjs`、`tests/zh_pre_3_4c.json` |
| 本提交 (登记 + checkpoint + 4 个脚本 + 任务书) | 是 | 0 |

头提交 = 本提交 (带 `[skip ci]`)。路径过滤取自 `.gitea/workflows/sdtm-rag.yml` 的 `on.push.paths`。合计 18 个文件命中; 全部提交都带标记, push 本身不应触发运行 (推后照样观察)。

## 仍未验证的事项

1. **两个 squash 的新测试从没有在 CI 的 Linux runner 里跑过**。`tests/test_byok_key_retention.py` 用单独进程的假上游、真 uvicorn、回收时机; 上一次合并就有一条只在 runner 里红的用例 (job 容器的 1 号进程不回收孤儿)。本机没有 docker, 虚拟机这一段不许碰, 只构建会是第一次。
2. **服务端端到端 / 探针矩阵 (`byok_key_retention_e2e.py`、`byok_key_retention_survey.py`) 没有在合并后的代码上重跑** (上文第 2 步)。合并后 `server/` 三个文件与服务端分支头逐字节相同, 界面分支没有动 `server/`。
3. 线上的一切: 新镜像、私有站换镜像、公开站在运行中的状态下的那条部署路径 (第一次)、带 key 头的请求结束后两次各约 60–100 毫秒的停顿在线上容器里是多少。
4. 真浏览器只有本机 Chrome (playwright 的 chromium); Firefox / Safari / 真手机没有测 (界面分支原有的缺口)。
5. 自带 key 的**成功**路径没有用真 key 走过 (两条分支原有的缺口, 3.5 的冒烟会走到)。
6. 截图有 28 张我没有逐张目视 (上文)。
7. 审查留下没有改的: LOW-3 (字面断言的证明力), LOW-2 的流式用例。**审查之后我对三个辅助脚本做的修改 (LOW-1 / 2 / 4 的处置, 以及推送前检查脚本的 `.env` 取值筛选) 没有再送审**; 审查者也没有运行过推送前检查脚本 (它会读主仓 `.env`), 只读了代码。合并产物不受影响 (改后的三方合并脚本重做两次合并, 输出与已提交的逐字节相同); 推送前检查脚本的依据是阳性对照 (每个口径都数到) 和独立 grep 的交叉核对。
8. `docs/PROGRESS.md` 里公开站的现状 (「没有任何路由和 DNS 记录, 仍访问不到」) 这次没有动; 派单说现在公开站有访问限制、只有主人能进 —— 这不是我核实得了的, 由协调方更新。
9. 仓库根 `README.md` / `README_CN.md` 里「自带 key 尚未实现」的说法仍是旧的 (按裁定不改)。

## 小结 (规则 C)

- **保留下来的做法**: 合并前先用 `git merge-tree` 预演冲突; 留档 JSON 按结构做三方合并而不是手改冲突标记, 再用「每一方的新增行都在」机械核对; squash 之后逐文件比 blob; 提交信息自己写;
  三种条件依次跑、不并行 (自带 key 的测试对时间敏感); 浏览器用例确认是真的在跑而不是 skip; 推送前检查逐提交扫、本机标识运行时取、先做阳性对照。
- **必须补上的缺口**:
  1. 两条并行分支的记录之间会互相引用对方的工具, 而对方后来发现这个工具不适用 (P4 的探针): 合并时除了代码接缝, 还要对一遍「一条线的裁定里点名的另一条线的东西」。
  2. 我写的三个辅助脚本第一版都有问题, 都是靠「先让它证明自己」才发现的: 接缝探针的静态文件路径写错 (被它自己的 200 断言拦下)、公开档 `/api/info` 的前提想错 (以为带不带头应当完全相同);
     推送前检查的 `.env` 取值筛选把短口令排除了 (阳性对照发现); 三方合并脚本的两条悄悄合并的路径 (独立审查发现)。⇒ 检查工具写完先喂它一个该红的输入。
  3. Linux runner 里才会红的那一类, 这一段仍然没有办法在 push 前发现。
- **关键决策复盘**: (1) 没有跑服务端的 e2e —— 它要带真 key 出站、要准备索引副本, 不在这一段点名的范围里, 改为如实列入未验证并把正确的复验工具写给下一段;
  (2) 审查的 LOW-3 没有顺手改 (分支内容, 派单要求不夹带); 自己这次新写的脚本上的 LOW-1 / 2 / 4 当场改了;
  (3) 变异重跑在克隆里做、等全量跑完再做, 没有和三趟全量抢 CPU。

## 结束状态

- 本地 main 领先 origin/main 8 个提交 (上表), 工作区干净, **没有 push**。
- 头提交修订过两次 (本地、未推送, 都只动本文件: 贴推送前检查的输出、补上面几处收尾核对)。最后一趟全量是在修订前的 `6060aeb` 上跑的; `git diff --stat 6060aeb HEAD` 只有本文件。
- 线上两个站仍是镜像 `66cb55d`; 虚拟机、Gitea 变量、workflow 都没有动。
- 两条分支 (`2bb093e`、`7b6d78d`) 和它们的子工作区都没有动, 留给协调方处理。

## 推送前改写本地历史 (第二段开头, 2026-11-29; 协调方的决定)

第二段的小修 (3 种完整形状的假 key 改成运行时拼接) 第一次做成了一个新提交 (`0f5c609`), 推送前检查仍在界面 squash 的新增行里数到那 7 行 —— 只改 HEAD 不改历史, 推上去照样进公开仓库。
问协调方后 **选 B (协调方的决定)**: 把这 3 处改动折进界面 squash, 只改写 origin/main (`af076ba`) 之后的本地提交; 这些提交都没推送过, 不涉及强推。
改写前的 HEAD 留了本地备份分支 `backup/pre-rewrite-0f5c609` (不推)。

| 旧号 (没有推送过, 只在备份分支上) | 新号 | 差别 |
|---|---|---|
| `4cd7cb9` 界面 squash | `8f0c689` | 只差 3 个文件的假 key 拼接 (`webchat/tests/app_tier.test.mjs` 5 行 + 1 行常量、`tests/test_webchat_i18n_browser.py` 1 行、`p3_4c_shots.py` 1 行), 拼出来的字符串逐字相同; 提交信息与作者时间照旧 |
| `559efe4` 登记提交 | `48023b9` | 父提交换了; 内容只差同样那 3 个文件 |
| `0f5c609` (小修, 已并入上两行) | — | 不再单独存在; 其中 `docs/PROGRESS.md` 的改动进了改写后的头提交 |

- `45c63d7` … `9281c2b` 这 6 个提交没有改写。本文件及 `_progress.json`、`trace.jsonl`、审查任务书里的旧号已全部换成新号; **上文第 3 / 4 / 5 步的测试、审查、扫描都是在旧号上做的**, 新旧只差这 3 处测试与脚本里的字符串拼接。
- 核对见第二段 checkpoint `p3_ui_byok_deploy.md`。

## 复跑命令

```sh
R=<本仓根>; cd $R; PY=.venv/bin/python; C=.work/10_split_and_public/evidence/checkpoints; P=.work/10_split_and_public/_progress.json; T=.work/10_split_and_public/evidence/trace.jsonl
# 合并 (两次相同; <B> = 分支名, 提交信息自己写)
git merge --squash <B>                       # 只有 $P 和 $T 冲突
for r in 4fe4694:base HEAD:ours <B>:theirs; do git show ${r%%:*}:$P > <临时>/${r##*:}.json; git show ${r%%:*}:$T > <临时>/${r##*:}.jsonl; done
python3 $C/p3_ui_byok_merge_json3way.py json  <临时>/base.json  <临时>/ours.json  <临时>/theirs.json  $P
python3 $C/p3_ui_byok_merge_json3way.py jsonl <临时>/base.jsonl <临时>/ours.jsonl <临时>/theirs.jsonl $T
git add $P $T && git commit -F <信息>
# squash 是否忠实
for f in $(git diff --name-only 4fe4694..<B>); do case $f in *_progress.json|*trace.jsonl) continue;; esac; [ "$(git rev-parse <提交>:$f)" = "$(git rev-parse <B>:$f)" ] || echo DIFF $f; done
diff <(git diff --name-only 9480a90 8f0c689 | sort) <(cat <(git diff --name-only 4fe4694 hakupao/byok-key-retention) <(git diff --name-only 4fe4694 hakupao/public-productize) | sort -u)   # 空
# 主仓全量 (前后各记一次 data/)
find data -type f -print0 | sort -z | xargs -0 stat -f '%N|%z|%m' > <临时>/before.txt
$PY -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider
# CI 同款: 深度 1 的克隆 + 独立 venv
git clone -q --depth 1 --no-tags --branch main file://$R <临时>/ci_sim && cd <临时>/ci_sim && git submodule update -q --init --depth 1 && env -u VIRTUAL_ENV uv sync --extra dev --frozen
env -u VIRTUAL_ENV -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u DEEPSEEK_API_KEY .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider
# 同一个克隆: playwright + 一行 .env
env -u VIRTUAL_ENV uv pip install --python .venv/bin/python playwright && printf 'SDTM_RAG_AUTH_ENABLED=false\n' > .env   # 再跑上一条命令; 跑完 rm .env
node --test webchat/tests/*.test.mjs
# 接缝探针与它的变异 (克隆里, 没有 .env)
env -u VIRTUAL_ENV .venv/bin/python $R/$C/p3_ui_byok_merge_seam_probe.py
env -u VIRTUAL_ENV .venv/bin/python $R/$C/p3_ui_byok_merge_seam_probe_mutations.py $R/$C/p3_ui_byok_merge_seam_probe.py
# 合并后重跑两条分支的变异 (克隆里; 脚本改的是它所在检出的文件)
env -u VIRTUAL_ENV LITELLM_MODE=PRODUCTION .venv/bin/python $C/byok_key_retention_mutations.py <输出.md> M13,M15,M16,M21,M23,M27
env -u VIRTUAL_ENV LITELLM_MODE=PRODUCTION .venv/bin/python $C/p3_4c_mutations.py
# 推送前检查 (主仓; 退出码 1 = 有拦截项)
python3 $C/p3_ui_byok_merge_prepush_scan.py origin/main..HEAD --show
```

## 推送前检查的输出

范围 `origin/main..HEAD`, 8 个提交 (含本提交贴入本节之前的版本), 新增文本行 12550 行, 89 个文本文件, PNG 35 张; 运行时取到的本机标识 4 项, `.env` 里参与比对的取值 8 个。退出码 0。

| 口径 | 新增行 | 提交信息 |
|---|---|---|
| home 路径 (拦截项) | 0 | 0 |
| 本机账号名 (拦截项) | 0 | 0 |
| 本机全名 (拦截项) | 0 | 0 |
| 提交者邮箱原值 (拦截项) | 0 | 0 |
| 提交者邮箱的本地部分 (拦截项) | 0 | 0 |
| .env 里的取值 (拦截项) | 0 | 0 |
| 邮箱 (白名单外) (拦截项) | 0 | 0 |
| 密钥形状 (只计数) | 8 | 0 |
| JWT 形状 (只计数) | 0 | 0 |
| 口令赋值形状 (只计数) | 0 | 0 |
| PNG: 元数据块 (IHDR / IDAT / IEND 之外) | 0 | — |
| PNG: 原始字节里有本机标识 | 0 | — |

- 密钥形状 8 行 = 上文第 5 步列的 3 种假值 7 行 (都在 `8f0c689`) + 检查脚本自己的正则里列举口径名称的 1 行。
- 8 个提交都带 `[skip ci]`。
- 贴入本节之后又跑了一趟: 各口径的计数相同 (新增行数多出本节这几行); 最终一趟的数字在向协调方的汇报里。

