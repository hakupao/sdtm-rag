# 上线第二段: 公开站连接器 (cloudflared) 升级 2026.11.2 → 2026.12.2 (2026-12-22)

时间戳是 UTC。做法照 `.work/10_split_and_public/evidence/checkpoints/p3_step6_connector.md` (上一次动连接器) 与 `docs/plans/P3_5_cap_killswitch_drill.md` 第 5.1 节。
原始输出与脚本在同目录的 `connector/`。主机名、Gitea 地址、隧道上的另一个主机名一律写成占位符。第一段的记录是同目录 `DEPLOY.md`。

## 授权

主人的话都是经协调方待办项转达的 (执行会话没有直接听到; 逐字):

- 2026-12-22 在「全站封顶与紧急开关演练」上, 对「连接器（cloudflared）版本过期，升级怎么安排？」回答「等检索修复上线那次一起做」。
- 2026-12-22 在「问答站检索修复与重新抽检」上, 对「检索修复上线吗？（合入并推到公开仓库，两个站各重启几秒，连接器升级另有约 10 秒中断）」回答「上线，同意后就开始」。

范围 (协调方的任务说明): 只升级连接器这一个容器。不碰两个站的容器、env 文件、隔离规则、巡检、隧道的 token 文件 (不读、不打印)。
协调方对第一段的裁定 (bot 受托代裁, 不是主人逐条裁定): 「与任务说明不一致的地方」10 条都接受; 3 份 CI 原始日志里 6 处「白名单外邮箱」放行、日志保持原样; 「关开关」的写法可以。

## 准备 (14:05Z – 14:24Z; 没有动正在运行的连接器与两个站。在虚拟机里做过的非只读的事: 拉了新版本的镜像; 起过几个用完即删的一次性容器 (看版本与 help、做出站握手); 往 `/tmp/conn_up/` 放过两份 compose 文件并用 `DRY=1` 预检过升级脚本)

### 现在线上的版本 (回滚用) —— `connector/conn_0_before.txt` (脚本 `conn_state.sh`)

- 容器 `sdtm-rag-public-cloudflared` (id `37473e88b0c4`): 镜像 `cloudflare/cloudflared:2026.11.2@sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6`, 进程自报版本 `2026.11.2` (metrics 的 `build_info`),
  启动 2026-12-14T00:47:29Z, 重启计数 0, 没有 OOM。地址 `10.201.8.2`、只读根文件系统、去掉全部 capability、`65532:65532`、没有发布端口、内存上限 256 MB、`unless-stopped`、唯一的挂载是只读的 token 文件 —— 与 compose 相同。
- **旧镜像留在虚拟机里** (本地镜像 `cloudflare/cloudflared@sha256:55c7e3e8…3af6`), 没有删, 也不会删。
- 与 Cloudflare 的连接: **4 条** (metrics `cloudflared_tunnel_ha_connections 4`), 协议都是 http2 (日志里 92 条注册记录全是 `protocol=http2`)。
- token 文件只 stat: `400`、属主 `65532:65532`、241 字节; 目录 `700 root:root` (与 11-29 相同)。`docker inspect` 与日志里 `eyJ` 都是 0 处。
- compose 项目 `sdtm-rag-public-tunnel`, 配置文件标签是 `-` (经标准输入给的), 虚拟机上没有落 compose 文件。

### 目标版本

- 官方发布页 (GitHub `cloudflare/cloudflared` 的 releases, 2026-12-22 查): 最新的正式版是 **`2026.12.2`** (2026-12-17 发布, 不是 prerelease); 之前依次是 `2026.12.1` (12-16)、`2026.12.0` (12-03)、`2026.11.2` (11-23)。
  连接器自己的版本过期提示里出现过的建议版本也是这三个 (`2026.12.0` 9 次、`2026.12.1` 1 次、`2026.12.2` 5 次)。
- Docker Hub 的 `2026.12.2` 标签: 多架构索引 (amd64 + arm64) 摘要 `sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4`, `latest` 是同一个摘要。
- **虚拟机里实际 `docker pull cloudflare/cloudflared:2026.12.2` 下来的** (`connector/conn_prepull_out.txt`): `RepoDigests = [cloudflare/cloudflared@sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4]` —— 与 Docker Hub 的相同;
  平台 `linux/arm64`, 镜像自带用户 `65532:65532`; 不联网、不带 token 的一次性容器里 `cloudflared --version` = `2026.12.2 (built 2026-12-17-17:31 UTC)`。

### 发布说明 (2026.11.2 → 2026.12.2, 共 36 个提交; 读的是 `2026.12.2` 标签下的 `RELEASE_NOTES`、`CHANGES.md` 与相关提交的 diff)

`compose.tunnel.yml` 用到的每一项:

| 我们用到的 | 新版本里 | 依据 |
|---|---|---|
| `command: tunnel --no-autoupdate run` | 还在 | 新旧镜像的 `tunnel --help` / `tunnel run --help` 里 `--no-autoupdate`、`NO_AUTOUPDATE` 出现次数相同; 源码里这一项的定义新旧逐字相同 |
| `TUNNEL_TOKEN_FILE` | 还在, 定义没有变 | `cmd/cloudflared/tunnel/subcommands.go` 里这一项的定义 (前后各几行) 新旧逐字相同; `tunnel run --help` 里新旧都有 |
| `TUNNEL_TRANSPORT_PROTOCOL: http2` | 还在: 名字、默认值 `auto`、环境变量名、取值 `http2` 都没有变 | 同一个文件里 `selectProtocolFlag` 的定义新旧相同 (它是隐藏项, 新旧两个版本的 help 里都不显示 —— 11-29 的记录里已经记过); `connection/protocol.go` 里 `http2` 仍是合法取值 |
| `TUNNEL_EDGE_IP_VERSION: "4"` | 还在, 默认值仍是 `auto` (所以我们显式设 4 仍然有必要) | `cmd/cloudflared/tunnel/cmd.go` 里这一项的定义新旧逐字相同 |
| `TUNNEL_METRICS: 127.0.0.1:20241` | 还在 | 同上 |
| 镜像自带用户 65532、distroless | 没有变 (基础镜像只是换了摘要) | 拉下来的新镜像 `Config.User = 65532:65532` |

会影响到我们、逐条查过的三处变化:

1. **`2026.12.2` 的 Breaking Change: 连接器到接入点的连接要求 TLS 1.3** (`CHANGES.md`; 提交 `7a5ff58`「Enforce TLS 1.3 minimum for edge connections」, 对 QUIC、HTTP/2、启动自检都生效)。
   查法: 从公开网络里的一次性容器 (参数照部署工作流的隔离探测) 向 `region1.v2.argotunnel.com:7844`、`region2.v2.argotunnel.com:7844` 各做一次**只许 TLS 1.3** 的握手 (SNI 用 http2 连接的 `h2.cftunnel.com`; 不校验证书、不发请求):
   **两个都握手成功, `TLSv1.3`** (源地址 `10.201.8.129`, 在公开网络里)。也就是说在连接器所在的这条网络路径上, 到接入点的 TCP 7844 能协商出 TLS 1.3。
2. **`2026.12.1` 新增「启动时引导」(tunnel bootstrap)**: 打开时, 连接器启动时先访问 `https://api.cftunnel.com/v1/bootstrap` 取接入点的 SNI, 再去连接入点 (提交 `bb90f30`、`8d8bb75`、`4ca60ca`、`7d26463`)。
   它是灰度开关 `support_tunnel_bootstrap`, 由 DNS 的 TXT 记录 `cfd-features.argotunnel.com` 下发比例 (查不到 = 关), 或者用了 `--post-quantum` 时强制打开 (我们没有用)。
   2026-12-22 查这条 TXT 记录: `{"dv3":0,"dv3_1":0,"pq":101}` —— **没有 `support_tunnel_bootstrap` 这个字段, 即现在对我们是关的**。
   以后 Cloudflare 把比例调上去的话, 连接器**下一次启动时**会多一个出站依赖 `api.cftunnel.com:443`。先试了: 从公开网络里的一次性容器到 `api.cftunnel.com:443` 的 TLS 1.3 握手成功, DNS 解析出 2 个地址 (隔离规则只丢目的在内网 / 保留网段的包, 这是公网地址)。
   **没有闸钉住这一条**: 隔离探测的外网目标清单 (工作流的 `ISOLATION_EGRESS` 与演练方案第 3 步) 里没有 `api.cftunnel.com:443`。记入「要补的缺口」。
3. **`2026.12.1`「adjust tunnel token parsing」** (提交 `fdc1636`): 看了 diff, 只是在解析完 token 之后把里面的 `Endpoint` 字段转成小写, 没有收紧格式, 不涉及读文件的方式。

其余: QUIC 库换成 Cloudflare 自己的分支 (我们固定 http2, 不走 QUIC); 重连的错误处理重构、新增限速错误类型; 启动自检改用引导拿到的 TLS 设置并能被取消; 报告协商出的 TLS 算法 (新增的日志); Go 升到 1.27.5; 去掉一条旧的后量子曲线。
没有改默认协议, 没有删我们用到的参数。**没有留下要停下来报告的疑点**; 上面第 2 条作为发现上报。

读的是源码与发布说明, 新版本在我们这台机器上带着真 token 跑起来是什么样, 只有升级那一刻才知道 —— 所以升级脚本自带回退 (见下)。

### compose 文件是怎么到虚拟机上的

- **手工, 经标准输入**: `docker compose -f - up -d < deploy/container/compose.tunnel.yml` (11-29 两次都是这样; 容器的 compose 标签 `config_files=-` 印证)。虚拟机上没有这份文件。
- **部署工作流不会重建连接器**: `.gitea/workflows/` 两份工作流和 `deploy/kbsync/kbsync.py` 里都没有出现 `compose.tunnel` 或 `cloudflared` (`git grep`); 仓里会动连接器的只有隔离巡检 (`deploy/public-net/sdtm-rag-public-isolation-watch.service`: 规则重装连续失败两次时 `docker stop` 它)。
  所以把新版本号推上 main 不会让升级发生在一次无人盯着的部署里; 推送之后、手工重建之前, 仓库里的文件会比虚拟机上跑着的新 (这一段时间里如果有人照仓库的文件重做 `up -d`, 就会升级)。

### 升级前的连接器日志存档 (重建会清空日志)

`connector/conn_0_before.txt` (只有汇总计数: UTC 日 × 级别 × 固定措辞 → 行数; 没有原始日志行; 写法照 `p3_week1_connector_and_host.sh`, 另加版本过期提示的计数):
日志共 879 行, 覆盖 2026-11-29T04:13:21Z – 2026-12-22T09:41:29Z (docker 的日志跟着容器走, 这个容器 11-29 建的, 中间停过又起过, 所以比「启动 12-14」早)。
版本过期的提示 (`WRN`, 每天 1 条) 共 15 条, 最早 12-04, 最近 12-22。metrics (12-14 启动以来的累计): 请求 3638 次, 出错 7 次; 响应 200 / 304 / 404 / 405 / 429 / 503 = 1331 / 1025 / 1162 / 104 / 7 / 2; 注册成功 35 次、失败 1 次。

### 改了什么

- `deploy/container/compose.tunnel.yml`: 镜像一行 `2026.11.2@sha256:55c7e3e8…3af6` → `2026.12.2@sha256:1984c699…87e4`; 文件头注释那一行的查询日期改成 2026-12-22, 并补一行写明 TLS 1.3 的要求与上一个版本 (回退用)。别的都没有动。提交 `0d19060` (带 `[skip ci]`; 这个文件在部署路径过滤里)。
- `tests/test_deploy_public_tunnel.py` **没有改**: 它钉的是镜像引用的写法 (`cloudflare/cloudflared:<年>.<月>.<n>@sha256:<64 位>`), 没有钉具体的版本号或摘要。84 条全过。
- 仓里别处提到 `2026.11.2` 的两处 (`docs/plans/P3_4_tunnel_drill.md` 第 102 行、`docs/plans/P3_5_cap_killswitch_drill.md` 第 5.1 节「现状」) 是当时的记录与方案, 没有改, 留给收尾。

## 判据 (预登记: 写于升级之前; 逐字取自协调方的任务说明)

| 号 | 判据 |
|---|---|
| C1 | 连接器容器在运行，镜像摘要是目标摘要，重启计数 0 |
| C2 | 与 Cloudflare 的连接都注册上了（数目与升级前相同），之后 10 分钟没有反复重连、没有重启 |
| C3 | 公开站经 Cloudflare：首页 200、健康检查 200、HSTS 在、`/openapi.json` 是 404；经隧道的另一个主机名同样可达（记录里写成 `<内部域名>`） |
| C4 | 两个站的容器没有动过（镜像、启动时间、重启计数与升级前相同）；巡检定时器在跑 |
| C5 | 隔离探测 PASS。不通过只报告，不停连接器 |
| C6 | 日志里不再有版本过期的提示 |

失败怎么办 (协调方的指示, 逐字): 连接器是公开站唯一的入口。重建之后 3 分钟内公开站从外面仍不可达，或连接器反复重启：**不用等我，立刻换回旧的版本和摘要重建**（compose 文件恢复成升级前的内容），确认公开站恢复，然后停下报告。
换回之后仍不恢复：停下立刻报告，写清楚现在的状态。C5 不过、或 C2 / C6 有疑点但站点可达：不回退，停下报告。

### 升级前定下的做法 (也是预登记的一部分)

- **升级整段在虚拟机里跑** (`connector/conn_upgrade.vm.sh`, 用 `nohup` 放后台, 输出写虚拟机的 `/tmp/conn_up/run.log`), 本机会话断了也不会停在半路。步骤: 核对两份 compose 文件的 sha256 → 渲染检查 → `docker compose -f - up -d < new.yml` → 等。
- **装到虚拟机上的 compose 文件**: `new.yml` = `git show origin/main:deploy/container/compose.tunnel.yml` (推送之后取), `old.yml` = `git show aa2cc88:deploy/container/compose.tunnel.yml` (升级前线上用的那一版)。两份都经 `tee` 原样送进虚拟机的 `/tmp/conn_up/`, 在虚拟机里算 sha256, 与本机算的比; 不同就什么都不做。用完删掉。
- **自动回退写在脚本里** (对应上面「不用等我」; 条件照协调方的原话, 不比它更严): 成功 = 连接器 `running`、重启计数 0、从虚拟机经 Cloudflare 访问 `https://sdtm.bojiang.org/api/health` 连续 5 次 200。
  回退 = 重建之后 180 秒内没有达成, 或者重启计数 >= 3 → 用 `old.yml` 重建, 再等 180 秒确认恢复; 结果写成 `RESULT=upgraded / rolled_back / rollback_failed`。
  注册上的连接数 (日志里的注册记录、metrics 的 `ha_connections`) 只打印, **不参与回退的判断**: 连接数不够或日志措辞变了而站点可达, 属于「C2 有疑点但站点可达」, 按指示不回退、停下报告。
  「从外面」在脚本里用的是从虚拟机出去再经 Cloudflare 回来 (同样要过隧道); 本机另有一条每秒一次的探测 (见下), 两者对不上时以本机的为准、停下报告。
- **打不开的时长**: 本机每秒一次从外面探 `https://sdtm.bojiang.org/api/health` 与隧道上另一个主机名的 `/api/health` (`connector/conn_probe_ext.sh` → `probe_ext.log`), 重建前开始、重建后继续到 12 分钟以上; 时长 = 最后一个 200 到恢复 200 之间, 给区间。`/api/health` 不计入应用的限流。
- **C2 的「数目与升级前相同」**: 升级前是 4 条 (metrics `ha_connections`)。「之后 10 分钟」: 重建后满 10 分钟再取一次 `conn_state.sh` —— 注册记录仍是 4 条、`Lost connection` / `Retrying connection` / `Unregistered` 都是 0、启动时间没有变、重启计数 0、`ha_connections` 4。
- **C3 的另一个主机名**: 协调方没有给出它是什么; 我按「内部域名下与公开站同名的主机」试了一个, 它经 Cloudflare 返回首页 200、健康检查 200、带 HSTS。它是不是走同一条隧道, 用升级时的探测来判: 连接器重建的那几秒它与主站同时打不开、同时恢复 = 同一条隧道。对不上就写明并报告。
- **C6 的读法**: 版本过期的提示是每天一条 (旧日志里从启动到第一条隔了约一天)。升级后当场能看到的只是「新日志里 0 条」和「新版本就是发布页上最新的正式版」; 「不再出现」要到明天这个时候才能真正确认。当场只报这两样, 并写明这一点。
- **C4 / C5**: 升级前后各取一份 `p3_stageC_snapshot.sh` 快照做机械 diff (预期只有 cloudflared 镜像数变化); 隔离探测用第一段的 `iso_probe.sh` (隔离侧 + 对照侧 + `judge`)。

## 测试与推送 (14:10Z – 14:29Z; 升级之前)

- 连接器的提交 `0d19060` 上: `tests/test_deploy_public_tunnel.py` 84 passed; 本机全量 pytest `4112 passed`, 跳过 0 (`connector/pytest_local_0d19060.txt`);
  没有本机数据的干净克隆 (头提交 `0d19060`, 没有 `data/study`、`data/chroma`、`.env`) 里跑 CI 同款命令 `4053 passed, 59 skipped`, 0 failed (`connector/pytest_cleanclone_0d19060.txt`; 那一轮的退出码没有取到 —— 输出里是空值, 依据只有汇总行)。
- 第一段上线记录的独立核对 (规则 D; `verifier`, 三轮: PASS 有条件 → 再改 → 最后确认 PASS) 与更正: 见 `DEPLOY.md` 文末「独立核对与更正」与 `REVIEW_record.md`。核对通过之后才推送。
  更正用的是追加提交 (`6b328c1`、`5a4ed16`、`fcd9ba0`), 没有改写之前的本地提交 —— 与任务说明的字面 (「改写未推送的本地提交」) 不同, 原因写在那一节里。
- 推送前检查 (`origin/main..HEAD` = 9 个提交: 第一段的 5 个记录提交 + 连接器的 1 个 + 更正的 3 个; 都带 `[skip ci]`):
  `p3_ui_byok_merge_prepush_scan.py` 拦截项 **6** —— 正是协调方已放行的那 6 处 (3 份 CI 原始日志各 2 处 `…@github.com`), 别的拦截项 0, 密钥 / JWT / 口令形状 0 (`connector/prepush_scan_seg2.txt`);
  `prepush_extra_scan.py` 拦截项 0 (study 4 个题集 0 / 0 / 0 / 0, 内部域名 0, ssh 主机词 0; `connector/prepush_extra_scan_seg2.txt`); 全仓 oidscan CLEAN (2043 个文件)。
  部署路径相对线上镜像的提交 `aa2cc88` 只差 `deploy/container/compose.tunnel.yml` 一个文件 (5 行)。
- **14:27:02Z** `git push origin main` (非强推): 两个远端都是 `aa2cc88..fcd9ba0`; `git ls-remote` 两边的 main 都是 `fcd9ba0fd02f2d6eee9a5fc9bd522d010f3766e4`。推送前最新运行 id 363; 推后 30 / 60 / 90 秒没有被触发的运行 (`connector/push_watch_seg2_out.txt`), 取消接口没有用到。
- 本文件与 `connector/` 不在这次推送里: 推送之后、升级之前在本地提交一次 (判据与做法因此可以按提交核查), 留给第三段的收尾推送。

## 升级 (14:29Z) —— 成功, 没有触发回退

- 判据与做法的预登记提交: `eddcaf8` (14:28:51Z), 早于重建 (14:29:28Z)。
- **装到虚拟机上的 compose 文件**: `new.yml` 取自 `git ls-remote` 核实过的远端头提交 `fcd9ba0` (`git show fcd9ba0:deploy/container/compose.tunnel.yml`), `old.yml` 取自 `aa2cc88`。经 `tee` 送进虚拟机的 `/tmp/conn_up/`, 在虚拟机里算的 sha256 与本机算的相同:
  `new.yml` `f587759d9199f48e4fbe78fd40e81f77ca4c0141594855c2e057ece90c098d9a` (2948 字节), `old.yml` `c06edabc00f27ef0831061ffd66a8f8e4248a6686ce59a0259ac05439af67132` (2723 字节); 升级脚本本身 (`conn_upgrade.vm.sh` 前面加一行参数) 也比过 sha256。脚本开头又各核了一遍才动手。用完 `/tmp/conn_up` 已删。
- 升级前最后一次日志存档 `connector/conn_1_just_before.txt` (14:29Z; 日志仍是 879 行, 与 14:07 那份只差 metrics 的请求计数)。C4 的基线 `snap_c0_before.txt`、`snap_c0_extra.txt`。
- 本机的外部探测先起来, 确认两个主机名都是 200, 再在虚拟机里用 `nohup` 启动升级脚本 (输出 `connector/conn_upgrade_run.log`):

| 时刻 (UTC) | 事 |
|---|---|
| 14:29:27 | 脚本开始: 两份文件的 sha256 相符, 渲染检查 36 行、`eyJ` 0 处、镜像引用 1 处; 升级前连接器 `running r0`、`ha_connections 4`、外部健康检查 200 |
| 14:29:28.387 | `docker compose -f - up -d < new.yml` |
| 14:29:28.941 | 返回 rc 0: `Recreate` → `Recreated` → `Starting` → `Started` (约 0.55 秒) |
| 14:29:28.829 | 新容器的启动时间 (id `37473e88b0c4` → `5f30a3a8523c`) |
| 14:29:29 – 14:29:31 | 4 条 `Registered tunnel connection` (connIndex 0 – 3, 都是 `protocol=http2`; 接入点 `nrt07` / `nrt10` / `nrt17` / `nrt10`) —— 启动后约 **1 – 3 秒** |
| 14:29:33.6 – 14:29:42.2 | 脚本连续 5 次 (含 14:29:29.97 那一次) 看到 `running r0` + 外部健康检查 200 → `RESULT=upgraded`。回退分支没有走到 |

### 打不开的时长 (`connector/conn_probe_ext.sh` → `probe_ext.log`; 本机经 Cloudflare, 每秒一轮, 间隔中位 1.02 秒)

| 主机名 | 最后一个 200 | 非 200 的样本 | 恢复 200 | 时长 |
|---|---|---|---|---|
| `sdtm.bojiang.org` | 14:29:27.915 | **1 个**: 14:29:28.938 (530) | 14:29:29.960 | **不超过约 2.0 秒** (只有 1 个样本失败; 样本能证明的范围是 0 – 2.0 秒) |
| `<内部域名>` 下的另一个主机名 | 14:29:26.872 | **2 个**: 14:29:27.915 (502, 请求发出后连接器正好被停)、14:29:28.938 (530) | 14:29:29.960 | **约 1.0 – 3.1 秒** |

- 预计约 10 秒, 实际比预计短得多: 重建本身 0.55 秒, 新版本 1 – 3 秒内就注册上了连接。
- 探测共存下 929 个样本 (14:29:13.668 – 14:44:58.431, 重建之后约 15 分半): 主站 928 个 200 + 那 1 个 530; 另一个主机名 927 个 200 + 那 2 个。**14:29:30 之后的 912 个样本两个主机名都是 200**, 没有 429 / 403。
  (探测实际跑了 960 秒; 最后十几秒的样本没有存下来 —— 我在它结束前给日志文件排了一次序, 之后写的几行丢了。)
- 虚拟机里脚本自己看的外部健康检查 (从虚拟机出去再经 Cloudflare 回来) 5 次都是 200, 没有抓到那一秒。

### 判据逐条 (原始输出: `connector/conn_2_after.txt` 14:30Z、`conn_3_after_10min.txt` 14:40:05Z、`c3_out.txt`、`snap_c1_*.txt`、`iso_*.json` / `iso_judge.txt`)

| 号 | 结果 |
|---|---|
| C1 | **过**。容器 `running`; 镜像 `cloudflare/cloudflared:2026.12.2@sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4`, 镜像 id 就是这个摘要 (= 目标摘要); 进程自报 `version="2026.12.2"` (metrics `build_info`, go1.27.5); 重启计数 0, 没有 OOM。加固项与升级前逐项相同 (`10.201.8.2`、只读根、`cap_drop=[ALL]`、`65532:65532`、没有端口、256 MB、`unless-stopped`、唯一挂载是只读的 token 文件、环境变量名 7 个相同); `docker inspect` (256 行) 与日志里 `eyJ` 都是 0 处 |
| C2 | **过**。注册上 **4 条** (= 升级前的 4 条; metrics `ha_connections 4`、`tunnel_register_success 4`、没有 `register_fail`)。重建后 10 分 36 秒 (14:40:05Z) 再取: 日志仍是 47 行、最后一行停在 14:29:39 (10 分钟里一行都没有增加); `Lost connection` / `Retrying connection` / `Unregistered` / `Connection terminated` / `ERR` 都是 0 条; 启动时间没有变, 重启计数 0; `ha_connections` 仍是 4; `request_errors 0` (期间经隧道 1266 个请求, 大部分是我的探测) |
| C3 | **过**。公开站经 Cloudflare (14:30:25Z): 首页 200、健康检查 200、`/openapi.json` 404、HSTS `max-age=31536000`。`<内部域名>` 下的另一个主机名: 首页 200、健康检查 200、`/openapi.json` 404、HSTS 相同。**它走的是同一条隧道** —— 重建的那一两秒它与主站同时打不开 (同一轮探测都是 530)、同时恢复。这个主机名是我按「内部域名下与公开站同名」猜的, 协调方没有给; 如果协调方指的是别的主机名, 这一半要重看 |
| C4 | **过**。升级前后的快照机械 diff (`snap_c0_before.txt` 对 `snap_c1_after.txt`) 只有连接器那一行的镜像标签不同; 补充快照只有连接器的 id / 镜像 / 启动时间不同。私有 api / ui、公开容器的镜像 (`aa2cc88`)、启动时间 (13:49:22Z / 13:49:32Z / 13:50:29Z)、重启计数 0 与升级前相同; 两份 env 文件的大小 / 修改时间 / 行数、两个数据根、token 文件的属性 (只 stat) 没有变。巡检定时器 `active` / `enabled`, 升级之后照常每分钟触发 (14:30、14:40 各看到一次「上次触发」是当前这一分钟), 近 1 小时成功 60 次、失败 0、`reload failed` 0; 隔离表 5 条 drop; 公开网络成员 2; 容器总数 29 / 运行中 29 |
| C5 | **过**。隔离探测 (`iso_probe.sh`; 隔离侧 = 公开网络里的一次性容器, 对照侧 = 虚拟机本机) → `iso_judge.txt`: **结论 PASS** (退出码 0; 11 项 PASS + 结论行, 0 项 FAIL) |
| C6 | **当场能确认的两样都成立, 「不再出现」要到明天才能确认**。新日志 47 行里版本过期的提示 0 条 (`outdated` 0); 新版本 `2026.12.2` 就是官方发布页上最新的正式版 (升级前的提示里建议的最新版本也是它)。但这个提示是每天一条 (旧日志里从启动到第一条隔了约一天), 所以「0 条」现在还不能说明它不会再出现; 明天 14:30Z 之后数一次新日志里的 `outdated` 才算数。按协调方的指示记为「C6 有疑点但站点可达」的那一类: 不回退, 报告 |

日志里的告警: `WRN` 1 条 = `No ingress rules were defined`(启动时 1 条, 升级前每次启动也有; 路由在 Cloudflare 后台, 随后 1 条 `Updated to new configuration` 收到了后台下发的配置)。`ERR` 0 条。没有 QUIC 拨号 (固定 http2 仍然生效: `Initial protocol http2` 1 条)。
新版本多出来的行为 (读源码时预计的): 启动自检、协商出的 TLS 算法会进日志 —— 我只数了固定措辞, 没有带回原始行, 所以协商出的 TLS 版本没有直接看到; 4 条连接都注册上了, 而新版本只接受 TLS 1.3, 由此推得是 TLS 1.3。

## 新旧版本与回滚办法

| | 版本 | 镜像摘要 (多架构索引) | 容器 id |
|---|---|---|---|
| 升级前 | `2026.11.2` | `sha256:55c7e3e8d89d5e8d20b75a82f3602cbf98e06db406e73e282073cfdc5a9a3af6` | `37473e88b0c4` (已随重建删除) |
| 升级后 | `2026.12.2` | `sha256:1984c699f48667554b8249e4f4953bf3d217ec20a9f6974a3770fb79712087e4` | `5f30a3a8523c` |

- **换回旧版本**: `git show aa2cc88:deploy/container/compose.tunnel.yml | VM "docker compose -f - up -d"` (旧镜像还在虚拟机里, 没有删; 按这次的实测约 1 – 3 秒打不开)。换回之后仓库里的文件会比虚拟机上跑着的新, 要么同时把 `0d19060` 的改动改回去, 要么写明。由协调方决定。
- 只下线连接器 (= 公开站对外下线): `docker stop sdtm-rag-public-cloudflared`; 再上线 `docker start`。
- 这次没有回退, 脚本里的回退分支没有实际跑过 (只有 `DRY=1` 预检走过它之前的部分)。

## 与任务说明不一致的地方

1. **记录的更正用的是追加提交, 没有改写未推送的本地提交** (任务说明的字面是「改写」)。原因: 之前的提交号 (`5e4f558` 等) 被 `DEPLOY.md` 当作「判据写在开跑之前」的凭据引用, 核对者也是按提交时间核的先后; 改写会让这些凭据失效。推送之前记录已经改对, 效果相同。
2. **独立核对走了三轮**: 第一轮 PASS 有条件 (2 处不符 + 11 处措辞) → 我的更正里又写错 3 处 → 再改 → 最后确认 PASS。最后确认之后我照它的建议又改了三处措辞, 那三处没有再送核。
3. **任务没有点名的只读动作** (都没有改任何东西):
   - 对 token 文件和它的目录做了 `stat` (只看权限、属主、大小, 没有读内容) —— 先例的预检里有这一项。
   - 进连接器的网络命名空间读了它绑在回环上的 metrics (只取计数) —— 写法出自任务点名的 `p3_week1_connector_and_host.sh`。
   - 在公开网络里起了一次性容器, 向 Cloudflare 接入点和 `api.cftunnel.com` 各做了 TLS 握手 (不发请求), 用来查新版本的两处变化。
   - 用新旧两个镜像各起了不联网、不带 token 的一次性容器看 `--version` 与 help。
   - 探测了一个自己猜的 `<内部域名>` 下的主机名 (DNS + 几次 GET, 之后是每秒一次的健康检查)。
   - 读了 cloudflared 在 GitHub 上的发布说明、6 个提交的 diff 和 5 个源码文件 (公开内容)。
4. **干净克隆那一轮 pytest 的退出码没有取到** (输出里是空值), 依据只有汇总行 `4053 passed, 59 skipped`、0 failed。
5. **回退条件在初稿写完之后、预登记提交之前改过一次**: 初稿是「4 条注册 + 外部 200」才算成功, 比协调方的规则严 (会把「连接数不够但站点可达」误回退); 改成了「running、重启 0、外部连续 5 次 200」, 注册数只打印。预登记提交 `eddcaf8` 里就是改过的版本, 升级用的也是它。
6. **C3 的另一个主机名是猜的** (见 C3)。
7. **C6 当场只能证明两点** (见 C6)。
8. **外部探测最后十几秒的样本丢了** (见上)。
9. 升级脚本把两份 compose 文件放在虚拟机的 `/tmp/conn_up/` (所有人可写的目录下的固定路径), 先核 sha256 再用 —— 核对与使用之间文件理论上可以被同机的别的用户换掉。这台虚拟机只有部署这一个登录用户, 而且能换文件的人本来就能直接用 docker, 所以这次没有实际风险; 下次用时改成 `mktemp -d` 建的私有目录, 并把文件读进变量、同一份内容既算摘要又喂给 compose。

## 发现 (只汇报, 没有改)

1. **新版本多了一个潜在的出站依赖 `api.cftunnel.com:443`** (「启动时引导」, 现在对我们是关的, 由 Cloudflare 灰度打开; 打开后连接器下一次启动时会先访问它)。现在从公开网络到它是通的, 但隔离探测的外网目标清单里没有它, 没有闸钉住。建议把它加进工作流的 `ISOLATION_EGRESS` 与演练方案第 3 步的清单。
2. **`2026.12.2` 起连接器只接受 TLS 1.3**: 这条网络路径上现在没问题; 以后如果在虚拟机与外网之间加了会降级或拦截 TLS 的设备, 连接器会连不上。
3. 升级前的日志 (11-29 – 12-22) 里 `Connection terminated` / `Serve tunnel error` / `Retrying connection` 几乎每天都有几条 (12-03 最多, 约 40 次重连), `Unable to reach the origin service` 12 条都在 12-22 (当天公开实例重启了三次: 演练两次、部署一次)。这是旧版本三周里的情况, 汇总在 `connector/conn_0_before.txt`; 新版本要过几天才有可比的数。
4. 版本过期的提示每天一条, 目前没有人盯; 这次是三周后才处理。可以在周期性的线上统计里加一项「连接器日志里 `outdated` 的条数与它建议的版本」。

## 小结 (规则 C)

- **保留下来的做法**: 升级整段放在虚拟机里用 `nohup` 跑, 回退写在脚本里, 条件照协调方的原话、不比它严; 先 `DRY=1` 把重建之前的部分走通; 装上去的文件取自 `ls-remote` 核实过的远端提交并两头比 sha256; 外部探测先起来、确认在写再动手;
  发布说明不只看摘要, 把会碰到我们的三处变化 (TLS 1.3、启动时引导、token 解析) 追到提交的 diff, 再从公开网络里实际握手验证; 用到的每个参数在新旧源码里逐项比定义; 「之后 10 分钟」等满了再取第二份状态; 当场证明不了的 (C6) 照实写成没证明。
- **必须补上的缺口**: ① 「当场看了一眼」的命令输出要落盘 (第一段的核对里一批「无出处」就是这样来的; 这一段的扫描输出、C3 的输出都存了)。② 记录写完先送核再汇报 (第一段是报出去之后才核的, 中断时长要更正)。③ 我更正记录时又写错了 3 处 (写了一个还没到的时刻、补了一条没核实的理由、漏改一句过时的话) —— 更正和初稿一样要对着证据写。
  ④ 隔离探测的外网目标清单没有覆盖 `api.cftunnel.com:443`。⑤ 连接器版本过期没有人盯。⑥ 脚本里用了 `/tmp` 下的固定路径 (上面第 9 条)。⑦ 干净克隆那一轮没有取到退出码 (子 shell 里拿 `PIPESTATUS` 的写法不对), 下次直接把 pytest 的退出码写进文件。⑧ 给还在被写的日志文件排序, 丢了最后十几秒的样本。
- **关键决策复盘**: (1) 定 `2026.12.2` 而不是早一个版本: 它是发布页上最新的正式版 (发布 5 天), 也是连接器自己提示的建议版本; 它带一条 Breaking Change (TLS 1.3), 先从公开网络握手验证过再升。(2) 回退条件按「站点可达」而不是「连接数」: 连接数不够属于报告的事, 不该让一个能用的升级自动多断一次。(3) 更正用追加提交而不是改写: 保住提交时间这条先后凭据。(4) 另一个主机名没有等协调方给, 先按猜的验了并写明是猜的: 它不挡升级, 只影响 C3 的一半。

## 结束状态 (14:46Z)

- 连接器: `cloudflare/cloudflared:2026.12.2@sha256:1984c699…87e4`, 运行中, 4 条 http2 连接, 启动 2026-12-22T14:29:28Z, 重启计数 0。旧镜像 `2026.11.2` 还在虚拟机里。
- 两个站没有动: 私有 api / ui 与公开站仍是 `aa2cc88`, 启动时间与重启计数不变。env 文件、隔离规则、巡检、token 文件没有动。变量 `SDTM_RAG_PUBLIC_DEPLOY` 没有动。没有派发任何工作流 (最新运行仍是 363)。没有调用 Cloudflare 的任何接口。
- 两个远端的 main = `fcd9ba0` (含第一段的上线记录、独立核对与更正、连接器的版本改动)。本地 main 另有连接器升级的记录提交 (本文件与 `connector/`), **没有推送**, 留给第三段的收尾推送。
- 虚拟机里的临时文件 (`/tmp/conn_up`、探测脚本) 已删; 没有残留的一次性容器 (容器总数 29 / 运行中 29, 与升级前相同)。
- 没有做的 (等协调方的下一条消息): C6 明天的复查; 收尾文档 (`docs/PROGRESS.md`、`CLAUDE.md`、看板) 与推送; 重新抽检; 去掉「未验证」标记; 两处方案文档里的旧版本号。

## 复跑命令

```sh
cd <本仓根>; D=.work/13_retrieval_gaps/evidence/deploy; E=$D/connector
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
VM()  { ssh <mini 主机> "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- $*"; }
VMS < $E/conn_state.sh                      # 只读: 连接器状态 + 日志汇总 + metrics 计数 (C1 / C2 / C6; 明天复查 C6 也用它, 看「版本过期提示里出现的版本号」那一行)
VMS < $E/conn_prepull.sh                    # 拉镜像 + 参数核对 + 两处出站握手 (会拉镜像)
OTHER_HOST=<另一个主机名> sh $E/conn_probe_ext.sh 960 > probe_ext.log &      # 外部探测
VM "mkdir -p /tmp/conn_up"; git show <远端头提交>:deploy/container/compose.tunnel.yml | VM "tee /tmp/conn_up/new.yml" > /dev/null; git show <旧提交>:deploy/container/compose.tunnel.yml | VM "tee /tmp/conn_up/old.yml" > /dev/null
{ echo "NEW_SHA=<…> OLD_SHA=<…> NEW_DIGEST=<…> OLD_DIGEST=<…>"; cat $E/conn_upgrade.vm.sh; } | VM "tee /tmp/conn_up/run.sh" > /dev/null     # 前面加 DRY=1 只预检
echo 'nohup setsid bash /tmp/conn_up/run.sh > /tmp/conn_up/run.log 2>&1 < /dev/null & disown' | VMS      # —— 会重建连接器 (需要同意) ——
VMS < .work/10_split_and_public/evidence/checkpoints/p3_stageC_snapshot.sh; VMS < $D/snap_extra.sh       # C4 的快照
# C5: 见 DEPLOY.md「复跑命令」的 iso 一行;  C3: curl 首页 / 健康检查 / openapi.json / 响应头
```

## 未推送提交的推送前扫描 (给第三段的收尾推送用; 本段没有推送它们)

对 `origin/main..HEAD` (连接器升级的记录提交) 预先跑了三项, 输出存 `connector/prepush_scan_seg3_preview.txt`、`prepush_extra_scan_seg3_preview.txt`、`oidscan_full_seg3_preview.txt`; 三项的拦截项都是 **0**: 主扫描 (3 个提交, 2335 行, 29 个文本文件, PNG 0 张) 各口径 0、密钥 / JWT / 口令形状 0; 题面 4 个 study 题集 0 / 0 / 0 / 0、内部域名 0、ssh 主机词 0; 全仓 oidscan CLEAN (2061 个文件)。(扫描之后又加了存这三份输出的这一个提交, 收尾推送前对最终范围再跑一遍。)
- 本文件 (`CONNECTOR.md`) **没有做独立核对** (规则 D 的缺口; 第一段的 `DEPLOY.md` 核过三轮)。原始输出都在 `connector/`, 可以机械复核。
