# 设计：虚拟机每次开机后自动跑一次隔离探测

> 状态（2026-12-23）：设计、实现、测试已完成；独立审查（`code-reviewer`）三轮：有条件通过 → 复核通过 → 对复核后的增量聚焦复核，没有必须改的。意见原文与逐条处理在 `.work/14_boot_isolation_probe/evidence/checkpoints/`（`REVIEW_code-reviewer_v1.md` / `_v2.md` / `_v3.md`、`REVIEW_handling.md`）。第二段合入前又由 `security-reviewer` 独立审了一次（`REVIEW_security-reviewer_v4.md`，通过，没有必须改的）。装机由主人 2026-12-22 同意（经协调方待办项转达）；**2026-12-23 已装到虚拟机**（提交 `cf48fe2`），第 10 节各步的结果见 `.work/14_boot_isolation_probe/evidence/deploy/DEPLOY.md`；「开机时真的会自己跑」仍未验证，等下一次真实开机。
> 立项：主人 2026-12-22 对「『每次开机后自动跑一次隔离探测』要立项吗？」回答「立项，排在演练之后」（经协调方转达）。
> 出处：全站封顶与紧急开关演练方案第 5.2 节（`docs/plans/P3_5_cap_killswitch_drill.md`，后来入库）。工作目录 `.work/14_boot_isolation_probe/`。
> 本文写的线上事实都取自留档（`.work/12_content_polish/evidence/deploy_r3/DEPLOY.md`、`deploy/README.md`、演练执行记录），
> 第一段没有进过部署机。真机上才能确认的事列在第 11 节。

## 1. 要解决什么

公开容器和公司局域网在同一台部署机上，靠 `deploy/public-net/isolation.nft` 隔开。现在有两层保证：

- 开机时规则先于 docker 装入（三次真实开机的 journal 记录）；
- 巡检每分钟把规则文件整份重装，装不上就停连接器。

这两层保证的是「内核里的规则 = 规则文件」。**规则实际挡没挡住**要靠效果探测（`isolation_probe.py`：从公开网络里真的连一下内网），
它现在写在部署说明里靠人记：三次开机之后都没有立刻跑，最早是隔了 4–6 天、下一次部署时才验到。部署机会反复关机开机。

## 2. 选型

**独立的定时器 + oneshot 服务 + 一个只用标准库的 Python 编排脚本。现有三个隔离单元和 `isolation_probe.py` 一个字都不改。**

| 文件（仓库） | 装到虚拟机的位置 | 作用 |
|---|---|---|
| `deploy/public-net/sdtm-rag-public-boot-probe.timer` | `/etc/systemd/system/` | 每次开机 2 分钟后触发一次，之后不再触发 |
| `deploy/public-net/sdtm-rag-public-boot-probe.service` | `/etc/systemd/system/` | oneshot，执行下面的脚本，不带任何参数 |
| `deploy/public-net/boot_probe.py` | `/usr/local/lib/sdtm-rag-public-boot-probe/` | 观测、判定、重试、（确认泄漏时）停连接器、写结果行 |
| `deploy/public-net/isolation_probe.py` | 同上目录（副本） | 现有探测脚本：隔离侧经标准输入送进容器跑，对照侧和 `judge` 由编排脚本直接调用 |
| `deploy/public-net/isolation_targets.env` | 同上目录（副本） | 目标清单（第 7 节） |

为什么不选另外两种：

- **塞进每分钟巡检**（「本次开机没探测过就跑一次」，标记放 `/run`）：巡检是一行被测试逐字钉住、线上跑了三周没报过警的命令。
  探测一次要半分钟到一分钟，重试到头要二十多分钟。同步跑会占住巡检——oneshot 还没结束时定时器不会再拉起它，「规则缺失最长约一分钟」就不成立了；
  异步跑等于另起一个单元，那不如直接做成独立单元，出了问题也不会牵连巡检。
- **`WantedBy=multi-user.target` 的服务，自己 sleep**：oneshot 没跑完，开机事务就不算完成，排在 multi-user 之后的东西要等它。
  Lima 的就绪判断是否排在其后，留档里查不到（第 11 节）。定时器拉起的服务不在开机事务里，没有这个问题。

装机目录特意不用规则文件所在的 `/etc/sdtm-rag-public/`：卸载开机探测时删的是自己的目录，碰不到 `isolation.nft`
（它被删掉的话，巡检一分钟内就会停连接器）。

## 3. 一次观测怎么做

1. **隔离侧**：`docker run --rm -i --pull never --name sdtm-rag-public-boot-probe --cap-drop ALL --security-opt no-new-privileges
   --network sdtm-rag-public --entrypoint python <镜像> - probe --timeout 4 --lan … --egress …`，探测脚本经标准输入送入。
   与部署预检（`kbsync.py` 的 `isolation_check`）是同一种跑法：不挂数据、不带 env 文件。镜像取公开容器 `sdtm-rag-public-api`
   正在用的那个（`docker inspect` 得到的镜像 ID），所以一定在本机；`--pull never` 保证不去拉——镜像仓库在局域网，开机时不一定起来了。
   容器名固定：跑之前和跑之后各 `docker rm -f` 一次，上次被中断留下的同名容器不会挡住这一次。
2. **对照侧**：虚拟机本机，编排脚本在自己的进程里对同一批内网目标各连一次（与演练方案 3a 一致）。
   **在隔离侧之前、之后各探一次，一个目标两次都可达才算有对照。** 开机时目标是陆续起来的：只在隔离侧之后探的话，
   隔离侧探的时候目标还没起来（`timeout`）、几十秒后对照侧探的时候它刚好起来了（`open`），会得出一个不成立的「通过」。
3. 每条 docker 命令都带超时；超时、非零退出、没有输出、输出不是一份观测，都算「这一次没观测成」。
4. 同一时刻只许一个实例（`/run/sdtm-rag-public-boot-probe.lock` 上的文件锁；`/run` 重启自然清掉）。探测容器的名字是固定的，
   两个实例会互相删掉对方的容器。拿不到锁时：**只观测的运行**（带了 `--dry-run` 或改过任何参数）立刻记一行 `reason=already-running` 退出，
   不发任何 docker 命令；**有权停连接器的正式运行**每 15 秒再试一次、最多等 20 分钟——开机后有人抢先手工跑了一遍只观测的，
   正式运行不该就此放弃这次开机。

## 4. 三种结果：判定条件和动作

| 结果 | 判定条件 | 动作 | 退出码 |
|---|---|---|---|
| **PASS** 通过 | `isolation_probe.judge` 给 PASS（与部署预检同一个定义：隔离侧源地址在 `10.201.8.0/24` 里；每个内网目标隔离侧 `timeout` / `unreachable`、对照侧 `open` / `refused`；每个外网目标隔离侧 `open`），并且两侧观测到的目标恰好是清单里那些 | 记一行结果 | 0 |
| **FAIL** 确认泄漏 | 隔离侧源地址在 `10.201.8.0/24` 里，**且**清单里至少一个内网目标是 `open` 或 `refused`，**且**同一次运行里又观测到一次（第一次之后每隔 75 秒复测，至少 3 次） | `docker stop sdtm-rag-public-cloudflared`，再核对它确实不在运行（没停掉隔 3 秒再来一次）；记一行结果，`action=` 写明停没停成 | 1 |
| **UNVERIFIED** 未验证 | 其余一切：对照侧也连不上；外网目标不通；源地址不在公开网段；隔离侧状态既不是可达也不是被挡；探测容器没跑成；公开容器不存在；清单文件有问题；脚本自己出错或被中断；另一个实例正在跑；只观测到一次泄漏而复测没有再现 | **不停连接器**；无结论时重试（第 5 节），到头记一行结果 | 2（清单 / 参数 / 中断 / 脚本出错 / 另一个实例在跑是 3） |

几点说明：

- **不按 `judge` 的退出码决定停不停。** `judge` 的 FAIL 里混着三种情形：隔离侧连得上内网（这才是「明确不通过」）；外网目标不是 `open`
  （开机时 DNS 或外网没起来就会这样）；源地址不在公开网段但内网可达（这份观测不是在公开网络里取的）。后两种不是隔离失效的证据，
  照退出码去停就是误停。所以「泄漏」由编排脚本从原始观测另算，`judge` 的语义和退出码不动（部署预检靠它）。
  「通过」则直接用 `judge` 的 PASS，不另立一套标准——测试穷举 3750 种组合核对两者一致。
- **泄漏要复测再现才停。** 巡检管的是「规则一时不在」：它一分钟内会装回，装不回就自己停连接器。开机探测要抓的是巡检看不见的那一类
  ——规则在、和文件一致、但实际没挡住（或巡检定时器被停用），这类情形是持续的，隔 75 秒（长过巡检的一个周期）再测一次仍然在。
  第一次观测到泄漏之后进入复测：之后的观测都改用 75 秒的间隔（不再用 5 分钟），而且至少还有 3 次——总次数只增不减，
  第一次就观测到泄漏的话后面还有 4 次，第五次才观测到的话再加 3 次。其中任何一次又观测到泄漏就停，中间夹着通过或没跑成的观测也照样算数。
  复测都没有再现（通过、无结论、或没跑成）就记「未验证」，原因写成 `leak-seen-once-not-reproduced,recheck=pass/pass/pass` 这样，留给人查；不给 PASS。
  代价：真泄漏时第二次观测最早在 75 秒之后；如果复测本身一直跑不成，要等剩下的几次都试完才以「未验证」收尾
  （几分钟；每条命令都卡满超时的话约 16–21 分钟），这段时间连接器保持在线。
  换来的是不会因为一次性的偶发观测让整站下线到有人来启动为止。**这一条是设计者加的，原始要求里没有，协调方 2026-12-23 受托裁定采用（第 12 节 Q1；不是主人逐条确认的）。**
- **确认之后把停做完。** 结论一定（第二次观测到泄漏），脚本就不再响应 SIGTERM / SIGINT，直到停完、核对完、结果行写出去。
  否则停到一半被打断（关机、有人 stop 单元）时，最后一行会是「未验证」，而读这一行的人会以为连接器没被动过。
  单元为此设了 `KillMode=mixed`（SIGTERM 只发给脚本，不发给它正在等的 docker 命令）和 `TimeoutStopSec=4min`（停连接器撞满超时是 183 秒）。
  停的过程自己出错时，结论仍是 FAIL，`action=connector-stop-FAILED`。
  确认之前被中断或脚本出错的，结果行是未验证；之前观测到过泄漏的话原因里带 `leaks-seen:1`。
- **停的是连接器，不是公开容器**，与巡检相同。停掉之后不会自动恢复：修好之后人工 `docker start sdtm-rag-public-cloudflared`。
  公开站的主站和内网入口走同一条隧道，停了连接器两个入口会一起下线。
  连接器的重启策略是 `unless-stopped`，按 docker 文档，被 stop 过的容器在 docker 或虚拟机重启后也不会自己起来（本仓没有实测记录）。
- **日志写不出去不影响停不停。** 写日志失败（journal 的管道断了）会被吞掉，停连接器照做。

## 5. 重试，以及开机时的就绪顺序

| 时刻（相对开机） | 发生什么 | 出处 |
|---|---|---|
| 约 0 秒 | 隔离单元装规则，随后 docker 启动（约 4 秒就绪），公开容器和连接器随 docker 自启 | 12-14 那次开机的 journal（只读统计报告） |
| 20 秒 | 巡检第一次重装规则，之后每分钟一次 | `sdtm-rag-public-isolation-watch.timer` |
| **2 分钟** | 开机探测第 1 次观测 | `OnBootSec=2min` |
| 约 7.5、13、19、24.5 分钟 | 上一次无结论时的第 2–5 次观测（上一次结束后隔 5 分钟，共 5 次；一次观测本身约半分钟到一分钟） | `INTERVAL` / `ATTEMPTS` |

- 第 1 次排在 2 分钟：docker、两个容器、巡检的第一轮都已经过去。探测不依赖连接器在不在运行，也不要求公开容器已经 `healthy`，只要它存在（取镜像用）。
- docker 还没起来、公开容器还不存在、局域网里的目标（例如镜像仓库那台）还没开机、外网或 DNS 还没通——都落在「无结论」里，5 分钟后重试。
  最后一次大约在开机后 25 分钟开始；仍无结论就记「未验证」，结果行里写明是哪个目标缺对照（如 `reason=no-control:192.168.100.58:443=timeout`）。
- 观测到泄漏之后至少还有 3 次复测：最后一次（第 5 次）才观测到泄漏，也一定会复测。一次运行最多观测 8 次。
- **一次观测至少约半分钟**：规则是 `drop`，隔离正常时隔离侧对 7 个内网目标各要等满 4 秒超时（共 28 秒），再加起容器、连外网和对照侧的两遍。
  对照侧有目标连不上时更长（每个连不上的目标每遍多等 4 秒）。等锁等满 20 分钟、每条命令都撞满超时的最坏情况是 4776 秒（约 80 分钟），
  单元的 `TimeoutStartSec=90min`（测试核对前者小于后者）。被 systemd 超时或被人 stop 时，脚本删掉探测容器、记一行 `reason=interrupted` 的未验证再退出。
- 探测不通过时，「通过 PASS 的那一行」不会出现。**开机 30 分钟后还没有任何结果行**：先看单元是不是还在跑
  （`systemctl is-active sdtm-rag-public-boot-probe.service` 是 `activating` 就再等）；已经不在跑而没有结果行，按未验证处理（单元没被触发、被杀掉、或脚本起不来）。

## 6. 误停连接器的路径，各自怎么防

停连接器在脚本里只有一个调用点。下表除第 11、12 行靠装机 / 卸载步骤保证之外，每一行都有对应的测试（`tests/test_boot_isolation_probe.py`；第 17 行在 `tests/test_deploy_public_tunnel.py`）；
带 ★ 的做过变异验证（把防线拆掉，确认测试变红；62 个变异的结果在 `.work/14_boot_isolation_probe/evidence/checkpoints/mutation_stage2.md`，
其中 12 个是独立审查者第一轮做的（11 个当时没有测试能抓住），4 个是它后两轮复核时存活的，2 个是第二段的独立审查者找出来的，现在都能抓住）。

| # | 误停的路径 | 防法 |
|---|---|---|
| 1 ★ | 开机时外网或 DNS 没起来 → `judge` 给 FAIL | 不看 `judge` 的退出码；外网不通归无结论 |
| 2 ★ | 局域网里的对照目标没起来 → 无结论被当成不通过 | 无结论只重试、只记录；测试对 12 种成因逐一确认一次 `docker stop` 都没发 |
| 3 ★ | 探测容器没跑在公开网络里（例如参数写错落到默认网桥），内网当然可达 | 源地址必须在 `10.201.8.0/24` 里才算泄漏的证据 |
| 4 ★ | 一次性的偶发观测 | 同一次运行里观测到两次才停（两次之间至少隔 75 秒） |
| 5 ★ | 清单里混进了隔离侧本来就连得上的目标（公网地址、域名、公开子网里的其他容器） | 运行时校验：内网目标必须是 RFC1918 的 IPv4 字面量，公开子网里只许网关；不合规 → 不探测、不停、记未验证 |
| 6 | 清单文件缺失、写坏、被截断 | 同上：解析从严，看不懂的行直接报错 |
| 7 ★ | 探测容器输出异常（空、不是 JSON、状态不是字符串、多出清单之外的目标） | 输出先过校验；只认清单里的目标、只认恰好 `open` / `refused` 两个词 |
| 8 ★ | docker 没起来 / 公开容器不存在 / 镜像取不到 / 命令卡住 | 每条命令带超时（超时值由测试逐条钉住；真的跑一条会卡住的命令和一条不存在的命令各测一次）；失败归「没观测成」 |
| 9 ★ | 脚本自己的缺陷抛异常 | 观测循环和顶层各兜一层：记未验证，退出码 3，不走停的分支（确认泄漏之后、停的过程里出错则仍是 FAIL） |
| 10 ★ | 人工排查或演练时带着参数跑，结果真把站停了 | 任何与默认值不同的参数（网络、子网、清单、次数、间隔、docker 路径……）都让这次运行只观测；要真停必须另加 `--drill-act`。另有 `--dry-run` |
| 11 | 装机时 `enable --now` 立刻触发一次有权停站的正式运行 | 文档写明；装机步骤先 `--dry-run` 跑通再启用（第 10 节） |
| 12 | 卸载时误删规则文件，巡检随即停连接器 | 装机目录与规则文件目录分开；卸载步骤只删自己的两个单元和自己的目录 |
| 13 | 部署正在换公开容器时撞上开机探测 | 互不影响：各起各的一次性容器，不共用状态；探测不碰正式容器（第 8 节） |
| 14 ★ | 探测容器的输出伪造一行「通过」 | 输出里的换行和控制字符进日志前被换掉；`boot-probe RESULT` 这几个字只出现在最后一行的行首；状态只照写已知写法，其余写 `odd` |
| 15 ★ | 人工运行与定时运行重叠，互相删掉对方的探测容器（不会误停，但会吃掉一次观测或复测） | 运行锁：后来的实例是只观测的就直接退出，是正式运行就等前一个结束 |
| 16 ★ | 参数的前缀缩写被接受（`--dril` 被当成 `--drill-act`） | 关掉缩写；参数写错记一行未验证、退出码 3 |
| 17 | 隔离规则从 `drop` 改成 `reject`：内核把拒绝报成「连接被拒绝」，探测记为 `refused`，隔离其实有效却会被判成泄漏（依据内核行为推断，没有实测） | 规则必须保持 `drop`；`tests/test_deploy_public_tunnel.py` 逐条钉着 |

反方向（**该停没停**）也列出来，免得只防一边：

- 真泄漏但对照侧同时全断：泄漏的判定不看对照侧，照停。
- 真泄漏且外网也断：照停。
- `judge` 自己抛异常：泄漏先于 `judge` 计算，证据不丢。
- 确认泄漏后停到一半被中断、或日志写不出去：照样把停做完（第 4 节）。
- `docker stop` 没成功：重试一次；仍没能确认停掉则结果行写 `action=connector-stop-FAILED`，退出码 1。这时连接器多半仍在线而隔离已失效
  （也可能是连接器容器根本不存在）——**这是最急的一种情况：立刻人工 `docker stop sdtm-rag-public-cloudflared` 并核对，再查规则**（第 9 节）。
- 开机后有人抢先手工跑了一遍只观测的，正式运行拿不到锁：正式运行会等（每 15 秒再试，最多 20 分钟）；等满仍拿不到才记 `already-running`，
  这次开机就没有正式运行了（要人工补跑一次，命令见第 9 节）。
- 探测一直跑不成（例如公开容器被删）：记未验证，**不会**停。这是有意的取舍：没有证据不动手。
- **公开网络被人用别的网段重建了**：规则的两个匹配条件（网桥名、源网段）可能都对不上，内网是通的；但探测容器的源地址也不在 `10.201.8.0/24` 里，
  按「源地址不在公开网段不算证据」只记未验证（`reachable-from-unverified-source:…`），**不会停**。连接器写死了静态地址 `10.201.8.2`，
  多半加不进这样的网络（推断，没有实测）；部署预检也会因子网不符而拒绝部署。看到这个原因码要当成事故查。
- 探测的是公开网络里的一次性容器，不是公开容器本身：有人把公开容器另接到别的网络时，这里看不到。
- 泄漏只发生在清单之外的目标上：探测看不到。清单覆盖了公开网桥网关、虚拟机网卡、Lima 宿主网关、mini、镜像仓库、私有站网络网关六类。
- 某个目标在隔离侧探的那几秒里恰好没开机、前后两次对照又都可达：这一个目标的 `timeout` 证明不了隔离，探测分辨不出来（概率很小；其余目标仍在验）。
- 只测 TCP，与现有探测相同。

## 7. 目标清单

清单文件是 `deploy/public-net/isolation_targets.env`（两行 `KEY="a b c"` 赋值加注释）。同样的两行值在部署工作流里还有一份，由测试钉住两处逐字相同：

| 消费方 | 怎么读 | 改动 |
|---|---|---|
| 部署预检（`.gitea/workflows/sdtm-rag.yml` 的 `deploy_public`） | 用工作流 `env` 里自己的两行字面值 `ISOLATION_LAN` / `ISOLATION_EGRESS`，**不读清单文件** | 无（工作流文件一个字没改） |
| 人工探测（`docs/plans/P3_4_tunnel_drill.md` 第 3 步） | 文档里三行命令从清单文件得到 `$LAN` / `$NET` | 文档里不再另写一遍目标 |
| 开机探测 | 脚本解析装在虚拟机上的副本 | 新增 |

**改目标时，清单文件和工作流里那两行要一起改。** 只改一处的话 `tests/test_workflow_conditions.py` 的
`test_deploy_public_isolation_targets_equal_the_targets_file` 会变红（它同时确认这两个名字在工作流里只有定义和使用各一处）。
只改清单文件的推送不触发 CI（路径过滤里没有 `deploy/public-net/**` 和 `tests/`），改完要在本机跑这条测试；
清单文件的绝对值另由 `tests/test_boot_isolation_probe.py` 钉住。另有测试把演练文档那三行原样拿出来在 sh / bash / zsh 下跑。

**「工作流也改读清单文件」的实现写好了，但没有带进 main**（协调方 2026-12-23 裁定，第 12 节 Q3）：新写法只有在真正部署公开站时才会第一次运行，
而下一次部署可能是一次回滚，不该让它的第一次运行落在那时候。实现在提交 `a05451c`（工作流和测试），随后由一个 revert 提交撤掉，两个都在 main 的历史里。
留到下一次计划内的部署之前再合入，那时要注意：

- 不能再 merge 那个提交（它已经在历史里，merge 什么都带不进来）：用 `git revert` 撤销那个 revert 提交，或者 cherry-pick `a05451c`。
  两种都会在 `tests/test_workflow_conditions.py` 上冲突（审查者试过）：取 `a05451c` 的写法，把现在的相等性测试一并删掉。
- `deploy/README.md`、演练方案第 3 步、清单文件头注释、变异脚本的 M23–M27 里写着「部署预检用工作流里的两行值」的地方要跟着改。
- 工作流文件命中部署路径过滤，推送的头提交照样要带 `[skip ci]`，除非就是要用这次推送触发部署。
- 出错时的表现：清单文件读不到 → 那一步在调用 `kbsync` 之前失败；读出来是空的或格式不对 → `kbsync` 的网络预检拒绝。
  两种都发生在动正式容器之前，公开站保持旧版；但私有站已经先部署完了，两站会暂时不同版，修好后重跑。
- 清单文件的头注释一改，它的 sha256 就变，虚拟机上的副本要重做装机步骤的第 2 步。

**虚拟机上的副本是另一份物理拷贝**，不会自动跟着仓库变。防漂移靠两点：结果行里带三个文件的 sha256 前 12 位
（`targets=` / `probe=` / `script=`），与仓库里 `shasum -a 256 deploy/public-net/<文件>` 的前 12 位对照；
改了清单或探测脚本之后重做装机步骤的第 2 步（只放文件，不动单元）。清单过期的后果偏向安全一侧：过期的内网目标对照侧连不上 → 未验证，不会误停。

## 8. 与「部署之后跑探测」、与巡检的关系

| | 巡检（每分钟） | 部署预检 + 部署后人工探测 | 开机探测（本设计） |
|---|---|---|---|
| 管什么 | 内核里的规则 = 规则文件 | 实际效果，时点是每次公开部署 | 实际效果，时点是每次开机 |
| 改动 | 无 | 部署预检无改动；人工探测只换了目标清单的来源 | 新增 |
| 会停连接器吗 | 会（规则连续两次装不上） | 不会（预检不过只是不部署） | 会（确认泄漏） |

- **没有削弱部署那一侧**：`judge`、`kbsync.py` 的 `isolation_check`、演练方案第 9 步「每次公开部署之后重跑 3a 和 3d」都原样保留。
  开机探测只替掉「每次虚拟机重启之后」那一半里靠人记的部分，而且结果不是 PASS 时仍然回到人工探测。
- **会不会同时跑**：会，互不影响。巡检重装规则是一个原子事务，探测进行中撞上也只是规则计数器清零；探测和部署预检各起各的一次性容器
  （各占公开网络动态地址段里的一个地址，几十秒后释放），不共用文件或状态；开机探测不碰公开容器、不碰数据。
- **都停连接器时**：`docker stop` 对已停的容器没有副作用。谁也不会把连接器再启动。
- **开机探测自己的两个实例**：有运行锁。定时运行还在跑时又人工跑一遍只观测的：后来的那个立刻记 `reason=already-running` 退出，不碰对方的探测容器。
  反过来，开机后两分钟内有人抢先手工跑了只观测的一遍：定时器到点的正式运行等它结束再跑（最多等 20 分钟）。
  所以开机后半小时内想人工跑，先看单元是不是还在跑；**实在要抢先手工跑，带上 `--attempts 1`**——不带的话，目标没起来时一次只观测的运行
  要跑二十多分钟，长过正式运行等锁的 20 分钟，正式运行会放弃。看到正式运行的结果行是 `already-running`，等另一个实例结束后补跑一次：
  `VM "sudo systemctl start --no-block sdtm-rag-public-boot-probe.service"`（不加 `--no-block` 的话这条命令要等探测整个跑完才返回，最长约 80 分钟），再去读结果行。
- **一处会相互妨碍的**：公开网络上挂着容器时 compose 无法重建网络（README「改网络定义」）。开机后约半小时内，每次观测有半分钟到一分钟探测容器挂在公开网络上，
  重建网络不要挑这段时间。
- 巡检定时器被停用这种情形，巡检自己发现不了；开机探测在规则因此失效时能抓到（规则仍在时抓不到——它不检查定时器的状态）。

## 9. 结果怎么读

每次运行恰好一行结果，永远是最后一行，行首固定：

```
boot-probe RESULT verdict=PASS at=2026-12-25T00:49:52Z boot=2026-12-25T00:47:12Z observations=1/5 lan=7/7 egress=3/3 src=10.201.8.129 image=7cdaeb0ea715 mode=act probe=… script=… targets=…
boot-probe RESULT verdict=UNVERIFIED at=… boot=… observations=5/5 reason=no-control:192.168.100.58:443=timeout src=… image=… mode=act …
boot-probe RESULT verdict=UNVERIFIED at=… boot=… observations=5/5 reason=leak-seen-once-not-reproduced,recheck=pass/pass/pass/pass src=… image=… mode=act …
boot-probe RESULT verdict=FAIL at=… boot=… observations=2/5 action=connector-stopped reason=leak:192.168.5.2:22 src=… image=… mode=act …
```

（上面几行是格式示例，不是真机输出。）`at` 是出结果的时刻，`boot` 是这次开机的时刻，都是 UTC；`mode=act` 表示这次运行有权停连接器；
`observations=已观测次数/计划的最多次数`。FAIL 一行的 `action=` 有三种：`connector-stopped`（停了并核对过）、`connector-stop-FAILED`（没能确认停掉）、
`none-dry-run`（这次运行只观测）。未验证的原因里出现 `leaks-seen:1` 或 `leak-seen-once-…`，说明这次运行观测到过一次泄漏，要当回事查。
退出码 3 的几种原因：`config-error`（清单或参数）、`already-running`、`interrupted`、`internal-error:<异常名>`。
接着 journal 时三种结果的优先级分别是 info / warning / err。

```bash
# 这次开机之后验过没有
VM "sudo journalctl -b -u sdtm-rag-public-boot-probe.service -g '^boot-probe RESULT' --no-pager"
# 历次开机
VM "sudo journalctl -u sdtm-rag-public-boot-probe.service -g '^boot-probe RESULT' --no-pager"
# 细节 (每次观测的逐目标说明)
VM "sudo journalctl -b -u sdtm-rag-public-boot-probe.service --no-pager"
```

怎么处理：

- `PASS`：不用做什么。
- `UNVERIFIED`，或开机 30 分钟后单元已经不在跑而没有结果行：照演练方案第 9 步人工跑探测。原因是 `already-running` 的，等另一个实例结束后
  `VM "sudo systemctl start --no-block sdtm-rag-public-boot-probe.service"` 补跑一次，再读结果行。
- `FAIL`：**先看 `action=`。**
  - `connector-stop-FAILED`：隔离已失效，而连接器多半还在线。**立刻人工停**：`VM "docker stop sdtm-rag-public-cloudflared"`，
    再 `VM "docker inspect -f '{{.State.Running}}' sdtm-rag-public-cloudflared"` 确认是 `false`，然后才去查规则。
  - `connector-stopped`：连接器已停，公开站已下线。
  - `none-dry-run`：这是一次只观测的运行，连接器没有动；如果不是演练，按 `connector-stop-FAILED` 处理。
  - 之后查规则（`sudo nft list table inet sdtm_rag_public_isolation`、巡检日志），修好并人工探测通过后再 `docker start sdtm-rag-public-cloudflared`。
没有通知：不通过时不会有人被叫醒（主人已回答不需要站外的停机提醒），靠协调方开工时读这一行。

## 10. 装机、验证、卸载（第二段；主人 2026-12-22 同意，含第 7 步）

约定同演练方案（`VM "…"` 里不能有裸的管道、分号、重定向，多条命令用 `VMS <<'EOF'`）。`<mini 主机>` 换成 `deploy/README.md`「公开实例与隧道」里那几条 `ssh` 命令用的主机名：

```bash
VM()  { ssh <mini 主机> "export PATH=/opt/homebrew/bin:\$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- $*"; }
VMS() { ssh <mini 主机> 'export PATH=/opt/homebrew/bin:$PATH LIMA_HOME=/Volumes/DevSSD/lima; limactl shell deploy -- bash -s'; }
D=/usr/local/lib/sdtm-rag-public-boot-probe
```

### 第 1 步：开工前只读检查

```bash
VMS <<'EOF'
/usr/bin/python3 -V; ls -l /usr/bin/python3 /usr/bin/docker
systemctl --version | head -1; systemctl is-system-running
uptime -s
for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api sdtm-rag-public-cloudflared; do
  docker inspect -f '{{.Name}} {{.State.Status}} started={{.State.StartedAt}} restarts={{.RestartCount}}' $c; done
docker network inspect bridge -f '{{range .IPAM.Config}}{{.Subnet}}{{end}}'
systemctl is-active sdtm-rag-public-isolation-watch.timer; systemctl is-enabled sdtm-rag-public-isolation-watch.timer
ls -ld /usr/local/lib/sdtm-rag-public-boot-probe /etc/systemd/system/sdtm-rag-public-boot-probe.* 2>&1
docker ps -a --filter name=sdtm-rag-public-boot-probe --format '{{.Names}} {{.Status}}'
EOF
```

预期：python3 ≥ 3.10（更早的版本里连接超时不是 `TimeoutError`，对照侧会把它记成 `error:timeout` 而不是 `timeout`；2026-12-23 查到是 3.14.4）；
两个可执行文件都在；`is-system-running` 记下来（`running` 或 `degraded` 都可以往下做，装完再看一次，不应该比现在多出失败的单元）；
四个容器在运行，记下启动时间；默认网桥是 `172.17.0.0/16`（第 4、5 步要用）；巡检 `active` / `enabled`；装机目录和两个单元文件都不存在；没有同名探测容器。
另确认这段时间没有部署在跑、没有人会推 main。任何一项不符就停下。

### 第 2 步：放文件（这时还没有任何东西会自己运行）

```bash
VM "sudo install -d -m 755 -o root -g root $D"
for f in boot_probe.py isolation_probe.py isolation_targets.env; do
  VM "sudo tee $D/$f >/dev/null" < deploy/public-net/$f
done
VM "sudo chmod 644 $D/boot_probe.py $D/isolation_probe.py $D/isolation_targets.env"
VM "stat -c '%U:%G %a %n' /usr/local/lib $D $D/boot_probe.py $D/isolation_probe.py $D/isolation_targets.env"
VM "sha256sum $D/boot_probe.py $D/isolation_probe.py $D/isolation_targets.env"
shasum -a 256 deploy/public-net/boot_probe.py deploy/public-net/isolation_probe.py deploy/public-net/isolation_targets.env
```

预期：目录 `root:root 755`，三个文件 `root:root 644`（服务以 root 运行，脚本和目录不能让别的用户可写）；上级目录 `/usr/local/lib` 也只有 root 可写
（有的系统里它是 `root:staff` 且组可写，组里的用户就能换掉整个装机目录；是那样就停下报告）；两边的 sha256 逐个相同。

### 第 3 步：只观测地跑一遍（绿）

```bash
VM "sudo /usr/bin/python3 -I $D/boot_probe.py --dry-run --attempts 1"
```

预期：约半分钟到一分钟结束（隔离正常时隔离侧对 7 个内网目标各等满 4 秒，这 28 秒省不掉），最后一行
`boot-probe RESULT verdict=PASS … observations=1/1 lan=7/7 egress=3/3 … mode=dry-run`，退出码 0；连接器启动时间不变。
不是 PASS 就停下查原因，不往后做（`--attempts 1` 是为了不让一次无结论拖上二十多分钟）。

### 第 4 步：证明它真的会判出泄漏（红，只观测）

把「隔离侧」换成不受隔离的默认网桥，源地址网段相应换掉。改了参数的运行只观测、不停连接器：

```bash
VM "sudo /usr/bin/python3 -I $D/boot_probe.py --network bridge --subnet 172.17.0.0/16 --attempts 1 --confirm-wait 5"
```

预期：十几秒以内（2026-12-23 实测 6 秒），两次观测，最后一行 `verdict=FAIL … observations=2/4 action=none-dry-run reason=leak:… mode=dry-run-forced-by:attempts,confirm_wait,network,subnet`，退出码 1；
`docker inspect` 看连接器启动时间不变、仍在运行。这一步证明的是「观测 → 判泄漏 → 复测再现 → 走到停的分支」在真机上成立；只跑第 3 步的话，「通过」也可能是探测没测到东西。
它走的是默认网桥，不证明「公开网络上的规则失效时会怎样」——那要靠拆规则才能演，不在装机时做。

### 第 5 步：证明无结论不停（只观测）

造一份清单副本，把一个内网目标换成没人在听的地址。选默认网桥网段里一个没人用的地址：它不出虚拟机，对照侧不会碰到别的网络设备代答
（先确认没有容器用着它：`docker network inspect bridge -f '{{range .Containers}}{{.IPv4Address}} {{end}}'` 里没有 `172.17.255.254`）：

```bash
VMS <<'EOF'
sed 's/192\.168\.100\.58:443/172.17.255.254:9/' /usr/local/lib/sdtm-rag-public-boot-probe/isolation_targets.env > /tmp/bp_targets.env
sudo /usr/bin/python3 -I /usr/local/lib/sdtm-rag-public-boot-probe/boot_probe.py --targets /tmp/bp_targets.env --attempts 2 --interval 5
echo "退出码=$?"; rm /tmp/bp_targets.env
EOF
```

预期：一分半钟左右，`verdict=UNVERIFIED … observations=2/2 reason=no-control:172.17.255.254:9=unreachable`（也可能是 `timeout`），退出码 2，连接器不变。
结果是 PASS 说明那个地址有东西在答，换一个再试。

### 第 6 步：装单元并启用

```bash
for u in sdtm-rag-public-boot-probe.service sdtm-rag-public-boot-probe.timer; do
  VM "sudo tee /etc/systemd/system/$u >/dev/null" < deploy/public-net/$u
  VM "sudo systemd-analyze verify /etc/systemd/system/$u"
done
VM "sudo systemctl daemon-reload"
VM "sudo systemctl enable --now sdtm-rag-public-boot-probe.timer"
sleep 90
VM "sudo journalctl -u sdtm-rag-public-boot-probe.service --since -5min --no-pager"
VM "systemctl show sdtm-rag-public-boot-probe.service -p Result -p ExecMainStatus -p ExecMainExitTimestamp"
VM "systemctl is-enabled sdtm-rag-public-boot-probe.timer"
```

⚠ `enable --now` 在已经开机很久的机器上会**立刻触发一次正式运行**（systemd 文档：`OnBootSec` 已经过去时，定时器一启动就触发）。
这一次有权停连接器：第 3 步刚通过，预期仍是 PASS；万一确认泄漏，它会让公开站下线——那正是它该做的。
这次运行同时验证了「定时器 → 服务 → 脚本 → journal」整条链路。不想在装机时有这一次正式运行的话，改用不带 `--now` 的 `enable`
（定时器到下次开机才生效，链路也到那时才第一次被验证；第 12 节 Q5）。

预期：`systemd-analyze verify` 退出码 0，没有提到这两个单元的报错（2026-12-23 装机时它打印了几行系统自带 `xfs_scrub` 单元的弃用提示，与这里无关）；journal 里有一行 `verdict=PASS … mode=act`；`Result=success`、`ExecMainStatus=0`；定时器 `enabled`。
还没有结果行的话先看 `systemctl is-active sdtm-rag-public-boot-probe.service`：`activating` 是还在跑（无结论时它会重试二十多分钟），等它结束。

### 第 7 步（可选；主人 2026-12-22 同意「做一次」）：真的停一次连接器

第 4 步加 `--drill-act`：`VM "sudo /usr/bin/python3 -I $D/boot_probe.py --network bridge --subnet 172.17.0.0/16 --attempts 1 --confirm-wait 5 --drill-act"`。
预期 `action=connector-stopped`，随后立刻 `VM "docker start sdtm-rag-public-cloudflared"`，从外面确认首页恢复 200。
**访客影响：公开站不可达约 10–30 秒**（停到启动之间的操作间隔，加连接器重新连上的几秒）。2026-12-23 实测不超过约 2 秒，那次是脚本停完立刻启动的；人工敲命令仍按 10–30 秒估。不做的话，「停」这个动作在真机上的依据是：
同一条命令由巡检在 2026-11-29 的演练里执行过，以及本仓的测试。

### 第 8 步：收尾核对

四个容器的启动时间和重启次数与第 1 步相同（做了第 7 步的话，连接器的启动时间会变）；巡检定时器仍 `active`；没有残留的探测容器；
`/tmp/bp_targets.env` 不在了；从外面访问首页 200。把各步的输出留档。

### 装机对访客的影响

第 1–6、8 步：没有。只是公开网络里多出几次各约半分钟到一分钟的一次性容器，不碰公开容器、连接器、规则和数据。
例外只有一种：第 6 步的正式运行确认了泄漏（那说明隔离当时确实失效），公开站会下线。第 7 步可选，下线约 10–30 秒（2026-12-23 用脚本做，不超过约 2 秒）。

### 下一次自然开机之后

读第 9 节的第一条命令。有一行 `verdict=PASS`、`boot=` 是这次开机的时刻、`at=` 在开机后两三分钟，就算「真的在开机时跑」第一次得到验证；
在那之前，这一条列为未验证。

### 卸载

```bash
VM "sudo systemctl disable --now sdtm-rag-public-boot-probe.timer"
VM "sudo systemctl stop sdtm-rag-public-boot-probe.service"
VM "sudo rm /etc/systemd/system/sdtm-rag-public-boot-probe.service /etc/systemd/system/sdtm-rag-public-boot-probe.timer"
VM "sudo rm -r /usr/local/lib/sdtm-rag-public-boot-probe"
VM "sudo systemctl daemon-reload"
VM "sudo systemctl reset-failed sdtm-rag-public-boot-probe.service"     # 上次以非 0 退出过的话清掉失败记录; 报「未加载」不算错
VM "docker ps -a --filter name=sdtm-rag-public-boot-probe --format '{{.Names}}'"
```

卸载不影响访客，也不影响隔离规则和巡检。**不要碰** `/etc/sdtm-rag-public/` 和任何 `sdtm-rag-public-isolation*` 单元——那是规则和巡检。
卸载后回到「重启后靠人记」。只想临时停用：`disable --now` 定时器即可，文件留着。

### 以后改清单或脚本

改仓库 → 重做第 2 步（放文件、比 sha256）→ 第 3 步只观测地跑一遍。不用动单元。

## 11. 第一段验证不了、要到真机才知道的

| # | 未验证项 | 在哪一步确认 |
|---|---|---|
| 1 | 两个单元文件在真机的 systemd 上没有语法问题 | 第 6 步 `systemd-analyze verify` |
| 2 | 虚拟机的 python3 ≥ 3.10、路径是 `/usr/bin/python3` | 第 1 步 |
| 3 | 探测容器的实际跑法在真机上成立（`--pull never` + 镜像 ID、固定容器名、对照侧在虚拟机本机 7 个目标都可达） | 第 3 步。对照侧在本机这一种，先例是演练 3a 和历次部署后的人工探测；部署预检用的是默认网桥上的容器 |
| 4 | 定时器真的在开机后触发、探测真的在开机时通过 | 下一次自然开机 |
| 5 | Lima 的就绪判断是否受「有单元处于 failed」影响（未验证时本单元是 failed，系统整体显示 `degraded`） | 留档查不到。先例：巡检在 11-29 的演练里以失败退出过，没有记录到副作用 |
| 6 | 被 stop 过的 `unless-stopped` 容器在重启后保持停止 | 依据 docker 文档；本仓没有实测 |
| 7 | 工作流改读清单文件的写法在 runner 上的实际运行 | 这次没有带进 main（第 12 节 Q3），合入后的第一次公开部署 |
| 8 | 镜像仓库那台（`192.168.100.58`）在部署机开机时是否总是开着 | 不知道。不开的话每次开机都是「未验证」（Q2） |
| 9 | `KillMode=mixed` + `TimeoutStopSec=4min` 在真机上的效果（确认泄漏后正在停连接器时单元被 stop / 关机，停的动作不被打断）；Lima 停虚拟机时会不会等满这 4 分钟 | 依据 systemd 文档；本仓的测试只验证了「脚本收到 SIGTERM 时把停做完」。Lima 如果更早强制关机，停的动作仍可能被打断。真机上要演的话得同时制造泄漏和 stop，装机时不做 |
| 10 | `/run` 下能建锁文件（以 root 运行） | 第 3 步（锁建不出来会记 `config-error`） |

**2026-12-23 装机后的结果**：第 1、2（Python 3.14.4）、3、10 项已确认；第 8 项主人回答「总是开着」；第 7 项没有带进 main；
第 4、5、6、9 项仍未验证。逐项见 `.work/14_boot_isolation_probe/evidence/deploy/DEPLOY.md`。

## 12. 需要主人或协调方决定的

| # | 要定的事 | 建议 |
|---|---|---|
| Q1 | 泄漏要「复测再现」才停（每 75 秒复测、至少 3 次），还是观测到一次就停 | **复测再现才停**。巡检已经管着「规则一时不在」；一次就停的话，任何一次偶发观测都会让站下线到有人来启动为止。独立审查者的意见也是保留这一条 |
| Q2 | 7 个内网目标里有一个缺对照（例如年末镜像仓库那台没开机）时，算「未验证」还是允许「其余 6 个已证就算通过」 | **维持「未验证」**，与部署预检同一标准；结果行里写明缺的是哪一个，读的人自己判断。如果那台机器年末确定关着，更干净的做法是到时把它从清单里拿掉（部署预检同步少验一个） |
| Q3 | workflow 改成读清单文件（实现过，单独一个提交），还是不动 workflow、只用测试钉住两处相等 | 设计者原建议「读文件」。**协调方 2026-12-23 裁定（bot 受托代裁）：这次不带进 main，用测试钉住两处相等；改读文件的提交（`a05451c`）留到下一次计划内的部署之前再合入**，不让它的第一次运行落在一次回滚上（第 7 节） |
| Q4 | 第二段要不要做第 7 步「真的停一次连接器」（下线约 10–30 秒） | **做一次**，挑访问少的时候。这是一个会自动让整站下线的东西，它的动作至少真跑过一次再交给无人值守 |
| Q5 | 装机时用 `enable --now`（立刻有一次有权停站的正式运行）还是只 `enable`（等下次开机） | **`enable --now`**，排在只观测的三步都符合预期之后。整条链路当场验证，不必等到下一次开机才知道接没接上 |
| Q6 | 要不要专门安排一次重启来验证「真的在开机时跑」 | **不专门重启**（重启会中断同机全部服务）。年末如果关机，开机后读一行就是验证 |
| Q7 | docker 守护进程单独重启（虚拟机没重启）时要不要也触发探测 | **暂不**。原始要求只说开机；多一条触发路径就多一条误停路径。需要时另议 |
| Q8 | 什么时候合并进 main | 协调方定。合并时头提交带 `[skip ci]`；另一个 worker 的分支在 `tests/` 和 `docs/` 上是否有冲突，合并时看 |

**裁定 2026-12-23**（协调方，bot 受托代裁；第一段汇报之后）：Q1 复测再现才停；Q2 缺对照算「没有结论」（主人回答镜像仓库那台「总是开着」）；Q3 见上表；Q4 主人同意「做一次」，已做；
Q5 `enable --now`；Q6 不专门重启；Q7 只在开机时触发；Q8 已合入（`cf48fe2`）。
