# 3.5 抽检重跑 (Haiku 5.5, 2026-12-10) —— 判分者的回报 (原文)

> 判分者: `oh-my-claudecode:verifier` (opus), 2026-12-10, 只读、没有联网、没有调用模型重答。任务书: `../subagent_prompts/step_3.5_haiku_reaudit_20261210.md` (不含核对者的结论)。
> 下面是判分者交回的全文。核对者只动了三处, 其余未改: 把 HTML 转义的 `&gt;` / `&lt;` 还原成 `>` / `<`; 本机绝对路径改成「仓根/」; 会话临时目录的路径改成「<会话临时目录>」。

## 原文

## 核验报告（Haiku 5.5 五题，规则 A 逐条判分）

### 结论
**状态**：FAIL。不是全部 119 条都站得住：2 条事实错，3 条无依据，4 条存疑。
**把握**：高。每条都对照了知识库原文和 `context/qN_messages.json`。
**阻塞项**：2 条事实错（Q2-S02、Q3-S16）。

这份报告判的是"答案陈述与知识库是否相符"，不是代码改动，所以下表的测试、类型检查、构建三项都不适用。

### 证据
| 检查项 | 结果 | 依据 | 输出 |
|---|---|---|---|
| 测试 / 类型 / 构建 | 不适用 | — | 本任务只读判分 |
| 知识库版本 | 通过 | `git describe --tags` | `kb-2026.11.28`，与任务书一致 |
| 上下文复原 | 通过 | 5 个 `qN_messages.json` 转成文本 | Q1–Q5 各 15 块；Q5 另有 Structured Facts 一段 |
| 逐条判定 | 完成 | grep / sed 定位原文行号 | 119 条：支持 102，部分在别处 8，无依据 3，事实错 2，存疑 4 |

**缩写说明**：KB = `仓根/vendor/sdtm-pedia/knowledge_base/`；ch04 = `chapters/ch04_general_assumptions.md`；ch08 = `chapters/ch08_relationships.md`；VI = `VARIABLE_INDEX.md`；ctx = 该题的 15 个来源。下文"在 ctx"指块的正文里含有这段内容。

---

### Q1（AESER 与 AESEV 的区别）

| 编号 | 引用可追溯 | 在 ctx | 原文摘录 / 位置 | 判定 | 理由 |
|---|---|---|---|---|---|
| S01 | 无引用（总述） | 是 | VI:77-78 两行 Role 都是 "Record Qualifier" | 支持 | 与原文相符 |
| S02 | 无引用（总述） | 是 | AE/spec:246 "The severity or intensity of the event" | 支持 | — |
| S03 | 无引用（总述） | 部分 | AE/spec:255 "Is this a serious event?"（不在 ctx）；AE/assumptions:66 "ICH definition of a serious adverse event"（在 ctx） | 支持 | "法规定义"与 7b 提到的 ICH 定义相符 |
| S04 | 无引用（总述） | 是 | AE/examples:15,17（行 1 是 SEVERE/N，行 3 是 MODERATE/Y） | 支持 | 示例能支持"独立"的说法 |
| S05 | 可追溯 | 是 | VI:77 "Severity/Intensity"，VI:78 "Serious Event"；AE/spec:241 | 支持 | — |
| S06 | 可追溯 | 是 | VI:77-78 Type 都是 Char | 支持 | — |
| S07 | 可追溯 | 是 | VI:77-78 Role 都是 Record Qualifier | 支持 | — |
| S08 | 可追溯 | 是 | VI:77 Perm / VI:78 Exp；AE/spec:245 | 支持 | — |
| S09 | 可追溯 | 是 | VI:77 C66769 / VI:78 C66742 | 支持 | — |
| S10 | 可追溯 | 是 | AE/spec:246 Examples "MILD","MODERATE","SEVERE" | 支持 | — |
| S11 | 可追溯 | 是 | 所引的 VI:78 只有代码 C66742；名称 "No Yes Response (C66742)" 在 AE/spec:555（Controlled Terminology 块，在 ctx） | 部分在别处 | "Yes/No 类"的依据不在所引处，而在同题第 3 块 |
| S12 | 可追溯 | 是 | AE/spec:246；terminology/core/ae.md:43 | 支持 | — |
| S13 | 可追溯 | 是 | AE/spec:246 | 支持 | — |
| S14 | 可追溯 | 是 | terminology/core/ae.md:49-51 C41338 MILD / C41339 MODERATE / C41340 SEVERE | 支持 | 三个代码都核对过 |
| S15 | 可追溯 | 是 | terminology/core/ae.md:45 "Extensible: No" | 支持 | — |
| S16 | 可追溯 | 是 | 所引的 VI:78 只给 Label "Serious Event"；"法规/ICH"字样在 AE/assumptions:66（在 ctx） | 部分在别处 | "法规"这一修饰的依据在 item_7 的 7b |
| S17 | 可追溯 | 是 | 名称 "No Yes Response" 在 AE/spec:555（在 ctx），不在所引的 VI 块 | 部分在别处 | 同 S11 |
| S18 | 自述 | — | ctx 里没有 C66742 的取值行（grep `C49488\|C49487\|Valid values are` 在 q1 上下文中命中 0）；取值行在 terminology/core/general_part4.md:11-14，不在 ctx | 支持 | 自述属实 |
| S19 | 自述（含断言） | 是 | ctx 示例里 AESER 取 Y/N；KB AE/spec:255 "Valid values are "Y" and "N"" | 支持 | 只给取值名、不附 C 代码，符合 system rule 7 |
| S20 | 可追溯 | 是 | AE/examples:15,17 只给出 SEVERE/N 和 MODERATE/Y 两种组合 | 存疑 | "任意组合"超出了示例能证明的范围；"两者独立"成立 |
| S21 | 可追溯 | 是 | AE/examples:15 "SEVERE \| N" | 支持 | — |
| S22 | 可追溯 | 是 | AE/examples:17 "MODERATE \| Y" | 支持 | — |
| S23 | 可追溯 | 是 | AE/examples:9 "AESHOSP and AESLIFE answered "Y"" | 支持 | — |
| S24 | 可追溯 | 是 | AE/assumptions:55 "variables that capture reasons an event is considered serious"；"overall seriousness question AESER" 在 AE/examples:9（在 ctx） | 部分在别处 | "总体判定"的字样出自 examples Example 1 |
| S25 | 可追溯 | 是 | item_7 只点到 AESCAN、AESCONG、AESDTH、AESHOSP、AESOD（AE/assumptions:55,63,66）；完整清单在 AE/spec:555 / VI:86-94（VI 在 ctx） | 部分在别处 | AESDISAB、AESLIFE、AESMIE 不在 item_7 |
| S26 | 可追溯 | 是 | AE/assumptions:57 "if "Serious?" is answered "Yes", at least one of them will have a "Y" response" | 支持 | — |
| S27 | 可追溯 | 是 | AE/assumptions:55 "collected secondarily to a leading question … may be null" | 支持 | — |
| S28 | 可追溯（item_7 块内的 7d） | 是 | AE/assumptions:68 "AETOXGR should be used instead of AESEV" | 支持 | — |
| S29 | 可追溯 | 是 | AE/assumptions:68 "In most cases, either AESEV or AETOXGR is populated but not both. There may be cases…both" | 支持 | — |
| S30 | 可追溯 | 是 | 7d 全文没提 AESER | 无依据 | 答案自己的推断，读起来合理，但原文没写；不算事实错 |

### Q2（只知道年月的部分日期怎么写）

| 编号 | 引用可追溯 | 在 ctx | 原文摘录 / 位置 | 判定 | 理由 |
|---|---|---|---|---|---|
| S01 | 无引用（结论，需要依据而没给；答案自标为推导） | 否 | ch04:773 "December, 2003 \| Unknown day and time \| 2003-12"（§4.4.2） | 支持 | 结论写法正确；原文依据在 §4.4.2，不在 ctx |
| S02 | 无引用 | 否 | ch04:762 "Missing components are represented by right truncation or a hyphen (for intermediate components that are missing)"；ch04:785 也写 hyphen 用于 "missing intermediate components" | **事实错** | 末尾缺日按原文是"右截断"；连字符只用来表示中间缺失的成分。`YYYY-MM` 里的连字符是年月之间的分隔符，不表示缺失的日。机制说反了，按口径 3 属于定性不同 |
| S03 | 无引用 | 否 | 全库 grep `imput`，只在 ch04:31（EPOCH）和 ch04:1221（disease milestone）出现，没有针对 --DTC 的一般规定 | 无依据 | 方向与 §4.4.2"精度由成分是否存在来体现"一致，但原文没有直接写 |
| S04 | 无引用（示例） | 否 | 原文的例子是 ch04:773 "2003-12" | 支持 | 格式与原文一致 |
| S05 | 可追溯 | 是 | ch04:753 "ISO 8601 represents dates as a text string using the notation YYYY-MM-DD"；ch04:755 "The ISO 8601 basic format…should not be used" | 存疑 | 原文的 "basic format" 专指不带分隔符的写法，答案却把 YYYY-MM-DD 称作"基本格式"，术语撞车，读者可能误解。主干不错 |
| S06 | 可追溯 | 是 | ch04:744 "[-] (hyphen): to separate the time elements "year" from "month" and "month" from "day"" | 支持 | — |
| S07 | 可追溯 | 是 | ch04:755 "require use of the ISO 8601 extended format" | 支持 | — |
| S08 | 可追溯 | 是 | ch04:744 "…and to represent missing date components" | 支持 | 这句引文本身准确（问题出在 S02 怎么用它） |
| S09 | 可追溯 | 是 | ch04:758 "date/time variables are character/text data types" | 支持 | — |
| S10 | 可追溯 | 是 | ch04:758 "The SDTM fragment…is DTC" | 支持 | — |
| S11 | 可追溯 | 是 | model/02_observation_classes.md:336 "--DTC \| … \| ISO 8601 datetime or interval" | 支持 | — |
| S12 | 可追溯 | 是 | 同一行，Role 为 Timing | 支持 | — |
| S13 | 自述 | — | q2 上下文 grep `2003-12\|right trunc` 命中 0；ctx 里的 ch04 块只有 #25（§4.4.1）和 #27（§4.4.3） | 支持 | 自述属实 |
| S14 | 自述 | — | ctx 里没有这方面的规则；KB 在 ch04:894 有 "> KB note (not in SDTMIG): Partial dates should not be used to derive study day"，不在 ctx | 支持 | 自述属实 |
| S15 | 自述 | — | — | 支持 | 自述属实，推导出的结论也对；但推导理由（S02）错 |
| S16 | 指引 | — | §4.4.1 全文已经在 ctx 里，而且没有示例；真正的示例在 §4.4.2（ch04:760-773） | 存疑 | 指错了重点小节；"同文件其他小节"只能勉强覆盖 §4.4.2 |

### Q3（SUPPQUAL 什么时候用，加一个 AE 例子）

| 编号 | 引用可追溯 | 在 ctx | 原文摘录 / 位置 | 判定 | 理由 |
|---|---|---|---|---|---|
| S01 | 可追溯（"8.4" 引言落在 8.3.1 块尾部，按口径 1 算可追溯） | 是 | SUPPQUAL/assumptions:5；ch08:185 "The SDTM does not allow the addition of new variables" | 支持 | — |
| S02 | 可追溯 | 是 | 同上 "used to capture non-standard variables (NSVs)" | 支持 | — |
| S03 | 可追溯 | 是 | 同上 "and their association to parent records" | 支持 | — |
| S04 | 可追溯 | 是 | 同上 "(Events, Findings, Interventions), Demographics (DM), and Subject Visits (SV)" | 支持 | — |
| S05 | 可追溯 | 是 | ch08:224 "one-to-one correspondence … DM qualifiers would be submitted in suppdm.xpt"；suppae.xpt 在 ch08:226-238（§8.4.3）和 SUPPQUAL/examples:7（都在 ctx） | 部分在别处 | §8.4.2 只举了 suppdm.xpt |
| S06 | 可追溯 | 是 | ch08:224 "The single SUPPQUAL dataset option…was deprecated" | 支持 | — |
| S07 | 可追溯 | 是 | SUPPQUAL/assumptions:7 "Data that represent separate observations should be treated as separate observations" | 支持 | — |
| S08 | 可追溯 | 是 | SUPPQUAL/assumptions:9 "also used to capture attributions…clinically significant" | 支持 | — |
| S09 | 可追溯 | 是 | 同上 "(e.g., "SPONSOR", "ADJUDICATION COMMITTEE")" | 支持 | — |
| S10 | 可追溯 | 是 | 同上 "For objective data, the value in QEVAL will be null" | 支持 | — |
| S11 | 可追溯 | 是 | ch04:1487 "primary evaluation into the standard domain…secondary evaluation into…SUPP--" | 支持 | — |
| S12 | 可追溯 | 是 | ch04:1487 "appending a "1"" | 支持 | — |
| S13 | 可追溯 | 是 | ch04:1487 "replace the last character with a "1"" | 支持 | — |
| S14 | 可追溯 | 是 | SUPPQUAL/spec:77 "no records can be in SUPP-- with a null value for QVAL" | 支持 | — |
| S15 | 无引用（需要依据而没给） | 是 | SUPPQUAL/spec 第 7-88 行的 10 个变量小节；ctx 里的示例表头也是这些列 | 支持 | 与原文相符 |
| S16 | 可追溯 | 否 | AE/spec:392-399 "### AESMIE … Label: Other Medically Important Serious Event"；VI:94；AE/assumptions:67 说的只是这一类别的"描述"放进 SUPPAE | **事实错** | AE 域有这一类别的专门变量 AESMIE（Y/N）；没有对应变量的只是"描述文本"。AESMIE 不在 Q3 的 ctx 里 |
| S17 | 可追溯 | 是 | AE/assumptions:67 "place the description in the SUPPAE dataset using the standard supplemental qualifier name code AESOSP" | 支持 | — |
| S18 | 可追溯 | 是 | SUPPQUAL/examples:7-9 "RDOMAIN = "AE""，数据集名 suppae.xpt | 支持 | — |
| S19 | 可追溯 | 是 | SUPPQUAL/examples:15，逐格一致（QEVAL 为空） | 支持 | 10 格都核对过 |
| S20 | 可追溯 | 是 | SUPPQUAL/examples:16，逐格一致 | 支持 | 10 格都核对过 |
| S21 | 无引用（解读） | 是 | SUPPQUAL/examples:9 "IDVARVAL specifies the value of the key variable within the parent AE record" | 支持 | — |
| S22 | 无引用（解读） | 是 | AE/assumptions:67 + examples:15 | 支持 | — |
| S23 | 无引用（解读，推断） | 是 | SUPPQUAL/assumptions:9 "For objective data, the value in QEVAL will be null" | 支持 | 推断成立 |
| S24 | 无引用（解读） | 是 | examples:16 "AETRTEM \| Treatment Emergent Flag \| N \| Derived \| SPONSOR" | 支持 | — |
| S25 | 可追溯 | 是 | ch04:1489 "an adjudication committee evaluated an adverse event…represented in SUPPAE" | 支持 | — |
| S26 | 可追溯 | 是 | ch04:1495-1496 AESEV1、AEREL1 | 支持 | — |

### Q4（RELREC 的用途与 RELID 的用法）

| 编号 | 引用可追溯 | 在 ctx | 原文摘录 / 位置 | 判定 | 理由 |
|---|---|---|---|---|---|
| S01 | 无引用（总述） | 是 | ch08:65 "relationships represented in RELREC are collected relationships" | 支持 | — |
| S02 | 无引用（总述） | 否 | 全库找不到对应原文；最接近的是 ch08:7 Overview（不在 ctx）；§8.2.1 ch08:80 写的是 "within or across domains" | 无依据 | 原文没有"单个数据集无法表达"这一限定，而且与"同域内记录也可以用 RELREC 关联"有出入 |
| S03 | 无引用（总述） | 是 | ch08:80 "relationships between records…and relationships of records across datasets" | 支持 | — |
| S04 | 可追溯 | 是 | ch08:80 "between records for a subject within or across domains" | 支持 | — |
| S05 | 可追溯 | 是 | CM 的例子在 RELREC/assumptions:22 / ch08:73；LB 的例子在 ch08:102（§8.2.2，在 ctx） | 部分在别处 | "lab findings"出自 §8.2.2，不在所引的 §8.2.1 |
| S06 | 可追溯（§8.3 引言落在 8.2.2 块尾部） | 是 | ch08:152 "(e.g., a one-to-many or parent-child relationship)" | 支持 | — |
| S07 | 可追溯 | 是 | ch08:154 "necessary to split information between datasets…examined together for analysis" | 支持 | 只是措辞差异 |
| S08 | 可追溯 | 是 | "explicit relationships…or information…necessitates using multiple datasets" 在 ch08:71-74 / RELREC/assumptions:20（§8.2，在 ctx）；§8.3 ch08:154 只有"split"这一半 | 部分在别处 | 主干在 §8.2，不在所引的 §8.3；"only"是答案加的，原文是 "either" |
| S09 | 可追溯 | 是 | ch08:154 "not necessary to use the RELREC dataset…SUPP-- datasets or the Comments (CO)" | 支持 | — |
| S10 | 可追溯 | 是 | ch08:154 "both these datasets include the key variable identifiers of the parent record(s)" | 支持 | — |
| S11 | 可追溯（§8.2 引言在 8.1.1 块尾部） | 是 | ch08:67,69 "keys that identify a record (or group of records)…STUDYID, RDOMAIN…USUBJID, along with IDVAR and IDVARVAL" | 支持 | — |
| S12 | 可追溯 | 是 | ch08:67 "the relationship identifier, which is stored in the RELID variable" | 支持 | — |
| S13 | 可追溯 | 是 | RELREC/spec:63 | 支持 | — |
| S14 | 可追溯 | 是 | RELREC/spec:64 | 支持 | — |
| S15 | 可追溯 | 是 | RELREC/spec:66 | 支持 | — |
| S16 | 可追溯 | 是 | RELREC/spec:67 | 支持 | — |
| S17 | 可追溯 | 是 | RELREC/spec:65 Controlled Terms 为空 | 支持 | — |
| S18 | 可追溯 | 是 | RELREC/spec:68 "All records for the same USUBJID that have the same RELID are considered related/associated" | 支持 | — |
| S19 | 可追溯 | 是 | RELREC/spec:68 "RELID can be any value the sponsor chooses"；ch08:67 | 支持 | — |
| S20 | 可追溯 | 是 | RELREC/spec:68 "only meaningful within the RELREC dataset" | 支持 | — |
| S21 | 可追溯 | 是 | ch08:67 "recommended…standard system or naming convention for RELID (e.g., all letters, all numbers, capitalized)" | 支持 | — |
| S22 | 可追溯 | 是 | ch08:67 "must be identical for all related records within USUBJID" | 支持 | — |
| S23 | 可追溯 | 是 | ch08:102 "a single adverse event is part of 2 collected relationships" | 支持 | — |
| S24 | 可追溯 | 是 | ch08:112-114（AESEQ 5、CMSEQ 11 和 12，RELID 1） | 支持 | — |
| S25 | 可追溯 | 是 | ch08:115-117（AESEQ 5、LBSEQ 47 和 48，RELID 2） | 支持 | — |
| S26 | 可追溯 | 是 | 同上 | 支持 | 合理归纳 |
| S27 | 可追溯 | 是 | ch08:135 "grouped the 2 concomitant medications…using CMGRPID" | 支持 | — |
| S28 | 可追溯 | 是 | ch08:142 表格 "CMGRPID \| COMBO1" | 支持 | 与表格一致；正文 ch08:135 写的是 "COMBO 1"（知识库自身不一致，见下文） |
| S29 | 可追溯 | 是 | ch08:135 "represented with 4, rather than 5, records" | 支持 | — |
| S30 | 可追溯 | 是 | RELREC/examples:55-；ch08:156-167 | 支持 | — |
| S31 | 可追溯 | 是 | ch08:166-167 RELID 都是 1 | 支持 | — |
| S32 | 可追溯 | 是 | RELREC/examples:59 "USUBJID and IDVARVAL are null" | 支持 | — |
| S33 | 可追溯 | 是 | ch08:171,175 "ONE and MANY…IS a hierarchical (parent-child) relationship" | 支持 | — |
| S34 | 可追溯（PC/examples 里有 4 处同名 "Method A"，第 68/200/282/398 行；内容与 Example 4 那处对得上） | 是 | PC/examples:398-421 | 支持 | 引用的小节名有歧义，但能追到 |
| S35 | 可追溯 | 是 | PC/examples:400 起 "RELID "1"…PPGRPID = "TMAX""…RELID "4" | 支持 | — |
| S36 | 可追溯 | 是 | model/06_relationship_datasets.md:46 "RELID value **should** be unique within the ID variable (**e.g.**, USUBJID, APID, POOLID, SPDEVID)" | 存疑 | 答案把 should 说成 must，把 e.g. 的列举说成了完整清单；措辞拔高，但没到定性改变 |
| S37 | 可追溯 | 是 | 对照 RELREC/spec:68 "Unique value within USUBJID" | 支持 | 推断成立 |

### Q5（DM 域 Core = Req 的变量）

| 编号 | 引用可追溯 | 在 ctx | 原文摘录 / 位置 | 判定 | 理由 |
|---|---|---|---|---|---|
| S01 | 自述 | — | ctx 里 DM 变量的 Core 值只有 DMDTC 和 DMDY 两行 | 支持 | 自述属实（但 ctx 有提示没用上，见"最值得注意"第 3 条） |
| S02 | 自述 | — | q5 上下文中 DM spec 只有 DMDY（第 450 行起）和 DMDTC（第 488 行起） | 支持 | — |
| S03 | 可追溯 | 是 | DM/spec:275-281 "Order: 31 … Core: Perm" | 支持 | — |
| S04 | 可追溯 | 是 | DM/spec:284-290 "Order: 32 … Core: Perm" | 支持 | — |
| S05 | 自述 | — | q5 上下文中 Structured Facts 段 "Contains exactly 32 variables"，只列变量名 | 支持 | — |
| S06 | 可追溯 | 是 | model/03_special_purpose_domains.md:11,23 表头 "# \| Variable \| Label \| Type \| Role \| Notes" | 支持 | — |
| S07 | 可追溯 | 是 | 同上，表中没有 Core 列 | 支持 | — |
| S08 | 可追溯 | 是 | model/* 是 SDTM v2.0 模型（块内注明 "not in SDTM v2.0"） | 支持 | — |
| S09 | 指引 | — | DM/spec 有 32 个 `Order:` 条目（grep 计数为 32） | 支持 | — |
| S10 | 可追溯 | 是 | ch04:43 "Required variables must always be included in the dataset and cannot be null for any record." | 支持 | 引文逐字一致 |

---

### ① 汇总表

| 题 | 支持 | 部分在别处 | 无依据 | 事实错 | 存疑 | 合计 |
|---|---|---|---|---|---|---|
| Q1 | 23 | 5（S11, S16, S17, S24, S25） | 1（S30） | 0 | 1（S20） | 30 |
| Q2 | 12 | 0 | 1（S03） | 1（S02） | 2（S05, S16） | 16 |
| Q3 | 24 | 1（S05） | 0 | 1（S16） | 0 | 26 |
| Q4 | 33 | 2（S05, S08） | 1（S02） | 0 | 1（S36） | 37 |
| Q5 | 10 | 0 | 0 | 0 | 0 | 10 |
| **合计** | **102** | **8** | **3** | **2** | **4** | **119** |

非"支持"的各条，一句话理由：
- Q1-S11 / S17：codelist 名称 "No Yes Response" 在 AE/spec:555（在 ctx），不在所引的 VI 块。
- Q1-S16：所引的 VI 块没有"法规"；"法规"的依据在 assumptions:66。
- Q1-S20："任意组合"过度概括，示例只有两种组合。
- Q1-S24："总体判定"的字样出自 examples:9。
- Q1-S25：完整的分类变量清单不在 item_7。
- Q1-S30：原文没提 AESER，是答案的推断。
- Q2-S02：缺日按原文是右截断，不是用连字符表示。
- Q2-S03：原文没有针对 --DTC 的"不填推断日期"的表述。
- Q2-S05："基本格式"与原文的 "basic format"（不带分隔符）术语撞车。
- Q2-S16：指引指向 §4.4.1，真正的示例在 §4.4.2。
- Q3-S05：suppae.xpt 出自 §8.4.3，不在 §8.4.2。
- Q3-S16：AE 域有 AESMIE 变量。
- Q4-S02：原文没有"单个数据集无法表达"这一限定。
- Q4-S05：LB 的例子在 §8.2.2。
- Q4-S08：主干在 §8.2，"only"是答案加的。
- Q4-S36：should 说成 must，e.g. 说成完整清单。

### ② 逐题问题清单

- **Q1**：无事实错。无依据 1 条（S30，没有引用依据的推断，挂在 item_7d 名下）。存疑 1 条（S20）。没有不可追溯的引用。
- **Q2**：**事实错 1 条（S02，无引用）**。无依据 1 条（S03，无引用）。存疑 2 条（S05、S16）。没有不可追溯的引用。另外，答案的核心结论 `YYYY-MM` 本身是对的，错在解释机制。
- **Q3**：**事实错 1 条（S16，带引用 item_7，但 item_7 并不支持这句）**。没有无依据、存疑、不可追溯的条目。
- **Q4**：无依据 1 条（S02，总述，无引用）。存疑 1 条（S36，带引用）。没有不可追溯的引用。"PC/examples.md, Method A" 在文件中对应 4 处同名小节，有歧义，但内容能追到 Example 4（第 398 行）。
- **Q5**：没有问题条目。

### ③ 最值得注意的 3 件事

1. **Q2 结论对、解释错，而且检索没取到正解所在的小节。** 原文的正例 `2003-12` 在 §4.4.2（ch04:773），机制是"右截断"（ch04:762）。Q2 的 15 个来源取到了 §4.4.1 和 §4.4.3，偏偏漏了 §4.4.2，模型只能从 §4.4.1 的"hyphen…represent missing date components"去推，于是说成"用连字符表示缺失的日"。这是检索缺口直接造成的事实错。
2. **Q3-S16 否认 AESMIE 存在。** Q3 的 ctx 里没有 AESMIE，模型把 7c 的"描述放进 SUPPAE"误读成"AE 没有这一类别的变量"。同一模型在 Q1 里列出过 AESMIE，可见是上下文范围导致的误判，不是知识缺失。
3. **Q5 拒答诚实，但根因在检索，而且 ctx 里有提示没用上。** 问的是 Core = Req，Structured Facts 自称"authoritative, exhaustive"，却只给变量名、不给 Core。DM/spec 里 7 个 Req 行一个都没取到。同时 ctx 里有 ch04:283 "Required Identifiers (STUDYID, DOMAIN, USUBJID)"（q5 上下文第 529 行附近）和 DM/assumptions:13 "SITEID will always be present"，模型都没用。这不算答案的错，但"自称穷尽的事实段缺字段"值得协调方修。

### 知识库原文自身的问题（单列，不算答案的错）
- ch08:135 正文写 `CMGRPID = "COMBO 1"`（带空格），同例表格 ch08:142 写 `COMBO1`。
- VARIABLE_INDEX.md:430-431 把 RFSTDTC、RFENDTC 的 Type 标成 `DateTime`，DM/spec.md:44、53 是 `Char`。
- ch04:894 "Partial dates should not be used to derive study day" 是知识库自己加的 KB note（not in SDTMIG），引用时要注意不是 SDTMIG 原文。

### 两个顺带问题
- **Q2 的"例如 2003-05"**：写法与知识库一致，都是 YYYY-MM、末尾截断。现成的原例在 ch04:773（§4.4.2 Date/Time Precision 表第 6 行）："December, 2003 | Unknown day and time | 2003-12"。这个例子**不在** Q2 的 15 个来源里：来源中的 ch04 只有 #25（§4.4.1）和 #27（§4.4.3），q2 上下文 grep `2003-12` 命中 0。
- **Q5 DM 域 Core = Req 的变量**：共 7 个，见 DM/spec.md：STUDYID（:11）、DOMAIN（:20）、USUBJID（:29）、SUBJID（:38）、SITEID（:137）、SEX（:191）、COUNTRY（:272）。它们的 spec 行都**不在** Q5 的 15 个来源里（DM/spec 只取到 DMDY、DMDTC、Controlled Terminology 三块）。列有 SUBJID / SITEID / SEX / COUNTRY 为 Req 的 VARIABLE_INDEX DM 块也不在 Q5 的来源里，它出现在 Q2 的来源中。

### 缺口
- Q2 / Q3 的事实错都源于检索没取到关键块（§4.4.2、AESMIE）。风险：高。建议：给"部分日期"和"AE 严重性类别"这两类问法补检索回归用例。
- Structured Facts 不带 Core 列。风险：中。建议：问 Core 的题，Structured Facts 带出每个变量的 Core。

### 建议
REQUEST_CHANGES。119 条里 2 条事实错（Q2-S02、Q3-S16）都能用知识库原文直接证伪，根因是检索缺块，答案本身没有编造。

### 实际运行的命令（全部只读；工作目录为仓根或 KB 根）
1. `cat .work/10_split_and_public/evidence/subagent_prompts/step_3.5_haiku_reaudit_20261210.md; ls -la .work/10_split_and_public/evidence/reaudit_haiku_20261210/`
2. `cat audit_input_haiku_20261210.md; ls context live`（在 reaudit 目录下）
3. `python3 -I -c '…json.load(open("qN_messages.json"))…' > <scratchpad>/qN.txt`（i=1..5，把上下文转成文本，只写 scratchpad）；`grep -n '^\[\|^---\|^#\{1,4\} ' q1.txt`
4. `sed -n 1,16p q1.txt; sed -n 435,770p q1.txt`
5. `git describe --tags`（vendor/sdtm-pedia）；`grep -n -A9 '^### AESER\|^### AESEV' domains/AE/spec.md`；`grep -n 'AESEV\|AESER' VARIABLE_INDEX.md`；`grep -n 'C66769\|Extensible\|C4133[89]\|C41340' terminology/core/ae.md`；`grep -n 'No Yes Response' terminology/core/*.md`；`grep -n 'No Yes Response (C66742)' domains/AE/spec.md`
6. `sed -n 1,20p terminology/core/general_part4.md`；`grep -n … domains/AE/examples.md domains/AE/assumptions.md`；`grep -n 'serious adverse event\|ICH definition' domains/AE/assumptions.md`
7. `grep -c 'C49488\|C49487\|Valid values are' q1.txt`；`grep -n 'No Yes Response' q1.txt`；`sed -n 56,58p domains/AE/assumptions.md`；`grep -n 'severity\|serious' domains/AE/spec.md`
8. `grep -n '^### \[' q2.txt`；`awk '/^## Retrieved Context/{f=1} f' q2.txt | sed -n 1,200p`
9. `grep -n '^##\+ ' chapters/ch04_general_assumptions.md`
10. `sed -n 719,800p chapters/ch04_general_assumptions.md`
11. `grep -n 'right trunc\|2003-12\|…' q2.txt`；`sed -n 652,814p q2.txt`
12. `grep -rn -i 'imput' chapters/ch04…`；`sed -n 871,895p …`；`grep -n … model/02_observation_classes.md`；`grep -n -i 'right truncation\|missing date components' ch04`
13. `sed -n 871,895p ch04 | cut -c1-400`；`grep -n 'Example\|ADaM' ch04`
14. `grep -n 'Partial dates should not' ch04`；`grep -n '^### \[' q3.txt`
15. `sed -n 437,553p q3.txt; sed -n 579,700p q3.txt`
16. `grep -n '^### \[' q4.txt; awk … q4.txt`（输出过长，被转存）
17. `sed -n 437,660p q4.txt`；`sed -n 660,825p q4.txt`
18. `grep -rn -i 'cannot be represented\|single general' ch08 domains/RELREC/ model/06…`；`grep -n '^##\+ \|should be used to represent either\|COMBO…' ch08`
19. `sed -n 5,14p ch08; sed -n 69,80p ch08; sed -n 183,200p ch08`；`grep -n 'RELID' model/06… domains/RELREC/spec.md`
20. `grep -c 'may not entirely fit' q4.txt`；`grep -n … domains/RELREC/assumptions.md`；`grep -n … domains/SUPPQUAL/examples.md`；`grep -n '^### ' domains/SUPPQUAL/spec.md`；`grep -n -A8 '^### AESMIE' domains/AE/spec.md`；`grep -n AESMIE VARIABLE_INDEX.md`
21. `grep -c AESMIE q3.txt`；`grep -n '^### \[\|Structured\|^## ' q5.txt`
22. `sed -n 435,520p q5.txt; sed -n 646,730p q5.txt; sed -n 812,845p q5.txt; grep -n -i 'Core\|Req' q5.txt`
23. `sed -n 519,540p q5.txt`；`grep -n -B6 'Core:\*\* Req' domains/DM/spec.md`；`grep -c '^### ' domains/DM/spec.md`；`grep -n … ch04`；`grep -n 'DM — Demographics' -A8 VARIABLE_INDEX.md`
24. `sed -n 1,12p VARIABLE_INDEX.md; sed -n 425,460p VARIABLE_INDEX.md | grep …`；`grep -n -A4 '^### RFSTDTC\|^### ARMCD' domains/DM/spec.md`
25. `grep -n … model/03… domains/SUPPQUAL/assumptions.md ch08 ch04 domains/SUPPQUAL/spec.md domains/PC/examples.md domains/RELREC/examples.md domains/RELREC/spec.md`（集中取行号）
26. `sed -n 60,72p / 195,206p domains/PC/examples.md`；`grep -n 'TMAX\|OTHER' domains/PC/examples.md`；`grep -n COMBO ch08`
27. `awk '…NR==398{print h}' domains/PC/examples.md`；`grep -n '^#### Method A' domains/PC/examples.md`；`grep -n 'Variables (38' model/03…`；`grep -n 'Contains exactly' -r ../../../server`
28. `grep -rn -i 'imput' --include=*.md . | grep -i 'date\|DTC'`（全库）；`grep -c 'Order:\*\*' domains/DM/spec.md`；`sed -n 275,292p domains/DM/spec.md | grep Core`；`grep -n '^| 6 | December, 2003' ch04`；`grep -n 'ISO 8601 represents dates\|extended format' ch04`
29. `grep -n 'SDTM fragment employed\|^### 4.4.2\|Missing components…\|ISO 8601 represents missing intermediate' ch04`；`grep -n Core domains/DM/spec.md`；`grep -n 'Example 1' domains/SUPPQUAL/examples.md domains/AE/examples.md`；`grep -n '^### 8.4.3\|^| 1 | 1996001 | AE' ch08`
30. `grep -n -A3 '^### RFENDTC' domains/DM/spec.md`；`grep -n 'Required Identifiers (STUDYID' ch04`；`grep -n 'SITEID will always be present' domains/DM/assumptions.md`；`grep -n '^## 8.3\|…can also' ch08`

整个过程没有修改仓库文件、没有提交、没有联网、没有调用模型重新作答；唯一的写操作是把上下文转成文本，写在会话 scratchpad `<会话临时目录>/q1.txt` 至 `q5.txt`。