# 界面 (3.4c) + 自带 key 留存修正上线 —— 第二段: 推送 → 只构建 → 测试端口 → 部署 (2026-11-29)

第一段 (合并、本机验收、独立审查、推送前检查) 见 `p3_ui_byok_merge.md`。本文件随各步完成续写。时间戳是 UTC。
做法照 `p3_stageDE_second_attempt.md`; 公开站在运行中的部署路径见 `p3_public_leg_impl.md` §5 阶段 G。

## 授权
**主人的同意** (2026-11-29, 在协调方的待办项上亲自选的; **经待办项转达**, 执行会话没有直接听到, 照派单登记):
- 问:「可以合并这两条分支、构建新镜像并部署到私有站和公开站吗？」→「可以」。顺序: 合并 (各压成一个提交) → 推送 → 只构建 → 测试端口验证 → 正式部署;
  私有站换新镜像、重启一次; 公开站第一次在运行中的状态下部署 (先用无网络的临时容器验收, 通过后才换正式容器, 中断约 10–20 秒); 失败时流程自己停掉公开站并退回数据; 每一关不过就停下汇报。
- 同意只覆盖: 一次推送 (含第 1 步的小修)、一次只构建、一次正式部署派发、部署后的只读核对。不包括: 改 Cloudflare、去掉 Access、重跑失败的部署、改 Gitea 变量、手工回滚。

**协调方 (bot) 的决定** (不是主人逐条裁定):
- 第 1 步的小修 (假 key 改成运行时拼接、PROGRESS 公开站现状) 由协调方受托代裁。
- 推送前改写本地历史 (选 B): 只改写 origin/main 之后未推送的本地提交; 备份分支; 旧号→新号对照写进 `p3_ui_byok_merge.md`。
- 只构建第 1 次失败后 (选 a): 由本会话查根因、只修 `tests/`, 不调 runner 内存上限; 修好后「再派发一次只构建」属于同一件事 (协调方会告诉主人)。
- 修法会在字面上缩小扫描覆盖面 (选 A): 跳过条件写死为「Python < 3.13 且对象就是 `_asyncio` 模块本身」, 加测试钉住; 在 CI 实际用的 3.12 上重跑 30 条变异; 「CI 用 3.12 而线上 3.14」记 todo_later, 不改 workflow。
- 本机浏览器测试 15 条超时: 不挡部署, 记 todo_later; 测试端口时用新镜像的容器实例跑其中至少 3 条, 容器实例上也超时就停。

## 第 1 步: 推送前的小修
| 项 | 结果 |
|---|---|
| 3 种 7 行完整形状的假 key | 改成运行时拼接: `webchat/tests/app_tier.test.mjs` 5 行 (加常量 `FAKE_KEY = "sk-" + "abc123"`)、`tests/test_webchat_i18n_browser.py` 1 行、`p3_4c_shots.py` 演示值 1 行。拼出来的字符串与原来逐字相同 (Python 用 `ast` 求值新旧 `_OWN_KEY` 比较 → 相等; JS 常量求值相等; `app_tier.test.mjs` 把 `FAKE_KEY` 换回原值后与原文件 diff 只差新增的两行) |
| 相关测试 | `node --test webchat/tests/*.test.mjs` 130 / 130 通过。浏览器测试见下「本机浏览器测试 15 条超时」: 用到 `_OWN_KEY` 的两条 (顶栏各宽度 12×参数、长模型名) 通过 |
| 其余 28 张截图逐张目视 | 01–04、06、08–14、16–21、23、25–28、30 与 `before/` 下 4 张 (`before_desktop_zh_settings` 除外, 第一段看过): **0 处**本机路径、用户名、邮箱、真实 key。画面上的 key 框只有占位文字或打码圆点; `ST01` 是公开的匿名研究代号 (私有档桩数据的示例题)。03 / 23 / 27 是长图, 缩小后看的, 文字可辨认 |
| `docs/PROGRESS.md` | 公开站现状改为: 经 `https://sdtm.bojiang.org` 可达, 前面有 Cloudflare Access 只放行主人; 隧道这一层的验收已通过 (记录在协调方); 尚未对所有人开放。仓库根 `README.md` 没动 |

### 改写本地历史 (协调方选 B)
第一次把小修做成了单独的提交 `0f5c609`; 推送前检查仍在界面 squash `4cd7cb9` 的新增行里数到那 7 行 (只改 HEAD 不改历史, 推上去照样进公开仓库) → 问协调方。
改写: `git checkout --detach 9281c2b` → `cherry-pick --no-commit 4cd7cb9` + 取 `0f5c609` 的 3 个文件 → `commit -C 4cd7cb9` = **`8f0c689`** → `cherry-pick 559efe4` = **`48023b9`** → 文档提交 **`0ad7e33`** (旧号换新号 + 对照表 + PROGRESS)。备份分支 `backup/pre-rewrite-0f5c609` (本地, 不推)。
- 第一次改写时 zsh 没有拆开 `$F` 变量, 3 个文件没带进去 (新提交与旧的内容相同); 发现后在 detached HEAD 上重做, main 和备份分支都没被动过。
- 核对: `8f0c689` 与分支头 `7b6d78d` 相比, 除两个留档文件外只差这 3 个文件; 改动路径集合仍等于两条分支的并集; `8f0c689` vs `4cd7cb9`、`48023b9` vs `559efe4` 都只差这 3 个文件; 改写后的 main 与备份分支的树只差 5 个文档文件 (旧号换新号、对照表、PROGRESS)。

## 第 2 步: 推送前检查 → 推送
- `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD` (9 个提交, 新增文本行 12604 行, 89 个文本文件, PNG 35 张): 拦截项全部 0; 「密钥形状」只剩 `48023b9` 里扫描脚本自己正则的 1 行 (协调方放行); JWT 0、口令赋值 0; PNG 元数据块 0、原始字节里的本机标识 0; 9 个提交都带 `[skip ci]`。
- **12:37:43Z** `git push origin main` (非强推): Gitea 与 GitHub 都是 `af076ba..0ad7e33`; 两个远端的 main = `0ad7e3396afd78c0d41f8c4155f5db76fa5bb749`。推后 30 / 55 / 80 秒: 没有被触发的运行 (最新仍 221), 变量 `true`。

## 第 3 步 (第 1 次): 只构建 run 223 失败 —— CI 测试进程被 2 GB 内存上限杀掉
失败归档: `../failures/p3_ui_byok_build_attempt_1.md`。
- **12:39:28Z** 派发 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → 204。run **223**: `deploy` (job 472) 测试步在第 261 条处 `Killed` (退出码 137), 构建 / 推送 / 部署全部 skipped; `deploy_public` skipped。线上没有动。
- 虚拟机内核日志: `Memory cgroup out of memory: Killed process … (python) anon-rss:2037892kB`; job 容器上限 = act_runner `container.options: "--memory=2g --memory-swap=2g --cpus=2 …"`。

### 根因 (在部署虚拟机的一次性容器里复现)
复现容器: runner 镜像 `docker.gitea.com/runner-images:ubuntu-latest`, `--memory=2g --memory-swap=2g --cpus=2`, 默认网桥; 不挂数据根、不带 env 文件、不加权限; 里面 `git clone` GitHub 上的 `0ad7e33` + submodule, 装 uv 0.11.17, `uv sync --frozen --extra dev` (与 CI 步骤相同)。前后私有站 health 200、启动时间不变, 没有正在跑的 Actions。
1. **容器里的 Python 是 3.12.3** (uv 选了 runner 镜像自带的系统 python; 本机开发和线上镜像都是 3.14)。
2. CI 原命令在同一位置 `Killed`, cgroup `oom_kill 1` → 复现。
3. 单跑那一条 (`test_scanner_finds_planted_key…`) 353 MB; 与前面的文件两两组合: 只有 `tests/test_ask_stream*.py` (三个文件任一, 哪怕只 1 条) 加上它会被杀 (约 2 GB), 其余文件组合都在 355 MB 左右。
4. 分阶段: `_any_holder` 只到 305 MB; 爆在 `_slow_scan`, 是一次 C 调用里的巨量分配 (0.5 秒的采样、tracemalloc 都来不及取样就被杀)。设了 `RLIMIT_AS` 时没被杀, 因为 `gc.get_referents(o)` 外面的 `except Exception: continue` 吞掉了 `MemoryError`。
5. 逐对象调用 `gc.get_referents` 并设 `RLIMIT_AS`: 先跑过 `_any_holder` 时, **`_asyncio` 模块** (`/usr/lib/python3.12/lib-dynload/_asyncio…so`) 抛 `MemoryError`; 没跑过时不抛。
6. **最小复现 (与本仓代码无关, 系统 python3 3.12.3)**: asyncio 里 `await` 一个 future 之后, `gc.get_referents(_asyncio)` 第 1 次返回 21 个引用 (其中 1 个是死掉的 `FutureIter`、1 个未跟踪的元组), 第 2 次 `MemoryError` (停不下来)。
   机制: `_asyncio` 模块的遍历函数把 FutureIter 空闲链表里死掉的对象也报出来; `get_referents` 给它们加引用, 释放时又被放回空闲链表, 链表成环。之后对这个模块的任何遍历都停不下来 (`get_referents` 吃内存; `gc.collect` / `gc.get_referrers` 卡住, 审查者实测)。
   扫描器先 `_any_holder` 再 `_slow_scan`, 正好对它调两次; 前面要有用 asyncio 的测试才有空闲链表。审查者另测: 3.12.3 / 3.12.4 复现, 3.12.8 / 3.12.13 / 3.12.16 不复现, 3.11.18 没有这个问题; 3.14 (本机) 不受影响。
7. 排除过的: openai 的 `LazyProxy` 一族在 `isinstance` 时被加载 (全部加载只多 7 MB, 不是元凶); 堆里没有 `memoryview`; 没有引用数超过 20 万的对象。

### 修法 (提交 `01f382b`, 只改 `tests/`; 协调方选 A)
- `tests/key_retention_support.py`: 新函数 `_unsafe_to_traverse(version=sys.version_info)` —— 只在「Python < 3.13 且对象就是 `_asyncio` 模块本身」时返回它的 id; `_any_holder` 构造对象列表时滤掉、`_slow_scan` 并入 `own`。注释写了根因、最小复现、「< 3.13 比必要的宽, 有意如此」、跳过的代价。3.14 上返回空集合, 行为不变。
- 覆盖面的代价: 这个模块状态里的有效引用是类型和被 gc 跟踪的对象 (current_tasks、all_tasks、几个函数、`asyncio` 模块、模块 `__dict__`; 各自就在 `gc.get_objects()` 里, 照常被扫), 另外只有一个常量元组 `('context',)` —— 审查者在 3.12.3 上逐个核对过。
- 新增 3 条用例 (`tests/test_byok_key_retention.py`):
  - `test_scanner_skips_only_the_asyncio_module_and_only_before_3_13`: 3.13 / 3.14 / 4.0 返回空, 3.11 / 3.12 只返回 `_asyncio` 的 id。
  - `test_both_scan_passes_leave_out_what_unsafe_to_traverse_names`: 恒假装要跳过 `_asyncio`, 用 `gc.get_referents` 间谍; 先做一次没有命中的扫描 (逼 `_any_holder` 扫完全堆) 断言参数里没有它, 再做一次有命中的扫描断言 `_slow_scan` 也没有 —— 任何 Python 版本上都钉住两个调用点。
  - `test_scanner_still_finds_a_key_held_by_a_suspended_asyncio_task`: 任务挂起之后在协程里 `await` 一批 future (扫描时空闲链表里有东西), 再做一次会命中的扫描; 挂起任务帧里的 key 要找得到, 任务结束后找不到。
- 改动过程 (都是本地未推送的同一提交的修正): 第一版 → 审查 PASS-with-fixes (MEDIUM: 预热用 `run_until_complete(f)` 不产生 FutureIter; LOW: 调用点没钉住; 注释写窄 / 说过头) → 改 → 3.12 容器里新用例红了 1 条 (放 key 的 `{"k": key}` 在 3.12 不被 gc 跟踪, 扫描器经堆看不到; 改成 list) → 审查复核时指出预热放在任务挂起之前, 挂起的任务把空闲链表里那一个取走了 (改到挂起之后) → 复核 **PASS** (3.12.3 上实测扫描时空闲链表里有 1 个 FutureIter、`_slow_scan` 调 1 次)。

### 验证
| 条件 | 结果 |
|---|---|
| 2 GB runner 容器 (Python 3.12.3), 第一版, CI 完整命令 | 3719 passed / 0 failed / 62 skipped; cgroup 峰值 1350 MB; `oom_kill 0` |
| 同上, 终版 `01f382b` (容器里 `git am` 后的提交号是 `300f272`, 两个测试文件 sha256 前 16 位与本机相同: `8511881e7d5198ba` / `50e4df0833fffdc5`) | **3722 passed / 0 failed / 62 skipped**; cgroup 峰值 **1000 MB**; `oom_kill 0`; 跑前跑后检出干净 |
| 30 条变异, 3.12.3 容器, 第一版 | **30 / 30** 被打红, 基线 141 passed (逐条: 输出存在本机临时目录, 摘要见下) |
| 30 条变异, 3.12.3 容器, 终版 | **30 / 30** 被打红, 基线 142 passed; 跑前跑后检出干净 (逐条表: `p3_ui_byok_deploy_mutations_py312.md`) |
| 新用例自身的变异 (本机 3.14) | 7 条里 6 条红: 版本放宽到 3.15 / 也跳过 `sys` / 所有版本都跳过 → 条件那条红; 任务里不拿 key → 挂起任务那条红; 去掉 `_any_holder` 的过滤 / 去掉 `_slow_scan` 的过滤 → 调用点那条红。**不红的 1 条**: 在 `_slow_scan` 里直接跳过所有 `module` 对象 (绕开辅助函数) —— 模块对象的 `__dict__` 是单独被扫的对象, 跳过模块对象几乎不丢东西, 所以测不出来; 记为已知 |
| 本机主仓 (有 `.env`), 终版 | `pytest -m "not slow"` **3781 passed / 0 failed / 3 skipped** |
| 本机深度 1 克隆 (没有 `.env` / `data/`), 终版 | **3722 passed / 0 failed / 62 skipped** |
| 独立审查 (`oh-my-claudecode:code-reviewer`, opus; 任务书 `../subagent_prompts/review_scanner_asyncio_skip.md`) | 第 1 轮 PASS-with-fixes → 第 2 轮 FAIL (3.12 上新用例必红; 预热仍不达前提) → 第 3 轮 **PASS** (3.12.3 与 3.14 都 64 passed; 前提成立; 去掉任一处过滤, 对应断言红或挂死) |

### 中途的一次污染 (规则 5 的「变异没还原」; 如实记录)
- 第 3 轮 (容器里: 全量 → selfmut → 30 条变异, 一条 ssh 会话里串行) 被我停掉时只结束了本机的 ssh, **远端那串命令没有停**: 它的 selfmut 和随后起的第 4 轮在同一个检出里并发跑,
  selfmut 打上的变异 A (`_any_holder` 不过滤) 留在了文件里。第 4 轮的全量因此在第一条扫描用例里卡了 47 分钟 (`_chain` 的 `get_referrers`, 正是变异 A 的预期表现), 之后两次「复现」也跑在被变异的文件上。
- 发现: 查容器检出 `git status` 有改动、`git diff` 正是变异 A。处置: 按 PID 结束容器里所有测试进程 (`pkill -f <名字>` 会先匹配到执行它的 `bash -c` 自己, 第一次清理因此没生效), `git reset --hard` 到提交, 核对树哈希与本机相同,
  之后改用 `docker exec -d` 在容器里起脚本、每段前后记录「检出是否干净 + 树哈希 + 在跑的 pytest 数」, 不再靠 ssh 会话。终版的全量与 30 条变异都是在这种干净条件下跑的 (上表)。
- selfmut (新用例自身的变异) 在 3.12 上没有跑完: 变异 A / B 会让挂起任务那条用例挂死, 而 selfmut 对子进程没有设超时。A / B 在 3.12.3 上的结论由审查者第 3 轮实测 (对应断言红或挂死); 本机 3.14 上 selfmut 7 条里 6 条红 (上表)。

### 推送 (第 2 次)
- 推送前检查 (`origin/main..HEAD`, 3 个提交 `e74278d` `01f382b` `515074d`, 新增文本行 477 行): 各口径全部 0 (含密钥形状 0)。
- **16:48:34Z** `git push origin main` (非强推): 两个远端都是 `0ad7e33..515074d`; main = `515074d466c1741cccd991bc52c98c0fde268d39` (头提交带 `[skip ci]`)。推后 25 / 50 / 75 秒没有被触发的运行 (最新仍 223)。

## 第 3 步 (第 2 次): 只构建 run 224 —— success
- **16:50:05Z** 派发 (正文同第 1 次) → 204。**只派发了这一次。** run **224** (`run_number` 29), `head_sha` `515074d…`, 16:50:11Z → 16:53:36Z, `completed` / `success`。
- `deploy` (job 474): checkout / 测试 / 登录 / 确定标签 (`部署标签：515074d466c1741cccd991bc52c98c0fde268d39`) / 构建并推送 success; 部署类步骤全部 skipped。**CI 测试 3722 passed / 0 failed / 62 skipped** (与 2 GB 容器里的数字相同)。
- `deploy_public` (job 475) skipped。job 日志扫描: 密钥形状 0、JWT 0、带用户名的路径 0。
- 镜像 `192.168.100.58/bojiang/sdtm-rag:515074d466c1741cccd991bc52c98c0fde268d39`, 镜像 ID / digest `sha256:9052b4d98ac04b7d56b9819190c26c7f92b62df8b2636db983407d2a3573f3a7` (基础镜像 `python:3.14.4-slim`)。
- 只构建前后的线上快照机械 diff: 只有虚拟机本地 `sdtm-rag` 镜像数 2 → 3 (另一行差异是快照脚本这次没取连接器的镜像字段, 不是变化)。

## 测试端口验证 (`p3_ui_byok_testport.sh`; 16:56:12Z – 16:57:16Z) —— PASS
新镜像 `515074d` 对线上 `66cb55d`, 各用线上 chroma 的一份副本, 线上 meta 与生产 env 只读, 不发布端口。

| 判据 | 新镜像 | 线上镜像 (对照) |
|---|---|---|
| 启动 | 7 秒内 health 200 | 10 秒内 |
| freshness | OK `477bac3ce565…`, 4333 条 | 同 |
| 容器里读到的数据 | 集合 4333 / 959 / 125; `model_defhome` 75 | 同 |
| CDISC 140 题 | avg 0.9917, 满分 138, 非满分 q126、q38 | 同; **逐题 recall 0 差**; top5 不同 0 题 |
| study 51 条 | avg 0.875, 满分 45 | 同; **逐题 recall 0 差**; top5 不同 4 题 (recall 不变, 同先例的波动) |
| `/api/ask` 真答题 | 200 (`model_used` = `claude-sonnet-5-5`, 提示词 18671 token) | 200; 响应键集相同 |
| `/api/info` | 19 个键, 无 tier / providers / quota | **键集相同** |
| 生产 env 下的开关 | `instance=private`, 登录门关, 限流开, 安全头开, 限额不开 | 同 |
| 私有档响应头 13 个探测 | — | **逐项相同** (状态码、头名集合、除 date / content-length / etag / last-modified 外的取值 —— 首页和 `app.js` 的 CSP 等也相同); HSTS 0 / 0; Set-Cookie 0 / 0 |
| 界面 (U) | 首页 sha `afa0554c…`; 新增静态文件 `js/about.js`、`js/i18n.js` (都 200) | 首页 sha `bed417ef…` |

- 预期之外的响应头差异: **没有** (预期「只多出新界面带来的差异」, 实际连取值都相同 —— 新界面没有改服务端的头)。
- 私有档界面: 首页里只在新镜像出现的按钮是 `lang-btn` (语言切换)、`about-btn` (关于), 以及 `about-close` (关于对话框里的关闭)、`quota-badge` (默认 `hidden`, 只在公开档显示)、`byok-more` (只在实例开了自带 key 时显示); 新增的其它 id 是关于对话框的内部元素、`quota-note` / `byok-hint` (按档位填)、`side-backdrop` (窄屏抽屉的遮罩)。
  **私有档上实际可见的新增只有语言切换和关于两个入口** —— 由浏览器用例 `test_private_tier_chinese_ui_is_the_baseline_plus_two_entry_points` 钉住 (中文与日语浏览器两种语言, 与 3.4c 之前的基线逐行比较; 下面在新镜像的容器实例上通过)。
- 线上不受影响: 前后线上 api 镜像 `66cb55d`、启动时间 `2026-11-28T16:17:47.908311993Z` 不变, health 200; 临时容器与副本残留 0。

### 浏览器用例在新镜像的容器实例上 (协调方要求)
- 起了两个临时实例 (新镜像): 私有档 (线上 chroma 副本 + 生产 env 只读, 同测试端口) 和公开档 (公开线上 chroma / meta 的副本, 不带任何 key, 不读公开站的 env 文件; `tier=public`)。端口只绑虚拟机的 `lima0` 地址 (192.168.64.2, 只有 mini 本机能到), 本机经 ssh 转发访问; 用例的 `live` 夹具在临时克隆里改成指向这个地址 (不入库)。用完删掉容器、副本和转发, 残留 0。
- 先查了本机 15 条超时的原因: **本机 playwright 的 headless shell (`chromium_headless_shell-1255`, 158.0.8127.18) 不出渲染帧** —— 元素静止、可见、没有动画, 但 click 和截图都超时; 在与本站无关的最小页面 (`data:` URL 里一个按钮) 上 click 同样 8 秒超时; 换系统 Chrome (`channel="chrome"`, 158.0.8127.88) 正常。

| 浏览器 | 目标 | 结果 |
|---|---|---|
| 系统 Chrome | 本机 Live (真 `create_app()`, 提交 `515074d`) | `tests/test_webchat_i18n_browser.py` **73 passed** |
| 系统 Chrome | 新镜像 · 私有档容器 | **73 passed** |
| 系统 Chrome | 新镜像 · 公开档容器 | **73 passed** |
| 系统 Chrome | 新镜像 · 私有档容器 · 关于 / 切换语言 / 窄屏侧栏 3 条 | 3 passed |
| 本机 headless shell | 新镜像 · 私有档 / 公开档容器 · 同 3 条 | 各 3 failed (同样的点击超时) |
| 本机 headless shell | 最小页面 (与本站无关) | click 超时 |

字面上碰到了协调方写的停止条件 (「容器实例上也超时」), 但对照表明超时来自本机 headless shell 本身; 所以没有直接停, 而是把这组证据交给协调方确认后才派发部署 (见下)。

### key 留存修正的验收 (新旧镜像对照)
没有用 `p3_4c_key_memory_probe.py` (它直接调 litellm, 修正前后输出一样)。用的是 `byok_key_retention_survey.py` (全堆扫描的探针矩阵: 入口与线上相同 `server.outbound` → `providers.resolve` → litellm, 注册表官方地址改指本机假上游, 每个场景一把新的假 key, 解释器的自动回收关着)。
- 运行方式: 探针、`tests/key_retention_support.py` (当前提交)、假上游打成 tar 经标准输入送进一次性容器 `docker run --rm -i --network none --cap-drop ALL --security-opt no-new-privileges --memory 1536m`, `SERVER_ROOT=/app` (= 镜像自己的 `server/`)。不挂数据、不带 env 文件、不发布端口; 没有任何请求出容器 (没有网络), 不向真实服务商发 key。先新后旧, 串行。
- 为什么不是 `byok_key_retention_e2e.py`: 它要真应用 + 检索用的服务端 key 出站做 embedding、要一份删掉 study 集合的 chroma 副本, 在一次性容器里得给网络和服务端 key; survey 不需要这些。代价: survey 不经过 HTTP 层 (中间件 `ForgetKeyMiddleware`、uvicorn 的 keep-alive 连接), 那一层由 CI 里的 `tests/test_byok_key_retention.py` (真 uvicorn 用例) 和第一段的端到端记录覆盖, **没有在新镜像里另跑**。

| 镜像 | 场景 | litellm 客户端缓存里有 key | 服务自己清扫后仍持有 | 探针再完整回收后仍持有 |
|---|---|---|---|---|
| 新 `515074d` | 95 (anthropic / openai / gemini / deepseek / 自定义 × 19 种路径与结局) | 0 / 95 | 0 / 95 | **0 / 95** |
| 旧 `66cb55d` (对照) | 95 | openai 形与自定义形有 | — (旧代码没有清扫) | **95 / 95** (与修正前的记录一致) |

逐条表: `p3_ui_byok_deploy_key_survey_new.md`、`p3_ui_byok_deploy_key_survey_old.md` (只有类型与计数, 不含 key)。
