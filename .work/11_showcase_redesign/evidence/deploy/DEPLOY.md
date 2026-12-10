# 问答站换皮上线 (11): 合并 → 推送 → 只构建 → 测试端口 → 正式部署 (2026-12-10)

时间戳是 UTC。做法照 `.work/10_split_and_public/evidence/checkpoints/p3_ui_byok_deploy.md`。

## 授权
- 主人 2026-12-10 同意上线 (原话「四处先上线」, **经协调方转达**, 执行会话没有直接听到)。范围: 合并分支 `hakupao/webchat-frontend-task` (问答站换皮两轮 + 链接统一) 进 main、推送、只构建、测试端口、正式部署 (两个站)、部署后核对。
- 协调方的决定: `.work/11_showcase_redesign/` 里 16 处问答站旧地址提交前改写为 `sdtm.bojiang.org`, README 开头加说明; 截图里有旧地址的裁掉或不提交 (选 B)。

## 第 1 步: 合并与推送
- 推送前: `git fetch` 后 main = origin/main = `058d283`, 工作区只有未跟踪的 `.work/11_showcase_redesign/`。
- 分支 6 个提交 (`9e6bba7`…`c94705f`) 直接长在 `058d283` 上 → `git merge --ff-only`, 没有合并提交。分支改动不含 `server/ scripts/ eval/ deploy/container/ .gitea/`。
- 本机验收 (合并后): `node --test webchat/tests/*.test.mjs` 144/144; `pytest -m "not slow"` **3783 passed / 0 failed / 3 skipped**; 真浏览器 `tests/test_webchat_i18n_browser.py tests/test_webchat_stream_render.py` **111 passed** (用分支工作区 venv 里的 playwright)。
- `.work/11` 文档提交 `bec18c1` (`[skip ci]`, 作为推送的头提交):
  - 16 处旧地址改写 (inventory 第 5 行、proposal 第 113 行两处原句里同时列了新旧地址, 改成只列一次); 全目录文本 0 处。
  - 136 张 PNG 用 tesseract (eng+chi_sim) 识别: 旧地址只出现在 `mockups/shots/` 的样稿截图 (a 4 张、b 2 张能识别出, 实为样稿内文字) → **12 张样稿截图按改写后的样稿重新截取** (系统 Chrome, 1440×900 / 390×844 + 整页), 识别结果 0 处; 其余 124 张 0 处。没有不提交的截图。
  - 截图里的私有档画面是桩数据 (`shots.py` 用 `P.stub`); `ST01` 是公开的匿名研究代号。
  - 推送前检查 `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD`: 第一次拦到 1 处本机账号名 (`webchat_round2/eval140_2026-12-10.log` 里的临时目录路径) → 改成 `<临时目录>` 后修订本地提交; 复查剩 5 处「本机全名」= 作者区 / README 的署名 (`webchat/js/site.js` 注明由主人提供), 放行。密钥形状 0、JWT 0、PNG 元数据块 0。
- **07:02:25Z** `git push origin main` (非强推): Gitea 与 GitHub 都是 `058d283..bec18c1`。推后 25 / 50 / 80 秒没有被触发的运行 (最新仍 225)。

## 第 2 步: 只构建 run 284 —— success
- **07:04:01Z** 派发 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → 204。run **284** (job 597 success, `deploy_public` 598 skipped), 07:04:00Z → 07:08:43Z。CI 测试 **3723 passed / 0 failed / 63 skipped**。
- 镜像 `192.168.100.58/bojiang/sdtm-rag:bec18c11ab71369e0fe4ca819b97bc99f0966a73`, 镜像 ID `sha256:05fceadcac6f…`。前后快照只差镜像数 2 → 3 (`snap_0_before_build.txt` / `snap_1_before_deploy.txt`)。job 日志: 密钥形状 (区分大小写) 0、带用户名的路径 0 (不分大小写时命中的 11 处 `SK-451…` 是 runner 网络名 `GITEA-ACTIONS-TASK-451-WORKFLOW-…` 的一部分)。

## 第 3 步: 测试端口 (`testport.sh` → `testport_out.txt`) —— PASS
新 `bec18c1` 对线上 `515074d`, 各用线上 chroma 副本。
| 判据 | 结果 |
|---|---|
| 启动 / freshness / 集合 | 7 秒 health 200; OK `477bac3ce565…`; 4333 / 959 / 125 (与旧相同) |
| CDISC 140 题 | avg 0.9917, 满分 138 (q126、q38); **逐题 recall 0 差**, top5 不同 0 题 |
| study 51 条 | avg 0.875, 满分 45; **逐题 recall 0 差**, top5 不同 1 题 |
| 13 个响应头探测 | **逐项相同**; `/api/info` 19 键相同 |
| `/api/ask` 真答题 | 200 (`claude-sonnet-5-5`), 响应键集与旧相同 |
| 界面 | 新增静态文件 `favicon.svg`、`js/site.js`、`js/sources.js`、`js/theme.js`、`js/theme-boot.js` (都 200); 新增控件只有语言菜单 4 项与主题 3 项 |
| 线上 | 前后镜像、启动时间不变, health 200; 残留 0 |

### 浏览器 (`ui_instances.sh` 起两个临时实例, `ui_check.py`)
- 新镜像的私有档 (同测试端口) 与公开档 (公开线上 chroma / meta 副本, 不带 .env、不带 key) 实例, 只绑虚拟机 lima0 地址, 本机经 ssh 转发; 用完删掉, 残留 0。
- 系统 Chrome, 每档 中 / 英 / 日 × 浅 / 深 (桌面) + 2 个手机组合 = 16 次: **控制台错误 0、失败请求 0**; `<html lang>` 与界面语言对应, 深色背景 `rgb(11,17,32)`、浅色白色; 「关于」外链公开档 8 条 (知识库站、两仓、CDISC、作者主页 / GitHub、issues), 私有档 5 条; 首页与实际加载的 26 个文件中旧地址 0 处。
- 两处没有一次做成 (如实记录): ① 公开档实例第一次启动被自检拒绝 (`SDTM_RAG_SELECTABLE_MODELS` 没设, 默认模型的一轮预留额超过免费池 / 10) → 照 10 的 `p3_4c_local_public.sh` 补上模型与额度设置后启动; ② `ui_check.py` 第一次跑时私有档的来源卡片默认折叠, 等「可见」超时 (答案其实已出) → 改成等「存在」后重跑, **私有档实例因此真问了两次** (都用私有档的服务端 key)。
- 私有档实例用中文真问一题 (Opus 5): 15 张来源卡片, 「原文」链到 `github.com/hakupao/sdtm-pedia/blob/kb-2026.11.28/knowledge_base/...`。公开档实例没有 key, 不能真答 (真答在部署后的线上公开站做, 见下)。

## 第 4 步: 正式部署 run 285 —— 两个 job 都 success
- 派发前: 快照无变化 (除新镜像); 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true`; 虚拟机里起每秒一次的只读轮询 (`poll_deploy.log`)。
- **07:29:21Z** 派发 `{"ref":"main","inputs":{"tag":"bec18c11ab71369e0fe4ca819b97bc99f0966a73","deploy":"true","force_data_mismatch":"false"}}` → 204。**只派发了这一次。**
- run **285**: `deploy` (job 599, 07:29:19Z → 07:29:51Z): 部署前线上 `515074d`, KB 对齐 `same`, `sdtm-rag-api` Healthy, 健康检查 200。`deploy_public` (job 600, 07:29:52Z → 07:31:04Z): 隔离核对 PASS (7 个内网目标 timeout / open, 3 个外网可达) → 临时容器验收通过 → key 探测通过 → 「公开实例已换成镜像 …bec18c1… 并通过复验; 数据未变」。两份日志密钥形状 0、用户名路径 0。
- 中断 (轮询样本, 间隔约 1.05 秒): **私有站**最后一个 200 在 07:29:37.79、恢复 200 在 07:29:50.53 → 约 11–13 秒; **公开站** (经网桥直连) 07:30:52.12 → 07:31:01.59 → 约 7.4–9.5 秒。连接器全程 running、重启 0、启动时间不变。

## 第 5 步: 部署后核对 —— 全部符合
| 项 | 结果 |
|---|---|
| 快照对比 (`snap_2_after_deploy.txt`) | 私有 api / ui 与公开容器都是 `bec18c1`, 重启 0; 私有数据根 0 行变化; 公开线上 chroma inode 不变、stamp `477bac3ce565…` / 4333, 只有 `chroma.sqlite3` 修改时间变了 (同先例); quota 的 WAL 在旧容器停时合并回主文件 |
| 隔离 (`isolation_probe.py` 隔离侧 `iso_after.json` + 对照侧 `iso_control.json` → judge) | **PASS**; 规则表 1 张 5 条 drop; 巡检定时器、隔离单元 active |
| 线上文件 = 提交 (`hash_check.sh` → `hash_check_out.txt`; 旧域名经环境变量 `OLD_HOST` 传入, 不写进仓库) | `https://sdtm.bojiang.org` 与私有站 各 **27 / 27 个文件 sha256 与 `bec18c1` 的 `webchat/` 相同**; 旧地址 0 处 |
| 公开站经 Cloudflare | `GET /` 200, HSTS `max-age=31536000`, `/openapi.json` 404 |
| 浏览器 (`ui_check.py`, 新浏览器上下文无缓存) | 两站 16 次组合语言 / 主题都对; **公开站真问一题** (Haiku 5.5, 额度 10 → 9): 15 张来源卡片, 「原文」链接同上; 截图 `live/` |
| 控制台 | 私有站 0; 公开站每页 2 条, 都是 **Cloudflare 在边缘注入的 Web Analytics 脚本 `static.cloudflareinsights.com/beacon.min.js` 被本站 CSP (`script-src 'self'`) 拦下**: 不是本次改动带来的 (测试端口里响应头与旧镜像逐项相同), 页面功能不受影响; 要么在 Cloudflare 关掉该站的 Web Analytics 自动注入, 要么放宽 CSP (后者不建议) |

## 小结 (规则 C)
- **保留下来的做法**: 推送的头提交固定是带 `[skip ci]` 的文档提交 (界面提交 fast-forward 进来, 不改历史), 推后查运行列表; 只构建 → 测试端口 (新旧镜像同数据对照) → 临时实例上浏览器检查 → 正式部署, 每关一次派发; 部署前起每秒轮询, 中断时长用样本说; 线上是否生效用逐文件 sha256 对提交判定, 不靠目测。
- **必须补上的缺口**: ① 为检查「不出现旧域名」写的脚本和输出, 第一次提交时把旧域名原样写进了公开仓库 (`dc55a3a`), 复核时才发现 → 紧接的下一个提交改成运行时传入; **检查某个字符串不出现的工具, 自己不能含这个字符串**。② 浏览器脚本的等待条件没考虑私有档来源默认折叠, 多花了一次真答题。③ 公开档临时实例的启动参数之前没有现成脚本, 这次补了 `ui_instances.sh`。
- **关键决策复盘**: (1) 旧地址在样稿截图里 → 按改写后的样稿重新截取, 而不是裁图或不提交 (内容与原图相同, 只差地址); (2) 推送前检查的「本机全名」5 处是主人提供的作者署名, 自行放行并在汇报里说明; (3) 公开站控制台的 Cloudflare 注入脚本报错判为与本次无关 (响应头与旧镜像逐项相同), 不挡上线, 交主人定。

## 回滚办法
- 两站一起回到 `515074d`: 手动运行 `sdtm-rag`, `tag=515074d466c1741cccd991bc52c98c0fde268d39`, deploy=true (变量开着 → 私有站后接公开站「运行中」部署, 中断约 10 秒)。KB 指纹相同, 不换数据。
- 只退私有站: 先关变量 (要主人或协调方定), 再同上派发。只退公开站: 不能单独靠 tag; 立即下线 `docker stop sdtm-rag-public-api`。
- 本仓回退: 对 6 个界面提交 `git revert` (带 `[skip ci]`) 后再走只构建 → 测试端口 → 部署。

## 仍未验证
1. 手机上的样子只用桌面 Chrome 的手机模拟看了 (390×844), 没有真机 / Safari / Firefox。
2. 部署那几秒经 Cloudflare 的访客看到什么没有观测。
3. 本文件没有独立审查 (规则 D 的缺口); 快照、日志、轮询样本、哈希比对都能机械复核。

## 结束状态
私有站与公开站都是镜像 `bec18c11ab71369e0fe4ca819b97bc99f0966a73`; 连接器运行中; 变量 `true` (没动)。旧域名字符串仍在 `058d283`、`c94705f` (提交信息) 与 `dc55a3a` 的历史里, 没有改写历史。私有站用户按 `deploy/README.md`「发版」强刷一次 (`Cmd+Shift+R`)。临时容器、副本、ssh 转发残留 0。

## 复跑命令
```sh
R=<本仓根>; cd $R; E=.work/11_showcase_redesign/evidence/deploy; TAG=bec18c11ab71369e0fe4ca819b97bc99f0966a73
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py origin/main..HEAD
{ echo NEW_TAG=$TAG; cat $E/testport.sh; } | VMS
{ echo NEW_TAG=$TAG; echo ACTION=up; cat $E/ui_instances.sh; } | VMS; ssh -f -N -L 18101:192.168.64.2:18101 -L 18102:192.168.64.2:18102 <mini 主机>
OLD_HOST=<旧域名> <带 playwright 的 python> $E/ui_check.py <输出目录> prv=http://localhost:18101/ pub=http://localhost:18102/ --ask prv
{ echo NEW_TAG=$TAG; echo ACTION=down; cat $E/ui_instances.sh; } | VMS
VMS < .work/10_split_and_public/evidence/checkpoints/p3_stageC_snapshot.sh
OLD_HOST=<旧域名> sh $E/hash_check.sh $TAG https://sdtm.bojiang.org <私有站根 URL>
OLD_HOST=<旧域名> <带 playwright 的 python> $E/ui_check.py <输出目录> pub=https://sdtm.bojiang.org/ prv=<私有站根 URL>/ --ask pub   # 花公开站 1 题额度
# 派发 (各一次): POST .../actions/workflows/sdtm-rag.yml/dispatches, 正文见第 2 / 4 步
```
