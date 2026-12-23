## 1. 两条闸与逐题比较 (run_eval, 新库每一趟对旧库每一趟)

- cdisc priv old_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc priv old_r2: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc priv new_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc priv new_r2: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
  - new_r1 对 old_r1: 降 [] 升 []
  - new_r1 对 old_r2: 降 [] 升 []
  - new_r2 对 old_r1: 降 [] 升 []
  - new_r2 对 old_r2: 降 [] 升 []
  - 旧库自身两趟不同的题数 0
- cdisc pub old_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc pub old_r2: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc pub new_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc pub new_r2: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
  - new_r1 对 old_r1: 降 [] 升 []
  - new_r1 对 old_r2: 降 [] 升 []
  - new_r2 对 old_r1: 降 [] 升 []
  - new_r2 对 old_r2: 降 [] 升 []
  - 旧库自身两趟不同的题数 0
- study priv old_r1: n=51 平均 0.8824 满分 45 非满分 6
- study priv old_r2: n=51 平均 0.8824 满分 45 非满分 6
- study priv new_r1: n=51 平均 0.8824 满分 45 非满分 6
- study priv new_r2: n=51 平均 0.8627 满分 44 非满分 7
  - new_r1 对 old_r1: 降 0 升 0
  - new_r1 对 old_r2: 降 0 升 0
  - new_r2 对 old_r1: 降 1 升 0
  - new_r2 对 old_r2: 降 1 升 0
  - 旧库自身两趟不同的题数 0
- cdisc priv old_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc priv old_r2: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
- cdisc priv ctl_r1: n=140 平均 0.9917 满分 138 非满分 {'q38': 0.3333, 'q126': 0.5}
  - ctl_r1 对 old_r1: 降 [] 升 []
  - ctl_r1 对 old_r2: 降 [] 升 []
  - 旧库自身两趟不同的题数 0

补跑 (J2 在 study 上有 1 题下降之后, 只作说明): 各趟满分题数
- study priv old: r1 45/51, r2 45/51, r3 44/51, r4 45/51
- study priv new: r1 45/51, r2 44/51, r3 45/51, r4 45/51
- study priv ctl: r3 45/51, r4 45/51
- CDISC 变量索引还原库 (只跑一趟): 非满分 {'q38': 0.3333, 'q126': 0.5}

## 2. 留出题 (heldout_gaps.check)

- priv v1 old: control 5/6, f1 20/20, f2 13/13
- priv v1 new: control 5/6, f1 20/20, f2 13/13
- priv v1 ctl: control 5/6, f1 20/20, f2 13/13
- priv v1 rev: control 5/6, f1 20/20, f2 13/13
- priv v2 old: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10
- priv v2 new: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10
- priv v2 ctl: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10
- priv v2 rev: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10
- pub v1 old: control 5/6, f1 20/20, f2 13/13
- pub v1 new: control 5/6, f1 20/20, f2 13/13
- pub v2 old: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10
- pub v2 new: v2_f1_ch04 10/10, v2_f2 10/10, v2_no_table 8/8, v2_usage_not_ch04 10/10

## 3. 名次变化 (同进程成对比较)

| 档 | 方式 | 题集 | 题数 | top5 变 (新 / 重建) | top15 变 (新 / 重建) | top15 有进出 (新 / 重建) | 指标降 (新) |
|---|---|---|---|---|---|---|---|
| priv | ann1 | cdisc | 140 | 18 / 4 | 58 / 21 | 20 / 11 | 无 |
| priv | ann1 | heldout | 77 | 7 / 2 | 32 / 16 | 11 / 7 | 无 |
| priv | ann1 | study | 51 | 3 / 2 | 7 / 6 | 5 / 3 | 无 |
| priv | ann2 | cdisc | 140 | 18 / 4 | 58 / 21 | 20 / 11 | 无 |
| priv | ann2 | heldout | 77 | 7 / 2 | 32 / 17 | 11 / 8 | 无 |
| priv | ann3 | cdisc | 140 | 18 / 4 | 58 / 21 | 20 / 11 | 无 |
| priv | ann3 | heldout | 77 | 7 / 2 | 32 / 16 | 11 / 7 | 无 |
| priv | exact | cdisc | 140 | 16 / 4 | 52 / 15 | 15 / 6 | 无 |
| priv | exact | heldout | 77 | 5 / 0 | 28 / 9 | 7 / 2 | 无 |
| priv | exact | study | 51 | 0 / 0 | 0 / 0 | 0 / 0 | 无 |
| pub | ann1 | cdisc | 140 | 18 / 4 | 58 / 20 | 20 / 10 | 无 |
| pub | ann1 | heldout | 77 | 6 / 2 | 33 / 16 | 12 / 7 | 无 |
| pub | ann2 | cdisc | 140 | 18 / 4 | 58 / 20 | 20 / 10 | 无 |
| pub | ann2 | heldout | 77 | 6 / 2 | 32 / 16 | 12 / 7 | 无 |
| pub | ann3 | cdisc | 140 | 18 / 4 | 58 / 21 | 20 / 11 | 无 |
| pub | ann3 | heldout | 77 | 6 / 2 | 33 / 16 | 12 / 7 | 无 |
| pub | exact | cdisc | 140 | 16 / 4 | 51 / 15 | 14 / 6 | 无 |
| pub | exact | heldout | 77 | 6 / 0 | 28 / 9 | 8 / 2 | 无 |

预登记口径「与知识库改动有关」(精确检索里新对旧有变化, 而重建没有同样的变化):

- priv cdisc: top5 15 题, top15 47 题
- priv heldout: top5 5 题, top15 25 题
- pub cdisc: top5 15 题, top15 45 题
- pub heldout: top5 6 题, top15 25 题

### priv / exact / cdisc: 逐题

- q21: 第 13 位起不同; top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
- q08: 第 15 位起不同; top15 进 domains/EC/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- q12: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- q38: 第 1 位起不同; top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/CE/spec.md#1 [规格·重建也这样]
- q39: 第 3 位起不同; top5 进 domains/CP/spec.md#65 [规格]; top5 进 domains/SS/spec.md#25 [规格]; top5 出 domains/DA/spec.md#30 [规格]; top5 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/FT/spec.md#41 [规格·重建也这样]; top15 进 domains/GF/spec.md#60 [规格]; top15 出 domains/DA/spec.md#30 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/SC/spec.md#27 [规格·重建也这样]
- q40: 第 3 位起不同; top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
- s04: 第 4 位起不同; 只换名次
- s05: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
- q58: 第 3 位起不同; 只换名次
- q62: 第 4 位起不同; 只换名次
- q65: 第 15 位起不同; top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
- q68: 第 4 位起不同; top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
- q71: 第 10 位起不同; top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
- q72: 第 15 位起不同; top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
- q76: 第 11 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q84: 第 9 位起不同; top15 进 domains/PR/spec.md#48 [规格]; top15 出 domains/SU/spec.md#40 [规格]
- q85: 第 7 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
- q95: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
- q98: 第 4 位起不同; 只换名次
- q99: 第 5 位起不同; top5 进 domains/QS/assumptions.md#1 [假设]; top5 出 domains/RS/assumptions.md#15 [假设·重建也这样]
- q103: 第 15 位起不同 (与重建完全相同); top15 进 chapters/ch02_fundamentals.md#5 [章节·重建也这样]; top15 出 domains/TU/spec.md#27 [规格·重建也这样]
- q105: 第 4 位起不同 (与重建完全相同); 只换名次
- q108: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
- q109: 第 4 位起不同; top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
- q110: 第 5 位起不同; top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
- q111: 第 3 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
- q125: 第 5 位起不同; top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]

### priv / ann1 / cdisc: 逐题

- q05: 第 12 位起不同 (与重建完全相同); top15 进 domains/OE/examples.md#0 [示例·重建也这样]; top15 出 terminology/supplementary/supplementary_part4.md#0 [术语·重建也这样]
- q21: 第 13 位起不同; top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
- q08: 第 15 位起不同; top15 进 domains/EC/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- q12: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- q38: 第 1 位起不同; top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/CE/spec.md#1 [规格·重建也这样]
- q39: 第 3 位起不同; top5 进 domains/CP/spec.md#65 [规格]; top5 进 domains/SS/spec.md#25 [规格]; top5 出 domains/DA/spec.md#30 [规格]; top5 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/FT/spec.md#41 [规格·重建也这样]; top15 进 domains/GF/spec.md#60 [规格]; top15 出 domains/DA/spec.md#30 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/SC/spec.md#27 [规格·重建也这样]
- q40: 第 3 位起不同; top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
- q44: 第 10 位起不同 (与重建完全相同); top15 进 domains/VS/spec.md#31 [规格·重建也这样]; top15 出 terminology/core/vs.md#1 [术语·重建也这样]
- s04: 第 4 位起不同; 只换名次
- s05: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
- q58: 第 3 位起不同; 只换名次
- q62: 第 4 位起不同; 只换名次
- q65: 第 15 位起不同; top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
- q68: 第 4 位起不同; top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
- q71: 第 10 位起不同; top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
- q72: 第 15 位起不同; top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
- q76: 第 11 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q78 (重点: 通用用法): 第 7 位起不同; top15 进 domains/FT/assumptions.md#9 [假设]; top15 出 domains/QS/assumptions.md#7 [假设·重建也这样]
- q84: 第 9 位起不同; top15 进 domains/PR/spec.md#48 [规格]; top15 出 domains/SU/spec.md#40 [规格]
- q85: 第 7 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
- q90: 第 5 位起不同; top5 进 domains/EX/spec.md#37 [规格]; top5 出 VARIABLE_INDEX.md#179 [变量索引·CT 行]
- q95: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
- q98: 第 4 位起不同; 只换名次
- q99: 第 5 位起不同; top5 进 domains/QS/assumptions.md#1 [假设]; top5 出 domains/RS/assumptions.md#15 [假设·重建也这样]
- q103: 第 15 位起不同 (与重建完全相同); top15 进 chapters/ch02_fundamentals.md#5 [章节·重建也这样]; top15 出 domains/TU/spec.md#27 [规格·重建也这样]
- q105: 第 4 位起不同 (与重建完全相同); 只换名次
- q108: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
- q109: 第 4 位起不同; top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
- q110: 第 5 位起不同; top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
- q111: 第 3 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
- q120: 第 4 位起不同; top5 进 model/01_concepts_and_terms.md#5 [模型]; top5 出 model/06_relationship_datasets.md#3 [模型]; top15 进 domains/SS/assumptions.md#2 [假设]; top15 进 model/01_concepts_and_terms.md#2 [模型]; top15 出 VARIABLE_INDEX.md#33 [变量索引·域表块·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q125: 第 5 位起不同; top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]
- q135 (重点: 按属性): 第 12 位起不同; top15 进 model/01_concepts_and_terms.md#4 [模型]; top15 出 domains/SUPPQUAL/assumptions.md#0 [假设]

### priv / exact / heldout: 逐题

- h1_04 (重点: 通用用法): 第 5 位起不同; top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
- h1_08 (重点: 通用用法): 第 5 位起不同; top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
- h1_20 (重点: 通用用法): 第 6 位起不同; top15 进 domains/CE/spec.md#2 [规格·重建也这样]; top15 进 domains/GF/spec.md#2 [规格]; top15 进 domains/IE/spec.md#2 [规格·重建也这样]; top15 进 domains/MB/spec.md#2 [规格]; top15 出 domains/CV/spec.md#2 [规格]; top15 出 domains/OE/spec.md#2 [规格·重建也这样]; top15 出 domains/PC/spec.md#2 [规格·重建也这样]; top15 出 domains/PR/spec.md#2 [规格·重建也这样]
- A01 (重点: 通用用法): 第 5 位起不同; top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
- A02 (重点: 通用用法): 第 8 位起不同; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/FT/spec.md#41 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/MI/spec.md#40 [规格·重建也这样]
- B01 (重点: 通用用法): 第 3 位起不同; top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MI/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]
- C03 (重点: 按属性): 第 15 位起不同; top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- C10 (重点: 按属性): 第 5 位起不同; top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
- D05: 第 10 位起不同; top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]

### priv / ann1 / heldout: 逐题

- h1_04 (重点: 通用用法): 第 5 位起不同; top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
- h1_08 (重点: 通用用法): 第 5 位起不同; top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
- h1_19 (重点: 通用用法): 第 4 位起不同 (与重建完全相同); top5 进 chapters/ch03_submitting_data.md#1 [章节·重建也这样]; top5 出 domains/DA/spec.md#2 [规格·重建也这样]; top15 进 domains/EC/spec.md#2 [规格·重建也这样]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- h1_20 (重点: 通用用法): 第 6 位起不同; top15 进 domains/IE/spec.md#2 [规格·重建也这样]; top15 进 domains/NV/spec.md#2 [规格]; top15 进 domains/OE/spec.md#2 [规格·重建也这样]; top15 进 domains/RE/spec.md#2 [规格·重建也这样]; top15 出 domains/AG/spec.md#2 [规格·重建也这样]; top15 出 domains/CV/spec.md#2 [规格·重建也这样]; top15 出 domains/MB/spec.md#2 [规格·重建也这样]; top15 出 domains/PC/spec.md#2 [规格·重建也这样]
- h2_01 (重点: 按属性): 第 7 位起不同 (与重建完全相同); top15 进 domains/MH/assumptions.md#1 [假设·重建也这样]; top15 出 chapters/ch04_general_assumptions.md#4 [章节·重建也这样]
- h2_02 (重点: 按属性): 第 13 位起不同 (与重建完全相同); top15 进 domains/CO/assumptions.md#5 [假设·重建也这样]; top15 出 domains/PR/spec.md#9 [规格·重建也这样]
- h2_09 (重点: 按属性): 第 14 位起不同; top15 进 domains/VS/spec.md#31 [规格·重建也这样]; top15 出 domains/VS/spec.md#8 [规格·重建也这样]
- A01 (重点: 通用用法): 第 5 位起不同; top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
- A02 (重点: 通用用法): 第 8 位起不同; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/FT/spec.md#41 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/MI/spec.md#40 [规格·重建也这样]
- A06 (重点: 通用用法): 第 4 位起不同; top5 进 model/02_observation_classes.md#4 [模型]; top5 出 chapters/ch02_fundamentals.md#7 [章节]
- B01 (重点: 通用用法): 第 3 位起不同; top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MI/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]
- C03 (重点: 按属性): 第 15 位起不同; top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- C10 (重点: 按属性): 第 5 位起不同; top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
- D05: 第 10 位起不同; top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]

### pub / exact / cdisc: 逐题

- q21: 第 13 位起不同; top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
- q08: 第 15 位起不同; top15 进 domains/MS/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- q12: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- q38: 第 1 位起不同; top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/CE/spec.md#1 [规格·重建也这样]
- q39: 第 1 位起不同; top5 进 domains/CV/spec.md#45 [规格]; top5 进 domains/IE/spec.md#21 [规格]; top5 出 domains/DA/spec.md#30 [规格]; top5 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 进 domains/BS/spec.md#38 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/IE/spec.md#21 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 出 domains/SS/spec.md#25 [规格·重建也这样]
- q40: 第 3 位起不同; top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
- s04: 第 4 位起不同; 只换名次
- s05: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
- q58: 第 3 位起不同; 只换名次
- q62: 第 4 位起不同; 只换名次
- q65: 第 15 位起不同; top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
- q68: 第 4 位起不同; top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
- q71: 第 10 位起不同; top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
- q72: 第 15 位起不同; top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
- q76: 第 11 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q84: 第 9 位起不同; top15 进 domains/PR/spec.md#48 [规格]; top15 出 domains/SU/spec.md#40 [规格]
- q85: 第 7 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
- q95: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
- q98: 第 4 位起不同; 只换名次
- q99: 第 5 位起不同; top5 进 domains/QS/assumptions.md#1 [假设]; top5 出 domains/RS/assumptions.md#15 [假设·重建也这样]
- q108: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
- q109: 第 4 位起不同; top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
- q110: 第 5 位起不同; top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
- q111: 第 3 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
- q118: 第 5 位起不同 (与重建完全相同); top5 进 domains/LB/spec.md#50 [规格·重建也这样]; top5 出 domains/CP/spec.md#54 [规格·重建也这样]
- q125: 第 5 位起不同; top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]

### pub / ann1 / cdisc: 逐题

- q04: 第 12 位起不同; top15 进 domains/TI/assumptions.md#13 [假设]; top15 出 domains/TA/examples.md#7 [示例]
- q21: 第 13 位起不同; top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
- q08: 第 15 位起不同; top15 进 domains/MS/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- q12: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- q38: 第 1 位起不同; top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/CE/spec.md#1 [规格·重建也这样]
- q39: 第 1 位起不同; top5 进 domains/CV/spec.md#45 [规格]; top5 进 domains/IE/spec.md#21 [规格]; top5 出 domains/DA/spec.md#30 [规格]; top5 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 进 domains/BS/spec.md#38 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 进 domains/IE/spec.md#21 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/SC/spec.md#27 [规格·重建也这样]; top15 出 domains/SS/spec.md#25 [规格·重建也这样]
- q40: 第 3 位起不同; top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
- q44: 第 10 位起不同 (与重建完全相同); top15 进 domains/VS/spec.md#31 [规格·重建也这样]; top15 出 terminology/core/vs.md#1 [术语·重建也这样]
- s04: 第 4 位起不同; 只换名次
- s05: 第 11 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
- q58: 第 3 位起不同; 只换名次
- q62: 第 4 位起不同; 只换名次
- q65: 第 15 位起不同; top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
- q68: 第 4 位起不同; top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
- q71: 第 10 位起不同; top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
- q72: 第 15 位起不同; top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
- q76: 第 11 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q84: 第 9 位起不同; top15 进 domains/PR/spec.md#48 [规格]; top15 出 domains/SU/spec.md#40 [规格]
- q85: 第 7 位起不同; top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
- q95: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
- q98: 第 4 位起不同; 只换名次
- q99: 第 5 位起不同; top5 进 domains/QS/assumptions.md#1 [假设]; top5 出 domains/RS/assumptions.md#15 [假设·重建也这样]
- q102: 第 12 位起不同; top15 进 chapters/ch04_general_assumptions.md#5 [章节]; top15 出 VARIABLE_INDEX.md#198 [变量索引·CT 行]
- q105: 第 4 位起不同 (与重建完全相同); 只换名次
- q108: 第 5 位起不同; top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
- q109: 第 4 位起不同; top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
- q110: 第 5 位起不同; top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
- q111: 第 3 位起不同; top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
- q117: 第 9 位起不同 (与重建完全相同); top15 进 domains/RS/assumptions.md#8 [假设·重建也这样]; top15 进 domains/TU/assumptions.md#7 [假设·重建也这样]; top15 出 domains/TE/examples.md#3 [示例·重建也这样]; top15 出 terminology/core/ae.md#2 [术语·重建也这样]
- q118: 第 5 位起不同 (与重建完全相同); top5 进 domains/LB/spec.md#50 [规格·重建也这样]; top5 出 domains/CP/spec.md#54 [规格·重建也这样]
- q120: 第 4 位起不同; top5 进 model/01_concepts_and_terms.md#5 [模型]; top5 出 model/06_relationship_datasets.md#3 [模型]; top15 进 domains/AG/assumptions.md#0 [假设]; top15 进 model/01_concepts_and_terms.md#2 [模型]; top15 出 VARIABLE_INDEX.md#33 [变量索引·域表块·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
- q125: 第 5 位起不同; top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]
- q128 (重点: 按属性): 第 6 位起不同; top15 进 domains/RELREC/assumptions.md#0 [假设]; top15 出 domains/VS/spec.md#32 [规格]

### pub / exact / heldout: 逐题

- h1_04 (重点: 通用用法): 第 5 位起不同; top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
- h1_08 (重点: 通用用法): 第 5 位起不同; top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
- h1_19 (重点: 通用用法): 第 4 位起不同; top5 进 chapters/ch03_submitting_data.md#1 [章节]; top5 出 domains/DA/spec.md#2 [规格]; top15 进 domains/UR/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格]
- h1_20 (重点: 通用用法): 第 10 位起不同; top15 进 domains/CE/spec.md#2 [规格·重建也这样]; top15 进 domains/IE/spec.md#2 [规格·重建也这样]; top15 进 domains/NV/spec.md#2 [规格]; top15 出 domains/IS/spec.md#2 [规格]; top15 出 domains/PC/spec.md#2 [规格·重建也这样]; top15 出 domains/PR/spec.md#2 [规格·重建也这样]
- A01 (重点: 通用用法): 第 5 位起不同; top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
- A02 (重点: 通用用法): 第 7 位起不同; top15 进 domains/BS/spec.md#38 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DA/spec.md#30 [规格]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 出 domains/EG/spec.md#47 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/MI/spec.md#40 [规格·重建也这样]
- B01 (重点: 通用用法): 第 3 位起不同; top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MI/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]
- C03 (重点: 按属性): 第 15 位起不同; top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- C10 (重点: 按属性): 第 5 位起不同; top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
- D05: 第 10 位起不同; top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]

### pub / ann1 / heldout: 逐题

- h1_04 (重点: 通用用法): 第 5 位起不同; top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
- h1_08 (重点: 通用用法): 第 5 位起不同; top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
- h1_10 (重点: 通用用法): 第 8 位起不同; top15 进 domains/FA/examples.md#4 [示例]; top15 出 domains/DV/assumptions.md#3 [假设]
- h1_19 (重点: 通用用法): 第 4 位起不同; top5 进 chapters/ch03_submitting_data.md#1 [章节·重建也这样]; top5 出 domains/DA/spec.md#2 [规格·重建也这样]; top15 进 domains/UR/spec.md#2 [规格]; top15 出 domains/DA/spec.md#2 [规格·重建也这样]
- h1_20 (重点: 通用用法): 第 7 位起不同; top15 进 domains/CE/spec.md#2 [规格]; top15 进 domains/DS/spec.md#2 [规格]; top15 进 domains/IE/spec.md#2 [规格·重建也这样]; top15 进 domains/NV/spec.md#2 [规格]; top15 进 domains/SS/spec.md#2 [规格]; top15 出 domains/GF/spec.md#2 [规格·重建也这样]; top15 出 domains/IS/spec.md#2 [规格·重建也这样]; top15 出 domains/MB/spec.md#2 [规格·重建也这样]; top15 出 domains/PC/spec.md#2 [规格·重建也这样]; top15 出 domains/PR/spec.md#2 [规格]
- h2_01 (重点: 按属性): 第 7 位起不同 (与重建完全相同); top15 进 domains/MH/assumptions.md#1 [假设·重建也这样]; top15 出 chapters/ch04_general_assumptions.md#4 [章节·重建也这样]
- h2_02 (重点: 按属性): 第 13 位起不同 (与重建完全相同); top15 进 domains/CO/assumptions.md#5 [假设·重建也这样]; top15 出 domains/PR/spec.md#9 [规格·重建也这样]
- h2_09 (重点: 按属性): 第 14 位起不同; top15 进 domains/VS/spec.md#31 [规格·重建也这样]; top15 出 domains/VS/spec.md#8 [规格·重建也这样]
- A01 (重点: 通用用法): 第 5 位起不同; top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
- A02 (重点: 通用用法): 第 7 位起不同; top15 进 domains/BS/spec.md#38 [规格·重建也这样]; top15 进 domains/CV/spec.md#45 [规格·重建也这样]; top15 进 domains/DA/spec.md#30 [规格]; top15 进 domains/DD/spec.md#15 [规格·重建也这样]; top15 出 domains/EG/spec.md#47 [规格]; top15 出 domains/IS/spec.md#57 [规格·重建也这样]; top15 出 domains/LB/spec.md#65 [规格·重建也这样]; top15 出 domains/MI/spec.md#40 [规格·重建也这样]
- B01 (重点: 通用用法): 第 3 位起不同; top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MI/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]
- C03 (重点: 按属性): 第 15 位起不同; top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
- C10 (重点: 按属性): 第 5 位起不同; top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
- D05: 第 10 位起不同; top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]

## 3b. 归因 (精确检索; 正文没变的块沿用旧向量, 不含重建波动)

纯内容 = 新版知识库; 变量索引还原 = 新版知识库里只把 VARIABLE_INDEX.md 换回旧版。

- **priv cdisc 纯内容**: top5 变 13, top15 变 42, 有进出 17
  - q21: top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
  - q12: top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
  - q38: top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/DM/assumptions.md#4 [假设]
  - q40: top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
  - s04: top5 只换名次
  - s05: top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
  - q58: top5 只换名次
  - q62: top5 只换名次
  - q65: top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
  - q68: top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
  - q71: top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
  - q72: top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
  - q76: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
  - q85: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
  - q95: top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
  - q98: top5 只换名次
  - q108: top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
  - q109: top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
  - q110: top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
  - q111: top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
  - q125: top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]
  - 合计: top15 进 规格 ×4; top15 出 规格 ×4; top15 进 变量索引·域表块·正文有变 ×4; top15 出 变量索引·域表块·正文有变 ×2; top15 出 假设 ×2; top15 进 模型·正文有变 ×2; top15 出 术语 ×1; top15 进 假设 ×1; top15 出 章节 ×1; top15 出 模型 ×1; top5 出 规格 ×3; top5 进 假设 ×2; top5 进 变量索引·域表块·正文有变 ×2; top5 进 规格 ×2; top5 出 章节 ×1; top5 出 假设 ×1; top5 出 示例·正文有变 ×1
- **priv cdisc 变量索引还原**: top5 变 2, top15 变 6, 有进出 4
  - q76: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
  - q85: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
  - q110: top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
  - q125: top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]
  - 合计: top15 进 模型·正文有变 ×2; top15 出 模型 ×1; top15 出 假设 ×1; top5 进 规格 ×1; top5 出 规格 ×1; top5 进 假设 ×1; top5 出 示例·正文有变 ×1
- **priv heldout 纯内容**: top5 变 5, top15 变 21, 有进出 7
  - h1_04 (通用用法): top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
  - h1_08 (通用用法): top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
  - A01 (通用用法): top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
  - B01 (通用用法): top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]; top15 出 domains/MI/spec.md#34 [规格]
  - C03 (按属性): top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
  - C10 (按属性): top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
  - D05: top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]
  - 合计: top15 进 规格 ×3; top15 出 规格 ×3; top15 进 章节·直查席 ×2; top15 出 章节·直查席 ×1; top15 进 假设 ×1; top15 出 变量索引·域表块·正文有变 ×1; top15 出 章节 ×1; top5 进 假设 ×2; top5 进 章节·直查席 ×2; top5 出 章节·直查席 ×2; top5 进 规格 ×1; top5 出 规格 ×1; top5 出 假设 ×1; top5 出 变量索引·域表块·正文有变 ×1
- **priv heldout 变量索引还原**: top5 变 2, top15 变 4, 有进出 2
  - A01 (通用用法): top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
  - B10 (通用用法): top5 进 domains/TU/spec.md#21 [规格]; top5 出 domains/EG/spec.md#28 [规格]
  - 合计: top15 进 章节·直查席 ×1; top15 出 章节·直查席 ×1; top5 进 章节·直查席 ×1; top5 出 章节·直查席 ×1; top5 进 规格 ×1; top5 出 规格 ×1
- **pub cdisc 纯内容**: top5 变 13, top15 变 42, 有进出 17
  - q21: top15 进 domains/MI/spec.md#20 [规格]; top15 出 domains/MB/spec.md#23 [规格]
  - q12: top15 进 VARIABLE_INDEX.md#35 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
  - q38: top15 进 domains/DS/spec.md#1 [规格]; top15 出 domains/DM/assumptions.md#4 [假设]
  - q40: top5 进 domains/RS/assumptions.md#18 [假设]; top5 出 chapters/ch02_fundamentals.md#2 [章节]
  - s04: top5 只换名次
  - s05: top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 terminology/core/vs.md#1 [术语]
  - q58: top5 只换名次
  - q62: top5 只换名次
  - q65: top15 进 domains/EX/assumptions.md#1 [假设]; top15 出 chapters/ch02_fundamentals.md#3 [章节]
  - q68: top15 进 domains/MS/spec.md#24 [规格]; top15 出 domains/LB/spec.md#29 [规格]
  - q71: top15 进 domains/RS/spec.md#25 [规格]; top15 出 domains/CO/spec.md#13 [规格]
  - q72: top15 进 VARIABLE_INDEX.md#59 [变量索引·域表块·正文有变]; top15 出 VARIABLE_INDEX.md#57 [变量索引·域表块·正文有变]
  - q76: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 model/06_relationship_datasets.md#3 [模型]
  - q85: top15 进 model/06_relationship_datasets.md#8 [模型·正文有变]; top15 出 domains/FA/assumptions.md#3 [假设]
  - q95: top5 进 VARIABLE_INDEX.md#34 [变量索引·域表块·正文有变]; top5 出 domains/DD/assumptions.md#0 [假设]
  - q98: top5 只换名次
  - q108: top5 进 VARIABLE_INDEX.md#29 [变量索引·域表块·正文有变]; top5 出 domains/EX/spec.md#37 [规格]
  - q109: top5 进 domains/SR/spec.md#22 [规格]; top5 出 domains/VS/spec.md#19 [规格]
  - q110: top5 进 domains/IS/spec.md#32 [规格]; top5 出 domains/BS/spec.md#20 [规格]
  - q111: top15 进 VARIABLE_INDEX.md#86 [变量索引·域表块·正文有变]; top15 出 domains/VS/spec.md#38 [规格]
  - q125: top5 进 domains/CE/assumptions.md#0 [假设]; top5 出 domains/CE/examples.md#0 [示例·正文有变]
  - 合计: top15 进 规格 ×4; top15 出 规格 ×4; top15 进 变量索引·域表块·正文有变 ×4; top15 出 变量索引·域表块·正文有变 ×2; top15 出 假设 ×2; top15 进 模型·正文有变 ×2; top15 出 术语 ×1; top15 进 假设 ×1; top15 出 章节 ×1; top15 出 模型 ×1; top5 出 规格 ×3; top5 进 假设 ×2; top5 进 变量索引·域表块·正文有变 ×2; top5 进 规格 ×2; top5 出 章节 ×1; top5 出 假设 ×1; top5 出 示例·正文有变 ×1
- **pub heldout 纯内容**: top5 变 5, top15 变 21, 有进出 7
  - h1_04 (通用用法): top5 进 domains/IS/spec.md#22 [规格]; top5 出 domains/NV/spec.md#16 [规格]; top15 进 domains/SR/spec.md#14 [规格]; top15 出 domains/OE/spec.md#17 [规格]
  - h1_08 (通用用法): top5 进 domains/QS/assumptions.md#6 [假设]; top5 出 domains/FT/assumptions.md#8 [假设]
  - A01 (通用用法): top5 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#6 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#14 [章节·直查席]; top15 出 chapters/ch04_general_assumptions.md#11 [章节·直查席]
  - B01 (通用用法): top5 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top5 出 chapters/ch04_general_assumptions.md#35 [章节·直查席]; top15 进 chapters/ch04_general_assumptions.md#42 [章节·直查席]; top15 进 domains/CV/spec.md#34 [规格]; top15 出 domains/MS/spec.md#50 [规格]; top15 出 domains/MI/spec.md#34 [规格]
  - C03 (按属性): top15 进 domains/TU/assumptions.md#4 [假设]; top15 出 VARIABLE_INDEX.md#81 [变量索引·域表块·正文有变]
  - C10 (按属性): top5 进 domains/HO/assumptions.md#3 [假设]; top5 出 VARIABLE_INDEX.md#44 [变量索引·域表块·正文有变]
  - D05: top15 进 domains/BS/spec.md#14 [规格]; top15 出 chapters/ch08_relationships.md#9 [章节]
  - 合计: top15 进 规格 ×3; top15 出 规格 ×3; top15 进 章节·直查席 ×2; top15 出 章节·直查席 ×1; top15 进 假设 ×1; top15 出 变量索引·域表块·正文有变 ×1; top15 出 章节 ×1; top5 进 假设 ×2; top5 进 章节·直查席 ×2; top5 出 章节·直查席 ×2; top5 进 规格 ×1; top5 出 规格 ×1; top5 出 假设 ×1; top5 出 变量索引·域表块·正文有变 ×1

## 4. 进出块按类合计

- priv / exact / cdisc / top15: 进 规格 ×7; 出 规格 ×6; 出 规格·重建也这样 ×6; 进 变量索引·域表块·正文有变 ×4; 进 规格·重建也这样 ×3; 出 变量索引·域表块·正文有变 ×2; 进 模型·正文有变 ×2; 出 假设 ×1; 出 术语 ×1; 出 模型 ×1; 出 章节 ×1; 进 假设 ×1; 进 章节·重建也这样 ×1
- priv / exact / cdisc / top5: 出 规格 ×4; 进 规格 ×4; 进 假设 ×3; 进 变量索引·域表块·正文有变 ×2; 出 假设 ×1; 出 假设·重建也这样 ×1; 出 示例·正文有变 ×1; 出 章节 ×1; 出 规格·重建也这样 ×1
- priv / ann1 / cdisc / top15: 进 规格 ×7; 出 规格 ×6; 出 规格·重建也这样 ×6; 进 变量索引·域表块·正文有变 ×4; 进 规格·重建也这样 ×4; 出 变量索引·域表块·正文有变 ×3; 进 假设 ×3; 出 假设 ×2; 出 术语·重建也这样 ×2; 出 模型 ×2; 进 模型 ×2; 进 模型·正文有变 ×2; 出 假设·重建也这样 ×1; 出 术语 ×1; 出 章节 ×1; 进 示例·重建也这样 ×1; 进 章节·重建也这样 ×1
- priv / ann1 / cdisc / top5: 进 规格 ×5; 出 规格 ×4; 进 假设 ×3; 进 变量索引·域表块·正文有变 ×2; 出 假设 ×1; 出 假设·重建也这样 ×1; 出 变量索引·CT 行 ×1; 出 模型 ×1; 出 示例·正文有变 ×1; 出 章节 ×1; 出 规格·重建也这样 ×1; 进 模型 ×1
- priv / exact / heldout / top5: 出 章节·直查席 ×2; 进 假设 ×2; 进 章节·直查席 ×2; 出 假设 ×1; 出 变量索引·域表块·正文有变 ×1; 出 规格 ×1; 进 规格 ×1
- priv / exact / heldout / top15: 出 规格·重建也这样 ×6; 进 规格 ×6; 出 规格 ×4; 进 规格·重建也这样 ×4; 进 章节·直查席 ×2; 出 变量索引·域表块·正文有变 ×1; 出 章节 ×1; 出 章节·直查席 ×1; 进 假设 ×1
- priv / ann1 / heldout / top5: 出 章节·直查席 ×2; 进 假设 ×2; 进 章节·直查席 ×2; 出 假设 ×1; 出 变量索引·域表块·正文有变 ×1; 出 章节 ×1; 出 规格 ×1; 出 规格·重建也这样 ×1; 进 模型 ×1; 进 章节·重建也这样 ×1; 进 规格 ×1
- priv / ann1 / heldout / top15: 出 规格·重建也这样 ×10; 进 规格·重建也这样 ×7; 进 规格 ×5; 出 规格 ×3; 进 假设·重建也这样 ×2; 进 章节·直查席 ×2; 出 变量索引·域表块·正文有变 ×1; 出 章节 ×1; 出 章节·直查席 ×1; 出 章节·重建也这样 ×1; 进 假设 ×1
- pub / exact / cdisc / top15: 进 规格 ×7; 出 规格·重建也这样 ×6; 出 规格 ×5; 进 变量索引·域表块·正文有变 ×4; 进 规格·重建也这样 ×3; 出 变量索引·域表块·正文有变 ×2; 进 模型·正文有变 ×2; 出 假设 ×1; 出 术语 ×1; 出 模型 ×1; 出 章节 ×1; 进 假设 ×1
- pub / exact / cdisc / top5: 出 规格 ×4; 进 规格 ×4; 进 假设 ×3; 出 规格·重建也这样 ×2; 进 变量索引·域表块·正文有变 ×2; 出 假设 ×1; 出 假设·重建也这样 ×1; 出 示例·正文有变 ×1; 出 章节 ×1; 进 规格·重建也这样 ×1
- pub / ann1 / cdisc / top15: 进 规格 ×7; 出 规格 ×6; 出 规格·重建也这样 ×6; 进 假设 ×4; 进 变量索引·域表块·正文有变 ×4; 进 规格·重建也这样 ×4; 出 变量索引·域表块·正文有变 ×3; 出 术语·重建也这样 ×2; 出 模型 ×2; 进 假设·重建也这样 ×2; 进 模型·正文有变 ×2; 出 假设 ×1; 出 变量索引·CT 行 ×1; 出 术语 ×1; 出 示例 ×1; 出 示例·重建也这样 ×1; 出 章节 ×1; 进 模型 ×1; 进 章节 ×1
- pub / ann1 / cdisc / top5: 出 规格 ×4; 进 规格 ×4; 进 假设 ×3; 出 规格·重建也这样 ×2; 进 变量索引·域表块·正文有变 ×2; 出 假设 ×1; 出 假设·重建也这样 ×1; 出 模型 ×1; 出 示例·正文有变 ×1; 出 章节 ×1; 进 模型 ×1; 进 规格·重建也这样 ×1
- pub / exact / heldout / top5: 出 章节·直查席 ×2; 出 规格 ×2; 进 假设 ×2; 进 章节·直查席 ×2; 出 假设 ×1; 出 变量索引·域表块·正文有变 ×1; 进 章节 ×1; 进 规格 ×1
- pub / exact / heldout / top15: 出 规格 ×6; 进 规格 ×6; 出 规格·重建也这样 ×5; 进 规格·重建也这样 ×5; 进 章节·直查席 ×2; 出 变量索引·域表块·正文有变 ×1; 出 章节 ×1; 出 章节·直查席 ×1; 进 假设 ×1
- pub / ann1 / heldout / top5: 出 章节·直查席 ×2; 进 假设 ×2; 进 章节·直查席 ×2; 出 假设 ×1; 出 变量索引·域表块·正文有变 ×1; 出 规格 ×1; 出 规格·重建也这样 ×1; 进 章节·重建也这样 ×1; 进 规格 ×1
- pub / ann1 / heldout / top15: 出 规格·重建也这样 ×10; 进 规格 ×9; 出 规格 ×5; 进 规格·重建也这样 ×5; 进 假设·重建也这样 ×2; 进 章节·直查席 ×2; 出 假设 ×1; 出 变量索引·域表块·正文有变 ×1; 出 章节 ×1; 出 章节·直查席 ×1; 出 章节·重建也这样 ×1; 进 假设 ×1; 进 示例 ×1

## 5. 重点题

- priv exact 按属性 (共 30 题): top15 顺序有变 10, 其中 top5 变 ['C10'], 有进出 ['C03', 'C10']
- priv exact 通用用法 (共 45 题): top15 顺序有变 13, 其中 top5 变 ['h1_04', 'h1_08', 'A01', 'B01'], 有进出 ['h1_04', 'h1_08', 'h1_20', 'A01', 'A02', 'B01']
- priv ann1 按属性 (共 30 题): top15 顺序有变 14, 其中 top5 变 ['C10'], 有进出 ['q135', 'h2_01', 'h2_02', 'h2_09', 'C03', 'C10']
- priv ann1 通用用法 (共 45 题): top15 顺序有变 15, 其中 top5 变 ['h1_04', 'h1_08', 'h1_19', 'A01', 'A06', 'B01'], 有进出 ['q78', 'h1_04', 'h1_08', 'h1_19', 'h1_20', 'A01', 'A02', 'A06', 'B01']
- pub exact 按属性 (共 30 题): top15 顺序有变 8, 其中 top5 变 ['C10'], 有进出 ['C03', 'C10']
- pub exact 通用用法 (共 45 题): top15 顺序有变 15, 其中 top5 变 ['h1_04', 'h1_08', 'h1_19', 'A01', 'B01'], 有进出 ['h1_04', 'h1_08', 'h1_19', 'h1_20', 'A01', 'A02', 'B01']
- pub ann1 按属性 (共 30 题): top15 顺序有变 12, 其中 top5 变 ['C10'], 有进出 ['q128', 'h2_01', 'h2_02', 'h2_09', 'C03', 'C10']
- pub ann1 通用用法 (共 45 题): top15 顺序有变 17, 其中 top5 变 ['h1_04', 'h1_08', 'h1_19', 'A01', 'B01'], 有进出 ['h1_04', 'h1_08', 'h1_10', 'h1_19', 'h1_20', 'A01', 'A02', 'B01']
