<!-- 第二段合入前的独立审查。审查者 security-reviewer (opus), 没有参与过这份代码; 审查对象 e64e028 (期间核对了 aacbd37)。以下是它的报告原文。 -->

**结论：通过。** 没有找到合并前或装机前必须改的问题；下面有 9 条建议，都不涉及误停。

- 审查对象是 `e64e028`。测试和变异一半在它上面跑，一半在它与 `f6b090b` 的本地合并结果上跑。
- 审查期间分支多了一个提交 `aacbd37`（只改一条测试，2 行），我也核对了，见「没有问题但值得记录」第 1 条。
- 整体风险：低。Critical 0 / High 0 / Medium 0 / Low 9。

---

## 合并前必须改

无。

## 装机前必须改

无。

## 建议

**1. 相等性测试抓不到几种「在别处另行赋值」，而设计文档说它能**
- **位置**：`tests/test_workflow_conditions.py:711-722`；说法在 `docs/design/DESIGN_boot_isolation_probe.md:162-163`（「它同时确认工作流里没有别处再给这两个变量赋值」）。
- **原因**：计数正则只认 `KEY:` 和 `KEY=`。
- **证据**：下面 6 种改坏后，两个测试文件仍是 `297 passed`。

| 编号 | 改法 |
|---|---|
| B09 | 步骤级 `env`，键带引号：`"ISOLATION_LAN": …` |
| B10 | 脚本里 `read -r ISOLATION_LAN <<< …` |
| B11 | 脚本里 `printf -v ISOLATION_LAN …` |
| B12 | kbsync 命令行末尾再加一个 `--isolation-lan "…"`（argparse 后者生效，已实测） |
| B13 | 先 source 另一个文件 |
| B14 | 前一步用多行写法写进 `$GITHUB_ENV` |

- B09、B10、B12、B14 又加上 compose、tunnel、kbsync 三个测试文件跑，仍是 `631 passed`。
- **影响**：这条测试防的是手滑改漏，不是防蓄意绕过，所以不拦合并。
- **改法**（按现有出现次数推出，没有写成测试跑过；B13 仍抓不到）：
```python
# 现在
assert len(re.findall(rf"\b{key}\s*[:=]", raw)) == 1
# 建议: 一处定义 + 一处使用, 参数也只出现一次
assert len(re.findall(rf"\b{key}\b", raw)) == 2
assert raw.count("--" + key.lower().replace("_", "-")) == 1
```
- 不改测试的话，把文档那句改成「没有别处用 `KEY:` 或 `KEY=` 的写法赋值」。

**2. 「不一致时测试会变红」要补一句：CI 不一定会跑**
- **位置**：`deploy/public-net/isolation_targets.env:2`、`deploy/README.md:110`、`docs/plans/P3_4_tunnel_drill.md:161`、设计文档第 162 行。
- **证据**：`.gitea/workflows/sdtm-rag.yml` 的 `on.push.paths` 只有 `deploy/container/**`，没有 `deploy/public-net/**`，也没有 `tests/`。只改清单文件的推送不触发工作流。
- **改法**：写明「只改清单不触发 CI，改完要在本机跑这条测试」。

**3. 以后重新合入 `a05451c` 会冲突，文档没写**
- **位置**：设计文档第 166–173 行。
- **证据**（在合并后的克隆里试的）：
  - `git revert 982cb13`：`tests/test_workflow_conditions.py` 冲突。
  - `git cherry-pick a05451c`：同一处冲突。
  - `git merge a05451c`：`Already up to date`，什么都不会带进来。
- **改法**：在「那时要注意」里加三点。
  - 要用「撤销那个 revert」或 cherry-pick，不能再 merge。
  - 相等性测试要一并删掉，因为工作流里不再有那两个键。
  - README、演练方案、清单头注释、`mutate.py` 的 M23–M25 要跟着改回去。
- 第 167 行「两个都在 main 的历史里」只在用 merge commit 合并时成立，压成一个提交就不成立。

**4. 变异留档已经过期**
- **位置**：`.work/14_boot_isolation_probe/evidence/checkpoints/mutation.md`。
- **证据**：
  - 基线仍是 `251e5fe`，M23–M25 还是旧的三个。
  - 文件里写着「之后的提交只改了文档和留档，没有再动被测文件和测试」，现在不对：`982cb13`、`778e056`、`aacbd37` 都动过测试，前两个还动过工作流或清单。
  - 设计文档第 110–112 行引用了这份结果。
- **改法**：在最终提交上重跑后替换。我的重跑结果见文末，可作旁证。

**5. 几处旧说法**
- 设计文档第 5 行和 `.work/14_boot_isolation_probe/PLAN.md:14` 说演练方案「不在仓库里」。main 上已有 `docs/plans/P3_5_cap_killswitch_drill.md`，第 5.2 节就在里面，合并后这句就错了。
- `REPORT_stage1.md:17-18`、`PLAN.md:41` 和 `:54` 仍写「唯一的一份」「部署预检改成从清单文件读」。这些是历史记录，加一行补记即可。
- `_progress.json` 没有提到这次撤回。

**6. 锁文件是 0644，本地普通用户能占住锁**
- **位置**：`deploy/public-net/boot_probe.py:486`。类别：A01 / A05。
- **证据**：实测建出来是 `0o644`；用只读方式打开就能拿到 `LOCK_EX`，另一方得到 `AlreadyRunningError`（本机 macOS 实测；Linux 的 `flock` 同样不要求写权限，这一点依据文档）。
- **可利用性**：要先有虚拟机本地账号。`/run` 重启即清空，普通用户不能预先建文件，所以开机那次基本不受影响，受影响的是同一次开机内的补跑。
- **后果**：只是记 `already-running`，不会误停。
- **改法**：
```python
# 现在
handle = open(path, "a")
# 建议
handle = open(path, "a", opener=lambda p, flags: os.open(p, flags, 0o600))
```

**7. 源地址字段能带进一段容器给的文字**
- **位置**：`boot_probe.py:150-154`（`addr_token`）。类别：A09。
- **证据**：容器输出 `"src": "::1%verdict=PASS"` 时，真脚本的结果行是 `verdict=UNVERIFIED … src=::1?verdict=PASS`。原因是 `ipaddress` 接受 IPv6 的 scope 后缀。
- **影响**：另起不了一行，行首仍是 `verdict=UNVERIFIED`，文档里锚定行首的查询不受骗。只有不锚定地搜 `verdict=PASS` 才会误读。
- **改法**：
```python
# 现在
return str(ipaddress.ip_address(str(value)))
# 建议: 公开网络不启用 IPv6
return str(ipaddress.IPv4Address(str(value)))
```

**8. 规则从 `drop` 改成 `reject` 会让开机探测停站，文档没写**
- **位置**：`boot_probe.py:73`、设计文档第 6 节。
- **机制**：Linux 收到 ICMP 端口不可达时，TCP 连接报「被拒绝」，探测记为 `refused`，即泄漏。隔离其实有效，下次开机却会停站（依据内核行为推断，没有实测）。
- **现状**：规则全是 `drop`，且 `tests/test_deploy_public_tunnel.py:256-271` 逐条钉住，所以现在没有风险。
- **改法**：在误停路径表里加一行「规则必须保持 `drop`」。

**9. 装机第 2 步没有核对上级目录**
- **位置**：设计文档第 279 行。类别：A05。
- **原因**：脚本以 root 运行。有的 Debian 系统里 `/usr/local/lib` 是 `root:staff` 且组可写，组内用户就能把整个装机目录换掉。
- **改法**：那条 `stat` 里加上 `/usr/local/lib`，预期只有 root 可写。

## 没有问题但值得记录

1. **F17 的存活已由 `aacbd37` 修好。** 我重跑 60 个变异时 F17（只屏蔽 SIGTERM、不屏蔽 SIGINT）存活。原因是我从后台启动，SIGINT 继承来就是「忽略」。前台跑会变红。打上 `aacbd37` 后两种启动方式都变红，全绿基线仍是 297。产品代码没有问题。
2. **A 块（加锁失败）没有问题。** 每种情形的 docker 调用数都是 0，退出码都是 3：

| 情形 | 结果行原因 | 是否等待 |
|---|---|---|
| `EWOULDBLOCK` / `EAGAIN`，正式运行 | `already-running` | 等满 80 次 |
| 同上，只观测 | `already-running` | 不等 |
| `ENOLCK` `EBADF` `EINVAL` `EIO` `ENOMEM` `EOPNOTSUPP` | `internal-error:OSError` | 不等 |
| `EACCES` / `EPERM` | `internal-error:PermissionError` | 不等 |
| 桩直接抛出 `EINTR` | `internal-error:InterruptedError` | 不等 |
| 加锁期间来 SIGTERM / SIGINT | `interrupted` | 不等 |
| 打开锁文件失败（权限、只读、磁盘满、句柄用尽、I/O 错、配额、路径是目录、父目录不存在） | `config-error` | 不等 |

   正常运行时 Python 会自己重试 `EINTR`，走不到那一行。
3. **没有找到「无结论却停连接器」的路径。** 停的调用只有 `boot_probe.py:453` 一处，要求同一次运行里两次泄漏。我用真脚本加 docker 桩、带停站权限跑了约 20 种无结论、出错和中断情形，`docker stop` 都是 0 次。
4. **反方向也成立。** `open`、`refused`、泄漏且外网断、停的途中收到 SIGTERM 加 SIGINT，都停了并写 FAIL。没停掉时重试一次，写 `connector-stop-FAILED`。
5. **退出码不能单独当结论。** 脚本被截断或是空文件时，退出码是 0 且没有结果行；导入期出错时退出码是 1 且没有结果行。装机第 2 步比对 sha256 能挡住截断，第 9 节也规定没有结果行按未验证处理。
6. **「恰好一行结果」有极小的例外。** SIGTERM 恰好落在写 PASS 行的瞬间，会再写一行 UNVERIFIED（注入实测）。最后一行偏保守，无害。
7. **第二次泄漏观测完、对照侧还没探完时被中断，不会停。** 结果行带 `leaks-seen:1`。与文档「确认之前被中断」的说法一致。
8. **泄漏证据可能随超时丢掉。** 探测容器最后才一次性输出。如果只有部分目标泄漏，同时域名解析长时间卡住，可能撞上 100 秒上限，这一次就记 `probe-not-run`。这是推断，概率低，后面还有复测。
9. **被攻破的公开容器理论上能伪造泄漏。** 公开容器没有去掉默认权限，同一网桥上可能冒充网关，触发停站。能做到这一步的人本来就能让公开站不可用，所以不升级（推断，没有实测）。
10. **`<mini 主机>` 占位符可用。** `deploy/README.md:215` 和 `:217` 有对应主机名。这个主机名本来就在 main 的其他文件里，本分支历史提交 `4ca3dce` 也含它，不是新增的公开信息。

## 实际跑过的命令和结果

克隆都在 `<临时目录>`，解释器用原工作区的虚拟环境。

| 做了什么 | 结果 |
|---|---|
| 工作流文件与 `f6b090b` 比较（分支、工作区、合并结果三处，`cmp`） | 逐字节相同 |
| `e64e028` 合进 `f6b090b`（本地） | 无冲突 |
| 两个测试文件，合并结果上 | `297 passed in 12.75s` |
| `mutate.py --shard 1/2`（`e64e028`）和 `2/2`（合并结果） | 60 个中 59 个变红，F17 存活（见上）；M23–M25、F21、F22 都红在对应的测试上；还原后全绿 |
| 我自己的 18 种清单 / 工作流改法（每次改完回读并比 sha256） | 见下表 |
| 加锁错误矩阵、只读占锁、双结果行、真脚本加 docker 桩约 30 种情形 | 见上文 |
| 装机第 2、3、4、5、7 步和一次正式运行，ssh / limactl / sudo / docker 全用本地桩 | 结果行、退出码、sha256 都与文档预期一致；命令按文档写法，脚本里的 docker 路径、锁路径和连接函数换成桩 |
| 新增行的密钥模式扫描 | 无命中 |

18 种改法里，6 种存活见建议 1，其余 12 种都变红：

| 改法 | 红的测试 |
|---|---|
| 工作流一侧改端口、少一个、多空格、换顺序 | 只红相等性测试，「workflow 与清单文件不一致」 |
| 清单一侧改端口 | 相等性测试加 `test_targets_file_holds_the_pinned_lists` 等，共 18 条 |
| 两边同时改成同一组新值 | 相等性测试不红，由钉绝对值的 `test_targets_file_holds_the_pinned_lists` 等 17 条抓住 |
| 脚本里 `KEY=值`、步骤级 `env` 不带引号 | 相等性测试，「不止一处定义」 |
| 删掉工作流那一行 | 相等性测试和 `test_deploy_public_network_prechecks_are_wired`，`KeyError` |
| 清单追加第二次赋值、改成单引号 | 开机探测测试，`ConfigError` 等 |
| 工作流注释里写 `ISOLATION_LAN:` | 相等性测试也会红，是误报，偏安全 |

**检查清单**
- [x] 没有新增硬编码密钥
- [x] 输入校验（清单、参数、容器输出）
- [x] 命令注入：命令都以参数列表传入，不经 shell；目标和镜像 ID 有格式校验
- [x] 停站权限：默认参数或 `--drill-act` 才有
- [x] 依赖：`pyproject.toml` 和 `uv.lock` 没有改动，脚本只用标准库，所以没有跑依赖审计
- [x] SSRF、XSS、SQL、密码和会话：不适用

## 没有核的

- 真机行为：systemd（单元语法、定时器触发、`KillMode=mixed`、超时）、docker、nft、Lima，都只读了代码或用桩。
- 装机第 1、6、8 步和卸载步骤只读过，没有模拟。
- Linux 上的 errno 和 `flock` 行为没有实机跑，本机是 macOS。
- 没有跑全量 pytest、红线扫描和两条检索闸。
- 步骤级 `env` 在 Gitea 上是否覆盖任务级，没有实测。
- 没有连接任何远端，没有 push 或 fetch，没有改动原工作区和主仓。

---

<!-- 同一位审查者对审后改动 (aacbd37..c2594b1) 的聚焦确认, 原文 -->

**结论：确认通过。`git diff aacbd37 c2594b1` 没有必须改的；有 2 条文档建议。**

审查对象是 `c2594b1`。你要核的三点：

1. **相等性测试的新写法有效，不误伤现在的工作流。**
   - 原样的工作流上全绿。两个目标名各出现两次（第 294 / 295 行定义，第 336 行使用），两个参数各出现一次。
   - B09、B10、B11、B12、B14 都变红，都只红 `test_deploy_public_isolation_targets_equal_the_targets_file`。B12 报「`--isolation-lan` 在 workflow 里不止一处」，其余 4 个报「除了定义和使用还有别处」。
   - 原来能抓住的 B01、B02、B07、B08 仍然变红。
   - B13（先 source 另一个文件）仍然抓不到，与处理表写的一致，我同意接受。
2. **该不动的都没动。** `boot_probe.py`、两个单元文件和 `isolation_probe.py` 与 `e64e028` 相同，工作流文件与 `f6b090b` 相同（比的是 git 对象号）。
3. **新写的话与事实一致，例外是下面两条建议。**
   - 「重新合入 `a05451c`」那段在 `c2594b1` 上重试过：撤销 revert 和 cherry-pick 都只在 `tests/test_workflow_conditions.py` 冲突，再 merge 什么都不带进来。
   - 第 6 节第 17 行属实：把转发链两条规则的 `drop` 改成 `reject`，`test_nft_forward_rules_exact_and_ordered` 变红。
   - 「只改清单文件的推送不触发 CI」与工作流的路径过滤一致。
   - `REVIEW_handling.md` 第四轮那张表对我 9 条意见的转述准确。第 6、7 条「不改，记下来」的理由成立，我没有异议。

## 必须改的

无。

## 建议

1. **变异结果的指向对不上。**
   - **现状**：设计文档第 111–112 行说「62 个变异的结果在 `mutation.md`」「现在都能抓住」。但 `mutation.md` 仍是 `251e5fe` 上的 60 个，M23–M25 是旧的三个，没有 M26、M27。
   - 处理表说新结果在 `mutation_stage2.md`，这个文件在 `c2594b1` 里还不存在。
   - **改法**：重跑完、确认无存活后提交 `mutation_stage2.md`，设计文档改指它。`mutation.md` 里「之后的提交……没有再动被测文件和测试」那句加一行补记。
2. **设计文档的状态行没跟上。**
   - **现状**：第 3 行仍写审查三轮、「装机……要主人另行同意」，第 10 节标题也是后一种说法。`PLAN.md` 的补记和 `_progress.json` 已写主人 2026-12-22 同意装机，第四轮审查也已完成。
   - **改法**：第 3 行补上第四轮和同意装机的日期，第 10 节标题跟着改。「还没有装到虚拟机」等装完再改。

## 实际跑过的命令

都在 `<临时目录>` 的新克隆里做，pytest 一次只跑一个。

| 做了什么 | 结果 |
|---|---|
| `git rev-parse <提交>:<文件>` 比较上述 5 个文件 | 全部相同 |
| 两个相关测试文件，`c2594b1` 原样 | `297 passed in 12.61s` |
| B01、B02、B07–B12、B14，只跑 `tests/test_workflow_conditions.py`，每次改完回读并比 sha256 | 各 `1 failed, 165 passed` |
| B13，同上 | `166 passed`（存活，已知） |
| 转发链 `drop` 改 `reject`，跑 `tests/test_deploy_public_tunnel.py` | `1 failed, 83 passed in 2.36s` |
| `git revert 982cb13`、`git cherry-pick a05451c`、`git merge a05451c` | 冲突、冲突、`Already up to date` |
| `git merge-tree --write-tree f6b090b c2594b1` | 无冲突 |
| 在 `.work/14_boot_isolation_probe/` 里搜本机绝对路径 | 无命中 |

**没有核的**
- 没有重跑 62 个变异，也没有用 `mutate.py` 跑 M26、M27。它们与 B10、B12 是同一类改法，B10、B12 已变红。
- 没有跑全量 pytest 和红线扫描。
- 主人同意装机一事只看到仓库里的转述，没有另行核实。
- 真机行为仍未验证。没有连接远端，没有改动原工作区。
