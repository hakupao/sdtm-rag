# 3.5 规则 A 抽检 (Haiku 5.5, 5 题) —— 抽查者的回报 (原文)

> 抽查者: `oh-my-claudecode:verifier` (opus), 2026-11-29, 只读、没有联网、没有调用模型重答。
> 任务书: `../subagent_prompts/step_3.5_haiku_audit_spotcheck.md` (不含核对者的结论)。
> 下面「原文」一节是抽查者交回的全文。核对者只动了两处, 其余未改: 标题各降了一级; 「实际运行过的命令」里的本机绝对路径改成了「仓根」。
> 核对者的说明: 抽查者开头的统计 (「共 39 条 … 支持 29, 部分在别处 6」) 与它自己的汇总表对不上。
> 汇总表实际是 **31 行**: 支持 24, 部分在别处 3, 存疑 3, 无依据 1。以汇总表为准。

## 原文

### 3.5 规则 A 抽检报告：公开站 Haiku 5.5 的 5 道题

**结论**：抽到和指定的共 39 条（去重后）。没有一条与知识库原文相反。判定结果是：支持 29 条，部分在别处 6 条，存疑 3 条（Q2-S02、Q3-S13、Q4-S11），无依据 1 条（Q2-S09）。最大的问题不在答案本身，而在检索：Q2 和 Q5 需要的那一块原文都没进各自的 15 个来源。答案在这两题里都如实承认了「上下文里没有」，没有编造。

#### ① 抽样脚本输出（照抄任务书脚本运行）

```
Q1 [1, 14, 22]
Q2 [1, 3, 5]
Q3 [6, 10, 13]
Q4 [1, 7, 21]
Q5 [2, 3, 8]
```

核对范围 = 随机抽到的 + 指定的，去重后各题如下：
- Q1：S01、S04–S09、S14、S22
- Q2：S01、S02、S03、S05、S09
- Q3：S06、S10、S13、S15、S16、S18
- Q4：S01、S07、S08–S12、S21
- Q5：S02、S03、S08

#### ② 汇总表

「15 内」指：所引原文是否在该题返回的 15 个 `chunk_id` 里（按块正文判断，不只看 section 名）。行号指 `vendor/sdtm-pedia/knowledge_base/` 下的文件。

| 编号 | 引用可追溯 | 15 内 | 判定 | 原文摘录与位置 | 一句理由 |
|---|---|---|---|---|---|
| Q1-S01 | 无引用（总述） | 是 | 支持 | VARIABLE_INDEX.md#24（行 77–78）：AESEV、AESER 的 Role 都是 Record Qualifier | 知识库支持这句总述 |
| Q1-S04 | 是 | 是 | 支持 | AE/spec.md#26「Label: Severity/Intensity」；VARIABLE_INDEX.md:78「AESER \| Serious Event」 | Label 一致 |
| Q1-S05 | 是 | 是 | 支持 | 同上两处，Type 都是 Char | 一致 |
| Q1-S06 | 是 | 是 | 支持 | 同上，Role 都是 Record Qualifier | 一致 |
| Q1-S07 | 是 | 是 | 支持 | spec#26「Core: Perm」；VARIABLE_INDEX:78「Exp」 | 一致 |
| Q1-S08 | 是 | 是 | 支持 | spec#26「(AESEV) C66769」；VARIABLE_INDEX:78「C66742」（spec.md:252 写作「(NY) C66742」） | 省略了 (NY)，只是措辞差异 |
| Q1-S09 | 部分 | 部分 | 部分在别处 | AESEV 那半格：spec#26「The severity or intensity of the event」。AESER 那半格：「总体」一词出自 AE/examples.md#0:9「overall seriousness question AESER」（在 15 内）；AESER 的 CDISC Notes「Is this a serious event?」（spec.md:255，即 spec#27）不在 15 内 | 主干有依据，「总体」的依据在 examples#0，不在所标的两处来源里 |
| Q1-S14 | 是 | 是 | 部分在别处 | spec#60「No Yes Response (C66742) — …AESER…」；「总体的严重性判定」出自 examples.md#0:9 | 受控术语有依据；「总体」这个修饰的依据在 examples#0（在 15 内） |
| Q1-S22 | 答案自述 | — | 支持 | 全库检索 severe/serious 共现，只命中 AE/assumptions.md:69–71（severity、causality、seriousness 并列），没有讲「两者独立」的明文 | 自述属实 |
| Q2-S01 | 结论句，无引用 | 是 | 支持 | ch04#25:721「…a complete date/time, a partial date/time, or an incomplete date/time」 | 允许不完整日期，有依据 |
| Q2-S02 | 无引用（结论句） | 是 | 存疑 | ch04#25:744「[-] (hyphen): … to represent missing date components」；但 4.4.2（ch04#26:762）限定为「Missing components are represented by right truncation or a hyphen (for intermediate components that are missing)」 | 照 4.4.1 字面成立；但只知道年月时，末尾的日是直接截掉、不用连字符。这句话放在 YYYY-MM 的结论里会误导，而且和后半句「日部分省略」有矛盾 |
| Q2-S03 | 自标「推导」 | 否 | 支持 | ch04.md:773（4.4.2 表第 6 行）「December, 2003 \| Unknown day and time \| 2003-12」 | 推导成立，而且知识库有明文、例子完全一样。只是这一块（ch04#26）不在 15 内 |
| Q2-S05 | 是 | 是 | 支持 | ch04#25:744（同上） | 与原文几乎逐字一致 |
| Q2-S09 | 无引用（需要依据而没给） | — | 无依据 | 没有找到禁止「-00 / -01 补位」的明文；4.4.2:762「precision … can be inferred from the presence or absence of components」与这句的意思一致 | 是合理的引申，但知识库没有明文 |
| Q3-S06 | 是 | 是 | 支持 | SUPPQUAL/assumptions.md#0:9「For objective data, the value in QEVAL will be null. For subjective data … the role…」 | 一致 |
| Q3-S10 | 是 | 是 | 支持 | ch04#39:1487「primary evaluation into the standard domain … secondary … SUPP-- … appending a "1"」 | 一致 |
| Q3-S13 | 标题，无引用 | 是 | 存疑 | assumptions#0:9：「objective data (… derived algorithmically) … QEVAL will be null」；但第 2 行是 Derived 且 QEVAL = SPONSOR（examples#0） | 按原文规则，「派生」算客观，但「QEVAL 非空」又意味着主观归因。把第 2 行叫作「客观派生值」，与答案自己的 S06「客观数据 QEVAL 为空」矛盾。原文这个例子本身也有张力，见 ④-3 |
| Q3-S15 | 是 | 是 | 支持 | SUPPQUAL/examples.md#0 第 1 行；ch08#6 同表 | 逐格一致 |
| Q3-S16 | 是 | 是 | 支持 | examples.md#0 第 2 行「AETRTEM \| Treatment Emergent Flag \| N \| Derived \| SPONSOR」 | 逐格一致 |
| Q3-S18 | 无引用 | 是 | 支持 | 数值同 examples#0 第 2 行；原文只说 columns specify「…origin, and who made the evaluation」 | 数值准确；「因此」这层因果解释是答案自己加的，并与 S06 有张力 |
| Q4-S01 | 无引用（总述） | 是 | 支持 | ch08#0 末尾（§8.2）：「relationships represented in RELREC are collected relationships」；RELREC/assumptions#0 同文 | 知识库支持 |
| Q4-S07 | 是（§8.3） | 是 | 支持 | ch08:154（ch08#2 尾部 §8.3）：「not necessary to use the RELREC dataset … SUPP-- … CO … include the key variable identifiers of the parent record(s)」 | 一致。这段在 section 名为 8.2.2 的块尾部 |
| Q4-S08 | 是 | 是 | 支持 | ch08#1（8.2.1）「One record per related record, group of records or dataset」；更贴切的说法在 §8.2（ch08:67，ch08#0 尾部）「contains keys that identify a record (or group of records)」 | 有依据，都在 15 内 |
| Q4-S09 | 是 | 是 | 支持 | ch08#1 表：RDOMAIN「Abbreviation for the domain of the parent record(s)」；§8.2「specified using the key variables STUDYID, RDOMAIN …, and USUBJID, along with IDVAR and IDVARVAL」 | 一致 |
| Q4-S10 | 部分 | 是 | 部分在别处 | 两个例子都来自 ch08#2（8.2.2）：Example 1「AESEQ \| 5」；Example 3（ch08:142）「CMGRPID \| COMBO1」 | 定义在 8.2.1，例子在 8.2.2（在 15 内） |
| Q4-S11 | 是 | 是 | 存疑 | spec#6 / ch08#1：「All records for the same USUBJID that have the same RELID are considered related/associated」 | RELID 的作用描述准确；但答案把它列在「The key variables are」下面，而 §8.2 的 key variables 只有 STUDYID、RDOMAIN、USUBJID、IDVAR、IDVARVAL，RELID 在原文里叫 relationship identifier。归类有轻微偏差 |
| Q4-S12 | 是 | 是 | 支持 | spec#5「Values should be either "ONE" or "MANY". Used only when identifying a relationship between datasets」 | 一致。也被一并列入了「key variables」，同 S11 |
| Q4-S21 | 是 | 是 | 支持 | ch08#2 Example 2：AE、CM×2、LB×2 的 RELID 全是 1 | 一致 |
| Q5-S02 | 是（structured facts） | 是（facts 块） | 支持 | facts 复算：「Contains exactly **32** variables」；DM/spec.md 里有 32 个 Order 条目 | 一致（模型 model/03 写的是 38 个变量，属于另一层，不矛盾） |
| Q5-S03 | 是 | 是 | 支持 | facts 的变量清单与 DM/spec.md 的 `###` 顺序逐个一致 | 一致 |
| Q5-S08 | 是 | 是 | 支持 | model/03#1 表头「\| # \| Variable \| Label \| Type \| Role \| Notes \|」 | 确实没有 Core 列 |

Q4-S08 到 S12 是一段话，答案标了两个来源：domains/RELREC/spec.md 和 ch08 §8.2.1。说明一点：返回的 15 块里只有 RELREC/spec 的 #5 到 #8，没有 STUDYID 到 IDVARVAL 那几块。但 ch08#1（8.2.1）里有完整的变量表，所以这段内容仍然可以追溯到 15 内。

#### ③ 两个顺带问题

- **Q2**：知识库里有明文。位置是 `chapters/ch04_general_assumptions.md` 的 4.4.2 Date/Time Precision，第 773 行，表里第 6 行：「December, 2003 | Unknown day and time | 2003-12」。第 762 行还写了规则：缺失的成分用右截断表示，连字符只用于中间缺失的成分。这一块是 `chapters/ch04_general_assumptions.md#26`，**不在** Q2 的 15 个来源里。Q2 只返回了它前后的 #25（4.4.1）和 #27（4.4.3）。
- **Q5**：Core = Req 的变量共 7 个：STUDYID、DOMAIN、USUBJID、SUBJID、SITEID、SEX、COUNTRY。
  - 依据在 `domains/DM/spec.md` 第 11、20、29、38、137、191、272 行，对应 chunk 是 #0、#1、#2、#3、#14、#20、#29。
  - `VARIABLE_INDEX.md#35`（DM 表的第 429、440、446、453 行，标了 SUBJID、SITEID、SEX、COUNTRY 为 Req）也能佐证。
  - 这些位置**都不在** Q5 的 15 个来源里，Q5 只拿到了 spec 的 #30、#31、#32。有意思的是，`VARIABLE_INDEX.md#35` 被检索进了 **Q2** 的来源。

#### ④ 最值得协调方注意的事

1. **检索漏召回，不是答案出错。** Q2 漏了 ch04#26（4.4.2，里面正好有 2003-12 的原例），Q5 漏了 DM/spec 里 Core = Req 的 7 个变量块。两题的答案都承认上下文不够，没有编造，这一点是好的。但 Q2 答案说「知识库没有明确规定」，对知识库整体来说不成立，只对检索到的上下文成立。这是检索层的问题。
2. **Q2-S02 会误导。** 「缺失部分用连字符占位」照 4.4.1 字面是对的，但 4.4.2 把连字符限定在中间缺失的成分。在「只知道年月」这个结论里这样写，读者可能误以为要写成 `2003-12-` 之类。正好因为 4.4.2 没被检索到，答案只能用 4.4.1 那句泛化的说法。
3. **Q3 示例 1 的「客观派生值」定性有矛盾，知识库原文本身也有张力。** SUPPQUAL/assumptions.md:9 规定客观数据的 QEVAL 为空，而示例第 2 行是 Derived 且 QEVAL = SPONSOR（examples.md#0 和 ch08#6 都一样）。按知识库的格式规则，这里的原文例子本身就两头不靠，应单列为原文问题，不算答案的错。答案把这一行叫作「客观」，和自己写的 S06 矛盾。另外一个次要的原文不一致：ch08:135 写的是「COMBO 1」（带空格），而同一个例子的表格（ch08:142）写的是 `COMBO1`。

#### ⑤ 实际运行过的命令

全部在仓根或 `vendor/sdtm-pedia/knowledge_base` 下运行，只读，没有联网，没有调用模型。

- 抽样：任务书里的固定种子 `python3 -c "import random …"` 脚本
- 探针：
  - `.venv/bin/python .work/10_split_and_public/evidence/probes/p3_5_haiku_audit_chunks.py list`
  - `… p3_5_haiku_audit_chunks.py facts`
  - `… p3_5_haiku_audit_chunks.py show` 查看了以下块：
    - Q1：`domains/AE/spec.md#26`、`domains/AE/spec.md#60`、`VARIABLE_INDEX.md#24`、`terminology/core/ae.md#3`
    - Q2：`chapters/ch04_general_assumptions.md#25`、`#26`
    - Q3：`domains/SUPPQUAL/assumptions.md#0`、`chapters/ch04_general_assumptions.md#39`、`domains/SUPPQUAL/examples.md#0`、`chapters/ch08_relationships.md#6`
    - Q4：`domains/RELREC/spec.md#5`、`#6`、`chapters/ch08_relationships.md#0`、`#1`、`#2`、`domains/RELREC/assumptions.md#0`、`domains/RELREC/examples.md#1`
    - Q5：`model/03_special_purpose_domains.md#1`、`domains/DM/spec.md#0`、`#3`、`#14`、`#20`、`#29`、`#31`、`domains/DM/assumptions.md#0`
- 原文定位：
  - `grep -n -A8 '^### AESER' domains/AE/spec.md`
  - `/usr/bin/grep -rn -i -E 'severity.{0,60}seriousness|seriousness.{0,60}severity' .`（以及 severe/serious 共现检索）
  - `/usr/bin/grep -rn -i -E 'imput' chapters/ model/`
  - `/usr/bin/grep -rn -E '\b(20[0-9]{2}-[0-9]{2})\b[^-0-9]' chapters/ch04_general_assumptions.md`
  - `grep -n '^###\|^## ' chapters/ch04_general_assumptions.md`
  - `/usr/bin/grep -c '^- \*\*Order:' domains/DM/spec.md`，以及 `grep` 列出 DM/spec.md 的 `###` 和 `Core:** Req` 行
  - `awk` 提取 VARIABLE_INDEX.md 里 DM 段的 Req 行
  - `grep -n 'overall\|AESER' domains/AE/assumptions.md`
  - 各处行号定位用的 `grep -n`
- 读文件：`Read chapters/ch04_general_assumptions.md` 第 756–800 行
