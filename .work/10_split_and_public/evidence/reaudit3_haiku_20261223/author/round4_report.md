> 出题人（`Explore`，模型 opus）第 4 轮回报，从它的会话记录里逐字取出，没有改动。横线之后是原文。

---

新增的 3 道甲类题如下。每条原文都用固定字符串核过，在第 4 章文件里各命中 1 处；三道题的 ### 小节（4.2.6、4.5.4、4.5.6）彼此不同，也不与 A1 到 A9 的（4.4.3、4.4.4、4.5.7、4.1.7、4.4.7、4.5.1、4.2.8、4.3.5、4.4.10）相同。

```json
[
  {
    "id": "A10",
    "question": "两个不同受试者的记录填了相同的 --GRPID 值，能说明这些记录属于同一组吗?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "How Grouping Variables Group Data",
    "quotes": [
      "All records in the same domain with the same --GRPID value are a group of records within USUBJID.",
      "Unlike --CAT and --SCAT, --GRPID values are not intended to have any meaning across subjects and are usually assigned during or after data collection."
    ],
    "answer": "不能。--GRPID 只在同一个域、同一个 USUBJID 内把记录归为一组，它的值不用来表示跨受试者的含义；跨受试者有含义的是 --CAT 和 --SCAT。"
  },
  {
    "id": "A11",
    "question": "Interventions 和 Events 观察类没有 --EVAL 变量，这两类数据默认视为来自谁?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.4 Evaluators in the Interventions and Events Observation Classes",
    "quotes": [
      "For the Interventions and Events observation classes, which do not include the --EVAL variable, all data are assumed to be attributed to the principal investigator."
    ],
    "answer": "默认全部视为来自主要研究者 (principal investigator)。"
  },
  {
    "id": "A12",
    "question": "在 Events 和 Interventions 域里，预先指定的项目其 --OCCUR 填了 \"Y\" 或 \"N\"，又收集了填这个值的原因，原因应该放在哪个变量里? 是 --REASND 吗?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.6 Supplemental Reason Variables",
    "quotes": [
      "The SDTM general observation classes include the --REASND variable to submit the reason a response is not present (a result in a findings class or an --OCCUR value in an events or interventions variable).",
      "For Events and Interventions domains where prespecified occurrences have a reason for the \"Y\" or \"N\" value of --OCCUR, the reason can be represented with the variable --REASOC."
    ],
    "answer": "可以放在 --REASOC 里，不是 --REASND。--REASND 用来说明为什么没有应答，例如 --OCCUR 没有值的原因。"
  }
]
```

## 打开过的文件

目录前缀是 `/var/folders/01/xh4l3p_n2q5gsdj5s3gbctxr0000gn/T/tmp.S5lLksS1rQ/`。

- `chapters/ch04_general_assumptions.md`：这一轮没有新读小节，只核对了原文。4.5.4 和 4.5.6 是第一轮读的，4.2.6 是第三轮读的。
- `chapters/ch08_relationships.md`：读了第 28 行和第 34 行，都是讲 --GRPID 的。
- 为了查重复或矛盾，又搜索了 `chapters/`、`model/` 和 `domains/`，只看到命中的行。这一轮没有搜索 `terminology/` 和索引文件。

## 说明和拿不准的地方

1. **A10 在别处也能找到答案**：`chapters/ch08_relationships.md` 的 8.1 节写明 --GRPID 跨受试者、跨域都没有固有含义，与第 4 章一致。如果要求答案只有一个出处，这道题要留意。
2. **A10 的小节没有编号**：它是 4.2.6（Grouping Variables and Categorization）下面的一个 #### 小节，标题照抄，去掉了行首的 `#`。
3. **A12 不适用于 AE 域**：`model/02_observation_classes.md` 注明 --REASOC 不用于 AE 域，`model/01_concepts_and_terms.md` 也写明 AE 域不能用 --OCCUR。如果要更严谨，可以在题面加上「AE 域除外」。
4. **A12 与 A3 都涉及 --OCCUR**：A3 问的是 --OCCUR 怎么填，A12 问的是原因放在哪个变量，答案和小节都不同。
5. **原文都是行内片段**：A10 的两条在第 369 行，A11 在第 1483 行，A12 的两条在第 1510 行，都不是整行。
6. **前三轮的 12 道题不变**，没有需要更正的地方。
