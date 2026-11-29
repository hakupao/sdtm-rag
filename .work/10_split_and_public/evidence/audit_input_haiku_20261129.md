# 公开站抽检输入：Haiku 5.5 的 5 道题（2026-11-29）

来源：线上公开站 `https://sdtm.bojiang.org`（镜像 `66cb55d`，KB `kb-2026.11.28`），免费题通道，模型 `claude-haiku-5-5`（响应里的 `model_used`）。
采集方式：协调方在主人的浏览器里以主人的身份提问。Q1 是在界面上点示例题问的（流式接口），答案取自浏览器本地保存的对话；Q2–Q5 是调用 `/api/ask` 拿到的 JSON。
答案正文是协调方从浏览器里分段取出后拼起来的；Q4 中间一段取出时把半角等号临时换成了全角，这里已换回半角。拼接处如有个别字符出入，以语义为准。
每题附的是该题返回的 15 个来源的 `chunk_id`（按返回顺序）。

---

## Q1

**问题**：AE 域中 AESER 与 AESEV 的区别是什么?

**答案**：

## AESER 与 AESEV 的区别

两者都是 AE 域中的 Record Qualifier，但回答的问题不同：**AESEV 描述严重程度（intensity），AESER 描述是否属于法规定义的严重不良事件（seriousness）**。

| 属性 | AESEV | AESER |
|---|---|---|
| Label | Severity/Intensity | Serious Event |
| Type | Char | Char |
| Role | Record Qualifier | Record Qualifier |
| Core | Perm | Exp |
| Controlled Terms | (AESEV) C66769 | C66742 |
| 含义 | 事件的严重程度或强度 | 事件是否为严重事件（SAE）的总体标志 |

[Source: domains/AE/spec.md -- AESEV]
[Source: VARIABLE_INDEX.md — AE — Adverse Events (Events)]

**AESEV（严重程度）**
- CDISC Notes 给出的示例值为 "MILD"、"MODERATE"、"SEVERE"。
- 受控术语为 C66769（Severity/Intensity Scale for Adverse Events），取值为 MILD、MODERATE、SEVERE。
[Source: domains/AE/spec.md -- AESEV]
[Source: terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events]
- 若研究使用 CTCAE 等标准毒性分级，应使用 AETOXGR 替代 AESEV。通常二者只填一个，但也可能需要同时填写。
[Source: domains/AE/assumptions.md -- item_7]

**AESER（是否严重）**
- 这是总体的严重性判定，受控术语为 C66742（No Yes Response）。
[Source: domains/AE/spec.md -- Controlled Terminology]
- 具体的严重性原因由一组类别变量给出，如 AESDTH（导致死亡）、AESHOSP（需要住院或延长住院）、AESLIFE（危及生命）、AESDISAB、AESCONG、AESMIE 等，它们同样使用 C66742。
[Source: VARIABLE_INDEX.md — AE — Adverse Events (Events)]
- 当 CRF 以"Serious?"为先导问题时，若答"否"，各类别变量可为空；若答"是"，至少应有一个类别变量为 "Y"。
[Source: domains/AE/assumptions.md -- item_7]
- 在示例中，AESER 为 "Y" 时才检查各严重性类别变量；如 AESHOSP、AESLIFE 为 "Y"。
[Source: domains/AE/examples.md -- Example 1]

**小结**
- AESEV 回答"事件有多重"（轻/中/重），用于临床强度评估。
- AESER 回答"事件是否满足法规意义上的严重标准"，并通过 AESDTH、AESHOSP 等类别变量说明依据。
- 两者相互独立：一个重度（SEVERE）事件不一定是严重事件，反之亦然。这一结论由两个变量的定义推导得出，知识库中没有对此作出明确的陈述。

**来源**：domains/AE/spec.md#26 ; domains/AE/spec.md#19 ; domains/AE/spec.md#60 ; domains/AE/spec.md#8 ; domains/AE/examples.md#0 ; VARIABLE_INDEX.md#24 ; domains/AE/assumptions.md#1 ; terminology/core/ae.md#3 ; domains/FA/examples.md#5 ; domains/AE/examples.md#3 ; domains/AE/assumptions.md#7 ; domains/AE/assumptions.md#10 ; domains/AE/assumptions.md#0 ; domains/CE/assumptions.md#1 ; domains/AE/assumptions.md#4

---

## Q2

**问题**：--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?

**答案**：

**结论：** 知识库中的规则允许对缺失的日期成分省略，缺失部分用连字符（`-`）占位。按年月填写时，日部分省略，写作 `YYYY-MM`，例如 `2003-12`。

依据如下：

- ISO 8601 日期格式为 `YYYY-MM-DD`，并且 `[-]`（连字符）用于分隔年、月、日，也用于表示缺失的日期成分 **[Source: chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables]**。
- 变量本身为 Char 类型，Role 为 Timing，Controlled Terms 为 "ISO 8601 datetime or interval" **[Source: model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes]**。

**需要注意的限制：**

- 所有 ISO 8601 表示中都不允许使用空格 **[Source: chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables]**。
- 必须使用扩展格式（带连字符和冒号分隔符），不能使用基本格式（无分隔符）**[Source: chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables]**。
- 不要用占位值补齐缺失的日（如 `2003-12-00` 或 `2003-12-01`），这样会把缺失的数据伪装成完整日期。

**知识库的局限：** 检索到的上下文没有给出 `YYYY-MM` 的具体示例，也没有明确规定部分日期的写法。上面的 `YYYY-MM` 是根据格式规则推导出来的，不是原文直接给出的规定。如需确认，应查阅 SDTMIG v3.4 中关于部分日期（partial date）的完整规则。

**来源**：chapters/ch04_general_assumptions.md#25 ; domains/CP/spec.md#55 ; domains/DS/spec.md#12 ; domains/SC/spec.md#22 ; domains/SS/spec.md#20 ; domains/SR/spec.md#32 ; domains/ML/spec.md#22 ; domains/DD/spec.md#10 ; model/02_observation_classes.md#6 ; chapters/ch04_general_assumptions.md#27 ; domains/DV/spec.md#12 ; VARIABLE_INDEX.md#35 ; domains/DA/spec.md#25 ; VARIABLE_INDEX.md#77 ; domains/DM/spec.md#30

---

## Q3

**问题**：SUPPQUAL 什么情况下使用? 举一个 AE 的例子

**答案**：

## SUPPQUAL 的使用场景

SDTM 不允许新增变量。当研究中有标准变量无法容纳的**非标准变量（NSV）**，或需要记录某条记录的**归因（attribution）**时，就用 Supplemental Qualifiers 模型（SUPP--）把这些信息与父记录关联起来。适用的父数据集包括 Events、Findings、Interventions 类域、DM 和 SV [Source: domains/SUPPQUAL/assumptions.md -- overview] [Source: chapters/ch08_relationships.md -- 8.4 Relating Non-standard Variable Values to a Parent Domain]。

主要用于两类情况：

1. **补充限定信息（NSV）**：标准域中没有对应变量的额外信息，例如 AE 的 "Other Medically Important SAE" 描述。
2. **归因/主观评价**：由特定评价者给出的判断，例如研究者之外的裁定委员会对严重程度或因果关系的独立评价。QEVAL 记录评价者角色，客观数据的 QEVAL 为空 [Source: domains/SUPPQUAL/assumptions.md -- overview]。

几个要点：

- 每个父域对应一个独立的 SUPP-- 数据集，如 suppae.xpt，不再使用已废弃的单一 SUPPQUAL 数据集 [Source: chapters/ch08_relationships.md -- 8.4.2 Submitting Supplemental Qualifiers in Separate Datasets]。
- 同一父记录的同一 QNAM 不应重复出现。若两个评价者对同一事项给出不同判断，应使用不同的 QNAM，例如 "AETRTEMI" 和 "AETRTEMA" [Source: domains/SUPPQUAL/assumptions.md -- overview]。
- 标准域中保留主要评价，次要评价放入 SUPP--，QNAM 在原变量名后追加 "1"。若原变量名已是 8 个字符，则替换最后一个字符为 "1"，如 AEREL → AEREL1，AERELNST → AERELNS1 [Source: chapters/ch04_general_assumptions.md -- 4.5.4 Evaluators in the Interventions and Events Observation Classes]。
- QVAL 为必填项，SUPP-- 中不允许 QVAL 为空 [Source: domains/SUPPQUAL/spec.md -- QVAL]。

## AE 示例

**示例 1：补充 NSV 与客观派生值**

同一受试者 99-401 的 AESEQ=1 记录有两条 SUPPAE 记录 [Source: domains/SUPPQUAL/examples.md -- Example 1]：

| Row | STUDYID | RDOMAIN | USUBJID | IDVAR | IDVARVAL | QNAM | QLABEL | QVAL | QORIG | QEVAL |
|-----|---------|---------|---------|-------|----------|------|--------|------|-------|-------|
| 1 | 1996001 | AE | 99-401 | AESEQ | 1 | AESOSP | Other Medically Important SAE | Spontaneous Abortion | CRF | |
| 2 | 1996001 | AE | 99-401 | AESEQ | 1 | AETRTEM | Treatment Emergent Flag | N | Derived | SPONSOR |

- 第 1 行：AE 标准变量中没有 "其他重要严重事件" 的描述位，因此用 AESOSP 存放。
- 第 2 行：治疗期间发生标志是派生的，由 SPONSOR 评价，因此 QORIG 为 Derived，QEVAL 为 SPONSOR。

**示例 2：多评价者归因（裁定委员会）**

研究者的评价保留在 ae.xpt 中，裁定委员会的评价放入 suppae.xpt，IDVAR=AESEQ、IDVARVAL=3 [Source: chapters/ch04_general_assumptions.md -- 4.5.4 Evaluators in the Interventions and Events Observation Classes]：

| QNAM | QLABEL | QVAL | QORIG | QEVAL |
|------|--------|------|-------|-------|
| AESEV1 | Severity/ Intensity | MILD | CRF | ADJUDICATION COMMITTEE |
| AEREL1 | Causality | POSSIBLY RELATED | CRF | ADJUDICATION COMMITTEE |
| AERELNS1 | Relationship to Non-study Treatment | Possibly related to aspirin use | CRF | ADJUDICATION COMMITTEE |

这里 AERELNS1 而非 AERELNST1，是因为 AERELNST 已达 8 个字符，需替换最后一位。

**来源**：domains/SUPPQUAL/assumptions.md#0 ; domains/AE/assumptions.md#1 ; domains/SUPPQUAL/spec.md#7 ; domains/AE/spec.md#20 ; chapters/ch04_general_assumptions.md#39 ; chapters/ch08_relationships.md#5 ; VARIABLE_INDEX.md#74 ; domains/AE/assumptions.md#10 ; domains/AE/assumptions.md#7 ; domains/SUPPQUAL/examples.md#0 ; domains/AE/assumptions.md#0 ; chapters/ch08_relationships.md#6 ; chapters/ch08_relationships.md#3 ; domains/AE/examples.md#2 ; domains/FA/examples.md#3

---

## Q4

**问题**：What is the purpose of the RELREC dataset and how are RELID values used?

**答案**：

## Purpose of the RELREC Dataset

The Related Records (RELREC) dataset describes relationships that the sponsor has collected between records, and it does so in two forms:

- **Peer-record relationships:** links between records for a subject, either within a domain or across domains. Examples include an AE linked to the concomitant medications taken to treat it, or an AE linked to specific lab findings. [Source: chapters/ch08_relationships.md §8.2]
- **Dataset-level relationships:** links between entire datasets, such as a one-to-many parent-child relationship between TU and TR. [Source: chapters/ch08_relationships.md §8.3]

RELREC should represent either explicit relationships (for example, a con-med taken as a result of an AE) or information that has been split across multiple datasets and must be examined together. Relationships must be collected, either through explicit CRF references or checkboxes, or through CRF design (for example, vital signs captured during an exercise stress test). [Source: domains/RELREC/assumptions.md, "Relating Peer Records"]

RELREC is not needed for SUPP-- or CO records. Those datasets already carry the key variables of their parent records. [Source: chapters/ch08_relationships.md §8.3]

## Structure and Key Variables

Each RELREC record identifies one record, or a group of records, in a related domain. The key variables are:

- **STUDYID, RDOMAIN, USUBJID**, which identify the record's domain and subject
- **IDVAR and IDVARVAL**, which identify the specific record(s) (for example, IDVAR = AESEQ, IDVARVAL = 5, or IDVAR = CMGRPID, IDVARVAL = COMBO1)
- **RELID**, which groups the related records
- **RELTYPE**, which is used only for dataset-level relationships (ONE or MANY) [Source: domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1]

## How RELID Is Used

**Definition (SDTMIG v3.4):** RELID is a Char variable with Role = Record Qualifier and Core = Req. It is a unique value within USUBJID that identifies the relationship. All records for the same USUBJID that share the same RELID are considered related or associated. [Source: domains/RELREC/spec.md, RELID]

**Key rules:**

- **Sponsor-assigned:** The value can be any value the sponsor chooses. It is only meaningful within the RELREC dataset. [Source: domains/RELREC/spec.md]
- **Must be identical across related records:** The sponsor chooses the value, but it must be the same for all records in the same relationship within a USUBJID. [Source: chapters/ch08_relationships.md §8.2]
- **Naming convention:** The sponsor is recommended to use a standard convention, such as all letters, all numbers, or capitalized values. [Source: chapters/ch08_relationships.md §8.2]
- **Scope of ID variable:** The Model 06 description states that RELID is unique within the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID). [Source: model/06_relationship_datasets.md §6.1]

**Worked example (SDTMIG 8.2.2, Example 1):** One AE (AESEQ = 5) is linked to two CM records under RELID "1" and to two LB records under RELID "2". Because the same AE participates in two separate collected relationships, it appears under two different RELID values. There is no relationship between the LB and CM records themselves. [Source: chapters/ch08_relationships.md §8.2.2]

**Example 2:** The same AE and the same CM and LB records all share RELID "1", which means all of them are in one relationship. [Source: chapters/ch08_relationships.md §8.2.2]

**Dataset-level example:** For TU and TR, USUBJID and IDVARVAL are null. Both records carry RELID "1", and RELTYPE = ONE (TU) and MANY (TR) describe the parent-child hierarchy. [Source: domains/RELREC/examples.md, Example 1]

**来源**：domains/RELREC/spec.md#6 ; domains/RELREC/spec.md#5 ; domains/RELREC/spec.md#7 ; domains/RELREC/spec.md#8 ; chapters/ch08_relationships.md#1 ; domains/RELREC/assumptions.md#0 ; model/06_relationship_datasets.md#1 ; chapters/ch08_relationships.md#2 ; chapters/ch08_relationships.md#0 ; VARIABLE_INDEX.md#63 ; domains/RELREC/examples.md#1 ; chapters/ch08_relationships.md#3 ; domains/TR/assumptions.md#2 ; domains/PC/examples.md#13 ; domains/TR/assumptions.md#1

---

## Q5

**问题**：Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?

**答案**：

The retrieved context does not contain the Core designation for most DM variables, so I can't list the Req variables with confidence.

What the context does establish:

- DM has 32 variables in the SDTMIG v3.4 specification: STUDYID, DOMAIN, USUBJID, SUBJID, RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFCSTDTC, RFCENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, SITEID, INVID, INVNAM, BRTHDTC, AGE, AGEU, SEX, RACE, ETHNIC, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, ACTARMUD, COUNTRY, DMDTC, DMDY. [Source: structured facts, domains/DM/spec.md]
- The two variables whose Core value appears in the retrieved spec rows are both Perm: DMDY (Order 32, Core: Perm) [Source: domains/DM/spec.md -- DMDY] and DMDTC (Order 31, Core: Perm) [Source: domains/DM/spec.md -- DMDTC].
- The SDTMIG core definition is that a Req variable is basic to record identification (essential keys and a topic variable) or necessary to make the record meaningful, and must always be populated [Source: chapters/ch04_general_assumptions.md -- 4.1.5 SDTM Core Designations].
- The model table in model/03_special_purpose_domains.md lists Role, not Core, for each DM variable, so it cannot answer this question [Source: model/03_special_purpose_domains.md -- 3.2.1 Demographics].

To get the definitive list, read the Core column of the DM variable table in domains/DM/spec.md and filter for "Req". Rows with Core = Req there are the authoritative answer. If you can share those rows, I can list the Req variables with citations.

**来源**：domains/DM/assumptions.md#1 ; domains/DM/spec.md#31 ; domains/DM/spec.md#32 ; domains/DM/spec.md#30 ; domains/DM/assumptions.md#0 ; chapters/ch04_general_assumptions.md#10 ; chapters/ch02_fundamentals.md#7 ; model/01_concepts_and_terms.md#6 ; chapters/ch04_general_assumptions.md#4 ; domains/DM/assumptions.md#6 ; model/03_special_purpose_domains.md#1 ; chapters/ch02_fundamentals.md#1 ; chapters/ch08_relationships.md#14 ; chapters/ch08_relationships.md#4 ; chapters/ch01_introduction.md#3

---

## 顺带验到的：额度用完

5 题问完后免费额度为 0。再问一题，`/api/ask` 返回 429，`code: free_quota_exhausted`，提示「今日免费提问次数已用完, 请明天再来或使用自己的 API key。」，并给出重置时间（次日 00:00 UTC）和 `Retry-After`。
