# F-1 做法的选定 (2026-12-22, 按 PREREG_stage2.md 第 1、2 节, 产品代码动工之前)

命令 (仓根; 候选都是探针里的模拟, 产品代码 = main `f93144d`):

```bash
W=.work/13_retrieval_gaps
.venv/bin/python $W/heldout/heldout_check.py <out.json> --set $W/heldout/heldout_v2.yml --sim $W/evidence/probes/sim_policies.py:<J|Ex_new1|Ex_new2|Ex_new3>
.venv/bin/python $W/heldout/heldout_check.py <out.json> --sim $W/evidence/probes/sim_policies.py:<同上>          # 留出题 v1
.venv/bin/python $W/evidence/probes/paired_gate.py cdisc|study <out.json> J Ex_new1 Ex_new2 Ex_new3
```

输出: `../heldout/v2_baseline_main_f93144d.txt`、`../heldout/v2_sim_*.txt`、`../heldout/sim_{J,Ex_new*}.txt`、`../sim_gates/paired_cdisc140_d.txt`、`../sim_gates/paired_study48_d.txt`。

| 项 | main | J | Ex(1) | Ex(2) | Ex(3) |
|---|---|---|---|---|---|
| 留出题 v1 的 F-1 组 (20) | 19 | 20 | 20 | 20 | 20 |
| 新题 B 类: 答案在第 4 章 (10) | 9 (B03 红) | 9 (B03 红) | 9 | 9 | **10** |
| 新题 A 类: 带 `--` 的用法题、答案不在第 4 章 (10; D2 对照) | 10 | 10 | 10 | 10 | 10 |
| A 类答案块的位次 | 1 ~ 9 | 1 ~ 9 | 2 ~ 10 | — | 4 ~ 12 |
| CDISC 140 题: recall 下降 / top5_sources 变 / top15 变 | — | 0 / 4 / 8 | 0 / 5 / 5 | 0 / 5 / 5 | 0 / 5 / 5 |
| study: recall 下降 / top5 变 / top15 变 | — | 0 / 0 / 0 | 0 / 0 / 0 | — | (同 Ex(1): S1 不在 study 引擎上, 按构造为空操作) |

按规则:
1. 选 m: 新题 B 类绿题数 m = 1、2、3 分别是 9、9、10, 最大值 10 在 m = 3 才达到 → **m = 3**。
2. J: 留出题 v1 20/20 ✓; A 类对照全绿 ✓; 两条闸 recall 0 降 ✓; top5 变化 4 ≤ 5 ✓; **新题 B 类 9 < Ex(3) 的 10 ✗** → J 不满足「新题里的 F-1 题不劣于 Ex」。
3. Ex(3): A 类对照 10/10 保持为绿 (main 上为绿的 10 道, 多于 5 道的下限); 两条闸 recall 0 降 → **做 Ex(3)**。

要如实说明的:
- **这个选择只靠一道题 (B03) 分出来。** J 与 Ex(1)、Ex(2) 在所有题集上的红绿完全相同; 把 J 挡下来、把 m 定成 3 的都是 B03 (中文, `--TERM` 多个症状要不要拆 → 4.2.8)。
  按预登记的规则结论是 Ex(3), 但证据的厚度就是这一道题。
- **Ex(3) 的代价**: 每道带 `--` 记号的非分布题固定让出 3 个名额给第 4 章的块。A 类对照题的答案块因此后移 3 位 (最靠后的到第 12 位), 仍在 15 席内;
  如果某道用法题的答案块在 main 上排第 13 ~ 15 位, 就会被挤出去 —— 这 10 道对照题里没有这种情况, 140 题上 recall 也没有下降, 但余量只有 3 席。
  注入的块有离题的 (140 题里 q119 问 RELREC 里的 --LNKID / --LNKGRP, 注入了 4.5.1、4.5.9、4.4.11)。
- J 的优点没有被规则采纳: 不推翻边界、不占固定名额、A 类对照的位次不后移 (有 4 道反而前移到第 1 位)。它修好了留出题 v1 里唯一的红题 h1_13, 但修不好 B03。
- 抽检 Q2 没有参与这次选择 (D11)。
