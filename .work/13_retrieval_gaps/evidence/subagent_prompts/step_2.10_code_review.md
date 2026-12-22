# 派单: 独立代码审查 (规则 D)

请对分支 `fix/retrieval-gaps-f1-f2` 相对 `main` (提交 `f93144d`) 的**产品代码与测试改动**做一次独立代码审查。全程用中文汇报。
你是审查者, 不是实现者: 只读, 不改任何文件, 不提交。

## 范围

仓库: `/Volumes/DevSSD/Project/sdtm-rag`。看改动:

```bash
git diff f93144d HEAD -- server eval/run_eval.py eval/heldout_gaps tests
```

涉及文件: `server/attribute_filter.py` (新)、`server/structured_answer.py`、`server/structured_lookup.py`、`server/meta_store.py`、
`server/rag.py`、`server/config.py`、`server/main.py`、`eval/run_eval.py`、`eval/heldout_gaps/` (新)、
`tests/test_attribute_filter.py`、`tests/test_domain_attribute_facts.py`、`tests/test_retrieval_gap_levers.py`、
`tests/test_heldout_retrieval_gaps.py` (新), 以及 `tests/test_structured_lookup.py` 里新增的一段注释。

## 这次改动要做的事 (需求, 不是结论)

SDTM 知识库问答服务 (FastAPI + Chroma + BM25)。两处检索缺口:

- **F-2**: 用户问「某个域里哪些变量的某属性 (Core / Role / Type) 等于某值」答不上。做法: (a) 结构化事实段在这类问法下列出该域变量按属性分组的清单,
  取值必须来自**该域自己的记录** (同一个变量的 Core / Role 在不同域可以不同), 并写明出处文件; 题面认出了域时, 「点名变量」那一行也用该域的取值;
  (b) S1 结构化直查给域规格文件的注入席位, 先给题面点名的变量 / 按属性值筛出的变量, 席位数不变。
- **F-1**: 题面用 `--XXX` 通用变量写法问规定 / 用法时, 规定所在的第 4 章小节有时取不到。做法: 这类题 (分布题除外) 补第 4 章文件内排名最高、且尚未取到的最多 3 块。
- 三个新开关, 镜像里默认开, 在 `server/main.py` (生产) 与 `eval/run_eval.py` (评测) 两处接线; 关掉应回到改动前的行为。
- 约束: 不改系统提示词; 既有测试不许为了通过而改 (只允许在 `tests/test_structured_lookup.py` 的一条测试上加说明)。

项目规则请读 `CLAUDE.md` 与 `docs/RULES.md` (规则 5 ~ 6: 红线类改动要变异验证; 闸失效的几种成因 —— 抽取端变空、只断键不断值、只断相对关系、输入无分辨力)。

## 请重点看

1. 正确性与边界: 有没有逻辑错误、漏掉的分支、对既有行为的意外改动 (开关关着时是否真的等于改动前)。
2. 「本域取值 vs 首见值」有没有哪条路径仍然用了首见值。
3. 触发条件 (词表与几个守卫) 的误触发 / 漏触发风险, 尤其是英文日常用词。
4. 新测试是否真的在测东西: 按 `docs/RULES.md` 规则 6 的成因逐类看, 有没有恒真断言、输入无分辨力、只断了一个方向的开关。
   你可以自己做变异验证 (改坏一处、跑相关测试、**用保存的原始字节还原**, 还原后 `git status` 必须干净); 做了请给出变异内容与结果。
5. 性能与失败路径: 请求期新增的 Chroma / BM25 调用次数, 异常会不会漏成 502 或被吞掉。
6. 可读性与注释是否与实现一致 (注释说的和代码做的有没有脱钩)。

可以跑的命令 (都在仓根):

```bash
.venv/bin/python -m pytest tests/test_attribute_filter.py tests/test_domain_attribute_facts.py tests/test_retrieval_gap_levers.py tests/test_heldout_retrieval_gaps.py tests/test_structured_lookup.py tests/test_structured_answer.py -q -o addopts=""
```

不要跑需要联网 / 调 API 的东西 (不要跑 `eval.run_eval`、`eval.heldout_gaps.check` 的命令行)。不要 push, 不要动 main, 不要读写任何 `.omc/` 目录。

## 输出

按严重度分级 (CRITICAL / HIGH / MEDIUM / LOW) 列出发现, 每条给: 文件与函数名、问题、为什么是问题、建议。
最后给一个结论: PASS / PASS 有条件 / FAIL, 并说明你实际跑了什么、没验证什么。
