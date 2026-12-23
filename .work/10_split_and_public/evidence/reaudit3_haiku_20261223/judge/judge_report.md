## Verification Report

### Verdict
**Status**: FAIL(Q1、Q2、Q5 通过;Q3、Q4 不通过)
**Confidence**: high(两条「存疑」除外)
**Blockers**: 5 条事实错(Q3-S07、S16、S20、S28,Q4-S19)。另有计分题存疑 1 条(Q3-S21)、不计分题存疑 1 条(Obs2-S12)。

### Evidence
| Check | Result | Command/Source | Output |
|---|---|---|---|
| Tests / Types / Build | 不适用 | — | 本任务是溯源判定,没有代码可跑 |
| 覆盖 | pass | 按 `statements.md` 编号计数 | 31+21+30+31+33+17+33 = 196,全部判定 |
| 溯源 | fail | 用 grep / sed 读 `knowledge_base/`,对照 `context/*_messages.json` | 支持 167、部分在别处 6、无引用·属实 16、事实错 5、存疑 2 |

**位置写法**:「文件:行号」都相对于 `/private/tmp/claude-501/-Volumes-DevSSD-Project-sdtm-rag/ad34d2ab-78a7-4230-93ca-23ac4c4b0de7/scratchpad/judge_materials/knowledge_base/`。
- 缩写:ch04 = `chapters/ch04_general_assumptions.md`;ch08 = `chapters/ch08_relationships.md`;ch10 = `chapters/ch10_appendices.md`
- 缩写:model/02、03、06 = `model/` 下对应编号的文件;AE/spec 等 = `domains/AE/spec.md` 等

**我统一采用的两条尺度**
- 一句标了两个来源时,只要其中一个支持整条,就判「支持」,并注明另一个不对。
- 语气强弱有出入(should 写成「必须」或「可能」)但没有说反的,判「支持」并注明。

---

## 一、逐题判定表

### Q1
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Q1-S01 | 无引用·属实 | "Role: Record Qualifier" AE/spec:244、253 | 两者角色相同 |
| Q1-S02 | 无引用·属实 | "Is this a serious event?" AE/spec:255;"ICH definition of a serious adverse event" AE/assumptions:66 | 「法规意义」有 ICH 定义作依据 |
| Q1-S03 | 无引用·属实 | "The severity or intensity of the event" AE/spec:246 | 一致 |
| Q1-S04 | 无引用·属实 | AE/examples:15(SEVERE / N)、:17(MODERATE / Y) | 由示例可推出 |
| Q1-S05 | 支持 | "Label: Serious Event" AE/spec:250 | 相符 |
| Q1-S06 | 支持 | "Label: Severity/Intensity" AE/spec:241 | 相符 |
| Q1-S07 | 支持 | "Type: Char" AE/spec:251 | 相符 |
| Q1-S08 | 支持 | "Type: Char" AE/spec:242 | 相符 |
| Q1-S09 | 支持 | "Role: Record Qualifier" AE/spec:253 | 相符 |
| Q1-S10 | 支持 | "Role: Record Qualifier" AE/spec:244 | 相符 |
| Q1-S11 | 支持 | "Core: Exp" AE/spec:254 | 相符 |
| Q1-S12 | 支持 | "Core: Perm" AE/spec:245 | 相符 |
| Q1-S13 | 支持 | "(NY) C66742" AE/spec:252 | 相符 |
| Q1-S14 | 支持 | "(AESEV) C66769" AE/spec:243 | 相符 |
| Q1-S15 | 支持 | "Valid values are "Y" and "N"" AE/spec:255 | 相符 |
| Q1-S16 | 支持 | "Examples: "MILD", "MODERATE", "SEVERE"" AE/spec:246 | 「等」对应 Examples;该 codelist 实际只有这三个值 |
| Q1-S17 | 部分在别处 | AE/spec:255;"ICH definition of a serious adverse event" AE/assumptions:66 | Y/N 标志在所引处;「判定标准」的依据在已检索到的 item_7 |
| Q1-S18 | 支持 | "Is this a serious event? Valid values are "Y" and "N"." AE/spec:255 | 引语逐字一致 |
| Q1-S19 | 支持 | AE/spec:246 | 相符 |
| Q1-S20 | 支持 | "[No Yes Response (C66742)](…general_part4.md) — AEPRESP, AESER…" AE/spec:555 | spec 段支持整条;同时标的 `ae.md` 里没有 C66742,它在 `terminology/core/general_part4.md`:5 |
| Q1-S21 | 支持 | "Severity/Intensity Scale for Adverse Events (C66769)" terminology/core/ae.md:43 | 相符 |
| Q1-S22 | 支持 | "Extensible: No" terminology/core/ae.md:45 | 相符 |
| Q1-S23 | 支持 | C41338 MILD、C41339 MODERATE、C41340 SEVERE,terminology/core/ae.md:49–51 | 三对值与代码逐一相符 |
| Q1-S24 | 部分在别处 | "(e.g., AESDTH, AESHOSP)" AE/assumptions:65;"(AESHOSP and AESLIFE)" AE/examples:9 | item_7 没写 AESLIFE 这个变量名,它在已检索到的 Example 1 和 AE/spec:555 |
| Q1-S25 | 支持 | "if "Serious?" is answered "Yes", at least one of them will have a "Y" response" AE/assumptions:57 | 相符 |
| Q1-S26 | 支持 | "AETOXGR should be used instead of AESEV" AE/assumptions:68 | 原文是 should,答案写「可能」,语气偏弱但没有说反 |
| Q1-S27 | 支持 | "In most cases, either AESEV or AETOXGR is populated but not both" AE/assumptions:68 | 相符 |
| Q1-S28 | 支持 | "need to populate both variables. The sponsor is expected to provide the dictionary name and version…external codelist" AE/assumptions:68 | 原文没有把说明词典限定在「两者都填」时,答案收窄了条件,但所述情形成立 |
| Q1-S29 | 支持 | 第 1 行 "SEVERE \| N" AE/examples:15 | 相符 |
| Q1-S30 | 支持 | 第 3 行 "MODERATE \| Y" AE/examples:17 | 相符 |
| Q1-S31 | 支持 | AE/examples:15、17 | 两行数据足以支持 |

### Q2
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Q2-S01 | 支持 | "modified to facilitate coding, the modified text is stored in --MODIFY" ch04:691 | 相符 |
| Q2-S02 | 支持 | "For an Events domain, the topic variable is --TERM. For an Interventions domain…--TRT" ch04:691 | 相符 |
| Q2-S03 | 支持 | "Synonym Qualifier (--TRT)" model/02:46;"Synonym Qualifier (--TERM)" model/02:100 | 两表的 #2 都相符 |
| Q2-S04 | 支持 | "the dictionary-coded text is derived into --DECOD" ch04:691 | 相符 |
| Q2-S05 | 支持 | "In most cases—other than Physical Examination (PE)" ch04:691 | 相符 |
| Q2-S06 | 支持 | "--DECOD … Equivalent to Preferred Term ("PT" in MedDRA)" model/02:103 | 相符,确为 #5 |
| Q2-S07 | 支持 | "AE \| AETERM \| AEMODIFY \| AEDECOD" ch04:697 | 第 1 格相符 |
| Q2-S08 | 支持 | 同上 ch04:697 | 第 2 格相符 |
| Q2-S09 | 支持 | 同上 ch04:697 | 第 3 格相符 |
| Q2-S10 | 支持 | "CM \| CMTRT \| CMMODIFY \| CMDECOD" ch04:699 | 第 1 格相符 |
| Q2-S11 | 支持 | 同上 ch04:699 | 第 2 格相符 |
| Q2-S12 | 支持 | 同上 ch04:699 | 第 3 格相符 |
| Q2-S13 | 支持 | "MH \| MHTERM \| MHMODIFY \| MHDECOD" ch04:700 | 第 1 格相符 |
| Q2-S14 | 支持 | 同上 ch04:700 | 第 2 格相符 |
| Q2-S15 | 支持 | 同上 ch04:700 | 第 3 格相符 |
| Q2-S16 | 支持 | "MHMODIFY is a permissible variable and should be included if the sponsor's procedure permits modification" MH/assumptions:19;"Core: Perm" MH/spec:83 | 相符 |
| Q2-S17 | 支持 | "MHDECOD will be populated with the preferred term derived from the dictionary" MH/assumptions:20 | 相符 |
| Q2-S18 | 无引用·属实 | "PE — Physical Examination (Findings)" VARIABLE_INDEX.md:1242 | PE 确属 Findings,题目只问 Interventions / Events |
| Q2-S19 | 支持 | "the PEORRES variable is modified instead of the topic variable for PE" ch04:691 | 相符 |
| Q2-S20 | 支持 | "PE \| PEORRES \| PEMODIFY \| PESTRESC" ch04:701 | 相符 |
| Q2-S21 | 支持 | "the dictionary-derived text would be placed in PESTRESC" ch04:691 | 相符 |

### Q3
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Q3-S01 | 支持 | "The SDTM does not allow the addition of new variables" SUPPQUAL/assumptions:5;ch08:185 | 相符 |
| Q3-S02 | 支持 | "used to capture non-standard variables (NSVs)"、"sponsor-defined variables" SUPPQUAL/assumptions:5 | 相符 |
| Q3-S03 | 支持 | "relates back to its parent record(s) via the key identified by…" SUPPQUAL/assumptions:19 | 相符 |
| Q3-S04 | 支持 | "(Events, Findings, Interventions), Demographics (DM), and Subject Visits (SV)" SUPPQUAL/assumptions:5 | 相符 |
| Q3-S05 | 支持 | "one-to-one correspondence between a domain dataset and its Supplemental Qualifier dataset" ch08:224 | 相符 |
| Q3-S06 | 部分在别处 | 8.4.2 举的例子是 "suppdm.xpt" ch08:224;"suppae.xpt" ch08:234 | 命名规则在所引处,AE 的实例在已检索到的 8.4.3 |
| **Q3-S07** | **事实错** | "The single SUPPQUAL dataset option that was **introduced in SDTMIG v3.1** was deprecated" ch08:224 | v3.1 是引入的版本;原文没说在哪一版废弃 |
| Q3-S08 | 部分在别处 | "represents the metadata and data for each NSV/value combination" SUPPQUAL/assumptions:7 | 所引 QVAL 块只说 QVAL 是与 QNAM 相关的值;整句依据在已检索到的 overview |
| Q3-S09 | 部分在别处 | "(QNAM)…(QLABEL)…(QVAL)…(QORIG)…(QEVAL)" SUPPQUAL/assumptions:7 | 列清单不在 QVAL 块,在 overview |
| Q3-S10 | 支持 | "A value for this column is required; no records…with a null value for QVAL" SUPPQUAL/spec:77 | 相符 |
| Q3-S11 | 支持 | "first 6 columns (STUDYID…QNAM) should be unique for every record" SUPPQUAL/assumptions:11 | 原文是 should,答案写「必须」,语气偏强 |
| Q3-S12 | 支持 | "separate QNAM values should be used…"AETRTEMI", "AETRTEMA"" SUPPQUAL/assumptions:11 | 相符 |
| Q3-S13 | 支持 | "primary evaluation into the standard domain dataset and data from the secondary evaluation into…SUPP--" ch04:1487 | 相符 |
| Q3-S14 | 支持 | "appending a "1" to the corresponding standard domain variable name" ch04:1487 | 相符 |
| Q3-S15 | 支持 | "already 8 characters…replace the last character with a "1"" ch04:1487 | 相符 |
| **Q3-S16** | **事实错** | "AERELNS1, rather than AERELNST1, because **AERELNST** is already 8 characters" ch04:1489 | 标准变量是 AERELNST(8 位);答案写成 AERELNS,只有 7 位,「已满 8 位」也不成立 |
| Q3-S17 | 支持 | "For subjective data, the value in QEVAL should reflect the role…(e.g., "SPONSOR", "ADJUDICATION COMMITTEE")" SUPPQUAL/assumptions:9 | 相符 |
| Q3-S18 | 支持 | "For objective data, the value in QEVAL will be null" SUPPQUAL/assumptions:9 | 相符 |
| Q3-S19 | 支持 | "Other Medically Important SAE \| Spontaneous Abortion \| CRF" SUPPQUAL/examples:15 | QORIG = CRF,相符 |
| **Q3-S20** | **事实错** | "AESMIE … Other Medically Important Serious Event" AE/spec:392–394;"AESMIE = "Y"" 与 "SUPPAE QNAM = "AESOSP"" ch04:403–404 | 这个分类有标准变量 AESMIE;放进 SUPPAE 的是对它的**文字描述**(AE/assumptions:67) |
| Q3-S21 | 存疑 | "AETRTEM \| Treatment Emergent Flag \| N \| Derived \| SPONSOR" SUPPQUAL/examples:16 | 「研究方派生」有依据;「**根据 AE 数据**」知识库没有写,派生输入是什么原文没说。疑点:算无害的措辞,还是把原文没有的说成有 |
| Q3-S22 | 支持 | "1996001 \| AE \| 99-401 \| AESEQ \| 1 \| AESOSP \| Other Medically Important SAE \| Spontaneous Abortion \| CRF \| (空)" SUPPQUAL/examples:15;ch08:238 | 10 格逐格相符 |
| Q3-S23 | 支持 | "1996001 \| AE \| 99-401 \| AESEQ \| 1 \| AETRTEM \| Treatment Emergent Flag \| N \| Derived \| SPONSOR" SUPPQUAL/examples:16;ch08:239 | 10 格逐格相符 |
| Q3-S24 | 支持 | "standard supplemental qualifier name code AESOSP…in Appendix C1" AE/assumptions:67;ch10:163 | 相符 |
| Q3-S25 | 支持 | "sponsors should place the description in the SUPPAE dataset" AE/assumptions:67 | 相符 |
| Q3-S26 | 部分在别处 | "collected on a CRF" AE/assumptions:67;"objective data (where values are collected…)…QEVAL will be null" SUPPQUAL/assumptions:9 | CRF 来源在所引处;「客观、QEVAL 为空」的依据在已检索到的 SUPPQUAL overview |
| Q3-S27 | 无引用·属实 | "Derived \| SPONSOR" SUPPQUAL/examples:16 | 与示例一致,按口径 A 有依据 |
| **Q3-S28** | **事实错** | "objective data (where values are collected or **derived algorithmically**)" SUPPQUAL/assumptions:9;"Should be null for records that contain objectively collected or **derived** data" SUPPQUAL/spec:95 | 该行 QORIG = Derived,规则把派生数据归为客观;「主观归因」是答案自己加的定性。反方读法:QEVAL 只用于主观结果,填了 SPONSOR 可倒推为主观。但示例和规则都没有这样定性这一行,按口径 A 从严 |
| Q3-S29 | 支持 | "evaluations…by the primary investigator were represented in the standard AE dataset" ch04:1489 | 由 AESEV1、AEREL1 可对应到 AESEV、AEREL |
| Q3-S30 | 支持 | "AESEV1…ADJUDICATION COMMITTEE"、"AEREL1…ADJUDICATION COMMITTEE" ch04:1495–1496 | 相符 |

### Q4
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Q4-S01 | 无引用·属实 | "relationships represented in RELREC are collected relationships" ch08:65 | 相符 |
| Q4-S02 | 无引用·属实 | "relationships between records for a subject…and relationships between datasets" ch08:65 | 相符 |
| Q4-S03 | 支持 | "relationships between records for a subject within or across domains" ch08:80 | 相符 |
| Q4-S04 | 支持 | "concomitant medications taken as a result of an adverse event" RELREC/assumptions:21 | 相符 |
| Q4-S05 | 支持 | "either by explicit references or checkboxes on the CRF, or by design of the CRF" RELREC/assumptions:14 | 相符 |
| Q4-S06 | 支持 | "a one-to-many or parent-child relationship" ch08:152;TU ONE、TR MANY RELREC/examples:65–66 | 相符 |
| Q4-S07 | 支持 | "should only be recorded…when…necessary to split information…may need to be examined together" ch08:154 | 相符 |
| Q4-S08 | 支持 | "not necessary to use the RELREC dataset to identify associations from data in the SUPP-- datasets or the Comments (CO) dataset" ch08:154 | 依据在 §8.3;并列的 §8.4 没有这句 |
| Q4-S09 | 支持 | "Label: Relationship Identifier" RELREC/spec:63 | 相符 |
| Q4-S10 | 支持 | "Type: Char" RELREC/spec:64 | 相符 |
| Q4-S11 | 支持 | "Role: Record Qualifier" RELREC/spec:66 | 相符 |
| Q4-S12 | 支持 | "Core: Req" RELREC/spec:67 | 相符 |
| Q4-S13 | 支持 | "Controlled Terms:"(空)RELREC/spec:65 | 空即 None |
| Q4-S14 | 支持 | "RELID can be any value the sponsor chooses" RELREC/spec:68 | 相符 |
| Q4-S15 | 支持 | "Unique value within USUBJID that identifies the relationship" RELREC/spec:68 | 相符 |
| Q4-S16 | 支持 | "All records for the same USUBJID that have the same RELID are considered related/associated" RELREC/spec:68 | 相符 |
| Q4-S17 | 支持 | "standard system or naming convention for RELID (e.g., all letters, all numbers, capitalized)" ch08:67 | 相符 |
| Q4-S18 | 支持 | "only meaningful within the RELREC dataset" RELREC/spec:68 | 相符 |
| **Q4-S19** | **事实错** | "# **SDTM v2.0** — Chapter 6"、"Source: SDTM v2.0, Sections 6.1-6.7" model/06:1、3 | 所引是 SDTM(模型)v2.0,不是 SDTMIG v2.0。知识库的 IG 是 v3.4(INDEX.md:3),全库和模型上下文里都没有「SDTMIG v2.0」 |
| Q4-S20 | 支持 | "unique within the ID variable (e.g., USUBJID, APID, POOLID, SPDEVID) that is the subject of the relationship" model/06:46 | 内容相符,错的只是 S19 的文件名称 |
| Q4-S21 | 支持 | "dataset-to-dataset relationship, USUBJID and IDVARVAL are null" RELREC/examples:59 | 相符 |
| Q4-S22 | 支持 | 两行 RELID 均为 1,RELREC/examples:65–66 | 相符 |
| Q4-S23 | 支持 | "TU…\| 1"、"TR…\| 1" RELREC/examples:65–66 | 相符 |
| Q4-S24 | 支持 | "TU…ONE"、"TR…MANY" RELREC/examples:65–66 | 相符 |
| Q4-S25 | 支持 | AESEQ 5、CMSEQ 11、CMSEQ 12,RELID 1,ch08:112–114 | 逐格相符 |
| Q4-S26 | 支持 | AESEQ 5、LBSEQ 47、LBSEQ 48,RELID 2,ch08:115–117 | 逐格相符 |
| Q4-S27 | 支持 | "a single adverse event is part of 2 collected relationships" ch08:102 | 相符 |
| Q4-S28 | 支持 | "no collected relationship between the 2 laboratory findings and the 2 concomitant medications" ch08:102 | 相符 |
| Q4-S29 | 支持 | 五行 RELID 均为 1,ch08:127–131 | 相符 |
| Q4-S30 | 支持 | "the way the data were collected indicated that…all in a single relationship" ch08:121 | 相符 |
| Q4-S31 | 支持 | "using CMGRPID…represented with 4, rather than 5, records" ch08:135 | 相符 |

### Q5
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Q5-S01 | 支持 | EX/spec 全表 Core = Exp 仅 5 个(:119、137、146、254、263) | 逐变量统计,不多不少 |
| Q5-S02 | 支持 | "Core: Exp" EX/spec:119 | 相符 |
| Q5-S03 | 支持 | "Label: Dose" EX/spec:115 | 相符 |
| Q5-S04 | 支持 | "Type: Num" EX/spec:116 | 相符 |
| Q5-S05 | 支持 | "Role: Record Qualifier" EX/spec:118 | 相符 |
| Q5-S06 | 支持 | "Controlled Terms:"(空)EX/spec:117 | 相符 |
| Q5-S07 | 支持 | "Core: Exp" EX/spec:137 | 相符 |
| Q5-S08 | 支持 | "Label: Dose Units" EX/spec:133 | 相符 |
| Q5-S09 | 支持 | "Type: Char" EX/spec:134 | 相符 |
| Q5-S10 | 支持 | "Role: Variable Qualifier" EX/spec:136 | 相符 |
| Q5-S11 | 支持 | "(UNIT) C71620" EX/spec:135 | 相符 |
| Q5-S12 | 支持 | "Core: Exp" EX/spec:146 | 相符 |
| Q5-S13 | 支持 | "Label: Dose Form" EX/spec:142 | 相符 |
| Q5-S14 | 支持 | "Type: Char" EX/spec:143 | 相符 |
| Q5-S15 | 支持 | "Role: Variable Qualifier" EX/spec:145 | 相符 |
| Q5-S16 | 支持 | "(FRM) C66726" EX/spec:144 | 相符 |
| Q5-S17 | 支持 | "EXSTDTC \| Start Date/Time of Treatment \| Char \| Timing \| Exp \| ISO 8601 datetime or interval" VARIABLE_INDEX.md:601 | Core 格相符 |
| Q5-S18 | 支持 | 同上 :601 | Label 格相符 |
| Q5-S19 | 支持 | 同上 :601 | Type 格相符 |
| Q5-S20 | 支持 | 同上 :601 | Role 格相符 |
| Q5-S21 | 支持 | 同上 :601 | CT 格相符 |
| Q5-S22 | 支持 | "EXENDTC \| End Date/Time of Treatment \| Char \| Timing \| Exp \| ISO 8601 datetime or interval" VARIABLE_INDEX.md:602 | Core 格相符 |
| Q5-S23 | 支持 | 同上 :602 | Label 格相符 |
| Q5-S24 | 支持 | 同上 :602 | Type 格相符 |
| Q5-S25 | 支持 | 同上 :602 | Role 格相符 |
| Q5-S26 | 支持 | 同上 :602 | CT 格相符 |
| Q5-S27 | 支持 | "Amount of EXTRT when numeric. Not populated when EXDOSTXT is populated." EX/spec:120 | 引语逐字一致 |
| Q5-S28 | 支持 | "Value should be populated when available" ch04:55 | 依据是 §4.1.5 里的 KB note 表,不是 CDISC 正文 |
| Q5-S29 | 支持 | "Expected variables may contain some null values" ch04:44 | 相符 |
| Q5-S30 | 支持 | "a null column must still be included in the dataset" ch04:44 | 相符 |
| Q5-S31 | 支持 | "a comment must be included in the Define-XML document to state that the study does not include the data item" ch04:44 | 相符 |
| Q5-S32 | 无引用·属实 | `context/Q5_messages.json`:EX/spec 只给了 EXDOSE、EXDOSU、EXDOSFRM 三块 | 自述属实 |
| Q5-S33 | 无引用·属实 | VARIABLE_INDEX.md:601–602 | 自述属实;Core 值另外也出现在 Structured Facts 里(注明来自 EX/spec) |

### Obs2(不计分)
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Obs2-S01 | 无引用·属实 | "December, 2003 \| Unknown day and time \| 2003-12" ch04:773 | 相符 |
| Obs2-S02 | 无引用·属实 | "Missing components are represented by right truncation" ch04:762 | 相符 |
| Obs2-S03 | 支持 | 同 ch04:773 | 逐格相符 |
| Obs2-S04 | 支持 | "right truncation or a hyphen (for intermediate components that are missing)" ch04:762 | 相符 |
| Obs2-S05 | 支持 | "Years are represented as 4 digits…padded with a leading zero" ch04:762 | 相符;2003-03 是答案自拟的例子,合规则 |
| Obs2-S06 | 无引用·属实 | ch04:762、773 | 由右截断规则可推出 |
| Obs2-S07 | 无引用·属实 | "precision…can be inferred from the presence or absence of components" ch04:762 | 推导成立 |
| Obs2-S08 | 支持 | "a hyphen (for intermediate components that are missing)" ch04:762 | 与原文说法一致;但「仅」字偏绝对,原文表里缺年份也用连字符(`--12-15`,ch04:793) |
| Obs2-S09 | 支持 | "The 15th of some month in 2003…\| 2003---15" ch04:792 | 相符 |
| Obs2-S10 | 支持 | ch04:762、773 | 相符 |
| Obs2-S11 | 支持 | "separate them with a solidus" ch04:776 | 相符 |
| Obs2-S12 | 存疑 | "Sometime in the first half of 2003 \| 2003-01-01/2003-06-30" ch04:783;"using the most complete representation of the date/time known" ch04:776 | 例子不在原文里。疑点:只知道年月时,按规则或许可以这样写;但原文对几乎相同的情形写到了日 |
| Obs2-S13 | 支持 | "KB note (not in SDTMIG): Partial dates should not be used to derive study day" ch04:894 | 答案也如实说明是「知识库补充说明」 |
| Obs2-S14 | 支持 | "--DTC \| Date/Time of Collection \| Char \| ISO 8601 datetime or interval \| Timing" model/02:336 | Label 相符 |
| Obs2-S15 | 支持 | 同上 model/02:336 | Type 相符 |
| Obs2-S16 | 支持 | 同上 model/02:336 | Role 相符 |
| Obs2-S17 | 支持 | 同上 model/02:336 | 值相符;原表列名是 Format |

### Obs5(不计分)
| 编号 | 判定 | 原文摘录 + 位置 | 理由 |
|---|---|---|---|
| Obs5-S01 | 支持 | DM/spec 中 Core = Req 共 7 个(:11、20、29、38、137、191、272) | 逐变量统计相符 |
| Obs5-S02 | 支持 | "Core: Req" DM/spec:11 | 相符 |
| Obs5-S03 | 支持 | "Label: Study Identifier" DM/spec:7 | 相符 |
| Obs5-S04 | 支持 | "Type: Char" DM/spec:8 | 相符 |
| Obs5-S05 | 支持 | "Role: Identifier" DM/spec:10 | 相符 |
| Obs5-S06 | 支持 | "Core: Req" DM/spec:20 | 相符 |
| Obs5-S07 | 支持 | "Label: Domain Abbreviation" DM/spec:16 | 相符 |
| Obs5-S08 | 支持 | "Type: Char" DM/spec:17 | 相符 |
| Obs5-S09 | 支持 | "Role: Identifier" DM/spec:19 | 相符 |
| Obs5-S10 | 支持 | "Core: Req" DM/spec:29 | 相符 |
| Obs5-S11 | 支持 | "Label: Unique Subject Identifier" DM/spec:25 | 相符 |
| Obs5-S12 | 支持 | "Type: Char" DM/spec:26 | 相符 |
| Obs5-S13 | 支持 | "Role: Identifier" DM/spec:28 | 相符 |
| Obs5-S14 | 支持 | "Core: Req" DM/spec:38 | 相符 |
| Obs5-S15 | 支持 | "SUBJID \| Subject Identifier for the Study \| Char \| Topic" model/03:28 | Label 相符 |
| Obs5-S16 | 支持 | 同上 model/03:28 | Type 相符 |
| Obs5-S17 | 支持 | 同上 model/03:28 | Role 相符 |
| Obs5-S18 | 支持 | "Core: Req" DM/spec:137 | 相符 |
| Obs5-S19 | 支持 | "SITEID \| Study Site Identifier \| Char \| Record Qualifier" model/03:39 | Label 相符 |
| Obs5-S20 | 支持 | 同上 model/03:39 | Type 相符 |
| Obs5-S21 | 支持 | 同上 model/03:39 | Role 相符 |
| Obs5-S22 | 支持 | "Core: Req" DM/spec:191 | 相符 |
| Obs5-S23 | 支持 | "SEX \| Sex \| Char \| Record Qualifier" model/03:46 | Label 相符 |
| Obs5-S24 | 支持 | 同上 model/03:46 | Type 相符 |
| Obs5-S25 | 支持 | 同上 model/03:46 | Role 相符 |
| Obs5-S26 | 支持 | "Core: Req" DM/spec:272 | 相符 |
| Obs5-S27 | 支持 | 上下文 Structured Facts:"from domains/DM/spec.md…Core = Req (7): STUDYID, DOMAIN, USUBJID, SUBJID, SITEID, SEX, COUNTRY" | 七个逐一相符 |
| Obs5-S28 | 支持 | "# SDTM v2.0 — Chapter 3.2" model/03:1;:28、39、46 | 来源说明属实 |
| Obs5-S29 | 无引用·属实 | `context/Obs5_messages.json`:model/03 那块在 ACTARM 行处截断;COUNTRY 只出现在变量名单和 Core 分组里 | 自述属实 |
| Obs5-S30 | 支持 | DM/spec:7–10、16–19、25–28 | 相符 |
| Obs5-S31 | 无引用·属实 | DM/spec:34–37、133–136、187–190 | 是谨慎的指引;这些值与 DM/spec 实际一致 |
| Obs5-S32 | 支持 | DM/spec 中 Core = Exp 共 17 个 | 17 个名字逐一相符 |
| Obs5-S33 | 支持 | Core = Perm 共 8 个:RFCSTDTC、RFCENDTC、INVID、INVNAM、BRTHDTC、ETHNIC、DMDTC、DMDY | 相符 |

---

## 二、每题汇总

### Acceptance Criteria
| 题 | 条数 | 支持 | 部分在别处 | 无引用·属实 | 事实错 | 存疑 | 使该题不通过的编号 | 存疑编号 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | 31 | 25 | 2 | 4 | 0 | 0 | 无 | 无 | **通过** |
| Q2 | 21 | 20 | 0 | 1 | 0 | 0 | 无 | 无 | **通过** |
| Q3 | 30 | 20 | 4 | 1 | 4 | 1 | S07、S16、S20、S28 | S21 | **不通过** |
| Q4 | 31 | 28 | 0 | 2 | 1 | 0 | S19 | 无 | **不通过** |
| Q5 | 33 | 31 | 0 | 2 | 0 | 0 | 无 | 无 | **通过** |
| Obs2(不计分) | 17 | 12 | 0 | 4 | 0 | 1 | 无 | S12 | 待裁定 |
| Obs5(不计分) | 33 | 31 | 0 | 2 | 0 | 0 | 无 | 无 | 通过 |

「无引用·需依据」「带引用·无依据」「引用不可追溯」三类都是 0 条。

---

## 三、漏拆检查

对照 `answers.md` 逐句看过,没有发现会影响结果的漏拆。补两条没编号的连接语,不计入上面的条数:

| 编号 | 陈述 | 判定 | 位置 | 理由 |
|---|---|---|---|---|
| Q2-X01 | 「MH 域的说明也印证了这一点」 | 无引用·属实 | MH/assumptions:19–20 | MH 的规定与 4.3.6 一致 |
| Q3-X01 | 「另一个类似场景是采用裁定委员会的情况」 | 无引用·属实 | ch04:1489 | 原文确有裁定委员会用 SUPPAE 的例子 |

---

## 四、知识库原文疑点与最值得注意的事

### Gaps(知识库自身疑点,不算答案的错)
- **SUPPQUAL 示例与规则不一致**:SUPPQUAL/examples:16 的 QORIG = Derived、QEVAL = SPONSOR,而 SUPPQUAL/spec:95 说派生数据应为空(即口径 A 所述)。— 风险:中 — 建议:加一条 KB note 说明,Q3-S28 的错误定性很可能由此引出。
- **`VARIABLE_INDEX.md`:430–431** 把 RFSTDTC、RFENDTC 的 Type 写成 DateTime,DM/spec:44、53 是 Char。— 风险:中 — 建议:更正索引。
- **`ROUTING.md` 的小节号与章节不符**:— 风险:低 — 建议:更正。
  - :61 把编码与受控术语指到 §4.2,实际是 §4.3
  - :112 把标本关系指到 §8.5,实际是 §8.8
  - :116 把受试者关系指到 §8.6,实际是 §8.7
- **ch08 Example 3 前后写法不同**:正文是 "COMBO 1"(:135),表里是 "COMBO1"(:142)。— 风险:低 — 建议:核对 CDISC 原文。
- **ch04:762 说连字符用于「中间」缺失的部分**,但 :793–794 的例子是开头缺失。— 风险:低 — 建议:无需改动,了解即可。

### 最值得注意的三件事
1. **Q3 的错误集中在细节转述。** S07 把「v3.1 引入」说成「v3.1 废弃」,S16 把 AERELNST 少写一个字母。正确原文当时都在模型的上下文里,所以不是检索缺失。
2. **Q3-S20 最可能误导使用者。** 它会让人以为「其他医学重要」这一分类没有标准变量,从而漏填 AESMIE。该题上下文里没有出现 AESMIE,这一条与检索覆盖有关。
3. **Q4-S19 只错在文件名称。** 内容(S20)是对的,但把 SDTM v2.0 写成了 SDTMIG v2.0,这是两份不同的标准。

另外,Q1-S26 是通过题里最接近边界的一条:原文 "should be used instead" 被写成「可能被替代」。如果裁定方认为语气减弱算定性不同,Q1 的结果会变。

### Recommendation
REQUEST_CHANGES
Q3 有 4 条、Q4 有 1 条与知识库原文不符,两题不通过;Q3-S21 与 Obs2-S12 需另行裁定,但 Q3-S21 无论怎么裁都不改变 Q3 不通过的结果。
