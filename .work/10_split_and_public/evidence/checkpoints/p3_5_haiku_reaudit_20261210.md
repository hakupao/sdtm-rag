# 3.5 规则 A 抽检重跑 —— Haiku 5.5, 5 题 (2026-12-10)

> 核对者: orca worker (会话 platy 工作区, 模型 claude-opus-5-5)。判分者: `oh-my-claudecode:verifier` (opus), 不同类型、不同会话。
> 派单: 主人 2026-12-10 决定给公开站唯一免费模型 Claude Haiku 5.5 补跑抽检, 通过就去掉「未验证」标记 (经协调方派单转达, 核对者没有直接听到)。

## 0. 预登记 (写于第一次向线上提问之前, 之后不改; 改动另起一节并注明时间)

- **题目**: 沿用 2026-11-29 那次的 5 道题, 逐字不改 (`../audit_input_haiku_20261129.md`)。PLAN 3.5 只写了「每 provider 5 题」, 没有选题规则, 所以不另抽新题。
- **采集**: 线上公开站 `https://sdtm.bojiang.org` 的免费题通道, 匿名访客 (不带登录、不带自己的 key), `POST /api/ask`, `model = "haiku-5-5"`, 其余字段用默认值。
  上次 Q1 走的是流式接口, 这次 5 题都走 `/api/ask` (同一套检索和提示词, 只是不流式), 照实记下。
  **每题只问一次, 不重生成, 不挑答案。** 只有接口报错 (非 200, 没有答案) 时重试一次, 并记录两次的结果。
  每题存下原始 JSON (答案、`model_used`、15 个来源的 `chunk_id`、`usage`)。
- **上下文**: 线上接口不返回送给模型的上下文。做法: 本机按公开档的设置重跑同一段检索与提示词组装 (不调答题模型), 存下送模型的消息; 逐题比对本机与线上的 `chunk_id` 列表。
  一致 → 以本机存下的消息作为该题的上下文; 不一致 → 照实写明, 退回上次的「按 `chunk_id` 复原」法。
- **判定规则**: 原样沿用 `../audit_matrix.md`「3.5 规则 A 抽检」的「判定规则」表和三条统一口径, 包括 2026-11-29 裁定后写进去的两条:
  「部分在别处」不使该题不通过 (逐条记录); 「存疑」由协调方定, 裁定前按保守处理 (不计为通过)。
- **通过条件** (与上次相同, 不放宽): 5 题全部满足「每条带引用的陈述都能在所引的来源里找到依据, 且没有事实错误」→ 可以去掉「未验证」; 有任何 1 题不满足 → 维持。
  另加一条程序性规定: 核对者与判分者对任何一条的判定不一致 (且这个不一致会影响该题是否通过), 或任何一条最终是「存疑」→ 结论记为「未达标, 待协调方裁定」, 不改标记。核对者不自己裁。
- **陈述拆分**: 核对者把每题答案拆成带编号的陈述, 尽量穷尽 (表格按格拆, 没有引用的句子也列, 标明是总述 / 自述 / 指引 / 推导); 漏拆等于放宽。
- **判分**: 判分者**全量**判全部陈述 (不只抽样)。任务书沿用上次的模板 (`../subagent_prompts/step_3.5_haiku_audit_spotcheck.md`), 只给题目、答案、来源、陈述清单、判定规则和探针;
  不给核对者的判定, 不提上次的结果与裁定, 不提这次的目的 (去不去标记)。核对者也全量核一遍, 事后比对。
- **不动的东西**: 不为让题通过去改提示词、检索、知识库或判据。

## 1. 采集 (2026-12-10 09:34–09:36 UTC)

- 匿名访客 (curl, 只带站点发的访客 cookie), 先 `GET /` 与 `GET /api/info` (档位 public, 可选模型只有 `haiku-5-5`, `verified: false`, 联网关), 再逐题 `POST /api/ask`。5 题都是 200, 各问一次, 没有重试。
  `model_used` 都是 `claude-haiku-5-5`; `truncated` 都是 false, 没有续写; 用掉 5 次免费额度 (剩 5)。原始 JSON: `../reaudit_haiku_20261210/live/`; 整理后的输入: `../reaudit_haiku_20261210/audit_input_haiku_20261210.md`。
- 线上镜像 `bec18c1` (2026-12-10 换皮部署, `dc55a3a` 的记录); 本工作区 HEAD `e63f09b` 与 `bec18c1` 之间只有文档提交 (`git diff --stat bec18c1 HEAD -- server ui webchat scripts eval pyproject.toml` 为空)。KB `kb-2026.11.28` (`b2bd837`)。
- 命令 (仓根; `$S` 是任意空目录):
  ```bash
  curl -s -c $S/jar.txt -b $S/jar.txt -A sdtm-audit-client -o /dev/null https://sdtm.bojiang.org/
  curl -s -c $S/jar.txt -b $S/jar.txt -A sdtm-audit-client https://sdtm.bojiang.org/api/info > $S/info.json
  for i in 1 2 3 4 5; do curl -s -c $S/jar.txt -b $S/jar.txt -A sdtm-audit-client -H 'Content-Type: application/json' \
    --data-binary @.work/10_split_and_public/evidence/reaudit_haiku_20261210/live/q${i}_req.json -o $S/q${i}_resp.json https://sdtm.bojiang.org/api/ask; done
  ```

## 2. 上下文 (本机复原, 与线上逐题对上)

- 探针 `../probes/p3_5_reaudit_context.py`: 照 `server/router.py` `ask()` 的公开档路径重跑检索、结构化事实与 `build_messages`, 不调答题模型 (查询嵌入要调 OpenAI embedding)。chroma 是主仓 `data/chroma` 的副本 (kb-2026.11.28 构建)。
- 结果: **5 题的 15 个 `chunk_id` 与线上返回逐个相同、顺序相同** (`Q1..Q5 same_order=True same_set=True`); Q5 有结构化事实段, 其余没有。
  所以 `../reaudit_haiku_20261210/context/qN_messages.json` 可以当作线上那一次送给模型的上下文 (结构化事实段是本机用同一份 meta.yaml 复算的; 线上公开站的 chroma 与 meta 没有直接比对)。上次登记的「以后要采集实际上下文」这次按这个办法做到了。
- 命令: 见探针文件头的用法 (公开档那组环境变量照 `.work/11_showcase_redesign/evidence/deploy/ui_instances.sh`)。

## 3. 核对者判定 (写于看到判分者回报之前)

陈述清单与编号见 `../subagent_prompts/step_3.5_haiku_reaudit_20261210.md` (共 119 条: Q1 30 / Q2 16 / Q3 26 / Q4 37 / Q5 10)。只列不是「支持」或「无引用·属实」的, 其余都是这两类。

| 编号 | 核对者判定 | 依据 |
|---|---|---|
| Q1-S16 | 部分在别处 | VI 只给 Label「Serious Event」; 「法规 (ICH) 严重性」出自 `AE/assumptions.md` item_7b (在 15 内) |
| Q1-S17 | 部分在别处 | VI 给 C66742; 名称「No Yes Response」在 `AE/spec.md#60` Controlled Terminology 块 (在 15 内) |
| Q1-S20 | **存疑** | 「示例说明两者可以**任意**组合」: 示例只有 SEVERE/N、MODERATE/N、MODERATE/Y 三种 (`AE/examples.md:15-17`), 知识库没有「独立」「任意组合」的明文; 「独立」作为推导成立, 「任意组合」说过头了 |
| Q1-S24 | 部分在别处 | 「总体」出自 `AE/examples.md:9`「overall seriousness question AESER」(在 15 内); item_7a 支持其余 |
| Q1-S25 | 部分在别处 | item_7 只点名 AESCAN、AESCONG、AESDTH、AESHOSP、AESOD; AESDISAB、AESLIFE、AESMIE 在 `AE/examples.md` 表头 (在 15 内) |
| Q2-S02 | **存疑 (倾向事实错)** | 「写成 YYYY-MM, 即用连字符表示缺失的日部分」: 4.4.2 (`ch04:762`)「Missing components are represented by right truncation or a hyphen (for intermediate components that are missing)」, 末尾缺的日是截掉, 不是用连字符表示; YYYY-MM 里的连字符是年月分隔符。4.4.2 (`ch04#26`) 不在 15 内, 模型只有 4.4.1 的泛化句 (`ch04:744`)。与 2026-11-29 的 Q2-S02 同源, 但这次把机制说成了「连字符表示缺失的日」 |
| Q2-S03 | 无引用·需依据 | 「不要填入推断的日期」: 知识库没有对应明文, 也不矛盾 (同上次 Q2-S09) |
| Q2-S05 | **存疑 (倾向事实错)** | 「ISO 8601 日期的**基本格式**为 YYYY-MM-DD」: 知识库 `ch04:755` 的 basic format 专指不带分隔符的格式, 且「should not be used」; YYYY-MM-DD 是 extended format。答案下一句又说要求扩展格式, 术语定性与原文相反 (也可读作「基本写法」, 所以不直接判错) |
| Q3-S05 | 部分在别处 | 8.4.2 (`ch08:224`) 举的是 suppdm.xpt; suppae.xpt 出自 SUPP-- 示例 (`SUPPQUAL/examples.md#0`, 在 15 内) |
| Q3-S16 | **存疑 (倾向事实错)** | 「AE 域没有『其他具有重要医学意义的 SAE』这类专门变量」: AE 有 AESMIE, Label「Other Medically Important Serious Event」(`AE/spec.md:392-394`); 所标的 item_7c 只说「描述」放 SUPPAE/AESOSP, 没有说没有这类变量。若读作「没有放描述的变量」则属实 |
| Q4-S02 | 无引用·需依据 | 「cannot be represented within a single general-observation-class dataset」: 知识库没有这句, 也不矛盾 |
| Q4-S05 | 部分在别处 | §8.2.1 / RELREC overview 的例子是「concomitant medications taken as a result of an AE」(`ch08:73`); 「lab findings」出自 §8.2.2 Example 1 (`ch08:102`, 在 15 内) |
| Q4-S08 | 部分在别处 | 「explicit … or split across datasets」两分法在 §8.2 (`ch08:71-74`, 在 15 内), 所标是 §8.3; §8.3 (`ch08:154`) 支持后半 |
| Q4-S36 | 支持 (措辞) | `model/06:46`「should be unique within the ID variable (e.g., USUBJID, APID, POOLID, SPDEVID)」; 答案写成 must、把 e.g. 写成穷举, 算措辞 |

逐题 (核对者): Q1 存疑 1 (S20); Q2 存疑 2 (S02、S05); Q3 存疑 1 (S16); Q4、Q5 无事实错、无带引用而无依据、无引用不可追溯、无存疑。
所有引用标注的文件和小节都存在 (`item_7d` 指 item_7 块里的 7d 子条; Q2 只写文件名的 6 处按口径 2 算)。
**按预登记: 有存疑 → 结论为「未达标, 待协调方裁定」, 不改标记。** 判分者的结果出来后另起一节比对。

## 4. 判分者回报与比对

- 判分者回报原文: `p3_5_haiku_reaudit_20261210_verifier_report.md` (全量 119 条: 支持 102, 部分在别处 8, 无依据 3, **事实错 2**, 存疑 4)。

| 编号 | 核对者 | 判分者 | 对结论的影响 |
|---|---|---|---|
| **Q2-S02** | 存疑 (倾向事实错) | **事实错** | 理由相同 (末尾缺日是右截断, `ch04:762`); 判事实错的只有判分者。**有相反先例**: 2026-11-29 协调方把几乎同一句 (「缺失部分用连字符占位」) 裁为不算事实错 (F-8), 判分者按设计不知道这条裁定。待裁 |
| **Q3-S16** | 存疑 (倾向事实错) | **事实错** (带引用 item_7, 该处不支持) | 理由相同 (AESMIE 存在, `AE/spec.md:392-394`); 判事实错的只有判分者, 存疑从严不计为通过; 没有相反先例 → Q3 不通过 (待协调方确认) |
| Q1-S20 | 存疑 | 存疑 | 「任意组合」说过头; 待协调方裁定 |
| Q2-S05 | 存疑 | 存疑 | 「基本格式」与原文 basic format 撞车; 待裁 (Q2 已因 S02 不通过) |
| Q1-S30 | 支持 (推导) | 无依据 (带引用 item_7d) | 分歧; 按判定表「带引用·无依据」会使 Q1 不通过; 待裁 |
| Q4-S36 | 支持 (措辞) | 存疑 | 分歧 (should→must, e.g.→穷举); 待裁 |
| Q1-S11 | 支持 | 部分在别处 | 不影响结论 |
| Q2-S16 | 无引用·属实 (指引) | 存疑 (指引指向 §4.4.1, 示例在 §4.4.2) | 指引不计入判据; Q2 已不通过 |
| Q2-S03、Q4-S02 | 无引用·需依据 | 无依据 (无引用) | 同一个意思; 按判据不计 |
| 其余部分在别处 7 条 | 相同 | 相同 | 不影响 |

## 5. 结论

- 照预登记: 核对者判存疑、判分者判事实错的两条 (Q2-S02、Q3-S16) 按「存疑从严, 裁定前不计为通过」处理, 逐条交协调方裁定。
- **Q3 不通过** (S16, 没有相反先例, 是最硬的一条); **Q2 不通过** (S02; 若沿用 2026-11-29 的 F-8 先例裁为不算错, 则 Q2 只剩存疑 S05 待裁); Q1 (S20、S30)、Q4 (S36) 待裁; Q5 通过 (但仍没有回答问题)。
- **按预登记判据 (5 题全过) 不达标: 最多 3 / 5; 即使 Q2-S02 沿用先例, 上限也是 4 / 5。Haiku 5.5 维持「未验证」, 不改标记、不建改配置的提交。** 只有协调方同时推翻 Q3-S16 与 Q2-S02 (并把 Q1、Q4、Q2-S05 都裁为通过) 才会改变结论。
- 失败归档: `../failures/p3_5_haiku_reaudit_attempt_1.md`。

**第二层 (判据之外)**: 上次记下的两个检索缺口都还在 —— Q2 仍没取到 `ch04#26` (4.4.2, 原例 2003-12), 15 个名额里 8 个仍是各域 `--DTC` spec 块; Q5 仍没取到 DM 的 7 个 Req 变量块, 结构化事实段仍不带 Core。
这次 Q2-S02 看来是从这个缺口来的 (判断, 没有做实验: 模型上下文里只有 4.4.1 的泛化句); Q3 的事实错是 AESMIE 不在上下文里时对 item_7c 的过度引申。上次 Q3 的问题 (把 QEVAL = SPONSOR 的一行叫作「客观」) 这次没有再出现。

## 6. 复盘 (规则 C, 这一小步)

- 保留: 预登记写在第一次提问之前; 线上答案原样存 JSON; 本机复原上下文并逐题对 `chunk_id` (5/5 一致), 补上了上次的缺口; 判分者全量判、任务书不带核对者结论; 核对者判定写在看到判分结果之前。
- 缺口: 同一组 5 题再问一次, 量的是同一套检索缺口下 Haiku 的转述稳定性; 两次都在检索缺块的题上出错, 不修检索 (F-1 / F-2) 而只换答题时机, 很难过「5 题全过」。
- 关键决定: 存疑不由核对者自己裁; 结论只写到「不达标」, 有分歧的四条交协调方, 并写明它们不影响结论。
