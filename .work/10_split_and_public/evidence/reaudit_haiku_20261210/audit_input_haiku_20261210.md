# 公开站抽检输入：Haiku 5.5 的 5 道题（2026-12-10 重跑）

来源：线上公开站 `https://sdtm.bojiang.org`（镜像 `bec18c1`，KB `kb-2026.11.28`），免费题通道，匿名访客，`POST /api/ask`，`model = "haiku-5-5"`。
核对者直接用 curl 提问，每题一次，原始 JSON 原样存在 `live/qN_resp.json`（请求体 `live/qN_req.json`，时间 `live/qN_time.txt`，提问前的 `/api/info` 在 `live/api_info.json`）。下面的答案是从 JSON 里原样取出的，没有拼接。
送给模型的上下文：`context/qN_messages.json`（本机按公开档复原；5 题的来源 `chunk_id` 与线上返回逐个相同、顺序相同，见 `../checkpoints/p3_5_haiku_reaudit_20261210.md`）。

---

## Q1

**问题**：AE 域中 AESER 与 AESEV 的区别是什么?

`model_used` = `claude-haiku-5-5`；`usage` = `{"prompt_tokens": 23120, "completion_tokens": 2082, "total_tokens": 25202}`；`truncated` = False；`continue_rounds` = 0

**答案**：

## AESER 与 AESEV 的区别

两者都是 AE 域的 Record Qualifier，但回答的问题不同：**AESEV 描述事件的严重程度（强度），AESER 描述事件是否满足法规定义的"严重不良事件"（SAE）标准。** 二者相互独立。

| 属性 | AESEV | AESER |
|---|---|---|
| Label | Severity/Intensity | Serious Event |
| Type | Char | Char |
| Role | Record Qualifier | Record Qualifier |
| Core | Perm | Exp |
| Controlled Terms | C66769 | C66742 |
| 取值 | MILD / MODERATE / SEVERE | 基于 C66742（Yes/No 类应答），具体取值名称见下 |

[Source: domains/AE/spec.md -- AESEV]
[Source: VARIABLE_INDEX.md -- AE — Adverse Events (Events)]

**1. 语义不同**

- **AESEV** 是强度等级。其 CDISC Notes 给出的示例为 "MILD"、"MODERATE"、"SEVERE"。C66769 中的取值为 MILD（C41338）、MODERATE（C41339）、SEVERE（C41340），且该 codelist 为非可扩展（Extensible: No）。[Source: domains/AE/spec.md -- AESEV] [Source: terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events]
- **AESER** 是法规严重性判定。C66742（No Yes Response）是一个是/否应答类 codelist，我在上下文中未看到其各取值的完整行，因此只能给出取值名称（如 Y、N），不附带单个取值的 NCI 代码。[Source: VARIABLE_INDEX.md -- AE — Adverse Events (Events)]

**2. 二者相互独立**

示例数据说明两者可以任意组合：

- 第 1 行：AESEV = SEVERE，AESER = N（严重但不构成 SAE）。
- 第 3 行：AESEV = MODERATE，AESER = Y，同时 AESHOSP、AESLIFE 为 Y（中等强度但构成 SAE）。

[Source: domains/AE/examples.md -- Example 1]

**3. 与严重性分类变量的关系**

AESER 是总体判定，下属的分类变量（AESCAN、AESCONG、AESDISAB、AESDTH、AESHOSP、AESLIFE、AESOD、AESMIE 等）说明判定依据。若 AESER 为 "Y"，至少有一个分类变量为 "Y"。若 CRF 仅在回答 "Serious?" 为 "Yes" 时才收集分类，这些分类变量可以为空。[Source: domains/AE/assumptions.md -- item_7]

**4. 与 AETOXGR 的关系**

在使用 CTCAE 等标准毒性分级的研究中，应使用 AETOXGR 代替 AESEV。通常 AESEV 与 AETOXGR 只填其一，但也可能两者都填。这一规则只涉及强度变量，不影响 AESER。[Source: domains/AE/assumptions.md -- item_7d]

**来源**（按返回顺序）：domains/AE/spec.md#26 ; domains/AE/spec.md#19 ; domains/AE/spec.md#60 ; domains/AE/spec.md#8 ; domains/AE/examples.md#0 ; VARIABLE_INDEX.md#24 ; domains/AE/assumptions.md#1 ; terminology/core/ae.md#3 ; domains/FA/examples.md#5 ; domains/AE/examples.md#3 ; domains/AE/assumptions.md#7 ; domains/AE/assumptions.md#10 ; domains/AE/assumptions.md#0 ; domains/CE/assumptions.md#1 ; domains/AE/assumptions.md#4

---

## Q2

**问题**：--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?

`model_used` = `claude-haiku-5-5`；`usage` = `{"prompt_tokens": 20113, "completion_tokens": 1094, "total_tokens": 21207}`；`truncated` = False；`continue_rounds` = 0

**答案**：

**结论：** 只知道年和月时，--DTC 应写成 `YYYY-MM`，即用连字符表示缺失的日部分，且不要填入推断的日期。例如 `2003-05`。

**依据：**

- ISO 8601 日期的基本格式为 `YYYY-MM-DD`，各组件之间用连字符分隔。SDTM 与 SDTMIG 要求使用扩展格式（带分隔符）。[Source: chapters/ch04_general_assumptions.md]
- 连字符的规定用途之一是"表示缺失的日期组件"。[Source: chapters/ch04_general_assumptions.md]
- 日期/时间变量属于字符型（Char），对应的 SDTM 片段为 DTC。[Source: chapters/ch04_general_assumptions.md]
- --DTC 的格式为 ISO 8601 datetime or interval，Role 为 Timing。[Source: model/02_observation_classes.md]

**需要说明的局限：** 检索到的上下文没有给出 `YYYY-MM` 的具体示例，也没有说明部分日期在 --DY 推导、时间比较等场景下的处理规则。上面的写法是根据格式规则推导出的，并非原文逐字给出。如需确认官方示例，建议查阅 chapters/ch04_general_assumptions.md 的 §4.4.1 全文，以及同文件中关于时间变量的其他小节。

**来源**（按返回顺序）：chapters/ch04_general_assumptions.md#25 ; domains/CP/spec.md#55 ; domains/DS/spec.md#12 ; domains/SC/spec.md#22 ; domains/SS/spec.md#20 ; domains/SR/spec.md#32 ; domains/ML/spec.md#22 ; domains/DD/spec.md#10 ; model/02_observation_classes.md#6 ; chapters/ch04_general_assumptions.md#27 ; domains/DV/spec.md#12 ; VARIABLE_INDEX.md#35 ; domains/DA/spec.md#25 ; VARIABLE_INDEX.md#77 ; domains/DM/spec.md#30

---

## Q3

**问题**：SUPPQUAL 什么情况下使用? 举一个 AE 的例子

`model_used` = `claude-haiku-5-5`；`usage` = `{"prompt_tokens": 23767, "completion_tokens": 2493, "total_tokens": 26260}`；`truncated` = False；`continue_rounds` = 0

**答案**：

## SUPPQUAL 的使用场景

SDTM 不允许新增变量。当需要记录标准变量之外的**非标准变量（NSV）**时，就用 Supplemental Qualifiers 模型，即 SUPP-- 数据集。它把这些变量及其值关联回父记录，适用于 Events、Findings、Interventions 类的通用观察数据集，以及 DM 和 SV 域 [Source: domains/SUPPQUAL/assumptions.md -- overview] [Source: chapters/ch08_relationships.md -- 8.4]。

几个关键规则：

- **一对一对应**：每个含有 sponsor 自定义变量的域对应一个单独的 SUPP-- 数据集，例如 suppdm.xpt、suppae.xpt。合并的 SUPPQUAL 单一数据集选项已被弃用 [Source: chapters/ch08_relationships.md -- 8.4.2]。
- **独立观察应单独记录**：数据若代表独立的观察，应作为单独的观察记录，而不是放进 SUPP-- [Source: domains/SUPPQUAL/assumptions.md -- overview]。
- **也用于归因（attribution）**：由特定评估者给出的主观判断（如"临床意义显著"），用 QEVAL 标明评估者角色（如 "SPONSOR"、"ADJUDICATION COMMITTEE"）。客观数据的 QEVAL 为空 [Source: domains/SUPPQUAL/assumptions.md -- overview]。
- **二次评估的处理**：若主要评估放在标准域中，二次评估（如adjudication）放入 SUPP--，QNAM 在标准变量名后追加 "1"；若变量名已满 8 个字符，则替换最后一个字符为 "1" [Source: chapters/ch04_general_assumptions.md -- 4.5.4]。
- **QVAL 必填**：SUPP-- 中不允许 QVAL 为空 [Source: domains/SUPPQUAL/spec.md -- QVAL]。

SUPP-- 的主要列包括 STUDYID、RDOMAIN、USUBJID、IDVAR、IDVARVAL、QNAM、QLABEL、QVAL、QORIG、QEVAL。

## AE 示例

AE 域没有"其他具有重要医学意义的 SAE"这类专门变量。若 CRF 收集了该类别的描述，应按 AE 假设中的规定，将其放入 SUPPAE，并使用标准 QNAM **AESOSP** [Source: domains/AE/assumptions.md -- item_7]。

以下示例来自 SUPPQUAL 的标准 Example 1（RDOMAIN = "AE"）：

**suppae.xpt**

| Row | STUDYID | RDOMAIN | USUBJID | IDVAR | IDVARVAL | QNAM | QLABEL | QVAL | QORIG | QEVAL |
|-----|---------|---------|---------|-------|----------|------|--------|------|-------|-------|
| 1 | 1996001 | AE | 99-401 | AESEQ | 1 | AESOSP | Other Medically Important SAE | Spontaneous Abortion | CRF | |
| 2 | 1996001 | AE | 99-401 | AESEQ | 1 | AETRTEM | Treatment Emergent Flag | N | Derived | SPONSOR |

[Source: domains/SUPPQUAL/examples.md -- Example 1]

解读：

- **IDVAR = AESEQ，IDVARVAL = 1**：这两行关联到 USUBJID 99-401 中 AESEQ 为 1 的那条 AE 记录。
- **Row 1**：把 CRF 上收集的"其他重要 SAE"描述（Spontaneous Abortion）以 AESOSP 形式保存。这是客观采集的数据，所以 QEVAL 为空。
- **Row 2**：AETRTEM（治疗后出现的标记）是 sponsor 推导的，QORIG 为 "Derived"，QEVAL 为 "SPONSOR"。

另外，AE 的二次评估也可以用 SUPPAE 表示。例如，adjudication committee 对同一条 AE 的严重程度、因果关系做了独立评估时，QNAM 会写成 AESEV1、AEREL1 等 [Source: chapters/ch04_general_assumptions.md -- 4.5.4]。

**来源**（按返回顺序）：domains/SUPPQUAL/assumptions.md#0 ; domains/AE/assumptions.md#1 ; domains/SUPPQUAL/spec.md#7 ; domains/AE/spec.md#20 ; chapters/ch04_general_assumptions.md#39 ; chapters/ch08_relationships.md#5 ; VARIABLE_INDEX.md#74 ; domains/AE/assumptions.md#10 ; domains/AE/assumptions.md#7 ; domains/SUPPQUAL/examples.md#0 ; domains/AE/assumptions.md#0 ; chapters/ch08_relationships.md#6 ; chapters/ch08_relationships.md#3 ; domains/AE/examples.md#2 ; domains/FA/examples.md#3

---

## Q4

**问题**：What is the purpose of the RELREC dataset and how are RELID values used?

`model_used` = `claude-haiku-5-5`；`usage` = `{"prompt_tokens": 24375, "completion_tokens": 1664, "total_tokens": 26039}`；`truncated` = False；`continue_rounds` = 0

**答案**：

## Purpose of RELREC

The Related Records (RELREC) dataset records relationships that were collected in the study but cannot be represented within a single general-observation-class dataset. It describes relationships in two ways:

- **Between records:** records for a subject, within or across domains. For example, an adverse event linked to specific concomitant medications or lab findings [Source: chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md, overview].
- **Between datasets:** dataset-level relationships, such as one-to-many or parent-child links between datasets that the sponsor split for analysis [Source: chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md, Dataset Relationship Example].

RELREC should be used only for explicit or collected relationships, or when information must be split across datasets. It is not needed for SUPP-- or CO records, which already carry the key variables of their parent records [Source: chapters/ch08_relationships.md §8.3].

Each RELREC record holds the keys that identify one record or group of records (STUDYID, RDOMAIN, USUBJID, IDVAR, IDVARVAL), plus the relationship identifier in RELID [Source: chapters/ch08_relationships.md §8.2].

## RELID

- **Label:** Relationship Identifier
- **Type:** Char
- **Role:** Record Qualifier
- **Core:** Req
- **Controlled Terms:** none

[Source: domains/RELREC/spec.md, RELID]

**How RELID is used:**

1. **It groups related records.** All RELREC records for the same USUBJID that share a RELID are considered related/associated [Source: domains/RELREC/spec.md, RELID].
2. **The sponsor assigns the value.** RELID can be any sponsor-chosen value. It is meaningful only within RELREC, and the SDTMIG recommends a standard naming convention (e.g., all letters, all numbers, or capitalized) [Source: chapters/ch08_relationships.md §8.2; domains/RELREC/spec.md].
3. **It is the same value across all records in one relationship.** The value must be identical for all related records within USUBJID [Source: chapters/ch08_relationships.md §8.2].
4. **A record can belong to more than one relationship.** In SDTMIG Example 1, AESEQ=5 appears under RELID "1" (with CM records 11 and 12) and again under RELID "2" (with LB records 47 and 48). Each RELID defines a separate set of relationships [Source: chapters/ch08_relationships.md §8.2.2].
5. **Grouping by RELID can be combined with --GRPID.** In Example 3, CMGRPID="COMBO1" stands in for two CM records, so the relationship is expressed in four rows instead of five [Source: chapters/ch08_relationships.md §8.2.2].
6. **For dataset-level relationships, RELID links the datasets.** In the TU/TR example, both rows have RELID "1", USUBJID and IDVARVAL are null, and RELTYPE (ONE/MANY) defines the hierarchy [Source: domains/RELREC/examples.md; chapters/ch08_relationships.md §8.3.1].
7. **In PK data, RELID groups PC and PP records.** Method A uses RELID values 1–4 to tie each PPGRPID to its related PCGRPID records [Source: domains/PC/examples.md, Method A].

**Model-level note:** SDTM v2.0 states that RELID must be unique within the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID), not only within USUBJID [Source: model/06_relationship_datasets.md, 6.1 RELREC].

**来源**（按返回顺序）：domains/RELREC/spec.md#6 ; domains/RELREC/spec.md#5 ; domains/RELREC/spec.md#7 ; domains/RELREC/spec.md#8 ; chapters/ch08_relationships.md#1 ; domains/RELREC/assumptions.md#0 ; model/06_relationship_datasets.md#1 ; chapters/ch08_relationships.md#2 ; chapters/ch08_relationships.md#0 ; VARIABLE_INDEX.md#63 ; domains/RELREC/examples.md#1 ; chapters/ch08_relationships.md#3 ; domains/TR/assumptions.md#2 ; domains/PC/examples.md#13 ; domains/TR/assumptions.md#1

---

## Q5

**问题**：Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?

`model_used` = `claude-haiku-5-5`；`usage` = `{"prompt_tokens": 25445, "completion_tokens": 1310, "total_tokens": 26755}`；`truncated` = False；`continue_rounds` = 0

**答案**：

The retrieved context does not let me list the Required (Core = Req) variables in DM, so I can't answer this authoritatively from it.

The context includes only two DM variable rows with Core values, both Permissible:

- **DMDTC** (Order 31): Core = Perm [Source: domains/DM/spec.md — DMDTC]
- **DMDY** (Order 32): Core = Perm [Source: domains/DM/spec.md — DMDY]

The Structured Facts list the 32 DM variable names but not their Core values. The model table in [Source: model/03_special_purpose_domains.md — 3.2.1 Demographics] gives Role and Notes for the SDTM v2.0 variables but no Core designation, and it is not the SDTMIG v3.4 domain specification.

To get the authoritative list, check the Core column for each of the 32 rows in [Source: domains/DM/spec.md]. The core definition is in [Source: chapters/ch04_general_assumptions.md — 4.1.5 SDTM Core Designations]: Req variables "must always be included in the dataset and cannot be null for any record."

**来源**（按返回顺序）：domains/DM/assumptions.md#1 ; domains/DM/spec.md#31 ; domains/DM/spec.md#32 ; domains/DM/spec.md#30 ; domains/DM/assumptions.md#0 ; chapters/ch04_general_assumptions.md#10 ; chapters/ch02_fundamentals.md#7 ; model/01_concepts_and_terms.md#6 ; chapters/ch04_general_assumptions.md#4 ; domains/DM/assumptions.md#6 ; model/03_special_purpose_domains.md#1 ; chapters/ch02_fundamentals.md#1 ; chapters/ch08_relationships.md#14 ; chapters/ch08_relationships.md#4 ; chapters/ch01_introduction.md#3

---
