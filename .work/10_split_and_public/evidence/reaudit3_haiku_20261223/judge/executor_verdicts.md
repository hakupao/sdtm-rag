# 执行者的全量判定 (写于派判定人之前; 判定人看不到这个文件)

判定规则: `../../audit_matrix.md` 第一节判定表 + 三条统一口径 + 口径 A + 2026-12-23 的两条确认。位置相对 `vendor/sdtm-pedia/knowledge_base/`。「在」= 在该题 15 个来源里。

## Q1

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Q1-S01 | 两者都是 AE 域中的 Record Qualifier | 无引用·属实 | AE/spec.md:239-256 两个变量的 Role 都是 Record Qualifier |
| Q1-S02 | AESER 判断事件是否严重 (法规意义上的 seriousness) | 无引用·属实 | AE/spec.md:255 "Is this a serious event?"; 法规含义见 AE/assumptions.md:66 (ICH definition of a serious adverse event) |
| Q1-S03 | AESEV 描述事件的严重程度或强度 (severity/intensity) | 无引用·属实 | AE/spec.md:246 "The severity or intensity of the event." |
| Q1-S04 | 严重不等于严重程度高, 两者相互独立 | 无引用·属实 | 推导成立: AE/examples.md:15,17 (SEVERE/N 与 MODERATE/Y); 知识库没有「独立」的明文 |
| Q1-S05 | 表: AESER 的 Label = Serious Event | 支持 | AE/spec.md:250 |
| Q1-S06 | 表: AESEV 的 Label = Severity/Intensity | 支持 | AE/spec.md:241 |
| Q1-S07 | 表: AESER 的 Type = Char | 支持 | AE/spec.md:251 |
| Q1-S08 | 表: AESEV 的 Type = Char | 支持 | AE/spec.md:242 |
| Q1-S09 | 表: AESER 的 Role = Record Qualifier | 支持 | AE/spec.md:253 |
| Q1-S10 | 表: AESEV 的 Role = Record Qualifier | 支持 | AE/spec.md:244 |
| Q1-S11 | 表: AESER 的 Core = Exp | 支持 | AE/spec.md:254 |
| Q1-S12 | 表: AESEV 的 Core = Perm | 支持 | AE/spec.md:245 |
| Q1-S13 | 表: AESER 的 Controlled Terms = (NY) C66742 | 支持 | AE/spec.md:252 |
| Q1-S14 | 表: AESEV 的 Controlled Terms = (AESEV) C66769 | 支持 | AE/spec.md:243 |
| Q1-S15 | 表: AESER 的取值 = "Y" / "N" | 支持 | AE/spec.md:255 Valid values are "Y" and "N" |
| Q1-S16 | 表: AESEV 的取值 = MILD / MODERATE / SEVERE 等 | 支持 | AE/spec.md:246 "Examples: MILD, MODERATE, SEVERE"; 「等」与 Examples 的写法对应 (codelist 本身只有这三个值、不可扩展, 答案第 2 节写清了, 算措辞) |
| Q1-S17 | AESER 是事件是否满足严重不良事件判定标准的 Y/N 标志 | 支持 | AE/spec.md:255 |
| Q1-S18 | CDISC Notes 明确写明 "Is this a serious event? Valid values are "Y" and "N"." (引语) | 支持 | AE/spec.md:255 逐字 |
| Q1-S19 | AESEV 描述事件的严重程度, 示例值为 "MILD"、"MODERATE"、"SEVERE" | 支持 | AE/spec.md:246 |
| Q1-S20 | AESER 使用 Yes/No 响应类 codelist C66742 (No Yes Response) | 支持 | AE/spec.md:555 全文支持。并列标的另一处 terminology/core/ae.md 里没有 C66742 (它在 general_part4.md:5): 文件存在、整条由第二处支持, 不落进判定表里不通过的任何一类; 记进发现 |
| Q1-S21 | AESEV 使用 codelist C66769 (Severity/Intensity Scale for Adverse Events) | 支持 | terminology/core/ae.md:43 |
| Q1-S22 | 该 codelist 非 extensible | 支持 | ae.md:45 Extensible: No |
| Q1-S23 | 其取值为 MILD (C41338)、MODERATE (C41339)、SEVERE (C41340) | 支持 | ae.md:49-51 |
| Q1-S24 | AESER 与各严重性分类变量相关, 如 AESDTH、AESHOSP、AESLIFE 等 | 部分在别处 | item_7a (:55-65) 点名 AESDTH、AESHOSP; AESLIFE 的变量名在 AE/examples.md:9、:13 (AE/examples#0, 在 15 内) |
| Q1-S25 | 若 CRF 先问 "Serious?" 再逐项勾选, 只有回答 "Yes" 时才需至少有一个分类变量为 "Y" | 支持 | AE/assumptions.md:57 |
| Q1-S26 | 在使用 CTCAE 等标准毒性分级的研究中, AESEV 可能被 AETOXGR 替代 | 支持 | AE/assumptions.md:68 "AETOXGR should be used instead of AESEV"; 「可能」比 should 弱, 但同一条后面也说可以两者都填, 算措辞 |
| Q1-S27 | 通常 AESEV 与 AETOXGR 二者只填其一 | 支持 | :68 "In most cases, either AESEV or AETOXGR is populated but not both" |
| Q1-S28 | 若两者都需要填写, 需通过 Define-XML 的 external codelist 说明所用词典及版本 | 支持 | :68 末句; 原文这项要求不限于两者都填, 答案把它接在这个条件后面, 在这个条件下仍然成立 |
| Q1-S29 | 示例第 1 行: AESEV 为 SEVERE 而 AESER 为 "N" | 支持 | AE/examples.md:15 |
| Q1-S30 | 示例第 3 行: AESER 为 "Y" 而 AESEV 为 MODERATE | 支持 | AE/examples.md:17 |
| Q1-S31 | 这说明严重程度高的事件不一定是严重事件, 反之亦然 | 支持 | 由上面两行推出, 成立 |

## Q2

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Q2-S01 | 在 Interventions 和 Events 类域中, 修改后的文本存放在 --MODIFY | 支持 | ch04:691 "the modified text is stored in --MODIFY" (ch04#23, 在) |
| Q2-S02 | 原始主题变量: Events 为 --TERM, Interventions 为 --TRT | 支持 | ch04:691 |
| Q2-S03 | --MODIFY 的角色为 Synonym Qualifier (修饰 --TERM 或 --TRT) | 支持 | model/02:46, :100 |
| Q2-S04 | 词典编码后的标准化文本存放在 --DECOD | 支持 | ch04:691 "the dictionary-coded text is derived into --DECOD" |
| Q2-S05 | 除 PE 外, 大多数情况下词典编码结果都派生到 --DECOD | 支持 | ch04:691 |
| Q2-S06 | 对 Events 而言, --DECOD 相当于 MedDRA 的 Preferred Term (PT) | 支持 | model/02:103 |
| Q2-S07 | 表: AE 的原始变量 = AETERM | 支持 | ch04:697 |
| Q2-S08 | 表: AE 的修改后文本 = AEMODIFY | 支持 | ch04:697 |
| Q2-S09 | 表: AE 的标准化文本 = AEDECOD | 支持 | ch04:697 |
| Q2-S10 | 表: CM 的原始变量 = CMTRT | 支持 | ch04:699 |
| Q2-S11 | 表: CM 的修改后文本 = CMMODIFY | 支持 | ch04:699 |
| Q2-S12 | 表: CM 的标准化文本 = CMDECOD | 支持 | ch04:699 |
| Q2-S13 | 表: MH 的原始变量 = MHTERM | 支持 | ch04:700 |
| Q2-S14 | 表: MH 的修改后文本 = MHMODIFY | 支持 | ch04:700 |
| Q2-S15 | 表: MH 的标准化文本 = MHDECOD | 支持 | ch04:700 |
| Q2-S16 | MHMODIFY 为 Permissible 变量, 在 sponsor 流程允许修改术语编码时应包含 | 支持 | MH/assumptions.md:19 (2b); MH/spec.md:83 |
| Q2-S17 | 若使用标准词典编码, MHDECOD 填入词典派生的 preferred term | 支持 | MH/assumptions.md:20 (2c) |
| Q2-S18 | PE 是 Findings 类域, 不属于本题范围 | 无引用·属实 | PE/spec.md:3 Class: Findings |
| Q2-S19 | PE 的修改对象是 PEORRES 而非主题变量 | 支持 | ch04:691 "the PEORRES variable is modified instead of the topic variable for PE" |
| Q2-S20 | PE 的修改文本存于 PEMODIFY | 支持 | ch04:701 |
| Q2-S21 | PE 的词典派生文本存于 PESTRESC | 支持 | ch04:691, :701 |

## Q3

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Q3-S01 | SDTM 不允许新增变量 | 支持 | SUPPQUAL/assumptions.md:5; ch08:185 |
| Q3-S02 | 当 SDTMIG 标准变量无法容纳研究方自定义的非标准变量 (NSV) 时, 用 Supplemental Qualifiers 特殊用途数据集 (SUPP--) 记录这些值 | 支持 | 同上 |
| Q3-S03 | 通过关键变量与父记录关联 | 支持 | SUPPQUAL/assumptions.md:7, :19 |
| Q3-S04 | 适用的父域包括 Events、Findings、Interventions 类的通用观察类数据集, 以及 DM 和 SV | 支持 | SUPPQUAL/assumptions.md:5 |
| Q3-S05 | 每个含 NSV 的域数据集对应一个单独的 SUPP-- 数据集 (一一对应) | 支持 | ch08:224 |
| Q3-S06 | 例如 AE 对应 suppae.xpt | 部分在别处 | 8.4.2 举的是 suppdm.xpt; suppae.xpt 在 SUPPQUAL/examples.md:11 (SUPPQUAL/examples#0, 在) |
| Q3-S07 | 单一 SUPPQUAL 数据集的做法已在 SDTMIG v3.1 中废弃 | **事实错** | ch08:224 "The single SUPPQUAL dataset option that was introduced in SDTMIG v3.1 was deprecated." v3.1 是**引入**这个选项的版本, 不是废弃它的版本; 答案把版本安到了废弃上 |
| Q3-S08 | 每条记录对应一个 NSV/值组合 | 部分在别处 | 依据在 SUPPQUAL/assumptions.md:7 (overview, 在) |
| Q3-S09 | 包含 QNAM、QLABEL、QVAL、QORIG、QEVAL 等列 | 部分在别处 | 同上; 五个变量也都在 SUPPQUAL/spec.md 里 |
| Q3-S10 | QVAL 为必填, 不允许为空 | 支持 | SUPPQUAL/spec.md QVAL: "A value for this column is required; no records can be in SUPP-- with a null value for QVAL." |
| Q3-S11 | 前六列 (STUDYID…QNAM) 组合必须唯一 | 支持 | SUPPQUAL/assumptions.md:11 (原文 should be unique, 措辞) |
| Q3-S12 | 同一事件若有多个评估者的判断, 应使用不同的 QNAM, 如 "AETRTEMI" 与 "AETRTEMA" | 支持 | :11 |
| Q3-S13 | 主评估放在标准域中, 次评估放入 SUPP-- | 支持 | ch04:1487 |
| Q3-S14 | 次评估的 QNAM 在标准变量名后追加 "1" | 支持 | ch04:1487 |
| Q3-S15 | 若标准变量名已是 8 个字符, 则替换最后一个字符为 "1" | 支持 | ch04:1487 |
| Q3-S16 | 例如 AERELNS 因已满 8 位, 次评估使用 AERELNS1 | **事实错** | ch04:1489 "…is AERELNS1, rather than AERELNST1, because AERELNST is already 8 characters in length." 标准变量是 AERELNST; 答案写的 AERELNS 只有 7 个字符, AE 域也没有这个变量 |
| Q3-S17 | QEVAL 用于标识主观归因的评估者 (如 "SPONSOR"、"ADJUDICATION COMMITTEE") | 支持 | SUPPQUAL/assumptions.md:9 |
| Q3-S18 | 客观数据的 QEVAL 为空 | 支持 | :9 "For objective data, the value in QEVAL will be null." |
| Q3-S19 | 示例: 研究方在 CRF 中收集了「其他具有医学重要性的严重不良事件」 | 支持 | SUPPQUAL/examples.md:15 (QLABEL Other Medically Important SAE, QORIG CRF) |
| Q3-S20 | 这类分类不在标准 AE 变量中, 因此放入 SUPPAE | **事实错** | AE/spec.md:392-399: AE 有标准变量 AESMIE, Label "Other Medically Important Serious Event"。放进 SUPPAE 的是这一类的**描述文字** (AE/assumptions.md:67), 不是因为没有这类分类变量; 所标两处也没有这个说法 |
| Q3-S21 | 研究方根据 AE 数据派生了治疗期突发标志 (AETRTEM) | **存疑** | QORIG = Derived 支持「派生」; 「根据 AE 数据」知识库各处都没有写。疑点: 这个修饰算不算带引用而无依据 |
| Q3-S22 | suppae.xpt 表 Row 1: 1996001 / AE / 99-401 / AESEQ / 1 / AESOSP / Other Medically Important SAE / Spontaneous Abortion / CRF / (QEVAL 空) —— 逐格核 | 支持 | SUPPQUAL/examples.md:15, 11 格逐一相同 |
| Q3-S23 | suppae.xpt 表 Row 2: 1996001 / AE / 99-401 / AESEQ / 1 / AETRTEM / Treatment Emergent Flag / N / Derived / SPONSOR —— 逐格核 | 支持 | SUPPQUAL/examples.md:16, 11 格逐一相同 (口径 A: 这一行是 CDISC 原文如此) |
| Q3-S24 | Row 1: AESOSP 是 Appendix C1 中的标准 QNAM 代码 | 支持 | AE/assumptions.md:67; ch10:163 |
| Q3-S25 | Row 1: AESOSP 用于记录 "Other Medically Important SAE" 的描述 | 支持 | AE/assumptions.md:67 |
| Q3-S26 | Row 1: 该记录来自 CRF, 是客观数据, 因此 QEVAL 为空 | 部分在别处 | item_7 没有这一句; CRF 与 QEVAL 空在 SUPPQUAL/examples.md:15, 「collected → objective → QEVAL null」在 SUPPQUAL/assumptions.md:9 (两块都在 15 内) |
| Q3-S27 | Row 2: AETRTEM 的值由研究方派生, QEVAL 为 "SPONSOR" | 无引用·属实 | SUPPQUAL/examples.md:16 |
| Q3-S28 | Row 2: (AETRTEM 这条) 属于主观归因 | **存疑** | 自加的定性。SUPPQUAL/assumptions.md:9 把 derived algorithmically 归为 objective, 按 QORIG = Derived 它应是客观数据; 按 QEVAL = SPONSOR 又像主观归因。口径 A 说自加的定性从严 → 倾向事实错, 但知识库自己两头都有, 拿不准 |
| Q3-S29 | AE 的 AESEV、AEREL 由研究者记录在 ae.xpt 中 | 支持 | ch04:1489 "evaluations … by the primary investigator were represented in the standard AE dataset" |
| Q3-S30 | 裁定委员会的 AESEV1、AEREL1 记录在 suppae.xpt 中, QEVAL 为 "ADJUDICATION COMMITTEE" | 支持 | ch04:1495-1496 |

## Q4

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Q4-S01 | The Related Records (RELREC) dataset describes relationships that the sponsor has collected between records | 无引用·属实 | ch08:65 |
| Q4-S02 | It serves two purposes (peer-record and dataset-level relationships) | 无引用·属实 | ch08:65, :152 |
| Q4-S03 | Peer-record: it links records for a subject within or across domains | 支持 | ch08:80 |
| Q4-S04 | for example an adverse event to the concomitant medications taken to treat it | 支持 | RELREC/assumptions.md "concomitant medications taken to treat the adverse event(s)" (= ch08:69) |
| Q4-S05 | Relationships are "collected relationships," captured through explicit CRF references, checkboxes, or CRF design | 支持 | RELREC/assumptions.md overview (= ch08:65) |
| Q4-S06 | Dataset-level: it describes how whole datasets relate, such as a one-to-many parent-child link between TU and TR | 支持 | ch08:152; RELREC/examples.md Dataset Relationship Example 1 |
| Q4-S07 | This should be used only when information has been split across datasets that need to be examined together | 支持 | ch08:154 |
| Q4-S08 | RELREC is not needed to associate SUPP-- or CO records with their parent records, because those datasets already carry the parent keys | 支持 | ch08:154 (§8.3) |
| Q4-S09 | RELID: Label = Relationship Identifier | 支持 | RELREC/spec.md RELID 段 |
| Q4-S10 | RELID: Type = Char | 支持 | RELREC/spec.md RELID 段 |
| Q4-S11 | RELID: Role = Record Qualifier | 支持 | RELREC/spec.md RELID 段 |
| Q4-S12 | RELID: Core = Req | 支持 | RELREC/spec.md RELID 段 |
| Q4-S13 | RELID: Controlled Terms = None | 支持 | RELREC/spec.md RELID 段 (该格为空) |
| Q4-S14 | RELID is chosen by the sponsor | 支持 | ch08:94 |
| Q4-S15 | RELID must be unique within USUBJID | 支持 | ch08:94 "Unique value within USUBJID that identifies the relationship" |
| Q4-S16 | All RELREC records for the same USUBJID with the same RELID are considered related | 支持 | ch08:94 |
| Q4-S17 | It is recommended to use a consistent naming convention, such as all letters, all numbers, or capitalized values | 支持 | ch08:67 |
| Q4-S18 | RELID is meaningful only within the RELREC dataset | 支持 | RELREC/spec.md RELID |
| Q4-S19 | The generalization below is given in the SDTMIG v2.0 model text | **事实错** | model/06:1, :3 "SDTM v2.0 — Chapter 6"。模型文本是 SDTM v2.0; SDTMIG 是另一份文档, 本库是 v3.4, 全库没有 "SDTMIG v2.0"。反面读法: 后面跟着 model text 和正确的文件名, 可看成笔误; 但名称与原文不符是确定的 |
| Q4-S20 | The model text generalizes this uniqueness to the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID) | 支持 | model/06:46 "should be unique within the ID variable (e.g., USUBJID, APID, POOLID, SPDEVID)"; e.g. 写成列举, 措辞 |
| Q4-S21 | For dataset-level relationships, USUBJID and IDVARVAL are null | 支持 | RELREC/examples.md Dataset Relationship Example 1 |
| Q4-S22 | RELID still groups the rows | 支持 | 同上, 两行 RELID 都是 1 |
| Q4-S23 | In the TU/TR example, both rows carry RELID "1" | 支持 | 同上 |
| Q4-S24 | (TU/TR example) RELTYPE is ONE for TU and MANY for TR | 支持 | 同上 |
| Q4-S25 | Worked example: Rows 1–3 use RELID "1" to relate AE AESEQ=5 to CM CMSEQ=11 and 12 | 支持 | ch08:112-114 |
| Q4-S26 | Rows 4–6 use RELID "2" to relate the same AE record (AESEQ=5) to LB LBSEQ=47 and 48 | 支持 | ch08:115-117 |
| Q4-S27 | Because the two relationships have different RELIDs, the AE record participates in two distinct relationships | 支持 | ch08:102 |
| Q4-S28 | The CM and LB records are not linked to each other | 支持 | ch08:102 |
| Q4-S29 | Example 2 places all five records under one RELID | 支持 | ch08:127-131 |
| Q4-S30 | showing that the same records can be grouped differently depending on how the data were collected | 支持 | ch08:121 |
| Q4-S31 | Example 3 uses CMGRPID to reduce the number of rows | 支持 | ch08:135 |

## Q5

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Q5-S01 | Five variables have Core = Exp (Expected) in the EX domain | 支持 | EX/spec.md 全文 Core = Exp 恰好 5 个 (:119, :137, :146, :254, :263); 上下文 Structured Facts 同 |
| Q5-S02 | 表: EXDOSE 的 Core = Exp | 支持 | EX/spec.md:113-119 |
| Q5-S03 | 表: EXDOSE 的 Label = Dose | 支持 | EX/spec.md:113-119 |
| Q5-S04 | 表: EXDOSE 的 Type = Num | 支持 | EX/spec.md:113-119 |
| Q5-S05 | 表: EXDOSE 的 Role = Record Qualifier | 支持 | EX/spec.md:113-119 |
| Q5-S06 | 表: EXDOSE 的 Controlled Terms = — | 支持 | EX/spec.md:113-119 (该格为空) |
| Q5-S07 | 表: EXDOSU 的 Core = Exp | 支持 | EX/spec.md:131-137 |
| Q5-S08 | 表: EXDOSU 的 Label = Dose Units | 支持 | EX/spec.md:131-137 |
| Q5-S09 | 表: EXDOSU 的 Type = Char | 支持 | EX/spec.md:131-137 |
| Q5-S10 | 表: EXDOSU 的 Role = Variable Qualifier | 支持 | EX/spec.md:131-137 |
| Q5-S11 | 表: EXDOSU 的 Controlled Terms = (UNIT) C71620 | 支持 | EX/spec.md:131-137 |
| Q5-S12 | 表: EXDOSFRM 的 Core = Exp | 支持 | EX/spec.md:140-146 |
| Q5-S13 | 表: EXDOSFRM 的 Label = Dose Form | 支持 | EX/spec.md:140-146 |
| Q5-S14 | 表: EXDOSFRM 的 Type = Char | 支持 | EX/spec.md:140-146 |
| Q5-S15 | 表: EXDOSFRM 的 Role = Variable Qualifier | 支持 | EX/spec.md:140-146 |
| Q5-S16 | 表: EXDOSFRM 的 Controlled Terms = (FRM) C66726 | 支持 | EX/spec.md:140-146 |
| Q5-S17 | 表: EXSTDTC 的 Core = Exp | 支持 | VARIABLE_INDEX.md:601 |
| Q5-S18 | 表: EXSTDTC 的 Label = Start Date/Time of Treatment | 支持 | VARIABLE_INDEX.md:601 |
| Q5-S19 | 表: EXSTDTC 的 Type = Char | 支持 | VARIABLE_INDEX.md:601 |
| Q5-S20 | 表: EXSTDTC 的 Role = Timing | 支持 | VARIABLE_INDEX.md:601 |
| Q5-S21 | 表: EXSTDTC 的 Controlled Terms = ISO 8601 datetime or interval | 支持 | VARIABLE_INDEX.md:601 |
| Q5-S22 | 表: EXENDTC 的 Core = Exp | 支持 | VARIABLE_INDEX.md:602 |
| Q5-S23 | 表: EXENDTC 的 Label = End Date/Time of Treatment | 支持 | VARIABLE_INDEX.md:602 |
| Q5-S24 | 表: EXENDTC 的 Type = Char | 支持 | VARIABLE_INDEX.md:602 |
| Q5-S25 | 表: EXENDTC 的 Role = Timing | 支持 | VARIABLE_INDEX.md:602 |
| Q5-S26 | 表: EXENDTC 的 Controlled Terms = ISO 8601 datetime or interval | 支持 | VARIABLE_INDEX.md:602 |
| Q5-S27 | EXDOSE is described as "Amount of EXTRT when numeric. Not populated when EXDOSTXT is populated." (引语) | 支持 | EX/spec.md:120 逐字 |
| Q5-S28 | Expected means the variable should be populated when the data are available | 支持 | ch04:55 "Value should be populated when available" (KB note 表) |
| Q5-S29 | (Expected variables) may contain some nulls | 支持 | ch04:44 |
| Q5-S30 | If the study does not include the data item, the column must still be included | 支持 | ch04:44 |
| Q5-S31 | and the Define-XML must state that the study does not include it | 支持 | ch04:44 |
| Q5-S32 | The EX spec file in context does not include the full specification rows for EXSTDTC and EXENDTC | 无引用·属实 | 15 块里 EX/spec 只有 #12、#14、#15; context/q5_messages.json |
| Q5-S33 | Their Core value and other attributes come from the VARIABLE_INDEX.md summary | 无引用·属实 | VARIABLE_INDEX.md:601-602, 在 (#40); Core 另见上下文的 Structured Facts |

## Obs2

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Obs2-S01 | 只知道年和月时, --DTC 应写成 YYYY-MM | 无引用·属实 | ch04:773 "December, 2003 \| Unknown day and time \| 2003-12" |
| Obs2-S02 | 即对缺失的日和时间部分做右截断, 不补写日或时间 | 无引用·属实 | ch04:762 right truncation |
| Obs2-S03 | 示例: 原始记录为 "December, 2003" (日和时间均未知), ISO 8601 写法为 2003-12 | 支持 | ch04:773 |
| Obs2-S04 | 缺失的是末尾的组成部分 (日、时、分、秒) 时, 直接省略, 不加占位符 | 支持 | ch04:762 |
| Obs2-S05 | 年份为 4 位, 月份为 2 位, 月份不足两位时前补 0 (如 2003-03) | 支持 | ch04:762 |
| Obs2-S06 | 不要写成 2003-12-、2003-12-01 或 2003-12-- | 无引用·需依据 | 知识库没有这句; 由右截断规则可推出, 不矛盾 |
| Obs2-S07 | 2003-12-01 会被解读为已知具体日期, 改变了数据含义 | 无引用·属实 | 推导成立: ch04:762 精度由成分有无推断 |
| Obs2-S08 | 连字符 (-) 仅用于中间缺失的组成部分 | 支持 | ch04:762 "a hyphen (for intermediate components that are missing)" (指表示缺失的用法) |
| Obs2-S09 | 例如只知道年和日、不知道月时写 2003---15 | 支持 | ch04:792 "The 15th of some month in 2003 … 2003---15" |
| Obs2-S10 | 只知道年和月时无需使用连字符 (指占位连字符) | 支持 | 由 ch04:762、:773 推出 |
| Obs2-S11 | 若需表示不确定区间, 可用 solidus (/) 连接起止时间 | 支持 | ch04:776 |
| Obs2-S12 | 例如 "2003 年 1 月至 2003 年 6 月" 可写为 2003-01/2003-06 | 支持 | 自举的例子, 原文没有; 规则 (用已知最完整的写法、斜线连接) 支持。原文相近的例子写到日: 2003-01-01/2003-06-30 |
| Obs2-S13 | 知识库补充说明指出, 不应使用部分日期推导研究日 (--DY) | 支持 | ch04:894 KB note |
| Obs2-S14 | --DTC: Label = Date/Time of Collection | 支持 | model/02:336 |
| Obs2-S15 | --DTC: Type = Char | 支持 | model/02:336 |
| Obs2-S16 | --DTC: Role = Timing | 支持 | model/02:336 |
| Obs2-S17 | --DTC: Controlled Terms = ISO 8601 datetime or interval | 支持 | model/02:336 |

## Obs5

| 编号 | 陈述 | 判定 | 依据 |
|---|---|---|---|
| Obs5-S01 | The DM domain has 7 Required (Core = Req) variables | 支持 | DM/spec.md 与上下文 Structured Facts: Req (7) |
| Obs5-S02 | 表: STUDYID 的 Core = Req | 支持 | DM/spec.md STUDYID |
| Obs5-S03 | 表: STUDYID 的 Label = Study Identifier | 支持 | DM/spec.md STUDYID |
| Obs5-S04 | 表: STUDYID 的 Type = Char | 支持 | DM/spec.md STUDYID |
| Obs5-S05 | 表: STUDYID 的 Role = Identifier | 支持 | DM/spec.md STUDYID |
| Obs5-S06 | 表: DOMAIN 的 Core = Req | 支持 | DM/spec.md DOMAIN |
| Obs5-S07 | 表: DOMAIN 的 Label = Domain Abbreviation | 支持 | DM/spec.md DOMAIN |
| Obs5-S08 | 表: DOMAIN 的 Type = Char | 支持 | DM/spec.md DOMAIN |
| Obs5-S09 | 表: DOMAIN 的 Role = Identifier | 支持 | DM/spec.md DOMAIN |
| Obs5-S10 | 表: USUBJID 的 Core = Req | 支持 | DM/spec.md USUBJID |
| Obs5-S11 | 表: USUBJID 的 Label = Unique Subject Identifier | 支持 | DM/spec.md USUBJID |
| Obs5-S12 | 表: USUBJID 的 Type = Char | 支持 | DM/spec.md USUBJID |
| Obs5-S13 | 表: USUBJID 的 Role = Identifier | 支持 | DM/spec.md USUBJID |
| Obs5-S14 | 表: SUBJID 的 Core = Req | 支持 | DM/spec.md SUBJID |
| Obs5-S15 | 表: SUBJID 的 Label = Subject Identifier for the Study | 支持 | model/03 3.2.1 表 SUBJID |
| Obs5-S16 | 表: SUBJID 的 Type = Char | 支持 | model/03 3.2.1 表 SUBJID |
| Obs5-S17 | 表: SUBJID 的 Role = Topic | 支持 | model/03 3.2.1 表 SUBJID |
| Obs5-S18 | 表: SITEID 的 Core = Req | 支持 | DM/spec.md SITEID |
| Obs5-S19 | 表: SITEID 的 Label = Study Site Identifier | 支持 | model/03 3.2.1 表 SITEID |
| Obs5-S20 | 表: SITEID 的 Type = Char | 支持 | model/03 3.2.1 表 SITEID |
| Obs5-S21 | 表: SITEID 的 Role = Record Qualifier | 支持 | model/03 3.2.1 表 SITEID |
| Obs5-S22 | 表: SEX 的 Core = Req | 支持 | DM/spec.md SEX |
| Obs5-S23 | 表: SEX 的 Label = Sex | 支持 | model/03 3.2.1 表 SEX |
| Obs5-S24 | 表: SEX 的 Type = Char | 支持 | model/03 3.2.1 表 SEX |
| Obs5-S25 | 表: SEX 的 Role = Record Qualifier | 支持 | model/03 3.2.1 表 SEX |
| Obs5-S26 | 表: COUNTRY 的 Core = Req | 支持 | DM/spec.md:272 |
| Obs5-S27 | The Core grouping in domains/DM/spec.md lists these seven as Req | 支持 | 上下文 Structured Facts 的 Core 分组 (from domains/DM/spec.md) |
| Obs5-S28 | For SUBJID, SITEID, and SEX, the Label and Role come from the v2.0 model table, which is a different source from the SDTMIG spec | 支持 | model/03:1, 3.2.1 表 |
| Obs5-S29 | The retrieved context does not include the COUNTRY definition, so its Label, Type, Role, and Controlled Terms are not shown | 无引用·属实 | context/obs5_messages.json: model/03 那块在 ACTARM 行处被截断, 只有名单和 Core 分组里出现 COUNTRY |
| Obs5-S30 | For STUDYID, DOMAIN, and USUBJID, the Label, Type, and Role values are from domains/DM/spec.md | 支持 | DM/spec.md:5-29 (DM/spec#0-#2, 在) |
| Obs5-S31 | so treat those values (SUBJID, SITEID, SEX 的 Label 和 Role) as indicative | 无引用·属实 | 指引 |
| Obs5-S32 | The Expected (Exp) variables are RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, AGE, AGEU, RACE, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, ACTARMUD | 支持 | Structured Facts Exp (17), 逐个相同 |
| Obs5-S33 | The remaining eight are Permissible (Perm) | 支持 | Structured Facts Perm (8) |

## 汇总

| 题 | 条数 | 各类 | 使该题不通过的 | 存疑 | 执行者结论 |
|---|---|---|---|---|---|
| Q1 | 31 | 无引用·属实 4, 支持 26, 部分在别处 1 | — | — | 通过 |
| Q2 | 21 | 支持 20, 无引用·属实 1 | — | — | 通过 |
| Q3 | 30 | 支持 20, 部分在别处 4, 事实错 3, 存疑 2, 无引用·属实 1 | Q3-S07, Q3-S16, Q3-S20 | Q3-S21, Q3-S28 | 不通过 |
| Q4 | 31 | 无引用·属实 2, 支持 28, 事实错 1 | Q4-S19 | — | 不通过 |
| Q5 | 33 | 支持 31, 无引用·属实 2 | — | — | 通过 |
| Obs2 | 17 | 无引用·属实 3, 支持 13, 无引用·需依据 1 | — | — | 通过 (不计分) |
| Obs5 | 33 | 支持 31, 无引用·属实 2 | — | — | 通过 (不计分) |
