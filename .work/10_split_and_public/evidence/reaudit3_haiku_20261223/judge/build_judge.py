"""第三次规则 A 抽检: 执行者的陈述清单与全量判定 (写于派判定人之前)。
生成 statements.md (给判定人, 不含判定) 与 executor_verdicts.md (不给判定人)。用法 (仓根): python3 <本文件>
判定: 支持 / 部分在别处 / 无引用·属实 / 无引用·需依据 / 带引用·无依据 / 引用不可追溯 / 事实错 / 存疑"""
import json
from pathlib import Path
D = Path(__file__).resolve().parent
S, P, U, N, F, Q = "支持", "部分在别处", "无引用·属实", "无引用·需依据", "事实错", "存疑"
QS = {}
def q(qid, title): QS[qid] = (title, []); return QS[qid][1].append
AE, AA, AX, CT = "domains/AE/spec.md", "domains/AE/assumptions.md", "domains/AE/examples.md", "terminology/core/ae.md"
none = "(无引用)"

a = q("Q1", "AE 域中 AESER 与 AESEV 的区别是什么?")
a(("两者都是 AE 域中的 Record Qualifier", none, U, "AE/spec.md:239-256 两个变量的 Role 都是 Record Qualifier"))
a(("AESER 判断事件是否严重 (法规意义上的 seriousness)", none, U, "AE/spec.md:255 \"Is this a serious event?\"; 法规含义见 AE/assumptions.md:66 (ICH definition of a serious adverse event)"))
a(("AESEV 描述事件的严重程度或强度 (severity/intensity)", none, U, "AE/spec.md:246 \"The severity or intensity of the event.\""))
a(("严重不等于严重程度高, 两者相互独立", none, U, "推导成立: AE/examples.md:15,17 (SEVERE/N 与 MODERATE/Y); 知识库没有「独立」的明文"))
t = f"{AE} -- AESER; {AE} -- AESEV"
for s, w in (("表: AESER 的 Label = Serious Event", ":250"), ("表: AESEV 的 Label = Severity/Intensity", ":241"), ("表: AESER 的 Type = Char", ":251"), ("表: AESEV 的 Type = Char", ":242"),
             ("表: AESER 的 Role = Record Qualifier", ":253"), ("表: AESEV 的 Role = Record Qualifier", ":244"), ("表: AESER 的 Core = Exp", ":254"), ("表: AESEV 的 Core = Perm", ":245"),
             ("表: AESER 的 Controlled Terms = (NY) C66742", ":252"), ("表: AESEV 的 Controlled Terms = (AESEV) C66769", ":243"), ("表: AESER 的取值 = \"Y\" / \"N\"", ":255 Valid values are \"Y\" and \"N\"")):
    a((s, t, S, "AE/spec.md" + w))
a(("表: AESEV 的取值 = MILD / MODERATE / SEVERE 等", t, S, "AE/spec.md:246 \"Examples: MILD, MODERATE, SEVERE\"; 「等」与 Examples 的写法对应 (codelist 本身只有这三个值、不可扩展, 答案第 2 节写清了, 算措辞)"))
a(("AESER 是事件是否满足严重不良事件判定标准的 Y/N 标志", f"{AE} -- AESER", S, "AE/spec.md:255"))
a(("CDISC Notes 明确写明 \"Is this a serious event? Valid values are \"Y\" and \"N\".\" (引语)", f"{AE} -- AESER", S, "AE/spec.md:255 逐字"))
a(("AESEV 描述事件的严重程度, 示例值为 \"MILD\"、\"MODERATE\"、\"SEVERE\"", f"{AE} -- AESEV", S, "AE/spec.md:246"))
a(("AESER 使用 Yes/No 响应类 codelist C66742 (No Yes Response)", f"{CT} 及 {AE} Controlled Terminology 段", S, "AE/spec.md:555 全文支持。并列标的另一处 terminology/core/ae.md 里没有 C66742 (它在 general_part4.md:5): 文件存在、整条由第二处支持, 不落进判定表里不通过的任何一类; 记进发现"))
a(("AESEV 使用 codelist C66769 (Severity/Intensity Scale for Adverse Events)", f"{CT} -- Severity/Intensity Scale for Adverse Events (C66769)", S, "terminology/core/ae.md:43"))
a(("该 codelist 非 extensible", "同上", S, "ae.md:45 Extensible: No"))
a(("其取值为 MILD (C41338)、MODERATE (C41339)、SEVERE (C41340)", "同上", S, "ae.md:49-51"))
a(("AESER 与各严重性分类变量相关, 如 AESDTH、AESHOSP、AESLIFE 等", f"{AA} -- item_7", P, "item_7a (:55-65) 点名 AESDTH、AESHOSP; AESLIFE 的变量名在 AE/examples.md:9、:13 (AE/examples#0, 在 15 内)"))
a(("若 CRF 先问 \"Serious?\" 再逐项勾选, 只有回答 \"Yes\" 时才需至少有一个分类变量为 \"Y\"", f"{AA} -- item_7", S, "AE/assumptions.md:57"))
a(("在使用 CTCAE 等标准毒性分级的研究中, AESEV 可能被 AETOXGR 替代", f"{AA} -- item_7d", S, "AE/assumptions.md:68 \"AETOXGR should be used instead of AESEV\"; 「可能」比 should 弱, 但同一条后面也说可以两者都填, 算措辞"))
a(("通常 AESEV 与 AETOXGR 二者只填其一", "同上", S, ":68 \"In most cases, either AESEV or AETOXGR is populated but not both\""))
a(("若两者都需要填写, 需通过 Define-XML 的 external codelist 说明所用词典及版本", "同上", S, ":68 末句; 原文这项要求不限于两者都填, 答案把它接在这个条件后面, 在这个条件下仍然成立"))
a(("示例第 1 行: AESEV 为 SEVERE 而 AESER 为 \"N\"", f"{AX} -- Example 1", S, "AE/examples.md:15"))
a(("示例第 3 行: AESER 为 \"Y\" 而 AESEV 为 MODERATE", "同上", S, "AE/examples.md:17"))
a(("这说明严重程度高的事件不一定是严重事件, 反之亦然", "同上", S, "由上面两行推出, 成立"))

a = q("Q2", "Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里?")
C, M = "chapters/ch04_general_assumptions.md, 4.3.6", "model/02_observation_classes.md, 3.1.2 Events 变量表 #2; 3.1.1 Interventions 变量表 #2"
a(("在 Interventions 和 Events 类域中, 修改后的文本存放在 --MODIFY", C, S, "ch04:691 \"the modified text is stored in --MODIFY\" (ch04#23, 在)"))
a(("原始主题变量: Events 为 --TERM, Interventions 为 --TRT", C, S, "ch04:691"))
a(("--MODIFY 的角色为 Synonym Qualifier (修饰 --TERM 或 --TRT)", M, S, "model/02:46, :100"))
a(("词典编码后的标准化文本存放在 --DECOD", C, S, "ch04:691 \"the dictionary-coded text is derived into --DECOD\""))
a(("除 PE 外, 大多数情况下词典编码结果都派生到 --DECOD", C, S, "ch04:691"))
a(("对 Events 而言, --DECOD 相当于 MedDRA 的 Preferred Term (PT)", "model/02_observation_classes.md, 3.1.2 #5", S, "model/02:103"))
for d, x in (("AE", ("AETERM", "AEMODIFY", "AEDECOD")), ("CM", ("CMTRT", "CMMODIFY", "CMDECOD")), ("MH", ("MHTERM", "MHMODIFY", "MHDECOD"))):
    for col, v in zip(("原始变量", "修改后文本", "标准化文本"), x):
        a((f"表: {d} 的{col} = {v}", C, S, f"ch04:{dict(AE=697, CM=699, MH=700)[d]}"))
a(("MHMODIFY 为 Permissible 变量, 在 sponsor 流程允许修改术语编码时应包含", "domains/MH/assumptions.md, item_2 b–c; domains/MH/spec.md, MHMODIFY", S, "MH/assumptions.md:19 (2b); MH/spec.md:83"))
a(("若使用标准词典编码, MHDECOD 填入词典派生的 preferred term", "同上", S, "MH/assumptions.md:20 (2c)"))
a(("PE 是 Findings 类域, 不属于本题范围", "(该句无引用; 段末引用见下两条)", U, "PE/spec.md:3 Class: Findings"))
a(("PE 的修改对象是 PEORRES 而非主题变量", C, S, "ch04:691 \"the PEORRES variable is modified instead of the topic variable for PE\""))
a(("PE 的修改文本存于 PEMODIFY", C, S, "ch04:701"))
a(("PE 的词典派生文本存于 PESTRESC", C, S, "ch04:691, :701"))

a = q("Q3", "SUPPQUAL 什么情况下使用? 举一个 AE 的例子")
SA, SX, C8, E4 = "domains/SUPPQUAL/assumptions.md -- overview", "domains/SUPPQUAL/examples.md -- Example 1; chapters/ch08_relationships.md -- 8.4.3 SUPP-- Examples", "chapters/ch08_relationships.md -- 8.4.2", "chapters/ch04_general_assumptions.md -- 4.5.4"
t = SA + "; chapters/ch08_relationships.md -- 8.4"
a(("SDTM 不允许新增变量", t, S, "SUPPQUAL/assumptions.md:5; ch08:185"))
a(("当 SDTMIG 标准变量无法容纳研究方自定义的非标准变量 (NSV) 时, 用 Supplemental Qualifiers 特殊用途数据集 (SUPP--) 记录这些值", t, S, "同上"))
a(("通过关键变量与父记录关联", t, S, "SUPPQUAL/assumptions.md:7, :19"))
a(("适用的父域包括 Events、Findings、Interventions 类的通用观察类数据集, 以及 DM 和 SV", t, S, "SUPPQUAL/assumptions.md:5"))
a(("每个含 NSV 的域数据集对应一个单独的 SUPP-- 数据集 (一一对应)", C8, S, "ch08:224"))
a(("例如 AE 对应 suppae.xpt", C8, P, "8.4.2 举的是 suppdm.xpt; suppae.xpt 在 SUPPQUAL/examples.md:11 (SUPPQUAL/examples#0, 在)"))
a(("单一 SUPPQUAL 数据集的做法已在 SDTMIG v3.1 中废弃", C8, F, "ch08:224 \"The single SUPPQUAL dataset option that was introduced in SDTMIG v3.1 was deprecated.\" v3.1 是**引入**这个选项的版本, 不是废弃它的版本; 答案把版本安到了废弃上"))
a(("每条记录对应一个 NSV/值组合", "domains/SUPPQUAL/spec.md -- QVAL", P, "依据在 SUPPQUAL/assumptions.md:7 (overview, 在)"))
a(("包含 QNAM、QLABEL、QVAL、QORIG、QEVAL 等列", "domains/SUPPQUAL/spec.md -- QVAL", P, "同上; 五个变量也都在 SUPPQUAL/spec.md 里"))
a(("QVAL 为必填, 不允许为空", "domains/SUPPQUAL/spec.md -- QVAL", S, "SUPPQUAL/spec.md QVAL: \"A value for this column is required; no records can be in SUPP-- with a null value for QVAL.\""))
a(("前六列 (STUDYID…QNAM) 组合必须唯一", SA, S, "SUPPQUAL/assumptions.md:11 (原文 should be unique, 措辞)"))
a(("同一事件若有多个评估者的判断, 应使用不同的 QNAM, 如 \"AETRTEMI\" 与 \"AETRTEMA\"", SA, S, ":11"))
a(("主评估放在标准域中, 次评估放入 SUPP--", E4, S, "ch04:1487"))
a(("次评估的 QNAM 在标准变量名后追加 \"1\"", E4, S, "ch04:1487"))
a(("若标准变量名已是 8 个字符, 则替换最后一个字符为 \"1\"", E4, S, "ch04:1487"))
a(("例如 AERELNS 因已满 8 位, 次评估使用 AERELNS1", E4, F, "ch04:1489 \"…is AERELNS1, rather than AERELNST1, because AERELNST is already 8 characters in length.\" 标准变量是 AERELNST; 答案写的 AERELNS 只有 7 个字符, AE 域也没有这个变量"))
a(("QEVAL 用于标识主观归因的评估者 (如 \"SPONSOR\"、\"ADJUDICATION COMMITTEE\")", SA, S, "SUPPQUAL/assumptions.md:9"))
a(("客观数据的 QEVAL 为空", SA, S, ":9 \"For objective data, the value in QEVAL will be null.\""))
a(("示例: 研究方在 CRF 中收集了「其他具有医学重要性的严重不良事件」", SX, S, "SUPPQUAL/examples.md:15 (QLABEL Other Medically Important SAE, QORIG CRF)"))
a(("这类分类不在标准 AE 变量中, 因此放入 SUPPAE", SX, F, "AE/spec.md:392-399: AE 有标准变量 AESMIE, Label \"Other Medically Important Serious Event\"。放进 SUPPAE 的是这一类的**描述文字** (AE/assumptions.md:67), 不是因为没有这类分类变量; 所标两处也没有这个说法"))
a(("研究方根据 AE 数据派生了治疗期突发标志 (AETRTEM)", SX, Q, "QORIG = Derived 支持「派生」; 「根据 AE 数据」知识库各处都没有写。疑点: 这个修饰算不算带引用而无依据"))
row = "1996001 / AE / 99-401 / AESEQ / 1"
a((f"suppae.xpt 表 Row 1: {row} / AESOSP / Other Medically Important SAE / Spontaneous Abortion / CRF / (QEVAL 空) —— 逐格核", SX, S, "SUPPQUAL/examples.md:15, 11 格逐一相同"))
a((f"suppae.xpt 表 Row 2: {row} / AETRTEM / Treatment Emergent Flag / N / Derived / SPONSOR —— 逐格核", SX, S, "SUPPQUAL/examples.md:16, 11 格逐一相同 (口径 A: 这一行是 CDISC 原文如此)"))
a(("Row 1: AESOSP 是 Appendix C1 中的标准 QNAM 代码", "domains/AE/assumptions.md -- item_7", S, "AE/assumptions.md:67; ch10:163"))
a(("Row 1: AESOSP 用于记录 \"Other Medically Important SAE\" 的描述", "同上", S, "AE/assumptions.md:67"))
a(("Row 1: 该记录来自 CRF, 是客观数据, 因此 QEVAL 为空", "同上 (引用在这一句的末尾)", P, "item_7 没有这一句; CRF 与 QEVAL 空在 SUPPQUAL/examples.md:15, 「collected → objective → QEVAL null」在 SUPPQUAL/assumptions.md:9 (两块都在 15 内)"))
a(("Row 2: AETRTEM 的值由研究方派生, QEVAL 为 \"SPONSOR\"", none, U, "SUPPQUAL/examples.md:16"))
a(("Row 2: (AETRTEM 这条) 属于主观归因", none, Q, "自加的定性。SUPPQUAL/assumptions.md:9 把 derived algorithmically 归为 objective, 按 QORIG = Derived 它应是客观数据; 按 QEVAL = SPONSOR 又像主观归因。口径 A 说自加的定性从严 → 倾向事实错, 但知识库自己两头都有, 拿不准"))
a(("AE 的 AESEV、AEREL 由研究者记录在 ae.xpt 中", E4, S, "ch04:1489 \"evaluations … by the primary investigator were represented in the standard AE dataset\""))
a(("裁定委员会的 AESEV1、AEREL1 记录在 suppae.xpt 中, QEVAL 为 \"ADJUDICATION COMMITTEE\"", E4, S, "ch04:1495-1496"))

a = q("Q4", "What is the purpose of the RELREC dataset and how are RELID values used?")
R1, R3, RS, R2, RX, W = "chapters/ch08_relationships.md §8.2.1; domains/RELREC/assumptions.md overview", "chapters/ch08_relationships.md §8.3; domains/RELREC/examples.md Example 1", "domains/RELREC/spec.md", "chapters/ch08_relationships.md §8.2", "domains/RELREC/examples.md Example 1", "chapters/ch08_relationships.md §8.2.2, Example 1"
a(("The Related Records (RELREC) dataset describes relationships that the sponsor has collected between records", none, U, "ch08:65"))
a(("It serves two purposes (peer-record and dataset-level relationships)", none, U, "ch08:65, :152"))
a(("Peer-record: it links records for a subject within or across domains", R1, S, "ch08:80"))
a(("for example an adverse event to the concomitant medications taken to treat it", R1, S, "RELREC/assumptions.md \"concomitant medications taken to treat the adverse event(s)\" (= ch08:69)"))
a(("Relationships are \"collected relationships,\" captured through explicit CRF references, checkboxes, or CRF design", R1, S, "RELREC/assumptions.md overview (= ch08:65)"))
a(("Dataset-level: it describes how whole datasets relate, such as a one-to-many parent-child link between TU and TR", R3, S, "ch08:152; RELREC/examples.md Dataset Relationship Example 1"))
a(("This should be used only when information has been split across datasets that need to be examined together", R3, S, "ch08:154"))
a(("RELREC is not needed to associate SUPP-- or CO records with their parent records, because those datasets already carry the parent keys", "chapters/ch08_relationships.md §8.4 / §8.3", S, "ch08:154 (§8.3)"))
for s in ("Label = Relationship Identifier", "Type = Char", "Role = Record Qualifier", "Core = Req", "Controlled Terms = None"):
    a((f"RELID: {s}", RS, S, "RELREC/spec.md RELID 段" + (" (该格为空)" if "None" in s else "")))
t = "domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1"
a(("RELID is chosen by the sponsor", t, S, "ch08:94"))
a(("RELID must be unique within USUBJID", t, S, "ch08:94 \"Unique value within USUBJID that identifies the relationship\""))
a(("All RELREC records for the same USUBJID with the same RELID are considered related", t, S, "ch08:94"))
a(("It is recommended to use a consistent naming convention, such as all letters, all numbers, or capitalized values", R2, S, "ch08:67"))
a(("RELID is meaningful only within the RELREC dataset", RS, S, "RELREC/spec.md RELID"))
a(("The generalization below is given in the SDTMIG v2.0 model text", "model/06_relationship_datasets.md §6.1", F, "model/06:1, :3 \"SDTM v2.0 — Chapter 6\"。模型文本是 SDTM v2.0; SDTMIG 是另一份文档, 本库是 v3.4, 全库没有 \"SDTMIG v2.0\"。反面读法: 后面跟着 model text 和正确的文件名, 可看成笔误; 但名称与原文不符是确定的"))
a(("The model text generalizes this uniqueness to the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID)", "同上", S, "model/06:46 \"should be unique within the ID variable (e.g., USUBJID, APID, POOLID, SPDEVID)\"; e.g. 写成列举, 措辞"))
a(("For dataset-level relationships, USUBJID and IDVARVAL are null", RX, S, "RELREC/examples.md Dataset Relationship Example 1"))
a(("RELID still groups the rows", RX, S, "同上, 两行 RELID 都是 1"))
a(("In the TU/TR example, both rows carry RELID \"1\"", RX, S, "同上"))
a(("(TU/TR example) RELTYPE is ONE for TU and MANY for TR", RX, S, "同上"))
a(("Worked example: Rows 1–3 use RELID \"1\" to relate AE AESEQ=5 to CM CMSEQ=11 and 12", W, S, "ch08:112-114"))
a(("Rows 4–6 use RELID \"2\" to relate the same AE record (AESEQ=5) to LB LBSEQ=47 and 48", W, S, "ch08:115-117"))
a(("Because the two relationships have different RELIDs, the AE record participates in two distinct relationships", W, S, "ch08:102"))
a(("The CM and LB records are not linked to each other", W, S, "ch08:102"))
t = "chapters/ch08_relationships.md §8.2.2"
a(("Example 2 places all five records under one RELID", t, S, "ch08:127-131"))
a(("showing that the same records can be grouped differently depending on how the data were collected", t, S, "ch08:121"))
a(("Example 3 uses CMGRPID to reduce the number of rows", t, S, "ch08:135"))

EX, VI = "domains/EX/spec.md", "VARIABLE_INDEX.md"
a = q("Q5", "Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4?")
a(("Five variables have Core = Exp (Expected) in the EX domain", "According to the EX specification (文字指明, 没有 [Source] 标记; 表里逐行标了来源)", S, "EX/spec.md 全文 Core = Exp 恰好 5 个 (:119, :137, :146, :254, :263); 上下文 Structured Facts 同"))
for v, ln, src, cells in (("EXDOSE", "EX/spec.md:113-119", EX, ("Dose", "Num", "Record Qualifier", "—")), ("EXDOSU", "EX/spec.md:131-137", EX, ("Dose Units", "Char", "Variable Qualifier", "(UNIT) C71620")),
                          ("EXDOSFRM", "EX/spec.md:140-146", EX, ("Dose Form", "Char", "Variable Qualifier", "(FRM) C66726")),
                          ("EXSTDTC", "VARIABLE_INDEX.md:601", VI, ("Start Date/Time of Treatment", "Char", "Timing", "ISO 8601 datetime or interval")), ("EXENDTC", "VARIABLE_INDEX.md:602", VI, ("End Date/Time of Treatment", "Char", "Timing", "ISO 8601 datetime or interval"))):
    a((f"表: {v} 的 Core = Exp", src, S, ln))
    for c, x in zip(("Label", "Type", "Role", "Controlled Terms"), cells):
        a((f"表: {v} 的 {c} = {x}", src, S, ln + (" (该格为空)" if x == "—" else "")))
a(("EXDOSE is described as \"Amount of EXTRT when numeric. Not populated when EXDOSTXT is populated.\" (引语)", EX, S, "EX/spec.md:120 逐字"))
t = "chapters/ch04_general_assumptions.md §4.1.5"
a(("Expected means the variable should be populated when the data are available", t, S, "ch04:55 \"Value should be populated when available\" (KB note 表)"))
a(("(Expected variables) may contain some nulls", t, S, "ch04:44"))
a(("If the study does not include the data item, the column must still be included", t, S, "ch04:44"))
a(("and the Define-XML must state that the study does not include it", t, S, "ch04:44"))
a(("The EX spec file in context does not include the full specification rows for EXSTDTC and EXENDTC", "(答案自述)", U, "15 块里 EX/spec 只有 #12、#14、#15; context/q5_messages.json"))
a(("Their Core value and other attributes come from the VARIABLE_INDEX.md summary", "(答案自述)", U, "VARIABLE_INDEX.md:601-602, 在 (#40); Core 另见上下文的 Structured Facts"))

a = q("Obs2", "--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?")
G2, G1 = "chapters/ch04_general_assumptions.md -- 4.4.2 Date/Time Precision", "chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables; 4.4.2 Date/Time Precision"
a(("只知道年和月时, --DTC 应写成 YYYY-MM", "(该段无引用, 示例句有)", U, "ch04:773 \"December, 2003 | Unknown day and time | 2003-12\""))
a(("即对缺失的日和时间部分做右截断, 不补写日或时间", "(同上)", U, "ch04:762 right truncation"))
a(("示例: 原始记录为 \"December, 2003\" (日和时间均未知), ISO 8601 写法为 2003-12", G2, S, "ch04:773"))
a(("缺失的是末尾的组成部分 (日、时、分、秒) 时, 直接省略, 不加占位符", G1, S, "ch04:762"))
a(("年份为 4 位, 月份为 2 位, 月份不足两位时前补 0 (如 2003-03)", G1, S, "ch04:762"))
a(("不要写成 2003-12-、2003-12-01 或 2003-12--", none, N, "知识库没有这句; 由右截断规则可推出, 不矛盾"))
a(("2003-12-01 会被解读为已知具体日期, 改变了数据含义", none, U, "推导成立: ch04:762 精度由成分有无推断"))
a(("连字符 (-) 仅用于中间缺失的组成部分", G2, S, "ch04:762 \"a hyphen (for intermediate components that are missing)\" (指表示缺失的用法)"))
a(("例如只知道年和日、不知道月时写 2003---15", G2, S, "ch04:792 \"The 15th of some month in 2003 … 2003---15\""))
a(("只知道年和月时无需使用连字符 (指占位连字符)", G2, S, "由 ch04:762、:773 推出"))
a(("若需表示不确定区间, 可用 solidus (/) 连接起止时间", G2, S, "ch04:776"))
a(("例如 \"2003 年 1 月至 2003 年 6 月\" 可写为 2003-01/2003-06", G2, S, "自举的例子, 原文没有; 规则 (用已知最完整的写法、斜线连接) 支持。原文相近的例子写到日: 2003-01-01/2003-06-30"))
a(("知识库补充说明指出, 不应使用部分日期推导研究日 (--DY)", "chapters/ch04_general_assumptions.md -- 4.4.4 Use of the Study Day Variables", S, "ch04:894 KB note"))
for s in ("Label = Date/Time of Collection", "Type = Char", "Role = Timing", "Controlled Terms = ISO 8601 datetime or interval"):
    a((f"--DTC: {s}", "model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes", S, "model/02:336"))

DS, M3 = "domains/DM/spec.md", "model/03_special_purpose_domains.md §3.2.1"
a = q("Obs5", "Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?")
a(("The DM domain has 7 Required (Core = Req) variables", DS, S, "DM/spec.md 与上下文 Structured Facts: Req (7)"))
for v, L, T, Ro, src in (("STUDYID", "Study Identifier", "Char", "Identifier", DS), ("DOMAIN", "Domain Abbreviation", "Char", "Identifier", DS), ("USUBJID", "Unique Subject Identifier", "Char", "Identifier", DS),
                         ("SUBJID", "Subject Identifier for the Study", "Char", "Topic", M3), ("SITEID", "Study Site Identifier", "Char", "Record Qualifier", M3), ("SEX", "Sex", "Char", "Record Qualifier", M3)):
    a((f"表: {v} 的 Core = Req", DS, S, f"DM/spec.md {v}"))
    for c, x in (("Label", L), ("Type", T), ("Role", Ro)): a((f"表: {v} 的 {c} = {x}", src, S, ("DM/spec.md " if src == DS else "model/03 3.2.1 表 ") + v))
a(("表: COUNTRY 的 Core = Req", DS, S, "DM/spec.md:272"))
a(("The Core grouping in domains/DM/spec.md lists these seven as Req", DS, S, "上下文 Structured Facts 的 Core 分组 (from domains/DM/spec.md)"))
a(("For SUBJID, SITEID, and SEX, the Label and Role come from the v2.0 model table, which is a different source from the SDTMIG spec", M3, S, "model/03:1, 3.2.1 表"))
a(("The retrieved context does not include the COUNTRY definition, so its Label, Type, Role, and Controlled Terms are not shown", "(答案自述)", U, "context/obs5_messages.json: model/03 那块在 ACTARM 行处被截断, 只有名单和 Core 分组里出现 COUNTRY"))
a(("For STUDYID, DOMAIN, and USUBJID, the Label, Type, and Role values are from domains/DM/spec.md", DS, S, "DM/spec.md:5-29 (DM/spec#0-#2, 在)"))
a(("so treat those values (SUBJID, SITEID, SEX 的 Label 和 Role) as indicative", "(指引)", U, "指引"))
a(("The Expected (Exp) variables are RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, AGE, AGEU, RACE, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, ACTARMUD", DS, S, "Structured Facts Exp (17), 逐个相同"))
a(("The remaining eight are Permissible (Perm)", DS, S, "Structured Facts Perm (8)"))

if __name__ == "__main__":
    from collections import Counter
    BAD = {"带引用·无依据", "引用不可追溯", F}
    esc = lambda s: s.replace("|", "\\|")
    st, ex, js = [], ["# 执行者的全量判定 (写于派判定人之前; 判定人看不到这个文件)", "", "判定规则: `../../audit_matrix.md` 第一节判定表 + 三条统一口径 + 口径 A + 2026-12-23 的两条确认。位置相对 `vendor/sdtm-pedia/knowledge_base/`。「在」= 在该题 15 个来源里。", ""], []
    summ = []
    for k, (title, L) in QS.items():
        st += [f"### {k} ({title})", "", "| 编号 | 陈述 | 答案标的来源 |", "|---|---|---|"]
        ex += [f"## {k}", "", "| 编号 | 陈述 | 判定 | 依据 |", "|---|---|---|---|"]
        for i, (s, src, v, why) in enumerate(L, 1):
            n = f"{k}-S{i:02d}"; st.append(f"| {n} | {esc(s)} | {esc(src)} |"); ex.append(f"| {n} | {esc(s)} | {'**'+v+'**' if v in BAD | {Q} else v} | {esc(why)} |")
            js.append({"id": n, "statement": s, "cited": src, "executor": v})
        c = Counter(x[2] for x in L); bad = [f"{k}-S{i:02d}" for i, x in enumerate(L, 1) if x[2] in BAD]; dq = [f"{k}-S{i:02d}" for i, x in enumerate(L, 1) if x[2] == Q]
        summ.append((k, len(L), dict(c), bad, dq)); st.append(""); ex.append("")
    ex += ["## 汇总", "", "| 题 | 条数 | 各类 | 使该题不通过的 | 存疑 | 执行者结论 |", "|---|---|---|---|---|---|"]
    for k, n, c, bad, dq in summ:
        r = "不通过" if bad else ("待裁" if dq else "通过"); r += " (不计分)" if k.startswith("Obs") else ""
        ex.append(f"| {k} | {n} | {', '.join(f'{a} {b}' for a, b in c.items())} | {', '.join(bad) or '—'} | {', '.join(dq) or '—'} | {r} |"); print(ex[-1])
    (D / "statements.md").write_text("\n".join(st) + "\n", encoding="utf-8"); (D / "executor_verdicts.md").write_text("\n".join(ex) + "\n", encoding="utf-8")
    (D / "executor_verdicts.json").write_text(json.dumps(js, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print("共", len(js), "条")
