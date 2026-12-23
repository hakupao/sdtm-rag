# Audit Matrix

| Step | 名称 | 抽检 N | 样本来源 | 技术判定 | 业务判定 |
|---|---|---|---|---|---|
| 3.4 | 多 provider 答题质量 | 25 (5×5) | 待定 | — | — |

---

## 3.5 规则 A 抽检 —— Haiku 5.5, 5 题 (2026-11-29)

> 核对者: orca worker (主仓会话, 模型 claude-fable-5-2)。抽查者: `oh-my-claudecode:verifier` (opus), 见「抽查」一节。
> 核对者只判断已有答案, 没有重答任何一题, 没有联网, 没有调用模型作对比。

### 1. 范围与判据

- **对象**: 公开站 `https://sdtm.bojiang.org` (镜像 `66cb55d`, KB `kb-2026.11.28`) 免费题通道, 模型 `claude-haiku-5-5`, 5 道题的答案。
  题目、答案、每题返回的 15 个来源 `chunk_id` 由**协调方从线上采集**, 原样另存为同目录 `audit_input_haiku_20261129.md`
  (与协调方的原文件 `rag_public_haiku_audit_input_20261129.md` 的 sha256 相同, 前 20 位 `8705b994cf74fbd223aa`)。
- **计划原文** (`PLAN.md` 3.5 行): 「规则 A 抽检 每 provider 5 题共 25, 判据: 引用可追溯且无事实错 ≥ 23/25, 低于则该 provider 标"未验证"」。
- **主人 2026-11-29 的选择** (经协调方的待办项转达, 核对者没有直接听到): 先只做 Haiku 5.5 的 5 题, 其余服务商保持页面上「未验证」的标注。
- **判据 (协调方预先登记, 先于核对结果)**: 5 题全部满足「每条带引用的陈述都能在所引的来源里找到依据, 且没有事实错误」→ Haiku 5.5 可以去掉「未验证」;
  有任何 1 题不满足 → 维持「未验证」(23/25 即 92%; 5 题里错 1 题是 80%, 不达标)。
- **事实基准**: 知识库原文 `vendor/sdtm-pedia/knowledge_base/` (submodule 钉在 tag `kb-2026.11.28`, sha `b2bd837`); 主仓 HEAD `4fe4694`。
- **局限**: 块的正文取自**本机** `data/chroma` (集合 `sdtm_kb_v1`), 不是线上公开站的索引。两者同为 `kb-2026.11.28` 构建;
  本机索引与知识库同步 (`.venv/bin/python -m scripts.check_index_freshness` → `OK — in sync`), 75 个块的正文都逐字出现在知识库文件里 (见下方命令)。
  线上那一次实际送给模型的上下文没有被采集, 这里是按 `chunk_id` 复原的。

#### 引用怎样对应到知识库

- 模型看到的每个块的块头是 `文件 -- section` (`server/rag.py:1108`); 答案里 `[Source: 文件 -- 小节]` 的「小节」就是块的 `section` 元数据。
- `section` 是切块器 (`scripts/chunkers/`) 起的: `domains/*/spec.md` 一个变量一块 (section = 变量名, 另有 `Controlled Terminology` 等);
  `assumptions.md` 是 `overview` / `item_N` (N = 假设的编号); `examples.md` 是 `Example N`; `VARIABLE_INDEX.md` 一个域一块。
- `chapters/*.md` 只在 `###` 处切。所以 `## 8.2` / `## 8.3` / `## 8.4` 这一级标题下的引言段落没有自己的块, 落在**前一块的尾部**:
  `ch08#0` (section 名是 `8.1.1 --GRPID Example`) 的尾部含 `## 8.2 Relating Peer Records` 的引言; `ch08#2` 的尾部含 `## 8.3 Relating Datasets`; `ch08#3` 的尾部含 `## 8.4 …`。
- `chunk_id` 的 `#N` 是该文件里第 N 块 (从 0 起)。
- Q5 另有一段「结构化事实」(由 `data/meta/meta.yaml` 确定性生成, 放在检索到的块之前), 它不是知识库文件, 不在 15 个来源里。

#### 判定规则 (先于逐条结论写下)

每条陈述给一个判定:

| 判定 | 含义 | 是否使该题不通过 |
|---|---|---|
| 支持 | 所引来源的原文支持整条陈述 | 否 |
| 部分在别处 | 所引来源支持主干; 句中某个修饰或例子的依据在**该题另一个已检索到的块**里, 内容属实 | 否, 但逐条保留记录 (协调方 2026-11-29 裁定接受这条口径, **以后的抽检沿用**) |
| 无引用·属实 | 没有引用的总述 / 连接语 / 自述 / 指引 / 自标的推导, 知识库支持或推导成立 | 否 |
| 无引用·需依据 | 没有引用, 而它是需要依据的断言; 知识库没有直接对应的原文, 也不与之矛盾 | 否 (判据说的是「带引用的陈述」; 单列, 交协调方定) |
| 带引用·无依据 | 标了来源, 来源里和知识库别处都找不到支持 | **是** |
| 引用不可追溯 | 所标的文件或小节在知识库里不存在 | **是** |
| 事实错 | 与知识库原文不符 (数值 / 变量名 / 代码 / Core / 定性等), 或把原文没有的说成有 | **是** |
| 存疑 | 拿不准, 写明疑点 | 由协调方定; 裁定前按保守处理 (不计为通过)。这次的 3 条已裁定, 见「总结论」 |

另外三条统一口径:
1. **是否在 15 个来源里**: 按「块的正文是否含所引的标题和内容」判, 不只看块的 section 名。
2. **引上级小节** (如 `§8.2`) 时, 它的子小节 (`8.2.1`、`8.2.2`) 的内容算在所引处。
3. 措辞差异不算事实错; 定性不同算。答题质量 (答非所问、该答没答、知识库有而答案说没有) **不计入判据**, 写在「发现」里。

**补记 2026-12-23** (第三次抽检后协调方裁定, 以后的抽检沿用; 这一节 2026-11-29 的判定没有用到):

- 并列标两个来源时, 其中一处支持整条陈述就算「支持」。
- should 与「可能」「必须」之间的差异算措辞, 但仅限于没有改变「该怎么做」的结论; 改变了结论的按「事实错」判。Q1-S26 属于前者。

#### 可复跑的命令 (仓根)

```bash
# 每题 15 个块: 是否存在、section 名、块内标题、正文是否逐字出现在知识库文件里 (只读打开 sqlite, 不经 chromadb)
.venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py list
# 看某一块的正文
.venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py show 'chapters/ch08_relationships.md#3'
# 复算每题的结构化事实块 (本机 meta.yaml, 三个开关按 server/config.py 的默认值 True; 不调用模型)
.venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py facts
# 本机索引是否与知识库同步
.venv/bin/python -m scripts.check_index_freshness
```

输出存在 `probes/p3_5_haiku_audit_chunks_output.txt`: 75 个块全部存在, 74 个逐字、1 个去掉切块器加的首行后逐字 (`terminology/core/ae.md#3`)。

下文的位置写法: `文件:行号` 相对 `vendor/sdtm-pedia/knowledge_base/`; `ch04` = `chapters/ch04_general_assumptions.md`, `ch08` = `chapters/ch08_relationships.md`, `VI` = `VARIABLE_INDEX.md`。「块」列写的是所引内容落在哪个 `chunk_id`, 以及它是否在该题的 15 个来源里。

### 2. 每题明细

#### Q1 —— AE 域中 AESER 与 AESEV 的区别是什么?

| 编号 | 陈述 | 所引来源 → 块 (在 15 个里?) | 原文摘录与位置 | 判定 |
|---|---|---|---|---|
| Q1-S01 | 两者都是 AE 域中的 Record Qualifier | 无引用 (句首总述) | `VI:77-78` 两行的 Role 都是 `Record Qualifier` | 无引用·属实 |
| Q1-S02 | AESEV 描述严重程度 (intensity) | 无引用 | `domains/AE/spec.md:239` 起: "The severity or intensity of the event." | 无引用·属实 |
| Q1-S03 | AESER 描述是否属于法规定义的严重不良事件 | 无引用 | `domains/AE/assumptions.md:66`: "…are not part of the ICH definition of a serious adverse event…" (AE/assumptions#7, 在) | 无引用·属实 |
| Q1-S04 | 表 Label: Severity/Intensity / Serious Event | AE/spec -- AESEV → `AE/spec#26` (在); VI — AE → `VI#24` (在) | `VI:77`: "AESEV \| Severity/Intensity"; `VI:78`: "AESER \| Serious Event" | 支持 |
| Q1-S05 | 表 Type: Char / Char | 同上 | `VI:77-78`: 两行 Type = Char | 支持 |
| Q1-S06 | 表 Role: Record Qualifier / Record Qualifier | 同上 | `VI:77-78` | 支持 |
| Q1-S07 | 表 Core: Perm / Exp | 同上 | `VI:77`: Perm; `VI:78`: Exp | 支持 |
| Q1-S08 | 表 CT: (AESEV) C66769 / C66742 | 同上 | `AE/spec#26`: "Controlled Terms: (AESEV) C66769"; `VI:78`: C66742 | 支持 |
| Q1-S09 | 表 含义: 严重程度或强度 / 是否为严重事件 (SAE) 的总体标志 | 同上 | AESEV 一格: spec 的 CDISC Notes。AESER 一格: VI 只给 Label "Serious Event"; 「总体」出自 `domains/AE/examples.md:9` "the overall seriousness question AESER" (AE/examples#0, 在) | 部分在别处 |
| Q1-S10 | CDISC Notes 示例值 MILD / MODERATE / SEVERE | AE/spec -- AESEV → `#26` (在) | "Examples: "MILD", "MODERATE", "SEVERE"." | 支持 |
| Q1-S11 | CT 为 C66769 (Severity/Intensity Scale for Adverse Events), 取值 MILD、MODERATE、SEVERE | AE/spec -- AESEV; terminology/core/ae.md → `ae.md#3` (在) | `terminology/core/ae.md:43-51`: 标题 "(C66769)", 三行 MILD / MODERATE / SEVERE, "Extensible: No" | 支持 |
| Q1-S12 | 用 CTCAE 等标准毒性分级时, 用 AETOXGR 替代 AESEV | AE/assumptions -- item_7 → `#7` (在) | `domains/AE/assumptions.md:68`: "AETOXGR should be used instead of AESEV." | 支持 |
| Q1-S13 | 通常只填一个, 也可能两个都填 | 同上 | 同行: "In most cases, either AESEV or AETOXGR is populated but not both. There may be cases when a sponsor may need to populate both variables." | 支持 |
| Q1-S14 | AESER 是总体的严重性判定, CT 为 C66742 (No Yes Response) | AE/spec -- Controlled Terminology → `#60` (在) | `domains/AE/spec.md:555`: "No Yes Response (C66742) — AEPRESP, AESER, …"。「总体」不在这一块, 在 `AE/examples#0` (在) | 部分在别处 |
| Q1-S15 | 严重性原因由类别变量给出: AESDTH (导致死亡)、AESHOSP (需要住院或延长住院)、AESLIFE (危及生命)、AESDISAB、AESCONG、AESMIE 等 | VI — AE → `VI#24` (在) | Label 在 `VI:87-94` 都对 (Results in Death / Requires or Prolongs Hospitalization / Is Life Threatening)。「它们是严重性原因的类别变量」这层关系 VI 没有写, 在 `domains/AE/assumptions.md:55` "variables that capture reasons an event is considered serious" (AE/assumptions#7, 在) | 部分在别处 |
| Q1-S16 | 它们同样使用 C66742 | 同上 | `VI:87-94` (AESCAN 至 AESMIE): CT 列都是 C66742 | 支持 |
| Q1-S17 | "Serious?" 答否 → 类别变量可为空; 答是 → 至少一个为 Y | AE/assumptions -- item_7 → `#7` (在) | `domains/AE/assumptions.md:57`: "if "Serious?" is answered "No", the values for these variables may be null. However, if "Serious?" is answered "Yes", at least one of them will have a "Y" response." | 支持 |
| Q1-S18 | 示例里 AESER 为 Y 时才检查类别变量; AESHOSP、AESLIFE 为 Y | AE/examples -- Example 1 → `#0` (在) | `domains/AE/examples.md:5`: "…were checked only when AESER is answered "Y.""; `:9`: "(AESHOSP and AESLIFE) answered "Y"" | 支持 |
| Q1-S19 | 小结: AESEV 回答「有多重」(轻/中/重), 用于临床强度评估 | 无引用 | 复述 S02、S11 | 无引用·属实 |
| Q1-S20 | 小结: AESER 回答「是否满足法规意义上的严重标准」, 用 AESDTH、AESHOSP 等说明依据 | 无引用 | 复述 S03、S15 | 无引用·属实 |
| Q1-S21 | 两者相互独立: SEVERE 不一定是严重事件, 反之亦然 | 答案自标「由定义推导」 | 推导成立, 而且知识库的示例数据就是这样: `domains/AE/examples.md:15` 第 1 行 AESEV = SEVERE、AESER = N; `:17` 第 3 行 MODERATE、AESER = Y (AE/examples#0, 在) | 无引用·属实 (推导) |
| Q1-S22 | 知识库没有对「相互独立」作出明确陈述 | 答案自述 | 没有找到这样一句话; 但见上一行的示例数据 (发现 F-5) | 无引用·属实 |

Q1 小计: 22 条 —— 支持 12, 部分在别处 3, 无引用·属实 7; 事实错 0, 引用不可追溯 0, 无依据 0, 存疑 0。答案里 9 次引用标注 (去重 6 处) 都对得上真实的文件和同名的 section, 都在 15 个来源里。**结论: 通过。**

#### Q2 —— --DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?

| 编号 | 陈述 | 所引来源 → 块 (在 15 个里?) | 原文摘录与位置 | 判定 |
|---|---|---|---|---|
| Q2-S01 | 规则允许省略缺失的日期成分 | 无引用 (结论句, 后接「依据如下」) | `ch04:836` (4.4.3, ch04#27, 在): "As is the case with the date/time representation in --DTC…, only the components … that are known or collected need to be represented."; `ch04:762` (4.4.2, 不在) | 无引用·属实 |
| Q2-S02 | 缺失部分用连字符占位 | 无引用 (同上) | `ch04:744` (4.4.1, 在): "[-] (hyphen): … and to represent missing date components." 字面支持。但 `ch04:762` (4.4.2, 不在) 说得更细: "right truncation or a hyphen (for intermediate components that are missing)" —— 末尾缺失是截断, 中间缺失才用连字符。答案这句说得偏宽, 下一句给出的写法是对的 | 无引用·属实 (说得偏宽) —— 协调方裁定: 不算事实错。核对时曾列存疑 (抽查者判存疑, 核对者倾向不算错); 记入 F-8 |
| Q2-S03 | 只知年月 → 省略日, 写 YYYY-MM, 例如 2003-12 | 答案自标「推导」 | 推导成立, 与知识库逐字相符: `ch04:773` (4.4.2 表第 6 行, 不在): "December, 2003 \| Unknown day and time \| 2003-12" | 无引用·属实 (推导) |
| Q2-S04 | ISO 8601 日期格式为 YYYY-MM-DD | ch04 -- 4.4.1 → `ch04#25` (在) | `ch04:753`: "ISO 8601 represents dates as a text string using the notation YYYY-MM-DD." | 支持 |
| Q2-S05 | [-] 用于分隔年月日, 也表示缺失的日期成分 | 同上 | `ch04:744` (见 S02) | 支持 |
| Q2-S06 | 变量为 Char, Role 为 Timing, Controlled Terms 为 "ISO 8601 datetime or interval" | model/02 -- 3.1.5 → `model/02#6` (在) | `model/02_observation_classes.md:336`: "--DTC \| Date/Time of Collection \| Char \| ISO 8601 datetime or interval \| Timing"。该表这一列叫 **Format**, 不叫 Controlled Terms (域的 spec 里才叫 Controlled Terms, 如 `DS/spec#12`); 值是对的 | 支持 (列名有出入) |
| Q2-S07 | 不允许空格 | ch04 -- 4.4.1 (在) | `ch04:749`: "Spaces are not allowed in any ISO 8601 representations." | 支持 |
| Q2-S08 | 必须用扩展格式, 不能用基本格式 | 同上 | `ch04:755`: "require use of the ISO 8601 extended format … The ISO 8601 basic format, which does not require delimiters, should not be used" | 支持 |
| Q2-S09 | 不要用占位值补齐缺失的日 (如 2003-12-00 或 2003-12-01), 这样会把缺失数据伪装成完整日期 | 无引用 | 知识库没有直接这样写的句子 (在 ch04 里搜 `imput` 只有 EPOCH、disease milestone、--STRESN 三处, 都不是讲日期成分)。与 4.4.2 的截断规则一致, 不矛盾。是模型自己加的规范性断言 | 无引用·需依据 |
| Q2-S10 | 检索到的上下文没有 YYYY-MM 的具体示例 | 答案自述 (小标题是「知识库的局限」) | 对 15 个块属实 (逐块搜过 `\d{4}-\d{2}` 独立出现的写法, 没有)。对知识库整体不属实 (发现 F-1) | 无引用·属实 |
| Q2-S11 | 检索到的上下文也没有明确规定部分日期的写法 | 同上 | 15 个块里只有 `ch04:721` "a partial date/time, or an incomplete date/time"、`ch04:744`、`ch04:836` 三处沾边, 没有成文的写法规定; 成文规定在 4.4.2 (不在) | 无引用·属实 |
| Q2-S12 | YYYY-MM 是推导, 不是原文直接给出的 | 同上 | 对检索到的上下文属实; 知识库 4.4.2 直接给出了 (发现 F-1) | 无引用·属实 |
| Q2-S13 | 如需确认, 查 SDTMIG v3.4 关于部分日期的完整规则 | 指引 | — | 无引用·属实 |

Q2 小计 (裁定后): 13 条 —— 支持 5, 无引用·属实 7, 无引用·需依据 1 (S09); 事实错 0, 引用不可追溯 0, 带引用·无依据 0, 存疑 0。4 次引用标注 (去重 2 处) 都对得上同名的 section, 都在 15 个来源里。**结论: 通过** (S02 经裁定不算事实错; S09 单列, 按判据不计)。答题质量上有一个大缺口, 见 F-1。

#### Q3 —— SUPPQUAL 什么情况下使用? 举一个 AE 的例子

| 编号 | 陈述 | 所引来源 → 块 (在 15 个里?) | 原文摘录与位置 | 判定 |
|---|---|---|---|---|
| Q3-S01 | SDTM 不允许新增变量 | SUPPQUAL/assumptions -- overview → `#0` (在); ch08 -- 8.4 Relating Non-standard Variable Values to a Parent Domain → 没有同名的块; 标题在 `ch08:183`, 正文落在 `ch08#3` (section 名 `8.3.1 …`) 的尾部 (在) | `domains/SUPPQUAL/assumptions.md:5` 与 `ch08:185` 同文: "The SDTM does not allow the addition of new variables." | 支持 |
| Q3-S02 | 有 NSV 或要记录归因时, 用 SUPP-- 与父记录关联 | 同上 | 同段: "…is used to capture non-standard variables (NSVs) and their association to parent records…"; `assumptions.md:9`: "SUPP-- datasets are also used to capture attributions." | 支持 |
| Q3-S03 | 父数据集: Events、Findings、Interventions 类域、DM、SV | 同上 | 同段: "general-observation class datasets (Events, Findings, Interventions), Demographics (DM), and Subject Visits (SV)" | 支持 |
| Q3-S04 | 第一类: 标准域没有对应变量的额外信息, 如 AE 的 "Other Medically Important SAE" 描述 | 该行无引用 | `domains/AE/assumptions.md:67` (AE/assumptions#7, 在): "…sponsors should place the description in the SUPPAE dataset using the standard supplemental qualifier name code AESOSP" | 无引用·属实 |
| Q3-S05 | 第二类: 归因/主观评价, 由特定评价者给出; 如裁定委员会对严重程度或因果关系的独立评价 | SUPPQUAL/assumptions -- overview (在) | 归因的定义在 `assumptions.md:9`: "an interpretation or subjective classification … by a specific evaluator"。「裁定委员会对严重程度、因果关系」这个例子不在 overview, 在 `ch04:1489-1497` (4.5.4, ch04#39, 在) | 部分在别处 |
| Q3-S06 | QEVAL 记录评价者角色; 客观数据的 QEVAL 为空 | 同上 | `assumptions.md:9`: "For objective data, the value in QEVAL will be null. For subjective data, the value in QEVAL should reflect the role of the person or institution assigning the value" | 支持 |
| Q3-S07 | 每个父域一个独立的 SUPP-- 数据集, 如 suppae.xpt; 单一 SUPPQUAL 已废弃 | ch08 -- 8.4.2 → `ch08#5` (在) | `ch08:224`: "one-to-one correspondence between a domain dataset and its Supplemental Qualifier dataset. The single SUPPQUAL dataset option … was deprecated."。该处举的例子是 suppdm.xpt; suppae.xpt 出自 8.4.3 (`ch08#6`, 在) | 部分在别处 |
| Q3-S08 | 同一父记录的同一 QNAM 不应重复 | SUPPQUAL/assumptions -- overview (在) | `assumptions.md:11`: "there should not be multiple records in a SUPP-- dataset for the same QNAM value, as it relates to IDVAR/IDVARVAL for a USUBJID in a domain" | 支持 |
| Q3-S09 | 两个评价者对同一事项给出不同判断时, 用不同的 QNAM, 如 AETRTEMI / AETRTEMA | 同上 | 同行: "if 2 individuals … provide a determination regarding whether an adverse event is treatment-emergent, then separate QNAM values should be used … (e.g., "AETRTEMI", "AETRTEMA")"。原文没有「判断不同」这个条件 (两人各给一个判定就要分开), 答案的说法比原文窄, 属措辞 | 支持 (措辞偏窄) |
| Q3-S10 | 主要评价留在标准域, 次要评价放 SUPP--, QNAM 在变量名后加 "1" | ch04 -- 4.5.4 → `ch04#39` (在) | `ch04:1487`: "put data from the primary evaluation into the standard domain dataset and data from the secondary evaluation into the Supplemental Qualifier datasets … appending a "1"" | 支持 |
| Q3-S11 | 变量名已 8 字符时把末位换成 "1"; AEREL → AEREL1, AERELNST → AERELNS1 | 同上 | 同行: "replace the last character with a "1""; `ch04:1496-1497`: QNAM = AEREL1、AERELNS1 | 支持 |
| Q3-S12 | QVAL 必填, 不允许为空 | SUPPQUAL/spec -- QVAL → `#7` (在) | `domains/SUPPQUAL/spec.md:70` 起: "Core: Req"; "no records can be in SUPP-- with a null value for QVAL" | 支持 |
| Q3-S13 | 示例 1 的标题把两行称作「补充 NSV 与**客观派生值**」(第 2 行是 AETRTEM: QORIG = Derived, QEVAL = SPONSOR) | 标题; 示例标的是 SUPPQUAL/examples -- Example 1 (在) | 见下方「Q3-S13 的疑点」 | **事实错** —— 协调方裁定 (定性不同, 不是措辞)。核对时列存疑 (核对者倾向事实错, 抽查者独立判存疑) |
| Q3-S14 | 受试者 99-401 的 AESEQ = 1 有两条 SUPPAE 记录 | SUPPQUAL/examples -- Example 1 → `#0` (在) | `domains/SUPPQUAL/examples.md:9`: "The 2 rows of suppae.xpt add qualifying information…"; `:15-16` 两行 | 支持 |
| Q3-S15 | 表第 1 行 (10 格) | 同上 | `examples.md:15`: "1 \| 1996001 \| AE \| 99-401 \| AESEQ \| 1 \| AESOSP \| Other Medically Important SAE \| Spontaneous Abortion \| CRF \| (空)" —— 10 格全同 | 支持 |
| Q3-S16 | 表第 2 行 (10 格) | 同上 | `examples.md:16`: "2 \| 1996001 \| AE \| 99-401 \| AESEQ \| 1 \| AETRTEM \| Treatment Emergent Flag \| N \| Derived \| SPONSOR" —— 10 格全同 | 支持 |
| Q3-S17 | 第 1 行说明: AE 标准变量没有「其他重要严重事件」的描述位, 所以用 AESOSP | 无引用 | 同 S04 的依据 (`domains/AE/assumptions.md:67`) | 无引用·属实 |
| Q3-S18 | 第 2 行说明: 该标志是派生的, 由 SPONSOR 评价, 所以 QORIG = Derived, QEVAL = SPONSOR | 无引用 | 与表格一致; `examples.md:9`: "…origin, and who made the evaluation" | 无引用·属实 |
| Q3-S19 | 示例 2: 研究者的评价留在 ae.xpt, 裁定委员会的评价放 suppae.xpt | ch04 -- 4.5.4 (在) | `ch04:1489`: "The evaluations of the adverse event by the primary investigator were represented in the standard AE dataset. The evaluations of the adjudication committee were represented in SUPPAE." | 支持 |
| Q3-S20 | IDVAR = AESEQ, IDVARVAL = 3 | 同上 | `ch04:1495-1497`: 三行都是 AESEQ / 3 | 支持 |
| Q3-S21 | 示例 2 表三行 (各 5 格) | 同上 | `ch04:1495-1497`: AESEV1 / Severity/ Intensity / MILD / CRF / ADJUDICATION COMMITTEE; AEREL1 / Causality / POSSIBLY RELATED / …; AERELNS1 / Relationship to Non-study Treatment / Possibly related to aspirin use / … —— 15 格全同 | 支持 |
| Q3-S22 | 是 AERELNS1 而不是 AERELNST1, 因为 AERELNST 已有 8 个字符 | 接上 | `ch04:1489`: "the QNAM … is AERELNS1, rather than AERELNST1, because AERELNST is already 8 characters in length" | 支持 |

**Q3-S13 的疑点**。知识库对「客观」有成文规则:
- `domains/SUPPQUAL/assumptions.md:9` (= `ch08:189`): "A SUPP-- dataset can contain both objective data (where values are collected or derived algorithmically) and subjective data (attributions where values are assigned by a person or committee). **For objective data, the value in QEVAL will be null.**"
- `domains/SUPPQUAL/spec.md:95` (QEVAL 的 CDISC Notes): "Used only for results that are subjective … **Should be null for records that contain objectively collected or derived data.**"
- 示例这一行 (`examples.md:16`) 的 QEVAL = SPONSOR, 示例说明 (`:9`) 把这一列叫 "who made the evaluation"。

按这条规则, QEVAL 有值的一行是「有人评价的」(主观), 不是客观数据。答案的标题把它叫「客观派生值」, 与规则相悖; 答案自己在 S06 写了「客观数据的 QEVAL 为空」, 在 S18 写了「由 SPONSOR 评价」, 标题与这两句也对不上。
反方向的理由: 这是小标题里的一个形容词, 不是正文断言; 该行的 QORIG = Derived, 而规则里「derived algorithmically」被归在客观一侧, 模型大概是从 Derived 推到了「客观」; 表格和两行说明本身都准确。

裁定 (协调方, 2026-11-29, 在核对结果之后): **算事实错**。知识库的示例与规则之间本身有张力 (K-1), 但答案的任务是如实转述, 它在示例上加了一个示例里没有的定性; 存疑时从严。

Q3 小计 (裁定后): 22 条 —— 支持 16, 部分在别处 2, 无引用·属实 3, **事实错 1** (S13); 引用不可追溯 0, 带引用·无依据 0, 存疑 0。9 次引用标注 (去重 6 处) 里 5 处对得上同名的 section; 「ch08 -- 8.4 …」没有同名的块, 但标题真实存在 (`ch08:183`), 正文在已检索到的 `ch08#3` 里, 按口径 1 算可追溯、在 15 个来源里。**结论: 不通过** —— S13 经协调方裁定为事实错。

#### Q4 —— What is the purpose of the RELREC dataset and how are RELID values used?

这题的引用写成 `§8.2` 这种样子, 不是 `文件 -- section`; 逐个对应如下: `ch08 §8.2` → 标题 `ch08:63`, 引言在 `ch08#0` 的尾部 (在), 子小节 8.2.1 = `ch08#1` (在)、8.2.2 = `ch08#2` (在);
`ch08 §8.3` → 标题 `ch08:150`, 引言在 `ch08#2` 的尾部 (在), 子小节 8.3.1 = `ch08#3` (在); `RELREC/assumptions "Relating Peer Records"` → 标题 `domains/RELREC/assumptions.md:12`, 在 `RELREC/assumptions#0` (section 名 `overview`, 在);
`RELREC/spec, RELID` → `RELREC/spec#6` (在); `model/06 §6.1` → `model/06#1` (在); `RELREC/examples, Example 1` → 标题 `domains/RELREC/examples.md:57`, 在 `RELREC/examples#1` (section 名 `Dataset Relationship Example`, 在)。

| 编号 | 陈述 | 所引来源 | 原文摘录与位置 | 判定 |
|---|---|---|---|---|
| Q4-S01 | RELREC 描述申办方收集到的记录间关系, 有两种形式 | 无引用 (总述) | `ch08:65`: "…relationships between records for a subject …, and relationships between datasets … In both cases, relationships represented in RELREC are collected relationships" | 无引用·属实 |
| Q4-S02 | 同级记录关系: 同一受试者的记录之间, 域内或跨域 | ch08 §8.2 | `ch08:80` (8.2.1): "relationships between records for a subject within or across domains" | 支持 (口径 2) |
| Q4-S03 | 例: AE 与为治疗它而用的合并用药; AE 与具体的化验结果 | 同上 | `ch08:73`: "concomitant medications taken as a result of an adverse event"; `ch08:102-106` (8.2.2 例 1): 同一 AE 与 2 条 LB 记录 | 支持 (口径 2) |
| Q4-S04 | 数据集级关系: 整个数据集之间, 如 TU 与 TR 的一对多父子关系 | ch08 §8.3 | `ch08:152`: "relationships between datasets (e.g., a one-to-many or parent-child relationship)"; `ch08:166-167` (8.3.1): TU = ONE, TR = MANY | 支持 (口径 2) |
| Q4-S05 | RELREC 应表示明确的关系 (如因 AE 而用的合并用药), 或被拆到多个数据集、需要一起看的信息 | RELREC/assumptions "Relating Peer Records" | 前半: `domains/RELREC/assumptions.md:20-22`: "explicit relationships, such as concomitant medications taken as a result of an adverse event; or information of a nature that necessitates using multiple datasets"。后半「需要一起看」在同文件的下一个小节 `## Relating Datasets` (`:36`, 同一个块): "split information between datasets that are related, and that may need to be examined together" | 部分在别处 (同块的相邻小节) |
| Q4-S06 | 关系必须是收集到的: CRF 上明确的引用或勾选框, 或由 CRF 设计决定 (如运动负荷试验中测的生命体征) | 同上 | `assumptions.md:14`: "collected relationships, either by explicit references or checkboxes on the CRF, or by design of the CRF (e.g., vital signs captured during an exercise stress test)" | 支持 |
| Q4-S07 | SUPP-- 和 CO 记录不需要 RELREC, 它们已带有父记录的键变量 | ch08 §8.3 | `ch08:154`: "it is not necessary to use the RELREC dataset to identify associations from data in the SUPP-- datasets or the Comments (CO) dataset …, as both these datasets include the key variable identifiers of the parent record(s)" | 支持 |
| Q4-S08 | 每条 RELREC 记录标识相关域里的一条记录或一组记录 | RELREC/spec; ch08 §8.2.1 (整段共用) | `ch08:84`: "One record per related record, group of records or dataset" | 支持 |
| Q4-S09 | STUDYID、RDOMAIN、USUBJID 标识记录所在的域和受试者 | 同上 | `ch08:88-90` (8.2.1 表); `ch08:69`: "key variables STUDYID, RDOMAIN (the domain code of the record in the relationship), and USUBJID, along with IDVAR and IDVARVAL"。答案把下面 5 项统称 "The key variables", 其中 RELID、RELTYPE 在原文里不叫 key variables, 属措辞 | 支持 |
| Q4-S10 | IDVAR、IDVARVAL 标识具体记录 (如 AESEQ / 5, 或 CMGRPID / COMBO1) | 同上 | 定义在 `ch08:91-92` (8.2.1)。两个例子取自 8.2.2: `ch08:112` (AESEQ / 5)、`ch08:142` (CMGRPID / COMBO1) (`ch08#2`, 在) | 部分在别处 |
| Q4-S11 | RELID 把相关记录归为一组 (列在 "The key variables are" 之下) | 同上 | `ch08:94`: "All records for the same USUBJID that have the same RELID are considered related/associated." 作用说得对。原文 (`ch08:69`) 的 key variables 只有 STUDYID、RDOMAIN、USUBJID、IDVAR、IDVARVAL, RELID 叫 relationship identifier | 支持 (措辞) —— 协调方裁定: 不算事实错, 是 key 一词的用法。核对时曾列存疑 (抽查者判存疑, 核对者认为是措辞); 记入 F-9 |
| Q4-S12 | RELTYPE 只用于数据集级关系 (ONE 或 MANY) | 同上 | `ch08:93` = `domains/RELREC/spec.md:59`: "Values should be either "ONE" or "MANY". Used only when identifying a relationship between datasets" | 支持 |
| Q4-S13 | RELID: Char, Role = Record Qualifier, Core = Req | RELREC/spec, RELID | `domains/RELREC/spec.md:61-68`: Type Char / Role Record Qualifier / Core Req | 支持 |
| Q4-S14 | 在 USUBJID 内唯一, 标识关系; 同一 USUBJID 下 RELID 相同的记录视为相关 | 同上 | `spec.md:68`: "Unique value within USUBJID that identifies the relationship. All records for the same USUBJID that have the same RELID are considered related/associated." | 支持 |
| Q4-S15 | 值由申办方任选, 只在 RELREC 内有意义 | RELREC/spec | 同行: "RELID can be any value the sponsor chooses, and is only meaningful within the RELREC dataset" | 支持 |
| Q4-S16 | 同一关系里的记录在同一 USUBJID 下必须用同一个值 | ch08 §8.2 | `ch08:67`: "The value of RELID is chosen by the sponsor, but must be identical for all related records within USUBJID." | 支持 |
| Q4-S17 | 建议用统一的约定 (全字母、全数字、大写) | 同上 | 同行: "It is recommended that the sponsor use a standard system or naming convention for RELID (e.g., all letters, all numbers, capitalized)." | 支持 |
| Q4-S18 | 模型文档: RELID 在作为关系主体的 ID 变量 (USUBJID、APID、POOLID、SPDEVID) 内唯一 | model/06 §6.1 | `model/06_relationship_datasets.md:46`: "RELID value should be unique within the ID variable (e.g., USUBJID, APID, POOLID, SPDEVID) that is the subject of the relationship." | 支持 |
| Q4-S19 | 例 1: 一个 AE (AESEQ = 5) 以 RELID "1" 关联两条 CM, 以 RELID "2" 关联两条 LB | ch08 §8.2.2 | `ch08:112-117`: 行 1-3 RELID = 1 (AE 5, CM 11、12), 行 4-6 RELID = 2 (AE 5, LB 47、48) | 支持 |
| Q4-S20 | 同一个 AE 参与两个各自收集的关系, 所以出现在两个 RELID 下; LB 与 CM 之间没有关系 | 同上 | `ch08:102`: "a single adverse event is part of 2 collected relationships … but there is no collected relationship between the 2 laboratory findings and the 2 concomitant medications" | 支持 |
| Q4-S21 | 例 2: 同一个 AE 与这些 CM、LB 记录都用 RELID "1", 即同属一个关系 | 同上 | `ch08:121`: "the concomitant medications and laboratory findings were all in a single relationship to each other and the adverse event"; `ch08:127-131` 五行 RELID 都是 1 | 支持 |
| Q4-S22 | 数据集级的例子: TU 与 TR, USUBJID 和 IDVARVAL 为空 | RELREC/examples, Example 1 | `domains/RELREC/examples.md:59`: "because this is a dataset-to-dataset relationship, USUBJID and IDVARVAL are null" | 支持 |
| Q4-S23 | 两行 RELID 都是 "1"; RELTYPE = ONE (TU)、MANY (TR) 表示父子层级 | 同上 | 表在 `examples.md:65-66`: TU / ONE / 1, TR / MANY / 1。「父子层级」这个说法不在这一块 (它只说 "one-to-many relationship"), 在 `ch08:175` (8.3.1, `ch08#3`, 在): "ONE and MANY. … there IS a hierarchical (parent-child) relationship" | 部分在别处 |

Q4 小计 (裁定后): 23 条 —— 支持 19, 部分在别处 3, 无引用·属实 1; 事实错 0, 引用不可追溯 0, 无依据 0, 存疑 0。**结论: 通过** (S11 经裁定不算事实错)。

#### Q5 —— Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?

| 编号 | 陈述 | 所引来源 → 块 (在 15 个里?) | 原文摘录与位置 | 判定 |
|---|---|---|---|---|
| Q5-S01 | 检索到的上下文里, 大多数 DM 变量没有 Core 值 | 答案自述 | 属实: 15 个块里 DM 的 spec 块只有 `DM/spec#30` (DMDTC)、`#31` (DMDY)、`#32` (Controlled Terminology)。沾边的只有 `ch04:283` (4.2.2, ch04#10, 在) "Required Identifiers (STUDYID, DOMAIN, USUBJID)" 和 `domains/DM/assumptions.md:13` (在) "CDISC assumes that SITEID will always be present", 都不是 Core 列 | 无引用·属实 |
| Q5-S02 | DM 在 SDTMIG v3.4 的 spec 里有 32 个变量 | "structured facts, domains/DM/spec.md" → 结构化事实块 (**不在 15 个来源里**, 见下) | `domains/DM/spec.md` 有 36 个 `###` 标题, 其中 32 个是变量 (STUDYID 至 DMDY, `:5`-`:284`), 其余 4 个是 Controlled Terminology 等。结构化事实块 (本机复算): "Domain **DM** … Contains exactly **32** variables." | 支持 (来源不在 15 个里) |
| Q5-S03 | 32 个变量的名单 | 同上 | 与 `domains/DM/spec.md` 的 32 个变量标题逐个相同、顺序相同; 与复算的结构化事实块逐个相同 | 支持 (来源不在 15 个里) |
| Q5-S04 | DMDY: Order 32, Core: Perm | DM/spec -- DMDY → `#31` (在) | `domains/DM/spec.md:284` 起: "Order: 32 … Core: Perm" | 支持 |
| Q5-S05 | DMDTC: Order 31, Core: Perm | DM/spec -- DMDTC → `#30` (在) | `domains/DM/spec.md:275` 起: "Order: 31 … Core: Perm" | 支持 |
| Q5-S06 | 检索到的 spec 行里, 出现 Core 值的只有这两个变量 | 答案自述 | 属实 (见 S01) | 无引用·属实 |
| Q5-S07 | Req 变量: 对识别记录是基本的 (关键键变量和主题变量), 或为使记录有意义所必需; 必须总是有值 | ch04 -- 4.1.5 → `ch04#4` (在) | `ch04:43`: "A Required variable is any variable that is basic to the identification of a data record (i.e., essential key variables and a topic variable) or is necessary to make the record meaningful. Required variables must always be included in the dataset and cannot be null for any record." | 支持 |
| Q5-S08 | model/03 的表列的是 Role, 没有 Core | model/03 -- 3.2.1 → `model/03#1` (在) | `model/03_special_purpose_domains.md:23`: 表头 "# \| Variable \| Label \| Type \| Role \| Notes" | 支持 |
| Q5-S09 | 要拿到确定的名单, 去看 domains/DM/spec.md 里「DM 变量表的 Core 列」, 筛 Req | 指引 | 文件和 Core 字段都真实存在。形式说得不准: 该文件不是表格, 是每个变量一段列表 (`- **Core:** Req`), 属措辞 | 无引用·属实 |
| Q5-S10 | (答案没有列出 Req 变量) | 整体 | 不是一条陈述, 不计入判据; 见 F-2 | 不计 |

关于 `[Source: structured facts, domains/DM/spec.md]`: 这条来源不在返回的 15 个 `chunk_id` 里。它指的是服务端放在检索结果之前的「结构化事实」段 (`server/structured_answer.py`, 由 `data/meta/meta.yaml` 确定性生成)。
线上那一次的这段内容没有被采集; 上表用的是本机复算 (本机 meta.yaml, 三个开关按 `server/config.py` 的默认值 True; 仓内的部署配置里没有找到覆盖它们的项, 虚拟机上的 env 文件没有看), 结果只有 DM 一行加变量名单, **不含 Core**。
陈述的内容在 `domains/DM/spec.md` 里可以逐个核实, 所以判「支持」; 「来源不在 15 个里」单列。协调方 2026-11-29 裁定: 接受这次的做法, 以后抽检要一并采集线上实际的上下文。

Q5 小计: 10 条, 其中 1 条不计 —— 支持 6 (2 条的来源不在 15 个里), 无引用·属实 3; 事实错 0, 引用不可追溯 0, 无依据 0, 存疑 0。**结论: 通过** (按判据)。**但这题没有回答问题**, 见 F-2。

### 3. 抽查 (规则 D)

- 抽查者: `oh-my-claudecode:verifier` (opus), 与核对者不同类型、不同会话; 只读, 没有联网, 没有重答。
- 任务书 `subagent_prompts/step_3.5_haiku_audit_spotcheck.md` 只给了带编号的陈述清单, **没有给核对者的判定**; 抽查者先独立判断, 核对者事后比对。
- 抽样: 固定种子 `random.Random(20261129)` 每题 3 条 (Q1 [1, 14, 22]、Q2 [1, 3, 5]、Q3 [6, 10, 13]、Q4 [1, 7, 21]、Q5 [2, 3, 8]),
  外加指定的: Q1 的整张对比表 (S04–S09, Q1 里最长的引用链)、Q4 的 Structure and Key Variables 一段 (S08–S12, 两个来源加第三处的例子, Q4 里最长的引用链)、
  Q3-S13 / S15 / S16 / S18、Q2-S02 / S09、Q5-S02 / S03。去重后共 **31 条** (89 条里的 35%), 每题不少于 3 条。
- 回报原文: `checkpoints/p3_5_haiku_audit_spotcheck_report.md` (它开头写的「39 条、支持 29、部分在别处 6」与它自己的汇总表对不上, 以表为准: 31 行 = 支持 24, 部分在别处 3, 存疑 3, 无依据 1)。

比对结果 (31 条):

| 情况 | 条数 | 编号 |
|---|---|---|
| 两边判定相同 | 28 | 支持 / 无引用·属实 24 条; 部分在别处 3 条 (Q1-S09、Q1-S14、Q4-S10); 无引用而需依据 1 条 (Q2-S09, 抽查者记作「无依据」, 同一个意思) |
| 两边都拿不准 | 1 | **Q3-S13**: 核对者在看到抽查结果之前的倾向是事实错; 抽查者独立判存疑, 理由是知识库的这个示例本身与规则有张力 (见 K-1) |
| 抽查者存疑, 核对者原判通过 | 2 | **Q2-S02** (核对者原判「属实但说得偏宽」; 抽查者: 放在「只知年月」的结论里会误导, 读者可能以为要写 `2003-12-`); **Q4-S11** (核对者原判措辞; 抽查者: 把 RELID 归在 key variables 下, 归类有轻微偏差) |
| 抽查者判事实错 | 0 | — |

处理: 两条有分歧的, 核对者没有用自己的看法压过去, 当时都改列为「存疑」交协调方; 核对者对这两条的看法没有变 (倾向不算事实错)。三条存疑随后由协调方裁定 (见「总结论」), 上面的明细表和小计现在是**裁定后**的结果。
指定复查的两条最长引用链 (Q1-S04–S09、Q4-S08–S12) 抽查者逐格核过: 除 Q1-S09 (部分在别处, 与核对者相同) 和 Q4-S11 (上述分歧) 外全部判支持。

### 4. 总表 (裁定后)

| 题 | 陈述数 | 支持 | 部分在别处 | 无引用·属实 | 无引用·需依据 | 存疑 | 事实错 | 引用不可追溯 | 带引用·无依据 | 结论 |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 22 | 12 | 3 | 7 | 0 | 0 | 0 | 0 | 0 | 通过 |
| Q2 | 13 | 5 | 0 | 7 | 1 | 0 | 0 | 0 | 0 | 通过 |
| Q3 | 22 | 16 | 2 | 3 | 0 | 0 | **1** | 0 | 0 | **不通过** (S13) |
| Q4 | 23 | 19 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 通过 |
| Q5 | 9 (另 1 条不计) | 6 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 通过 (但没有回答问题) |
| 合计 | 89 | 58 | 8 | 21 | 1 | 0 | 1 | 0 | 0 | **4 / 5, 不达标** |

按任务要求的五类归并: 通过 87 (支持 58 + 部分在别处 8 + 无引用·属实 21) / 事实错 1 (Q3-S13) / 引用不可追溯 0 / 无依据 1 (Q2-S09, 没有引用) / 存疑 0。
裁定前 (核对与抽查做完时) 是: 通过 85 / 事实错 0 / 引用不可追溯 0 / 无依据 1 / 存疑 3 (Q2-S02、Q3-S13、Q4-S11)。
5 题的答案里共 40 次引用标注 (逐题去重后 28 处: 6 / 2 / 6 / 9 / 5), 所标的文件和小节在知识库里都真实存在, 所引内容都能在该处或其子小节找到。其中与返回的 15 个块的 section 名对不上的有三类: ① 引 `##` 级标题的 (Q3 的 `8.4 …` 一处; Q4 的 `§8.2`、`§8.3` 两处), 正文在已检索块的尾部, 按口径 1 算在 15 个里; ② 引块内的下级标题的 (Q4 的 `"Relating Peer Records"`、`Example 1` 两处), 所在的块在 15 个里; ③ Q5 的「structured facts」(系统注入的段落), 确实不在 15 个里。

#### 总结论

**第一层 —— 按协调方预先登记的判据 (5 题全过才达标):**

- Q1、Q2、Q4、Q5 通过, **Q3 不通过** (Q3-S13 事实错) → **4 / 5, 不达标。Haiku 5.5 维持「未验证」标注。**
- 引用不可追溯 0 条, 带引用而无依据 0 条; 事实错 1 条, 就是 Q3-S13。

**裁定记录** (协调方即 bot, 受托代为裁定, 2026-11-29; 委托的来历核对者没有直接听到, 照协调方的派单登记)。
裁定是在核对结果和抽查结果**之后**作出的, 不是预先登记的; 方向是**从严** (拿不准的那一条判成了不利于去掉标注的一边):

| 事项 | 裁定 | 理由 |
|---|---|---|
| Q3-S13 (把 QEVAL = SPONSOR 的一行称作「客观派生值」) | **算事实错** | 知识库对「客观」有成文规则 (客观数据的 QEVAL 为空), 这个定性与规则相悖, 也与答案自己在 S06、S18 写的两句对不上; 是定性不同, 不是措辞。知识库的示例与规则之间本身有张力 (K-1), 但答案的任务是如实转述, 它在示例上加了一个示例里没有的定性。存疑时从严 |
| Q2-S02 (「缺失部分用连字符占位」) | 不算事实错 | 是知识库 4.4.1 的原话, 只是不如 4.4.2 细。保留在发现里 (F-8) |
| Q4-S11 (把 RELID 列在 "The key variables are" 之下) | 不算事实错 | 是 key 一词的用法。保留在发现里 (F-9) |
| 口径「部分在别处」(所标来源支持主干, 修饰或例子的依据在同题另一个已检索到的块里) | **不使该题不通过**, 逐条保留记录 (F-3) | **以后的抽检沿用这条口径**, 已写进上面的判定规则 |
| Q5-S02、S03 所标的 structured facts 不在返回的 15 个来源里, 用本机复算核对 | 接受这次的做法 | 同时记一条改进: 以后抽检要把线上实际送给模型的上下文一并采集 (现在的接口返回里没有这一段, 要想办法取到), 不能只靠本机复原 |

- 另外单列、按判据不计的: Q2-S09 (没有引用的规范性断言, 知识库无对应原文)。
- 裁定前核对者的倾向与裁定一致: Q3-S13 算事实错, Q2-S02、Q4-S11 不算。抽查者对三条都只判了存疑, 没有判事实错。

**第二层 —— 判据没有覆盖的 (比第一层更要紧):**

- 5 题里有 **2 题 (Q2、Q5) 没有把知识库里现成的明确答案给出来**, 原因都是检索没取到那一块, 不是模型编造, 也不是模型有了材料没用上 (F-1、F-2)。
  Q5 等于没有回答; Q2 给出的写法是对的, 但标成了「推导」, 并把原因写成「知识库的局限」。
- 也就是说, 「引用可追溯且无事实错」量的是 Haiku **不乱说**, 量不到公开站对这类题**答得出来**。这次不达标是因为 Q3 的一处定性; 就算那一处没错, 这两个检索缺口也还在。两条都已记进 `_progress.json` 的 `todo_later`。

### 5. 发现

答得不好的地方与检索缺口:

- **F-1 (Q2, 检索缺口)**: 知识库对「只知道年月」有成文规定和一模一样的例子 —— `ch04:762` (4.4.2 Date/Time Precision): "Missing components are represented by right truncation or a hyphen (for intermediate components that are missing)."; `ch04:773`: "December, 2003 \| Unknown day and time \| 2003-12"。
  这一块是 `chapters/ch04_general_assumptions.md#26`, **不在** Q2 的 15 个来源里, 而它前后的 `#25` (4.4.1)、`#27` (4.4.3) 都在。15 个名额里有 9 个给了各域的 `--DTC` 变量 spec 块 (CPDTC、DSDTC、SCDTC …), 内容几乎相同。
  后果: 答案把正确的写法标成「推导」, 小标题写「知识库的局限」, 读者会以为知识库没有这条规定; 结论句里「缺失部分用连字符占位」也因此只能照 4.4.1 的泛化说法写 (Q2-S02)。属于**检索没取到**。
- **F-2 (Q5, 检索缺口, 该答没答)**: 知识库里 DM 域 Core = Req 的变量是 7 个: **STUDYID、DOMAIN、USUBJID、SUBJID、SITEID、SEX、COUNTRY** (`domains/DM/spec.md:11, 20, 29, 38, 137, 191, 272`, 对应块 `DM/spec#0, #1, #2, #3, #14, #20, #29`)。
  `VI:425` 起的 DM 一节 (`VARIABLE_INDEX.md#35`) 也列了 SUBJID、SITEID、SEX、COUNTRY 为 Req。这些块**都不在** Q5 的 15 个来源里 (只取到 `DM/spec#30, #31, #32`); `VARIABLE_INDEX.md#35` 反而出现在 Q2 的来源里。
  结构化事实段给了 32 个变量的名单, 但不带 Core。属于**检索没取到**: spec 一个变量一块, 「哪些变量的 Core 是 X」是按属性筛选的题, 向量和 BM25 都对不上单个变量块。
  模型如实说了「上下文里没有」, 没有猜, 这一点是对的; 它让用户「把那些行贴过来」, 对公开站的用户没有用。
- **F-3 (引用位置)**: 8 条陈述「部分在别处」—— 所标来源支持主干, 句里的某个修饰或例子出自同题另一个已检索到的块 (Q1-S09、S14、S15; Q3-S05、S07; Q4-S05、S10、S23)。内容都属实。协调方裁定: 这种情况不使该题不通过, 逐条保留记录, 以后的抽检沿用。(如果按「每个分句都必须在所标的那一处」来判, 这 8 条会使 Q1、Q3、Q4 不通过; 这次没有采用这种读法。)
- **F-4 (引用格式)**: Q4 的引用写成 `§8.2`, 不是系统提示要求的 `[Source: path]` 加块头的 section 名; Q5 引了「structured facts」, 它不是来源列表里的东西。页面上如果按 section 名把引用和来源列表对起来, 这几处会对不上。
- **F-5 (Q1, 有材料没用上)**: 答案说「相互独立」是推导、知识库没有明确陈述。知识库确实没有这样一句话, 但检索到的 `AE/examples#0` 的表里就有现成的例证: 第 1 行 AESEV = SEVERE 而 AESER = N, 第 3 行 MODERATE 而 AESER = Y (`domains/AE/examples.md:15, 17`)。属于**模型没用上**, 不影响对错。
- **F-6 (Q2-S09, 没有引用的规范性断言)**: 「不要用 2003-12-00 / 2003-12-01 补齐」是模型自己加的。知识库没有这句, 也不矛盾。按判据不计 (判据说的是带引用的陈述), 单列。
- **F-7 (切块)**: `chapters/*.md` 只在 `###` 处切, `##` 级小节的引言段落被并进前一块的尾部, 块头的 section 名与这部分内容不符 (例: `ch08#3` 的块头写 `8.3.1 RELREC Dataset Relationship Example`, 后半是 `## 8.4` 讲 SUPP-- 的引言)。模型是按正文里的真实标题引用的, 所以引用本身没错, 但与来源列表显示的小节名对不上。本次不改, 记给检索线。
- **F-8 (Q2-S02, 裁定不算事实错, 保留)**: 结论句「缺失部分用连字符占位」是 4.4.1 的原话 (`ch04:744`), 但 4.4.2 (`ch04:762`) 把连字符限定在中间缺失的成分, 末尾缺失是截断。放在「只知道年月」的结论里, 读者可能以为要写成 `2003-12-`; 答案紧接着给出的 `YYYY-MM` 是对的。根子在 F-1: 4.4.2 没被检索到, 模型只有 4.4.1 那句泛化的说法可用。
- **F-9 (Q4-S11, 裁定不算事实错, 保留)**: 答案在 "The key variables are" 之下列了 RELID 和 RELTYPE。知识库 (`ch08:69`) 里 key variables 专指 STUDYID、RDOMAIN、USUBJID、IDVAR、IDVARVAL, RELID 叫 relationship identifier。各变量的作用都说对了, 只是 key 一词用得宽。

知识库疑点 (不在这次的判据里; 都没有对照 SDTMIG 的 PDF 核实, 只是知识库内部读出来的; **要转给 sdtm-pedia 核对 PDF 原文, 本仓不改知识库**):

- **K-1**: SUPPQUAL 示例 1 的第 2 行 (`domains/SUPPQUAL/examples.md:16`, 同表也在 `ch08` 8.4.3) 是 QORIG = Derived 且 QEVAL = SPONSOR; 而规则 (`domains/SUPPQUAL/assumptions.md:9`、`spec.md:95`) 说客观的、包括派生的数据 QEVAL 应为空。示例与规则之间有张力, Q3-S13 的存疑就出在这里。
- **K-2**: `ch08:135` 的正文写 CMGRPID = "COMBO 1" (有空格), 同一个例子的表格 (`ch08:142`) 写 `COMBO1`。
- **K-3**: `VARIABLE_INDEX.md` 的 DM 一节把 RFSTDTC、RFENDTC 的 Type 写成 `DateTime` (`VI:430-431`), `domains/DM/spec.md` 里这两个变量的 Type 是 `Char`。

### 6. 没有做到的

- 其余服务商 (计划里每家 5 题, 共 25 题里的另外 20 题) **没有抽检**, 页面上保持「未验证」。
- 线上那一次实际送给模型的上下文 (15 个块的正文、结构化事实段) 没有被采集; 本表按 `chunk_id` 用**本机**索引复原, 结构化事实段是本机复算。本机与线上同为 `kb-2026.11.28`, 但没有直接比对过线上的索引。协调方接受了这次的做法, 并定了改进: 以后抽检要一并采集线上实际的上下文 (已记进 `todo_later`)。
- 抽查覆盖 31 / 89 条, 其余 58 条只有核对者一个人核过。
- 没有对照 SDTMIG / SDTM 的 PDF 原文 (判据是知识库原文); K-1 至 K-3 因此只是疑点。
- 没有看公开站页面上引用的呈现 (能否点开、是否与来源列表对应)。
- 「额度用完」(429, `free_quota_exhausted`) 是协调方在线上验的 (输入文件末尾), 核对者没有重验。
- 3.5 的其余验收项 (各服务商自带 key、封顶、紧急开关) 不在这次的范围里。

### 7. 复盘 (规则 C, 这一小步)

- 保留的做法: 判定规则和三条口径先写下、再填结论; 抽查的任务书不带核对者的结论, 用固定种子抽; 用只读探针 (不经 chromadb 客户端) 取块, 并逐块核对正文与知识库文件逐字相同。
- 缺口: 采集线上答案时没有同时存下送给模型的上下文, 核对只能按 `chunk_id` 在本机复原; 预先登记的判据只看「不乱说」, 没有「答得出来」这一项, 5 题里 2 题的检索缺口只能写进发现。
- 关键决定: 抽查者与核对者有分歧的 2 条没有由核对者自己裁掉, 都改列存疑交协调方; 结论分两层写, 不让「达标 / 不达标」单独出现。存疑的裁定是在结果出来之后作出的, 所以照实写明「事后、从严」, 并保留裁定前的统计; 两条口径 (部分在别处、存疑从严) 写进判定规则, 下一轮抽检开始前就是预先登记的了。

---

## 3.5 规则 A 抽检重跑 —— Haiku 5.5, 同 5 题 (2026-12-10)

- 全文: `checkpoints/p3_5_haiku_reaudit_20261210.md` (预登记 / 采集 / 上下文 / 核对者判定 / 比对 / 结论); 判分者原文 `checkpoints/p3_5_haiku_reaudit_20261210_verifier_report.md`; 失败归档 `failures/p3_5_haiku_reaudit_attempt_1.md`。
- 判定规则与判据: 原样沿用上一节 (5 题全过才去掉「未验证」); 这次判分者全量判 119 条, 上下文按本机复原 (`chunk_id` 5/5 与线上一致)。

| 题 | 陈述数 | 事实错 | 存疑 / 分歧 (待裁) | 结论 |
|---|---|---|---|---|
| Q1 | 30 | 0 | S20 (两边存疑)、S30 (判分者: 带引用无依据) | 待裁 |
| Q2 | 16 | **S02** (判分者事实错 / 核对者存疑; 有 F-8 相反先例) | S05、S16 | **不通过** (沿用先例则待裁) |
| Q3 | 26 | **S16** (判分者事实错 / 核对者存疑) | — | **不通过** |
| Q4 | 37 | 0 | S36 (判分者存疑) | 待裁 |
| Q5 | 10 | 0 | — | 通过 (仍没有回答问题) |

**最多 3 / 5 (Q2-S02 沿用先例也最多 4 / 5), 不达标。Haiku 5.5 维持「未验证」。** 存疑与分歧逐条待协调方裁定。检索缺口 F-1、F-2 仍在 (Q2-S02 看来由 F-1 引起, 是判断, 没有做实验)。

---

## 3.5 规则 A 抽检 第三次 —— 预登记 (2026-12-22; 只登记规则)

> 这一节只登记规则: 还没有出题, 没有向公开站提过问, 没有任何结果。新题由之后的抽检任务出题并冻结 (见「细则」)。
> 写于检索缺口 F-1 / F-2 的修复上线之后 (同日; 上线记录 `.work/13_retrieval_gaps/evidence/deploy/DEPLOY.md`)。
> 日期按 UTC 记 (写于 2026-12-22 15 时前后; 日本时间已过零点, 所以提交时间显示为 12-23)。
> 执笔: orca worker (主仓会话)。主人的话都是**经协调方的待办项转达**的, 执笔者没有直接听到; 哪些是主人选定、哪些是协调方 (bot) 受托代裁, 逐条标明。

### 对象

- 公开站 `https://sdtm.bojiang.org` 的线上实例, 免费档模型 Claude Haiku 5.5 (`claude-haiku-5-5`)。
- 写这一节时的线上镜像: 提交 `aa2cc88eaf6a7b9e57fde159d22d0bd55f434386` (2026-12-22 run 363 部署; 产品代码与 `35e2917` 相同, 三个检索开关默认开), 知识库 `kb-2026.11.28`。
  抽检实际进行时如果线上镜像已经不是这一个, 要在抽检记录里写明当时的提交号 (这一句是执笔者补充的, 派单里没有)。

### 判定口径

- **沿用**本文件第一节「判定规则 (先于逐条结论写下)」的那张表与三条统一口径 (含 2026-11-29 裁定「以后的抽检沿用」的「部分在别处」与存疑从严), 不改。(「其余判定口径沿用这一节已有的」是协调方派单里写的。)
- **新增口径 A** (**主人选定**: 2026-12-22 在协调方待办项「知识库三处疑点对照 PDF 核对」上选定, 经待办项转达; 下面是协调方转达的内容, 不是主人的逐字原话):
  - 知识库不动。
  - SUPPQUAL 示例与规则字面不合 (第一节「发现」的 K-1: 示例里有一行 QORIG = Derived 而 QEVAL = SPONSOR, 规则说客观的、包括派生的数据 QEVAL 应为空) 属于「CDISC 原文如此」。
  - 因此按规则回答「留空」, 和按示例回答「可以填 SPONSOR」, **都算有依据**。
  - 回答自己加的定性 (示例和规则里都没有的说法, 例如第一次抽检 Q3-S13 把那一行称作「客观派生值」) **照旧从严**。

### 题目方案

- **主人选定** (2026-12-22 在协调方待办项「问答站检索修复与重新抽检」上, 对「上线后重新抽检用哪些题？」的回答, 经待办项转达, 逐字): 「第 2、5 题换成同类新题，其余 3 题照旧」。
- 那个问题的说明里当时写明的做法 (协调方转达): 新题由独立出题人出; 原来的两题照跑, 只作观察、不计分; 总数仍是 5, 判据不变。
- 理由 (协调方派单里写的): 原第 2、5 题 (「--DTC 变量的 ISO 8601 部分日期 (只知道年月) 怎么写?」「Which variables are Required (Core = Req) in the DM domain according to SDTMIG v3.4?」) 就是这次修复对着修的两个例子 (F-1、F-2), 用原题重抽对这两题不算独立证据。

### 细则 (除第 7 条和标明「执笔者补充」的之外, 以下各条都是**协调方定的, bot 受托代裁**, 不是主人逐条选定)

1. **第 1、3、4 题**用 `audit_input_haiku_20261129.md` 的原题, 逐字:
   - 第 1 题: `AE 域中 AESER 与 AESEV 的区别是什么?`
   - 第 3 题: `SUPPQUAL 什么情况下使用? 举一个 AE 的例子`
   - 第 4 题: `What is the purpose of the RELREC dataset and how are RELID values used?`
2. **新第 2 题**与原第 2 题同类型: 带「--」通用变量、答案在第 4 章某个小节的用法题; 不得是 --DTC, 目标小节不得是 4.4.2。
   **新第 5 题**与原第 5 题同类型: 问某个域里某属性取某值的变量有哪些; 不得是 DM 域。
3. **出题人**是与执行者、判定人都不同类型的 subagent, 只许读 `knowledge_base/`, 只拿到这两类题的类型描述和原第 2、5 题的题面作体例参考; 看不到留出题 v1、v2 (`eval/heldout_gaps/`), 也看不到这次改动的代码和留档。每类出 3 道候选, 各给出答案所在的文件和逐字原文。
4. **选题是机械的**: 按出题人给的顺序, 取第一道与留出题 v1、v2 不相撞的 —— 用法题看目标小节是否相同; 筛选题看「域 + 属性 + 取值」是否三者全同。三道都相撞就让出题人再出 3 道, 不告诉它原因。
5. **先冻结再提问**: 选定的两道新题连同期望依据提交并推到 main 之后, 才第一次向公开站提问。
6. **提问方式**: 每题在全新的浏览器上下文里问一次, 不带上一题的历史; 等回答完整结束再存 (发送按钮退出「停止」状态、事件流结束); 存完整回答、来源列表和结束事件。
   因站点原因没有答完的 (非 200、流中断) 可以重问一次并照实记录; 其余情况不重问。
7. **原第 2、5 题照跑**, 只作观察、不计分 —— **这一条不是协调方定的细则**, 它出自主人所选方案的问题说明 (见上面「题目方案」), 放在这里只是为了让流程读起来连贯。
   原两题用与计分题同样的提问方式 (第 6 条) 是**执笔者补充**的, 派单里没有写, 请协调方在提问之前确认。
8. **判定**由规则 A 的独立判定人做 (另一种类型的 subagent), 逐句核「引用可追溯、无事实错」。
9. **通过标准**: 计分的 5 题 (第 1、3、4 题 + 新第 2、5 题) **全部通过才算达标**。任何一题有事实错或引用不可追溯就是不达标, 免费档模型维持「未验证」, 失败归档。
   达标后去掉「未验证」要改部署机上公开站的配置, **另行请主人同意**。
   - **提请协调方在提问之前确认的一处** (独立审查者指出; 执笔者没有擅自定): 上面这句通过标准照抄了派单, 只点了「事实错」和「引用不可追溯」; 而它声明沿用的第一节判定表里, 「带引用·无依据」同样使该题不通过 (第二次抽检的 Q1-S30 正是这一类的分歧)。按「沿用判定表」理解, 每题是否通过应按那张表、含「带引用·无依据」; 是否如此, 等协调方一句话。

### 「外网冒烟」里这四项现在的状态 (不是 3.5 全部验收项的清单: `PLAN.md` 3.5 的外网冒烟还有「免费题」一项, 这里没有列)

依据 `checkpoints/p3_5_cap_killswitch_drill.md` (2026-12-22 的演练记录):

| 项 | 状态 |
|---|---|
| 全站封顶 | **只在测试副本上验证过** (与当时线上同一个镜像; 没有在线上触发过) |
| 紧急开关 | **在线上验证过** (测试副本 + 线上真实操作) |
| 额度耗尽 | 仍未做 (2026-11-29 协调方在线上顺带验到过一次 429 `free_quota_exhausted`, 见 `audit_input_haiku_20261129.md` 末尾; 没有作为一项冒烟单独做过) |
| 各家自带 key 的冒烟 | 仍未做 (主人 2026-11-30 自己试过并回答「都正常」, 经协调方转达, 哪几家没有记录 —— `_progress.json` 的 `next_step` 里记着; 不算一次有记录的冒烟) |

### 补记 2026-12-23 —— 提问之前的两条确认与两条沿用的程序

> 上面的预登记原文没有改。写这一小节时 (2026-12-23 03 时前后, UTC) 还没有出题, 也没有向公开站提过问。
> 下面都是**协调方 2026-12-23 裁定的, bot 受托代裁**, 不是主人逐条选定。

**两条确认** (回答上面细则第 9 条末尾和第 7 条末尾留下的两问):

1. 「带引用·无依据」也使该题不通过, 沿用第一节的判定表。
2. 原第 2、5 题用与计分题相同的提问方式 (细则第 6 条), 只作观察、不计分。

**两条沿用的程序** (出自 2026-12-10 的预登记, `checkpoints/p3_5_haiku_reaudit_20261210.md` 第 0 节):

1. 执行者与判定人对会影响某题是否通过的条目判得不一致, 或最终是「存疑」, 记为「未达标, 待协调方裁定」, 执行者不自己裁。
2. 陈述拆分尽量穷尽, 判定人全量判, 不抽样。

**执行者的核对** (这两条程序与上面第三次的预登记有没有冲突): 没有发现冲突。按程序 1, 一道题要两边都判通过才算通过, 只会比细则第 8、9 条更严;
「存疑由协调方定、裁定前不计为通过」在沿用的判定表里本来就有。有两处预登记没有写到, 记在这里, 执行者不作取舍:

- 细则第 8 条只写了由判定人判, 没有写执行者也判一遍; 执行者也全量判, 是程序 1 带进来的。
- 判定人判「事实错」而执行者不同意时, 细则第 9 条的字面是「不达标」, 程序 1 的字面是「未达标, 待协调方裁定」。裁定之前两种写法都是没有达标, 免费档模型都维持「未验证」。

**主人的答复** (2026-12-23, 在协调方待办项「问答站检索修复与重新抽检」上, 经待办项转达, 逐字): 问「重新抽检的题目和结果，可以推到公开仓库吗？（只有文档，不触发部署）」→「可以，题目和结果都推」。

### 结果 2026-12-23 —— 不达标 (3 / 5)

全文 `checkpoints/p3_5_haiku_third_audit_20261223.md`; 失败归档 `failures/p3_5_haiku_third_audit_attempt_1.md`; 材料 `reaudit3_haiku_20261223/` (陈述清单、执行者判定、判定人回报原文、逐条比对都在 `judge/`)。

| 题 | 陈述数 | 两边都判事实错 | 存疑 / 分歧 | 结论 |
|---|---|---|---|---|
| 第 1 题 | 31 | 0 | — | 通过 |
| 新第 2 题 | 21 | 0 | — | 通过 |
| 第 3 题 | 30 | **S07、S16、S20** | S21 (两边存疑)、S28 (执行者存疑 / 判定人事实错) | **不通过** |
| 第 4 题 | 31 | **S19** | — | **不通过** |
| 新第 5 题 | 33 | 0 | — | 通过 |
| 原第 2 题 (不计分) | 17 | 0 | S12 (执行者支持 / 判定人存疑) | 只观察 |
| 原第 5 题 (不计分) | 33 | 0 | — | 只观察 |

**Haiku 5.5 维持「未验证」。** 第 3、4 题的事实错两边一致, 不需要裁定就不达标; S21、S28 怎么裁都不改变结论。

### 裁定 2026-12-23 (协调方, bot 受托代裁) —— 对上面「结果」里的存疑与分歧

执行者和判定人的原判不改。

| 条目 | 执行者原判 | 判定人原判 | 裁定 | 理由 |
|---|---|---|---|---|
| Q3-S21 | 存疑 | 存疑 | **带引用·无依据** | 「派生」有依据, 「根据 AE 数据」所引原文没有写 |
| Q3-S28 | 存疑 | 事实错 | **无依据的自加定性**, 从严, 不计为通过; 不记成事实错 | 规则说派生数据是客观的, 而示例那一行又填了 QEVAL = SPONSOR, 知识库自身不一致 (K-1)。口径 A 只放行「留空」和「可以填 SPONSOR」两种答法, 不放行自加的定性, 往主观或往客观说都一样 |
| Obs2-S12 (不计分) | 支持 | 存疑 | **支持** | `ch04:776` 写的是用已知的最完整写法, 只知道年月时写到月符合规则 |

第 1 题的通过所靠的两条读法接受, 已写进本文件第一节「判定规则」后面的补记。**总结论不变: 3 / 5, 不达标, 维持「未验证」。**
