# 14 开机后自动隔离探测 — Plan

> 编号说明: 起初用的是 13, 与检索修复那条分支的 `.work/13_retrieval_gaps` 撞号, 2026-12-22 按协调方要求改为 14。
> 改号之前的提交标题里仍是 `(13)`。

> TL;DR: 公开容器与公司局域网同机, 靠 `deploy/public-net/` 的规则隔开。规则「装没装上」有巡检管, 「实际挡没挡住」的探测现在靠人记,
> 三次开机之后都没有立刻跑。本单元让虚拟机每次开机后自己跑一次探测: 通过记一行, 确认泄漏停连接器, 无结论只记「未验证」、绝不停。
> 选定做法: 独立的 systemd 定时器 (开机 2 分钟后一次) + oneshot 服务 + 只用标准库的编排脚本; 不改现有每分钟巡检。
> 主要风险: 这是会自动让整站下线的东西, 误停的路径必须逐条堵住并用测试钉死。
> 分两段: 第一段 (本文件) 只做设计、实现、测试、审查, 不碰部署机; 第二段装机要主人另行同意。

Tier 2。分支 `hakupao/vm-boot-isolation-probe`, 只本地提交, 不 push / 不部署 / 不派发 workflow (公开部署开关开着)。
立项依据: 主人 2026-12-22 在协调方待办项上对「『每次开机后自动跑一次隔离探测』要立项吗？」的回答「立项，排在演练之后」(经协调方转达; 演练当天已做完)。
出处: 全站封顶与紧急开关演练方案第 5.2 节 (方案经 `critic`、`code-reviewer` 两轮审查; 当时不在仓库里, 后来入库为 `docs/plans/P3_5_cap_killswitch_drill.md`)。

## 1. 需求

- 背景: 规则「先于 docker 装入」有三次真实开机记录 (12-04 两次、12-14 一次); 巡检每分钟保证「内核里的规则 = 规则文件」。
- 缺口: 效果探测 (`isolation_probe.py`: 两侧各 `probe` 再 `judge`) 写在 `deploy/README.md` 里靠人记; 三次开机后最早是隔 4–6 天、下一次部署时才验到。
- 部署机会反复关机开机 (12-11 到 12-14 主人自己关的; 年末年始是否关机未定)。
- 六条要求 (派单原文): ① 每次开机后自己跑一次; ② 通过 → journal 一行带时间的结果; ③ 明确不通过 (隔离侧连得上内网) → 停连接器;
  ④ 无结论不得停连接器, 隔几分钟重试几次, 仍无结论记「未验证」; ⑤ 探测目标清单两份收成一份; ⑥ 不削弱「部署之后跑探测」, 说清与巡检的关系。

## 2. 方案候选

| # | 路径 | 可达效果 | 核心问题 |
|---|---|---|---|
| A | 独立定时器 + oneshot 服务 + Python 编排脚本 | 六条全满足; 现有三个单元一字不改 | 多两个单元文件、一个脚本、虚拟机上多一份清单副本 |
| B | 在每分钟巡检里加「本次开机没探测过就跑一次」(`/run` 标记) | 少一个定时器 | 巡检是一行被测试逐字钉住、线上跑了三周的命令; 探测一次几十秒、重试要二十多分钟, 同步跑会占住巡检 (破坏「规则缺失最长约一分钟」), 异步跑等于另起一个单元 |
| C | `WantedBy=multi-user.target` 的 oneshot 服务, 自己 sleep | 不要定时器 | 长时间的 oneshot 进了开机事务, 可能拖住排在 multi-user 之后的东西 (Lima 的就绪判断是否在其后, 留档无法确认) |

## 3. 决策

选 A。细节与误停路径分析见 `docs/design/DESIGN_boot_isolation_probe.md`。

| # | 边界决策 |
|---|---|
| D1 | 不改 `isolation_probe.py` 的 `judge` 语义与退出码 (部署预检靠它)。开机脚本从原始观测另算「泄漏」; 「通过」直接用 `judge` 的 PASS |
| D2 | 停连接器当且仅当「泄漏」: 隔离侧源地址在公开网段内, 且清单里至少一个内网目标是 `open` / `refused`; 并且隔 75 秒复测再现 (同一次运行里第二次观测到) |
| D3 | 外网不通、对照侧不通、源地址不在公开网段、探测没跑成、配置错、脚本自身异常 → 一律「无结论」, 不停 |
| D4 | 目标清单收成 `deploy/public-net/isolation_targets.env`; workflow 在步骤里读它 (单独一个提交, 可单独摘掉); 演练文档与 README 改成引用 |
| D5 | 装机目录与规则文件目录分开 (`/usr/local/lib/sdtm-rag-public-boot-probe/`): 卸载时不会碰到 `/etc/sdtm-rag-public/isolation.nft` (删了它巡检一分钟内就会停连接器) |

风险: 误停整站 (设计文档逐条列出并各配测试); 测试自己没在测 (规则 5: 对钉「无结论不停」的测试做变异验证); 审查隔离 (规则 D)。

## 4. 实施

| Step | 任务 | 输出 | Checkpoint |
|---|---|---|---|
| S1 | 工作目录、PLAN、提交闸打通 | 本文件; 第一个提交 | none |
| S2 | 目标清单文件 + 测试 (绝对值断言搬过来) | `deploy/public-net/isolation_targets.env` | none |
| S3 | 编排脚本 + 两个单元文件 | `deploy/public-net/boot_probe.py`, `sdtm-rag-public-boot-probe.{service,timer}` | none |
| S4 | 测试: 判定矩阵、与 `judge` 的对照、调用序列、真脚本子进程、单元文件字面 | `tests/test_boot_isolation_probe.py` | none |
| S5 | workflow 改成读清单文件 + 测试 (单独提交) | `.gitea/workflows/sdtm-rag.yml`, `tests/test_workflow_conditions.py` | soft |
| S6 | 设计文档 (含装机 / 验证 / 卸载步骤); README 与演练文档改引用 | `docs/design/DESIGN_boot_isolation_probe.md` 等 | none |
| S7 | 变异验证 (规则 5) | `evidence/checkpoints/mutation.md` + 脚本 | none |
| S8 | 独立审查 (规则 D, 另一 `subagent_type`), 意见原样存档, 必须改的改完再确认 | `evidence/checkpoints/REVIEW_*.md` | soft |
| S9 | 全量测试、推送前扫描、retro、汇报 | `docs/retrospectives/RETROSPECTIVE_boot_isolation_probe.md` | **hard: 停下汇报, 不装机** |
| S10 | (第二段) 装机与验证 | — | 主人另行同意后才做 |

## 5. 验证

- L1: 新增 / 修改的测试全绿; CI 同款 pytest 全绿; 单元文件字面被测试钉住; 清单三处消费方读到同一组值。
- 规则 5: 至少对「无结论改成停」「外网不通改成停」「去掉源地址判断」「去掉复测」「去掉 dry-run」做变异, 记 summary 行与失败信息; 变异自证打上, 还原用保存的原始字节。
- 规则 A: 本单元没有压缩 / 改写 >50% 的步骤, 不适用。
- 规则 D: 审查者与撰写者不同 agent 类型、不同 session。
- 第一段验证不了的 (照实列入设计文档): systemd 单元在真机上的行为 (`systemd-analyze verify`、定时器触发)、虚拟机的 python3 版本、真的在开机时跑。

## 边界

不进部署机、不进虚拟机、不碰线上; 不动仓库主目录 (另有 worker); 不往 `.omc/` 写; docs / 测试的提交带 `[skip ci]`。

## 补记 2026-12-23 (第二段)

- D4 / S5 的「workflow 在步骤里读清单文件」没有带进 main (协调方裁定, bot 受托代裁): `a05451c` 由 `982cb13` 撤掉, 改成测试钉住两处的值相等; 留到下一次计划内的部署之前再合入 (设计文档第 7 节、第 12 节 Q3)。
- S10 (装机) 主人 2026-12-22 同意 (经协调方待办项转达); 记录在 `evidence/deploy/`。
