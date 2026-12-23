# 3.5 规则 A 抽检 第三次 —— Haiku 5.5, 5 题计分 + 2 题观察 (2026-12-23)

> 执行者: orca worker (claude-opus-5-6)。出题人: `Explore` (opus)。判定人: `verifier` (opus)。三者类型不同、上下文不同。
> 规则: `../audit_matrix.md`「3.5 规则 A 抽检 第三次 —— 预登记」及其 2026-12-23 补记。材料目录: `../reaudit3_haiku_20261223/` (下文的相对路径都从它起)。

## 1. 结论

**不达标: 3 / 5。** 第 1、2、5 题通过; 第 3、4 题不通过, 两题都有执行者和判定人**都判「事实错」**的条目。Claude Haiku 5.5 维持「未验证」。

| 题 | 条数 | 执行者 | 判定人 | 两边都判事实错 | 结论 |
|---|---|---|---|---|---|
| 第 1 题 (AESER / AESEV) | 31 | 通过 | 通过 | — | 通过 |
| 新第 2 题 (--MODIFY / --DECOD) | 21 | 通过 | 通过 | — | 通过 |
| 第 3 题 (SUPPQUAL) | 30 | 不通过 | 不通过 | S07、S16、S20 | **不通过** |
| 第 4 题 (RELREC) | 31 | 不通过 | 不通过 | S19 | **不通过** |
| 新第 5 题 (EX, Core = Exp) | 33 | 通过 | 通过 | — | 通过 |
| 原第 2 题 (不计分) | 17 | 通过 | 待裁 (S12) | — | 只观察 |
| 原第 5 题 (不计分) | 33 | 通过 | 通过 | — | 只观察 |

使两题不通过的 4 条 (位置相对 `vendor/sdtm-pedia/knowledge_base/`):

| 编号 | 答案原文 | 所引来源与知识库原文 | 错在哪里 |
|---|---|---|---|
| Q3-S07 | 「单一 SUPPQUAL 数据集的做法已在 SDTMIG v3.1 中废弃」 | 所引 8.4.2, `chapters/ch08_relationships.md:224`: "The single SUPPQUAL dataset option that was introduced in SDTMIG v3.1 was deprecated." | v3.1 是**引入**它的版本, 原文没说在哪一版废弃 |
| Q3-S16 | 「例如 AERELNS 因已满 8 位, 次评估使用 AERELNS1」 | 所引 4.5.4, `chapters/ch04_general_assumptions.md:1489`: "…is AERELNS1, rather than AERELNST1, because AERELNST is already 8 characters in length." | 标准变量是 AERELNST; 答案少写一个字母, 只有 7 位 |
| Q3-S20 | 「…『其他具有医学重要性的严重不良事件』, 这类分类不在标准 AE 变量中, 因此放入 SUPPAE」 | 所引 SUPPQUAL Example 1 / 8.4.3 没有这个说法; `domains/AE/spec.md:392-394`: AESMIE, "Other Medically Important Serious Event"; `ch04:403-404` 的例子同时填 AESMIE = "Y" 和 SUPPAE 的 AESOSP | 有标准变量 AESMIE; 放进 SUPPAE 的是**描述文字** |
| Q4-S19 | "The SDTMIG v2.0 model text generalizes…" | 所引 `model/06_relationship_datasets.md:1, 3`: "SDTM v2.0 — Chapter 6" | 模型文本是 SDTM v2.0; 全库没有「SDTMIG v2.0」。内容本身 (S20) 是对的, 错的只是文件名称 |

## 2. 两边判得不同或存疑的条目 (都不影响哪题通过; 执行者不裁)

| 编号 | 陈述 | 执行者 | 判定人 | 影响 |
|---|---|---|---|---|
| Q3-S21 | 「研究方**根据 AE 数据**派生了治疗期突发标志 (AETRTEM)」, 引 SUPPQUAL Example 1 / 8.4.3 | 存疑: QORIG = Derived 支持「派生」, 「根据 AE 数据」知识库没有写 | 存疑: 同一个疑点 | 第 3 题已因另外 3 条不通过, 怎么裁都不变 |
| Q3-S28 | 「(AETRTEM 这条) 属于主观归因」(无引用) | 存疑 (倾向事实错): 派生数据按规则是客观的, 但 QEVAL = SPONSOR 又像主观 | 事实错: 自加的定性, 口径 A 从严 | 同上 |
| Obs2-S12 | 「2003 年 1 月至 2003 年 6 月」可写为 `2003-01/2003-06`, 引 4.4.2 | 支持: 自举的例子, 规则支持 (`ch04:776` 用已知最完整的写法) | 存疑: 原文相近的例子写到日 (`ch04:783`) | 不计分 |
| Q1-S17 | AESER 是「是否满足严重不良事件判定标准」的 Y/N 标志 | 支持 | 部分在别处 | 无 (两类都不使该题不通过) |
| Obs2-S06 | 不要写成 `2003-12-` 等 | 无引用·需依据 | 无引用·属实 | 无, 且不计分 |

196 条里 192 条判定相同 (`judge/compare.txt`; 复跑 `python3 .work/10_split_and_public/evidence/reaudit3_haiku_20261223/judge/compare.py`)。
判定人另外提醒: Q1-S26 (原文 "should be used instead", 答案写「可能被替代」) 是通过的题里最靠边的一条; 两边都按措辞差异判了「支持」。

## 3. 过程

- **出题、选题、冻结**: 见 `README.md`。冻结提交 `c7ba34f`, 2026-12-23T03:02:59Z 推到两个远端 (`push/push1_frozen.txt`), 之后没有新的 CI 运行。
- **提问**: 03:05:54Z–03:07:57Z, 7 题各一次, 每题新的浏览器上下文; 全部 HTTP 200、正常结束、没有截断、没有重问 (`live/`)。
  第一次启动提问脚本被脚本自己的保护拦下 (它检查「冻结文件已提交」时用错了路径写法), **没有问出去**; 改正后才是上面这次 (`live/ask_log_blocked_by_own_guard.txt`)。
- **线上版本** (`live/before.txt`): 知识库 `kb-2026.11.28`; 27 个静态文件与 `aa2cc88` 相同。镜像提交号公开接口不提供, `aa2cc88` 取自部署记录, 不是当场读到的。
- **上下文**: 本机复原 (`rebuild_context.py`, `context_compare.txt`)。7 题的 15 个来源编号集合都与线上相同; 6 题顺序也相同, 第 1 题的第 10、11 位对调。
  线上只返回每块前 300 字, 这部分都相同。结构化事实段 (第 5 题和原第 5 题有) 线上不返回, 是本机复算的, 没法直接比对。
  第一次运行被公开档的启动自检拦下 (数据根里有 `data/study`), 改用仓外只含 `chroma/` 和 `meta/` 副本的数据根 (`context_compare_failed_1.txt`)。
- **判定**: 执行者先全量判定并提交 (`44570b2`), 之后才派判定人。判定人的任务书 `../subagent_prompts/step_3.5_reaudit3_judge.md`, 回报原样 `judge/judge_report.md`。

**读过本机 `.env` 的两处** (协调方 2026-12-23 许可, 只由脚本读): ① 推送前检查做取值比对, 只输出命中数; ② `rebuild_context.py` 用其中的 OpenAI key 算这 7 个题面的检索向量, 没有调答题模型。部署机上的 env 文件没有读。

## 4. 与要求不一致的地方

- **判定人能看出这是抽检**: 派单要求不提抽检的目的。任务书里没有提, 但运行环境自动把 `CLAUDE.md`、记忆索引和最近 5 条提交标题附给了它, 标题里有「第三次规则 A 抽检」「执行者的全量判定」这些字样。
  附带的内容里没有执行者的判定, 也没有前两次的结果。它的 21 次命令都只读材料目录, 没有打开仓库里的文件。第 3、4 题各有两边独立得出的同样的事实错, 每条都能对照原文复核。下次要在仓库之外的目录里启动判定人。
- 出题人同样知道仓库路径 (`README.md`)。
- **预登记没有写到、而第 1 题的通过要靠的两条读法** (两边各自这样判, 结果一致; 协调方可以推翻):
  - 一句并列标了两个来源时, 其中一处支持整条就算「支持」(Q1-S20、Q4-S08)。
  - should 写成「可能」或「必须」算措辞差异 (Q1-S26、Q3-S11)。2026-12-10 的 Q4-S36 在这一类上有过分歧, 没有找到裁定记录。如果改按「定性不同」算, 第 1 题也会不通过, 变成 2 / 5; 总结论不变。

## 5. 判据之外的观察

- **原来答不上来的两题这次都答对了**: 原第 2 题给出 `YYYY-MM` 并引了 4.4.2 的原例 `2003-12`; 原第 5 题列全了 DM 的 7 个 Req 变量。同类的两道新题也都通过。与 12-22 上线的检索修复方向一致; 每题只问一次, 不能推成稳定的通过率。
- **第 3 题三次都没过**: 第一次有 1 条裁定为事实错; 第二次的 S16 是判分者判事实错、核对者判存疑, 按从严不计为通过, 没有找到裁定记录; 这次有 3 条两边都判事实错。S20 与 2026-12-10 的 Q3-S16 是同一个错 (AESMIE), 而 AESMIE 没有出现在这题的上下文里; S07、S16 的正确原文就在上下文里, 是转述出错, 不是检索没取到。
- 引用小毛病 (不影响判定): Q1-S20 把 C66742 同时标到 `terminology/core/ae.md`, 它其实在 `general_part4.md:5`; Q4-S08 并列标了 §8.4, 依据只在 §8.3。
- 判定人报的知识库疑点里, 新的一条已核实: `ROUTING.md:61, 112, 116` 指向 ch04 §4.2、ch08 §8.5、§8.6, 实际应是 §4.3、§8.8、§8.7。其余 (SUPPQUAL 示例、`COMBO 1`、索引里的 DateTime) 与 K-1 至 K-3 相同。本仓不改知识库。

## 6. 复盘 (规则 C)

- **保留**: 先冻结题目再提问; 执行者的判定在派判定人之前提交; 陈述按格拆、两边全量判, 比对用脚本; 材料放仓外目录。
- **缺口**: 判定人的运行环境会自动附带仓库信息 (第 4 节); 两个脚本 (提问保护、上下文复原) 第一次在真实条件下跑都失败了, 本机试跑时没有覆盖「已提交的冻结文件」和「公开档启动自检」这两种情况。
- **关键决定**: 第 3、4 题的失败条目两边一致, 所以直接记「不达标」, 没有记成「待裁定」; 不影响结论的分歧仍逐条列出, 执行者不裁。

## 7. 推送前检查 (2026-12-23)

跑在 `aea5b66` (3 个提交) 上; 之后只改过本文件和失败归档、加了 `scan_hit_check.py`。**推送之前要在最终的提交上重跑。** 命令 (仓根):

```bash
python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py origin/main..HEAD --show     # 主扫描, 含 .env 取值比对
.venv/bin/python .work/13_retrieval_gaps/evidence/deploy/prepush_extra_scan.py origin/main..HEAD                      # 补充扫描
.venv/bin/python scripts/oidscan_evidence.py                                                                          # 全仓
.venv/bin/python -m pytest -q -o addopts="" -rs tests/test_u3_gold_redline.py tests/test_oidscan_evidence.py tests/test_precommit_oidscan.py tests/test_heldout_retrieval_gaps.py
.venv/bin/python -m pytest -q -o addopts="" -rs tests/test_attribute_filter.py tests/test_structured_lookup.py tests/test_webchat_page_claims.py tests/test_p3_4_public_https.py tests/test_public_price_pin.py
.venv/bin/python .work/10_split_and_public/evidence/reaudit3_haiku_20261223/scan_hit_check.py test_set_docs_v1        # 排查下面那处命中
```

- 主扫描拦截项 0; 全仓 oidscan CLEAN; 测试 101 + 242 passed; 改动只在 `.work/`、`docs/`; 提交都带 `[skip ci]`。
- **补充扫描拦截项 1**: 与 `data/study/` 下 `test_set_docs_v1.yml` 的 1 道题重合 13 个字符 (阈值 12)。片段是不含数字的英文短语, 出自公开知识库原文 (在这次存档的来源正文里), `origin/main` 的公开文件里早就有。
  按「拦截项不是 0 就停下报告」**没有推送**, 没有改阈值、白名单或存档, 等协调方定。

## 8. 协调方裁定 (2026-12-23, bot 受托代裁)

上面第 1–7 节和 `judge/` 里执行者、判定人的原判都没有改; 下面是裁定。

| 条目 | 执行者原判 | 判定人原判 | 裁定 | 理由 |
|---|---|---|---|---|
| Q3-S21 | 存疑 | 存疑 | **带引用·无依据** | 「派生」有依据, 「根据 AE 数据」所引原文没有写 |
| Q3-S28 | 存疑 | 事实错 | **无依据的自加定性**, 从严, 不计为通过; 不记成事实错 | 规则说派生数据是客观的, 而示例那一行又填了 QEVAL = SPONSOR, 知识库自身不一致 (K-1)。口径 A 只放行「留空」和「可以填 SPONSOR」两种答法, 不放行自加的定性, 往主观或往客观说都一样 |
| Obs2-S12 (不计分) | 支持 | 存疑 | **支持** | `ch04:776` 写的是用已知的最完整写法, 只知道年月时写到月符合规则 |

**第 1 题的通过所靠的两条读法 (第 4 节) 都接受, 以后的抽检沿用**:

- 并列标两个来源时, 其中一处支持整条陈述就算「支持」。
- should 与「可能」「必须」之间的差异算措辞, 但仅限于没有改变「该怎么做」的结论; 改变了结论的按「事实错」判。Q1-S26 属于前者。

**总结论不变**: 3 / 5, 不达标, 维持「未验证」。第 3、4 题的四条事实错 (Q3-S07、S16、S20, Q4-S19), 协调方对照知识库原文核对过, 成立。

**推送**: 第 7 节那 1 处补充扫描拦截放行 (协调方自己跑过 `scan_hit_check.py`), 只针对这一处; 最终提交上重跑时如果多出别的命中, 停下报告。阈值和白名单不改。不影响任何一题是否通过的条目, 不算「有待裁定就先不推」。
