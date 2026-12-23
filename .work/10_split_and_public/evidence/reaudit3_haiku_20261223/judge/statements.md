### Q1 (AE 域中 AESER 与 AESEV 的区别是什么?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q1-S01 | 两者都是 AE 域中的 Record Qualifier | (无引用) |
| Q1-S02 | AESER 判断事件是否严重 (法规意义上的 seriousness) | (无引用) |
| Q1-S03 | AESEV 描述事件的严重程度或强度 (severity/intensity) | (无引用) |
| Q1-S04 | 严重不等于严重程度高, 两者相互独立 | (无引用) |
| Q1-S05 | 表: AESER 的 Label = Serious Event | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S06 | 表: AESEV 的 Label = Severity/Intensity | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S07 | 表: AESER 的 Type = Char | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S08 | 表: AESEV 的 Type = Char | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S09 | 表: AESER 的 Role = Record Qualifier | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S10 | 表: AESEV 的 Role = Record Qualifier | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S11 | 表: AESER 的 Core = Exp | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S12 | 表: AESEV 的 Core = Perm | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S13 | 表: AESER 的 Controlled Terms = (NY) C66742 | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S14 | 表: AESEV 的 Controlled Terms = (AESEV) C66769 | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S15 | 表: AESER 的取值 = "Y" / "N" | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S16 | 表: AESEV 的取值 = MILD / MODERATE / SEVERE 等 | domains/AE/spec.md -- AESER; domains/AE/spec.md -- AESEV |
| Q1-S17 | AESER 是事件是否满足严重不良事件判定标准的 Y/N 标志 | domains/AE/spec.md -- AESER |
| Q1-S18 | CDISC Notes 明确写明 "Is this a serious event? Valid values are "Y" and "N"." (引语) | domains/AE/spec.md -- AESER |
| Q1-S19 | AESEV 描述事件的严重程度, 示例值为 "MILD"、"MODERATE"、"SEVERE" | domains/AE/spec.md -- AESEV |
| Q1-S20 | AESER 使用 Yes/No 响应类 codelist C66742 (No Yes Response) | terminology/core/ae.md 及 domains/AE/spec.md Controlled Terminology 段 |
| Q1-S21 | AESEV 使用 codelist C66769 (Severity/Intensity Scale for Adverse Events) | terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events (C66769) |
| Q1-S22 | 该 codelist 非 extensible | 同上 |
| Q1-S23 | 其取值为 MILD (C41338)、MODERATE (C41339)、SEVERE (C41340) | 同上 |
| Q1-S24 | AESER 与各严重性分类变量相关, 如 AESDTH、AESHOSP、AESLIFE 等 | domains/AE/assumptions.md -- item_7 |
| Q1-S25 | 若 CRF 先问 "Serious?" 再逐项勾选, 只有回答 "Yes" 时才需至少有一个分类变量为 "Y" | domains/AE/assumptions.md -- item_7 |
| Q1-S26 | 在使用 CTCAE 等标准毒性分级的研究中, AESEV 可能被 AETOXGR 替代 | domains/AE/assumptions.md -- item_7d |
| Q1-S27 | 通常 AESEV 与 AETOXGR 二者只填其一 | 同上 |
| Q1-S28 | 若两者都需要填写, 需通过 Define-XML 的 external codelist 说明所用词典及版本 | 同上 |
| Q1-S29 | 示例第 1 行: AESEV 为 SEVERE 而 AESER 为 "N" | domains/AE/examples.md -- Example 1 |
| Q1-S30 | 示例第 3 行: AESER 为 "Y" 而 AESEV 为 MODERATE | 同上 |
| Q1-S31 | 这说明严重程度高的事件不一定是严重事件, 反之亦然 | 同上 |

### Q2 (Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q2-S01 | 在 Interventions 和 Events 类域中, 修改后的文本存放在 --MODIFY | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S02 | 原始主题变量: Events 为 --TERM, Interventions 为 --TRT | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S03 | --MODIFY 的角色为 Synonym Qualifier (修饰 --TERM 或 --TRT) | model/02_observation_classes.md, 3.1.2 Events 变量表 #2; 3.1.1 Interventions 变量表 #2 |
| Q2-S04 | 词典编码后的标准化文本存放在 --DECOD | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S05 | 除 PE 外, 大多数情况下词典编码结果都派生到 --DECOD | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S06 | 对 Events 而言, --DECOD 相当于 MedDRA 的 Preferred Term (PT) | model/02_observation_classes.md, 3.1.2 #5 |
| Q2-S07 | 表: AE 的原始变量 = AETERM | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S08 | 表: AE 的修改后文本 = AEMODIFY | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S09 | 表: AE 的标准化文本 = AEDECOD | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S10 | 表: CM 的原始变量 = CMTRT | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S11 | 表: CM 的修改后文本 = CMMODIFY | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S12 | 表: CM 的标准化文本 = CMDECOD | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S13 | 表: MH 的原始变量 = MHTERM | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S14 | 表: MH 的修改后文本 = MHMODIFY | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S15 | 表: MH 的标准化文本 = MHDECOD | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S16 | MHMODIFY 为 Permissible 变量, 在 sponsor 流程允许修改术语编码时应包含 | domains/MH/assumptions.md, item_2 b–c; domains/MH/spec.md, MHMODIFY |
| Q2-S17 | 若使用标准词典编码, MHDECOD 填入词典派生的 preferred term | 同上 |
| Q2-S18 | PE 是 Findings 类域, 不属于本题范围 | (该句无引用; 段末引用见下两条) |
| Q2-S19 | PE 的修改对象是 PEORRES 而非主题变量 | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S20 | PE 的修改文本存于 PEMODIFY | chapters/ch04_general_assumptions.md, 4.3.6 |
| Q2-S21 | PE 的词典派生文本存于 PESTRESC | chapters/ch04_general_assumptions.md, 4.3.6 |

### Q3 (SUPPQUAL 什么情况下使用? 举一个 AE 的例子)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q3-S01 | SDTM 不允许新增变量 | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 |
| Q3-S02 | 当 SDTMIG 标准变量无法容纳研究方自定义的非标准变量 (NSV) 时, 用 Supplemental Qualifiers 特殊用途数据集 (SUPP--) 记录这些值 | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 |
| Q3-S03 | 通过关键变量与父记录关联 | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 |
| Q3-S04 | 适用的父域包括 Events、Findings、Interventions 类的通用观察类数据集, 以及 DM 和 SV | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 |
| Q3-S05 | 每个含 NSV 的域数据集对应一个单独的 SUPP-- 数据集 (一一对应) | chapters/ch08_relationships.md -- 8.4.2 |
| Q3-S06 | 例如 AE 对应 suppae.xpt | chapters/ch08_relationships.md -- 8.4.2 |
| Q3-S07 | 单一 SUPPQUAL 数据集的做法已在 SDTMIG v3.1 中废弃 | chapters/ch08_relationships.md -- 8.4.2 |
| Q3-S08 | 每条记录对应一个 NSV/值组合 | domains/SUPPQUAL/spec.md -- QVAL |
| Q3-S09 | 包含 QNAM、QLABEL、QVAL、QORIG、QEVAL 等列 | domains/SUPPQUAL/spec.md -- QVAL |
| Q3-S10 | QVAL 为必填, 不允许为空 | domains/SUPPQUAL/spec.md -- QVAL |
| Q3-S11 | 前六列 (STUDYID…QNAM) 组合必须唯一 | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S12 | 同一事件若有多个评估者的判断, 应使用不同的 QNAM, 如 "AETRTEMI" 与 "AETRTEMA" | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S13 | 主评估放在标准域中, 次评估放入 SUPP-- | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S14 | 次评估的 QNAM 在标准变量名后追加 "1" | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S15 | 若标准变量名已是 8 个字符, 则替换最后一个字符为 "1" | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S16 | 例如 AERELNS 因已满 8 位, 次评估使用 AERELNS1 | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S17 | QEVAL 用于标识主观归因的评估者 (如 "SPONSOR"、"ADJUDICATION COMMITTEE") | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S18 | 客观数据的 QEVAL 为空 | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S19 | 示例: 研究方在 CRF 中收集了「其他具有医学重要性的严重不良事件」 | domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples |
| Q3-S20 | 这类分类不在标准 AE 变量中, 因此放入 SUPPAE | domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples |
| Q3-S21 | 研究方根据 AE 数据派生了治疗期突发标志 (AETRTEM) | domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples |
| Q3-S22 | suppae.xpt 表 Row 1: 1996001 / AE / 99-401 / AESEQ / 1 / AESOSP / Other Medically Important SAE / Spontaneous Abortion / CRF / (QEVAL 空) —— 逐格核 | domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples |
| Q3-S23 | suppae.xpt 表 Row 2: 1996001 / AE / 99-401 / AESEQ / 1 / AETRTEM / Treatment Emergent Flag / N / Derived / SPONSOR —— 逐格核 | domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples |
| Q3-S24 | Row 1: AESOSP 是 Appendix C1 中的标准 QNAM 代码 | domains/AE/assumptions.md -- item_7 |
| Q3-S25 | Row 1: AESOSP 用于记录 "Other Medically Important SAE" 的描述 | 同上 |
| Q3-S26 | Row 1: 该记录来自 CRF, 是客观数据, 因此 QEVAL 为空 | 同上 (引用在这一句的末尾) |
| Q3-S27 | Row 2: AETRTEM 的值由研究方派生, QEVAL 为 "SPONSOR" | (无引用) |
| Q3-S28 | Row 2: (AETRTEM 这条) 属于主观归因 | (无引用) |
| Q3-S29 | AE 的 AESEV、AEREL 由研究者记录在 ae.xpt 中 | chapters/ch04_general_assumptions.md -- 4.5.4 |
| Q3-S30 | 裁定委员会的 AESEV1、AEREL1 记录在 suppae.xpt 中, QEVAL 为 "ADJUDICATION COMMITTEE" | chapters/ch04_general_assumptions.md -- 4.5.4 |

### Q4 (What is the purpose of the RELREC dataset and how are RELID values used?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q4-S01 | The Related Records (RELREC) dataset describes relationships that the sponsor has collected between records | (无引用) |
| Q4-S02 | It serves two purposes (peer-record and dataset-level relationships) | (无引用) |
| Q4-S03 | Peer-record: it links records for a subject within or across domains | chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md overview |
| Q4-S04 | for example an adverse event to the concomitant medications taken to treat it | chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md overview |
| Q4-S05 | Relationships are "collected relationships," captured through explicit CRF references, checkboxes, or CRF design | chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md overview |
| Q4-S06 | Dataset-level: it describes how whole datasets relate, such as a one-to-many parent-child link between TU and TR | chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md Example 1 |
| Q4-S07 | This should be used only when information has been split across datasets that need to be examined together | chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md Example 1 |
| Q4-S08 | RELREC is not needed to associate SUPP-- or CO records with their parent records, because those datasets already carry the parent keys | chapters/ch08_relationships.md §8.4 / §8.3 |
| Q4-S09 | RELID: Label = Relationship Identifier | domains/RELREC/spec.md |
| Q4-S10 | RELID: Type = Char | domains/RELREC/spec.md |
| Q4-S11 | RELID: Role = Record Qualifier | domains/RELREC/spec.md |
| Q4-S12 | RELID: Core = Req | domains/RELREC/spec.md |
| Q4-S13 | RELID: Controlled Terms = None | domains/RELREC/spec.md |
| Q4-S14 | RELID is chosen by the sponsor | domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1 |
| Q4-S15 | RELID must be unique within USUBJID | domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1 |
| Q4-S16 | All RELREC records for the same USUBJID with the same RELID are considered related | domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1 |
| Q4-S17 | It is recommended to use a consistent naming convention, such as all letters, all numbers, or capitalized values | chapters/ch08_relationships.md §8.2 |
| Q4-S18 | RELID is meaningful only within the RELREC dataset | domains/RELREC/spec.md |
| Q4-S19 | The generalization below is given in the SDTMIG v2.0 model text | model/06_relationship_datasets.md §6.1 |
| Q4-S20 | The model text generalizes this uniqueness to the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID) | 同上 |
| Q4-S21 | For dataset-level relationships, USUBJID and IDVARVAL are null | domains/RELREC/examples.md Example 1 |
| Q4-S22 | RELID still groups the rows | domains/RELREC/examples.md Example 1 |
| Q4-S23 | In the TU/TR example, both rows carry RELID "1" | domains/RELREC/examples.md Example 1 |
| Q4-S24 | (TU/TR example) RELTYPE is ONE for TU and MANY for TR | domains/RELREC/examples.md Example 1 |
| Q4-S25 | Worked example: Rows 1–3 use RELID "1" to relate AE AESEQ=5 to CM CMSEQ=11 and 12 | chapters/ch08_relationships.md §8.2.2, Example 1 |
| Q4-S26 | Rows 4–6 use RELID "2" to relate the same AE record (AESEQ=5) to LB LBSEQ=47 and 48 | chapters/ch08_relationships.md §8.2.2, Example 1 |
| Q4-S27 | Because the two relationships have different RELIDs, the AE record participates in two distinct relationships | chapters/ch08_relationships.md §8.2.2, Example 1 |
| Q4-S28 | The CM and LB records are not linked to each other | chapters/ch08_relationships.md §8.2.2, Example 1 |
| Q4-S29 | Example 2 places all five records under one RELID | chapters/ch08_relationships.md §8.2.2 |
| Q4-S30 | showing that the same records can be grouped differently depending on how the data were collected | chapters/ch08_relationships.md §8.2.2 |
| Q4-S31 | Example 3 uses CMGRPID to reduce the number of rows | chapters/ch08_relationships.md §8.2.2 |

### Q5 (Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q5-S01 | Five variables have Core = Exp (Expected) in the EX domain | According to the EX specification (文字指明, 没有 [Source] 标记; 表里逐行标了来源) |
| Q5-S02 | 表: EXDOSE 的 Core = Exp | domains/EX/spec.md |
| Q5-S03 | 表: EXDOSE 的 Label = Dose | domains/EX/spec.md |
| Q5-S04 | 表: EXDOSE 的 Type = Num | domains/EX/spec.md |
| Q5-S05 | 表: EXDOSE 的 Role = Record Qualifier | domains/EX/spec.md |
| Q5-S06 | 表: EXDOSE 的 Controlled Terms = — | domains/EX/spec.md |
| Q5-S07 | 表: EXDOSU 的 Core = Exp | domains/EX/spec.md |
| Q5-S08 | 表: EXDOSU 的 Label = Dose Units | domains/EX/spec.md |
| Q5-S09 | 表: EXDOSU 的 Type = Char | domains/EX/spec.md |
| Q5-S10 | 表: EXDOSU 的 Role = Variable Qualifier | domains/EX/spec.md |
| Q5-S11 | 表: EXDOSU 的 Controlled Terms = (UNIT) C71620 | domains/EX/spec.md |
| Q5-S12 | 表: EXDOSFRM 的 Core = Exp | domains/EX/spec.md |
| Q5-S13 | 表: EXDOSFRM 的 Label = Dose Form | domains/EX/spec.md |
| Q5-S14 | 表: EXDOSFRM 的 Type = Char | domains/EX/spec.md |
| Q5-S15 | 表: EXDOSFRM 的 Role = Variable Qualifier | domains/EX/spec.md |
| Q5-S16 | 表: EXDOSFRM 的 Controlled Terms = (FRM) C66726 | domains/EX/spec.md |
| Q5-S17 | 表: EXSTDTC 的 Core = Exp | VARIABLE_INDEX.md |
| Q5-S18 | 表: EXSTDTC 的 Label = Start Date/Time of Treatment | VARIABLE_INDEX.md |
| Q5-S19 | 表: EXSTDTC 的 Type = Char | VARIABLE_INDEX.md |
| Q5-S20 | 表: EXSTDTC 的 Role = Timing | VARIABLE_INDEX.md |
| Q5-S21 | 表: EXSTDTC 的 Controlled Terms = ISO 8601 datetime or interval | VARIABLE_INDEX.md |
| Q5-S22 | 表: EXENDTC 的 Core = Exp | VARIABLE_INDEX.md |
| Q5-S23 | 表: EXENDTC 的 Label = End Date/Time of Treatment | VARIABLE_INDEX.md |
| Q5-S24 | 表: EXENDTC 的 Type = Char | VARIABLE_INDEX.md |
| Q5-S25 | 表: EXENDTC 的 Role = Timing | VARIABLE_INDEX.md |
| Q5-S26 | 表: EXENDTC 的 Controlled Terms = ISO 8601 datetime or interval | VARIABLE_INDEX.md |
| Q5-S27 | EXDOSE is described as "Amount of EXTRT when numeric. Not populated when EXDOSTXT is populated." (引语) | domains/EX/spec.md |
| Q5-S28 | Expected means the variable should be populated when the data are available | chapters/ch04_general_assumptions.md §4.1.5 |
| Q5-S29 | (Expected variables) may contain some nulls | chapters/ch04_general_assumptions.md §4.1.5 |
| Q5-S30 | If the study does not include the data item, the column must still be included | chapters/ch04_general_assumptions.md §4.1.5 |
| Q5-S31 | and the Define-XML must state that the study does not include it | chapters/ch04_general_assumptions.md §4.1.5 |
| Q5-S32 | The EX spec file in context does not include the full specification rows for EXSTDTC and EXENDTC | (答案自述) |
| Q5-S33 | Their Core value and other attributes come from the VARIABLE_INDEX.md summary | (答案自述) |

### Obs2 (--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Obs2-S01 | 只知道年和月时, --DTC 应写成 YYYY-MM | (该段无引用, 示例句有) |
| Obs2-S02 | 即对缺失的日和时间部分做右截断, 不补写日或时间 | (同上) |
| Obs2-S03 | 示例: 原始记录为 "December, 2003" (日和时间均未知), ISO 8601 写法为 2003-12 | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S04 | 缺失的是末尾的组成部分 (日、时、分、秒) 时, 直接省略, 不加占位符 | chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables; 4.4.2 Date/Time Precision |
| Obs2-S05 | 年份为 4 位, 月份为 2 位, 月份不足两位时前补 0 (如 2003-03) | chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables; 4.4.2 Date/Time Precision |
| Obs2-S06 | 不要写成 2003-12-、2003-12-01 或 2003-12-- | (无引用) |
| Obs2-S07 | 2003-12-01 会被解读为已知具体日期, 改变了数据含义 | (无引用) |
| Obs2-S08 | 连字符 (-) 仅用于中间缺失的组成部分 | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S09 | 例如只知道年和日、不知道月时写 2003---15 | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S10 | 只知道年和月时无需使用连字符 (指占位连字符) | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S11 | 若需表示不确定区间, 可用 solidus (/) 连接起止时间 | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S12 | 例如 "2003 年 1 月至 2003 年 6 月" 可写为 2003-01/2003-06 | chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision |
| Obs2-S13 | 知识库补充说明指出, 不应使用部分日期推导研究日 (--DY) | chapters/ch04_general_assumptions.md -- 4.4.4 Use of the Study Day Variables |
| Obs2-S14 | --DTC: Label = Date/Time of Collection | model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes |
| Obs2-S15 | --DTC: Type = Char | model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes |
| Obs2-S16 | --DTC: Role = Timing | model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes |
| Obs2-S17 | --DTC: Controlled Terms = ISO 8601 datetime or interval | model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes |

### Obs5 (Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Obs5-S01 | The DM domain has 7 Required (Core = Req) variables | domains/DM/spec.md |
| Obs5-S02 | 表: STUDYID 的 Core = Req | domains/DM/spec.md |
| Obs5-S03 | 表: STUDYID 的 Label = Study Identifier | domains/DM/spec.md |
| Obs5-S04 | 表: STUDYID 的 Type = Char | domains/DM/spec.md |
| Obs5-S05 | 表: STUDYID 的 Role = Identifier | domains/DM/spec.md |
| Obs5-S06 | 表: DOMAIN 的 Core = Req | domains/DM/spec.md |
| Obs5-S07 | 表: DOMAIN 的 Label = Domain Abbreviation | domains/DM/spec.md |
| Obs5-S08 | 表: DOMAIN 的 Type = Char | domains/DM/spec.md |
| Obs5-S09 | 表: DOMAIN 的 Role = Identifier | domains/DM/spec.md |
| Obs5-S10 | 表: USUBJID 的 Core = Req | domains/DM/spec.md |
| Obs5-S11 | 表: USUBJID 的 Label = Unique Subject Identifier | domains/DM/spec.md |
| Obs5-S12 | 表: USUBJID 的 Type = Char | domains/DM/spec.md |
| Obs5-S13 | 表: USUBJID 的 Role = Identifier | domains/DM/spec.md |
| Obs5-S14 | 表: SUBJID 的 Core = Req | domains/DM/spec.md |
| Obs5-S15 | 表: SUBJID 的 Label = Subject Identifier for the Study | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S16 | 表: SUBJID 的 Type = Char | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S17 | 表: SUBJID 的 Role = Topic | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S18 | 表: SITEID 的 Core = Req | domains/DM/spec.md |
| Obs5-S19 | 表: SITEID 的 Label = Study Site Identifier | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S20 | 表: SITEID 的 Type = Char | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S21 | 表: SITEID 的 Role = Record Qualifier | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S22 | 表: SEX 的 Core = Req | domains/DM/spec.md |
| Obs5-S23 | 表: SEX 的 Label = Sex | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S24 | 表: SEX 的 Type = Char | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S25 | 表: SEX 的 Role = Record Qualifier | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S26 | 表: COUNTRY 的 Core = Req | domains/DM/spec.md |
| Obs5-S27 | The Core grouping in domains/DM/spec.md lists these seven as Req | domains/DM/spec.md |
| Obs5-S28 | For SUBJID, SITEID, and SEX, the Label and Role come from the v2.0 model table, which is a different source from the SDTMIG spec | model/03_special_purpose_domains.md §3.2.1 |
| Obs5-S29 | The retrieved context does not include the COUNTRY definition, so its Label, Type, Role, and Controlled Terms are not shown | (答案自述) |
| Obs5-S30 | For STUDYID, DOMAIN, and USUBJID, the Label, Type, and Role values are from domains/DM/spec.md | domains/DM/spec.md |
| Obs5-S31 | so treat those values (SUBJID, SITEID, SEX 的 Label 和 Role) as indicative | (指引) |
| Obs5-S32 | The Expected (Exp) variables are RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, AGE, AGEU, RACE, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, ACTARMUD | domains/DM/spec.md |
| Obs5-S33 | The remaining eight are Permissible (Perm) | domains/DM/spec.md |

