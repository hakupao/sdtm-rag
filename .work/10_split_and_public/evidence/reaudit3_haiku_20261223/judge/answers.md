# 题目、答案、每题返回的 15 个来源

## Q1

**题目**: AE 域中 AESER 与 AESEV 的区别是什么?

**答案 (原样)**:

<answer>

## AESER 与 AESEV 的区别

两者都是 AE 域中的 Record Qualifier，但回答的问题不同：**AESER 判断事件是否严重（法规意义上的 seriousness），AESEV 描述事件的严重程度或强度（severity/intensity）。** 严重不等于严重程度高，两者相互独立。

| 属性 | AESER | AESEV |
|---|---|---|
| Label | Serious Event | Severity/Intensity |
| Type | Char | Char |
| Role | Record Qualifier | Record Qualifier |
| Core | Exp | Perm |
| Controlled Terms | (NY) C66742 | (AESEV) C66769 |
| 取值 | "Y" / "N" | MILD / MODERATE / SEVERE 等 |

[Source: domains/AE/spec.md -- AESER]
[Source: domains/AE/spec.md -- AESEV]

**1. 概念不同**
- AESER 是事件是否满足严重不良事件判定标准的 Y/N 标志，CDISC Notes 明确写明 "Is this a serious event? Valid values are "Y" and "N"." [Source: domains/AE/spec.md -- AESER]
- AESEV 描述事件的严重程度，示例值为 "MILD"、"MODERATE"、"SEVERE"。[Source: domains/AE/spec.md -- AESEV]

**2. 受控术语不同**
- AESER 使用 Yes/No 响应类 codelist C66742（No Yes Response）。[Source: terminology/core/ae.md 及 domains/AE/spec.md Controlled Terminology 段]
- AESEV 使用 codelist C66769（Severity/Intensity Scale for Adverse Events），该 codelist 非 extensible。其取值为 MILD（C41338）、MODERATE（C41339）、SEVERE（C41340）。[Source: terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events (C66769)]

**3. 与其他变量的关系**
- AESER 与各严重性分类变量相关，如 AESDTH、AESHOSP、AESLIFE 等。若 CRF 先问 "Serious?" 再逐项勾选，只有回答 "Yes" 时才需至少有一个分类变量为 "Y"。[Source: domains/AE/assumptions.md -- item_7]
- AESEV 在使用 CTCAE 等标准毒性分级的研究中可能被 AETOXGR 替代。通常 AESEV 与 AETOXGR 二者只填其一，若两者都需要填写，需通过 Define-XML 的 external codelist 说明所用词典及版本。[Source: domains/AE/assumptions.md -- item_7d]

**4. 实例说明两者独立**
在 AE 示例中，第 1 行 AESEV 为 SEVERE 而 AESER 为 "N"；第 3 行 AESER 为 "Y" 而 AESEV 为 MODERATE。这说明严重程度高的事件不一定是严重事件，反之亦然。[Source: domains/AE/examples.md -- Example 1]

</answer>

**来源**:

1. `domains/AE/spec.md#27` — AESER
2. `domains/AE/spec.md#26` — AESEV
3. `domains/AE/spec.md#19` — AESCAT
4. `domains/AE/spec.md#60` — Controlled Terminology
5. `domains/AE/examples.md#0` — Example 1
6. `VARIABLE_INDEX.md#24` — AE — Adverse Events (Events)
7. `domains/AE/assumptions.md#1` — item_1
8. `terminology/core/ae.md#3` — Severity/Intensity Scale for Adverse Events
9. `domains/FA/examples.md#5` — Example 6
10. `domains/AE/examples.md#3` — Example 4
11. `domains/AE/assumptions.md#7` — item_7
12. `domains/AE/assumptions.md#10` — item_10
13. `domains/AE/assumptions.md#0` — overview
14. `domains/CE/assumptions.md#1` — item_1
15. `domains/AE/assumptions.md#4` — item_4

## Q2

**题目**: Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里?

**答案 (原样)**:

<answer>

在 Interventions 和 Events 类域中：

- **修改后的文本存放在 `--MODIFY`**。当原始主题变量（Events 为 `--TERM`，Interventions 为 `--TRT`）为便于编码而修改时，修改后的文本放入 `--MODIFY` [Source: chapters/ch04_general_assumptions.md, 4.3.6]。`--MODIFY` 的角色为 Synonym Qualifier（修饰 `--TERM` 或 `--TRT`）[Source: model/02_observation_classes.md, 3.1.2 Events 变量表 #2；3.1.1 Interventions 变量表 #2]。
- **词典编码后的标准化文本存放在 `--DECOD`**。除 PE 外，大多数情况下词典编码结果都派生到 `--DECOD`[Source: chapters/ch04_general_assumptions.md, 4.3.6]。对 Events 而言，`--DECOD` 相当于 MedDRA 的 Preferred Term（PT）[Source: model/02_observation_classes.md, 3.1.2 #5]。

具体域的对应关系如下：

| 域 | 原始变量 | 修改后文本 | 标准化文本 |
|----|---------|-----------|-----------|
| AE | AETERM | AEMODIFY | AEDECOD |
| CM | CMTRT | CMMODIFY | CMDECOD |
| MH | MHTERM | MHMODIFY | MHDECOD |

[Source: chapters/ch04_general_assumptions.md, 4.3.6]

MH 域的说明也印证了这一点：MHMODIFY 为 Permissible 变量，在sponsor 流程允许修改术语编码时应包含；若使用标准词典编码，MHDECOD 填入词典派生的 preferred term [Source: domains/MH/assumptions.md, item_2 b–c；domains/MH/spec.md, MHMODIFY]。

注意：PE 是 Findings 类域，不属于本题范围。由于 PE 的修改对象是 PEORRES 而非主题变量，其修改文本存于 PEMODIFY，词典派生文本则存于 PESTRESC [Source: chapters/ch04_general_assumptions.md, 4.3.6]。

</answer>

**来源**:

1. `chapters/ch04_general_assumptions.md#3` — 4.1.4 Order of the Variables
2. `chapters/ch04_general_assumptions.md#9` — 4.2.1 Variable-naming Conventions
3. `chapters/ch04_general_assumptions.md#20` — 4.3.3 Controlled Terminology Values
4. `chapters/ch04_general_assumptions.md#42` — 4.5.7 Presence or Absence of Prespecified Interventions and Events
5. `chapters/ch04_general_assumptions.md#23` — 4.3.6 Storing Topic Variables for General Domain Models
6. `chapters/ch04_general_assumptions.md#22` — 4.3.5 Storing Controlled Terminology for Synonym Qualifier Variables
7. `domains/FA/assumptions.md#7` — item_4
8. `domains/MH/assumptions.md#2` — item_2
9. `model/02_observation_classes.md#3` — 3.1.2 The Events Observation Class
10. `domains/FA/assumptions.md#8` — item_5
11. `domains/AE/assumptions.md#4` — item_4
12. `model/02_observation_classes.md#2` — 3.1.1 The Interventions Observation Class
13. `domains/BE/spec.md#9` — BEMODIFY
14. `domains/AE/examples.md#2` — Example 3
15. `domains/MH/spec.md#8` — MHMODIFY

## Q3

**题目**: SUPPQUAL 什么情况下使用? 举一个 AE 的例子

**答案 (原样)**:

<answer>

## SUPPQUAL 的使用场景

SDTM 不允许新增变量。当 SDTMIG 标准变量无法容纳研究方自定义的非标准变量（NSV）时，就用 Supplemental Qualifiers 特殊用途数据集（SUPP--）来记录这些值，并通过关键变量与父记录关联。适用的父域包括 Events、Findings、Interventions 类的通用观察类数据集，以及 DM 和 SV [Source: domains/SUPPQUAL/assumptions.md -- overview] [Source: chapters/ch08_relationships.md -- 8.4 Relating Non-standard Variable Values to a Parent Domain]。

主要用途和规则：

- **一一对应**：每个含 NSV 的域数据集对应一个单独的 SUPP-- 数据集，例如 AE 对应 suppae.xpt。单一 SUPPQUAL 数据集的做法已在 SDTMIG v3.1 中废弃 [Source: chapters/ch08_relationships.md -- 8.4.2 Submitting Supplemental Qualifiers in Separate Datasets]。
- **记录结构**：每条记录对应一个 NSV/值组合，包含 QNAM、QLABEL、QVAL、QORIG、QEVAL 等列。QVAL 为必填，不允许为空 [Source: domains/SUPPQUAL/spec.md -- QVAL]。
- **记录唯一性**：前六列（STUDYID…QNAM）组合必须唯一。同一事件若有多个评估者的判断，应使用不同的 QNAM，如 "AETRTEMI" 与 "AETRTEMA" [Source: domains/SUPPQUAL/assumptions.md -- overview]。
- **主次评估**：主评估放在标准域中，次评估放入 SUPP--，QNAM 在标准变量名后追加 "1"；若标准变量名已是 8 个字符，则替换最后一个字符为 "1"。例如 AERELNS 因已满 8 位，次评估使用 AERELNS1 [Source: chapters/ch04_general_assumptions.md -- 4.5.4 Evaluators in the Interventions and Events Observation Classes]。
- **归因数据**：QEVAL 用于标识主观归因的评估者（如 "SPONSOR"、"ADJUDICATION COMMITTEE"）。客观数据的 QEVAL 为空 [Source: domains/SUPPQUAL/assumptions.md -- overview]。

## AE 示例

研究方在 CRF 中收集了"其他具有医学重要性的严重不良事件"，这类分类不在标准 AE 变量中，因此放入 SUPPAE。同时，研究方根据 AE 数据派生了治疗期突发标志（AETRTEM）。示例数据如下 [Source: domains/SUPPQUAL/examples.md -- Example 1] [Source: chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples]：

**suppae.xpt**

| Row | STUDYID | RDOMAIN | USUBJID | IDVAR | IDVARVAL | QNAM | QLABEL | QVAL | QORIG | QEVAL |
|-----|---------|---------|---------|-------|----------|------|--------|------|-------|-------|
| 1 | 1996001 | AE | 99-401 | AESEQ | 1 | AESOSP | Other Medically Important SAE | Spontaneous Abortion | CRF | |
| 2 | 1996001 | AE | 99-401 | AESEQ | 1 | AETRTEM | Treatment Emergent Flag | N | Derived | SPONSOR |

解读：

- Row 1：AESOSP 是 Appendix C1 中的标准 QNAM 代码，用于记录 "Other Medically Important SAE" 的描述。该记录来自 CRF，是客观数据，因此 QEVAL 为空 [Source: domains/AE/assumptions.md -- item_7]。
- Row 2：AETRTEM 的值由研究方派生，QEVAL 为 "SPONSOR"，属于主观归因。

另一个类似场景是采用裁定委员会（adjudication committee）的情况：AE 的 AESEV、AEREL 由研究者记录在 ae.xpt 中，裁定委员会的 AESEV1、AEREL1 则记录在 suppae.xpt 中，QEVAL 为 "ADJUDICATION COMMITTEE" [Source: chapters/ch04_general_assumptions.md -- 4.5.4 Evaluators in the Interventions and Events Observation Classes]。

</answer>

**来源**:

1. `domains/SUPPQUAL/assumptions.md#0` — overview
2. `domains/AE/assumptions.md#1` — item_1
3. `domains/SUPPQUAL/spec.md#7` — QVAL
4. `domains/AE/spec.md#20` — AEPRESP
5. `chapters/ch04_general_assumptions.md#39` — 4.5.4 Evaluators in the Interventions and Events Observation Classes
6. `chapters/ch08_relationships.md#5` — 8.4.2 Submitting Supplemental Qualifiers in Separate Datasets
7. `VARIABLE_INDEX.md#74` — SUPPQUAL — Supplemental Qualifiers for [domain name] (Relationship)
8. `domains/AE/assumptions.md#10` — item_10
9. `domains/AE/assumptions.md#7` — item_7
10. `domains/SUPPQUAL/examples.md#0` — Example 1
11. `domains/AE/assumptions.md#0` — overview
12. `chapters/ch08_relationships.md#6` — 8.4.3 SUPP-- Examples
13. `chapters/ch08_relationships.md#3` — 8.3.1 RELREC Dataset Relationship Example
14. `domains/AE/examples.md#2` — Example 3
15. `domains/FA/examples.md#3` — Example 4

## Q4

**题目**: What is the purpose of the RELREC dataset and how are RELID values used?

**答案 (原样)**:

<answer>

## Purpose of RELREC

The Related Records (RELREC) dataset describes relationships that the sponsor has collected between records. It serves two purposes:

1. **Peer-record relationships:** It links records for a subject within or across domains, for example an adverse event to the concomitant medications taken to treat it. Relationships are "collected relationships," captured through explicit CRF references, checkboxes, or CRF design [Source: chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md overview].
2. **Dataset-level relationships:** It describes how whole datasets relate, such as a one-to-many parent-child link between TU and TR. This should be used only when information has been split across datasets that need to be examined together [Source: chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md Example 1].

RELREC is not needed to associate SUPP-- or CO records with their parent records, because those datasets already carry the parent keys [Source: chapters/ch08_relationships.md §8.4 / §8.3].

## How RELID Is Used

**Definition (domains/RELREC/spec.md):**
- **Label:** Relationship Identifier
- **Type:** Char
- **Role:** Record Qualifier
- **Core:** Req
- **Controlled Terms:** None

**Rules:**
- RELID is chosen by the sponsor and must be unique within USUBJID. All RELREC records for the same USUBJID with the same RELID are considered related [Source: domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1].
- It is recommended to use a consistent naming convention, such as all letters, all numbers, or capitalized values [Source: chapters/ch08_relationships.md §8.2].
- RELID is meaningful only within the RELREC dataset [Source: domains/RELREC/spec.md].
- The SDTMIG v2.0 model text generalizes this uniqueness to the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID) [Source: model/06_relationship_datasets.md §6.1].
- For dataset-level relationships, USUBJID and IDVARVAL are null. RELID still groups the rows. In the TU/TR example, both rows carry RELID "1," with RELTYPE ONE for TU and MANY for TR [Source: domains/RELREC/examples.md Example 1].

**Worked example (chapters/ch08_relationships.md §8.2.2, Example 1):**
- Rows 1–3 use RELID "1" to relate AE AESEQ=5 to CM CMSEQ=11 and 12.
- Rows 4–6 use RELID "2" to relate the same AE record (AESEQ=5) to LB LBSEQ=47 and 48.
- Because the two relationships have different RELIDs, the AE record participates in two distinct relationships. The CM and LB records are not linked to each other.

Example 2 places all five records under one RELID, showing that the same records can be grouped differently depending on how the data were collected. Example 3 uses CMGRPID to reduce the number of rows [Source: chapters/ch08_relationships.md §8.2.2].

</answer>

**来源**:

1. `domains/RELREC/spec.md#6` — RELID
2. `domains/RELREC/spec.md#5` — RELTYPE
3. `domains/RELREC/spec.md#7` — Controlled Terminology
4. `domains/RELREC/spec.md#8` — Related Domains
5. `chapters/ch08_relationships.md#1` — 8.2.1 Related Records (RELREC)
6. `domains/RELREC/assumptions.md#0` — overview
7. `model/06_relationship_datasets.md#1` — 6.1 Related Records Dataset (RELREC)
8. `chapters/ch08_relationships.md#2` — 8.2.2 RELREC Dataset Examples
9. `chapters/ch08_relationships.md#0` — 8.1.1 --GRPID Example
10. `VARIABLE_INDEX.md#63` — RELREC — Related Records (Relationship)
11. `domains/RELREC/examples.md#1` — Dataset Relationship Example
12. `chapters/ch08_relationships.md#3` — 8.3.1 RELREC Dataset Relationship Example
13. `domains/TR/assumptions.md#2` — item_2
14. `domains/PC/examples.md#13` — Method A (Many to Many, Using PCGRPID and PPGRPID)
15. `domains/TR/assumptions.md#1` — item_1

## Q5

**题目**: Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4?

**答案 (原样)**:

<answer>

According to the EX specification, **five variables** have Core = Exp (Expected) in SDTMIG v3.4:

| Variable | Label | Type | Role | Controlled Terms | Source |
|---|---|---|---|---|---|
| EXDOSE | Dose | Num | Record Qualifier | — | [Source: domains/EX/spec.md] |
| EXDOSU | Dose Units | Char | Variable Qualifier | (UNIT) C71620 | [Source: domains/EX/spec.md] |
| EXDOSFRM | Dose Form | Char | Variable Qualifier | (FRM) C66726 | [Source: domains/EX/spec.md] |
| EXSTDTC | Start Date/Time of Treatment | Char | Timing | ISO 8601 datetime or interval | [Source: VARIABLE_INDEX.md] |
| EXENDTC | End Date/Time of Treatment | Char | Timing | ISO 8601 datetime or interval | [Source: VARIABLE_INDEX.md] |

EXDOSE is described as "Amount of EXTRT when numeric. Not populated when EXDOSTXT is populated." [Source: domains/EX/spec.md]

The Expected designation means the variable should be populated when the data are available and may contain some nulls. If the study does not include the data item, the column must still be included, and the Define-XML must state that the study does not include it. [Source: chapters/ch04_general_assumptions.md §4.1.5]

The EX spec file in context does not include the full specification rows for EXSTDTC and EXENDTC. Their Core value and other attributes come from the VARIABLE_INDEX.md summary.

</answer>

**来源**:

1. `domains/EX/assumptions.md#1` — item_1
2. `domains/EX/spec.md#12` — EXDOSE
3. `domains/EX/spec.md#14` — EXDOSU
4. `domains/EX/spec.md#15` — EXDOSFRM
5. `domains/EX/assumptions.md#0` — overview
6. `domains/EX/assumptions.md#4` — item_4
7. `chapters/ch04_general_assumptions.md#4` — 4.1.5 SDTM Core Designations
8. `domains/EC/spec.md#46` — Related Domains
9. `domains/EX/examples.md#0` — §6.1.3.3 Exposure/Exposure as Collected Examples
10. `domains/EX/assumptions.md#6` — item_6
11. `domains/EX/examples.md#2` — Example 2
12. `domains/EX/assumptions.md#5` — item_5
13. `domains/EC/assumptions.md#1` — item_1
14. `chapters/ch04_general_assumptions.md#24` — 4.3.7 Use of "Yes" and "No" Values
15. `VARIABLE_INDEX.md#40` — EX — Exposure (Interventions)

## Obs2

**题目**: --DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?

**答案 (原样)**:

<answer>

对于只知道年和月的情况，--DTC 应写成 **`YYYY-MM`**，即对缺失的日和时间部分做右截断，不补写日或时间。

**示例**：原始记录为 "December, 2003"（日和时间均未知），ISO 8601 写法为 `2003-12`。[Source: chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision]

**要点**：

1. **右截断规则**：缺失的是末尾的组成部分（日、时、分、秒）时，直接省略，不加占位符。年份为 4 位，月份为 2 位，月份不足两位时前补 0（如 `2003-03`）。[Source: chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables; 4.4.2 Date/Time Precision]
2. **不要写成 `2003-12-`、`2003-12-01` 或 `2003-12--`**：`2003-12-01` 会被解读为已知具体日期，改变了数据含义。
3. **连字符（-）仅用于中间缺失的组成部分**：例如只知道年和日、不知道月时写 `2003---15`。只知道年和月时无需使用连字符。[Source: chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision]
4. **若需表示不确定区间**，可用 solidus（/）连接起止时间，例如 "2003 年 1 月至 2003 年 6 月" 可写为 `2003-01/2003-06`。[Source: chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision]
5. **不要据此推导 --DY**：知识库补充说明指出，不应使用部分日期推导研究日（--DY）。[Source: chapters/ch04_general_assumptions.md -- 4.4.4 Use of the Study Day Variables]

**变量属性参考**：--DTC 的 Label 为 Date/Time of Collection，Type 为 Char，Role 为 Timing，Controlled Terms 为 ISO 8601 datetime or interval。[Source: model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes]

</answer>

**来源**:

1. `chapters/ch04_general_assumptions.md#26` — 4.4.2 Date/Time Precision
2. `chapters/ch04_general_assumptions.md#28` — 4.4.4 Use of the Study Day Variables
3. `chapters/ch04_general_assumptions.md#32` — 4.4.8 Date and Time Reported in a Domain Based on Findings
4. `chapters/ch04_general_assumptions.md#25` — 4.4.1 Formats for Date/Time Variables
5. `domains/CP/spec.md#55` — CPDTC
6. `domains/DS/spec.md#12` — DSDTC
7. `domains/SC/spec.md#22` — SCDTC
8. `domains/SS/spec.md#20` — SSDTC
9. `domains/SR/spec.md#32` — SRDTC
10. `domains/ML/spec.md#22` — MLDTC
11. `domains/DD/spec.md#10` — DDDTC
12. `model/02_observation_classes.md#6` — 3.1.5 Timing Variables for All Classes
13. `chapters/ch04_general_assumptions.md#27` — 4.4.3 Intervals of Time and Use of Duration for --DUR Variables
14. `domains/DV/spec.md#12` — DVSTDTC
15. `VARIABLE_INDEX.md#35` — DM — Demographics (Special-Purpose)

## Obs5

**题目**: Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?

**答案 (原样)**:

<answer>

According to SDTMIG v3.4, the DM domain has **7 Required (Core = Req) variables**:

| Variable | Label | Type | Role | Core |
|---|---|---|---|---|
| STUDYID | Study Identifier | Char | Identifier | Req |
| DOMAIN | Domain Abbreviation | Char | Identifier | Req |
| USUBJID | Unique Subject Identifier | Char | Identifier | Req |
| SUBJID | Subject Identifier for the Study | Char | Topic | Req |
| SITEID | Study Site Identifier | Char | Record Qualifier | Req |
| SEX | Sex | Char | Record Qualifier | Req |
| COUNTRY | — | — | — | Req |

Sources: the Core grouping in [Source: domains/DM/spec.md] lists these seven as Req. The Label, Type, and Role values for STUDYID, DOMAIN, and USUBJID are from [Source: domains/DM/spec.md]. For SUBJID, SITEID, and SEX, the Label and Role come from the v2.0 model table in [Source: model/03_special_purpose_domains.md §3.2.1], which is a different source from the SDTMIG spec, so treat those values as indicative. The retrieved context does not include the COUNTRY definition, so its Label, Type, Role, and Controlled Terms are not shown.

For comparison, the Expected (Exp) variables are RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, AGE, AGEU, RACE, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, and ACTARMUD. The remaining eight are Permissible (Perm). [Source: domains/DM/spec.md]

</answer>

**来源**:

1. `domains/DM/assumptions.md#1` — item_1
2. `domains/DM/spec.md#0` — STUDYID
3. `domains/DM/spec.md#1` — DOMAIN
4. `domains/DM/spec.md#2` — USUBJID
5. `domains/DM/assumptions.md#0` — overview
6. `chapters/ch04_general_assumptions.md#10` — 4.2.2 Two-character Domain Identifier
7. `chapters/ch02_fundamentals.md#7` — 2.7 SDTM Variables Not Allowed in the SDTMIG
8. `model/01_concepts_and_terms.md#6` — 2.1 Model Concepts and Terms – Variables
9. `chapters/ch04_general_assumptions.md#4` — 4.1.5 SDTM Core Designations
10. `domains/DM/assumptions.md#6` — item_6
11. `model/03_special_purpose_domains.md#1` — 3.2.1 Demographics
12. `chapters/ch02_fundamentals.md#1` — 2.1 Observations and Variables
13. `chapters/ch08_relationships.md#14` — RELSUB — Examples
14. `chapters/ch08_relationships.md#4` — 8.4.1 Supplemental Qualifiers (SUPP--)
15. `chapters/ch01_introduction.md#3` — 1.4 How to Read this Implementation Guide

