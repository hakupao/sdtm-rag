# 检索修复 (F-1 / F-2) 上线第一段: 合并 → 推送 → 只构建 → 测试端口 → 正式部署 → 部署后核对 (2026-12-22)

时间戳是 UTC (另注 JST 的除外)。做法照 `.work/12_content_polish/evidence/deploy_r3/DEPLOY.md` (run 311 / 312) 与 `.work/10_split_and_public/evidence/checkpoints/p3_merge_deploy.md` (`--no-ff` 合并)。
脚本从 `.work/12_content_polish/evidence/deploy_r3/` 复制到本目录再改。主机名、Gitea 地址、私有站地址一律写成占位符。

## 授权

主人 2026-12-22 在协调方待办项「问答站检索修复与重新抽检」上的回答 (经协调方待办项转达, 执行会话没有直接听到; 逐字):

- 「检索修复上线吗？（合入并推到公开仓库，两个站各重启几秒，连接器升级另有约 10 秒中断）」→「上线，同意后就开始」
- 「上线后重新抽检用哪些题？」→「第 2、5 题换成同类新题，其余 3 题照旧」

本段范围 (协调方的任务说明): 分支 `fix/retrieval-gaps-f1-f2` 合进 main 并推到两个远端; 只构建; 测试端口验证; 部署私有站和公开站; 部署后核对。
不在本段: 去掉「未验证」标记; 改任何 env 文件; 换数据或升级知识库; 改公开部署开关的变量; 连接器升级; 回滚; 推送本记录与别的文档; 重新抽检。
三个开关上线时都开、F-1 走 Ex(3): bot 受托代裁 (协调方 2026-12-22, `../checkpoints/stage2_report.md` §11), 不是主人逐条裁定。

## 第 0 步: 开工前 (12:41Z – 12:50Z)

### 现状核对 —— 与任务说明逐项相同

| 项 | 任务说明 | 实际 |
|---|---|---|
| 本地 main / origin/main / 两个远端的 main (`git ls-remote` 各一次) | `e382539` | 四处都是 `e382539fcc41…` |
| main 比基点 `f93144d` 多的提交 | 6 个只含文档 | 6 个, 都带 `[skip ci]`; 89 个文件全在 `.work/10_split_and_public/` 与 `docs/` 下 |
| 分支 HEAD、工作区 | `760edca`, 干净 | `760edcaa48dd…`, `git status --porcelain` 0 行; merge-base = `f93144d` |
| 部署路径上的文件 `35e2917` 对 `760edca` | 逐个相同 | `git diff --quiet 35e2917 760edca -- server eval ui webchat scripts deploy pyproject.toml uv.lock vendor .gitea .gitmodules README.md` 退出码 0 |
| 线上镜像 | 两个站 `b31d27a` | 私有 api / ui、公开容器都是 `b31d27af7599e5986e2b70c83058fd0c5a1f0fdd` |
| 最新运行 | 312 | 运行列表第一条 id 312 (run_number 36), `workflow_dispatch`, success |
| 变量 `SDTM_RAG_PUBLIC_DEPLOY` | 开着 | `true` (只读 GET) |
| 另一个工作区 | 不许动 | `git worktree list` 只看了一眼, 没有进去 |

### 线上快照 (`snap_0_before_merge.txt` + `snap_0_extra.txt`; 脚本 `p3_stageC_snapshot.sh` 与本目录 `snap_extra.sh`)

- 私有 api: `b31d27a`, 启动 2026-12-18T03:45:29Z, 重启 0, healthy / 200; 私有 ui: 启动 2026-12-18T03:45:39Z, 重启 0, 200。
- 公开容器: `b31d27a`, 启动 **2026-12-22T09:41:03Z** (今天封顶与紧急开关演练关回去时的那次重启), 重启 0, healthy / 200。
- 连接器: `cloudflared:2026.11.2`, 启动 **2026-12-14T00:47:29Z**, 重启 0。
- 知识库指纹: 私有与公开的线上 chroma 都是 `477bac3ce565…` / 4333 块。
- `meta.yaml`: 私有数据根、公开数据根、本仓 tracked 的 `data/meta/meta.yaml` 三份 sha256 相同 (`b484d49ef76c…`)。属性表取自这份文件 (T4 的前提)。
- 两份 env 文件 (只看元数据, 不读内容): 私有 3569 字节 / 70 行, 公开 1112 字节 / 15 行; 三个新开关的键名在两份里出现 **0** 次 → 线上会用镜像里的默认值 (True)。
- 隔离规则表 1 张、drop 5 条; 巡检 timer active; 公开数据根残留 0; sdtm-rag 镜像 2 个。虚拟机可用内存约 4.4 GB (已在用 swap 1.3 GB) → 测试容器同时最多 2 个。

### 万一推送触发了运行, 怎么取消 (推送前查实)

这台 Gitea 版本 `28.2.0` (`GET <Gitea API>/version`)。办法:

```sh
# 运行的 id 取自运行列表的 id 一列 (最新是 312), 不是 run_number (36)
curl -u <用户>:<凭据> -X POST <Gitea API>/repos/bojiang/sdtm-rag/actions/runs/<id>/cancel
# 后备 (cancel 没有反应时): …/actions/runs/<id>/force-cancel
```

核实了什么 (都没有碰任何真实运行):

1. 这台机器自己的接口清单 (`/swagger.v1.json`) 里有 `POST /repos/{owner}/{repo}/actions/runs/{run}/cancel` (「Cancel a workflow run and its jobs」; 返回 200 / 400 / 403 / 404 / 409) 和 `…/force-cancel`。
2. 用不存在的运行号 `99999999` 调它: HTTP 404, 正文是接口自己的 JSON (`run with id 99999999: resource does not exist`)。
   对照: 同一位置把路由名写错 (`…/cancelx`): HTTP 404, 正文是纯文本 `404 page not found`。两种 404 不同, 说明请求进到了 cancel 的处理函数里, 是在查运行这一步才报不存在。
3. 对同一路径发 GET: HTTP 405 (路由在, 方法不对)。
4. 凭据与派发工作流用的是同一份 (git credential), 派发在以前的上线里成功过, 所以写权限是有的。

**没有试过的**: 对一个真的在跑的运行调用它。所以「接口存在、权限够、参数是 id」是核实过的, 「调用后运行确实停下」是按接口文档的说法。
推送触发的运行要先跑几分钟测试与构建才到部署步骤 (run 311 的整个 job 约 7 分钟, 部署类步骤在最后), 取消要赶在那之前。

备好的命令 (`push_watch.sh`, 推送后 30 / 60 / 90 秒各跑一次): 列出 id > 312 的运行; 有 `event = push` 的就立即对它调 cancel 并打印结果。

## 第 1 步: 合并 (本地, 12:50Z – 12:54Z)

- `git switch main` → `git merge --no-ff --no-commit fix/retrieval-gaps-f1-f2` (不 rebase、不 squash)。冲突 **1 处**, 就是预期的那一处: `.work/10_split_and_public/_progress.json` 的 `todo_later` 末尾。
- 解法: 按文本解 (删三行冲突标记, main 最后一条末尾补一个逗号), 没有用 `json.dump` 重排文件。main 的 9 条在前 (下标 61 – 69), 分支的 5 条在后 (下标 **70 – 74**)。
- 合并提交 **`53cb57395ab933566a8e59cc4381c62dcf63065a`** (父提交 `e382539` + `760edca`), 信息 `merge: fix/retrieval-gaps-f1-f2 (…) 进 main [skip ci]`。pre-commit 红线闸 CLEAN (269 个文件), 没有用 `--no-verify`。
- 合并后核对:

| 项 | 结果 |
|---|---|
| JSON 能解析; `todo_later` 75 条 | 前 70 条与 main (`e382539`) 逐条相同; 后 5 条与分支 (`760edca`) 的后 5 条逐条相同 |
| 其余键 | 两边相对基点改过的只有 main 的 `log`、`next_step`, 合并结果都取了 main 的; 分支没有改别的键; 键的顺序与 main 相同 |
| 部署路径对 `35e2917` | `git diff --quiet 35e2917 HEAD -- server eval ui webchat scripts deploy pyproject.toml uv.lock vendor .gitea .gitmodules README.md` 退出码 0 |
| 全量 pytest (合并后的树, **带浏览器用例**) | `4112 passed, 3 deselected`, 跳过 **0** (`pytest_merge_53cb573.txt`; 命令 `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs`)。本机 venv 按 CI 同款加装了 `playwright==1.66.0` (`uv pip install`, 不进 pyproject / uv.lock), 浏览器用本机缓存里已有的 chromium。分支上那次是 3992 通过 + 3 条浏览器用例跳过; 12-18 的口径里带与不带浏览器差 120 条, 3992 + 120 = 4112 |
| 前端 `node --test webchat/tests/*.test.mjs` | 166 / 166 (`node_merge_53cb573.txt`) |

- 待补记 (放进之后的收尾推送, 不进合并提交): 留档里写「`todo_later` 下标 61 ~ 65」的地方 (`../checkpoints/stage2_report.md` §13 等), 合并后是 **70 – 74**。

## 第 2 步: 推送前检查与推送 (12:54Z)

范围 = `origin/main..HEAD` = 23 个提交 (分支的 22 个 + 合并提交), 新增文本行 157299 行、293 个文本文件、PNG 0 张。

| 扫描 | 结果 |
|---|---|
| `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD` (主仓检出, `.env` 的 8 个取值参与比对) → `prepush_scan.txt` | **拦截项 0** (home 路径 / 账号名 / 全名 / 邮箱 / `.env` 取值 / 白名单外邮箱 都是 0); 密钥形状、JWT 形状、口令赋值形状 也都是 0 |
| 全仓 `scripts/oidscan_evidence.py` → `oidscan_full_53cb573.txt` | CLEAN, 1959 个文件 (allowlist 命中 5 条, 都是已登记的) |
| 题面, 按题集分开 (`prepush_extra_scan.py`, needle 与滑窗取自 `scripts/leakscan_evidence.py`; min_len 12、stride 4) → `prepush_extra_scan.txt` | `data/study/` 下 4 个题集: `test_set_study_v1_1` 0 / 27, `test_set_study_v2` 0 / 51, `routing_gold_docs` 0 / 42, **`test_set_docs_v1` 1 / 30** —— 重合最长 13 个字符 (题面长 68)。本机看过: 是一个 CDISC 通用术语 (不良事件的英文名), 落在 `../e2e/h2_10_messages.json` (发给模型的知识库上下文) 里, 知识库里有 3 个文件含这个词。通用词巧合, 不是题面; 与协调方此前在 `f93144d..4af004c` 上扫到的那一处 (13 个字符) 相符。公开题集 `eval/test_set_v3.yml` 140 题整题出现 (题集本来就在仓里), 不拦 |
| 禁用的内部域名 (取自 origin 地址, 运行时读) | 0 行、0 个文件 |
| 本机 ssh 配置里的主机词 (2 个, 运行时读) | 0 行、0 个文件 |

- 推送前: HEAD = `53cb573`、提交信息含 `[skip ci]`、工作区没有已跟踪文件的改动; 最新运行 id 312。
- **12:54:08Z** `git push origin main` (非强推): 两个远端都是 `e382539..53cb573`; `git ls-remote` 两边的 main 都是 `53cb57395ab9…`。
- 推后 30 / 60 / 90 秒各看一次运行列表 (`push_watch_out.txt`): id > 312 的运行 **无**。没有被这次推送触发的运行, 取消接口没有用到。

## 第 4 步的判据 (预登记: 写于只构建还在跑、测试端口开跑之前; 逐字取自协调方的任务说明)

新镜像对线上镜像 `b31d27a`, 各用线上数据的副本, 公开档和私有档各一次。以往 top5 的差异按噪声记; 这次的差异是设计出来的, 所以判据不同。

| 号 | 判据 |
|---|---|
| T1 | 启动、新鲜度、三个集合的条数：新旧相同。`/api/info` 的键有差异要逐个说明 |
| T2 | CDISC 140 题：逐题 recall 新镜像不低于线上镜像，0 题下降（硬判据） |
| T3 | CDISC 140 题里 top5 有变化的题：应落在本机那 15 题之内（q22、q44、s03、s05、q58、q59、q62、q94、q95、q97、q101、q36、q78、q88、q89）。多出来的逐题解释（例如重跑证明是近似检索的波动），解释不了就停。**变化明显偏少也要停**（15 题里少于 12 题有变化），那说明开关在镜像里没有生效 |
| T4 | 留出题 v1、v2 的机械判定，在新镜像 + 部署机的数据上：v1 的 F-1 形 20/20、F-2 形 13/13、对照 5/6（c_02 红是已知的）；v2 的 A 10/10、B 10/10、C 10/10、D 8/8。任何一题与本机不同就停。这是「开关在部署机的数据上生效」的主要证据：属性表取自 `meta.yaml`，部署机上那一份没有人比过 |
| T5 | study 51 条：逐题 recall 0 题下降 |
| T6 | 回滚开关：用新镜像起一个把三个开关都设成 false 的测试实例（`SDTM_RAG_DOMAIN_ATTRIBUTE_FACTS_ENABLED`、`SDTM_RAG_SPEC_SEAT_BY_ASK_ENABLED`、`SDTM_RAG_GENERIC_VAR_USAGE_INJECT_ENABLED`）。要看到三样：能启动、健康检查 200；三个生效值读到的都是 False；一道改前为红的 F-2 留出题在这个实例上退回红。三样都成立，才能把「关开关」写成回滚手段 |
| T7 | 13 个响应头探测逐项相同 |
| T8 | 真答题。公开档（Haiku 5.5）：h2_08 或 h2_01（有计数核对的 F-2 题）、B03（F-1）、再加一道 140 题里没有受影响的普通题。私有档：一道（用私有档能选的最便宜的模型即可）。都要 200；F-2 题列全期望变量；计数闸 0 违例、答案末尾没有被追加「更正」；引用对得上来源列表。不用抽检那 5 题，也不用任务点名的两处原始现象 |
| T9 | 线上两个站在测试期间没有变化；测试实例和转发拆除后残留 0 |

全部通过才进第 5 步。界面这次没有改 (`webchat/` 没动), 浏览器检查只核对静态文件清单与线上相同。

### 开跑前定下的做法 (也是预登记的一部分)

- **分三批, 同时最多 2 个测试容器** (虚拟机可用内存约 4.4 GB, 每个容器上限 1536m), 每批拆干净再起下一批:
  ① 私有档新旧 (`testport_prv.sh`): T1、T2、T3、T4、T5、T7、T8 的私有档那一道、静态文件; ② 公开档新旧 (`testport_pub.sh`): T1、T2、T3、T4、T7、T8 的公开档三道、静态文件; ③ 关开关实例 (`testport_off.sh`): T6。
- **T3 的读法**: 新旧镜像在两个进程里各跑一趟, 所以除了设计出来的 15 题, 还可能混进近似检索的跨进程波动 (本机五趟基线里 CDISC 只有 q78 会动)。15 题之外多出来的题, 用第 ③ 批「新镜像、三个开关都关」那一趟对线上镜像那一趟来解释: 关着开关仍然不同 = 波动; 否则停。
- **T4 的比法**: 逐题红绿对着本机最终产品代码的 `../heldout/v1_after_35e2917.json`、`v2_after_35e2917.json` 比 (`testport_judge.py`), 不只比分组合计。两个档各跑一遍 (私有数据根与公开数据根各有一份 `meta.yaml`; 开工前已比过三份 sha256 相同)。
- **T6 的做法**: 不止看一道题 —— 在关开关的实例上跑留出题 v1 整套, 预期逐题回到改前 (main `f93144d`: F-1 形 19/20、F-2 形 3/13、对照 4/6, `../heldout/redlist_main_f93144d.json`)。生效值读两处: 容器环境里的 `Settings()`, 以及服务进程 (PID 1) 自己的环境里那三个键。
- **T7 / T8 的题目与模型** (都出自留出题或 140 题; 不含抽检 5 题, 不含任务点名的两处原始现象):
  - 私有档: 第 13 项探测 (真答题, 新旧各一次) 用留出题 **h2_11** (SV 域的 Required 变量, 英文, 事实段有总数核对), 模型取 `/api/info` 可选模型里带 haiku 的那个 (没有就用 default), 显式传 `corpus: "cdisc"` (不触发判库的那次模型调用)。新镜像那一次兼作 T8 的私有档一道。
  - 公开档 (默认模型, 应为 Haiku 5.5): 第 13 项探测用 140 题里没有受影响的 **q03** (不在同进程成对比较有变化的 37 题里), 新旧各一次; 新镜像上另答 **h2_01** (PR 域 Core = Exp, 有计数核对; 本机那次回答碰到过「补数」) 与 **B03** (F-1, 决定选 Ex(3) 的那一道)。
  - 计数闸: `/api/ask` 的响应里没有违例字段, 违例只进日志 → 两样都查: 测试容器日志里 `structured_count_violation` 的条数, 以及答案里有没有更正段 (`Authoritative correction`)。引用拿响应里的 `sources` 比。
- **模型调用的账** (上限 14 次 / 0.60 美元, 续写的每一轮也算一次): 计划 私有档 2 次 (新旧各 1) + 公开档 4 次 (q03 新旧各 1、h2_01、B03) + 第 6 步公开站真问 2 次 = **8 次**。脚本里没有重试; 每批跑完先算账再起下一批, 超了就停。
- **与任务说明不同的选择 (1 处)**: 先例里公开档的临时实例不带 key (只做浏览器检查)。这次 T8 要在公开档上真答题, 所以公开档的两个测试容器**只读挂载公开站的 env 文件** (与正式部署工作流里的验收容器相同; 不读不印它的内容), 数据用公开线上 chroma / meta 的副本, quota 库让容器在副本目录里新建 (不碰线上的账本), 网络用默认网桥 (不加入公开网络)。起不来或没有 key 就停下报告, 不拿私有站的 env 文件去凑。

## 第 3 步: 只构建 run 361 —— **失败, 停在这里** (12:55Z – 13:01Z)

- **12:55:50Z** 派发 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → 204。**只派发了这一次, 没有重试。**
- run **361** (头提交 `53cb573`): job 729 `deploy` **failure** (12:55:54Z → 13:01:10Z), 失败在「测试」步; 之后的登录、构建并推送、部署类步骤全部 skipped。job 730 `deploy_public` skipped。**没有构建出镜像。**
- CI 测试 `3 failed, 4049 passed, 60 skipped, 3 deselected`; 浏览器用例被跳过 0 条 (Playwright 安装 33 秒)。
- 失败的 3 条是分支新增的 `tests/test_retrieval_gap_levers.py::test_prod_engine_receives_*`: 夹具真跑 `lifespan`, 没有关研读包, CI 上没有 gitignored 的 `data/study/st01/` → `maybe_build_dossier` 按设计拒绝启动。测试对环境的假设错了, 不是产品代码的缺陷; 本机有数据所以一直是绿的, 这条分支此前从没有上过 CI。
- 判据对照:

| 判据 | 结果 |
|---|---|
| `deploy` job 成功 | **不满足** (failure) |
| CI 测试全部通过 | **不满足** (3 条红) |
| 浏览器用例被跳过 0 条 | 满足 |
| `deploy_public` 是 skipped | 满足 |
| 线上没有变化 | 满足 (`snap_1_after_run361.txt`、`snap_1_extra.txt` 与开工前逐行相同) |
| 记下镜像的完整标签和摘要 | 没有镜像 |

- 原始日志 `ci_run361_job729.log` (原样归档); 失败归档 (规则 B) `../failures/deploy_step3_build_only_attempt_1.md` (根因、本机复现命令、两种修法、要协调方放行的事)。
- 按任务说明「任何一条判据不满足: 停下报告」「失败不重试」, **第 4、5、6 步都没有做**。测试端口的三批脚本 (`testport_prv.sh`、`testport_pub.sh`、`testport_off.sh`) 与本机判定脚本 (`testport_judge.py`) 已写好、只做过语法检查, **没有运行过**。

## 第一次停下时的状态 (13:11Z; 之后协调方放行了修测试与第二次派发, 见下一节; 这一节与紧接着的两节保留当时的原文)

- 两个远端的 main = 本地 main = 合并提交 `53cb573` (已推送, 推后没有被触发的运行)。分支的提交号都留在了公开的 main 上。
- 线上: 私有站 api / ui 与公开站都是 `b31d27af7599e5986e2b70c83058fd0c5a1f0fdd`, 健康检查 200, 启动时间与重启计数没有变; 连接器没有动; 数据根没有变; 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true` (没动)。
- **公开仓库的 main 现在领先于线上镜像**: main 上有检索修复的代码, 线上还是修复之前的镜像。这不影响线上 (只有派发或带运行时路径的推送才会部署), 但下一次任何人往 main 推运行时路径上的改动且不带 `[skip ci]`, 会触发一次带部署的运行 —— 它会先在同一处测试失败而停下, 不会部署。
- 模型调用 0 次、0 美元 (预算 14 次 / 0.60 美元)。临时容器、副本、ssh 转发: 没有起过, 残留 0。
- 本目录的记录与脚本、失败归档都**没有提交** (未跟踪文件): 如果协调方放行修测试, 那个提交要单独推送, 不能把上线记录带上去; 所以记录留到修复推送之后再本地提交。
- 本机 venv 多装了 `playwright==1.66.0` (不在 pyproject / uv.lock 里; 下次 `uv sync` 会卸掉)。

### 当时写的回滚办法

线上没有动过, 不需要回滚。main 上的合并提交如果要撤: 那是改历史或再加一个 revert 提交, 都要主人或协调方决定 (本段不强推、不动历史)。
以下留给之后的部署: 两个站一起退回 = 手动运行同一个工作流, `tag=b31d27af7599e5986e2b70c83058fd0c5a1f0fdd`, `deploy=true` (知识库指纹相同, 不换数据)。「关开关」这条回滚手段要等 T6 验证过才能写。

### 修法的验证 (只在临时克隆里做, 主检出与远端都没有动; 13:03Z – 13:11Z)

详见 `../failures/deploy_step3_build_only_attempt_1.md`。在没有数据的干净克隆里 (头提交 `53cb573`, 没有 `data/study`、`data/chroma`、`.env`):
不改 → 同样的 3 条失败、同一个报错 (克隆等价于 CI); 只给夹具加一行 `"dossier_enabled": False` → 那 3 条通过, CI 同款全量命令 `4053 passed, 59 skipped, 0 failed`。
修法没有在真正的 CI runner 上跑过; 没有提交、没有推送、没有第二次派发 —— 这三件都要协调方放行。

### 当时写的小结 (到第一次停下为止)

- **保留下来的做法**: 推送前先在这台 Gitea 上把「取消运行」的接口核实到「请求进得了处理函数」这一步, 再推; 合并冲突按文本解、解完用脚本对两边逐条比, 不重排 JSON; 合并提交与推送之间不往 main 上放别的提交 (判据预登记留作未跟踪文件, 用 sha256 证明先后); 判据不满足就停, 根因查到能复现为止再报; 修法只在临时克隆里试。
- **必须补上的缺口**: ① **一条只有本地提交的分支, 合并前没有任何一步等价于「在没有本机数据的环境里跑一遍测试」** —— 本机全量 pytest 有 `data/study/`, 查不出「测试悄悄依赖本机数据」这一类。以后合并前加一步: 在不带 `data/` 的干净克隆里跑 CI 同款命令 (本次约 3 分半)。② 新写会启动 `lifespan` 的测试时, 要么带 `local_data`, 要么把依赖本机数据的通道在夹具里关掉; 这条约定现在只存在于另外 5 个文件的写法里, 没有写成规则。③ 测试端口三批脚本写好了但一次没跑, 里面对公开档真答题路径的假设 (不带 cookie 的免费提问走 `/api/ask` 能拿到 200) 还没有验证。
- **关键决策复盘**: (1) 推送在只构建之前做 (任务说明的顺序), 所以 CI 红的时候合并提交已经在公开仓库上 —— 没有影响线上, 但公开 main 现在在 CI 上是红的; 如果顺序是「先在分支上跑一次 CI 再合并」, 这次失败会发生在推 main 之前。(2) 失败后没有自己改测试、没有第二次派发, 只做了不动仓库的根因复现与修法验证。(3) 上线记录不提交, 避免修测试的提交推送时把记录带上去。

## 第 3 步之二: 修测试 → 独立审查 → 推送 → 第二次只构建 run 362 —— success (13:12Z – 13:34Z)

**放行** (bot 受托代裁, 协调方 2026-12-22 对上报的答复; 不是主人逐条裁定。协调方写明的依据: 主人同意的是把这条分支合进 main、推到公开仓库并部署; 这个提交只改一个测试文件、不进镜像, 是完成这次上线所必需的; 已在待办项上告知主人):
修法用「夹具里加 `"dossier_enabled": False`」, 只动 `tests/test_retrieval_gap_levers.py` 一处; 提交前由另一种类型的 subagent 独立审; 第 3 关允许派发第二次, 只这一次, 再失败就停。

- **改动**: 一行 (`fix_dossier_fixture.diff`)。`boot` 夹具的 `settings.model_copy(update={…})` 里加 `"dossier_enabled": False`。
- **独立审查 (规则 D)**: `verifier` 类 subagent (opus; 与写改动的不是同一类型、同一会话)。只给了 diff、CI 失败日志节选、复跑命令, 没有给我的结论 (任务书 `review_fix_prompt.md`)。意见原样存 `REVIEW_fix_dossier_fixture.md`。结论 **PASS, 没有必须在提交前改的问题**:
  - 已跟踪文件的改动只有这一行, 与待审 diff 逐字相同。
  - 接线仍测得到: 在它自己的克隆里把 `server/main.py` 传两个开关的两行逐个改坏, 共 15 种变异 (任务书要求的 6 种: 各自写死 True、写死 False、整行删掉; 另加 9 种), 每一种都至少让 1 条变红, 没有一种 3 条全绿; 做完还原, 克隆的 diff 仍只有这一行。
  - 没有本机数据的干净克隆 (没有 `data/study`、`data/chroma`、`.env`): 不打 diff → 同样 3 条失败、同一个报错; 打 diff → CI 同款全量 `4053 passed, 59 skipped, 3 deselected`, 0 failed。
  - 与协调方条件的一处出入: 条件写「提交之前审」又写「对新的头提交跑」; 提交之前没有新的头提交, 所以审查者是在 `53cb573` 的克隆里打上待审 diff 跑的。提交后我核对了 `git diff 53cb573 aa2cc88` 与审查过的 diff 逐字相同 (树相同)。
  - 审查者的变异在它自己的克隆里做, 没有在主检出里做 (我给它的约束: 主检出只读)。主检出的工作区审查前后相同。
  - 它的备注 (不挡提交): 这个夹具是逐项关闭依赖研究数据的开关的, 将来再加一个默认开、又依赖研究数据的开关会重演; `tests/test_p2_l3_instance.py` 有一份 `STUDY_SWITCHES` 清单可以复用。记入「要补的缺口」。
- **提交** `aa2cc88eaf6a7b9e57fde159d22d0bd55f434386` (`test: … [skip ci]`), pre-commit 红线闸 CLEAN。
- **推送前**: 部署路径对 `35e2917` 逐个相同 (同一条 `git diff --quiet`, 退出码 0); `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD` 拦截项 0 (`prepush_scan_fix.txt`; 1 个提交、1 行); 题面 0 / 内部域名 0 / ssh 主机词 0 (范围只有 12 行, `prepush_extra_scan.py` 的千行下限会拒跑, 用同样三项口径直接扫的); oidscan CLEAN; 本机全量 pytest `4112 passed`, 跳过 0 (`pytest_fix_aa2cc88.txt`); 最新运行 id 361。
- **13:26:50Z** `git push origin main` (非强推): 两个远端都是 `53cb573..aa2cc88`, `git ls-remote` 两边的 main 都是 `aa2cc88eaf6a…`。推后 30 / 60 / 90 秒没有被触发的运行 (`push_watch_fix_out.txt`)。
- **13:28:21Z** 第二次派发只构建 (同样的正文) → 204。**这一关一共派发了两次 (第一次 run 361 失败), 没有第三次。**
- run **362** (头提交 `aa2cc88`): job 731 `deploy` **success** (13:28:22Z → 13:33:38Z, 约 5 分 16 秒); job 732 `deploy_public` skipped。

| 判据 | 结果 |
|---|---|
| `deploy` job 成功 | 满足。测试、登录、确定标签、构建并推送 success; 部署类步骤全部 skipped |
| CI 测试全部通过 | 满足: `4052 passed, 60 skipped, 3 deselected` (日志第 957 行)。run 361 是 3 failed + 4049 passed, 那 3 条转绿 |
| 浏览器用例被跳过 0 条 | 满足 (Playwright 安装 33 秒; 60 条跳过都是没有研究数据 / 没有索引 / 没有 KB tag) |
| `deploy_public` 是 skipped | 满足 |
| 线上没有变化 | 满足: `snap_2_after_run362.txt` 对开工前只差 sdtm-rag 镜像数 2 → 3; `snap_2_extra.txt` 相同 |
| 镜像 | `192.168.100.58/bojiang/sdtm-rag:aa2cc88eaf6a7b9e57fde159d22d0bd55f434386`, digest `sha256:adf244a976a9182638cbd73edd527bbcc9ad654c444d28c39f35eeb087c16315` (日志第 1082 行) |

- 原始日志 `ci_run362_job731.log` (原样归档; 密钥形状 0、`/Users` 路径 0、内部域名 0)。
- 镜像标签是 `aa2cc88` 而不是合并提交 `53cb573`: 两者只差 `tests/` 里那一行, `tests/` 不进镜像; 部署路径上的文件 `aa2cc88` = `53cb573` = `35e2917`。
- 部署后核对用的工具已在派发正式部署之前用线上现镜像试通: `hash_check.sh` (两个站各 27 / 27 与 `b31d27a` 相同)、隔离探测的对照侧 (7 个内网目标都可达)、经 Cloudflare 的四项、`live_ask.py --dry` (系统 Chrome 打开公开站首页, 不提问)。
- 本记录在这里做一次本地提交 (带 `[skip ci]`, 不推送), 让「判据与做法写在测试端口开跑之前」可以按提交核查。第一次停下时本文件的 sha256 是 `36a62992…` (写进了给协调方的上报)。

## 第 4 步: 测试端口 —— 全部通过 (13:34Z – 13:45Z)

新镜像 `aa2cc88` 对线上镜像 `b31d27a`。三批 + 两次补跑, 同时最多 2 个测试容器。原始输出 `testport_{prv,prvask,pub,pubask,off}_out.txt` (机器可读部分在 `tp_data/`), 本机判定 `testport_judge.py judge` → `testport_judge_out.txt`。

| 号 | 私有档 | 公开档 |
|---|---|---|
| T1 | 新 7 秒、旧 9 秒 health 200; 新鲜度 OK `477bac3ce565…`; 三个集合 4333 / 959 / 125 新旧相同; `/api/info` 19 键相同 | 新 7 秒、旧 9 秒; 新鲜度 OK 同指纹; 公开 chroma 只有 `sdtm_kb_v1` 4333, 新旧相同; `/api/info` 7 键相同 (公开档本来就只有 7 个键) |
| T2 | 140 题 avg 0.9917 = 0.9917, 满分 138 = 138 (q126、q38 非满分, 新旧相同); **recall 下降 0 题**、上升 0 题 | 同左, **下降 0 题** |
| T3 | top5 有变化 **15 题, 恰好是本机那 15 题** (15 题内 15、没变的 0、多出来的 0) | 同左, **恰好那 15 题** |
| T4 | v1: F-1 形 20/20、F-2 形 13/13、对照 5/6 (红的只有 c_02); v2: A 10/10、B 10/10、C 10/10、D 8/8。**与本机 `35e2917` 的结果逐题红绿相同 (77 题 0 题不同)** | 同左, **77 题 0 题不同** |
| T5 | study 51 条 avg 0.875 = 0.875, 满分 45 = 45; **recall 下降 0 题**; top5 有变化 2 题 (st01_v11_q04、st01_v11_q25; 本机同进程成对比较在 study 上是 0 题 —— study 引擎没有 S1, 两个检索开关是空操作 —— 归为跨进程波动, 没有逐题核查) | 不适用 (公开档没有 study) |
| T7 | 13 项探测逐项相同 (前 12 项 + 补跑的第 13 项: 真答题 200 / 200, 头名与头值相同); HSTS 0 / 0、Set-Cookie 0 / 0 | 13 项探测逐项相同 (前 12 项 + 补跑的第 13 项: 200 / 200, 头名、头值、cookie 名与属性相同); HSTS 与 `sdtm_visitor` (httponly / samesite / secure) 新旧一致 |
| T8 | h2_11, `claude-sonnet-5-5`: 200; 期望的 4 个 Req 变量列全; 计数闸日志违例 0、无更正段; 6 处引用的文件都在来源列表里, 指明变量小节的 3 处块都在 | q03 / h2_01 / B03, `claude-haiku-5-5`: 都是 200。h2_01 列出唯一的期望变量 PRSTDTC, 回答里说了「Req (5 …) or Perm (39)」; B03 的期望块排第 3、回答引了 4.2.8; 三题计数闸日志违例 0、无更正段; 引用 15 / 2 / 3 处, 文件全部在来源列表里, 指明变量小节的 1 处块在 |
| 静态文件 | (与公开档是同一个镜像) | 首页 sha 新旧相同; 27 个静态文件清单与内容逐个相同 |

- **T6 回滚开关** (`testport_off.sh`, 新镜像 + 三个开关都设 false): ① 能启动, 7 秒内 health 200, 重启计数 0, 新鲜度 OK; ② 三个生效值 `Settings()` 读到都是 **False**, 服务进程 (PID 1) 环境里三个键都是 `false`;
  ③ 留出题 v1 整套: F-1 形 19/20、F-2 形 3/13、对照 4/6, **与改前 (main `f93144d`) 逐题红绿相同 (39 题 0 题不同)**; 退回红的 F-2 题 10 道 (h2_03 ~ h2_09、h2_11 ~ h2_13)。另: 这个实例上的 CDISC 140 题对线上镜像那一趟 recall 0 题不同, top5 只有 q78 不同 (本机基线五趟里唯一会波动的那题)。
  三样都成立 → 「关开关」可以写成回滚手段。
- **T9**: 每一批结束时线上私有 api、公开容器、连接器的镜像、启动时间、重启计数都与开始时相同, health 200; 公开线上 chroma 清单与 meta 摘要不变, 公开网络成员数 2 (测试容器没有加入)。部署前快照 `snap_3_before_deploy.txt` 对开工前只差 sdtm-rag 镜像数 2 → 3。测试容器、副本、临时目录残留 0; 没有开过 ssh 转发。
- 仅供参考 (不是判据): 部署机上留出题的 15 席与本机逐块完全相同的题, 私有档 63 / 77、公开档 61 / 77; 红绿判定都相同。差的是近似检索的跨进程波动落在不影响判定的席位上。

### 这一步里脚本出过的四次错 (都是测试脚本的毛病, 不是镜像的; 每次都没有发生模型调用, 线上没有受影响)

| 次 | 现象 | 原因 | 处理 |
|---|---|---|---|
| 1 | `testport_prv.sh` 的第 13 项探测 (真答题) 新旧都是 429 | 我在探测脚本开头多加了一次 `/api/info` (取可选模型), 加上前 12 项把私有档限流的突发额度用完了 (先例是 13 个请求连发, 这次 14 个) | 检索类判据那一趟的结果照用; 真答题另起 `testport_prv_ask.sh` 补跑 (健康后等 30 秒, 新旧各问一次) |
| 2 | 私有档可选模型里没有 haiku (`opus-5 / sonnet-5 / opus-5-5 / sonnet-5-5`) | 预登记时不知道 | 补跑用 `sonnet-5-5` (与 `sonnet-5` 同价, 可选里最便宜的一档) —— 所以这两次调用比预想的贵 (各约 0.06 美元) |
| 3 | `testport_pub.sh` 起来后两次在 T1 处退出 (`testport_pub_attempt{1,2}_out.txt`) | 我按私有档的形状读公开档的 `/api/info` (取 `chunk_count`、断言不少于 10 个键); 公开档只有 7 个键、没有 `chunk_count` | 改成 `.get` 与「不少于 5 个键」后重跑; 两次退出时清理都执行了, 残留 0 |
| 4 | `testport_pub.sh` 的 4 次真答题都是 422 `model_not_allowed` | 请求体没有带 `model`; 公开档只放行可选模型表里的 id | 另起 `testport_pub_ask.sh` 补跑, 请求体加 `"model": "haiku-5-5"` |

这些改动都发生在判据预登记的提交 (`5e4f558`) 之后, 改的是脚本怎样取数, 没有改判据与题目。旧镜像私有档那份回答里有 1 处 `[Source: Structured Facts]` (不带文件, 判定脚本标了出来) —— 那是线上现镜像的回答, 不在 T8 的范围里。

### 模型调用的账 (到第 4 步结束)

6 次、约 0.127 美元: 私有档 2 次 (`claude-sonnet-5-5`, 0.0553 + 0.0591), 公开档 4 次 (`claude-haiku-5-5`, 0.0033 + 0.0025 + 0.0032 + 0.0034)。没有续写轮, 没有截断。按响应里的 usage 与 `server/cost.py` 的单价算。余量 8 次 / 约 0.47 美元; 第 6 步计划 2 次。

## 第 5 步: 正式部署 run 363 —— 两个 job 都 success (13:48Z – 13:51Z)

- 派发前: 快照 `snap_3_before_deploy.txt` (对开工前只差新镜像); 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true` (只读 GET, 没动); 远端 main = `aa2cc88`; 最新运行 362、没有在跑的; 虚拟机里用 `nohup` 起每秒一次的只读轮询 (540 秒, `poll.sh` → `poll_deploy.log`), 确认已经在写、两个站都是 200 之后才派发。
- **13:48:49Z** 派发 `{"ref":"main","inputs":{"tag":"aa2cc88eaf6a7b9e57fde159d22d0bd55f434386","deploy":"true","force_data_mismatch":"false"}}` → 204。**只派发了这一次。**
- run **363**: `deploy` (job 733, 13:48:54Z → 13:49:33Z): 部署前线上 `b31d27a`; KB 对齐 **`same`** (`477bac3ce565` 对 `477bac3ce565`), 不换数据; api / ui 运行镜像 `aa2cc88`; 健康检查 200。
  `deploy_public` (job 734, 13:49:36Z → 13:50:38Z): 隔离核对 PASS (12 行) → 临时容器验收通过 → 答题 key 探测通过 (只列模型) → 「公开实例已换成镜像 …aa2cc88… 并通过复验；数据未变（KB 指纹一致）」。
  两份日志 `ci_run363_job733.log`、`ci_run363_job734.log` 原样归档 (密钥形状 0、`/Users` 路径 0、内部域名 0)。
- **两个站打不开的时长** (轮询样本, 间隔约 1.05 秒, `poll_deploy.log`):
  - **私有站**: 最后一个 200 在 13:49:15.896, 第一个非 200 在 13:49:16.942, 恢复 200 在 13:49:28.486 → **约 11.5 – 12.6 秒** (run 312 约 10.5 – 11.5 秒)。
  - **公开站** (经网桥直连): 最后一个 200 在 13:50:28.118, 第一个非 200 在 13:50:29.166, 恢复 200 在 13:50:34.418 → **约 5.3 – 6.3 秒** (run 312 约 7.3 – 8.4 秒); 公开容器镜像在 13:50:30.215 的样本里变成 `aa2cc88`。
  - 连接器全程 `running r0`, 启动时间不变 (2026-12-14T00:47:29Z)。

## 第 6 步: 部署后核对 —— P1 ~ P6 全部通过 (13:51Z – 13:55Z)

| 号 | 结果 |
|---|---|
| P1 | `snap_4_after_deploy.txt` 对部署前: 私有 api / ui 与公开容器都是 **`aa2cc88`** (公开容器镜像 id = 构建的 digest `sha256:adf244a9…`); 三个容器重启计数 0; 私有数据根 0 行变化 (stamp、`meta.yaml` 摘要、chroma 的 inode 与文件名集合都不变); 公开线上 chroma 的 inode 不变、stamp `477bac3ce565…` / 4333 不变, **只有 `chroma.sqlite3` 的修改时间与内容摘要变了 (大小不变)**, quota 的 WAL 在旧容器停时合并回主文件 —— 与 run 289 / 312 的口径相同, 不是换数据。连接器启动时间与重启计数不变; 两份 env 文件的大小 / 修改时间 / 行数不变 (`snap_4_extra.txt` 与部署前逐行相同) |
| P2 | 隔离探测 (`iso_probe.sh`; 隔离侧 `iso_after.json` = 公开网络里的一次性容器、新镜像、参数照工作流; 对照侧 `iso_control.json` = 虚拟机本机) → `iso_judge.txt`: **PASS** (退出码 0, 12 行 PASS, 0 行 FAIL)。规则表 1 张、drop 5 条, 公开网络成员 2。部署前用同一工具跑过一遍, 也是 PASS (`iso_before_deploy*.{json,txt}`) |
| P3 | `hash_check.sh aa2cc88 …` → `hash_check_out.txt`: 公开站与私有站 **各 27 / 27 个文件 sha256 与提交相同**, 首页 200 |
| P4 | `p4_flags.sh` → `p4_flags_out.txt`: 私有 api 与公开 api 两个线上容器里, 三个开关的生效值都是 **True** (只输出了这三个布尔值); 两个服务进程的环境里这三个键出现 0 次, 即取的是镜像里的默认值 |
| P5 | 公开站经 Cloudflare (`p5_out.txt`): 首页 200、健康检查 200、HSTS `max-age=31536000`、`/openapi.json` 404。另: 私有站局域网健康检查 200 |
| P6 | 公开站真问两题 (`live_ask.py`, 系统 Chrome, 新的浏览器上下文; 用掉 2 道免费额度; `live/`): 见下 |

P6 的两题 (都出自留出题; 模型 `claude-haiku-5-5`, 各 1 次调用, 没有续写、没有截断):

| 题 | 结果 |
|---|---|
| h2_08 (F-2, EX 域 Role = Timing, 英文, 事实段有总数核对) | 期望的 **12 个变量全部列出** (回答开头「The EX domain has 12 variables with Role = Timing」); 另提到 EXTRT、EXDOSE 是在 EXSTDTC 的说明里, 没有说成 Timing; **没有更正**: 原始回答里没有 `Authoritative correction`, done 事件里没有 `counting_correction`; 4 处引用的文件都在来源列表 (15 块) 里; done 事件 `verified = false`; 页面上这一轮的模型标签是「Model: Claude Haiku 5.5 **⚠ unverified**」 |
| h1_13 (F-1, `--TEST` 超过 40 个字符, 中文) | 期望小节 4.5.3 的块**排第 1**; 回答 4 次引 `chapters/ch04_general_assumptions.md -- 4.5.3.1`; 5 处引用的文件都在来源列表里, 指明变量小节的 2 处块都在; 没有事实段、没有更正; done 事件 `verified = false` |

P6 要如实说明的一点: 页面上的内容我抓早了。脚本等的是「发送按钮不是 disabled」, 而回答生成期间那个按钮是「停止」状态、并不 disabled, 所以两张截图和 `*_page.json` 都是回答还在生成时的样子 (h2_08 那张只有来源卡片, h1_13 那张只有回答的开头)。
完整的回答、来源、done 事件取自浏览器实际收到的 `/api/ask_stream` 事件流 (`*_stream.json`, 这是完整的)。「⚠ unverified」的页面证据是 h1_13 抓取时页面上唯一的一个模型标签 —— 当时 h1_13 还在生成 (标签要到 done 之后才画), 所以它属于已经答完的 h2_08 那一轮; h1_13 这一轮的页面标签没有抓到, 依据是 done 事件的 `verified = false` 与线上 `/api/info` 里 `haiku-5-5` 的 `verified = false`。没有为了补截图再问一题 (那会多用访客额度)。

P6 要如实说明的第二点: **h1_13 不是孤立提问, 是接在 h2_08 后面的追问。** 脚本在两题之间重新打开了首页, 以为这样就是新会话; 实际上页面从浏览器本地存储里恢复了上一段对话 (`h1_13_page.json`: 30 张卡片、4 个气泡), 网页发请求时会带上历史 (`webchat/app.js` 的 `historyFromMessages`), 所以模型答 h1_13 时看得到 h2_08 那一轮。检索只用当前这一问: 期望块排第 1、15 块来源与测试端口孤立检索时的判定一致 (那里 h1_13 也是第 1)。受影响的只可能是回答的措辞; 回答引的是 4.5.3.1, 内容与该小节相符。h2_08 是第一题, 不受影响。

### 模型调用的账 (全程)

**8 次、约 0.132 美元** (上限 14 次 / 0.60 美元): 测试端口 6 次 0.127 美元 + 公开站真问 2 次 0.005 美元 (0.0026 + 0.0023)。没有续写轮。
已核对没有漏算的: 公开档不做判库 (`federation_enabled` 在公开档被强制关, 线上两题 sources 事件的 `routed_corpus` 都是 null), 私有档两次都显式传了 `corpus: "cdisc"`; 检索侧的域名扩写 (`server/domain_expand.py`) 是确定性的, 不调模型; 8 次都没有续写轮。
没有计入的: 检索评测与留出题判定里的查询向量调用 (OpenAI embedding, 不是答题模型; 三批合计约 140 × 5 + 51 × 2 + 77 × 2 + 39 条查询); 部署工作流自己的答题 key 探测 (只列模型, 不产生 token)。

## 回滚办法

1. **整体退回上一个镜像 (两个站一起)**: 手动运行 `sdtm-rag` 工作流, `tag=b31d27af7599e5986e2b70c83058fd0c5a1f0fdd`, `deploy=true` (变量开着 → 私有站后接公开站, 各中断约 6 – 12 秒)。知识库指纹相同 (`477bac3ce565`), 不换数据。给了 tag 就跳过测试步。由协调方决定是否执行。
2. **关开关 (不换镜像)**: 三个开关任一设成 false 并重启容器, 该项回到改前的行为: `SDTM_RAG_DOMAIN_ATTRIBUTE_FACTS_ENABLED` (事实段的属性表)、`SDTM_RAG_SPEC_SEAT_BY_ASK_ENABLED` (规格席位按题面选)、`SDTM_RAG_GENERIC_VAR_USAGE_INJECT_ENABLED` (通用变量用法题补第 4 章)。
   - **验证过的范围 (T6)**: 新镜像 + 容器环境变量 (`docker run -e`) 这条路 —— 能启动、三个生效值都是 False、留出题 v1 的 39 题逐题回到改前的红绿、CDISC 140 题的 top5 与线上旧镜像只差 1 道本来就会波动的题。
   - **没有验证的**: 线上真要关, 得把这一行写进 env 文件 (私有 `/opt/sdtm-rag/.env`、公开 `/opt/sdtm-rag-public/.env`) 或 compose 再重启; 「经 env 文件」这条路没有试过 (pydantic 读 env 文件与读环境变量是同一套解析, 按理相同, 但没有实测), 改 env 文件也不在本段的授权里。公开站改 env 文件的写法与坑照 `docs/plans/P3_4_tunnel_owner_steps.md` 文末那一节 (那里记着: 键名大小写写错会「不生效但健康」)。
   - 关的是检索与事实段; 计数闸里「允许的其他计数」随属性表一起消失, 不需要单独关。

## 与任务说明不一致的地方

1. **第 3 关派发了两次**: 第一次 (run 361) CI 测试红了 3 条; 协调方放行 (bot 受托代裁) 后修测试、第二次 (run 362) 成功。没有第三次。
2. **镜像标签是 `aa2cc88`, 不是合并提交 `53cb573`**: 多出的那个提交只改 `tests/` 里一行, 不进镜像; 部署路径上的文件 `aa2cc88` = `53cb573` = `35e2917`。main 上因此多了一个任务说明里没有的提交。
3. **独立审查是在 `53cb573` 的克隆 + 待审 diff 上跑的**, 不是在新的头提交上 (提交之前还没有它); 提交后核对了两者的 diff 逐字相同。审查者的变异在它自己的克隆里做, 没有在主检出里做。
4. **私有档真答题用的是 `claude-sonnet-5-5`**: 私有档可选模型里没有 haiku; 新旧各一次约 0.06 美元。
5. **判据预登记的提交 (`5e4f558`) 之后, 测试端口脚本改过四处取数方式** (见第 4 步的表), 判据与题目没有改。真答题因此是在单独的补跑里做的, 不是与 13 项探测在同一次运行里。
6. **T8 公开档的测试容器只读挂载了公开站的 env 文件** (预登记时写明; 先例里公开档临时实例不带 key)。没有读、没有打印它的内容。
7. **study 的 top5 有 2 题变化** (st01_v11_q04、st01_v11_q25), 按跨进程波动记, 没有逐题核查; recall 逐题相同。
8. **P6 的页面截图抓早了** (见第 6 步), 完整回答取自事件流; **P6 的第二题 (h1_13) 带着第一题的对话历史** (脚本没有真的开新会话)。
9. **第 1 步的本机 pytest 带上了浏览器用例**, 为此给本机 venv 加装了 `playwright==1.66.0` (不在 pyproject / uv.lock 里; 协调方: 留着不动)。
10. 留档里「`todo_later` 下标 61 ~ 65」的补记 (合并后是 70 – 74) 已写进 `../checkpoints/stage2_report.md` §13, 在本地提交里, 等收尾推送。

## 小结 (规则 C)

- **保留下来的做法**:
  - 推送前先在这台 Gitea 上把「取消运行」的接口核实到「请求进得了处理函数」, 再推; 头提交固定 `[skip ci]` + 推后 30 / 60 / 90 秒盯运行列表。
  - 合并冲突按文本解, 解完用脚本对两边逐条比。
  - 判据先写进记录并提交, 再开跑; 机器可读结果 (`@@` 行) 带回本机, 用脚本对着本机的存档逐题比, 不只比合计。
  - 测试端口分批, 同时最多 2 个容器; 每批自带清理与「线上前后对比」。
  - 这次的差异是设计出来的, 所以判据写成「恰好落在哪些题」和「不少于多少题」两头都卡; 实测两个档都恰好是那 15 题。
  - 回滚开关不只看生效值, 还看行为逐题退回改前。
  - 部署后核对的工具在派发部署之前全部用线上现镜像试通。
  - 失败就停: run 361 之后没有自己改测试、没有第二次派发, 只做了不动仓库的根因复现与修法验证, 再上报。
- **必须补上的缺口**:
  1. **以后合并之前, 先在没有本机数据的干净克隆里跑一遍 CI 同款命令** (没有 `data/study`、`data/chroma`、`.env`; 本次约 3 分半)。一条只有本地提交的分支, 本机全量 pytest 查不出「测试悄悄依赖本机数据」这一类 —— run 361 就是这样红的, 而且红在合并提交已经推上公开仓库之后。
  2. 新写会启动 `lifespan` 的测试时, 要么带 `local_data`, 要么把依赖本机数据的通道在夹具里关掉; 这条约定只存在于另外 5 个文件的写法里, 没有写成规则。`boot` 夹具现在是逐项关的, 将来再加一个默认开、又依赖研究数据的开关会重演 (审查者建议复用 `tests/test_p2_l3_instance.py` 的 `STUDY_SWITCHES`)。
  3. 测试端口脚本对公开档的三处假设 (`/api/info` 的形状、提问必须带 `model`、限流的突发额度) 都是跑了才知道的, 各费一次重跑。`testport_pub.sh`、`testport_pub_ask.sh`、`testport_prv_ask.sh` 现在是跑通过的版本, 下次直接用; 真答题不要和 13 项探测连发。
  4. 浏览器真问的脚本要等发送按钮**退出「停止」状态**再抓页面 (这条在本机的工作备忘里本来就有, 这次没有照做); `live_ask.py` 的等待条件要改, 并且每题换一个新的浏览器上下文 (重新打开首页不等于新会话, 页面会恢复上一段对话)。
  5. 「关开关」经 env 文件这条路没有验过; 公开站的 env 文件写错键名会「不生效但健康」, 真要用之前先在测试副本上走一遍。
  6. 中、日文题面下计数闸没有总数核对 (改动之前就是这样, 第二段汇报 §8.1 已记); 这次线上真问的 F-2 题是英文的。
  7. 本文件没有独立审查 (规则 D 的缺口; 独立审查只覆盖了修测试那一行)。快照、日志、轮询样本、哈希比对、判定脚本的输出都能机械复核。
- **关键决策复盘**:
  1. 推送排在只构建之前 (任务说明的顺序), 所以 CI 红的时候合并提交已经在公开仓库上; 没有影响线上, 但公开 main 有约半小时在 CI 上是红的。如果先在分支上跑一次 CI (或上面第 1 条的干净克隆), 这次失败会发生在推 main 之前。
  2. 修法选「夹具里关研读包」而不是「加 `local_data` 标记」(协调方定): 那 3 条接线测试是独立审查第一轮要求补的, 标记会让它们在 CI 上不跑。
  3. 镜像从修测试之后的头提交构建, 而不是给合并提交单独构建: 工作流只能构建 main 的头提交; 部署路径相同已比对。
  4. T8 公开档挂载公开站的 env 文件, 而不是拿私有站的 key 凑: 测的才是线上那把 key 与线上的模型设置。
  5. P6 的截图抓早了之后没有再问一题: 访客额度与「只用 2 道」的约定优先, 证据改用事件流。

## 仍未验证

1. 「关开关」经 env 文件生效 (见回滚办法)。
2. 线上私有站没有真问过 (第 6 步只要求公开站; 私有档的真答题证据在测试端口)。
3. 「点名各组之和」「多属性交集」两类放行的计数, 仍然没有被任何一份真实回答碰到 (第二段汇报 §8.1 的遗留, 这次的 4 道 F-2 真答题也没有碰到)。
4. h1_13 那一轮的页面模型标签没有抓到 (依据是 done 事件)。
5. 手机端没有看 (界面这次没有改)。

## 结束状态 (13:56Z)

- 私有站 api / ui 与公开站都是镜像 `192.168.100.58/bojiang/sdtm-rag:aa2cc88eaf6a7b9e57fde159d22d0bd55f434386` (digest `sha256:adf244a976a9182638cbd73edd527bbcc9ad654c444d28c39f35eeb087c16315`), 健康, 重启计数 0。连接器运行中、没有动过。变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true` (没动)。知识库与数据没有换。两份 env 文件没有动。
- 两个远端的 main = `aa2cc88`。本地 main 比远端多几个只含上线记录的提交 (都带 `[skip ci]`), **没有推送**, 留到收尾。
- 运行: 361 (只构建, 失败)、362 (只构建, 成功)、363 (部署, 两个 job 成功)。回滚镜像 `b31d27a` 还在虚拟机里。
- 临时容器、数据副本、ssh 转发残留 0; 虚拟机 `/tmp` 里轮询用的两个临时文件已删; 容器总数 29 / 运行中 29, 与开工前相同 (`final_state.txt`, 13:58Z)。轮询 540 秒共 504 个样本, 非 200 只有部署时那 16 个, 部署完成之后 0 个。
- 没有做的 (等协调方的下一条消息): 连接器升级; 收尾文档 (`docs/PROGRESS.md`、`CLAUDE.md`、`_progress.json` 看板) 与本地提交的推送; 重新抽检; 去掉「未验证」标记。

## 复跑命令

```sh
cd <本仓根>; E=.work/13_retrieval_gaps/evidence/deploy; TAG=aa2cc88eaf6a7b9e57fde159d22d0bd55f434386
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py e382539..$TAG; .venv/bin/python $E/prepush_extra_scan.py e382539..53cb573
VMS < .work/10_split_and_public/evidence/checkpoints/p3_stageC_snapshot.sh > $E/snap_N.txt; VMS < $E/snap_extra.sh
for s in testport_prv testport_prv_ask testport_pub testport_pub_ask testport_off; do { echo NEW_TAG=$TAG; cat $E/$s.sh; } | VMS > /tmp/$s.raw; done   # 线上已是新镜像后要先把脚本里的「线上镜像」改掉; 真答题会花钱
.venv/bin/python $E/testport_judge.py split <原始输出> <prv|prvask|pub|pubask|off>; .venv/bin/python $E/testport_judge.py judge
iso() { { echo "IMG=192.168.100.58/bojiang/sdtm-rag:$TAG"; echo "SIDE=$1"; echo "cat > /tmp/iso_probe.py <<'PYEOF'"; cat deploy/public-net/isolation_probe.py; echo PYEOF; cat $E/iso_probe.sh; } | VMS; }
iso isolated > $E/iso_after.json; iso control > $E/iso_control.json
python3 deploy/public-net/isolation_probe.py judge --isolated $E/iso_after.json --control $E/iso_control.json --isolated-net 10.201.8.0/24
sh $E/hash_check.sh $TAG https://sdtm.bojiang.org <私有站根 URL>; VMS < $E/p4_flags.sh
.venv/bin/python $E/live_ask.py <输出目录> https://sdtm.bojiang.org '<题号>=<题面>'   # 每题花公开站 1 道免费额度
sh $E/gitea.sh POST /repos/bojiang/sdtm-rag/actions/workflows/sdtm-rag.yml/dispatches '<正文见第 3 / 5 步>'   # 各一次
```

## 推送前扫描 (本记录的提交; 给收尾推送用, 本段没有推送)

对本地未推送的记录提交 (当时 3 个, 之后又加了补记的提交; 日志文件没有再变) (`origin/main..HEAD`) 预先跑了一遍 `p3_ui_byok_merge_prepush_scan.py`: **拦截项 6**, 全部是「白名单外邮箱」, 落在 3 份 CI 原始日志 (`ci_run361_job729.log`、`ci_run362_job731.log`、`ci_run363_job733.log`) 里, 各 2 处, 形状都是 `…@github.com`。
它们是 checkout 步骤配置的 git 地址改写前缀 (`url.<镜像仓库>.insteadOf <组织>@github.com:`), 不是邮箱 —— 与 12 的 `deploy_r3/DEPLOY.md` 记下的那 4 处是同一种, 当时的处理是原始日志保持原样不改。
home 路径、账号名、全名、邮箱原值、`.env` 取值都是 0; 密钥形状 0; PNG 2 张 (公开站页面截图, 侧栏有站点本来就公开显示的作者署名), 元数据块 0、原始字节里本机标识 0。pre-commit 红线闸每次提交都是 CLEAN。
另两项 (对 `origin/main..HEAD` 的 4 个记录提交, 17736 行): `prepush_extra_scan.py` **拦截项 0** (`data/study/` 下 4 个题集命中 0 / 0 / 0 / 0, 内部域名 0, ssh 主机词 0); 全仓 `scripts/oidscan_evidence.py` CLEAN (2028 个文件)。
**这 6 处要不要放行由协调方在收尾推送时定**, 执行会话没有自己放行 (也没有推送)。
