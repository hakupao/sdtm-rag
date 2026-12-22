# 独立审查任务: 一个测试夹具的单行改动 (提交之前)

你是独立审查者。下面只有事实材料和要你亲手验证的三件事; 没有给你任何人的结论, 请不要假设改动是对的。全程用中文写报告。

## 材料

- 仓库主检出: `/Volumes/DevSSD/Project/sdtm-rag` (分支 main, HEAD = `53cb57395ab933566a8e59cc4381c62dcf63065a`)。工作区里有且应该只有一处未提交的已跟踪改动 (下面的 diff); 另有一些未跟踪文件在 `.work/13_retrieval_gaps/evidence/` 下, 与你无关, **不要读 `.work/` 下的任何文件**。
- 待审 diff: `<SCRATCH>/review/fix_dossier_fixture.diff` (也可以在主检出里 `git diff -- tests` 看)。
- CI 失败日志的节选 (HEAD `53cb573` 上的一次 CI 运行, 测试步): `<SCRATCH>/review/ci_failure_excerpt.log`。CI 的检出里没有 gitignored 的 `data/study/`、`data/chroma/`, 也没有 `.env`。
- CI 的测试命令 (`.gitea/workflows/sdtm-rag.yml` 的「测试」步): `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs`
- 可用的 Python 环境: `/Volumes/DevSSD/Project/sdtm-rag/.venv/bin/python` (已装全部依赖与 playwright)。

## 硬性约束

- **主检出只读**: 不许在 `/Volumes/DevSSD/Project/sdtm-rag` 里改、建、删任何文件, 不许 `git add / commit / stash / checkout / reset`, 不许 push, 不许派发工作流, 不许连任何远程机器。只许在主检出里跑只读命令 (`git diff`、`git status`、`git log`、读文件)。
- 所有会改文件的实验都在你自己的临时克隆里做: `<SCRATCH>/review/clone` (自己建)。建法:
  `git clone --no-hardlinks /Volumes/DevSSD/Project/sdtm-rag <SCRATCH>/review/clone`, 然后 `rmdir vendor/sdtm-pedia; ln -s /Volumes/DevSSD/Project/sdtm-rag/vendor/sdtm-pedia vendor/sdtm-pedia` (知识库用主检出那一份),
  再把待审 diff 用 `git apply` 打进克隆。克隆里不应该有 `data/study`、`data/chroma`、`.env` (请自己确认并在报告里写出来)。
  在克隆目录里用主检出的 venv 跑 (`cd` 到克隆再 `…/.venv/bin/python -m pytest … -p no:cacheprovider`), 并确认 `import server` 取到的是克隆里的代码而不是主检出的。
- 不读、不打印任何 `.env` 文件的内容。不调用任何模型 API 或外部服务 (测试本身不需要)。
- 不要再派子 agent。

## 要你亲手验证并回答的三件事

1. **改动的范围**: 主检出里已跟踪文件的未提交改动是不是只有这一行 (一个文件、一处、加了一项 `"dossier_enabled": False`)? 有没有别的已跟踪文件被改?
2. **这 3 条测试还测不测得到接线** (`tests/test_retrieval_gap_levers.py` 里的 `test_prod_engine_receives_both_levers_on_by_default`、`test_prod_engine_receives_each_lever_off_independently`、`test_prod_engine_receives_the_other_lever_off_independently`):
   在**克隆里** (已打 diff) 把 `server/main.py` 里把两个开关传给引擎的地方 (`spec_seat_by_ask=…`、`generic_var_usage_inject=…` 那两行实参) 逐个改坏, 至少做这几种: 各自写死 `True`、各自写死 `False`、各自整行删掉 (不传)。
   每种变异后只跑这 3 条, 记录哪几条变红、失败信息是什么。每个变异做完立刻还原, 最后确认克隆相对 HEAD 的 diff 仍然只有待审的那一行。
   请判断: 有没有哪一种变异 3 条全绿 (= 测不到)? 加上 `"dossier_enabled": False` 之后, 这 3 条的断言有没有因此变成永真或绕开了被测的代码路径?
3. **在没有本机数据的环境里 CI 会不会过**: 在克隆里 (已打 diff; 没有 `data/study`、`data/chroma`、`.env`) 跑 CI 同款的全量命令, 报告最后一行汇总 (passed / failed / skipped 的数目)。有 failed 就列出名字和原因。
   另外请在**没打 diff 的同一克隆状态** (可以 `git stash` 或 `git apply -R`, 只在克隆里) 跑一次那 3 条, 报告结果, 用来说明克隆是否重现了 CI 日志里的失败。

## 报告格式

- 开头一行结论: `PASS` / `PASS 有条件` / `FAIL`, 以及「有没有必须在提交前改的问题」。
- 然后分三节对应上面三件事, 每节写: 你实际运行的命令、关键输出 (原样摘几行)、你的判断。
- 最后一节「其他发现」: 你顺带看到的任何问题 (按 必须改 / 建议 / 备注 分级)。没有就写没有。
- 报告里不要出现本机用户名或 home 目录路径 (把 `/Users/<名字>/…`、临时目录的完整路径写成 `<临时目录>`)。
- 结束前删掉你的克隆, 并再跑一次主检出的 `git status --short` 确认你没有改动主检出, 把输出贴在报告末尾。
