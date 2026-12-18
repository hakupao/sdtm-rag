<!-- 规则 D 独立审查原文 (审查方 subagent_type = oh-my-claudecode:verifier, 2026-12-18; 存档时唯一改动: 内部域名以 `<内部域名>` 代替; 撰写本次部署记录的是另一 agent / 另一 session)。
     以下为审查方报告原样存档, 未改动; 撰写方的处理意见见文末「撰写方处理」一节。 -->

# 独立审查报告: 部署记录 e62353e (run 288 / 289, 镜像 f4539e4)

审查日期 2026-12-18。审查方不是撰写者 (规则 D)。

## 结论: PASS 有条件

- **核心声称都成立**: 流程顺序、镜像 SHA、线上公开站 27 个静态文件与提交 f4539e4 逐个相同、隔离判定、响应头逐项相同、检索 recall 0 差、PROGRESS 改动与记录一致。我复跑的项目都一致。
- **有三处不严谨**: 记录里有 1 处与原始日志矛盾 (轮询窗口)、1 处证据可能过期 (隔离 JSON)、1 处检索数字未披露 (top5 差异)。
- **CI 原始日志没有存档**: run 288 / 289 的 CI 结论 (测试数、run 号、job 时间) 只有间接佐证。
- **红线**: 未发现真实研究 OID、label、真名、密钥或 `<内部域名>`。`oidscan_evidence.py` 没能跑成, 见「未能核实」。
- **未发现阻断上线的错误**。建议补记录 (见「发现的问题」), 不需要回滚。

## 逐条核对表

| # | 结论 (记录原文要点) | 证据位置 | 核对方法 (可复跑) | 判定 |
|---|---|---|---|---|
| 1 | 公开站线上 27/27 个文件与 f4539e4 的 `webchat/` sha256 相同 | `hash_check_out.txt` | 在仓库根目录运行 `sh .work/12_content_polish/evidence/deploy/hash_check.sh f4539e4518eb04570c6d836d41736e71faa4c153 https://sdtm.bojiang.org`。我今天复跑得到「文件 27, 相同 27, 不同 0」。`git ls-tree -r --name-only f4539e4 webchat \| grep -v '^webchat/tests/' \| wc -l` 也是 27。`git diff f4539e4 e62353e -- webchat server` 为空, 说明之后没有改过。线上也没有更晚的部署记录 | CONFIRMED (公开站) |
| 2 | 私有站同样 27/27 | `hash_check_out.txt` 第 2 行 | 私有站经 ssh 转发到 mini, 我无法访问。输出里的站名是手写占位文字「&lt;私有站 (经 ssh 转发…)&gt;」, 不是脚本原始输出 | UNSUPPORTED (无法独立复核) |
| 3 | 公开站 `GET /` 200、HSTS `max-age=31536000`、`/openapi.json` 404 | DEPLOY 第 5 步表格。归档里只有首页 200, 没有 HSTS 和 openapi 的原始输出 | 我今天对线上做 GET: HSTS 值为 `max-age=31536000`, `/openapi.json` 和 `/docs` 均 404。`curl -s -o /dev/null -w '%{http_code}' https://sdtm.bojiang.org/openapi.json` | CONFIRMED (今天线上成立, 但归档缺原始输出) |
| 4 | 隔离 PASS, 退出码 0, 规则表 1 张 5 条 drop | `iso_after.json`、`iso_control.json` | `python3 deploy/public-net/isolation_probe.py judge --isolated iso_after.json --control iso_control.json --isolated-net 10.201.8.0/24`。我复跑 11 项全 PASS, 退出码 0 (隔离侧 7 个内网目标 timeout, 对照侧 open, 3 个外网 open)。判定输出和 `nft list table` 都没有归档。两个 JSON 与 run 285 的同名文件逐字节相同 (`cmp .work/11_showcase_redesign/evidence/deploy/iso_after.json .work/12_content_polish/evidence/deploy/iso_after.json`), 且没有时间戳或镜像标识 | PARTIAL: 判定逻辑 CONFIRMED, 「部署后取得」UNSUPPORTED |
| 5 | 测试端口: CDISC 140 题 avg 0.9917、满分 138、逐题 recall 0 差; study 51 条 avg 0.875、满分 45、recall 0 差 | `testport_out.txt` 第 12–13 行 | 读 `testport.sh` 的比较代码: 按题号取 `source_recall`, 用 `set(n)==set(o)` 加逐题 `!=` 求差, 并有 `len>=40` 的下限断言防止空比较, 所以「0 差」是真比较。限定条件: 比的只有 recall, 不含 top5。输出里 `top5_sources_diff_count` CDISC 为 1、study 为 3 | CONFIRMED (限于 recall); top5 差异见发现 3 |
| 6 | 13 个响应头探测逐项相同, `/api/info` 19 键相同, 真答题 200 | `testport_out.txt` 第 17–36 行 | 代码比较 status、头名集合、除 date / content-length / etag / last-modified / set-cookie 外的头值、cookie 属性。有 `len==13` 与 `names>=3` 的下限断言。输出逐行 13 个「相同」 | CONFIRMED |
| 7 | 界面: 控件 id、按钮、静态文件清单与旧相同, 只有 `index.html` 变了 | `testport_out.txt` U 行 | 代码比的是 id、按钮、文件名集合和 `index_sha`, 不比各静态文件的内容。「只有 index.html 变了」只对 index 有哈希依据; 其他文件的内容靠 hash_check 对提交 | CONFIRMED (措辞宽于证据) |
| 8 | 流程顺序与时间戳: 推送 10:10:57 → 构建 288 10:12:35–10:17:28 → 派发 10:36:56 → 部署 289 | `snap_*.txt`、`poll_deploy.log` | `diff snap_0 snap_1`: 只差镜像数 3→4 和时间 (10:10:54Z、10:36:39Z, 分别在推送前和派发前)。`diff snap_1 snap_2`: 私有 api / ui、公开容器镜像都变成 `f4539e4…`, 重启 0, 镜像 ID `sha256:fc28e46eb6…` 与 `testport_out.txt` 一致。私有 api 启动 10:37:19、ui 10:37:29, 落在 job 605 (10:36:58–10:37:30) 内。公开容器启动 10:38:26, 落在 job 606 (10:37:32–10:38:34) 内。snap_2 取于 10:39:31, 提交 19:54 JST (= 10:54Z) 晚于全部操作 | CONFIRMED (间接) |
| 9 | run 288 / 289 的 job 编号与时间、CI 3723 通过 / 63 跳过、「KB 对齐 same」、变量 `true`、`git ls-remote` 双端 f4539e4、两份日志密钥形状 0 | DEPLOY 第 1、2、4 步。归档目录没有任何 CI 日志或 API 回包 | 间接佐证: `git show f4539e4:README.md` 写 3,723 通过 / 63 跳过; 本地 3783+3=3786=3723+63; 上一行的时间落点吻合。Gitea 不可达, 无法直接核实 | UNSUPPORTED (无原始证据, 间接一致) |
| 10 | 中断时长: 私有约 7–8 秒, 公开约 5–6 秒 | `poll_deploy.log` | 私有: 最后一个 200 在 10:37:17.196, 7 个 `prv=000` 样本 (10:37:18.252–10:37:24.517), 恢复 200 在 10:37:25.613, 约 8.4 秒。公开: 最后一个 200 在 10:38:25.296, 恢复 200 在 10:38:31.605, 约 6.3 秒。连接器 `r0`、启动时间 `2026-12-04T12:10:04` 全程不变。公开侧轮询是经网桥直连, 不是经 Cloudflare, 记录已写明 | CONFIRMED |
| 11 | 「轮询只记到 10:38:45 (预定 420 秒, ssh 会话提前结束)」 | `poll_deploy.log` | `head -1` 为 10:36:48, `tail -1` 为 10:43:47, 共 391 行、约 410 秒, 即完整跑完 | CONTRADICTED |
| 12 | 公开站中、英各真问一题 (Haiku 5.5), 各 15 张来源卡片, 按钮「知识库文件 ↗」/「KB file ↗」, 带「⚠未验证」, 四类出处残留为 0 | `live/ui_check_pub.json`、`live/pub_*_answer.txt`、截图 | 读 JSON: 两题都是 cards=15、`src_label_ok` true、chips 含「⚠未验证」/「⚠ unverified」, `residue` 四类全为空数组。我读了两份答案全文, 没有 Sources 空行、「（来源：…md）」、「· ·」或 `.md` 文件名。我看了 `pub_zh_light_desktop_03_answer.png`, 顶栏「SDTM Pedia 问答」、「今日免费 9/10 题」、来源按钮「知识库文件 ↗」都对得上。`ui_check.py` 的四条正则与声明一致。额度 10→9 与第一次提问吻合 | CONFIRMED |
| 13 | 公开站 8 个组合 (站名与来源按钮 16/16 对, 控制台错误 0) | `live/ui_check_pub.json` | JSON 共 8 个组合, 8/8 的 `name_ok` 和 `src_ok` 为 true, errors 空、bad_status 空。「16 次」是两个站各 8 次合计 | CONFIRMED (公开站); 私有站见下行 |
| 14 | 测试端口临时实例与部署后私有站的浏览器检查 (含私有档中英真问各一题、15 张卡片、残留 0) | 无对应文件 | 归档里只有公开站的 `ui_check_pub.json`, 私有站和临时实例的 `ui_check.json` 没有存档 | UNSUPPORTED |
| 15 | 推送前扫描: 6 个提交、54 个文本文件、27 张 PNG、拦截项 0 | 无归档 | 我跑 `python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py e63f09b..f4539e4`: 6 个提交, PNG 块 `IHDR` 27, 拦截项合计 0 | CONFIRMED (我独立复跑) |
| 16 | 流程符合 `deploy/README.md` | DEPLOY 第 1–4 步、回滚章节 | 顺序为只构建 (`deploy=false`) → 测试端口 → 正式部署。头提交 f4539e4 带 `[skip ci]`; 工作流第 271 行的公开部署条件与 README 第 167 行一致。各派发只做一次, 变量 `true` 已写明, 并说明是经协调方转达的授权。回滚写了两站一起回 `bec18c1` (README 第 104 行的镜像下限不挡它, 因为它在公开站已跑过)、只退私有站、只退公开站三种。注意: 提交 e62353e 自身带 `[skip ci]`; 前 4 个提交不带, 但推送看头提交 | CONFIRMED (部分步骤只有间接证据, 见行 9) |
| 17 | PROGRESS 改动与记录一致 | `git show e62353e -- docs/PROGRESS.md` | 改动只有 2 处镜像 `bec18c1`→`f4539e4` (公开容器、私有站) 和「当前活动」新文字。新文字里的 run 289、run 285、`bec18c1`、27 个文件、中英真问各一题、控制台错误 0 都与 DEPLOY 一致 | CONFIRMED |
| 18 | 无真实研究 OID / label / 真名 / 密钥 / `<内部域名>` | 整个 `evidence/deploy/` 与 PROGRESS | `grep -rIniE '<内部域名>\|sk-ant\|sk-[A-Za-z0-9]{20}\|/Users/[a-z]+' .work/12_content_polish/evidence/deploy` 与 `grep -rIl -i itms …` 均无命中。公开答案里的 C 编码是 CDISC 公开术语。`study48` 只出现题号 (如 `st01_v2_q03`), 不含 OID。`oidscan_evidence.py` 未能运行 | CONFIRMED (grep 层面); 正式扫描未做 |

## 发现的问题

### 中

1. **轮询窗口说法与日志矛盾 (行 11)**。DEPLOY 第 4 步写「轮询只记到 10:38:45」, 小结缺口 ③ 又据此得出「ssh 后台跑会提前结束」的教训。实际日志到 10:43:47, 完整覆盖约 420 秒。这条教训没有证据支持, 应更正。
   - 另有一处没披露: 10:40:20.461 到 10:40:22.536 之间有 2 秒间隔, 10:40:22.536 那一行 `pubhealth=000000` (curl `--max-time 1` 超时)。这是部署后一次孤立的公开侧失败样本, 记录里没有提, 也没有查原因 (是否碰上了每分钟一次的隔离巡检)。
   - 补充: `poll.sh` 在 curl 失败时会输出 `000000` (`-w` 加 `|| echo 000` 拼接的缺陷), 不影响判读。

2. **隔离证据可能过期 (行 4)**。`iso_after.json` 和 `iso_control.json` 与 run 285 的同名文件逐字节相同, 文件里没有时间戳、镜像或容器标识。动态源地址 `10.201.8.129` 重复分配并非不可能, 但无法证明这两个文件是部署 289 之后取的。判定输出 (`judge`) 和 `nft list table` 的「1 张表 5 条 drop」也没有归档。我复跑 judge 为 PASS, 这只证明这两个文件本身通过, 不证明它们对应 run 289。
   - 建议: 补存 judge 输出、`nft list table` 输出和探测时间。

3. **top5 差异在记录里消失 (行 5)**。`testport_out.txt` 有 `top5_sources_diff_count` CDISC 1、study 3。run 285 同一指标是 0 和 1, 且当时 DEPLOY 如实写了「top5 不同 0 题 / 1 题」。这次记录和提交信息只写「逐题 0 差」, 没提 top5 差异, 也没解释。本次改动是前端加登录页文字, 理论上不改检索, 所以这些差异多半是并发或同分排序噪声, 但这是推测, 没有证据。结论「逐题 0 差」只对 recall 成立, 提交信息里的措辞比证据宽。

4. **CI 与 Gitea 原始证据缺失 (行 9)**。run 288 / 289 的 job 日志、变量读回、`ls-remote` 输出、「推后 25 / 50 / 80 秒无触发」的检查、「日志密钥形状 0」的扫描结果都没有存档。DEPLOY 自己在「仍未验证」里承认缺独立审查, 但没有说明这些原始日志缺失。

5. **私有站与临时实例的浏览器检查没存档 (行 14)**。「16 次站名 / 来源按钮对」、「私有档真问 15 张卡片」只能看公开站 8 个组合。私有站的 `ui_check.json` 没提交。DEPLOY 写「截图只放公开站」是有意为之, 但可以把无地址、无截图的 JSON 摘要存下来。

### 低

6. **`hash_check.sh` 在仓库根目录之外运行会静默「0 文件」**。我在 `evidence/deploy/` 里直接跑时输出「文件 0, 相同 0, 不同 0 … 首页 HTTP 200」, 没有报错也没有非零退出码, 看起来像通过。脚本应在 `n=0` 时失败。另外它只比对 `webchat/` 静态文件; 本次 `server/auth.py` 的登录页文字变更由镜像标签 (snapshot) 间接确认, 不由这个脚本确认。输出行也不打印所比对的提交号, 提交号只在 DEPLOY 的复跑命令里。
7. **DEPLOY 把 `sha256:fc28e46eb687…` 称作 digest**。`testport_out.txt` 里它是本地镜像 ID, 不是 registry digest。
8. **PROGRESS 里仍写「私有站要回滚到旧镜像 (`66cb55d`)」**。这是过去内容, 不再是当前回滚目标; DEPLOY 的回滚目标是 `bec18c1`。PROGRESS 的新行没有保留 DEPLOY 里的「仍未验证」两项 (只用桌面 Chrome 模拟手机; 无独立审查)。

## 未能核实的项与原因

- **私有站的 27/27 哈希、私有站轮询**: 私有站只能经 ssh 转发到 mini 访问, 我不能 ssh。
- **Gitea run 288 / 289、job 编号与时间、CI 3723 / 63、变量值、`ls-remote`**: 我无法访问 Gitea Actions; 只能用快照时间和 README 数字间接核对。
- **虚拟机里的 `nft` 规则表、隔离探测的实际执行时间、临时容器残留**: 不能 ssh。
- **`.venv/bin/python scripts/oidscan_evidence.py`**: 在此 worktree 里运行直接中止, 提示 `data/study/st01/catalog.json` 不存在 (按规则 fail-closed, 拒绝给结论), 所以全仓 OID 审计没做。红线只做了 grep, 强度低于正式扫描。
- **私有档英文界面混入「CDISC 標準」等日文标签**: DEPLOY 声称是本次之前就存在、与本次无关, 我没有旧版本的证据可比。

## 建议补记 (不阻断)

1. 更正 DEPLOY 第 4 步的轮询窗口说法与缺口 ③; 补记 10:40:22 的单次失败样本。
2. 补存 `judge` 输出、`nft list table` 输出和探测时间, 并说明 iso JSON 与 run 285 逐字节相同的原因。
3. 在 `testport_out.txt` 旁补一句 top5 差异 (CDISC 1、study 3) 及其原因。
4. 存档 run 288 / 289 的 job 日志 (已去敏) 或至少存 API 回包。
5. `hash_check.sh` 加 `n=0` 时失败的检查。

---

## 撰写方处理 (2026-12-18, 本轮 worker; 不是原部署记录的撰写 session)

- 本轮只做本地文档修订, 不碰虚拟机 / Gitea, 所以需要 ssh 或 Gitea 的补证 (建议 2、4, 以及发现 2、4、5) 无法在本轮补, 列入「需要主人拍板」: 下一次上线时按建议存 judge / nft / CI 回包。
- 发现 1 (轮询窗口) 与发现 3 (top5 差异未披露) 属记录与原始日志不符, 在 `DEPLOY.md` 末尾追加「独立审查后更正」一节 (原文不删, 规则 B)。
- 发现 6 (`hash_check.sh` 0 文件不报错): 脚本加 `n=0` 时退出码 1。
- 发现 8 (PROGRESS 回滚目标旧): 本轮不改 PROGRESS 的部署现状 (未上线); 列入汇报。
- 红线: 本 worktree 没有 `data/study/`, `oidscan_evidence.py` 与 pre-commit 闸都 fail-closed, 见汇报。
