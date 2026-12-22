# 全站封顶与紧急开关：演练方案（待主人过目，未执行）

- 版本：**v3.1**（2026-12-22）。审查经过（规则 D，审查者与作者、彼此之间都是不同的 subagent_type）：v1 → `critic` 审（`.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill_plan_review_critic_v1.md`，有条件通过）→ v2 → `code-reviewer` 复审（`.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill_plan_review_code-reviewer_v2.md`，有条件通过，4 处必须改）→ **v3**，改动处交回同一位复审者确认，结论是**通过**（追加在同一份复审意见末尾）→ **v3.1** = v3 加上复审者给的 3 条不阻塞的建议（N1–N3）、一处措辞，以及作者针对 `.keep` 自加的三处；改动处已交回同一位复审者确认，结论是**通过**。每一轮改了什么见文末三张「处理」表。复审者确认 v3.1 时另给了三处可直接替换的文字（回滚表里保险取消不掉那一格、这一段版本说明、改名命令后的说明），已逐字采用，没有作者改写；除这三处外，本文件与它确认通过的 v3.1 相同。v2 送审时的原文留在 `.work/10_split_and_public/evidence/failures/p3_5_cap_killswitch_drill_plan_v2_attempt_1.md`。
- 只是方案，**里面的命令一条都没有跑过**（入库补记 2026-12-22：这是写方案时的状态；当天已按本方案执行，执行记录见 `.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill.md`；入库时已按公开仓库口径替换占位符，`ASK` 里那串编出来的 key 拆开写）。每条命令标了出处：`[先例]` = 照留档里跑过的写法；`[先例改写]` = 在先例上改过；`[新写]` = 这次新写。
- 依据：仓库 `main` 的代码与留档（只读），加上 2026-12-22 只读统计里已经取到的线上事实。写方案时没有进部署机。
- 主人的原话（2026-12-22，经协调方待办项转达）：「全站封顶和紧急开关要不要演练？」→「先出方案给我看」。
- 时间一律 UTC；JST = UTC+9。

## 0. 一页结论

- 建议分两段做：
  - **A 段（不对外的测试副本，访客无感、不花钱，约 30 分钟）**：证明「账到线就拒」「解除后恢复」「开关那一行写对了就生效、写错了会怎样」「开关不挡自带 key」，并截下访客会看到的两句话。
  - **B 段（线上，动手约 15 分钟）**：只演练紧急开关的真实操作——改公开站的配置文件、重启、确认访客经 Cloudflare 看到的是那句提示、再改回去。期间公开站有**两次各约 10 秒打不开**，**免费提问关闭约 5–10 分钟**。
- **封顶不在线上演练**：它是自动的，没有人工操作可练；要在线上触发只能往生产账本里写一笔假账，不值得。
- 需要主人定的有 7 件事，见第 6 节。

## 1. 这两项具体指什么

### 1.1 全站封顶

| 项 | 内容 |
|---|---|
| 作用 | 公开站用服务端 key 的花费，每个 UTC 日有硬上限；到线后当天不再接受免费提问，次日 00:00 UTC（09:00 JST）自动恢复。没有人工操作 |
| 配置项 | `SDTM_RAG_QUOTA_SITE_CAP_USD`（每日总上限）、`SDTM_RAG_QUOTA_BYOK_SIDE_BUDGET_USD`（从总上限里划给「自带 key 的提问所附带的服务端调用」的那一份）。代码 `server/quota.py` 的 `_DEFAULTS` 与 `_pool_caps` |
| 现在的取值 | 总上限 **5 美元**，其中 **2 美元**划给自带 key 的附带调用，**免费提问实际可用 3 美元**（公开容器启动日志里的生效值，2026-12-22 读到） |
| 记账方式 | 每次调用之前先按最坏情况预留（一轮答题约 0.05 美元），结束后换成实际花费（一题约 0.004 美元）。账本在公开数据根的 `quota.sqlite` |
| 触发后的响应 | HTTP **429**，`code = site_cap_reached`，带恢复时刻 |
| 访客看到的话（`webchat/js/notices.js`） | 中：「本站今日的免费总额度已用完，免费提问暂停（HH:MM 恢复）；填写自己的 API key 仍可使用。」<br>英：「The site's free budget for today is used up, so free questions are paused (back at HH:MM); your own API key still works.」<br>日：「本サイトの本日の無料予算を使い切ったため、無料の質問を停止しています（HH:MM に再開）。自分の API キーなら引き続き使えます。」<br>这句话出现在那次提问的回答位置；不给「重试」，给的是「在设置中填写自己的 API key」的入口（`webchat/app.js` 的 `fail`） |
| 相邻的几种情形 | ① 自带 key 的访客不受免费那一份影响；他们那 2 美元用完时看到的是另一句：「本站今日为自带 key 提问预留的辅助调用额度（检索等）已用完，HH:MM 恢复。」② 账还没到线、只是同时在答的题把预留占满时，是 503 `site_busy`「当前提问人数较多，请 N 秒后再试」，几秒后自己恢复。③ 一个长回答续写到一半撞线：已经生成的部分保留，标成被截断 |
| 现状 | 从未触发。保留期内单日最高估算花费 0.076 美元，是上限的 1.5% |

### 1.2 紧急开关

本方案里的「紧急开关」指 PLAN 2.7 写的那一个：**一键关掉免费提问，站点照常在线，自带 key 的访客照常使用**。

| 项 | 内容 |
|---|---|
| 配置项 | `SDTM_RAG_FREE_TIER_DISABLED`（`server/quota.py`，默认 `False`） |
| 现在的取值 | `False`（启动日志里的生效值） |
| 怎么打开 | 在公开站的配置文件 `/opt/sdtm-rag-public/.env` 里加一行 `SDTM_RAG_FREE_TIER_DISABLED=true`，然后 `docker restart sdtm-rag-public-api`（`docs/plans/P3_4_tunnel_owner_steps.md`「以后会用到的」）。**必须重启**：这个值只在进程启动时从文件读进来 |
| 触发后的响应 | HTTP **503**，`code = free_tier_disabled`，不带恢复时刻。它排在提问限额和免费题计数之前，不消耗访客的免费题（应用最外层的全局限流仍会把这次请求计进每分钟 60 次里） |
| 访客看到的话 | 中：「免费提问暂时关闭；填写自己的 API key 仍可使用。」<br>英：「Free questions are temporarily off; your own API key still works.」<br>日：「無料の質問は一時的に停止しています。自分の API キーなら使えます。」<br>同样不给「重试」，给「在设置中填写自己的 API key」的入口 |
| 现状 | 线上从未打开过。留档里只有自动化测试（`tests/test_p2_l2_integration.py::test_kill_switch_disables_free_not_byok`） |

另外两个更重的手段——停连接器（整站立即下线，`docker stop sdtm-rag-public-cloudflared`）和停公开容器——**这次不再练**：停连接器在 2026-11-29 被巡检真的停过一次并人工恢复（`p3_step6_connector.md`），之后三次关机 / 重启也都经过了停与起。

### 1.3 读代码时发现的坑（都与紧急开关有关）

1. **有三种写法不报错，但不生效**（公开站正常启动，免费提问照常放行）：
   - 键名写成小写（`sdtm_rag_free_tier_disabled=true`）：启动检查把名字转成大写再核对（`quota.validate`），取值时却只认全大写的名字（`quota.cfg`）。
   - 取值留空（`SDTM_RAG_FREE_TIER_DISABLED=`）：空值按默认值处理。
   - 键名错在前半截（例如 `SDTM_RAG_FRE_TIER_DISABLED`）：不属于启动检查认识的那几族名字，没有人拦。
2. **有两种写法会让公开站起不来**：取值不是 `true / false / 1 / 0 / yes / no / on / off` 之一（例如 `ture`）；或者键名的后半截拼错（例如 `…_DISABLD`）。启动检查直接拒绝启动；容器的重启策略是 `unless-stopped`，会反复重启，**等于整站下线**。
3. **打开之后页面上没有任何预告。** `/api/info` 不反映这两种状态，界面仍显示「免费 10/10」，访客要到提问那一下才看到提示（封顶同理）。这是现状，演练时按预期现象登记，要不要改另议。

所以「打开之后怎么确认真的生效」不能靠「容器是 healthy」，要看启动日志里 `quota_settings` 那一行的 `free_tier_disabled=True`。

## 2. 演练哪几种情形

配比的依据：这段时间能确定从其他网络来的提问只有 2 次，单日花费不到上限的 2%。所以不做压力、不做并发，只回答一个问题：**真到那一步时它管不管用，以及管用的时候人会不会操作错。**

| # | 情形 | 目的 | 在哪做 |
|---|---|---|---|
| A1 | 账本到线 → 免费提问被拒 | 线上同一个镜像里，免费那一份记满 3 美元时，下一个免费提问得到 429 `site_cap_reached`；页面显示 1.1 的那句话 | 测试副本 |
| A2 | 账本回到线下 / 换成昨天的账 → 不再因封顶被拒 | 封顶是按当天的账判的，次日自动恢复 | 测试副本 |
| A3 | 开关那一行经配置文件生效；开关不挡自带 key | 与线上将要写入的**同样的字节**，经同一个读取路径：503 `free_tier_disabled`，启动日志里 `free_tier_disabled=True`；带（编出来的）自带 key 的请求过得了开关 | 测试副本 |
| A3d | 「中途断了自动恢复」的保险先在副本上试一次 | B 段要靠它兜底，而它是线上那条路上唯一没有先例的命令 | 测试副本 |
| A4 | 两个写错的例子 | 小写键名：能启动、不生效；取值 `ture`：拒绝启动。把 1.3 的坑变成看得见的结果，写进操作说明 | 测试副本 |
| B1 | 线上打开开关 | 真实操作走一遍：改文件、重启、确认生效；量出「从动手到生效」要多久；**确认 503 的提示经 Cloudflare 原样到达浏览器** | 线上 |
| B2 | 线上关回去 | 文件恢复成演练前的字节，免费提问恢复；真问一题确认（第 6 节 D2） | 线上 |

**不演练、只靠已有自动化测试的**（照实列出）：

- 真实提问一题一题累计到线。做不到：启动自检要求免费那一份不小于一轮最坏预留的 10 倍（0.07 × 10 = 0.70 美元，`server/instance.py` 的 `_public_cost_problems`），封顶调不到更低；一题约 0.004 美元，每个来源每天最多 50 题，真问不到线。测试：`tests/test_p2_l2_quota.py::test_reserve_never_exceeds_cap_across_threads`、`::test_admit_refuses_at_cap_before_counting`。
- 在预留那一步撞线并退还免费题、续写到一半撞线、`site_busy`、自带 key 那一份用完：`tests/test_p2_l2_quota.py::test_question_refunded_if_cap_refuses_before_first_answer_round`、`tests/test_p2_l2_integration.py::test_cap_hit_mid_request_keeps_the_partial_answer`、`tests/test_p2_9_fixes.py::test_reserve_refusal_busy_vs_cap`、`tests/test_p2_l2_integration.py::test_cap_reached_free_off_byok_still_works`。
- 三种语言的文案选择：`webchat/tests/notices.test.mjs`、`webchat/tests/app_tier.test.mjs`。

**这次演练证明不了的一件事**：封顶依据的是应用自己的估算。A1 往账本里直接放一笔，证明的是「账到线，入口那一关就拒」，不是「账记得准」，也不经过预留和结算。记得准的现有依据是 2026-12-22 的只读统计（23 题记 0.0888 美元，46 笔预留里没有未结算就收尾的；数字出自那次的报告，不在仓库里）；还缺一项只有主人能做的核对：拿服务商后台某一天的实际花费和应用的估算比一下（第 6 节 D7）。服务商账户一侧的月度硬上限主人 2026-11-27 说已设（`_progress.json` 的 `public_keys`），那是应用封顶失灵时的最后一道。

## 3. 在哪里做

判别标准：**哪些东西只有线上才能证明。**

| | 测试副本（不对外的临时容器） | 线上公开容器 |
|---|---|---|
| 是什么 | 用线上同一个镜像，在虚拟机里另起一个公开档实例；数据是公开 chroma / meta 的副本；不带任何 key；端口只绑虚拟机的内部地址，经 ssh 转发在本机浏览器里打开。先例：`.work/12_content_polish/evidence/deploy_r3/ui_instances.sh` 的 `sdtm-rag-uipub` | 正在对外的那个容器 |
| 访客可见的影响 | 没有 | 两次重启各约 10 秒打不开（先例里 8–11 秒到 healthy）；开关打开期间免费提问被拒，约 5–10 分钟 |
| 花费 | 0（拒绝发生在任何对外调用之前；没有 key 也发不出调用） | 恢复后真问 1 题，约 0.004 美元，用掉提问者当天 10 题里的 1 题 |
| 能证明 | 同一个镜像里的判定逻辑、响应码、页面文案；那一行文字经配置文件读取后生效；写错时的后果；开关不挡自带 key | 测试副本替代不了的三样：① 改生产配置文件 + 重启这套真实操作；② 从动手到生效要多久；③ **503 的提示经 Cloudflare 之后是否原样到达浏览器**（留档里没有验过 5xx 经 Cloudflare 的呈现；访客看到的是那句话还是 Cloudflare 的错误页，要看了才知道） |
| 证明不了 | 上面三样 | 封顶（除非往生产账本写假账） |
| 岔子的代价 | 临时容器起不来，删掉重来 | 配置写错 → 公开站起不来，直到恢复备份 |

**为什么封顶不在线上做**：封顶没有人工操作，判定逻辑与镜像相同，生效的取值已经从线上日志读到，没有哪一部分是「只有线上才有」的。在线上触发要往生产账本当天那一行加 3 美元：访客当天的免费提问真的会被拒，回滚是把数字减回去而不是删行，还会让以后的花费统计多出一笔要解释的账。

**推荐：A 段全做；A 段通过后做 B 段。** 只想零影响的话可以只做 A 段，代价是上表「只有线上能证明」的三样仍然没有证据（第 6 节 D1）。

## 4. 步骤、判据、证据、回滚

### 4.0 约定

```sh
R=<本仓根>; OUT=<本机临时目录>; S=<放演练脚本的本机目录>                              # 证据先落 $OUT，收尾时整理入库
VM()  { ssh <mini 主机> "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- $*"; }      # [先例]
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }   # [先例]
```

- **函数不跨调用**：执行人每次工具调用都是一个新的 shell，上面两个函数和下文的 `STATE`、`ASK`、`SEED`、`LIVE_RESTART`、`LIVE_CHECK` 都不会留到下一次。把它们存成一个本机文件（例如 `$S/drill_lib.sh`），每次调用开头先 `source`。A3d、`LIVE_RESTART` 最坏要等 100–150 秒，工具超时设到 300 秒以上。
- **凡是带管道、分号、重定向的命令，一律用 `VMS <<'EOF' … EOF` 送进虚拟机执行**；`VM "…"` 只用于不含这些符号的单条命令。原因（`docs/plans/P3_4_tunnel_drill.md`「约定」）：`VM "a | b"` 里的 `| b` 会被 mini 的 shell 拆开，在 mini 上执行——文件写不进虚拟机，日志还会流出虚拟机。
- 全程不读、不打印 `.env` 的内容；对它只看大小、修改时间、权限、行数、「某个键名出现了几行」，以及与备份是否逐字节相同（`cmp -s`，只有退出码）。
- 日志只按键名取值或只计数，原始日志行不带出虚拟机。
- 每一步的输出存 `$OUT`；任何一步与预先登记的判据不符就停下，按该段的回滚做，不临场发挥。
- 执行人：协调方派的 worker。主人不需要动手（除非第 6 节 D3 选了自己问一题）。
- **演练会留下的痕迹（预先登记，免得以后的统计误读）**：线上容器日志和连接器指标里会多出若干 503（B 段的拒绝）和重启期间可能的 502 / Cloudflare 错误；额度库不变（拒绝不计数），只有 B 段末尾真问的那 1 题会记账。

### 4.1 开工前的只读检查（A、B 两段之前各做一次）

```sh
# P2 / P3 / P4  [先例改写：上次统计的写法]
VMS <<'EOF'
date -u +%FT%TZ; uptime -s
for c in sdtm-rag-public-api sdtm-rag-public-cloudflared; do
  docker inspect -f '{{.Name}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}} {{.State.StartedAt}} {{.RestartCount}} {{.Config.Image}}' $c
done
free -m | sed -n 2p
EOF
```

```sh
# P5（只 B 段）：配置文件的基线，下文记作 STATE  [先例改写：stat / find 是上次统计的写法，行数与键名计数是演练方案第 5 步 5b 的做法]
STATE() { VMS <<'EOF'
F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill
sudo stat -c '%n|%s|%y|%a|%U:%G|%i' $F
sudo test -e $B && sudo stat -c '%n|%s|%y|%a|%U:%G|%i' $B && { sudo cmp -s $F $B && echo "与备份逐字节相同" || echo "与备份不同"; }
echo "行数=$(sudo sh -c "wc -l < $F") 开关键行数=$(sudo grep -ci '^SDTM_RAG_FREE_TIER_DISABLED=' $F)"
sudo find /opt/sdtm-rag-public -maxdepth 1 -mindepth 1 -printf '%f|%y|%s|%m\n' | sort
EOF
}
```

| # | 检查 | 要求 |
|---|---|---|
| P1 | 没有正在跑的部署，窗口内不会有 push：Gitea 运行列表（`$API/actions/runs`，写法见 `p3_stageDE_second_attempt.md`「复跑命令」）`[先例]`；与协调方确认其他 worker 这段时间不合并、不推 main | 最新一次运行已结束。部署开关开着，窗口内任何命中部署路径的 push 都会重建公开容器 |
| P2 | 公开容器、连接器正常 | `running` / `healthy`；记下两个容器的启动时间、重启次数、镜像标签；可用内存 2 GB 以上 |
| P3 | 最近一次开机之后已经有一次隔离探测通过 | 现状满足：开机 12-14，探测 12-18 通过。**如果这之间 mini 又关过机（年末是否关机还没定），先按 `deploy/README.md` 重跑探测，再做演练** |
| P4 | 离 UTC 零点够远 | 不在 23:00Z – 00:30Z（08:00 – 09:30 JST）之间开工：封顶按 UTC 日记账，跨零点会让 A1 的假账落在「昨天」 |
| P5（只 B 段） | `STATE` | 记下大小（2026-12-22 是 1112 字节）、修改时间、权限 `600 root:root`、行数；开关键行数必须是 **0**；**备份文件 `.env.before-killswitch-drill` 必须不存在**（`STATE` 不打印备份那一行；存在说明上一次演练中断过，停下，不覆盖、不删，先弄清现状）；**目录里名字以 `.env` 开头的条目只能有 `.env` 一项**——多出任何一项（包括上一次留下的 `.env.before-killswitch-drill.keep`）都停下报协调方，不把它记进基线；目录清单记为基线（2026-12-22 是 `.env` 和 `cloudflared/` 两项，旧备份已不在） |

### 4.2 A 段：测试副本

**脚本 `drill_instance.sh`** `[先例改写：ui_instances.sh 的公开档那一段和它的 ACTION 写法；加了演练用配置文件的挂载，换了容器名和端口；未跑过]`。第一行由调用方拼上 `ACTION=init|restart|down`，`restart` 时再拼一行 `ENVLINE='…'`。

```sh
# drill_instance.sh —— 在虚拟机内执行。init = 拷数据副本并起实例；restart = 只重写演练用配置文件并重建容器（不碰数据副本）；down = 拆除。
set -eu
PD=/Volumes/DevSSD/deploy-data/sdtm-rag-public; W=/tmp/drillpub; C=sdtm-rag-drill
down() {
  sudo docker rm -f $C >/dev/null 2>&1 || true; sudo rm -rf $W
  echo "残留: 容器 [$(sudo docker ps -a --format '{{.Names}}' | grep -x $C || true)] 目录 [$(ls -d $W 2>/dev/null || true)]"
}
if [ "$ACTION" = down ]; then down; exit 0; fi
if [ "$ACTION" = init ]; then
  down; sudo mkdir -p $W/data; sudo cp -a $PD/data/chroma $PD/data/meta $W/data/      # 只拷 chroma / meta，不拷额度库
fi
printf '\n%s\n' "${ENVLINE:-}" | sudo tee $W/env >/dev/null     # 演练用配置文件：整份重写，不含任何密钥；字节与 B 段追加到线上文件的相同
IMG=$(sudo docker inspect -f '{{.Config.Image}}' sdtm-rag-public-api)                 # 与线上同一个镜像
sudo docker rm -f $C >/dev/null 2>&1 || true
sudo docker run -d --name $C --memory 1536m -p 192.168.64.2:18103:8000 \
  --mount type=bind,src=$W/data,dst=/app/data --mount type=bind,src=$W/env,dst=/app/.env,readonly \
  -e SDTM_RAG_INSTANCE=public \
  -e SDTM_RAG_VISITOR_SECRET="drill-$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')" -e SDTM_RAG_QUOTA_TRUSTED_PROXIES=127.0.0.2 \
  -e SDTM_RAG_SELECTABLE_MODELS='[{"id":"haiku-5-5","label":"Claude Haiku 5.5","model":"anthropic/claude-haiku-5-5","verified":false,"max_output_tokens":16000}]' \
  -e SDTM_RAG_DEFAULT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_HARD_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_LIGHT_MODEL=anthropic/claude-haiku-5-5 -e SDTM_RAG_FALLBACK_MODEL=anthropic/claude-haiku-5-5 \
  -e SDTM_RAG_DEFAULT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_HARD_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_LIGHT_MAX_OUTPUT_TOKENS=16000 -e SDTM_RAG_FALLBACK_MAX_OUTPUT_TOKENS=16000 \
  -e SDTM_RAG_RATE_LIMIT_ENABLED=false -e SDTM_RAG_WEB_SEARCH_ENABLED=false "$IMG" >/dev/null
ok=0; for i in $(seq 1 20); do
  sudo docker exec $C python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3
done
echo "health=$ok"
sudo docker logs $C 2>&1 | grep 'quota_settings' | tail -1 | sed 's/\x1b\[[0-9;]*m//g' \
  | grep -oE '\b(free_tier_disabled|quota_site_cap_usd|quota_byok_side_budget_usd)=[A-Za-z0-9_.]+' || true
echo "拒绝启动的报错行数=$(sudo docker logs $C 2>&1 | grep -c 'bad quota setting' || true)"
```

调用：

```sh
{ echo "ACTION=init"; cat $S/drill_instance.sh; } | VMS                                                                  # A0
{ echo "ACTION=restart"; echo "ENVLINE='SDTM_RAG_FREE_TIER_DISABLED=true'"; cat $S/drill_instance.sh; } | VMS            # A3
{ echo "ACTION=restart"; echo "ENVLINE='sdtm_rag_free_tier_disabled=true'"; cat $S/drill_instance.sh; } | VMS            # A4a
{ echo "ACTION=restart"; echo "ENVLINE='SDTM_RAG_FREE_TIER_DISABLED=ture'"; cat $S/drill_instance.sh; } | VMS            # A4b
{ echo "ACTION=down"; cat $S/drill_instance.sh; } | VMS                                                                  # A9
ssh -f -N -M -S /tmp/drill-fwd.sock -L 18103:192.168.64.2:18103 <mini 主机>   # 本机浏览器开 http://localhost:18103  [先例改写：加了控制套接字，便于收尾时关掉；套接字放 /tmp 是因为 macOS 的套接字路径上限约 104 字节]
ssh -S /tmp/drill-fwd.sock -O exit <mini 主机>                                 # A9 时关掉转发
```

- 这个实例没有 key：放行的提问会在检索那一步失败，返回 502 `retrieval_unavailable`。所以「没有被拒」在 A 段里的样子是「**502，而不是 429 / 503**」。
- 与先例不同的地方：容器名和端口；多挂了一个只读的演练用配置文件（为了让开关那一行走「从文件读入」的同一条路）；没有设 `SDTM_RAG_QUOTA_FREE_PER_DAY`（默认值 10，与线上相同）。

**提问探针 `ASK free|byok`** `[新写]`：在容器里向自己发一个提问，只打印状态码、`code`、有没有恢复时刻。`byok` = 带一串**编出来的** key（不是任何人的 key）、服务商 `anthropic`、该服务商的模型名 `claude-haiku-5-5`（`server/provider_registry.yaml`）。

```sh
ASK() { VM "docker exec -i sdtm-rag-drill python -I - $1" <<'PY'
import json, sys, urllib.request, urllib.error
byok = sys.argv[1] == "byok"
body = {"question": "drill", "model": "claude-haiku-5-5" if byok else "haiku-5-5"}
headers = {"Content-Type": "application/json"}
if byok:
    body["provider"] = "anthropic"; headers["X-LLM-Api-Key"] = "sk-" + "ant-drill-" + "0" * 40
req = urllib.request.Request("http://127.0.0.1:8000/api/ask_stream", method="POST", data=json.dumps(body).encode(), headers=headers)
try:
    r = urllib.request.urlopen(req, timeout=90); print(r.status, "stream-opened")
except urllib.error.HTTPError as e:
    try: d = json.loads(e.read().decode("utf-8", "replace")).get("detail", {})
    except Exception: d = {}
    print(e.code, d.get("code"), "reset_at" in d, e.headers.get("Retry-After") is not None)
except Exception as e:
    print("ERROR", type(e).__name__)
PY
}
```

**往账本里放一笔 `SEED <几天前> <金额>`** `[新写；做法与仓库测试 test_cap_reached_free_off_byok_still_works 里「先记满免费那一份」相同，只是直接写表]`：只写测试副本自己的 `quota.sqlite`（它在 A0b 第一次提问时才被建出来，所以 A0b 必须先做）。

```sh
SEED() { VM "docker exec -i sdtm-rag-drill python -I - $1 $2" <<'PY'
import datetime, sqlite3, sys
day = (datetime.datetime.now(datetime.UTC).date() - datetime.timedelta(days=int(sys.argv[1]))).isoformat()
db = sqlite3.connect("/app/data/quota.sqlite", timeout=10)
db.execute("INSERT INTO spend (day, pool, usd) VALUES (?, 'free', ?) ON CONFLICT (day, pool) DO UPDATE SET usd = excluded.usd", (day, float(sys.argv[2])))
db.commit(); print([tuple(r) for r in db.execute("SELECT day, pool, usd FROM spend ORDER BY day, pool")])
PY
}
```

| 步 | 做什么 | 预先登记的通过判据 | 证据 |
|---|---|---|---|
| A0 | `ACTION=init` | `health=1`；`free_tier_disabled=False`、`quota_site_cap_usd=5.0`、`quota_byok_side_budget_usd=2.0`（与线上的生效值相同） | 输出 |
| A0b | 基线：`ASK free` | `502 retrieval_unavailable`（放行了，只是没有 key）。如果是 `ERROR TimeoutError`：没有 key 时检索在退避重试，换成等它返回或把判据改成「不是 429 / 503」，照实记录 | 输出 |
| A1 | `SEED 0 3.01`（比 3 美元多一分，免得 A0b 那次请求还没收尾时差一点点不触发），再 `ASK free` | `429 site_cap_reached True True`（带恢复时刻和 `Retry-After`） | 输出 |
| A1b | 浏览器开 `http://localhost:18103`，中文界面问一题 | 回答位置显示 1.1 的中文句子，括号里的恢复时刻 = 本机时区的次日 UTC 零点（JST 是 09:00）；没有「重试」，有「在设置中填写自己的 API key」；页面上仍显示有免费额度（预期现象，1.3 第 3 条） | 截图 `drill_cap_zh.png`；想留英、日文就切语言各再问一次（被拒不计数） |
| A1c | 封顶时 `ASK byok` | 不是 `429 site_cap_reached`（预期 `502 retrieval_unavailable`）：免费那一份记满不挡自带 key | 输出 |
| A2a | `SEED 0 2.9`，再 `ASK free` | `502 retrieval_unavailable`（账在线下，不再因封顶被拒） | 输出 |
| A2b | `SEED 0 0`、`SEED 1 3.0`（把 3 美元记到昨天），再 `ASK free` | `502 retrieval_unavailable`（昨天的账不影响今天） | 输出 |
| A3 | `ACTION=restart`，配置行 `SDTM_RAG_FREE_TIER_DISABLED=true`；再 `ASK free` | `health=1`；`free_tier_disabled=True`；`503 free_tier_disabled False False` | 输出。演练用配置文件此时的字节是「换行 + 这一行 + 换行」，与 B1 追加到线上文件的 34 个字节相同 |
| A3b | 浏览器再问一题 | 显示 1.2 的中文句子；没有「重试」，有填 key 的入口 | 截图 `drill_switch_zh.png` |
| A3c | 开关打开时 `ASK byok` | **不是** `503 free_tier_disabled`（预期 `502 retrieval_unavailable`）：开关不挡自带 key 的请求。开关的判定在检索之前，所以走到检索这一步就说明过了开关 | 输出 |
| A3d | **保险试跑**（下面的代码块）：对测试副本原样跑一次 B0b 的保险，时间改成 1 分钟；之后 `ASK free` | `systemd-run 退出码=0`；「文件已恢复」；容器的启动时间变了；`health=1`；之后 `ASK free` 得到 `502 retrieval_unavailable`（开关已关）。**这一步不通过就不得开始 B 段：停下，改好保险再来** | 输出 |
| A4a | `ACTION=restart`，配置行 `sdtm_rag_free_tier_disabled=true`；`ASK free` | `health=1`（**能启动**）；`free_tier_disabled=False`；`502 retrieval_unavailable`（没有生效）。与 1.3 的读码结论相符才算通过；不相符就把实际结果记下来，改操作说明 | 输出 |
| A4b | `ACTION=restart`，配置行 `SDTM_RAG_FREE_TIER_DISABLED=ture` | `health=0`（**起不来**）；拒绝启动的报错行数 ≥ 1 | 输出 |
| A9 | `ACTION=down`；结束本机的 ssh 转发 | 残留两项都是空；重跑 4.1 的 P2：线上两个容器的启动时间和重启次数没有变 | 输出 |

A3d 的命令 `[新写]`（与 B0b 同一种写法，只换了目标文件、容器名和时间；systemd 对命令行里的 `$` 有自己的替换规则，`sh -c` 那一段能不能原样到达 shell，要跑了才知道，所以先在副本上试）：

```sh
VMS <<'EOF'
W=/tmp/drillpub
sudo systemctl reset-failed sdtm-killswitch-drill-restore-test.service 2>/dev/null || true   # 上一次试跑若以失败结束，同名单元会残留
printf '\n\n' | sudo tee $W/env.before-killswitch-drill >/dev/null        # 当作「演练前的文件」：不含开关那一行
st0=$(sudo docker inspect -f '{{.State.StartedAt}}' sdtm-rag-drill); st1=$st0
sudo systemd-run --unit=sdtm-killswitch-drill-restore-test --on-active=1min --timer-property=AccuracySec=1s /bin/sh -c 'F=/tmp/drillpub/env; B=$F.before-killswitch-drill; if [ -e "$B" ]; then cp -p "$B" "$F" && docker restart sdtm-rag-drill; fi'
echo "systemd-run 退出码=$?"
for i in $(seq 1 30); do st1=$(sudo docker inspect -f '{{.State.StartedAt}}' sdtm-rag-drill); [ "$st1" != "$st0" ] && break; sleep 3; done
ok=0; for i in $(seq 1 10); do sudo docker exec sdtm-rag-drill python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=4)" 2>/dev/null && { ok=1; break; }; sleep 3; done
sudo cmp -s $W/env $W/env.before-killswitch-drill && echo "文件已恢复" || echo "文件没有恢复"
echo "启动时间: 之前 $st0 之后 $st1 health=$ok"
echo "残留的定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore-test' || true)"
EOF
```

- `--timer-property=AccuracySec=1s`：systemd 定时器默认只保证「一分钟之内」触发，不加它，1 分钟的试跑可能拖到第 2 分钟才动。B0b 用同样的写法。脚本最多等 90 秒看启动时间变化，再最多等 30 秒看健康。

- 回滚：A 段任何一步出岔子都直接做 A9。它不碰线上容器、线上数据、线上配置文件。
- 可能出的岔子：① 不带 key 的公开档实例能不能起来——先例（12-18，同一个镜像）是能的，仍以 A0 为准；② 浏览器对 `http://localhost` 能否带上公开档的 `Secure` cookie——先例里同样的访问方式跑通过界面检查，这里即使不带 cookie 也只是按来源地址计数，不影响判据；③ 没有 key 时检索失败得快不快，见 A0b；④ 虚拟机内存：线上公开容器约 350 MiB，测试副本同量级，P2 要求可用 2 GB 以上。

### 4.3 B 段：线上紧急开关（A 段全部通过之后）

开始前重做 4.1 的 P1–P5，并在本机起一个每秒一次的外部探测，量中断时长 `[新写；思路同 deploy_r3/poll.sh，但这里是从外面经 Cloudflare]`：

```sh
nohup sh -c 'while :; do printf "%s %s\n" "$(date -u +%T)" "$(curl -s -o /dev/null -m 4 -w "%{http_code}" https://sdtm.bojiang.org/api/health)"; sleep 1; done' > $OUT/poll_b.txt 2>/dev/null &
echo $! > $OUT/poll_b.pid          # B11 时停掉: kill $(cat $OUT/poll_b.pid)
```

各步的命令（都经 `VMS`）：

```sh
# B0  备份  [先例改写：5b 的 cp -p]
VMS <<'EOF'
F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill
if sudo test -e $B; then echo "备份=已存在，停下，不要覆盖"; exit 1; fi
sudo cp -p $F $B && sudo cmp -s $F $B && echo "备份=可用" || echo "备份=不可用"
EOF
STATE        # 「备份=可用」；备份与原件大小、修改时间、权限相同，「与备份逐字节相同」；目录比基线多 1 项

# B0b 保险：25 分钟后如果备份还在，就自动把文件恢复并重启（会话断了、人走了也会恢复）  [新写]
VMS <<'EOF'
echo "开工前同名定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"      # 必须是 0（上一次中断留下的也会被数到）
sudo systemctl reset-failed sdtm-killswitch-drill-restore.service 2>/dev/null || true                                             # 上一次若以失败结束，同名单元会残留
sudo systemd-run --unit=sdtm-killswitch-drill-restore --on-active=25min --timer-property=AccuracySec=1s /bin/sh -c 'F=/opt/sdtm-rag-public/.env; B=$F.before-killswitch-drill; if [ -e "$B" ]; then cp -p "$B" "$F" && docker restart sdtm-rag-public-api; fi'
echo "systemd-run 退出码=$?"
echo "现在的定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"
EOF

# B1  追加开关那一行（记下此刻 = T0）  [新写；字节与 A3 相同]
VMS <<'EOF'
printf '\nSDTM_RAG_FREE_TIER_DISABLED=true\n' | sudo tee -a /opt/sdtm-rag-public/.env >/dev/null
EOF
STATE        # 大小 = 基线 + 34；权限仍 600 root:root；开关键行数 = 1

# B2 + B3  重启、等健康、确认生效（记下此刻 = T1）  [先例改写：docker restart 是先例；等健康与按键名取值是上次统计的写法]
# LIVE_RESTART = 重启后核对；LIVE_CHECK = 只核对、不重启（弄清现状时用，不会多断一次）
LIVE() { { echo "DO_RESTART=$1"; cat <<'EOF'
t0=$(date -u +%Y-%m-%dT%H:%M:%SZ); st_before=$(docker inspect -f '{{.State.StartedAt}}' sdtm-rag-public-api)
if [ "$DO_RESTART" = 1 ]; then docker restart sdtm-rag-public-api >/dev/null; echo "docker restart 退出码=$?"; since=$t0; else since=10m; fi
ok=0; for i in $(seq 1 30); do [ "$(docker inspect -f '{{.State.Health.Status}}' sdtm-rag-public-api)" = healthy ] && { ok=1; break; }; sleep 3; done
st=$(docker inspect -f '{{.State.StartedAt}}' sdtm-rag-public-api)
echo "healthy=$ok 启动时间: 之前 $st_before 之后 $st 重启计数=$(docker inspect -f '{{.RestartCount}}' sdtm-rag-public-api) 此刻=$(date -u +%T)"
docker logs --since "$st" sdtm-rag-public-api 2>&1 | grep 'quota_settings' | tail -1 | sed 's/\x1b\[[0-9;]*m//g' | grep -oE '\bfree_tier_disabled=[A-Za-z]+' || echo "没有取到生效值"
echo "拒绝启动的报错行数=$(docker logs --since "$since" sdtm-rag-public-api 2>&1 | grep -ciE 'refuses to start|bad quota setting|unknown quota setting' || true)"
EOF
} | VMS; }
LIVE_RESTART() { LIVE 1; }
LIVE_CHECK()   { LIVE 0; }
LIVE_RESTART

# B4  从外面发一个免费提问  [新写]
curl -s -m 20 -o $OUT/b4_body.txt -w '%{http_code} %{content_type}\n' -X POST https://sdtm.bojiang.org/api/ask_stream \
  -H 'Content-Type: application/json' -d '{"question":"drill","model":"haiku-5-5"}'
python3 -c "
import json, sys
try: print(json.load(open(sys.argv[1])).get('detail', {}).get('code'))
except Exception: print('正文不是 JSON')" $OUT/b4_body.txt

# B7  恢复配置文件  [新写]
VMS <<'EOF'
F=/opt/sdtm-rag-public/.env; sudo cp -p $F.before-killswitch-drill $F
EOF
STATE        # 大小、修改时间、权限、行数回到基线；开关键行数 = 0；「与备份逐字节相同」

# B8  重启、确认关闭
LIVE_RESTART

# B8b 取消保险  [新写]
VMS <<'EOF'
sudo systemctl stop sdtm-killswitch-drill-restore.timer; echo "定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill-restore\.timer' || true)"
EOF

# B10 删除备份  [先例：5b 结尾的 rm]
VMS <<'EOF'
sudo rm -- /opt/sdtm-rag-public/.env.before-killswitch-drill
EOF
STATE        # 目录清单与基线逐项相同
```

| 步 | 预先登记的通过判据 |
|---|---|
| B0 | 输出「备份=可用」；备份与原件逐字节相同；目录比基线多出备份 1 项。输出「备份=已存在」或「备份=不可用」→ 按回滚表对应的行，**不要执行 B7** |
| B0b | 开工前同名定时器数 = 0；`systemd-run 退出码=0`；现在的定时器数 = 1。写法已在 A3d 对测试副本原样试过。选了第 6 节 D3（主人用自己的 key 问一题）时，把 `25min` 改成 `45min`，并且先和主人约好时间再做 B1 |
| B1 | 大小 = 基线 + 34 字节；权限仍 `600 root:root`；开关键行数 = 1。开头那个换行是故意的：原文件末尾没有换行时，不会接到最后一个键后面 |
| B2 / B3 | `docker restart 退出码=0`；启动时间变了；90 秒内 `healthy=1`（先例 8–11 秒）；`free_tier_disabled=True`。`healthy=0`、启动时间没变或取到的是 `False` → 回滚 |
| B4 | **`503 application/json`，`code` = `free_tier_disabled`**。如果状态码是 503 而正文是 Cloudflare 的 HTML 页，这一项记为**不通过**（访客看不到那句话），照实记录，演练继续做完并恢复 |
| B5 | 浏览器打开 `https://sdtm.bojiang.org`，中文界面问一题：显示 1.2 的中文句子，有填 key 的入口，没有「重试」。截图 `live_switch_zh.png` |
| B6（可选，第 6 节 D3） | 主人在页面上填自己的 key 问一题：正常作答 |
| B7 | 文件与备份逐字节相同；大小、修改时间、权限、行数回到基线；开关键行数 = 0 |
| B8 | `docker restart 退出码=0`；启动时间变了；90 秒内 `healthy=1`；`free_tier_disabled=False` |
| B8b | 定时器已取消（计数 0） |
| B9（**花额度**，第 6 节 D2） | 浏览器里问一道 CDISC 题：正常作答、带来源；剩余额度减 1 |
| B10 | 目录清单与基线逐项相同。**备份里有密钥，这一步不能漏** |
| B11 | 重跑 4.1 的 P2：公开容器 `healthy`；**连接器的启动时间与开工前相同**（没有被牵连重启）。停掉外部探测（`kill $(cat $OUT/poll_b.pid)`）。隔离探测 PASS `[先例：deploy_r3/DEPLOY.md「复跑命令」里 isolation_probe.py 的三行]`；巡检定时器 `active`（`VM "systemctl is-active sdtm-rag-public-isolation-watch.timer"`） |

要记下来的数：T1 − T0（从动手到生效）；`poll_b.txt` 里两段非 200 的时长；开关打开的总时长；B4 的状态码与正文类型。

**回滚**（按出岔子的位置分）

| 出岔子的位置 | 此时线上的状态 | 做法 |
|---|---|---|
| A 段任何一步 | 线上文件和容器没被碰过 | 做 A9，再用 4.1 的 P2 核对线上两个容器没变 |
| P5 或 B0 发现备份已经存在（「备份=已存在」） | 上一次演练可能中断过；这个备份可能是唯一的原样副本 | 停下。**不覆盖、不删、不执行 B7。** 用 `STATE` 和 `LIVE_CHECK` 弄清现状（文件里有没有开关那一行、开关的生效值、定时器在不在），报协调方 |
| B0 输出「备份=不可用」（没拷成，或拷得不完整） | 原件没动过；坏的是备份 | **不要执行 B7**（那会用坏备份盖掉原件）。删掉这次产生的备份（B10 的命令）；`STATE` 核对原件等于 P5 基线；停下 |
| B0b（保险没建成：退出码不是 0，或定时器数不是 1） | 原件没动过，备份可用 | 不执行 B7，不重启。B8b（确认定时器数 = 0）→ B10 → `STATE` 等于 P5 基线 |
| B1（已经追加，还没重启） | 公开站仍按旧配置在跑，访客无感 | B7 → `STATE` 对 **P5 基线**（大小、修改时间、行数、开关键行数 = 0），不只看「与备份相同」→ **不重启** → B8b → B10 |
| B2 – B6（已经重启过） | 开关可能已生效，或公开站起不来 | B7 → `STATE` 对 P5 基线 → `LIVE_RESTART` → 确认 `healthy=1`、`free_tier_disabled=False` → B8b → B10 |
| B8：`healthy=1` 但取到的仍是 `True`、取不到值，或启动时间没变 | 文件已恢复，但旧进程可能还在跑 | `STATE` 确认文件等于 P5 基线且开关键行数 = 0；再做一次 `LIVE_RESTART`；仍不对 → B8b，备份不删，报协调方 |
| 恢复并重启之后仍然 `healthy=0` | 公开站下线（请求到不了应用）；私有站不受影响 | **第一步先做 B8b，确认定时器数 = 0**（否则保险到点会再重启一次，破坏现场）。不再反复重启。`STATE` 确认文件与备份逐字节相同、大小是基线；看「拒绝启动的报错行数」。文件没问题而仍起不来，说明原因不在这次改动（镜像、数据、内存），`docker stop sdtm-rag-public-api` 让它停止反复重启，保留现场，**立刻报协调方，由协调方告知主人**；备份先不删。公开站已经下线，不需要再停连接器 |
| 恢复用的 `cp` 之后与备份不相同，或大小不是基线 | 文件不是原样 | **第一步先做 B8b，确认定时器数 = 0**（否则保险到点会自己再拷一次并重启）。不重启，停下报协调方；备份是唯一的原样副本，不要动它 |
| B8b 之后定时器数不是 0 | 保险还挂着 | 分两种情形。**① 上面某一行要求「备份不删」**（B8 仍不对、恢复后仍起不来、恢复后文件不是原样）：不需要别的前提，立刻把备份改名（下面的命令；只改名字，内容不变），保险到点时找不到它就什么都不做。**改名后的 `.env.before-killswitch-drill.keep` 同样含密钥**，之后要恢复就从它拷；待办里那一条不划掉，写明这个文件名，由协调方决定什么时候删。**② 其他情形**：先确认文件已是原样（走到过 B8 的，确认 B8 已通过；还没重启过的 B0b、B1 情形，确认 `STATE` 等于 P5 基线），再做 B10，备份不在了，保险到点时同样什么都不做。两种情形之后都再查一次定时器并记录。 |
| B9 真问失败 | 日志里开关是 `False` 时，与这次改动无关 | 记下状态码和 `code`。是 `free_tier_disabled` → 回到上面 B8 那一行；其他 → 报协调方。文件不再动，照做 B10 |
| B10 删除失败 | 站点正常，但含密钥的备份还在机器上 | 重试一次；仍失败就报协调方，待办里那一条不划掉 |
| 保险在演练途中自己触发了（超过 25 分钟） | 文件已被恢复，容器已重启；备份还在 | 不要接着做没做完的步骤。用 `STATE` 和 `LIVE_CHECK`（不重启）弄清现状：是关闭状态（`False`）就做 B10，再决定是否重做；仍是 `True`（文件已恢复，但保险那次重启没成功）就转到上面 B8 那一行 |
| B11 的收尾核对不通过 | 文件和开关已恢复 | 不动配置文件，记录并报协调方。隔离探测是「无结论」→ 重跑探测；**明确不通过** → 立刻报协调方（复审者建议此时先 `docker stop sdtm-rag-public-cloudflared` 下线再报，与 5.2 的立场一致；是否事先授权执行人直接停，由协调方定，没有授权就只报不停） |

取消不掉保险、又要保留备份时用的改名命令 `[新写；复审者给的]`：

```sh
VMS <<'EOF'
B=/opt/sdtm-rag-public/.env.before-killswitch-drill; sudo mv -n $B $B.keep && sudo test ! -e $B && echo "备份=已改名保留"
EOF
```

没有打印「备份=已改名保留」就是没改成（例如 `.keep` 已经存在，`mv -n` 不会覆盖它）：备份仍是原名，保险到点仍会动文件并重启。停下报协调方，不要删或覆盖任何一个。

**可能出的岔子**

| 岔子 | 后果 | 对策 |
|---|---|---|
| 那一行写错（1.3 第 1、2 条） | 不生效，或公开站起不来 | 命令从本方案的代码块复制，字节与 A3 验过的相同；B3 看日志里的生效值；90 秒不健康即回滚 |
| 重启时正好有人在等回答 | 那个回答中断，页面提示连接中断并保留已生成的部分 | 接受；按现在的访问量概率很小 |
| 窗口内有部署进来 | 公开容器被重建，开关那一行仍在文件里，所以仍然生效；但时间线会乱 | P1；真遇到就先等部署结束，再用 `LIVE_CHECK`（不重启）核对后接着做 |
| 演练做到一半中断（会话断了、人走了） | 免费提问一直关着，备份文件一直留着 | B0b 的保险 25 分钟后自动恢复并重启；它不删备份，所以开工时还要在待办里记一条「公开站紧急开关演练进行中，备份未删」，B10 之后才划掉 |
| Cloudflare 把 503 换成自己的页面 | 访客看不到那句提示 | 这正是 B4 要查的；出现就记为发现，后续再定（例如把这类拒绝改成不是 5xx 的状态码） |
| `systemd-run` 在虚拟机上不可用或建不出定时器 | 没有保险 | A3d 会先暴露；B0b 的判据不满足就停在 B1 之前，按回滚表 B0b 那一行做；改用别的办法再来 |
| 演练途中虚拟机或 mini 重启 | 保险是临时定时器，不落盘，重启后就没了；开关那一行还在文件里，公开容器起来后仍是关闭免费提问的状态 | 重启后先 `STATE` 和 `LIVE_CHECK`；按回滚表 B2 – B6 那一行恢复；按 `deploy/README.md` 重跑隔离探测 |
| 等主人用自己的 key 提问（D3）时拖过了保险的时间 | 保险触发，开关被关回去，主人问到的是普通状态 | 选了 D3 就把保险设成 45 分钟并先约好主人（见 B0b 的判据） |

### 4.4 证据与收尾

- 入库位置（执行后）：`.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill.md`，附脚本、输出、截图；`evidence/audit_matrix.md` 的 3.5 一节补上「封顶」「紧急开关」两项各自验到了哪一步；`docs/PROGRESS.md` 和 `_progress.json` 更新。提交带 `[skip ci]`。
- 操作说明要补的（`docs/plans/P3_4_tunnel_owner_steps.md`「只关免费题、不下线」那一条现在只有一句话）：完整的命令、怎么确认生效、1.3 的坑、恢复办法、量出来的生效时长。
- 收尾时再核对一次 `/opt/sdtm-rag-public`：名字以 `.env` 开头的条目只有 `.env` 一项（没有 `.env.before-killswitch-drill`，也没有 `.keep`）；有就写进汇报和待办，不要当作正常状态。
- 执行记录另需独立核对（规则 D）。

## 5. 顺带的两件维护事项

### 5.1 连接器（cloudflared）版本过期的升级

现状：`deploy/container/compose.tunnel.yml` 钉的是 `2026.11.2` 加镜像摘要；连接器每天提示一次版本过期。目前没有功能问题。

（补记 2026-12-22：上一段是方案写成时的现状，原文不改。这一节说的升级已于 2026-12-22 做完，现在钉的是 `2026.12.2` 加新的镜像摘要，记录见 `.work/13_retrieval_gaps/evidence/deploy/CONNECTOR.md`。）

**建议：可以排在同一天，放在演练全部结束、站点核对正常之后，单独一步；但不绑在一起。** 理由：

- 它也要一次短中断（重建连接器，先例里固定 http2 之后约 3 秒连上，加上容器重建，估计 10 秒以内），与演练放在同一个打过招呼的时间窗里，比另找一天再断一次好。
- 它需要先改仓库（换版本号和摘要）、过审查、合并，这些要在窗口之前做完。**没准备好就不等它，演练照做。**
- 演练出了任何岔子，当天不升级：一次只留一个变量。

执行时要注意的（只列，不做）：

- 新版本号和摘要在执行时现查（Docker Hub 的多架构索引摘要；先例见 `compose.tunnel.yml` 文件头），并读发布说明里与 `TUNNEL_TOKEN_FILE`、`TUNNEL_TRANSPORT_PROTOCOL` 两个环境变量有关的改动。本方案不写具体版本号。
- 改完跑 `tests/test_deploy_public_tunnel.py`（它钉着镜像写法和 http2 等几处）。
- `compose.tunnel.yml` 在 `deploy/container/` 下，**命中部署路径过滤**：提交不带 `[skip ci]` 会触发两个站各重启一次。连接器本身不由 CI 部署，所以这个提交带 `[skip ci]`。
- **重建连接器会清空它的日志**，而它是唯一从 11-29 覆盖到现在的记录。升级前先把上次统计的连接器汇总再取一次存档。
- 步骤照 `p3_step6_connector.md`：先 `docker pull` 新镜像，再经标准输入 `docker compose -f - up -d`；判据是 4 条 `Registered tunnel connection … protocol=http2`、外部访问首页 200、配置 / `docker inspect` / 日志里 token 形状的串都是 0、版本过期的警告不再出现。回退 = 用旧的 compose 文件再 `up -d`（旧镜像还在本地）。

### 5.2 重启后的隔离探测，怎么不靠人记

现状：

- 规则「先于 docker 装入」已经有三次真实开机的记录（12-04 两次、12-14 一次，虚拟机 journal 里隔离单元都在 docker 启动之前完成；出自 2026-12-22 的只读统计）；每分钟的巡检保证规则与文件一致。
- 缺的只是**效果探测**（从公开网络里实际连一下内网，确认连不上）：现在写在 `deploy/README.md` 里靠人记，三次开机之后都没有立刻跑的记录，最早是下一次部署时才验到（12-10、12-18，分别隔了约 6 天、4 天）。
- 主人已说明 12-11 – 12-14 是自己关的机，年末年始是否关机还没定——开机是会反复发生的事，不是意外。

**建议：让虚拟机自己在每次开机后跑一次探测**（一个开机后执行一次的 systemd 单元，或在现有每分钟巡检里加「本次开机还没探测过就跑一次」，标记放在 `/run`，重启自然清掉）：

- 通过 → 在 journal 里记一行带时间的结果，以后任何人查「开机之后验过没有」只要读这一行。
- 明确不通过（隔离侧连得上内网）→ 停掉连接器，与现有巡检「规则装不上就停连接器」同一个立场：宁可下线，不在没有隔离的情况下对外。
- **「无结论」（对照侧也连不上，多半是开机时局域网里的目标还没起来）不能触发停连接器**，隔几分钟重试几次，仍无结论就记一行「未验证」。
- 探测目标清单现在有两份（`.gitea/workflows/sdtm-rag.yml` 的 `ISOLATION_LAN` / `ISOLATION_EGRESS` 与演练方案第 3 步），做这件事时要收成一份。

这是一个要改虚拟机上 systemd 单元的小设计单元（设计、测试、审查、一次装机），**不建议塞进这次的时间窗**。在它做出来之前的过渡办法，不需要任何改动：协调方每次开工的只读检查里加一条「虚拟机开机时间是否晚于最近一次探测通过的时间」（就是 4.1 的 P3），晚于就先跑探测。年末如果关机，开机后的第一件事就是它。

主人已回答不需要站外的停机提醒，这里不提这类建议。

## 6. 需要主人决定的

| # | 要定的事 | 选项 | 建议 |
|---|---|---|---|
| D1 | 演练做到哪一档 | **甲**：只在测试副本里做（A 段）——访客完全无感、不花钱。<br>**乙**：测试副本通过后，再在真正的公开站上把「免费提问」关掉几分钟再打开（A 段 + B 段）。期间站点有两次各约 10 秒打不开，免费提问约 5–10 分钟不可用。<br>**丙**：都不做，接受现状（只有自动化测试的证据） | **乙**。封顶没有人工操作，测试副本足够；紧急开关是出事时要人动手的东西，手顺、生效要多久、访客经 Cloudflare 到底看到什么，只有真做一次才知道。现在访问量最小，是代价最低的时候 |
| D2 | 选乙时：结束后是否同意真问一题来确认「开回来了」 | **同意**：花不到 1 美分和 1 道免费额度。<br>**不同意**：只看日志里的开关状态 | **同意** |
| D3 | 选乙时：主人要不要在开关打开的那几分钟里，用自己的 key 在页面上问一题 | **要**：最直接地确认「自带 key 照常可用」，花主人自己的 key 几分钱，需要主人那几分钟在线。<br>**不要**：这一点只由测试副本里的检查（A3c）和自动化测试来保证 | **不要**也可以；主人方便的话做一下更踏实 |
| D4 | 选乙时：什么时候做 | **①** 本周三或周四（12-23 / 12-24）下午 14:00–16:00 JST 之间。<br>**②** 年后第一个工作周的某个下午。<br>**③** 主人另指定。<br>共同的限制：避开 08:00–09:30 JST（额度在 09:00 重置）；那段时间仓库不能有新的上线；mini 要开着 | **①**。年末是否关机还没定，在关机之前做完；这几天访问量也最小。A 段不影响任何人，随时可以先做 |
| D5 | 连接器升级要不要排在同一天 | **并**：演练结束、核对正常之后接着升级，再多一次约 10 秒的中断；前提是仓库改动提前准备好。<br>**不并**：另找时间 | **并，但不互相等**：准备好了就接着做，没准备好就只做演练 |
| D6 | 「开机后自动跑隔离探测」要不要立项 | **立项**：一个小的设计单元，做完后每次开机自己验一遍，不靠人记。<br>**不立项**：继续靠开工时的检查清单 | **立项**。年末如果关机，开机时正好用得上；来不及的话先用检查清单顶着 |
| D7 | 要不要对一次账 | **做**：主人在服务商后台看某一天（例如 12-10）公开站那把 key 的实际花费，告诉协调方一个数，与应用的估算（当天 0.076 美元）比一下。封顶靠的是这个估算，对得上才说明线划在了对的地方。<br>**不做** | **做一次**，五分钟的事 |

另外两件不需要主人定、但想让主人知道的现象：

- 开关打开或封顶之后，页面上没有预告，访客要提问时才看到提示（1.3 第 3 条）。
- 出事时如果手一抖把那一行写错，后果不是「没关上」就是「整站下线」（1.3 第 1、2 条）。演练之后会把这些和确认办法写进操作说明；要不要再做成一条不容易写错的命令，等演练的结果出来再说。

## 审查意见的处理（v1 → v2）

审查结论：有条件通过（意见原样见 `.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill_plan_review_critic_v1.md`）。

| 意见 | 处理 |
|---|---|
| 必须改 1：`VM "…"` 里的裸管道 / 分号 / 重定向会在 mini 上执行 | **采纳**。带这些符号的命令全部改成 `VMS <<'EOF'`；4.0 加了这条规矩和原因 |
| 必须改 2：A3 / A4 的「重新 run」无法执行 | **采纳**。改成一个带 `ACTION=init / restart / down` 的脚本，配置行作为参数传入 |
| 必须改 3：自带 key 那一项没有命令和准确判据；并建议放到测试副本里做 | **采纳**。加了 `ASK byok`（服务商、模型名、请求头按代码写），在测试副本里验（A1c、A3c）；线上不再用编出来的 key，只留「主人用自己的 key 问一题」作可选项（D3） |
| 必须改 4：1.2 指向不存在的决定项 | **采纳**。改成直接写明这次不再练及理由 |
| 必须改 5：回滚没有按失败点区分 | **采纳**。回滚改成按位置分的表，补了「恢复后仍起不来」时找谁、做什么 |
| 建议 1：中断保护 | **采纳**。B0b 加了 25 分钟后自动恢复的定时任务，B8b 取消。这条命令没有先例，所以另加 A3d：先对测试副本原样试一次 |
| 建议 2：P5 的目录清单拿不准 | **部分采纳**。判据改成「与基线相同」；旧备份已不在是 2026-12-22 只读统计看到的事实，已注明 |
| 建议 3：表格里的 `\|` 不能照抄 | **采纳**。命令都移进代码块 |
| 建议 4：缺等健康的命令 | **采纳**（脚本里的循环、`LIVE_RESTART`） |
| 建议 5：「在限流和计数之前」不严谨 | **采纳**，1.2 已改 |
| 建议 6：1.3 少列两种不生效的写法 | **采纳**，1.3 第 1 条现在列三种 |
| 建议 7：外部探测不算先例 | **采纳**，改标 `[新写]` |
| 建议 8：`ASK` 没处理超时 | **采纳** |
| 建议 9：影响时长不一致 | **采纳**，统一成「动手约 15 分钟、两次各约 10 秒打不开、免费提问关闭约 5–10 分钟」 |
| 建议 10：连接器改动后跑对应测试 | **采纳** |
| 给主人的部分：D2 / D3 偏技术、D4 没有选项、D6 混了两件事 | **采纳**。D2 / D3 改成两个是非题，D4 给了三个时段，原 D6 拆成 D6、D7 |
| 审查者无法核对的：线上现状与统计数字 | 这些出自 2026-12-22 的只读统计报告（不在仓库里），方案里已注明出处；Cloudflare 对 503 的处理、没有 key 时检索失败的快慢，分别留给 B4 和 A0b 去看 |

## 复审意见的处理（v2 → v3）

复审结论：有条件通过，4 处必须改（意见原样见 `.work/10_split_and_public/evidence/checkpoints/p3_5_cap_killswitch_drill_plan_review_code-reviewer_v2.md`）。v1 的 5 处「必须改」复审判定为 4 处改对、1 处（回滚）改了但引入新问题，即下面的 M2–M4。

| 意见 | 处理 |
|---|---|
| M1：A3d 的计时会让好的保险被判不通过（定时器默认精度 1 分钟；重启后没等健康就提问） | **采纳**。A3d 换成复审者给的写法（加 `--timer-property=AccuracySec=1s`，轮询启动时间变化，等健康），判据加 `health=1`；B0b 用同样的参数 |
| M2：回滚第 1 行可能用坏备份盖掉完好的线上配置；B0 会无条件覆盖已有备份 | **采纳**。B0 改成「备份已存在就停、拷完用 `cmp -s` 验」；P5 加「备份必须不存在」；回滚表把 B0 / B0b / B1 拆开，B0、B0b 失败时不执行 B7 |
| M3：停下保留现场时保险仍会触发 | **采纳**。「恢复后仍起不来」「恢复后与备份不同」两行的第一步都改成先做 B8b、确认定时器数 = 0 |
| M4：回滚表漏了四个失败点（B8 仍为 `True`、B8b 取消失败、B9 失败、B10 失败） | **采纳**。回滚表整张重写，补了这四行和「A 段任何一步」「备份已存在」两行 |
| S1：函数不跨调用，要调大工具超时 | **采纳**（4.0） |
| S2：核对与重启要分开 | **采纳**。拆出 `LIVE_CHECK`（只核对、不重启），回滚表和岔子表里「弄清现状」都改用它 |
| S3：反复重启时报错计数可能漏 | **采纳**。报错行数从重启前记下的时刻算起（只核对时看最近 10 分钟） |
| S4：A1 用 `SEED 0 3.01` | **采纳** |
| S5：虚拟机重启会丢保险 | **采纳**，岔子表加了一行 |
| S6：等主人提问可能撞上保险 | **采纳**。选了 D3 时保险改 45 分钟并先约好主人 |
| S7：上次失败的同名单元残留 | **采纳**。A3d 与 B0b 之前各加一条 `systemctl reset-failed … \|\| true` |
| S8：探测和转发没有停止命令；一处措辞不通 | **采纳**。外部探测记进程号、ssh 转发用控制套接字，都写了停止命令；措辞已改 |
| 另外（作者自己加的） | `LIVE_RESTART` 多打印 `docker restart` 的退出码和重启前后的启动时间，B2 / B8 的判据加「启动时间变了」，对应 M4 里「旧进程还在跑」那种情形 |
| 复审者无法核对、要到真机才知道的 | systemd 的实际触发时刻和它对命令行里 `$` 的处理（A3d 先试）；`limactl` 的真实转义；Cloudflare 对 503 正文的处理（B4）；没有 key 时检索失败的快慢（A0b） |

### 复审者确认 v3 时另给的 3 条不阻塞建议（v3 → v3.1）

| 建议 | 处理 |
|---|---|
| N1：ssh 转发的控制套接字放在 `$OUT` 下，路径可能超过 macOS 约 104 字节的上限 | **采纳**，改放 `/tmp/drill-fwd.sock` |
| N2：保险取消不掉、又要保留备份时没有路可走；「确认 B8 已通过」不适用于还没重启过的情形 | **采纳**，回滚表那一行补了两种前提和「把备份改名」的做法，命令用复审者给的 |
| N3：回滚表没有 B11 那一行 | **采纳**。其中「隔离明确不通过就先停连接器」写成复审者的建议，是否事先授权由协调方定 |
| 措辞：「保险自己触发」之后仍是 `True` 时应转到 B8 那一行 | **采纳** |
| 复审者确认 v3.1 时给的三处文字（T1：保险取消不掉那一格的两种情形；T2：文件头的版本说明；`mv -n` 没改成时的说明） | **逐字采用** |
| 另外（作者自己加的，针对 N2 带进来的新文件） | N2 的改名会留下一份含密钥的 `.keep`，原方案没有哪一步删它或拦它。补了三处：P5 要求名字以 `.env` 开头的条目只有 `.env` 一项；回滚表那一行写明 `.keep` 含密钥、待办不划掉；4.4 收尾再核对一次 |
