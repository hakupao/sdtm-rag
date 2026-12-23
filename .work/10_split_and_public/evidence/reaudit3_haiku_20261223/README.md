# 第三次规则 A 抽检：第一段记录（出题、选题、冻结）

> 执行者：orca worker（主仓会话，模型 claude-opus-5-6）。时间是 UTC，2026-12-23。写这份记录时没有向公开站提过问。
> 规则：`../audit_matrix.md`「第三次 —— 预登记」和它后面的「补记 2026-12-23」；操作办法：`SELECTION_RULES.md`（提交 `9c17788`，在派出出题人之前）。

## 出题人

- 类型 `Explore`，模型 opus（会话记录里是 `claude-opus-5-6`）。与执行者、判定人（预定 `verifier`）都不同类型。五轮都是同一个出题人。
- 任务书：`../subagent_prompts/step_3.5_reaudit3_question_author.md`；第 2–5 轮的追加请求：`author/roundN_request.md`；回报：`author/roundN_report.md`（从会话记录里逐字取出）。
- **给它的材料**：知识库的一份副本，放在 `mktemp -d` 建的空目录里（`diff -rq` 与本仓的知识库相同）。
- **隔离到什么程度**：靠任务书约束，不是权限上的隔离。查过五轮的全部会话记录：19 次命令都只碰副本目录，没有出现别的路径；上下文里没有本仓 CLAUDE.md 的内容，「留出题」「heldout」「检索缺口」「F-1」「抽检」这几个词出现 0 次。
  运行环境会自动告诉它会话的工作目录，所以**它能看到本仓的路径**；任务书里没有写。
- 任务书里比派单多加的要求：同一类三道题的小节（或域）各不相同；逐字原文按行摘录；回报用 JSON。第 2–5 轮另加「小节也不与前面各轮相同」。都是格式上的，没有告诉它原因。

## 候选题与逐道比对

核对与比对都由 `select_questions.py` 做，输出在 `author/roundN_selection.txt`。没有一道因为核对不上而重出。

| 轮 | 编号 | 目标（小节，或 域 + 属性 + 取值） | 题面 | 原文 / 清单核对 | 与 v1、v2 比对 |
|---|---|---|---|---|---|
| 1 | A1 | 4.4.3 | --DUR 变量用 ISO 8601 格式表示时长时，周 (W) 可以和天、月等其他单位写在同一个值里吗? | 通过 | 相撞 v2:B08 |
| 1 | A2 | 4.4.4 | 观察日期早于 RFSTDTC 时，--DY 变量怎么计算? 有没有研究第 0 天? | 通过 | 相撞 v1:h1_01、v1:h1_02 |
| 1 | A3 | 4.5.7 | 一个研究既收集预先指定的事件或干预，又收集自由文本填报的事件或干预时，--OCCUR 变量应该怎么填? | 通过 | 相撞 v1:h1_09、v1:h1_10 |
| 1 | B1 | EX Core = Exp | Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4? | 通过 | **不相撞** → **选中** |
| 1 | B2 | LB Type = Num | Which variables are numeric (Type = Num) in the LB domain according to SDTMIG v3.4? | 通过 | **不相撞** |
| 1 | B3 | MH Role = Timing | Which variables have the Timing role (Role = Timing) in the MH domain according to SDTMIG v3.4? | 通过 | 相撞 v2:C01 |
| 2 | A4 | 4.1.7 | 一个域拆分成多个数据集后，--SEQ 变量的唯一性有什么要求? | 通过 | 相撞 v2:B06 |
| 2 | A5 | 4.4.7 | 参照时间点就是收集或评估日期时，--ENRTPT 变量可以填哪些值? 能不能填 "AFTER"? | 通过 | 相撞 v2:B04 |
| 2 | A6 | 4.5.1 | 用一条记录表示一组检查都没有做时，--TESTCD 变量应该填什么? | 通过 | 相撞 v1:h1_03、v1:h1_04 |
| 3 | A7 | 4.2.8 | Findings 类数据集里，同一个检查报告了多个 --ORRES 结果值时，应该怎么提交? | 通过 | 相撞 v2:B03 |
| 3 | A8 | 4.3.5 | 用多轴词典给事件编码时，--BODSYS 变量应该填哪个系统器官分类 (SOC)? 一定是主 SOC 吗? | 通过 | 相撞 v2:B07 |
| 3 | A9 | 4.4.10 | 在 SDTMIG 的域里表示时间点时，可以只用 --TPT 变量而不用 --TPTNUM 吗? | 通过 | 相撞 v1:h1_05、v1:h1_06 |
| 4 | A10 | 4.2.6 | 两个不同受试者的记录填了相同的 --GRPID 值，能说明这些记录属于同一组吗? | 通过 | 相撞 v1:h1_07、v1:h1_08 |
| 4 | A11 | 4.5.4 | Interventions 和 Events 观察类没有 --EVAL 变量，这两类数据默认视为来自谁? | 通过 | 相撞 v2:B10 |
| 4 | A12 | 4.5.6 | 在 Events 和 Interventions 域里，预先指定的项目其 --OCCUR 填了 "Y" 或 "N"，又收集了填这个值的原因，原因应该放在哪个变量里? 是 --REASND 吗? | 通过 | 相撞 v2:B09 |
| 5 | A13 | 4.5.3 | 检查名称的完整描述超过 40 个字符时，--TEST 变量应该怎么填? 完整描述写在哪里? | 通过 | 相撞 v1:h1_13、v1:h1_14 |
| 5 | A14 | 4.3.6 | Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里? | 通过 | **不相撞** → **选中** |
| 5 | A15 | 4.5.9 | --LOBXFL 和 --BLFL 变量标记的基线有什么区别? | 通过 | 相撞 v1:h1_11、v1:h1_12 |

- 第 1 轮乙类取 B1（第一道不相撞的）；甲类前四轮 12 道全部相撞，第 5 轮取 A14。每次都是三道全相撞才请它再出，没有告诉它原因。
- 甲类重出了四轮，是因为 v1、v2 已经占了第 4 章里 21 个小节，出题人先想到的小节大多在里面。
- 没有把任何候选题拿去跑本机检索、评测或模型。

## 选中的两道

| 题 | 题面 | 依据 |
|---|---|---|
| 新第 2 题（A14） | Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里? | `chapters/ch04_general_assumptions.md` 4.3.6：修改后的文本在 `--MODIFY`；词典编码后的文本一般在 `--DECOD`（PE 除外） |
| 新第 5 题（B1） | Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4? | `domains/EX/spec.md`：EXDOSE、EXDOSU、EXDOSFRM、EXSTDTC、EXENDTC，共 5 个 |

冻结文件是 `questions.json`（`build_frozen.py` 生成：原题从 2026-11-29 的输入文件逐字取，并与预登记里抄的题面比对相同）。**提交它的那个提交就是冻结点**：`git log -1 --format=%H -- <本目录>/questions.json`。

执行者自己定、预登记没有写的两处：提问顺序（先计分的 5 题，再观察的 2 题）；流里出现 `error` 事件时先停下报协调方，不自己当作「流中断」重问。

## 免费额度够不够 7 题

| 限制 | 取值（`server/quota.py` 的 `_DEFAULTS`） | 7 题怎么用 | 线上取值的依据 |
|---|---|---|---|
| 每访客每天 | 10 题 | 每题一个新的浏览器上下文，没有访客 cookie，服务端发一个新的访客号（`server/auth.py` `VisitorMiddleware`），所以每题各用掉 1 / 10 | 2026-11-29、12-10 两次抽检都看到是 10 |
| 每 IP 每天 | 50 题 | 7 题；每题都重问一次也只有 14 题 | 没有直接读过线上的值；2026-12-10 同一个 IP 问过 19 题没有被拒（`../checkpoints/p3_week1_out/quota_summary_out.json`） |
| 每 IP 每分钟 | 20 题，突发 6 | 一题一题问，每题要十几秒以上，中间另停 5 秒 | 没有直接读过线上的值 |
| 每访客每分钟 | 6 题，突发 3 | 每个访客只问 1 题 | 同上 |
| 同一 IP 同时在答 | 5 题 | 同时只有 1 题 | 同上 |
| 全站免费池每天 | 3 美元（总上限 5，减去自带 key 的 2） | 一题约 0.004 美元 | 2026-12-22 读到过启动日志里的生效值（`docs/plans/P3_5_cap_killswitch_drill.md` 1.1） |
| 全局请求限流 | 每 IP 每分钟 60，突发 20，不计 `/` 和 `/static/*` | 每题只有几个 `/api/*` 请求 | `deploy/container/compose.public.yml` |

**够。** 同一个出口 IP 当天如果还有别人在用，会一起计入每 IP 的 50 题。

## 提问脚本

`ask_public.py`，只在本机对着假服务（`fake_server.py`，发本仓 `webchat/` 的真页面）试过，输出在 `ask_selftest.txt`：正常与慢速答完、非 200、流断在半路、流里报错四种情形都分得对；每题的访客号不同、历史条数都是 0；已有输出时拒绝覆盖。
第一次试时假服务的连接队列太短，页面文件没有到齐，脚本把它误记成「流中断」；已改成页面没有准备好就不提问，也不算问过。
对非本机地址，脚本要求带 `--live`，并且当场确认冻结文件已提交、没有改动、那个提交在两个远端的 main 上，否则退出。

## 复跑

```bash
R=.work/10_split_and_public/evidence/reaudit3_haiku_20261223
for n in 1 2 3 4 5; do .venv/bin/python $R/select_questions.py $R/author/round${n}_candidates.json | diff - $R/author/round${n}_selection.txt && echo "第 $n 轮相同"; done
.venv/bin/python $R/fake_server.py 18765 &      # 本机假服务; 另开一个终端跑 ask_public.py --base http://127.0.0.1:18765 --questions <自己写的题目 json>
```
