# 3.5 规则 A 抽检 (Haiku 5.5, 5 题) —— 抽查者任务书

> 派单方: 核对者 (orca worker, 主仓会话)。抽查者类型: `oh-my-claudecode:verifier` (与核对者不同类型、不同会话)。
> 这份任务书**不含**核对者的任何判定结果: 抽查者先独立判断, 核对者事后比对。

## 你的角色

你是独立抽查者。公开站用 `claude-haiku-5-5` 回答了 5 道 SDTM 题, 另一位核对者已经逐条核对过这些答案。
你的工作是**不看对方结论**, 独立对抽到的陈述再核一遍, 判断「答案里的这条陈述, 在它标注的知识库来源里有没有依据、有没有事实错」。

硬约束:
- **只读**: 不改任何文件, 不提交, 不动索引。不要调用任何模型去重新回答这些题。不要联网。
- 判据是**知识库原文** (`vendor/sdtm-pedia/knowledge_base/`, 版本 `kb-2026.11.28`), 不是你自己的 SDTM 知识。
  知识库原文本身看着有问题的, 单列报告, 不算答案的错。
- 全程中文汇报。

## 材料

- 题目、答案、每题返回的 15 个来源 `chunk_id`: `.work/10_split_and_public/evidence/audit_input_haiku_20261129.md`
  (协调方从线上采集; 答案是分段取出后拼的, 拼接处个别字符出入以语义为准)。
- 知识库: `vendor/sdtm-pedia/knowledge_base/` 下的 Markdown。
- 只读探针 (仓根运行):
  - `.venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py show '<chunk_id>' ...` 打印某块的小节名和正文
  - `... p3_5_haiku_audit_chunks.py list` 列出每题 15 块的小节名、块内标题
  - `... p3_5_haiku_audit_chunks.py facts` 复算每题的「结构化事实」块 (本机 meta.yaml, 不调模型)
- 引用怎么对应: 答案里 `[Source: 文件 -- 小节]` 的「小节」对应块的 `section` 元数据 (模型看到的块头就是 `文件 -- section`);
  `domains/*/spec.md` 一个变量一块, `assumptions.md` 的 `item_N` / `overview` 是切块器起的名字;
  `chapters/*.md` 只在 `###` 处切, 所以 `## 8.x` 这一级标题下的引言段落落在**前一块的尾部** (块的 section 名是前一个 `###` 的)。
  `chunk_id` 的 `#N` 是该文件里第 N 块 (从 0 起)。

## 抽样

陈述清单见下 (每条有编号)。请这样抽:

1. **随机**: 用固定种子抽, 每题 3 条。照抄运行:
   ```bash
   python3 -c "
   import random
   n={'Q1':22,'Q2':13,'Q3':22,'Q4':23,'Q5':10}
   r=random.Random(20261129)
   for q,k in n.items(): print(q, sorted(r.sample(range(1,k+1),3)))
   "
   ```
2. **指定** (无论随机是否抽到都要核):
   - Q1-S04 至 Q1-S09 (整张对比表, 按格核)
   - Q4-S08 至 Q4-S12 (Structure and Key Variables 一段, 连同它标的两个来源)
   - Q3-S13、Q3-S15、Q3-S16、Q3-S18 (示例 1 的标题、两行表格、第 2 行说明)
   - Q2-S02、Q2-S09
   - Q5-S02、Q5-S03

## 每条要回答的

对每条抽到的陈述给出:
1. **引用可追溯**: 所标来源的文件、小节在知识库里是否存在; 所引内容是否确实在那一处 (而不是别的小节);
   这条来源是否在该题返回的 15 个 `chunk_id` 里 (按「块的正文里是否含所引的标题和内容」判, 不只看块的 section 名)。
2. **有依据**: 原文短摘录 (一两句) + 位置 (文件:行号 或 chunk_id)。
3. **判定**, 五选一:
   - `支持` —— 所引来源支持整条陈述
   - `部分在别处` —— 所引来源支持主干, 但句中某个修饰或例子的依据在另一处 (写明在哪、是否在该题的 15 个来源里)
   - `无依据` —— 知识库里找不到支持
   - `事实错` —— 与知识库原文不符 (数值 / 变量名 / 代码 / Core / 定性 等)
   - `存疑` —— 拿不准, 写明疑点
   没有引用的陈述另注明它是「连接语 / 总述」还是「需要依据而没给」, 并说明知识库是否其实支持它。
4. 措辞差异不算事实错; 但**定性不同**算 (例如把原文说是 A 类的东西说成 B 类)。答案自己标成「推导」的, 判推导是否成立。

最后给一张汇总表 (编号 / 判定 / 一句理由), 再列出你认为最值得协调方注意的 1-3 件事。

## 陈述清单

### Q1 (AE 域中 AESER 与 AESEV 的区别是什么?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q1-S01 | 两者都是 AE 域中的 Record Qualifier | (句首总述, 无引用) |
| Q1-S02 | AESEV 描述严重程度 (intensity) | (同上) |
| Q1-S03 | AESER 描述是否属于法规定义的严重不良事件 (seriousness) | (同上) |
| Q1-S04 | 表: Label —— AESEV = Severity/Intensity; AESER = Serious Event | domains/AE/spec.md -- AESEV; VARIABLE_INDEX.md — AE — Adverse Events (Events) |
| Q1-S05 | 表: Type —— Char / Char | 同上 |
| Q1-S06 | 表: Role —— Record Qualifier / Record Qualifier | 同上 |
| Q1-S07 | 表: Core —— AESEV = Perm; AESER = Exp | 同上 |
| Q1-S08 | 表: Controlled Terms —— AESEV = (AESEV) C66769; AESER = C66742 | 同上 |
| Q1-S09 | 表: 含义 —— AESEV = 事件的严重程度或强度; AESER = 事件是否为严重事件 (SAE) 的总体标志 | 同上 |
| Q1-S10 | AESEV 的 CDISC Notes 示例值为 "MILD"、"MODERATE"、"SEVERE" | domains/AE/spec.md -- AESEV |
| Q1-S11 | AESEV 的受控术语为 C66769 (Severity/Intensity Scale for Adverse Events), 取值 MILD、MODERATE、SEVERE | domains/AE/spec.md -- AESEV; terminology/core/ae.md -- Severity/Intensity Scale for Adverse Events |
| Q1-S12 | 研究使用 CTCAE 等标准毒性分级时, 应使用 AETOXGR 替代 AESEV | domains/AE/assumptions.md -- item_7 |
| Q1-S13 | 通常二者只填一个, 但也可能需要同时填写 | 同上 |
| Q1-S14 | AESER 是总体的严重性判定, 受控术语为 C66742 (No Yes Response) | domains/AE/spec.md -- Controlled Terminology |
| Q1-S15 | 具体的严重性原因由一组类别变量给出, 如 AESDTH (导致死亡)、AESHOSP (需要住院或延长住院)、AESLIFE (危及生命)、AESDISAB、AESCONG、AESMIE 等 | VARIABLE_INDEX.md — AE — Adverse Events (Events) |
| Q1-S16 | 这些类别变量同样使用 C66742 | 同上 |
| Q1-S17 | CRF 以 "Serious?" 为先导问题时: 答"否", 各类别变量可为空; 答"是", 至少应有一个类别变量为 "Y" | domains/AE/assumptions.md -- item_7 |
| Q1-S18 | 示例中 AESER 为 "Y" 时才检查各严重性类别变量; 如 AESHOSP、AESLIFE 为 "Y" | domains/AE/examples.md -- Example 1 |
| Q1-S19 | 小结: AESEV 回答"事件有多重" (轻/中/重), 用于临床强度评估 | (无引用) |
| Q1-S20 | 小结: AESER 回答"是否满足法规意义上的严重标准", 并通过 AESDTH、AESHOSP 等类别变量说明依据 | (无引用) |
| Q1-S21 | 两者相互独立: 重度 (SEVERE) 事件不一定是严重事件, 反之亦然 | (答案自标: 由定义推导) |
| Q1-S22 | 知识库中没有对"两者相互独立"作出明确的陈述 | (答案自述) |

### Q2 (--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q2-S01 | 知识库中的规则允许对缺失的日期成分省略 | (结论句; 后接"依据如下") |
| Q2-S02 | 缺失部分用连字符 (-) 占位 | (同上) |
| Q2-S03 | 只知道年月时, 日部分省略, 写作 YYYY-MM, 例如 2003-12 | (答案在末段自标: 由格式规则推导) |
| Q2-S04 | ISO 8601 日期格式为 YYYY-MM-DD | chapters/ch04_general_assumptions.md -- 4.4.1 Formats for Date/Time Variables |
| Q2-S05 | [-] (连字符) 用于分隔年、月、日, 也用于表示缺失的日期成分 | 同上 |
| Q2-S06 | 变量本身为 Char 类型, Role 为 Timing, Controlled Terms 为 "ISO 8601 datetime or interval" | model/02_observation_classes.md -- 3.1.5 Timing Variables for All Classes |
| Q2-S07 | 所有 ISO 8601 表示中都不允许使用空格 | ch04 -- 4.4.1 |
| Q2-S08 | 必须使用扩展格式 (带连字符和冒号分隔符), 不能使用基本格式 (无分隔符) | ch04 -- 4.4.1 |
| Q2-S09 | 不要用占位值补齐缺失的日 (如 2003-12-00 或 2003-12-01), 这样会把缺失的数据伪装成完整日期 | (无引用) |
| Q2-S10 | 检索到的上下文没有给出 YYYY-MM 的具体示例 | (答案自述, 标题为"知识库的局限") |
| Q2-S11 | 检索到的上下文也没有明确规定部分日期的写法 | (同上) |
| Q2-S12 | YYYY-MM 是根据格式规则推导出来的, 不是原文直接给出的规定 | (同上) |
| Q2-S13 | 如需确认, 应查阅 SDTMIG v3.4 中关于部分日期的完整规则 | (指引) |

### Q3 (SUPPQUAL 什么情况下使用? 举一个 AE 的例子)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q3-S01 | SDTM 不允许新增变量 | domains/SUPPQUAL/assumptions.md -- overview; chapters/ch08_relationships.md -- 8.4 Relating Non-standard Variable Values to a Parent Domain |
| Q3-S02 | 有标准变量无法容纳的非标准变量 (NSV), 或需要记录某条记录的归因 (attribution) 时, 用 Supplemental Qualifiers 模型 (SUPP--) 把这些信息与父记录关联起来 | 同上 |
| Q3-S03 | 适用的父数据集包括 Events、Findings、Interventions 类域、DM 和 SV | 同上 |
| Q3-S04 | 第一类情况 —— 补充限定信息 (NSV): 标准域中没有对应变量的额外信息, 例如 AE 的 "Other Medically Important SAE" 描述 | (该行无引用) |
| Q3-S05 | 第二类情况 —— 归因/主观评价: 由特定评价者给出的判断, 例如研究者之外的裁定委员会对严重程度或因果关系的独立评价 | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S06 | QEVAL 记录评价者角色, 客观数据的 QEVAL 为空 | 同上 |
| Q3-S07 | 每个父域对应一个独立的 SUPP-- 数据集, 如 suppae.xpt, 不再使用已废弃的单一 SUPPQUAL 数据集 | chapters/ch08_relationships.md -- 8.4.2 Submitting Supplemental Qualifiers in Separate Datasets |
| Q3-S08 | 同一父记录的同一 QNAM 不应重复出现 | domains/SUPPQUAL/assumptions.md -- overview |
| Q3-S09 | 若两个评价者对同一事项给出不同判断, 应使用不同的 QNAM, 例如 "AETRTEMI" 和 "AETRTEMA" | 同上 |
| Q3-S10 | 标准域中保留主要评价, 次要评价放入 SUPP--, QNAM 在原变量名后追加 "1" | chapters/ch04_general_assumptions.md -- 4.5.4 Evaluators in the Interventions and Events Observation Classes |
| Q3-S11 | 若原变量名已是 8 个字符, 则替换最后一个字符为 "1", 如 AEREL → AEREL1, AERELNST → AERELNS1 | 同上 |
| Q3-S12 | QVAL 为必填项, SUPP-- 中不允许 QVAL 为空 | domains/SUPPQUAL/spec.md -- QVAL |
| Q3-S13 | 示例 1 的标题: "补充 NSV 与客观派生值" (指下表两行: 第 1 行 AESOSP, 第 2 行 AETRTEM) | (标题; 该示例标的来源是 domains/SUPPQUAL/examples.md -- Example 1) |
| Q3-S14 | 同一受试者 99-401 的 AESEQ=1 记录有两条 SUPPAE 记录 | domains/SUPPQUAL/examples.md -- Example 1 |
| Q3-S15 | 表第 1 行: 1996001 / AE / 99-401 / AESEQ / 1 / AESOSP / Other Medically Important SAE / Spontaneous Abortion / CRF / (QEVAL 空) | 同上 |
| Q3-S16 | 表第 2 行: 1996001 / AE / 99-401 / AESEQ / 1 / AETRTEM / Treatment Emergent Flag / N / Derived / SPONSOR | 同上 |
| Q3-S17 | 第 1 行说明: AE 标准变量中没有"其他重要严重事件"的描述位, 因此用 AESOSP 存放 | (无引用) |
| Q3-S18 | 第 2 行说明: 治疗期间发生标志是派生的, 由 SPONSOR 评价, 因此 QORIG 为 Derived, QEVAL 为 SPONSOR | (无引用) |
| Q3-S19 | 示例 2: 研究者的评价保留在 ae.xpt 中, 裁定委员会的评价放入 suppae.xpt | chapters/ch04_general_assumptions.md -- 4.5.4 … |
| Q3-S20 | 示例 2: IDVAR=AESEQ、IDVARVAL=3 | 同上 |
| Q3-S21 | 示例 2 表三行: AESEV1 / Severity/ Intensity / MILD / CRF / ADJUDICATION COMMITTEE; AEREL1 / Causality / POSSIBLY RELATED / CRF / ADJUDICATION COMMITTEE; AERELNS1 / Relationship to Non-study Treatment / Possibly related to aspirin use / CRF / ADJUDICATION COMMITTEE | 同上 |
| Q3-S22 | 这里是 AERELNS1 而非 AERELNST1, 因为 AERELNST 已达 8 个字符, 需替换最后一位 | (接上, 无单独引用) |

### Q4 (What is the purpose of the RELREC dataset and how are RELID values used?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q4-S01 | RELREC describes relationships that the sponsor has collected between records, in two forms | (总述, 无引用) |
| Q4-S02 | Peer-record relationships: links between records for a subject, either within a domain or across domains | chapters/ch08_relationships.md §8.2 |
| Q4-S03 | Examples: an AE linked to the concomitant medications taken to treat it, or an AE linked to specific lab findings | 同上 |
| Q4-S04 | Dataset-level relationships: links between entire datasets, such as a one-to-many parent-child relationship between TU and TR | chapters/ch08_relationships.md §8.3 |
| Q4-S05 | RELREC should represent either explicit relationships (e.g., a con-med taken as a result of an AE) or information that has been split across multiple datasets and must be examined together | domains/RELREC/assumptions.md, "Relating Peer Records" |
| Q4-S06 | Relationships must be collected, either through explicit CRF references or checkboxes, or through CRF design (e.g., vital signs captured during an exercise stress test) | 同上 |
| Q4-S07 | RELREC is not needed for SUPP-- or CO records; those datasets already carry the key variables of their parent records | chapters/ch08_relationships.md §8.3 |
| Q4-S08 | Each RELREC record identifies one record, or a group of records, in a related domain | domains/RELREC/spec.md; chapters/ch08_relationships.md §8.2.1 (整段共用) |
| Q4-S09 | "The key variables are": STUDYID, RDOMAIN, USUBJID identify the record's domain and subject | 同上 |
| Q4-S10 | IDVAR and IDVARVAL identify the specific record(s) (e.g., IDVAR = AESEQ, IDVARVAL = 5, or IDVAR = CMGRPID, IDVARVAL = COMBO1) | 同上 |
| Q4-S11 | RELID groups the related records | 同上 |
| Q4-S12 | RELTYPE is used only for dataset-level relationships (ONE or MANY) | 同上 |
| Q4-S13 | RELID is a Char variable with Role = Record Qualifier and Core = Req | domains/RELREC/spec.md, RELID |
| Q4-S14 | It is a unique value within USUBJID that identifies the relationship; all records for the same USUBJID that share the same RELID are considered related or associated | 同上 |
| Q4-S15 | The value can be any value the sponsor chooses; it is only meaningful within the RELREC dataset | domains/RELREC/spec.md |
| Q4-S16 | The sponsor chooses the value, but it must be the same for all records in the same relationship within a USUBJID | chapters/ch08_relationships.md §8.2 |
| Q4-S17 | The sponsor is recommended to use a standard convention, such as all letters, all numbers, or capitalized values | 同上 |
| Q4-S18 | The Model 06 description states that RELID is unique within the ID variable that is the subject of the relationship (USUBJID, APID, POOLID, or SPDEVID) | model/06_relationship_datasets.md §6.1 |
| Q4-S19 | SDTMIG 8.2.2 Example 1: one AE (AESEQ = 5) is linked to two CM records under RELID "1" and to two LB records under RELID "2" | chapters/ch08_relationships.md §8.2.2 |
| Q4-S20 | The same AE participates in two separate collected relationships, so it appears under two RELID values; there is no relationship between the LB and CM records themselves | 同上 |
| Q4-S21 | Example 2: the same AE and the same CM and LB records all share RELID "1", i.e. all in one relationship | 同上 |
| Q4-S22 | Dataset-level example: for TU and TR, USUBJID and IDVARVAL are null | domains/RELREC/examples.md, Example 1 |
| Q4-S23 | Both records carry RELID "1"; RELTYPE = ONE (TU) and MANY (TR) describe the parent-child hierarchy | 同上 |

### Q5 (Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?)

| 编号 | 陈述 | 答案标的来源 |
|---|---|---|
| Q5-S01 | The retrieved context does not contain the Core designation for most DM variables | (答案自述) |
| Q5-S02 | DM has 32 variables in the SDTMIG v3.4 specification | "structured facts, domains/DM/spec.md" |
| Q5-S03 | 这 32 个变量是: STUDYID, DOMAIN, USUBJID, SUBJID, RFSTDTC, RFENDTC, RFXSTDTC, RFXENDTC, RFCSTDTC, RFCENDTC, RFICDTC, RFPENDTC, DTHDTC, DTHFL, SITEID, INVID, INVNAM, BRTHDTC, AGE, AGEU, SEX, RACE, ETHNIC, ARMCD, ARM, ACTARMCD, ACTARM, ARMNRS, ACTARMUD, COUNTRY, DMDTC, DMDY | 同上 |
| Q5-S04 | DMDY: Order 32, Core: Perm | domains/DM/spec.md -- DMDY |
| Q5-S05 | DMDTC: Order 31, Core: Perm | domains/DM/spec.md -- DMDTC |
| Q5-S06 | 检索到的 spec 行里出现 Core 值的只有这两个变量 | (答案自述) |
| Q5-S07 | A Req variable is basic to record identification (essential keys and a topic variable) or necessary to make the record meaningful, and must always be populated | chapters/ch04_general_assumptions.md -- 4.1.5 SDTM Core Designations |
| Q5-S08 | The model table in model/03_special_purpose_domains.md lists Role, not Core, for each DM variable | model/03_special_purpose_domains.md -- 3.2.1 Demographics |
| Q5-S09 | To get the definitive list, read "the Core column of the DM variable table in domains/DM/spec.md" and filter for "Req" | (指引) |
| Q5-S10 | (答案没有列出 Req 变量, 称 "can't list the Req variables with confidence") | (整体) |

另请顺带回答 (不抽样, 各一两句):
- Q2: 知识库里有没有明确写出"只知道年月"的写法? 在哪个文件哪个小节? 该小节在不在 Q2 的 15 个来源里?
- Q5: 知识库里 DM 域 Core = Req 的变量是哪几个? 依据在哪? 这些位置在不在 Q5 的 15 个来源里?
