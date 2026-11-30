> 来源：协调方（bot）的验收记录 `rag_public_tunnel_validation_20261129.md`，2026-11-30 复制进仓库；收进仓库时删去了与本站无关的域名、内网与账户信息，其余内容未改动。

# 公开站隧道这一层的验收记录（2026-11-29，演练方案第 8 步）

执行人：协调方（bot），在主人的 Chrome 里以主人的 Access 身份操作；虚拟机一侧只读核对由协调方经 ssh 执行。
主人的同意：2026-11-29 待办项 12，问题「隧道这一层的验收，我现在用你的 Chrome 做可以吗？」→「可以，现在做」。
状态：全程在「只有主人能进」的状态下做（Access 应用 `sdtm`，策略 `sdtm owner only`）。

## 前置：后台四步（协调方在主人已登录的 Chrome 里做，主人选「你用我的 Chrome 替我点」）
- 限速规则 `api flood`：URI Path starts with `/api/`，按 IP，10 秒 50 次，Block 10 秒，Active。免费套餐只有这一条、只能按路径匹配（字段里没有主机名）。
- 重定向规则 `sdtm http to https`：Wildcard `http://sdtm.bojiang.org/*` → `https://sdtm.bojiang.org/${1}`，301，保留查询串。部署时后台提示该主机名尚未代理，选了「仍然部署」。
- Access 应用 `sdtm`（Self-hosted，`sdtm.bojiang.org`，会话 24 小时），新建专用策略 `sdtm owner only`（Allow，Include Emails = 主人 Cloudflare 账户的邮箱）。没有复用已有的 `owner email` 策略。Zero Trust 此前已开通。
- 隧道路由：Published application，`sdtm.bojiang.org` → `http://sdtm-rag-public-api:8000`；后台自动建了 CNAME 指向隧道。
- 加路由后立刻核对：不带登录状态从本机 curl 首页、`/api/info`、`/api/health` 都是 302 到 Access 登录页；`http://` 是 301 到 `https://`。主人的 Chrome 因已有 Cloudflare 身份直接进入，Access 身份信息里的邮箱是主人的，登录方式是 Cloudflare 账户。

## 验收结果
| 项目 | 结果 |
|---|---|
| 源站收到的头（网桥上抓包，只在虚拟机里汇总，不输出 IP） | 两次共 131 个请求：`Host: sdtm.bojiang.org`；`X-Forwarded-Proto: https`；`CF-Visitor: {"scheme":"https"}`；每个请求恰有 1 条 `CF-Connecting-IP`，值是公网地址，全程只有 1 个不同的值（IPv4）。另有 `Cf-Access-Authenticated-User-Email`（Access 加的）。 |
| 伪造 `CF-Connecting-IP`（浏览器 fetch 带 `203.0.113.9`） | Cloudflare 在边缘直接拒绝：403，页面标题「DNS points to prohibited IP」。请求没有到源站，抓包里没有出现伪造值。 |
| 带两条 `CF-Connecting-IP` 的 curl | **没有做**：需要从浏览器取出 Access 的登录 cookie，协调方不经手登录凭据。放开之后不需要 cookie 就能补测。 |
| 限额计数用的访客 IP | 今天的键是公网地址。库里另有一条 `ip:127.0.0.1`，日期 2026-11-26，是 3.3 试跑留下的旧数据。 |
| 档位与安全头 | `/api/info` tier = public，7 个键；HSTS `max-age=31536000`。 |
| 真答题 | 界面上问 1 题，答案正常、带来源；额度 10 → 9。公开站的 Anthropic key 第一次真实答题成功。 |
| 流式输出（`/api/ask_stream`） | 192 个数据块，首块 2.6 秒，末块 10.0 秒：逐段到达，没有被隧道（HTTP/2）憋住。 |
| 提问限额（5 个并发 `/api/ask`） | 200 × 3、429 × 2（应用返回「提问太频繁」）。 |
| 应用里的全局限流（80 个并发、每个请求带不同查询串） | 放行 20、应用拒绝 60。 |
| Cloudflare 限速规则（8 秒内每秒 15 个） | 前 4 秒：放行 20、应用拒绝 40；第 4 秒起整批被 Cloudflare 挡（429，「Access denied … used Cloudflare to restrict access」）。 |
| 公开站重启后连接器不用重启 | `docker restart sdtm-rag-public-api` 后 healthy；连接器没有重启；页面和 `/api/info` 立即恢复，额度计数保留。 |
| 花费 | 今天 6 道题共记 0.0167 美元；预留全部已结算。 |

## 发现
1. 按演练方案原样的脚本（80 个完全相同的 `GET /api/info`）第一次得到「放行 40 / 应用拒绝 40」，看上去像全局限流偏松。复现并量过了：同样的脚本再跑一次是「放行 51 / 应用拒绝 29」，整批用了 32 秒——浏览器对完全相同的地址是排队逐个发的，不是同时发；这 32 秒里额度按每秒 1 个补回来，20 + 约 31 正好是 51。80 个请求都到了源站、都走的 HTTP/2、响应头是 `no-store`（不是缓存，也不是合并；我最初写的「被浏览器合并或缓存」是推断，是错的）。给每个请求加不同的查询串后，80 个在约 2 秒内发完，结果是放行 20 / 应用拒绝 60。限流本身没有问题。**演练方案里那段脚本要改成带不同查询串的写法，否则测出来的不是突发上限。**
2. Cloudflare 的限速不是即时的：一次性并发 80 个（约 2 秒内完成）时它来不及反应，一个都没挡；持续灌几秒后才开始整批挡。瞬时的突发靠应用这一层（它是即时的）。
3. 伪造 `CF-Connecting-IP` 的行为比方案预期的更严：不是覆盖，是直接 403。

## 仍未验证
- 带两条 `CF-Connecting-IP` 的请求（见上）。
- 公开站容器换了地址之后连接器能否重新解析容器名：这次重启后地址没变（仍是 `10.201.8.128`），没有测到。
- 虚拟机 / docker 重启后「隔离规则先于容器装入」。
- 全局限流是不是按访客各算各的：由单测守着，线上没有用第二个出口验。
- 窄屏界面、首页文案等产品项不在这次范围。

## 验收之后补做的只读核对（2026-11-29）
- `/api/info` 的响应头：`cache-control: no-store`，`cf-cache-status: DYNAMIC`（不会被 Cloudflare 或浏览器缓存）。
- 同一个域名下另有若干经 Cloudflare 代理的站点，限速规则 `api flood` 对它们以 `/api/` 开头的路径同样生效。
- 全域开关（只看没改）：`Always Use HTTPS` **本来就是开着的**（不是这次开的；操作说明里写的是「不要打开」，实际早已打开，所以新建的那条跳转规则与它重复、无害）；全域 HSTS 没有启用；Managed Transforms 里 `Remove visitor IP headers` 关；`Pseudo IPv4` 的取值没有读到（源站收到的访客地址是正常的 IPv4 公网地址）。
- 公开站实际生效的限额：每位访客每天 10 道免费题；每个 IP 每天 50 道；全站用服务端 key 的花费每天硬上限 5 美元（其中 2 美元留给自带 key 请求的附带调用，免费题实际可用 3 美元）；每访客每分钟 6 题、突发 3；每 IP 每分钟 20 题、突发 6；每 IP 同时进行的提问最多 5 个。
- 计划（PLAN 3.4c、3.5）在「对所有人开放」之前还要求：产品化展示（主人审截图）和上线验收（外网冒烟含各服务商自带 key、额度耗尽、封顶、紧急开关；规则 A 抽检 25 题）。
