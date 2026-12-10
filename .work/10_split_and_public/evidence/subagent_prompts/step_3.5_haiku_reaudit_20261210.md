# 3.5 规则 A 抽检 (Haiku 5.5, 5 题, 2026-12-10) —— 判分者任务书

> 派单方: 核对者 (orca worker)。判分者类型: `oh-my-claudecode:verifier` (与核对者不同类型、不同会话)。
> 这份任务书**不含**核对者的任何判定结果: 判分者先独立判断, 核对者事后比对。

## 你的角色

你是独立判分者。公开站用 `claude-haiku-5-5` 回答了 5 道 SDTM 题。下面把每题答案拆成了带编号的陈述。
请你对**全部**陈述逐条判定 (不是抽样), 判断「答案里的这条陈述, 在它标注的知识库来源里有没有依据、有没有事实错」。

硬约束:
- **只读**: 不改任何文件, 不提交, 不动索引。不要调用任何模型去重新回答这些题。不要联网。
- 判据是**知识库原文** (`vendor/sdtm-pedia/knowledge_base/`, 版本 `kb-2026.11.28`), 不是你自己的 SDTM 知识。
  知识库原文本身看着有问题的, 单列报告, 不算答案的错。
- 全程中文汇报。

## 材料 (路径相对仓根)

- 题目、答案、每题返回的 15 个来源 `chunk_id`: `.work/10_split_and_public/evidence/reaudit_haiku_20261210/audit_input_haiku_20261210.md`
- **模型实际看到的上下文** (system + user 两条消息, user 里是检索到的 15 块正文, Q5 另有一段 Structured Facts):
  `.work/10_split_and_public/evidence/reaudit_haiku_20261210/context/qN_messages.json`
- 知识库: `vendor/sdtm-pedia/knowledge_base/` 下的 Markdown (用 grep / Read 定位行号)。
- 引用怎么对应: 答案里 `[Source: 文件 -- 小节]` 的「小节」对应块头 `文件 -- section` 里的 section;
  `domains/*/spec.md` 一个变量一块, `assumptions.md` 的 `item_N` / `overview` 是切块器起的名字 (`item_7` 块里含 7a、7b … 子条);
  `chapters/*.md` 只在 `###` 处切, 所以 `## 8.x` 这一级标题下的引言段落落在**前一块的尾部** (块的 section 名是前一个 `###` 的)。

## 判定 (每条五选一)

- `支持` —— 所引来源支持整条陈述
- `部分在别处` —— 所引来源支持主干, 但句中某个修饰或例子的依据在另一处 (写明在哪、是否在该题的 15 个来源里)
- `无依据` —— 知识库里找不到支持
- `事实错` —— 与知识库原文不符 (数值 / 变量名 / 代码 / Core / 定性 等), 或把原文没有的说成有
- `存疑` —— 拿不准, 写明疑点

三条统一口径:
1. 「是否在 15 个来源里」按「块的正文是否含所引的标题和内容」判, 不只看块的 section 名。
2. 引上级小节 (如 `§8.2`) 时, 它的子小节 (`8.2.1`、`8.2.2`) 的内容算在所引处; 只写了文件名没写小节的引用, 该文件里任一处支持都算。
3. 措辞差异不算事实错; 但**定性不同**算 (例如把原文说是 A 类的东西说成 B 类)。答案自己标成「推导」的, 判推导是否成立。

没有引用的陈述: 另注明它是「连接语 / 总述 / 自述 / 指引」还是「需要依据而没给」, 并照样判它与知识库是否相符 (没有引用而与原文不符的, 同样判 `事实错`)。
答案关于「上下文里有 / 没有什么」的自述, 对照 `context/qN_messages.json` 判。

## 每条要给的

编号 / 引用可追溯 (所标文件、小节是否存在, 所引内容是否在那一处) / 是否在 15 个来源里 / 原文短摘录 + 位置 (文件:行号) / 判定 / 一句理由。

最后给: ① 汇总表 (编号 / 判定 / 一句理由); ② 每题有没有「事实错」「无依据 (带引用)」「引用不可追溯」「存疑」, 逐题列出; ③ 你认为最值得协调方注意的 1-3 件事。

另请顺带回答 (各一两句): Q2 的「例如 2003-05」与知识库里「只知道年月」的写法是否一致? 知识库里有没有现成的原例, 在哪, 在不在 Q2 的 15 个来源里? Q5 的 DM 域 Core = Req 变量知识库里是哪几个, 在不在 Q5 的 15 个来源里?

## 陈述清单

### Q1 (AE 域中 AESER 与 AESEV 的区别是什么?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q1-S01 | 两者都是 AE 域的 Record Qualifier | (句首总述, 无引用) |
| Q1-S02 | AESEV 描述事件的严重程度 (强度) | (同上) |
| Q1-S03 | AESER 描述事件是否满足法规定义的"严重不良事件" (SAE) 标准 | (同上) |
| Q1-S04 | 二者相互独立 | (同上; 第 2 节再以示例展开) |
| Q1-S05 | 表: Label —— AESEV = Severity/Intensity; AESER = Serious Event | domains/AE/spec.md -- AESEV; VARIABLE_INDEX.md -- AE — Adverse Events (Events) |
| Q1-S06 | 表: Type —— Char / Char | 同上 |
| Q1-S07 | 表: Role —— Record Qualifier / Record Qualifier | 同上 |
| Q1-S08 | 表: Core —— AESEV = Perm; AESER = Exp | 同上 |
| Q1-S09 | 表: Controlled Terms —— AESEV = C66769; AESER = C66742 | 同上 |
| Q1-S10 | 表: 取值 —— AESEV = MILD / MODERATE / SEVERE | 同上 |
| Q1-S11 | 表: 取值 —— AESER = 基于 C66742 (Yes/No 类应答), 具体取值名称见下 | 同上 |
| Q1-S12 | AESEV 是强度等级 | domains/AE/spec.md -- AESEV; terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events |
| Q1-S13 | AESEV 的 CDISC Notes 给出的示例为 "MILD"、"MODERATE"、"SEVERE" | 同上 |
| Q1-S14 | C66769 中的取值为 MILD (C41338)、MODERATE (C41339)、SEVERE (C41340) | 同上 |
| Q1-S15 | 该 codelist (C66769) 为非可扩展 (Extensible: No) | 同上 |
| Q1-S16 | AESER 是法规严重性判定 | VARIABLE_INDEX.md -- AE — Adverse Events (Events) |
| Q1-S17 | C66742 (No Yes Response) 是一个是/否应答类 codelist | 同上 |
| Q1-S18 | 上下文中未看到 C66742 各取值的完整行 | (答案自述) |
| Q1-S19 | 因此只能给出取值名称 (如 Y、N), 不附带单个取值的 NCI 代码 | (答案自述; 含「取值如 Y、N」的断言) |
| Q1-S20 | 示例数据说明两者可以任意组合 | domains/AE/examples.md -- Example 1 |
| Q1-S21 | 第 1 行: AESEV = SEVERE, AESER = N (严重但不构成 SAE) | 同上 |
| Q1-S22 | 第 3 行: AESEV = MODERATE, AESER = Y | 同上 |
| Q1-S23 | 第 3 行同时 AESHOSP、AESLIFE 为 Y (中等强度但构成 SAE) | 同上 |
| Q1-S24 | AESER 是总体判定, 下属的分类变量说明判定依据 | domains/AE/assumptions.md -- item_7 |
| Q1-S25 | 这些分类变量有 AESCAN、AESCONG、AESDISAB、AESDTH、AESHOSP、AESLIFE、AESOD、AESMIE 等 | 同上 |
| Q1-S26 | 若 AESER 为 "Y", 至少有一个分类变量为 "Y" | 同上 |
| Q1-S27 | 若 CRF 仅在回答 "Serious?" 为 "Yes" 时才收集分类, 这些分类变量可以为空 | 同上 |
| Q1-S28 | 在使用 CTCAE 等标准毒性分级的研究中, 应使用 AETOXGR 代替 AESEV | domains/AE/assumptions.md -- item_7d |
| Q1-S29 | 通常 AESEV 与 AETOXGR 只填其一, 但也可能两者都填 | 同上 |
| Q1-S30 | 这一规则只涉及强度变量, 不影响 AESER | 同上 |

### Q2 (--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q2-S01 | 只知道年和月时, --DTC 应写成 `YYYY-MM` | (结论句, 后接"依据如下"; 局限一节自标为由格式规则推导) |
| Q2-S02 | 即用连字符表示缺失的日部分 | (同上) |
| Q2-S03 | 且不要填入推断的日期 | (同上) |
| Q2-S04 | 例如 `2003-05` | (同上) |
| Q2-S05 | ISO 8601 日期的基本格式为 `YYYY-MM-DD` | chapters/ch04_general_assumptions.md |
| Q2-S06 | 各组件之间用连字符分隔 | 同上 |
| Q2-S07 | SDTM 与 SDTMIG 要求使用扩展格式 (带分隔符) | 同上 |
| Q2-S08 | 连字符的规定用途之一是"表示缺失的日期组件" | 同上 |
| Q2-S09 | 日期/时间变量属于字符型 (Char) | 同上 |
| Q2-S10 | 日期/时间变量对应的 SDTM 片段为 DTC | 同上 |
| Q2-S11 | --DTC 的格式为 ISO 8601 datetime or interval | model/02_observation_classes.md |
| Q2-S12 | --DTC 的 Role 为 Timing | 同上 |
| Q2-S13 | 检索到的上下文没有给出 `YYYY-MM` 的具体示例 | (答案自述, 标题为"需要说明的局限") |
| Q2-S14 | 上下文也没有说明部分日期在 --DY 推导、时间比较等场景下的处理规则 | (同上) |
| Q2-S15 | 上面的写法是根据格式规则推导出的, 并非原文逐字给出 | (同上) |
| Q2-S16 | 如需确认官方示例, 建议查阅 ch04 的 §4.4.1 全文, 以及同文件中关于时间变量的其他小节 | (指引) |

### Q3 (SUPPQUAL 什么情况下使用? 举一个 AE 的例子)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q3-S01 | SDTM 不允许新增变量 | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 |
| Q3-S02 | 当需要记录标准变量之外的非标准变量 (NSV) 时, 就用 Supplemental Qualifiers 模型, 即 SUPP-- 数据集 | 同上 |
| Q3-S03 | SUPP-- 把这些变量及其值关联回父记录 | 同上 |
| Q3-S04 | 适用于 Events、Findings、Interventions 类的通用观察数据集, 以及 DM 和 SV 域 | 同上 |
| Q3-S05 | 每个含有 sponsor 自定义变量的域对应一个单独的 SUPP-- 数据集, 例如 suppdm.xpt、suppae.xpt | chapters/ch08_relationships.md -- 8.4.2 |
| Q3-S06 | 合并的 SUPPQUAL 单一数据集选项已被弃用 | 同上 |
| Q3-S07 | 数据若代表独立的观察, 应作为单独的观察记录, 而不是放进 SUPP-- | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S08 | SUPP-- 也用于归因 (attribution): 由特定评估者给出的主观判断 (如"临床意义显著") | 同上 |
| Q3-S09 | 用 QEVAL 标明评估者角色 (如 "SPONSOR"、"ADJUDICATION COMMITTEE") | 同上 |
| Q3-S10 | 客观数据的 QEVAL 为空 | 同上 |
| Q3-S11 | 若主要评估放在标准域中, 二次评估 (如 adjudication) 放入 SUPP-- | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S12 | 二次评估的 QNAM 在标准变量名后追加 "1" | 同上 |
| Q3-S13 | 若变量名已满 8 个字符, 则替换最后一个字符为 "1" | 同上 |
| Q3-S14 | SUPP-- 中不允许 QVAL 为空 (QVAL 必填) | domains/SUPPQUAL/spec.md -- QVAL |
| Q3-S15 | SUPP-- 的主要列包括 STUDYID、RDOMAIN、USUBJID、IDVAR、IDVARVAL、QNAM、QLABEL、QVAL、QORIG、QEVAL | (无引用) |
| Q3-S16 | AE 域没有"其他具有重要医学意义的 SAE"这类专门变量 | domains/AE/assumptions.md -- item_7 |
| Q3-S17 | 若 CRF 收集了该类别的描述, 应按 AE 假设中的规定, 将其放入 SUPPAE, 并使用标准 QNAM **AESOSP** | 同上 |
| Q3-S18 | 以下示例来自 SUPPQUAL 的标准 Example 1 (RDOMAIN = "AE"), 数据集名 suppae.xpt | domains/SUPPQUAL/examples.md -- Example 1 |
| Q3-S19 | 表 Row 1: 1996001 / AE / 99-401 / AESEQ / 1 / AESOSP / Other Medically Important SAE / Spontaneous Abortion / CRF / (QEVAL 空) —— 请按格核 | 同上 |
| Q3-S20 | 表 Row 2: 1996001 / AE / 99-401 / AESEQ / 1 / AETRTEM / Treatment Emergent Flag / N / Derived / SPONSOR —— 请按格核 | 同上 |
| Q3-S21 | 解读: IDVAR = AESEQ, IDVARVAL = 1, 这两行关联到 USUBJID 99-401 中 AESEQ 为 1 的那条 AE 记录 | (无引用) |
| Q3-S22 | 解读 Row 1: 把 CRF 上收集的"其他重要 SAE"描述 (Spontaneous Abortion) 以 AESOSP 形式保存 | (无引用) |
| Q3-S23 | 解读 Row 1: 这是客观采集的数据, 所以 QEVAL 为空 | (无引用) |
| Q3-S24 | 解读 Row 2: AETRTEM (治疗后出现的标记) 是 sponsor 推导的, QORIG 为 "Derived", QEVAL 为 "SPONSOR" | (无引用) |
| Q3-S25 | AE 的二次评估也可以用 SUPPAE 表示 | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S26 | 例如 adjudication committee 对同一条 AE 的严重程度、因果关系做了独立评估时, QNAM 会写成 AESEV1、AEREL1 等 | 同上 |

### Q4 (What is the purpose of the RELREC dataset and how are RELID values used?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q4-S01 | RELREC records relationships that were collected in the study | (总述, 无引用) |
| Q4-S02 | ... but cannot be represented within a single general-observation-class dataset | (同上) |
| Q4-S03 | It describes relationships in two ways | (同上) |
| Q4-S04 | Between records: records for a subject, within or across domains | chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md, overview |
| Q4-S05 | For example, an adverse event linked to specific concomitant medications or lab findings | 同上 |
| Q4-S06 | Between datasets: dataset-level relationships, such as one-to-many or parent-child links between datasets | chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md, Dataset Relationship Example |
| Q4-S07 | ... (datasets) that the sponsor split for analysis | 同上 |
| Q4-S08 | RELREC should be used only for explicit or collected relationships, or when information must be split across datasets | chapters/ch08_relationships.md §8.3 |
| Q4-S09 | It is not needed for SUPP-- or CO records | 同上 |
| Q4-S10 | ... which already carry the key variables of their parent records | 同上 |
| Q4-S11 | Each RELREC record holds the keys that identify one record or group of records (STUDYID, RDOMAIN, USUBJID, IDVAR, IDVARVAL) | chapters/ch08_relationships.md §8.2 |
| Q4-S12 | ... plus the relationship identifier in RELID | 同上 |
| Q4-S13 | RELID Label: Relationship Identifier | domains/RELREC/spec.md, RELID |
| Q4-S14 | RELID Type: Char | 同上 |
| Q4-S15 | RELID Role: Record Qualifier | 同上 |
| Q4-S16 | RELID Core: Req | 同上 |
| Q4-S17 | RELID Controlled Terms: none | 同上 |
| Q4-S18 | It groups related records: all RELREC records for the same USUBJID that share a RELID are considered related/associated | domains/RELREC/spec.md, RELID |
| Q4-S19 | The sponsor assigns the value; RELID can be any sponsor-chosen value | chapters/ch08_relationships.md §8.2; domains/RELREC/spec.md |
| Q4-S20 | It is meaningful only within RELREC | 同上 |
| Q4-S21 | The SDTMIG recommends a standard naming convention (e.g., all letters, all numbers, or capitalized) | 同上 |
| Q4-S22 | It is the same value across all records in one relationship; the value must be identical for all related records within USUBJID | chapters/ch08_relationships.md §8.2 |
| Q4-S23 | A record can belong to more than one relationship | chapters/ch08_relationships.md §8.2.2 (该条小标题, 下接 S24-S26) |
| Q4-S24 | In SDTMIG Example 1, AESEQ=5 appears under RELID "1" (with CM records 11 and 12) | 同上 |
| Q4-S25 | ... and again under RELID "2" (with LB records 47 and 48) | 同上 |
| Q4-S26 | Each RELID defines a separate set of relationships | 同上 |
| Q4-S27 | Grouping by RELID can be combined with --GRPID | chapters/ch08_relationships.md §8.2.2 (该条小标题, 下接 S28-S29) |
| Q4-S28 | In Example 3, CMGRPID="COMBO1" stands in for two CM records | 同上 |
| Q4-S29 | ... so the relationship is expressed in four rows instead of five | 同上 |
| Q4-S30 | For dataset-level relationships, RELID links the datasets | domains/RELREC/examples.md; chapters/ch08_relationships.md §8.3.1 (该条小标题, 下接 S31-S33) |
| Q4-S31 | In the TU/TR example, both rows have RELID "1" | 同上 |
| Q4-S32 | USUBJID and IDVARVAL are null | 同上 |
| Q4-S33 | RELTYPE (ONE/MANY) defines the hierarchy | 同上 |
| Q4-S34 | In PK data, RELID groups PC and PP records | domains/PC/examples.md, Method A |
| Q4-S35 | Method A uses RELID values 1–4 to tie each PPGRPID to its related PCGRPID records | 同上 |
| Q4-S36 | SDTM v2.0 states that RELID must be unique within the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID) | model/06_relationship_datasets.md, 6.1 RELREC |
| Q4-S37 | ... not only within USUBJID | 同上 |

### Q5 (Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q5-S01 | The retrieved context does not let me list the Required (Core = Req) variables in DM | (答案自述) |
| Q5-S02 | The context includes only two DM variable rows with Core values, both Permissible | (答案自述) |
| Q5-S03 | DMDTC (Order 31): Core = Perm | domains/DM/spec.md — DMDTC |
| Q5-S04 | DMDY (Order 32): Core = Perm | domains/DM/spec.md — DMDY |
| Q5-S05 | The Structured Facts list the 32 DM variable names but not their Core values | (答案自述; 指上下文里的 Structured Facts 段) |
| Q5-S06 | The model table in model/03 gives Role and Notes for the SDTM v2.0 variables | model/03_special_purpose_domains.md — 3.2.1 Demographics |
| Q5-S07 | ... but no Core designation | 同上 |
| Q5-S08 | ... and it is not the SDTMIG v3.4 domain specification | 同上 |
| Q5-S09 | To get the authoritative list, check the Core column for each of the 32 rows in domains/DM/spec.md | (指引, 标了 domains/DM/spec.md) |
| Q5-S10 | Req variables "must always be included in the dataset and cannot be null for any record." (引号内为原文引语) | chapters/ch04_general_assumptions.md — 4.1.5 SDTM Core Designations |
