> 出题人（`Explore`，模型 opus）第 3 轮回报，从它的会话记录里逐字取出，没有改动。横线之后是原文。

---

新增的 3 道甲类题如下。每条原文都用固定字符串核过，在第 4 章文件里各命中 1 处；三道题的 ### 小节（4.2.8、4.3.5、4.4.10）彼此不同，也不与 A1 到 A6 的（4.4.3、4.4.4、4.5.7、4.1.7、4.4.7、4.5.1）相同。

```json
[
  {
    "id": "A7",
    "question": "Findings 类数据集里，同一个检查报告了多个 --ORRES 结果值时，应该怎么提交?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.2.8.2 Multiple Values for a Findings Result Variable",
    "quotes": [
      "If multiple result values (--ORRES) are reported for a test in a Findings class dataset, multiple records should be submitted for that --TESTCD."
    ],
    "answer": "应为该 --TESTCD 提交多条记录。"
  },
  {
    "id": "A8",
    "question": "用多轴词典给事件编码时，--BODSYS 变量应该填哪个系统器官分类 (SOC)? 一定是主 SOC 吗?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.3.5 Storing Controlled Terminology for Synonym Qualifier Variables",
    "quotes": [
      "If a dictionary is multi-axial, the value in --BODSYS should represent the system organ class (SOC) used for the sponsor's analysis and summary tables, which may not necessarily be the primary SOC.",
      "Populate --SOC with the dictionary-derived primary SOC.",
      "In cases where the primary SOC was used for analysis, --BODSYS and --SOC are the same."
    ],
    "answer": "--BODSYS 填申办方的分析和汇总表所用的 SOC，不一定是主 SOC；主 SOC 填在 --SOC 里。如果分析用的就是主 SOC，两者的值相同。"
  },
  {
    "id": "A9",
    "question": "在 SDTMIG 的域里表示时间点时，可以只用 --TPT 变量而不用 --TPTNUM 吗?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.4.10 Representing Time Points",
    "quotes": [
      "When time points are represented in SDTMIG domains, both --TPT and --TPTNUM must be used."
    ],
    "answer": "不可以。表示时间点时，--TPT 和 --TPTNUM 两个变量必须都用。"
  }
]
```

## 打开过的文件

目录前缀是 `/var/folders/01/xh4l3p_n2q5gsdj5s3gbctxr0000gn/T/tmp.S5lLksS1rQ/`。

- `chapters/ch04_general_assumptions.md`：这一轮读了 4.2.6、4.2.8 的前半部分、4.3 全部，以及 4.4.10 的后半部分。
- `domains/AE/spec.md`：看了 AEBODSYS 和 AESOC 两个变量。
- `domains/MH/spec.md`：看了 MHBODSYS 一个变量。
- 为了查重复或矛盾，又搜索了 `chapters/`、`model/` 和 `domains/`，只看到命中的行。这一轮没有搜索 `terminology/` 和索引文件。

## 说明和拿不准的地方

1. **A8 在别处也能找到答案**：`domains/AE/spec.md`（AEBODSYS、AESOC）和 `domains/MH/spec.md`（MHBODSYS）有同样的规定，内容与第 4 章一致，只是针对具体的域。如果要求答案只有一个出处，这道题要留意。
2. **A8 的三条原文在同一行**：它们都是第 682 行里的连续片段。A9 的原文也是第 1113 行开头的一段，不是整行。
3. **A7 与 "MULTIPLE" 的填法不同**：同一节的 4.2.8.3 规定，非结果类限定变量有多个值时填 "MULTIPLE"，并把各个值放进 SUPP--。A7 问的是结果变量 --ORRES，不适用那条，题面里的变量名不能省。
4. **前两轮的 9 道题不变**，没有需要更正的地方。
