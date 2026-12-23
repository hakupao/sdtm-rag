> 出题人（`Explore`，模型 opus）第 5 轮回报，从它的会话记录里逐字取出，没有改动。横线之后是原文。

---

新增的 3 道甲类题如下。每条原文都用固定字符串核过，在第 4 章文件里各命中 1 处；三道题的 ### 小节（4.5.3、4.3.6、4.5.9）彼此不同，也不与 A1 到 A12 的相同。

```json
[
  {
    "id": "A13",
    "question": "检查名称的完整描述超过 40 个字符时，--TEST 变量应该怎么填? 完整描述写在哪里?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.3.1 Test Name (--TEST) Greater than 40 Characters",
    "quotes": [
      "Therefore, sponsors have the choice to either insert the first 40 characters or a text string abbreviated to 40 characters in --TEST.",
      "- If the annotated CRF contains the full text, provide a reference to the aCRF page containing the full test description in the Define-XML document origin definition for --TEST.",
      "- If the annotated CRF does not specify the full text, then the full text should be documented in the Define-XML document and/or other submission materials (e.g., the clinical study data reviewer's guide)."
    ],
    "answer": "--TEST 填前 40 个字符，或填缩写到 40 个字符的文本。完整描述放在研究元数据里：aCRF 有全文的，在 Define-XML 里 --TEST 的来源定义中引用 aCRF 页；aCRF 没有全文的，把全文写进 Define-XML 和/或其他递交材料（如临床研究数据审阅者指南）。"
  },
  {
    "id": "A14",
    "question": "Interventions 或 Events 域的原文主题变量 (如 --TERM) 为了便于编码做了修改，修改后的文本存在哪个变量里? 词典编码后的文本又存在哪个变量里?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.3.6 Storing Topic Variables for General Domain Models",
    "quotes": [
      "If the verbatim topic variable in an Interventions or Event domain is modified to facilitate coding, the modified text is stored in --MODIFY.",
      "In most cases—other than Physical Examination (PE)—the dictionary-coded text is derived into --DECOD."
    ],
    "answer": "修改后的文本存在 --MODIFY 里；词典编码后的文本一般存在 --DECOD 里。"
  },
  {
    "id": "A15",
    "question": "--LOBXFL 和 --BLFL 变量标记的基线有什么区别?",
    "answer_file": "chapters/ch04_general_assumptions.md",
    "answer_heading": "4.5.9 Baseline Values",
    "quotes": [
      "| --LOBXFL | SDTM Findings | Expected or Permissible | Last non-missing value prior to RFXSTDTC (operationally derived) | Consistent pre-treatment reference value baseline for use across all studies and sponsors |",
      "| --BLFL | SDTM Findings | Permissible (formerly Expected in some domains) | A baseline defined by the sponsor (could be derived in the same manner as --LOBXFL or ABLFL, but is not required to be) | Any sponsor-defined baseline use |"
    ],
    "answer": "--LOBXFL 标记 RFXSTDTC 之前最后一个非缺失值，定义在所有研究和申办方之间统一；--BLFL 标记申办方自己定义的基线，推导方法可以与 --LOBXFL 相同，但不要求相同。"
  }
]
```

## 打开过的文件

目录前缀是 `/var/folders/01/xh4l3p_n2q5gsdj5s3gbctxr0000gn/T/tmp.S5lLksS1rQ/`。

- `chapters/ch04_general_assumptions.md`：这一轮没有新读小节，只核对了原文。4.5.3.1 和 4.5.9 是第一轮读的，4.3.6 是第三轮读的。
- `domains/VS/spec.md`：看了 VSLOBXFL 和 VSBLFL 的说明。
- 为了查重复或矛盾，又搜索了 `chapters/`、`model/` 和 `domains/`，只看到命中的行。这一轮没有搜索 `terminology/` 和索引文件。

## 说明和拿不准的地方

1. **三道题在别处都有部分相同的内容**，与第 4 章没有矛盾。如果要求答案只有一个出处，这几处要留意：
   - A13：`domains/QS/assumptions.md`、`domains/FT/assumptions.md`、`domains/RS/assumptions.md` 也讲了 --TEST 超过 40 个字符的处理，但只提缩写，没有提「直接取前 40 个字符」。
   - A14：`domains/CM/spec.md`（CMMODIFY）和 `domains/MH/assumptions.md`（MHMODIFY）有针对具体域的同样规定。
   - A15：--LOBXFL 的定义在很多域的 `spec.md` 里都有；与 --BLFL 的对照表我只在 4.5.9 看到。
2. **A13 有例外**：同一小节写明，IE 和 TI 域的 IETEST 不受 40 个字符限制，上限是 200 个字符。题面问的是通用规定，没有涉及这个例外。
3. **A14 有例外**：PE 域被修改的是 PEORRES，词典编码后的文本放在 PESTRESC。PE 不属于 Interventions 或 Events，题面已经把它排除在外。
4. **A15 的原文是表格行**：两条都是 4.5.9 对照表里完整的一行，含竖线，照抄未改。
5. **前四轮的 15 道题不变**，没有需要更正的地方。
