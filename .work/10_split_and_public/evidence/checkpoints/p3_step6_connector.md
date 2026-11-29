# 公开站上线演练第 6 步: 启动隧道连接器 (2026-11-29)

方案: `docs/plans/P3_4_tunnel_drill.md` 第 6 步 (含可选验证)。先例: `p3_stageDE_second_attempt.md` (第 5 步)、`p3_stageB_network_isolation.md` (隔离规则)、
`p3_step3.4_tunnel.md` (连接器的设计与「合并前没法验证的事项」)。时间戳是 UTC (虚拟机本地时间 = UTC+9, 巡检日志用的是本地时间)。

**结论: 连接器在线 (4 条连接, 协议 http2), 没有任何路由, 公开站仍然访问不到。第 6 步的每一项预期都符合; 可选验证符合预期并已复原。**
一处方案没有写到的情况: 连接器的 QUIC (UDP 7844) 连接建不起来, 每次启动要等约 2 分 20 秒才自动改用 http2 连上 (见「发现」第 1 条)。

## 授权
主人的同意都是**经协调方的待办项和聊天转达的**, 不是在本会话里说的:
- 2026-11-28 在协调方的待办项上, 问题「你建好隧道、放好 token 之后，我可以启动连接器吗（这时仍没有路由，公开站访问不到）？」→ 主人选「可以，我做完告诉你」。
- 2026-11-29 主人在聊天里让协调方替他建隧道 (原话:「你可以帮我建立通道吗，如果不可以的话，你详细告诉我如何操作」)。
- **只覆盖**演练方案第 6 步 (含它列出的可选验证)。**不包括**: 加路由、Access、限速规则、重定向规则、DNS、任何 Cloudflare 接口调用、对外开放。

操作说明 (`docs/plans/P3_4_tunnel_owner_steps.md`) 第 1、2 步由协调方代做 (下面是协调方转述的经过, 本会话只核对了第 2 步留下的文件属性, 没有也不能核对后台):
- 第 1 步 (建隧道): 协调方用本机的 Cloudflare 登录建好。隧道名 `sdtm-rag-public`, id `983d07d1-26d1-4871-aca9-448458e1aa65`, 由 Cloudflare 后台管理 (remote config)。
- 第 2 步 (放 token): 协调方经管道直接写进虚拟机的 `/opt/sdtm-rag-public/cloudflared/tunnel-token`, 全程没有显示 token; 它核对过 `400 65532:65532`、241 字节、目录 `700 root:root`。
- 本会话没有读 token 文件和 `/opt/sdtm-rag-public/.env` 的内容, 没有调用 Cloudflare 的任何接口。

## 起点 (03:39Z; 只读) —— 每一条都满足
脚本: `p3_stageC_snapshot.sh` (快照, 结束时机械 diff) + `p3_step6_precheck.sh`。
| 项 | 结果 |
|---|---|
| 本仓 | main = `af076ba` (Gitea 经接口读、GitHub 经 `git ls-remote` 读, 相同), 工作区干净 |
| Gitea | 接口返回的全部 27 次运行都是 `completed` (最新 221), 没有进行中或排队的; 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true` |
| token 文件 | `400 65532:65532`, 241 字节; 目录 `700 root:root` (只 stat) |
| 公开容器 | `running` / `healthy`, 地址 `10.201.8.128` (动态段), `PortBindings=map[]`, 启动于 `2026-11-28T16:22:03.299279989Z`, 重启 0 次 |
| 公开网络 | `10.201.8.0/24 10.201.8.128/25 10.201.8.1 v6=false`, 网桥 `br-sdtmpub`; 网络里只有公开容器, `10.201.8.2` 没有被占用 |
| 隔离 | nft 是 docker 的 5 张表加 `inet sdtm_rag_public_isolation`, 5 条 `drop`; 巡检定时器与隔离单元 `active` / `enabled`; `nftables.service` `disabled`; `ufw` inactive; 规则文件 `644 root:root` 2425 字节, sha256 `4565d6f2…82d5` = 本仓 `deploy/public-net/isolation.nft` |
| 连接器 | 没有名字含 `cloudflared` / `tunnel` 的容器; 没有 `sdtm-rag-public-tunnel` 项目; 本地没有 cloudflared 镜像 |
| compose 渲染 | `docker compose -f - config` 35 行, `eyJ` 0 处; 镜像引用 `cloudflare/cloudflared:2026.11.2@sha256:55c7e3e8…3af6` (带摘要) |
| 私有站基线 | api `running` / `healthy`, 200, 启动于 `2026-11-28T16:17:47.908311993Z`, 重启 0 次; ui 启动于 `2026-11-28T16:17:58.49493504Z` |
| 机器 | 容器 23 个全部运行中; 可用内存 4719 MB |

## 执行 (命令是演练方案第 6 步的原样命令, 另加的只读核对写明)
### 1. 启动 (03:42:58Z – 03:43:10Z)
`VM "docker compose -f - up -d" < deploy/container/compose.tunnel.yml` → rc 0: 按摘要拉镜像 (18 层) → `Container sdtm-rag-public-cloudflared Created` → `Started`。
- **镜像摘要核对**: 本地镜像 `RepoDigests = [cloudflare/cloudflared@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6]`, 容器的 `.Config.Image` 是 compose 里那一整串 (标签 + 摘要) —— 与 compose 钉的一致。
  (这台 docker 用的镜像存储下, 镜像 Id 也等于这个索引摘要; 平台 `arm64`, 镜像自带用户 `65532:65532`。)
- **起稳了**: 隔 25 秒取两次 (`p3_step6_stability.sh`), 都是 `running`, `started=2026-11-29T03:43:10.792419398Z`, 重启 0 次, `exit=0`, 没有 OOM。
  只读根文件系统、去掉全部 capability、非 root、`no-new-privileges`、指标端口绑回环这几项下进程正常运行 (`p3_step3.4_tunnel.md`「合并前没法验证的事项」里的那一条, 现在有了实测)。

### 2. 核对
| 项 | 预期 | 结果 |
|---|---|---|
| 摘要行 | `running 10.201.8.2 ro=true cap_drop=[ALL] user=65532:65532`, 没有发布端口 | `running 10.201.8.2 ro=true cap_drop=[ALL] user=65532:65532 ports=map[]`; 另: `PortBindings=map[]`、`PublishAll=false`、只在 1 个网络上、`secopt=[no-new-privileges:true]`、`privileged=false`、`capadd=[]`、内存上限 256 MB、重启策略 `unless-stopped`; 唯一的挂载是 token 文件 (`rw=false`) |
| 配置里的 `eyJ` | 0 | 0 (35 行) |
| `docker inspect` 里的 `eyJ` | 0 | 0 (254 行; 也没有 `TUNNEL_TOKEN=` 这样的环境变量) |
| 日志里的 `eyJ` | 0 | 0 (第一次看时 51 行, 结束时 164 行; 100 个字符以上的 base64 长串也是 0) |
| 进程参数 | (方案没有列) | `cloudflared tunnel --no-autoupdate run`, 以 65532 运行, 参数里没有 token |
| 日志: 连接建立 | 有 | **有**: 4 条 `Registered tunnel connection` (connIndex 0–3, `protocol=http2`, 接入点 `nrt14` / `nrt12` / `nrt10` / `nrt16`), 03:45:30Z – 03:45:33Z。在此之前 QUIC 拨号失败 9 次, 03:45:30Z `Switching to fallback protocol http2` (「发现」第 1 条) |
| 日志: 读 token 文件失败 / 权限错误 | 没有 | 没有: 含 `token` / `permission` / `denied` / `read-only` / `operation not permitted` 字样的行 0 条 (列出环境变量名的那一行除外); 第一行就是 `Starting tunnel tunnelID=983d07d1-…` —— token 读到了, 隧道 id 与协调方给的一致 |
| 同网络健康检查 | 200 | `200` (公开网络里的一次性容器访问 `http://sdtm-rag-public-api:8000/api/health`) |

日志里的两类告警 (都不是停下条件):
- `WRN No ingress rules were defined …, cloudflared will return 503 for all incoming HTTP requests` (每次启动 1 条): 与「没有路由」一致。日志里没有出现「收到后台下发的配置」之类的行 (`Updated to new configuration` 0 条)。
- QUIC 相关的 `ERR Failed to dial a quic connection … timeout: no recent network activity` 和随后的一条 `WRN` 提示 (见「发现」第 1 条)。
日志里出现的隧道 id、连接器 id、连接 id、接入点地址都不是秘密; 没有出现任何像 token 的内容。

### 3. 连接器在跑时别的容器占不了 `10.201.8.2`
先确认连接器 `running` (启动时间没变), 再执行方案的原样命令 → rc 125, `docker: Error response from daemon: failed to set up container networking: Address already in use`。
报错是地址被占用, 不是镜像或网络名的问题; 之后没有残留容器 (容器总数 24 = 23 + 连接器, 全部运行中), 连接器没有受影响。
(阶段 B 的第 4 步验的是另一半: 连接器没在跑时这个地址可以被占用。)

### 4. 隔离规则对连接器所在的网络同样生效
`isolation_probe.py` (同阶段 B 的 3a + 3d; 公开网络里的一次性容器 + 虚拟机本机对照), 连接器在跑时做了两次:
- 可选验证之前 (03:46Z): **结论 PASS** —— 隔离侧源地址 `10.201.8.129` 在 `10.201.8.0/24` 里; 7 个内网目标隔离侧 `timeout` / 对照侧 `open`; 3 个外网目标可达 (含 `region1.v2.argotunnel.com:7844`, TCP)。探测之后规则表里两条 `drop` 的计数不为零 (16 包、12 包)。
- 可选验证复原之后 (03:50Z): **结论 PASS** (11 行全是 PASS, 内容同上)。
- 连接器自己的出站是通的: 依据是日志里的 4 条注册记录 (到 Cloudflare 接入点的 TCP 7844), 以及启动自检表里 `TCP Connectivity … PASS`、`Cloudflare API api.cloudflare.com:443 PASS`、两条 DNS `PASS`。
- 没有验的: 探测只做 TCP, 而且是从公开网络里的**另一个**容器发的 (不是从连接器容器里发的 —— 它是 distroless 镜像, 没有 shell 和 python); 规则按网桥和源网段匹配, 对同一网络里的所有容器一视同仁, 这一点是读规则得出的, 不是从连接器里实测的。

### 5. 可选验证:「规则装不回去时巡检会停掉连接器」—— 符合预期, 已复原
脚本 `p3_step6_optional_watchdog.sh` (整段在虚拟机里执行; 不开 `set -e`; 复原挂在 `trap … EXIT HUP INT TERM` 上, 本机会话断了也会把文件挪回去; 等定时器刚触发过再开始)。只挪规则**文件**, 内核里已装的规则没有动。
| 步 | 时刻 | 结果 |
|---|---|---|
| 之前 | 03:47:12Z | 文件 sha `4565d6f2…`、`644 root:root` 2425 字节; 内核里 5 条 `drop`; 巡检不在失败状态; 连接器 `running` |
| 挪开 | 03:47:12Z | 目录里只有 `isolation.nft.off` (sha 相同) —— 变异确实打上了; **内核里仍是 5 条 `drop`** |
| `systemctl start` 巡检 | 03:47:12Z – 03:47:17Z | **rc 1** (预期: 以失败退出); `is-failed=failed`, `Result=exit-code`, `ExecMainStatus=1` |
| 巡检日志 | | `Could not open file "/etc/sdtm-rag-public/isolation.nft": No such file or directory` 两次 (相隔 3 秒 = 重试一次) → `isolation ruleset reload failed twice: stopping the tunnel connector` → `sdtm-rag-public-cloudflared` (`docker stop` 的输出) → `Failed with result 'exit-code'` |
| 连接器 | | **`exited`**, `finished=2026-11-29T03:47:17.737011471Z` (晚于触发时刻 03:47:12.67Z: 是巡检停的, 不是它自己挂的), `exit=0`。连接器日志: 03:47:15Z `Initiating graceful shutdown due to signal terminated`, 4 条连接依次注销, `Tunnel server stopped` |
| 文件仍挪开时 | | 内核里 5 条 `drop`, 隔离表在; 公开容器 `running` / `healthy`; 定时器 `active` —— 整个过程里隔离一直在位 |
| **复原**: 挪回 | 03:47:17Z | rc 0; 目录里只有 `isolation.nft`, sha `4565d6f2…`, `644 root:root` 2425 字节 |
| 复原: `systemctl start` 巡检 | 03:47:17Z | **rc 0**; `is-failed=inactive`, `Result=success` |
| 复原: 隔离表 | | docker 的 5 张表加隔离表; 5 条 `drop` |
| 复原: `docker start` | 03:47:17.95Z | rc 0; `running`, `started=2026-11-29T03:47:17.95127141Z` |

复原后的逐条确认 (单独的只读调用 `p3_step6_final_readonly.sh`, 03:50:14Z 一次、03:53:12Z 一次, 两次相同):
- 规则文件回到原位: 目录里只有 `isolation.nft`, 没有 `.off` 残留; sha256 `4565d6f21194fdd89999db094b51a9cd95534f2cf38cdc0310147080e82f82d5` (= 之前 = 本仓); `644 root:root` 2425 字节。
- 巡检服务成功: `Result=success`, 不在失败状态; 复原之后定时器自然触发 6 次 (03:48:04Z – 03:53:04Z), 全部 `Finished`, 失败 0 次。
- 隔离表在, 5 条 `drop`; 巡检定时器 `active` / `enabled`; 隔离单元 `active` / `enabled`; `nftables.service` `disabled`; `ufw` inactive。
- 连接器重新 `running` 并重新连上: 03:49:44Z – 03:49:47Z 又是 4 条 `Registered tunnel connection` (`http2`; `nrt08` / `nrt12` / `nrt07` / `nrt10`); 同样先失败 9 次 QUIC, 03:49:42Z 回退。
- 复原之后又做了一次隔离判定 (上面第 4 项): PASS。
这次验证让连接器离线了约 2 分半 (03:47:15Z 注销 → 03:49:44Z 重新注册); 没有路由, 对外没有影响。

顺带得到的一条 (`p3_step3.4_tunnel.md` 里「每分钟重装对已有连接有没有影响」): 第二次注册 (03:49:47Z) 之后到 04:00:31Z 巡检重装了 11 次规则 (03:50:04Z – 04:00:04Z, 全部成功),
这期间连接器日志一行都没有增加 (没有断开、没有重连; 启动时间没变, 重启 0 次)。只观察了没有流量时的情况, 带流量的留给第 8 步。

### 6. 结束时 (03:53:12Z; 04:00:31Z 提交前又看了一次, 连接器 / 公开容器 / 私有站 / 隔离各项相同)
| 项 | 结果 |
|---|---|
| 连接器 | `running`, `10.201.8.2`, `RestartCount` 0, 没有 OOM, 内存约 17 MB / 256 MB。**启动过两次**: 03:43:10Z (`up -d`) 和 03:47:17Z (可选验证里被巡检停掉之后人工 `docker start`); 除这一次停止与启动之外没有别的重启 |
| 三处 `eyJ` | 配置 0 / `docker inspect` 0 (254 行) / 日志 0 (164 行) —— 可选验证之后重新数过 |
| 公开容器 | `running` / `healthy`, 启动于 `2026-11-28T16:22:03.299279989Z` (= 基线), 重启 0 次, 没有发布端口; 同网络健康检查 200 |
| 私有站 | api 启动于 `2026-11-28T16:17:47.908311993Z`、ui `2026-11-28T16:17:58.49493504Z` (= 基线), 重启 0 次; `healthy`; 200 |
| `nftables.service` | `disabled` |
| token 文件 | `400 65532:65532` 241 字节, 目录 `700 root:root`, 目录里只有这一个文件 (没有变) |
| 从外面看 | `sdtm.bojiang.org` 没有 DNS 记录 (A / CNAME 都是空), `curl` 报无法解析主机 —— 仍然访问不到 |

## 前后对比
同一个快照脚本 (`p3_stageC_snapshot.sh`) 在起点和结束各取一份, 机械 diff (去掉带时间的一行), 只有这几处不同:
多了容器 `sdtm-rag-public-cloudflared` (`cloudflare/cloudflared:2026.11.2`); 容器总数 / 运行中 23 → 24; 公开网络里的容器数 1 → 2; 镜像总数 34 → 35。
其余逐行相同: 私有站两个容器的 Id / 启动时间 / 重启次数 / 镜像, 私有数据根 (stamp、inode、文件数、`meta.yaml` 摘要), 公开容器的 Id / 启动时间, 公开网络 Id,
隔离表与各单元的状态, 公开数据根 (线上 chroma / meta 的逐文件清单、`quota.sqlite` 的 inode / 大小 / mtime)。可用内存 4719 MB → 4647 MB。

## 现在虚拟机里新增了什么
- 容器 `sdtm-rag-public-cloudflared` (compose 项目 `sdtm-rag-public-tunnel`, 配置经标准输入传入, 虚拟机上没有落 compose 文件), 重启策略 `unless-stopped`:
  虚拟机或 docker 重启后它会自己起来 (前提是当时不是被人工或巡检停掉的状态)。
- 本地镜像 `cloudflare/cloudflared@sha256:55c7e3e8…3af6`。
- 没有别的: 规则文件、单元文件、token 文件、公开与私有容器、数据根都没有变; 没有残留的一次性容器。
- Cloudflare 一侧本会话什么都没有动。

## 回退办法
- 只下线连接器: `VM "docker stop sdtm-rag-public-cloudflared"` (之后不会自己起来; 再上线 `docker start`, 约 2 分半后连上)。
- 撤掉连接器: `VM "docker compose -p sdtm-rag-public-tunnel down"` (删掉容器; token 文件、网络、公开实例都还在)。镜像要一并删的话 `docker image rm cloudflare/cloudflared@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6`。
- 作废 token、删隧道: 见演练方案「回退总表」(后台的操作, 由主人或协调方做)。

## 发现 (只汇报, 没有改)
1. **连接器的 QUIC 连接建不起来, 每次启动要约 2 分 20 秒才连上。** cloudflared 默认先用 QUIC (UDP 7844): 两次启动都是 9 次 `Failed to dial a quic connection … timeout`
   (退避到 32 秒一次), 2 分 20 秒 / 2 分 24 秒后 `Switching to fallback protocol http2`, 随后 3 秒内 4 条连接注册成功。启动自检表写的也是
   `UDP Connectivity … FAIL`、`TCP Connectivity … PASS`、`Environment ready with degraded transport`。
   - 原因没有查清。能说的只有两点: (1) 读隔离规则, 它只丢目的地址在内网 / 保留网段里的包, Cloudflare 接入点是公网地址, 不在其列 (这是读规则得出的, 没有用计数器实测);
     (2) 小的 UDP 包出得去也回得来: 从虚拟机本机、公开网络里的一次性容器、私有站网络里的一次性容器各向 `1.1.1.1:53` 发一条几十字节的 UDP DNS 查询, 三处都收到了应答。
     这个对照区分不了「只有去 7844 端口的被丢」和「大的 UDP 包被丢」(QUIC 的首包有一千多字节), 也没有从虚拟机本机试过 QUIC, 所以不知道问题出在公开网络、Lima 的网络、mini 的上游还是运营商。
   - 影响: (a) 连接器每次启动或重启后有约 2 分半连不上 —— 上线之后, 连接器重启、docker 或虚拟机重启、巡检停掉后再 `docker start`, 公开站都会多不可达这么久;
     (b) 现在走的是 http2, 功能上是 cloudflared 支持的回退方式 (日志的提示只说私有网络路由类的功能要靠 QUIC, 公开主机名的 HTTP 路由不在其列); 流式输出在 http2 下的表现留给第 8 步。
   - 可能的处理 (没有做, 要改 `compose.tunnel.yml`, 需要协调方定): 让连接器直接用 http2, 省掉那 2 分多钟。按我的记忆是 `--protocol http2` / 环境变量 `TUNNEL_TRANSPORT_PROTOCOL`,
     **未核实**: 这个版本的 `cloudflared tunnel --help` 里没有列出这个选项 (搜 `protocol` 只命中日志级别和重试次数两项的说明), 要先查官方文档。
2. 方案里「日志里有隧道连接建立的记录 (具体措辞未核实)」现在可以写准: `INF Registered tunnel connection connIndex=N connection=<id> … location=<接入点> protocol=http2`, 正常是 4 条。
3. 操作说明第 3 步后半句「回到第 1 步的后台页面, 隧道应显示已连接, 选 Continue」不适用于这次: 隧道不是在后台向导里建的 (协调方代建), 没有那个等待中的页面。
   后台里这条隧道是否显示已连接 (预期 `HEALTHY`、4 条连接), 本会话没有看 (要调 Cloudflare 的接口或开后台, 不在同意范围内), 请协调方或主人看一眼。
4. README「公开实例与隧道」那张表里, 隧道 token 一行的「定义在」原来写的是「主人手工放置」, 与这次的实际情况 (协调方经管道放入) 不符, 已随状态说明一起改准。
5. 本机 (开发机) 上 git 连不上 Gitea: `git ls-remote` / `git push` 到 `git.bojiang.org` 报 `Immediate connect fail … No route to host`, 而同一个会话里 `curl` 到同一个地址、`ssh` 到 mini 都正常
   (关掉命令沙箱重试也一样)。像是运行本会话的应用没有 macOS 的「本地网络」权限, 这只是猜测。它不影响第 6 步, 只影响收尾的 push (结果见向协调方的最终汇报)。

## 仍未验证的事项
1. Cloudflare 后台里这条隧道是否显示已连接 (上面「发现」第 3 条)。
2. 连接器重启策略的实际表现: 虚拟机 / docker 重启后它会不会自己起来、起来时隔离规则是否已经先装好 (开机顺序); 没有重启过虚拟机和 docker。
3. 被巡检停掉之后连接器「不会自己恢复」只观察了几秒 (复原前它一直是 `exited`), 没有等更久; 依据主要是 `docker stop` 之后 `unless-stopped` 不再拉起的既定行为。
4. 巡检「第一次失败、第二次成功」的重试路径 (与 docker 改规则撞上的情形) 和上线后会不会零星出现 `reload failed twice`: 只有测试作依据, 真机上没有遇到过 (近 2 天的巡检日志里 0 条)。
5. 隔离探测只做 TCP、7 个内网目标, 且不是从连接器容器里发的; UDP、ICMP 没有验 (`p3_stageB_network_isolation.md` 同)。
6. 隧道送到源站的头、`CF-Connecting-IP` 是否不可伪造、真实 IP 是否进了限额、两层限流、流式输出、公开实例重建后连接器是否自愈 —— 都要有路由之后才能验 (第 8 步)。
7. 带流量时每分钟重装规则对连接有没有影响 (这次只看了空闲时的 11 次)。
8. QUIC 连接建不起来的原因 (「发现」第 1 条)。

## 小结 (规则 C)
- **保留下来的做法**: 「起稳了」隔一段时间取两次启动时间和重启次数再认 (带重启策略的容器单次取样可能正好抓到 `running`); `eyJ` 计数同时打印行数 (0 行的 0 不算证据),
  先计数后看日志; 可选验证整段放在虚拟机里跑、复原挂在 trap 上、预期失败的那一步不让它打断后面的复原; 变异要自证打上了 (挪开后目录里只有 `.off`、内核里仍是 5 条 `drop`、
  连接器的停止时刻晚于触发时刻); 复原之后用单独的只读调用逐条确认, 并等定时器自然触发几次。
- **必须补上的缺口**: 方案和设计都没有预料到 QUIC 走不通 —— 阶段 B 的探测只验了到接入点的 TCP 7844, 而连接器默认先走 UDP; 「外网可达」的探测要覆盖被测程序实际用的协议。
  稳定性脚本里有一处计数是对 0 行数出来的 (第二次 `docker top` 报错), 是回看输出时才发现的, 已在脚本头和本文件里写明不算证据。
- **关键决策复盘**: QUIC 失败时没有停下来回退, 也没有改 compose: 连接最终建立、没有 token 或权限类错误、重启次数 0, 按任务的停下条件它不属于「连不上 Cloudflare」, 作为发现上报, 由协调方定要不要固定协议。
  多做了三件方案之外的只读的事 (向 `1.1.1.1:53` 发小的 UDP 查询, 排除「UDP 完全出不去」; 用不联网、不带 token 的一次性容器看 cloudflared 的帮助; 从外面查一次公开站的 DNS), 都不改任何东西。

## 收尾提交的推送前检查
范围 = 收尾的那一个文档提交 (`git diff af076ba` 的 369 行新增 + 1 条提交信息; 14 个文件, 不含仓库根的 `README.md`; `deploy/README.md` 在部署路径过滤里, 所以提交带 `[skip ci]`):
home 路径 0、本机账号 0、邮箱 0、密钥形状 0、JWT 形状 0、口令赋值形状 0、暂存目录路径 0; curl 带口令 0; 红线扫描 (pre-commit 闸扫 14 个文件 + 提交信息另扫) CLEAN。
含 `eyJ` 字样的 18 行都是「数 `eyJ` 的个数」这类说明和命令本身, 后面没有跟任何字符; 60 个字符以上的非十六进制长串 5 处, 都是本仓的文件路径。
只计数、不拦截: 内网 / 公开网段地址 13 行, `bojiang` 7 行 (域名和镜像仓库路径)。隧道 id 写进了文档 (协调方说明它不是秘密)。没有需要协调方放行的命中。

## 结束状态
- 虚拟机: 见上文「6. 结束时」。连接器在线、没有路由; 公开容器与私有站没有被重启。
- 本仓: 收尾是一个文档提交 (带 `[skip ci]`; 没有改代码、测试和 workflow), 提交号与两个远端的情况见向协调方的最终汇报。
- 变量 `SDTM_RAG_PUBLIC_DEPLOY` = `true` (没有动)。没有派发任何 workflow。

## 复跑命令
```sh
R=<本仓根>; cd $R; OUT=<本机临时目录>; C=.work/10_split_and_public/evidence/checkpoints
VM()  { ssh <mini 主机> "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- $*"; }
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
TUN=deploy/container/compose.tunnel.yml; IMG=192.168.100.58/bojiang/sdtm-rag:66cb55d288ccae318dee79c2310aa698f51a7f1a
CF=cloudflare/cloudflared@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6
LAN=…; NET=…                                                    # 见演练方案第 3 步
# 只读: 起点 / 结束的快照与核对
VMS < $C/p3_stageC_snapshot.sh > $OUT/snap_N.txt; diff <(grep -v '^\[T\]' $OUT/snap_0.txt) <(grep -v '^\[T\]' $OUT/snap_1.txt)
VMS < $C/p3_step6_precheck.sh
VM "docker compose -f - config" < $TUN | grep -c eyJ            # 0
curl -s -K - "$API/actions/runs?limit=30"                       # API 与凭据的给法同 p3_stageDE_second_attempt.md「复跑命令」
# —— 会改状态 (需要主人同意): 启动连接器 ——
VM "docker compose -f - up -d" < $TUN
# 只读: 起稳 / 摘要行 / 镜像摘要 / inspect 与日志的 eyJ 计数
VMS < $C/p3_step6_stability.sh
VM "docker logs sdtm-rag-public-cloudflared" > $OUT/logs.txt 2>&1; grep -c eyJ $OUT/logs.txt; grep -c 'Registered tunnel connection' $OUT/logs.txt
VM "docker run --rm --network sdtm-rag-public --entrypoint python $IMG -c \"import urllib.request; print(urllib.request.urlopen('http://sdtm-rag-public-api:8000/api/health', timeout=5).status)\""   # 200
VM "docker run --rm --network sdtm-rag-public --ip 10.201.8.2 --entrypoint python $IMG -c \"print('不该走到这里')\""    # rc 125, Address already in use
# 只读: 隔离判定
VM "python3 - probe $LAN" < deploy/public-net/isolation_probe.py > $OUT/control.json
VM "docker run --rm -i --network sdtm-rag-public --entrypoint python $IMG - probe $LAN $NET" < deploy/public-net/isolation_probe.py > $OUT/after.json
python3 deploy/public-net/isolation_probe.py judge --isolated $OUT/after.json --control $OUT/control.json --isolated-net 10.201.8.0/24      # 结论: PASS
# —— 会改状态 (需要主人同意; 只在没有路由时做): 可选验证, 脚本自己复原 ——
VMS < $C/p3_step6_optional_watchdog.sh
# 只读: 复原后的逐条确认 (脚本里的时间字面量换成当次的)
VMS < $C/p3_step6_final_readonly.sh
# 只读: 「发现」第 1 条的两项对照
VM "docker run --rm --network none --entrypoint cloudflared $CF tunnel --help" | grep -n -i protocol
VM "docker run --rm -i --network sdtm-rag-public --entrypoint python $IMG -" <<'PY'
import socket
q = b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07example\x03com\x00\x00\x01\x00\x01"
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(4)
s.sendto(q, ("1.1.1.1", 53)); print("udp reply", len(s.recvfrom(512)[0]), "bytes")
PY
dig +short sdtm.bojiang.org A; dig +short sdtm.bojiang.org CNAME    # 都是空
```
