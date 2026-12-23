> 出题人（`Explore`，模型 opus）第 2 轮回报，从它的会话记录里逐字取出，没有改动。横线之后是原文。

---

新增的 3 道甲类题如下。每条原文都用固定字符串核过，在第 4 章文件里都是完整的一行；三道题的 ### 小节（4.1.7、4.4.7、4.5.1）彼此不同，也不与 A1、A2、A3 的（4.4.3、4.4.4、4.5.7）相同。

```json
[
  {
    "id": "A4",
    "question": "一个域拆分成多个数据集后，--SEQ 变量的唯一性有什么要求?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.1.7 Splitting Domains",
    "quotes": [
      "3. --SEQ must be unique within USUBJID for all records across all the split datasets. If there are 1000 records for a USUBJID across the separate datasets, all 1000 records need unique values for --SEQ."
    ],
    "answer": "同一个 USUBJID 的所有记录，--SEQ 在全部拆分数据集里合起来必须唯一，不能只在单个拆分数据集里唯一。例如某受试者在各数据集里共有 1000 条记录，这 1000 条的 --SEQ 都要互不相同。"
  },
  {
    "id": "A5",
    "question": "参照时间点就是收集或评估日期时，--ENRTPT 变量可以填哪些值? 能不能填 \"AFTER\"?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "--STRTPT, --STTPT, --ENRTPT, and --ENTPT",
    "quotes": [
      "Allowable values for --STRTPT and --ENRTPT are as follows.",
      "If the reference time point corresponds to the date of collection or assessment:",
      "- End values: An observation can end BEFORE that time point, can end COINCIDENT with that time point, can be known that it did not end but was ONGOING, or it can be UNKNOWN when it ended or if it was ongoing.",
      "- AFTER is not a valid value in this case because it would represent an event after the date of collection."
    ],
    "answer": "可以填 BEFORE、COINCIDENT、ONGOING 或 UNKNOWN。不能填 AFTER，因为那表示收集日期之后才发生的事件。"
  },
  {
    "id": "A6",
    "question": "用一条记录表示一组检查都没有做时，--TESTCD 变量应该填什么?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.1.2 Tests Not Done",
    "quotes": [
      "If a single record is used to represent a group of tests were not done:",
      "- --TESTCD should be --ALL",
      "- LBTESTCD would be \"LBALL\""
    ],
    "answer": "--TESTCD 填 \"--ALL\"，其中 -- 换成域前缀，例如 LB 域填 \"LBALL\"。"
  }
]
```

## 打开过的文件

目录前缀是 `/var/folders/01/xh4l3p_n2q5gsdj5s3gbctxr0000gn/T/tmp.S5lLksS1rQ/`。

- `chapters/ch04_general_assumptions.md`：这一轮读了 4.1.7 的正文、4.2.7.4、4.4.7 和 4.4.10 的前半部分。4.5.1.2 是上一轮读的。
- 为了查重复或矛盾，又对整个目录做了几次搜索。`chapters/`、`model/`、`domains/`、`terminology/` 和几个索引文件都被扫描过，我只看到命中的行。

## 说明和拿不准的地方

1. **A4 在别处也有类似规定**：`domains/FA/assumptions.md` 对 FASEQ 写了同样的要求。它与第 4 章一致，但只针对 FA 域，通用规定的出处仍是 4.1.7。
2. **A5 的小节没有编号**：答案在 4.4.7（Use of Relative Timing Variables）下面的一个 #### 小节里，原文标题本身没有编号。用这个标题搜索会命中 3 行，对应的标题是第 953 行；另外两行是正文里的一句和后面 "Examples of …" 的标题。
3. **A5 的结论只适用于题面给的情形**：参照时间点早于收集或评估日期时，原文允许填 AFTER，所以题面里的前提条件不能删。
4. **A6 的原文有语病**："a group of tests were not done" 是文件里的原样，我没有改。
5. **上一轮的 6 道题不变**，没有需要更正的地方。
