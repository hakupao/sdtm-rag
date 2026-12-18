# 对外内容审查 + 出处剥离修复上线 (12): 合并 → 推送 → 只构建 → 测试端口 → 正式部署 (2026-12-10)

时间戳是 UTC。做法照 `.work/11_showcase_redesign/evidence/deploy/DEPLOY.md` (run 284 / 285)。

## 授权
- 主人 2026-12-10 同意上线 (原话「四处都上线」, **经协调方转达**, 执行会话没有直接听到)。范围: 合并两条分支进 main、推送、只构建、测试端口、正式部署 (两个站)、部署后核对; README 后端测试跳过原因补准 (中英)。

## 第 1 步: 合并与推送
- `git fetch` 后 main = origin/main = `e63f09b`, 工作区干净。
- 分支 `hakupao/task-1d89dd4b84b5-local-commit` 4 个提交 (`39820a0` `2da303c` 出处显示修复, `0303c8e` `bca3b34` 对外内容审查) 直接长在 `e63f09b` 上 → `git merge --ff-only`。
- 分支 `hakupao/model-verified-badge-audit` 的 `ccc86a5` (只有 `.work/10` 的抽检记录, `[skip ci]`) 也长在 `e63f09b` 上, 两条分支改的文件不重叠 → 在临时分支上 rebase 到合并后的 main (无冲突), 成为 **`f9f01ff`**, 再快进。原分支 `hakupao/model-verified-badge-audit` 没有动。
- README 跳过原因补准 (按 sdtm-pedia 的核实结果): 「无本地研究数据、索引、KB tag 或 Playwright 的环境下跳过 63 个」/ "63 skipped in environments without local study data, indexes, KB tags or Playwright" → 提交 **`f4539e4`** (`[skip ci]`, 推送的头提交)。`docs/project_details{,_CN}.md` 里同一处说法没动 (不在本次范围)。
- 服务端改动只有 `server/auth.py` 登录页的标题与 `<h1>` 文字 (「SDTM 知识库助手」→「SDTM Pedia 问答」); 不改响应头。
- 本机验收 (合并后): `node --test webchat/tests/*.test.mjs` **161/161**; `pytest -m "not slow"` **3783 passed / 3 skipped**; 真浏览器 `tests/test_webchat_i18n_browser.py tests/test_webchat_stream_render.py` **111 passed** (用 halibut 工作区 venv 里的 playwright)。
- 推送前检查 `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD`: 6 个提交、54 个文本文件、27 张 PNG, **拦截项 0**; `scripts/oidscan_evidence.py` 全仓 CLEAN。
- **10:10:57Z** `git push origin main` (非强推): Gitea 与 GitHub 都是 `e63f09b..f4539e4` (`git ls-remote` 两边都是 `f4539e4`)。推后 25 / 50 / 80 秒没有被触发的运行 (最新仍 285)。

## 第 2 步: 只构建 run 288 —— success
- **10:12:30Z** 派发 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → 204。run **288** (job 603 success, `deploy_public` 604 skipped), 10:12:35Z → 10:17:28Z。CI 测试 **3723 passed / 63 skipped** (与 README 一致)。
- 镜像 `192.168.100.58/bojiang/sdtm-rag:f4539e4518eb04570c6d836d41736e71faa4c153`, digest `sha256:fc28e46eb687…`。job 日志密钥形状 0、带用户名的路径 0。前后快照只差镜像数 3 → 4 (`snap_0_before_push.txt` / `snap_1_before_deploy.txt`)。

## 第 3 步: 测试端口 (`testport.sh` → `testport_out.txt`) —— PASS
新 `f4539e4` 对线上 `bec18c1`, 各用线上 chroma 副本。
| 判据 | 结果 |
|---|---|
| 启动 / freshness / 集合 | 7 秒 health 200; OK `477bac3ce565…`; 4333 / 959 / 125 (与旧相同) |
| CDISC 140 题 | avg 0.9917, 满分 138 (q126、q38); **逐题 recall 0 差** |
| study 51 条 | avg 0.875, 满分 45; **逐题 recall 0 差** |
| 13 个响应头探测 | **逐项相同**; `/api/info` 19 键相同 |
| `/api/ask` 真答题 | 200 (`claude-sonnet-5-5`), 响应键集与旧相同 |
| 界面 | 控件 id、按钮、静态文件清单与旧相同, 只有 `index.html` 内容变了 |
| 线上 | 前后镜像、启动时间不变, health 200; 残留 0 |

### 浏览器 (`ui_instances.sh` 起两个临时实例, `ui_check.py`)
- `ui_check.py` 在 11 的基础上加了: 每个组合比对站名 (`document.title` 与 `#topbar-title`) 和来源按钮文案 (页面自己的 i18n 模块按当前语言取 `src.open`); 真问时保存答案正文, 查三种出处残留 (空的 Sources 行、「（来源：[…md…]）」、连排的「· ·」) 和正文里的 `.md` 文件名。
- 每档 中 / 英 / 日 × 浅 / 深 (桌面) + 2 个手机组合 = 16 次: **站名 16/16 对** (中文「SDTM Pedia 问答」, 英 / 日「SDTM Pedia Q&A」)、**来源按钮 16/16 对** (「知识库文件 ↗」/「KB file ↗」/「KB ファイル ↗」)、控制台错误 0、失败请求 0。
- 私有档实例中文、英文各真问一题 (Opus 5, 私有档服务端 key): 都是 15 张来源卡片, 链接文字以「知识库文件 ↗」/「KB file ↗」开头 (后接文件路径); **答案正文四类残留都是 0**。公开档实例没有 key, 真答在部署后的线上公开站做。
- 观察 (与本次无关, 不挡上线): 私有档英文界面里语料开关与判定标签仍显示「CDISC 標準」「本研究 (ST01)」「研读 · 自动」「判定: 標準」, 只出现在私有档, 本次改动之前就是这样。

## 第 4 步: 正式部署 run 289 —— 两个 job 都 success
- 派发前: 快照只差新镜像; 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true`; 虚拟机里起每秒一次的只读轮询 (`poll.sh` → `poll_deploy.log`)。
- **10:36:56Z** 派发 `{"ref":"main","inputs":{"tag":"f4539e4518eb04570c6d836d41736e71faa4c153","deploy":"true","force_data_mismatch":"false"}}` → 204。**只派发了这一次。**
- run **289**: `deploy` (job 605, 10:36:58Z → 10:37:30Z): KB 对齐 `same`, `sdtm-rag-api` Healthy, 健康检查 200。`deploy_public` (job 606, 10:37:32Z → 10:38:34Z): 隔离核对 PASS → 临时容器验收通过 → key 探测通过 → 「公开实例已换成镜像 …f4539e4… 并通过复验; 数据未变 (KB 指纹一致)」。两份日志密钥形状 0、用户名路径 0。
- 中断 (轮询样本, 间隔约 1.05 秒): **私有站**最后一个 200 在 10:37:17.20、恢复 200 在 10:37:25.61 → 约 7–8 秒; **公开站** (经网桥直连) 10:38:25.30 → 10:38:31.61 → 约 5–6 秒。连接器全程 running、重启 0、启动时间不变。
- 轮询只记到 10:38:45 (预定 420 秒, ssh 会话提前结束), 已覆盖两次切换。

## 第 5 步: 部署后核对 —— 全部符合
| 项 | 结果 |
|---|---|
| 快照对比 (`snap_2_after_deploy.txt`) | 私有 api / ui 与公开容器都是 `f4539e4`, 重启 0; 私有数据根 0 行变化; 公开线上 chroma inode 不变, 只有 `chroma.sqlite3` 修改时间变了 (同先例); quota 的 WAL 在旧容器停时合并回主文件 |
| 隔离 (`isolation_probe.py` 隔离侧 `iso_after.json` + 对照侧 `iso_control.json` → judge) | **PASS** (退出码 0); 规则表 1 张 5 条 drop |
| 线上文件 = 提交 (`hash_check.sh` → `hash_check_out.txt`) | 公开站与私有站 各 **27 / 27 个文件 sha256 与 `f4539e4` 的 `webchat/` 相同** |
| 公开站经 Cloudflare | `GET /` 200, HSTS `max-age=31536000`, `/openapi.json` 404 |
| 浏览器 (`ui_check.py`, 新浏览器上下文无缓存) | 两站 16 次组合站名、来源按钮、语言、主题都对, 控制台错误 0 (11 记录的 Cloudflare 注入脚本报错这次没有出现); **公开站中、英各真问一题** (Haiku 5.5, 用掉公开站 2 题免费额度): 都是 15 张来源卡片、按钮「知识库文件 ↗」/「KB file ↗」、模型标签带「⚠未验证」, **答案正文四类残留都是 0** (`live/pub_*_answer.txt`、`live/ui_check_pub.json`); 截图 `live/` (只放公开站) |

## 小结 (规则 C)
- **保留下来的做法**: 头提交固定是带 `[skip ci]` 的文档提交, 推后查运行列表; 只构建 → 测试端口 → 临时实例浏览器检查 → 正式部署, 每关一次派发; 线上生效用逐文件 sha256 对提交判定。
- **必须补上的缺口**: ① 出处剥离在前端, 测试端口的服务端答题对它没有区分度, 残留只能在浏览器里查, 这次把检查写进了 `ui_check.py`; ② 「链接文字 == 按钮文案」的判定写得太严 (链接文字后面还接文件路径), 第一次跑判成 False, 看截图后改成前缀比对; ③ 轮询脚本用 ssh 后台跑, 提前结束, 下次改成在虚拟机里 `nohup`。
- **关键决策复盘**: (1) 两条分支都长在同一个基点上, 一条快进、另一条 rebase 后快进, 不产生合并提交; (2) 线上截图只提交公开站的, 私有站的截图和地址不进仓库; (3) `docs/project_details{,_CN}.md` 的跳过原因不在任务范围, 只在汇报里提出。

## 回滚办法
- 两站一起回到 `bec18c1`: 手动运行 `sdtm-rag`, `tag=bec18c11ab71369e0fe4ca819b97bc99f0966a73`, deploy=true (变量开着 → 私有站后接公开站「运行中」部署, 中断约 10 秒)。KB 指纹相同, 不换数据。
- 只退私有站: 先关变量 (要主人或协调方定), 再同上派发。只退公开站: 立即下线 `docker stop sdtm-rag-public-api`。

## 仍未验证
1. 手机只用桌面 Chrome 的手机模拟 (390×844) 看了, 没有真机 / Safari / Firefox。
2. 本文件没有独立审查 (规则 D 的缺口); 快照、日志、轮询样本、哈希比对都能机械复核。

## 结束状态
私有站与公开站都是镜像 `f4539e4518eb04570c6d836d41736e71faa4c153`; 连接器运行中; 变量 `true` (没动)。临时容器、副本、ssh 转发残留 0。私有站用户强刷一次 (`Cmd+Shift+R`)。

## 复跑命令
```sh
R=<本仓根>; cd $R; E=.work/12_content_polish/evidence/deploy; TAG=f4539e4518eb04570c6d836d41736e71faa4c153
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py e63f09b..$TAG
{ echo NEW_TAG=$TAG; cat $E/testport.sh; } | VMS
{ echo NEW_TAG=$TAG; echo ACTION=up; cat $E/ui_instances.sh; } | VMS; ssh -f -N -L 18101:192.168.64.2:18101 -L 18102:192.168.64.2:18102 <mini 主机>
<带 playwright 的 python> $E/ui_check.py <输出目录> prv=http://localhost:18101/ pub=http://localhost:18102/ --ask prv
{ echo NEW_TAG=$TAG; echo ACTION=down; cat $E/ui_instances.sh; } | VMS
{ echo SECS=420; cat $E/poll.sh; } | VMS > $E/poll_deploy.log &          # 派发正式部署前起
VMS < .work/10_split_and_public/evidence/checkpoints/p3_stageC_snapshot.sh
ssh -f -N -L 18200:127.0.0.1:8000 <mini 主机>                            # 私有站经 mini 本机
sh $E/hash_check.sh $TAG https://sdtm.bojiang.org http://localhost:18200
<带 playwright 的 python> $E/ui_check.py <输出目录> pub=https://sdtm.bojiang.org/ prv=http://localhost:18200/ --ask pub   # 花公开站 2 题额度
# 隔离: 见 docs/plans/P3_4_tunnel_drill.md 第 3 步的 LAN / NET 与 probe 命令, 再 isolation_probe.py judge --isolated-net 10.201.8.0/24
# 派发 (各一次): POST <Gitea API>/repos/bojiang/sdtm-rag/actions/workflows/sdtm-rag.yml/dispatches, 正文见第 2 / 4 步
```

## 独立审查后更正 (2026-12-18)

审查报告原文: `REVIEW_run289.md` (审查方 `oh-my-claudecode:verifier`, 结论「PASS 有条件」, 未发现需要回滚的问题)。上文原样保留 (规则 B), 以下更正以本节为准:

- **第 4 步「轮询只记到 10:38:45」不对** (审查发现 1): `poll_deploy.log` 首行 10:36:48、末行 10:43:47, 共 391 行, 约 410 秒, 即按预定跑完; 小结缺口 ③「ssh 后台跑会提前结束」没有证据, 撤回。
  日志里另有一处此前没写: 10:40:22.536 公开侧一次 `pubhealth=000000` (curl `--max-time 1` 超时, 前后均为 200), 原因未查 (可能碰上每分钟一次的隔离巡检); 记为部署后孤立的单次失败样本。
  复核: `head -1 poll_deploy.log; tail -1 poll_deploy.log; wc -l poll_deploy.log; grep -n 'pubhealth=000' poll_deploy.log`
- **测试端口「逐题 0 差」只对 recall 成立** (审查发现 3): `testport_out.txt` 里 `top5_sources_diff_count` CDISC 为 1 题、study 为 3 题, 记录与提交说明都没写。本次改动不碰检索, 多半是同分排序噪声, 但没有证据, 记为未解释。复核: `grep -n top5 testport_out.txt`
- **隔离判定的输入文件与 run 285 逐字节相同** (审查发现 2): `cmp ../../../11_showcase_redesign/evidence/deploy/iso_after.json iso_after.json` 相同, 文件里没有时间与镜像标识, 无法证明是 run 289 之后取的; judge 输出与 `nft list table` 没有归档。结论降为「判定逻辑可复核, 取样时间未证实」。
- `hash_check.sh` 在 n=0 或有不同时退出码 1, 并打印对照提交号 (审查发现 6)。
- 下次上线时补存 (审查建议 2、4、5): judge 输出 + `nft list table` + 探测时间; run 的 job 日志或 API 回包 (去敏); 私有站浏览器检查的 JSON 摘要 (不含地址、不含截图)。镜像 `sha256:fc28e46eb687…` 是本地镜像 ID, 不是 registry digest (审查发现 7)。
