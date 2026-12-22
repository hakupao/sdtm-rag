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

