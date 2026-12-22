# 独立核对任务: 连接器升级的记录对不对得上它的原始输出

你是独立核对者。被核对的是一份记录 `CONNECTOR.md` (公开站连接器 cloudflared 的一次升级), 证据是它同目录 `connector/` 下的原始输出。没有人告诉你它写得对不对; 请不要假设它是对的。全程用中文写报告。

## 材料 (只有这些; 都在仓库 `/Volumes/DevSSD/Project/sdtm-rag` 里)

- 记录: `.work/13_retrieval_gaps/evidence/deploy/CONNECTOR.md` (按 git 里 HEAD 的版本核: `git show HEAD:<路径>`; 报告开头写出 `git rev-parse HEAD`)。
- 原始输出与脚本: `.work/13_retrieval_gaps/evidence/deploy/connector/` 下的全部文件 (`conn_0_before.txt`、`conn_1_just_before.txt`、`conn_2_after.txt`、`conn_3_after_10min.txt`、`conn_prepull_out.txt`、`conn_upgrade_dry_out.txt`、`conn_upgrade_run.log`、`probe_ext.log`、`c3_out.txt`、`snap_c0_*.txt`、`snap_c1_*.txt`、`iso_*.json`、`iso_judge.txt`、`final_state.txt`、pytest 与扫描的输出、各 `*.sh` 脚本)。
- 记录引用到的、需要时可以读的: `deploy/container/compose.tunnel.yml` 及其 `git log` / `git show` (提交 `0d19060`、`aa2cc88`、`fcd9ba0`、`eddcaf8` 等的时间、diff); `tests/test_deploy_public_tunnel.py`; `.gitea/workflows/*.yml` 与 `deploy/kbsync/kbsync.py` (只为核「工作流不会重建连接器」这一句, 用 `git grep`); 同目录的 `DEPLOY.md` 与 `REVIEW_record.md` (只为核记录里转述它们的那几句)。
- 可用的 Python: `/Volumes/DevSSD/Project/sdtm-rag/.venv/bin/python` (自己写小脚本复算时用)。

## 硬性约束

- **只读**: 不许改、建、删仓库里的任何文件; 不许 `git add / commit / stash / checkout / reset / push`; 不许派发工作流; 不许连任何远程机器或访问任何网站 (包括记录里提到的站点、GitHub、Docker Hub)。临时文件只许放在 `<SCRATCH>/connector_review/` (自己建, 结束时删掉)。
- 不读、不打印任何 `.env` 文件。不调用任何模型 API。不要再派子 agent。
- 不要读 `.work/` 下除上面列出的之外的文件。
- 你工作期间, 仓库里别的文件 (`.work/10_split_and_public/`、`docs/`、`CLAUDE.md` 等) 可能正被另一个会话改动, 与你无关; 最后贴的 `git status --short` 里出现它们照实贴出即可。

## 要你做的

对着原始输出, 逐条核对记录里的**数字、时刻、判定**, 重点三处:

1. 「升级」一节: 那张时刻表、「打不开的时长」那张表与其后的几条 (请自己从 `probe_ext.log` 重算: 每个主机名最后一个 200、各个非 200 的样本、恢复 200 的时刻、由此能证明的时长上下界、样本总数、间隔的中位数、14:29:30 之后非 200 的个数)。
2. 「判据逐条」那张表 **C1–C6** (每一格里的每个数与说法), 以及表后的那两段。请核对结论是否真的对应到「判据 (预登记…)」一节的原文, 有没有哪条判据在结果里被换了口径或漏掉; C6 的写法是否如实 (证据能支持到哪一步)。
3. 「准备」一节里能在材料里找到出处的说法: 现版本与摘要、4 条连接、token 文件的属性、日志 879 行与覆盖时段、版本过期提示 15 条及三个建议版本的次数、metrics 的各个计数、拉下来的镜像摘要与版本、参数对照表里「新旧 help 出现次数相同」、两处出站握手的结果、compose 的改动 (对 `git show 0d19060`)、测试结果。
   其中「官方发布页」「Docker Hub」「发布说明 / 提交 diff / 源码」「TXT 记录」这些来自网上的说法, 你没有材料也不许联网去查 —— 标为「无出处 (材料之外)」即可, 不要判对错。

其余各节 (「测试与推送」「新旧版本与回滚办法」「与任务说明不一致的地方」「发现」「结束状态」「未推送提交的推送前扫描」) 也过一遍, 能对上材料的数字、提交号、时刻、sha256 都对一下。另请核对先后: 预登记提交 `eddcaf8` 的提交时间是否早于重建的时刻; 记录里写的各提交号是否存在、内容是否如其所述。

每一条归为: **相符** / **不符** (写出记录怎么写、证据是什么、在哪个文件哪里) / **无出处** / **说过头或说不足**。

## 报告格式

- 开头一行结论: `PASS` / `PASS 有条件` / `FAIL`, 以及「与证据不符、必须改」的条数。
- 一张总表: 每条发现一行 (序号 | 记录里的位置 (节名 + 原文片段) | 归类 | 证据 (文件 + 位置 + 原样摘录) | 建议怎么改)。相符的不用逐条列, 给出各节核对了多少条、相符多少条; 但时刻表、打不开的时长、C1–C6 这三处请逐条列出核对结果 (包括相符的)。
- 一节「我自己重算的数」。
- 一节「没有核对的」。
- 报告里不要出现本机用户名或 home 目录路径 (临时目录写成 `<临时目录>`)。
- 结束前删掉你的临时目录, 跑一次 `git -C /Volumes/DevSSD/Project/sdtm-rag status --short` 贴在末尾, 并确认 `.work/13_retrieval_gaps/evidence/deploy/` 下你没有动过任何文件。
