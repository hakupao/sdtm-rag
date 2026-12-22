# 第一段汇报: 诊断与方案 (2026-12-22)

分支 `fix/retrieval-gaps-f1-f2` (从 main = `f93144d` 切出, 没有改任何产品代码; 新增内容全在 `.work/13_retrieval_gaps/`)。
下面的数字都在 `f93144d` 的产品代码、本机索引 (`kb-2026.11.28`, 指纹 `477bac3ce565`, 4333 块) 上量得。命令都从仓根运行。
方案全文见 `../../PLAN.md`。

## 1. 基线

命令 (CDISC 与 study 各跑 5 趟; 波动统计 `../baseline/variance_5runs.py`, 输出 `variance_output.txt`; 原始输出: CDISC 在 `../baseline/`, study 在 gitignored 的 `data/study/st01/eval/runs/rg13_baseline/`):

```bash
.venv/bin/python -m eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup --output <out>
.venv/bin/python -m eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup \
  --collection study_st01 --kb-root data/study/st01/cards --output <out>
.venv/bin/python .work/13_retrieval_gaps/evidence/compare_runs.py <旧.json> <新.json>     # 取 top5_sources, 只印题号
```

| 闸 | recall 均值 (5 趟) | 非满分题 | recall 有波动的题 | top5_sources 在 5 趟里不全相同的题 | 任两趟之间 top5 不同的题数 |
|---|---|---|---|---|---|
| CDISC 140 题 | 0.9917 ×5 | q38 (0.33)、q126 (0.5) | 无 | 1 题: q78 | 0 ~ 1 |
| study (51 题, 48 计分) | 0.875 ×5 | st01_v11_q23r、st01_v2_q03 / q06 / q08 / q18 / q22 | 无 | 6 题: st01_v11_q04、v11_q25、v2_q01、v2_q15、v2_q16、v2_q23 | 1 ~ 5 |

另 4 趟固定查询向量的 study 运行里还见到 st01_v2_q05 波动, 所以观察到的 study 波动题共 7 题; 两趟量不全 (头两趟只见到 4 题)。

**波动的机制 (todo_later 下标 10 记为未查清) 已定位**: 来自 Chroma 的 HNSW 近似检索, 跨进程结果不同, 同一进程内稳定。证据:
- 把查询向量缓存到磁盘、两趟用逐位相同的向量, 波动仍在 (`../eval_cached.py`); 固定 `PYTHONHASHSEED=0` 仍在 (`../baseline/variance_output.txt`)。
- 分通道比对 (`../probes/p03_variance.py` 连跑三次, 输出 `p03_variance_output.txt`): BM25 的索引顺序、结果、分数三次逐位相同; dense 结果跨进程不同; 进程内重复三次相同。
- 对比精确计算 (`../probes/p05_hnsw_exact.py`, 存档输出 `p05_hnsw_exact_output.txt` 是其中两次): study 库 51 个查询里, 历次运行有 6 ~ 13 个的
  HNSW 前 30 与精确前 30 集合不同, 漏掉的最高到精确第 4 名; CDISC 库 140 个里 13 ~ 15 个不同, 最高漏掉精确第 8 名; 同一脚本每次运行漏掉的内容不同。
- 推论: 线上每次容器重启后, 同一问题取到的块也可能不同。这不在本线范围, 列为待裁定 D9。
- 对本线的用处: 改动前后放在同一进程里成对比较 (`../probes/paired_gate.py`), 差异里就不含波动。

## 2. 两处缺口的复现与根因

复现 (`../probes/p01_reproduce.py`, 输出 `p01_reproduce_output.txt`): 两题本机取到的 15 个 chunk_id 与线上返回 (2026-12-10 重抽的原始响应) 同序、逐个相同 (`../probes/p09_live_compare.py`)。

名次的量法: `p02` / `p04` 为了看到 30 名以外, 向 Chroma 取了 400 名。按 §1 的机制, 深取的结果比生产的 30 名查询更接近精确值,
所以下面的 dense 名次是「接近精确」的名次, 个别位次会与生产那一次查询差一两名; 结论不依赖这一两名。

### F-2 (按属性筛选)

- 7 个答案块 (`domains/DM/spec.md` 的 STUDYID / DOMAIN / USUBJID / SUBJID / SITEID / SEX / COUNTRY) 在全库的名次 (`../probes/p02_ranks.py`):
  dense 152 ~ 400 开外, BM25 53 ~ 400 开外; 融合只看各自前 30 名, 一个都进不来。
- S1 认出是单域题, 注入 `DM/spec.md` 文件内 cosine 最高的 3 块: DMDY、Controlled Terminology、DMDTC。7 个答案块在文件内排第 4、6、7、10、11、15、16。
  每个变量块只有 50 ~ 80 token, 互相之间只差变量名和一两个属性值, 「Core = Req」这类条件在向量上没有区分度。
- 结构化事实段给了 32 个变量名, 不带任何属性 (`server/structured_answer.py` 的域分支只输出变量名单)。
- `VARIABLE_INDEX.md#35` (DM 域表) 融合名次 17, 差两名; 但即使取到也不够: 域表不含 STUDYID / DOMAIN / USUBJID (它们在「通用变量」一节), 只有 4 个 Req。
- 结论: 记录里的根因判断成立。另外 140 题里有一道几乎相同的题 (q02「What are the required (Core=Req) variables in the DM domain?」) 一直是满分,
  因为 recall 按文件算, 取到 `DM/spec.md` 的任何一块都算命中 —— 现有的闸看不见这个缺口。

### F-1 (规定小节漏取 + 同名块占名额)

- 4.4.2 (`ch04#26`) 的名次: dense 49, BM25 11, 融合 24。dense 前 30 名里 28 个是各域的通用变量规格块; 生产构型下最终 15 席里 9 席是各域的 --DTC 块 (`p01`、`p07`)。
- 反事实 (`../probes/p04_f1_counterfactual.py`):

  | 题面 | dense | BM25 | 融合 |
  |---|---|---|---|
  | 原题 (中文 + `--DTC`) | 49 | 11 | 24 |
  | 英文同义 (保留 `--DTC`) | 14 | 2 | 2 |
  | 中文去掉 `--DTC` | 2 | 9 | 2 |
  | 英文去掉 `--DTC` | 1 | 2 | 1 |

  所以失效条件是「中文 + `--` 记号」同时出现; 拉偏的是 dense 通道, BM25 正常。记录里写「字面和向量通道都被拉向同名变量块」, 字面通道那一半不成立。
- 同族限额的反事实: 融合前限额 (每族 1 ~ 3 块, 从更深名次回填) → 4.4.2 融合名次 2 ~ 4; 只在融合后限额 → 11 ~ 17。
- `server/rag.py` 通读 (不是搜关键词): 没有近似去重、按族或按域限额、相邻小节补位的逻辑; 现有的「`--` 通用变量 → 第 4 章」通道 (3b) 只认英文定义句式和「difference between」比较句式, 且只注入 1 块 (文件内 cosine 第 1), 本题不触发。
- 「相邻小节」: 4.4.1 与 4.4.3 取到、4.4.2 没取到, 是因为前两块 BM25 排第 1、第 3, 4.4.2 只排第 11 且 dense 进不了池 —— 是池被占满的结果, 没有发现与「相邻」本身有关的机制。

## 3. 属性的取数来源

- 结构化事实段的 Label / Role / Type / Core / CT 码: `server/structured_answer.py` → `server/meta_store.MetaStore` → `data/meta/meta.yaml`。
- `meta.yaml` 由 `scripts/build_meta.py` 生成, 变量属性经 `scripts/spec_loader.SpecLoader` 解析各域的 `domains/<域>/spec.md`; 不读 `VARIABLE_INDEX.md`。
- `server/structured_lookup.py` 的各张映射表同样来自 `meta.yaml`; 唯一直接读知识库文件的是第 4 章的文件名发现。
- 实测: `meta.yaml` 里 DM 的 RFSTDTC / RFENDTC 的 type 是 Char (与 `domains/DM/spec.md` 一致); 全库 `VARIABLE_INDEX.md` 只有这两行写 DateTime。
- 陷阱: `MetaStore.variable_attributes()` 对跨域变量只存首见域的值。与本域值不同的有 Core 24 处、Role 14 处、Label 4 处、Type 0 处。
  现在事实段对题面点名的变量输出的就是首见值 (不分域) —— 这是既有行为, 不在本线范围, 但 F-2 的修法必须改用该域自己的记录。
- 方案里 F-2 的推荐做法 (A) 用到 core / role / type 三项, 已在 PLAN §3.1 标出。

## 4. 留出题与红单

题集 `../../heldout/heldout_v1.yml` (39 题) 与判定脚本 `heldout_check.py` 在提交 `f5877e1` 冻结, 之后才第一次运行:

```bash
.venv/bin/python .work/13_retrieval_gaps/heldout/heldout_check.py <输出.json>
```

红单 (`../heldout/redlist_main_f93144d.txt` / `.json`, 含每题全部 15 个 chunk_id):

| 组 | 题数 | 改前绿 | 改前红 |
|---|---|---|---|
| F-1 形 (题面点通用变量名, 期望第 4 章某小节在 top15; 中英成对 10 组) | 20 | 19 | 1: h1_13 (中文, `--TEST` 名称超过 40 字符 → 4.5.3) |
| F-2 形 (按 Core / Role / Type 筛一个域的变量; 判上下文里「变量 → 属性值」的关联) | 13 | 3 | 10 |
| 对照 (同名块或单个变量块本身就是答案) | 6 | 4 | 2: c_02、c_06 |

要如实说明的四点:
1. **F-1 形状在留出题上基本不红。** 19 道里期望小节多数排第 1。漏取不是这类问法的通病, 抽检 Q2 是其中少见的一例。
   但 20 道题全部存在同族重复块占名额: 每题多占 2 ~ 13 席 (h1_13 的 15 席里 14 席是各域的 --TEST 块)。
2. F-2 形里 3 道改前就绿, 靠的是恰好取到了 VARIABLE_INDEX 的域表块, 且答案变量都不是通用变量。红的 10 道缺的主要是通用变量 (STUDYID / DOMAIN / USUBJID / VISITNUM / TAETORD / EPOCH) 或整张域表没取到。
3. 两道对照题改前就是红的, 我的预判错了: c_02 取回来的是 8 个域的 DOMAIN 块 (另一种同名块占名额); c_06 是 S1 给 LB 注入了 Controlled Terminology 块而不是 VISITNUM 块 (PLAN §3.3)。它们不能当「不许弄坏」的对照用, 原样保留。
4. 出题人 (我) 读过检索实现和两道抽检原题的诊断输出, 不是盲写; 期望位置只按知识库原文定。之后这套题又被用来比较候选做法, 独立性打了折扣 (待裁定 D7)。

抽检 5 题没有进题集。Q2 / Q5 原题用于复现, 也看了候选做法下它们是否转好 (`../probes/p07_repro_under_sim.py`)。
**有一处实际上用到了抽检题, 照实说明**: F-1 的做法 E 注入 1 块还是 2 块, 留出题分不出来 (都是 20/20), 区分它们的只有 Q2 原题; 「融合后限额单独修不好复现题」这个判断也来自 Q2。
所以注入块数没有独立证据, 已单列为待裁定 D11, 不由我按 Q2 定。

## 5. 候选做法的影响面 (探针里模拟, 没有改产品代码)

```bash
.venv/bin/python .work/13_retrieval_gaps/heldout/heldout_check.py <输出.json> --sim .work/13_retrieval_gaps/evidence/probes/sim_policies.py:<做法名>
.venv/bin/python .work/13_retrieval_gaps/evidence/probes/paired_gate.py cdisc|study <输出.json> <做法名>...
```

输出在 `../heldout/sim_*.txt` 与 `../sim_gates/`。CDISC 140 题一列是「recall 下降题数 / top5_sources 变化题数 / top15 变化题数」。

| 做法 | F-1 留出题绿 | F-2 留出题绿 | 复现题 | CDISC 140 题 | study |
|---|---|---|---|---|---|
| 改前 | 19/20 | 3/13 | Q2: 4.4.2 不在; Q5: 0/7 | — | — |
| F-2 A 事实段属性表 (`f2_facts`) | 19/20 | **13/13** | Q5: 7/7 | 不经过检索, 0 差 | 0 差 |
| F-2 B 按属性选块 8 席 (`f2_seats8`) | 19/20 | 10/13 | Q5: 7 块全在 | 0 / 8 / 8 | 0 / 0 / 0 |
| F-2 B' 按属性选块, 不加席 (`f2_seats_same`) | 19/20 | 7/13 | — | 0 / 4 / 8 | — |
| F-2 A + B' (`f2_facts_seats_same`) | 19/20 | **13/13** | — | 同 B' | — |
| F-1 E `--` → 第 4 章 2 块 (`f1_dash2`) | **20/20** | 3/13 | Q2: 第 2 位 | 0 / 7 / 7 | 0 / 0 / 0 |
| F-1 E1 同上 1 块 (`f1_dash1`) | 20/20 | 3/13 | Q2: 不在 | 0 / 5 / 5 | — |
| F-1 Ex = E 但分布题不触发 (`f1_dash2x`) | **20/20** | 3/13 | Q2: 第 2 位 | 0 / 4 / 4 | — |
| F-1 F 融合后限额 3 (`f1_post3`) | 20/20 (h1_13 排第 15) | 3/13 | Q2: 不在, --DTC 块 9 → 3 | 0, q38 升 / 1 / 14 | 0 / 0 / 0 |
| F-1 F' 同上, 分布题豁免 (`f1_post3x`) | 同上 | 3/13 | 同上 | 0, q38 升 / 1 / 7 | — |
| F-1 G 融合前限额 3 (`f1_pre3`) | 19/20 | 3/13 | Q2: 第 2 位 | 0, q38 升 / 16 / 32 | 0 / 6 / 14 |
| F-1 H 夹心补位 (`f1_sandwich`) | 19/20 | 3/13 | 未测 | 0 / 0 / 23 | — |
| E + F' (`f1_dash2_post3x`) | 20/20 | 3/13 | Q2: 第 2 位, --DTC 块 9 → 3 | 0, q38 升 / 8 / 13 | — |
| E + A + B 8 席 (`combo`) | 20/20 | 13/13 | — | 0 / 15 / 15 | 0 / 0 / 0 |

读法:
- 所有候选在两条闸上 recall 都没有下降; q38 (现有两道非满分题之一) 在同族限额下从 0.33 升到 0.67。
- G (融合前限额) 在 study 上限额是空操作, 却仍有 14 题 top15 变化: 原因是它向 Chroma 多取了 8 倍结果再截断, 近似检索返回的前 30 名本身变了。这是 §1 那个机制的又一个证据, 也是不推荐 G 的原因。
- F-2 的 B (8 席) 触发面在草图里过宽 (「Topic variable EXTRT」也被当成筛选题), 且多占的席位挤掉章节块; 所以推荐不加席的 B'。
- E 注入的第 2 块有时离题 (q114 问 RELREC 的连接键, 注入了 4.2.6 与 4.1.7), 代价是 1 ~ 2 个末位名额。
- **E / Ex 推翻一条现有边界。** 现有的「`--` 通用变量 → 第 4 章」通道特意不在分布题和用法题上触发, 有测试钉住
  (`tests/test_structured_lookup.py` 的 `test_silent_on_distribution_usage_and_non_dash`), 钉住的例句之一就是「How should I populate --DTC for partial dates?」——
  与抽检 Q2 是同一种问法。也就是说, 这类题不走第 4 章通道是当初有意的选择 (担心把第 4 章的块撒进答案在别处的用法题), 不是遗漏。
  E 两条边界都推翻 (140 题动 7 题); Ex 保留分布题那条, 只推翻用法题那条 (动 4 题: q36、q88、q89、q119)。要不要推翻由协调方裁定 (D2)。
- F-2 的 A 在草图的触发条件下偏宽 (`../probes/p08_facts_blast_radius.py`, 只跑事实段, 不检索): 140 题里 24 题触发, 新增 605 ~ 5945 字符 (中位 1932);
  留出题 39 题里 16 题触发 (13 道 F-2 题 + 3 道对照题)。误触发注入的是真实事实, 代价是输入变长; 第二段要收紧触发条件 (D12)。
- 同族限额 F / F' 的收益在留出题和两条闸上都量不出来, 能测它弄坏什么的对照题 c_02 改前就是红的, 所以这次不推荐做 (D3)。

推荐与理由见 PLAN §3; 一句话: **F-2 = A + B'; F-1 = Ex (须先裁定是否推翻那条边界); 同族限额这次不做。** 都只换镜像, 不重建 meta.yaml、不重新切块、不重算向量;
私有站的 CDISC 侧同样生效, study 语料与 study 引擎不受影响; 新开关属生产接线, 第二段按规则 5 ~ 6 做两个方向的取值断言和变异验证。

## 6. 章节切块那一处的代价

见 PLAN §7。要点: 不是只换镜像。除了两个站各自重新切块、重算向量 (钱很少, 每库约 0.05 美元) 和带换数据的部署之外,
**现有的索引指纹不覆盖切块代码**: 只改切块代码时指纹不变, 新鲜度检查报新鲜、kb-sync 不建候选、部署不换数据, 线上会静默地继续用旧切法。
改切块之前要先改指纹口径, 这动到部署换数据的判断。估计 1 ~ 1.5 天, 外加一次 kb-sync 和一次两站换数据部署。建议单独立项。

## 7. 对过闸判据的意见 (不自行放宽)

1. 判据 1、2 (两条检索闸) 对 F-2 的事实段做法没有判别力: 闸是 retrieval-only, 事实段不参与; recall 按文件算, q02 这道同形题一直满分。
   它们过了不说明 F-2 修好了, 也拦不住 F-2 修坏。建议用留出题的机械判定作 F-2 的防回归 (D5)。
2. 判据 3「改前红、改后绿」: F-1 形只有 h1_13 一道可以由红转绿, 其余 19 道改前就是绿的, 只能证明没弄坏。两道对照题改前就是红的。
   我没有为了凑红单去改题。若要更多 F-1 红题, 需要另出题 (D7), 而且按现在的证据, 这类漏取本来就少。
3. 判据 2「扣除基线波动」: 两趟不够 (头两趟 4 题, 五趟 6 题, 加上固定向量的几趟共 7 题)。建议加同进程成对比较作为归因依据 (D6)。
4. 判据 2 只看 top5_sources: F-1 的做法主要动第 6 ~ 15 名。建议同时报全 15 块的差异 (D6)。
5. 判据 4「全量 pytest 通过」: 做 Ex 就必须改写一条现有测试 (钉住「用法题不触发」的那条)。这不是为了过闸去改测试, 而是被推翻的边界本身; 需要 D2 明确同意, 改写时在测试里写明出处。

## 8. 转给协调方的知识库与其他疑点

- `VARIABLE_INDEX.md` 的 DM 域表里 RFSTDTC / RFENDTC 的 Type 是 DateTime, 全库只有这两行; `domains/DM/spec.md` 与 meta.yaml 是 Char。协调方已转来核对结果 (索引过期); 检索服务的事实段用的是 Char。对索引 Type / CT 列的回答见 §11。
- `VARIABLE_INDEX.md` 的各域表不含通用变量 (STUDYID / DOMAIN / USUBJID / VISITNUM 等在「通用变量」一节)。单看域表会把一个域的 Req 变量数少算 3 个以上。这是知识库的编排方式, 不是错误, 但对「按属性筛选」的回答有影响。
- 现有事实段对点名变量输出首见域的属性值 (§3 的陷阱), 例如问 PR 域的 VISITNUM, 事实段会给 Exp (本域是 Perm)。既有行为, 不在本线范围。
- 线上检索结果随进程变 (§1)。

## 9. 第二段的工作量与花费

- 工作量: 按推荐方案 (A + B' + Ex, 加 c_06 修法) 约 11 步, 一个工作日; 只做 A + Ex 约半天多。步骤表见 PLAN §6。
- 花钱的调用: 查询 embedding 合计不到 0.01 美元; 端到端答题若做, 6 次 Haiku 5.5, 合计约 0.02 美元 (PLAN §8)。第一段没有调用答题模型。

## 10. 现在的状态

分支 `fix/retrieval-gaps-f1-f2`, 工作区干净, 只有本地提交; main 没动; 没有 push、没有部署、没有派发任何 workflow。

## 11. 协调方追加的问题: sdtm-rag 读不读 `VARIABLE_INDEX.md` 的 Type 列和 CT 列

只读了代码和现有测试, 没有做实验。

**结论: 没有任何代码解析第 2 节 (各域表) 的 Type 列或 CT 列; 它们只作为块的正文被原样切进索引。** 逐处:

| 位置 | 读 `VARIABLE_INDEX.md` 的什么 | 碰不碰第 2 节的 Type / CT 列 |
|---|---|---|
| `scripts/chunkers/variable_index.py` (灌库) | 第 1 节: 逐行解析 7 列 (含 Type), 改写成一句话的块; **第 2 节: 每个域的 `###` 小节整段原文作为一块, 不解析单元格**; 第 3 节: 逐行解析 3 列 (CT 码 / 引用数 / 引用变量), 码要匹配 `^C\d+$` | 不解析; 但第 2 节的表格原文 (含 Type、CT 两列) 就是 63 个域表块的正文, 进 embedding 和 BM25 |
| `scripts/chunkers/terminology.py` | 只读第 3 节, 建「CT 码 → 引用变量」表, 附到术语块上 | 不碰 |
| `scripts/reconcile_meta.py` | 文件头的三个总数; 第 1 节若干变量行的「域数」一格 | 不碰 |
| `scripts/oidscan_evidence.py` (红线闸) | 所有表格行的第一格 (变量名), 当公开词汇白名单 | 不碰 |
| `server/rag.py` | 不读文件; 从**索引元数据**里的 section 名反建「锚点 → 小节」表 (第 1、3 节的 section 名) | 不碰 |
| `server/meta_store.py`、`server/structured_lookup.py`、`scripts/build_meta.py` | 不读这个文件; 变量属性与 CT 码都来自各域 `spec.md` → `meta.yaml` | 不碰 |
| 测试 | `test_variable_index.py` 数块数与第 1、3 节的形状; `test_kb_crossref_completeness.py` 核对第 3 节与各域规格; 没有断言第 2 节 Type / CT 格的内容 | 不碰 |

补充: 各域 `spec.md` 的 CT 写法早已是带短名的 `(NY) C66742` 和 `*`, `scripts/spec_loader.ct_code_of` 与 `build_meta._split_ct` 两种写法都认 (丢掉 `*`), 所以 meta.yaml 与事实段不受索引怎么写的影响。

**两种改法对 sdtm-rag 的含义:**

共同点: 只要 `VARIABLE_INDEX.md` 有任何字节变化, 知识库指纹就变, 本机索引判为过期, 要走一遍「KB 更新」(kb-sync 两条腿建候选 → 两条检索闸 → 升 submodule → 带换数据的部署)。两种改法在流程上没有区别, 代码都不用改, 解析都不会坏。

1. **全量重新生成 (630 行)**: 63 个域表块的正文都变。
   - Type 2 格: DM 域表块里 DateTime → Char, 与规格一致; 模型若读到这块, 不再看到与规格矛盾的类型。
   - CT 列 520 格加短名: 域表块里多出码表短名这些词 (如 NY、AESEV)。BM25 上, 题面出现这些短名时域表块的分数会上升 (不少短名与变量名同形, 例如 AESEV);
     dense 上 63 个块的向量都会变。方向是让域表块更容易被取到, 幅度没有实测。写法与规格块一致后, 模型在两处看到的是同一种写法。
   - 107 格 `—` → `*`: 两个符号都不成词, BM25 基本不受影响; 语义上 `*` 表示「可能受控但还没有码表」, 比 `—` 准确。在 `server/` 与 `scripts/` 里没有搜到把 `—` 当作「无 CT」来判断的代码。
   - 风险: 63 个块同时变, 两条检索闸上可能有个别题的 top5 变化; kb-sync 的闸本来就是为这种情况设的。
2. **改生成器把 CT 格归一后再生成 (3 行)**: 只有 DM 域表块的正文变 (2 格 Type); 文件头日期那一行不在任何块里。检索上等于只有 1 块变化, 两条闸预计逐题不变 (没有实测)。
   代价是索引的 CT 列继续与规格块写法不同 (一处带短名、一处不带, 一处 `*`、一处 `—`)。

从 sdtm-rag 这边看两种都能接; 第 2 种改动面最小, 第 1 种让索引与规格一致但要多看一眼闸上的 top5 变化。与本线的关系: 无论哪种, 我的留出题判定规则 (c) 读域表块里的 Core / Role / Type 行,
Type 那 2 格修正后只会更一致; 本线的推荐做法不依赖索引的这两列。

答不了的部分: 加短名后检索排序实际变多少, 需要建候选库跑闸才知道, 这次没有做。
