> 来源：协调方（bot）的开放记录 `rag_public_open_20261130.md`，2026-11-30 复制进仓库；收进仓库时删去了与本站无关的域名、内网与账户信息，其余内容未改动。

# 公开站对所有人开放的记录（2026-11-30）

执行人：协调方（bot），在主人的 Chrome（已登录 Cloudflare）里操作。
主人的同意：2026-11-30 待办项「rag 公开站接入 Cloudflare 隧道并对外开放」，问题「可以对所有人开放公开站吗（删掉只放行你本人的访问限制）？」→「可以，现在开放」。问题的说明里列了开放后仍存在的风险（公开容器以 root 运行、出站没有按域名白名单、重启后隔离顺序未实测、Haiku 5.5 抽检 4/5、两类检索缺口、日花费上限 5 美元）和撤回办法。
时间：2026-11-30 日本时间下午，晚于 17:00 之前一点（协调方没有记下具体分钟；以 Cloudflare 后台 Access 应用的删除时间为准）。

## 操作
Cloudflare Zero Trust → Access controls → Applications，删除应用 `sdtm`（主机名 `sdtm.bojiang.org`，策略 `sdtm owner only`）。只删了这个应用；它引用的策略 `sdtm owner only` 是否随之删除没有核对。同账户里另一个 Access 应用没动。隧道、路由、限速规则、跳转规则都没动。

## 开放前的核对（都在开放前一两天内做的，记录见各文件）
- 隧道这一层的验收：`p3_tunnel_validation_owner_scope.md`（访客 IP 传对、伪造被拒、两层限流、流式输出、真答题）。
- 新界面：主人 2026-11-29 审截图后回答「可以」。
- 自带 key 留存修正：部署前测试端口里新镜像 0/95、旧镜像 95/95（部署会话的 checkpoint `p3_ui_byok_deploy.md`）。
- 部署 run 225 后的核对：两站镜像 515074d、公开档、安全头、cookie、可信代理、限流、隔离判定 PASS、不带登录仍被 Access 挡住。
- 自带 key 冒烟：主人自己在页面上各试一次，2026-11-30 回答「做好了，都正常」（哪几家没有记录）。
- 免费题和额度用完的提示：2026-11-29 验过。

## 开放后立刻做的核对（不带任何登录状态，从本机经 Cloudflare）
| 项目 | 结果 |
|---|---|
| `GET /` | 200，`strict-transport-security: max-age=31536000` |
| `GET http://sdtm.bojiang.org/` | 301 → `https://sdtm.bojiang.org/` |
| `GET /api/info` | 200；tier = public；可选模型只有 `haiku-5-5`；免费 10/10；web_search = false |
| 访客 cookie | `sdtm_visitor`：`Path=/; Max-Age=31536000; HttpOnly; SameSite=Lax; Secure` |
| `/openapi.json`、`/docs` | 404、404 |
| `/api/health` | 200 |
| 带一条伪造 `CF-Connecting-IP` | 403（Cloudflare 边缘拒绝，到不了源站） |
| 带两条伪造 `CF-Connecting-IP` | 403（同上；这是开放前因为要 Access 凭据而没做的那一项，开放后补上） |
| 公开容器、连接器 | running / healthy，重启 0 |

## 没做到的
- 没有从另一个网络（如手机流量）真答一题。
- 开放的具体时间（分钟）没有记下。
