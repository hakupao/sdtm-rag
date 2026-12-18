# 文案长尾第三轮上线: 快进 → 推送 → 只构建 → 测试端口 → 正式部署 (2026-12-18)

时间戳是 UTC。做法照 `../deploy/DEPLOY.md` (run 288 / 289)。脚本从 `../deploy/` 复制, 只有 `testport.sh` 把「线上镜像」改为 `f4539e4`。

## 授权
- 主人原话 (经协调方转达, 执行会话没有直接听到):「先把剩下的英文出错提示也改成三语，再上线」。范围: 本批文案改动 (第一到三轮) push 到 origin/main 并部署两个站。

## 第 1 步: 快进与推送
- `git fetch` 后 origin/main = 本地 main = `e62353e`, 主工作区干净; 分支 `hakupao/webchat-copy-cleanup` 8 个提交直接长在 `e62353e` 上 → 主工作区 `git merge --ff-only`, main = **`b31d27a`** (头提交 `[skip ci]`; 服务端 / 前端改动在 `069a432` `0b14dbc` `9f3aafe` `645578b`)。
- 推送前: `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD` 拦截项 0; `scripts/oidscan_evidence.py` 全仓 CLEAN (1541 个文件); `git diff origin/main` 中内部域名 0 处 (评审证据里一处提到它的句子已改成 `<内部域名>`)。
- 本机验收 (最终树): node **166/166**; CI 同等 pytest (含 Playwright) **3870 passed / 60 skipped / 3 deselected**, 浏览器测试被跳过 0; 屏蔽 Playwright **3750 / 63** (`../copy_longtail/pytest_r3b*.txt`)。
- **03:14:47Z** `git push origin main` (非强推): Gitea 与 GitHub 都是 `e62353e..b31d27a` (`git ls-remote` 两边都是 `b31d27a`)。推后 60 秒没有被触发的运行 (最新仍 289)。
- 快照 `snap_0_before_push.txt`: 两站与 UI 都是 `f4539e4`, 连接器 running。

## 第 2 步: 只构建 run 311 —— success (第一次带 Playwright 的 CI)
- **03:15:59Z** 派发 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → 204。run **311**: job 637 `deploy` success (03:16:04Z → 03:23:12Z, 约 7 分 8 秒), job 638 `deploy_public` skipped。
- **Playwright 浏览器安装 32 秒** (日志第 801 行 `playwright 浏览器安装耗时: 32 秒`), 不到 2 分钟, 暂不加缓存。CI 测试 **3870 passed / 60 skipped / 3 deselected** (第 934 行), 浏览器测试被跳过 0 (跳过闸没有触发)。整个 job 比 run 288 (约 4 分 53 秒) 多约 2 分 15 秒: 浏览器安装 32 秒 + 浏览器测试。
- 镜像 `192.168.100.58/bojiang/sdtm-rag:b31d27af7599e5986e2b70c83058fd0c5a1f0fdd`, digest `sha256:7cdaeb0ea715…` (第 1270 行)。原始日志 `ci_run311_job637.log`: 密钥形状 0、带用户名的路径 0、内部域名 0。
- 前后快照只差 sdtm-rag 镜像数 2 → 3 (`snap_1_before_deploy.txt`)。

## 第 3 步: 测试端口 (`testport.sh` → `testport_out.txt`) —— PASS
新 `b31d27a` 对线上 `f4539e4`, 各用线上 chroma 副本。03:23:50Z → 03:25:18Z。
| 判据 | 结果 |
|---|---|
| 启动 / freshness / 集合 | 新 7 秒、旧 10 秒 health 200; OK `477bac3ce565…`; 4333 / 959 / 125 (新旧相同); `/api/info` 19 键相同 |
| CDISC 140 题 | avg 0.9917, 满分 138 (q126、q38 非满分, 新旧相同); **逐题 recall 0 差**; top5 来源列表不同 1 题 |
| study 51 条 | avg 0.875, 满分 45; **逐题 recall 0 差**; top5 来源列表不同 4 题 |
| 13 个响应头探测 | **逐项相同** (含 422、404、伪装隧道请求); HSTS 0 / 0、Set-Cookie 0 / 0 |
| `/api/ask` 真答题 | 200 (`claude-sonnet-5-5`), 响应键集与旧相同 |
| 界面 | 控件 id、按钮、静态文件清单与旧相同, 只有 `index.html` 内容变了 |
| 线上 | 前后镜像、启动时间不变, health 200; 残留 0 |

top5 差异: 本轮检索代码没改 (router 只改了出错分支), recall 逐题相同; run 289 同一指标是 1 / 3, run 285 是 0 / 1, 属同分排序或并发噪声的推测, 没有逐题核查 (与 run 289 审查发现 3 同口径, 如实披露)。

### 浏览器 (`ui_instances.sh` 起两个临时实例, `ui_check.py` → `ui_check_testport.{json,out}`)
- 私有档 / 公开档各 中 / 英 / 日 × 浅 / 深 (桌面) + 2 个手机组合 = 16 次: **站名 16/16、来源按钮 16/16 对**, 控制台错误 0、失败请求 0。
- 私有档中文、英文各真问一题 (Opus 5): 都是 15 张来源卡片, 链接文字「知识库文件 ↗ …」/「KB file ↗ …」, **答案正文四类出处残留都是 0**; 英文界面的判定标签现在是「Routed to: Standards」(run 289 记录的私有档英文界面中文标签已由第一轮 `069a432` 修掉)。
- 第三轮改的是出错提示, 线上无法安全地制造 502; 三语出错提示由本机浏览器截图 (`../copy_longtail/errors/`, 桩里用新后端真实形态) 与测试覆盖。
- 临时实例与转发拆除, 残留 0。

## 第 4 步: 正式部署 run 312 —— 两个 job 都 success
- 派发前: 快照只差新镜像; 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true`; 虚拟机里用 `nohup` 起每秒一次的只读轮询 (540 秒, `poll.sh` → `poll_deploy.log`; run 289 的「ssh 会话提前结束」这次没有发生)。
- **03:45:03Z** 派发 `{"ref":"main","inputs":{"tag":"b31d27af7599e5986e2b70c83058fd0c5a1f0fdd","deploy":"true","force_data_mismatch":"false"}}` → 204。**只派发了这一次。**
- run **312**: `deploy` (job 639, 03:45:05Z → 03:45:40Z): KB 对齐 `same` (`477bac3ce565` 对 `477bac3ce565`), `sdtm-rag-api` Healthy, 健康检查 200。`deploy_public` (job 640, 03:45:43Z → 03:46:45Z): 隔离核对 PASS → 临时容器验收通过 → key 探测通过 → 「公开实例已换成镜像 …b31d27a… 并通过复验；数据未变（KB 指纹一致）」。两份日志 (`ci_run312_job639.log` / `ci_run312_job640.log`) 密钥形状 0、用户名路径 0、内部域名 0。
- 中断 (轮询样本, 间隔约 1.05 秒, `poll_deploy.log`):
  - **私有站**: 最后一个 200 在 03:45:24.347, 第一个非 200 在 03:45:25.394, 恢复 200 在 03:45:35.895 → **约 10.5–11.5 秒** (run 289 约 7–8 秒)。
  - **公开站** (经网桥直连): 03:46:33.547 → 03:46:41.900 → **约 7.3–8.4 秒**; 公开容器镜像在 03:46:37.706 的样本里变成 `b31d27a`。
  - 连接器全程 `running r0`, 启动时间不变 (2026-12-14T00:47:29Z)。

## 第 5 步: 部署后核对
| 项 | 结果 |
|---|---|
| 快照对比 (`snap_2_after_deploy.txt`) | 私有 api / ui 与公开容器都是 `b31d27a`, 重启 0; 私有数据根 0 行变化; 公开线上 chroma inode 不变、stamp `477bac3ce565…` / 4333, 只有 `chroma.sqlite3` 修改时间与内容摘要变了 (大小不变; run 289 同样如此); quota 的 WAL 在旧容器停时合并回主文件 |
| 隔离 (`isolation_probe.py` 隔离侧 `iso_after.json` + 对照侧 `iso_control.json` → `iso_judge.txt`) | **PASS** (退出码 0, 12 行 PASS); 规则表 1 张 5 条 drop |
| 线上文件 = 提交 (`hash_check.sh` → `hash_check_out.txt`) | 公开站与私有站 各 **27 / 27 个文件 sha256 与 `b31d27a` 的 `webchat/` 相同**, 首页 200 |
| 公开站经 Cloudflare | HSTS `max-age=31536000`, `/openapi.json` 404 |
| 浏览器 (新浏览器上下文无缓存) | 两站 16 次组合 (各 中 / 英 / 日 × 浅 / 深 + 手机) 站名、来源按钮、语言、主题都对, 控制台错误 0、失败请求 0 (`live/ui_check_live.{json,out}`); **公开站中、英各真问一题** (Haiku 5.5, 用掉公开站 2 题免费额度): 都是 15 张来源卡片、按钮「知识库文件 ↗」/「KB file ↗」、模型标签「⚠未验证」/「⚠ unverified」, **答案正文四类出处残留都是 0** (`live/pub_*_answer.txt`); 截图 `live/` (只放公开站) |

## 推送前扫描 (本记录的提交)
- `p3_ui_byok_merge_prepush_scan.py origin/main..HEAD`: 第一次 16 项 = 浏览器检查 JSON 里公开站作者卡片的署名 12 处 (公开站页面上本来就有; 已在本目录两个 JSON 里换成 `<作者署名>`) + CI 原始日志里 4 处「白名单外邮箱」。后者是 checkout 步骤配置的 git 地址改写前缀 (`url.<镜像仓库>.insteadOf <组织>@github.com:`), 不是邮箱, 原始日志保持原样不改。`oidscan_evidence.py` 全仓 CLEAN。

## 小结 (规则 C)
- **保留下来的做法**: 头提交固定 `[skip ci]` + 推后查运行列表; 只构建 → 测试端口 → 临时实例浏览器检查 → 正式部署, 每关一次派发; 轮询改在虚拟机里 `nohup` 跑, 这次完整覆盖了 540 秒窗口。
- **必须补上的缺口**: ① 浏览器检查 JSON 会带上公开站作者卡片的署名, 推送前扫描会拦; 以后 `ui_check.py` 落盘前就把署名换掉。② 私有档 Opus 真问一题约 8 分钟, 超过工具 600 秒前台上限, 浏览器检查要直接放后台跑。③ 三语出错提示无法在线上安全触发, 只能靠本机桩截图与测试。
- **关键决策复盘**: (1) 分支直接快进 main, 不产生合并提交; (2) CI 原始日志原样归档, 不为了让扫描归零去改日志; (3) 回滚镜像写 `f4539e4` (上一版, KB 指纹相同), 不再写更早的 `66cb55d`。

## 回滚办法
- 两站一起回到 `f4539e4`: 手动运行 `sdtm-rag`, `tag=f4539e4518eb04570c6d836d41736e71faa4c153`, deploy=true (变量开着 → 私有站后接公开站「运行中」部署, 中断约 10 秒)。KB 指纹相同, 不换数据。
- 只退私有站: 先关变量 (要主人或协调方定), 再同上派发。只退公开站: 立即下线 `docker stop sdtm-rag-public-api`。

## 仍未验证
1. 三语出错提示没有在线上真实触发过 (需要让检索或模型故障); 只有本机浏览器截图 + 测试。
2. 手机只用桌面 Chrome 的手机模拟看了。
3. 本文件没有独立审查 (规则 D 的缺口); 快照、日志、轮询样本、哈希比对都能机械复核。

## 结束状态
私有站与公开站都是镜像 `b31d27af7599e5986e2b70c83058fd0c5a1f0fdd`; 连接器运行中; 变量 `true` (没动)。临时容器、副本、ssh 转发残留 0。私有站用户强刷一次 (`Cmd+Shift+R`)。

## 复跑命令
```sh
cd <本仓根>; E=.work/12_content_polish/evidence/deploy_r3; TAG=b31d27af7599e5986e2b70c83058fd0c5a1f0fdd
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py e62353e..$TAG
VMS < .work/10_split_and_public/evidence/checkpoints/p3_stageC_snapshot.sh > $E/snap_N.txt
{ echo NEW_TAG=$TAG; cat $E/testport.sh; } | VMS
{ echo NEW_TAG=$TAG; echo ACTION=up; cat $E/ui_instances.sh; } | VMS; ssh -f -N -L 18101:192.168.64.2:18101 -L 18102:192.168.64.2:18102 <mini 主机>
.venv/bin/python $E/ui_check.py <输出目录> prv=http://localhost:18101/ pub=http://localhost:18102/ --ask prv
{ echo NEW_TAG=$TAG; echo ACTION=down; cat $E/ui_instances.sh; } | VMS
# 隔离: LAN / NET 见 docs/plans/P3_4_tunnel_drill.md 第 3 步
VM "sudo docker run --rm -i --network sdtm-rag-public --entrypoint python 192.168.100.58/bojiang/sdtm-rag:$TAG - probe $LAN $NET" < deploy/public-net/isolation_probe.py > $E/iso_after.json
VM "python3 - probe $LAN" < deploy/public-net/isolation_probe.py > $E/iso_control.json
python3 deploy/public-net/isolation_probe.py judge --isolated $E/iso_after.json --control $E/iso_control.json --isolated-net 10.201.8.0/24
sh $E/hash_check.sh $TAG https://sdtm.bojiang.org <私有站根 URL>
.venv/bin/python $E/ui_check.py <输出目录> pub=https://sdtm.bojiang.org/ prv=<私有站根 URL>/ --ask pub   # 花公开站 2 题额度
# 派发 (各一次): POST <Gitea API>/repos/bojiang/sdtm-rag/actions/workflows/sdtm-rag.yml/dispatches, 正文见第 2 / 4 步
```
