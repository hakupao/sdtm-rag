> 出题人（`Explore`，模型 opus）第 1 轮回报，从它的会话记录里逐字取出，没有改动。横线之后是原文。

---

6 道题已出好并核过：每条原文和小节标题都能用固定字符串在所写文件里搜到，乙类三份变量清单与各自的 `spec.md` 一致。

```json
[
  {
    "id": "A1",
    "question": "--DUR 变量用 ISO 8601 格式表示时长时，周 (W) 可以和天、月等其他单位写在同一个值里吗?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.4.3.1 Intervals of Time and Use of Duration",
    "quotes": [
      "Both duration and duration units can be provided in the single --DUR variable, in accordance with the ISO 8601 standard. The values provided in --DUR should follow 1 of the following ISO 8601 duration formats:",
      "`PnYnMnDTnHnMnS` *- or -* `PnW`",
      "Note that weeks cannot be mixed with any other date/time components such as days or months in duration expressions."
    ],
    "answer": "不可以。--DUR 的值只能用 PnYnMnDTnHnMnS 或 PnW 两种格式之一，周不能与天、月等其他日期/时间成分混用。"
  },
  {
    "id": "A2",
    "question": "观察日期早于 RFSTDTC 时，--DY 变量怎么计算? 有没有研究第 0 天?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.4.4 Use of the Study Day Variables",
    "quotes": [
      "Dates prior to RFSTDTC are decreased by 1, with the date preceding RFSTDTC designated as study day -1 (there is no study day 0).",
      "--DY = (date portion of --DTC) - (date portion of RFSTDTC) if --DTC precedes RFSTDTC"
    ],
    "answer": "用 --DTC 的日期部分减去 RFSTDTC 的日期部分，不加 1；RFSTDTC 的前一天是研究第 -1 天，没有研究第 0 天。"
  },
  {
    "id": "A3",
    "question": "一个研究既收集预先指定的事件或干预，又收集自由文本填报的事件或干预时，--OCCUR 变量应该怎么填?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.7 Presence or Absence of Prespecified Interventions and Events",
    "quotes": [
      "If a study collects both prespecified interventions and events as well as free-text events and interventions, the value of --OCCUR should be \"Y\" or \"N\" for all prespecified interventions and events, and null for those reported as free text."
    ],
    "answer": "所有预先指定的干预和事件，--OCCUR 填 \"Y\" 或 \"N\"；以自由文本填报的，--OCCUR 为空值 (null)。"
  },
  {
    "id": "B1",
    "question": "Which variables are Expected (Core = Exp) in the EX domain according to SDTMIG v3.4?",
    "answer_file": "domains/EX/spec.md",
    "answer_heading": "EX — Exposure",
    "quotes": [
      "### EXDOSE",
      "### EXDOSU",
      "### EXDOSFRM",
      "### EXSTDTC",
      "### EXENDTC",
      "- **Core:** Exp"
    ],
    "answer": "EX 域中 Core = Exp 的变量共 5 个：EXDOSE、EXDOSU、EXDOSFRM、EXSTDTC、EXENDTC。",
    "domain": "EX",
    "attribute": "Core",
    "value": "Exp",
    "variables": ["EXDOSE", "EXDOSU", "EXDOSFRM", "EXSTDTC", "EXENDTC"]
  },
  {
    "id": "B2",
    "question": "Which variables are numeric (Type = Num) in the LB domain according to SDTMIG v3.4?",
    "answer_file": "domains/LB/spec.md",
    "answer_heading": "LB — Laboratory Test Results",
    "quotes": [
      "### LBSEQ",
      "### LBSTRESN",
      "### LBSTNRLO",
      "### LBSTNRHI",
      "### VISITNUM",
      "### VISITDY",
      "### TAETORD",
      "### LBDY",
      "### LBENDY",
      "### LBTPTNUM",
      "- **Type:** Num"
    ],
    "answer": "LB 域中 Type = Num 的变量共 10 个：LBSEQ、LBSTRESN、LBSTNRLO、LBSTNRHI、VISITNUM、VISITDY、TAETORD、LBDY、LBENDY、LBTPTNUM。",
    "domain": "LB",
    "attribute": "Type",
    "value": "Num",
    "variables": ["LBSEQ", "LBSTRESN", "LBSTNRLO", "LBSTNRHI", "VISITNUM", "VISITDY", "TAETORD", "LBDY", "LBENDY", "LBTPTNUM"]
  },
  {
    "id": "B3",
    "question": "Which variables have the Timing role (Role = Timing) in the MH domain according to SDTMIG v3.4?",
    "answer_file": "domains/MH/spec.md",
    "answer_heading": "MH — Medical History",
    "quotes": [
      "### TAETORD",
      "### EPOCH",
      "### MHDTC",
      "### MHSTDTC",
      "### MHENDTC",
      "### MHDY",
      "### MHENRF",
      "### MHENRTPT",
      "### MHENTPT",
      "- **Role:** Timing"
    ],
    "answer": "MH 域中 Role = Timing 的变量共 9 个：TAETORD、EPOCH、MHDTC、MHSTDTC、MHENDTC、MHDY、MHENRF、MHENRTPT、MHENTPT。",
    "domain": "MH",
    "attribute": "Role",
    "value": "Timing",
    "variables": ["TAETORD", "EPOCH", "MHDTC", "MHSTDTC", "MHENDTC", "MHDY", "MHENRF", "MHENRTPT", "MHENTPT"]
  }
]
```

## 打开过的文件

目录前缀都是 `/var/folders/01/xh4l3p_n2q5gsdj5s3gbctxr0000gn/T/tmp.S5lLksS1rQ/`。

**出题用到的**
- `chapters/ch04_general_assumptions.md`：读了全部标题、含「--」变量的行的一部分，以及 4.2.1、4.4.3、4.4.4、4.5.1.2、4.5.3 的一部分、4.5.4 至 4.5.9。没有通读全章。
- `domains/EX/spec.md`、`domains/LB/spec.md`、`domains/MH/spec.md`：用命令逐个变量提取了序号、Type、Role、Core。

**看过但没有用来出题的**
- `domains/VS/spec.md`、`domains/AE/spec.md`：同样提取了变量属性。
- `domains/DS/spec.md`、`domains/SE/spec.md`、`domains/TA/spec.md`、`domains/SV/spec.md`、`domains/CM/spec.md`：只统计了各属性取值的个数。

**只做过全文搜索的**
- 为了查同一条规定有没有在别处重复或矛盾，我对整个目录做过几次递归搜索。因此其余文件（包括 `model/`、`terminology/`、各域的 `assumptions.md` 和 `examples.md`、几个索引文件）都被扫描过，但我只看到了命中的行。

## 说明和拿不准的地方

1. **标题写法**：`answer_heading` 去掉了行首的 `#`，其余照抄。乙类的答案散在多个变量小节里，所以填的是文件的一级标题。
2. **乙类原文不连续**：每个变量的标题行和它的属性行在文件里不相邻。属性行在 `quotes` 里只列一次，它在文件中的出现次数是 EX 5 次、LB 10 次、MH 9 次，与变量个数相等。
3. **`variables` 的含义**：我理解为符合筛选条件的全部变量，不是该域的所有变量。
4. **A3 与 AE 域**：`model/01_concepts_and_terms.md` 写明 AE 域不能用 --OCCUR。A3 问的是第 4 章的通用规定，两者不矛盾；如果要更严谨，可以在题面加上「AE 域除外」。
5. **目录外的文件**：有一次搜索输出过长，运行环境自动把它存到了目录外。这不是我主动写的，我也没有打开它。
