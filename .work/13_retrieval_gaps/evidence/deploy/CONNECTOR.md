# 上线第二段: 公开站连接器 (cloudflared) 升级 2026.11.2 → 2026.12.2 (2026-12-22)

时间戳是 UTC。做法照 `.work/10_split_and_public/evidence/checkpoints/p3_step6_connector.md` (上一次动连接器) 与 `docs/plans/P3_5_cap_killswitch_drill.md` 第 5.1 节。
原始输出与脚本在同目录的 `connector/`。主机名、Gitea 地址、隧道上的另一个主机名一律写成占位符。第一段的记录是同目录 `DEPLOY.md`。

## 授权

主人的话都是经协调方待办项转达的 (执行会话没有直接听到; 逐字):

- 2026-12-22 在「全站封顶与紧急开关演练」上, 对「连接器（cloudflared）版本过期，升级怎么安排？」回答「等检索修复上线那次一起做」。
- 2026-12-22 在「问答站检索修复与重新抽检」上, 对「检索修复上线吗？（合入并推到公开仓库，两个站各重启几秒，连接器升级另有约 10 秒中断）」回答「上线，同意后就开始」。

范围 (协调方的任务说明): 只升级连接器这一个容器。不碰两个站的容器、env 文件、隔离规则、巡检、隧道的 token 文件 (不读、不打印)。
协调方对第一段的裁定 (bot 受托代裁, 不是主人逐条裁定): 「与任务说明不一致的地方」10 条都接受; 3 份 CI 原始日志里 6 处「白名单外邮箱」放行、日志保持原样; 「关开关」的写法可以。

## 准备 (14:05Z – 14:30Z; 全部只读, 除了往虚拟机里拉了一个镜像)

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
