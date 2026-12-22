# 上线第 3 步 (只构建) attempt 1 —— 失败: CI 的测试步 3 条用例红 (2026-12-22)

## 输入

- main = 两个远端的 main = 合并提交 `53cb57395ab933566a8e59cc4381c62dcf63065a` (`e382539` + 分支 `760edca`, `--no-ff`, `[skip ci]`)。
- 派发 (只这一次): 2026-12-22T12:55:50Z, `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → HTTP 204。

## 产物

- 运行 id **361** (头提交 `53cb573`)。job 729 `deploy`: 12:55:54Z → 13:01:10Z, **failure**; job 730 `deploy_public`: skipped。
- 步骤: checkout success → **测试 failure** → 登录镜像仓库 / 确定标签 / 构建并推送 / 之后所有部署类步骤 全部 skipped。**没有构建出镜像**, 镜像仓库里没有 `53cb573` 这个标签。
- CI 测试: `3 failed, 4049 passed, 60 skipped, 3 deselected` (日志第 1117 行)。Playwright 安装 33 秒; 浏览器用例被跳过 0 条 (60 条跳过都是 `local_data` / 没有索引 / 没有 KB tag 这三类, 与 run 311 的 60 条同类)。
- 原始日志: `../deploy/ci_run361_job729.log` (1170 行; 密钥形状 0、`/Users` 路径 0、内部域名 0)。

## 技术判定

失败的 3 条都在分支新增的 `tests/test_retrieval_gap_levers.py` 里, 同一个原因:

- `test_prod_engine_receives_both_levers_on_by_default`
- `test_prod_engine_receives_each_lever_off_independently`
- `test_prod_engine_receives_the_other_lever_off_independently`

它们共用的 `boot` 夹具 (第 358 – 393 行) 真的跑一遍 `server.main.lifespan`, 只把引擎、路由、SpecLoader、MetaStore、新鲜度检查换成了替身, 没有关研读包。
`dossier_enabled` 默认是 True; CI 的检出里没有 gitignored 的 `data/study/st01/`, 于是 `maybe_build_dossier` 按设计拒绝启动:
`RuntimeError: dossier_enabled=true 但目录缺: docs=…/data/study/st01/docs cards=…/data/study/st01/cards` (`server/main.py:135`, 日志第 907 / 960 / 1013 行)。

仓里调用 `lifespan(` 的测试文件一共 6 个 (`grep -rlE 'lifespan\(' tests`)。另外 5 个 (`test_docs_engine_parity.py`、`test_main_study_docs_wiring.py`、`test_main_signal_wiring.py`、
`test_main_study_lookup_wiring.py`、`test_validate_study_endpoint.py`) 里都有 `local_data` 标记 (各 3 / 8 / 3 / 11 / 1 处), 在 CI 上自动跳过; 没有一个文件是靠关掉研读包在 CI 上真跑 lifespan 的
(这 6 个文件里 `dossier_enabled` 出现 0 次)。我只数了每个文件的标记数, 没有逐条核对「每个调用 lifespan 的用例都带标记」。这 3 条既没有带标记, 也没有在夹具里关掉研读包。

本机复现 (不改任何文件, 只用环境变量把研读包目录指到不存在的地方):

```sh
SDTM_RAG_DOSSIER_DOCS_DIR_OVERRIDE=/nonexistent-ci-sim .venv/bin/python -m pytest tests/test_retrieval_gap_levers.py -q -o addopts="" -k prod_engine_receives
#   → 3 failed (同一个 RuntimeError)
SDTM_RAG_DOSSIER_DOCS_DIR_OVERRIDE=/nonexistent-ci-sim SDTM_RAG_DOSSIER_ENABLED=false .venv/bin/python -m pytest tests/test_retrieval_gap_levers.py -q -o addopts="" -k prod_engine_receives
#   → 3 passed
```

在没有数据的干净克隆里的验证 (等价于 CI 的检出; 主检出一个字没改):

```sh
git clone --no-hardlinks <主检出> <临时目录>/ciclone     # 头提交 53cb573; 克隆里没有 data/study、data/chroma、.env, data/ 下只有 meta
ln -s <主检出>/vendor/sdtm-pedia <临时目录>/ciclone/vendor/sdtm-pedia   # KB 用主检出那一份
cd <临时目录>/ciclone; PY=<主检出>/.venv/bin/python          # 已确认 import server 取的是克隆里的代码
$PY -m pytest tests/test_retrieval_gap_levers.py -q -o addopts="" -p no:cacheprovider -k prod_engine_receives
```

| 克隆的状态 | 结果 |
|---|---|
| 不改 | `3 failed`, 3 条都是同一个 `RuntimeError: dossier_enabled=true 但目录缺` —— 与 CI 相同, 说明克隆等价于 CI 的环境 |
| 只在克隆里给夹具加 `"dossier_enabled": False` (修法 1, 一行) | 那 3 条 `3 passed`; 整份 `tests/test_retrieval_gap_levers.py` `58 passed` |
| 同上, 再跑 CI 同款的全量命令 (`-m "not slow" -q -o addopts=""`) | `4053 passed, 59 skipped, 3 deselected`, **0 failed**。CI 那次是 `3 failed, 4049 passed, 60 skipped`: 3 条转绿; 另有 1 条从跳过变成通过, 是因为克隆里链过来的 KB 带 `kb-*` tag (CI 的浅克隆不带), 与修法无关 |

没有验证的: 修法没有在真正的 CI runner 上跑过 (Python 3.12 的 runner 镜像、Playwright 的浏览器用例在克隆里是用本机 venv 跑的)。

为什么之前没有发现: 这条分支只有本地提交, 从没有上过 CI; 本机有 `data/study/st01/`, 全量 pytest 一直是绿的 (合并后的树上 `4112 passed`, 跳过 0)。第二段汇报 §13 写过「没有跑的: CI (没有 push)」。
任务说明第 1 步要求的「合并后本机全量 pytest」也查不出这一类 (本机有数据)。

## 业务判定

- **是测试对环境的假设错了, 不是产品代码的缺陷**: 失败发生在测试夹具启动 lifespan 的途中, 还没有走到断言; 产品代码按设计在缺目录时拒绝启动。产品代码 `35e2917` 的行为没有新信息。
- 但这一关的判据 (「CI 测试全部通过」) **没有满足**, 镜像也没有构建出来 → 第 4 步及之后都做不了。
- 线上没有动过: 失败后的快照 (`../deploy/snap_1_after_run361.txt`、`snap_1_extra.txt`) 与开工前逐行相同 (两个站都是 `b31d27a`, 启动时间、重启计数、数据根、连接器都没有变)。
- 模型调用: 0 次, 0 美元。

## 下一 attempt 的输入 (要协调方决定; 执行会话没有自己做)

修法候选 (都只动 `tests/`, 不进镜像; 部署路径上的文件仍与 `35e2917` 逐个相同):

1. **推荐**: 在 `boot` 夹具的 `settings.model_copy(update={…})` 里加一项 `"dossier_enabled": False`。这 3 条测的是两个检索开关传没传进引擎, 与研读包无关; 关掉后 CI 上也会真跑 (已在无数据的克隆里验证, 见上表)。lifespan 在研读包之后要用到的 SpecLoader、MetaStore、GraphEngine、新鲜度检查, 夹具都已经换成替身。
2. 备选: 给这 3 条加 `@pytest.mark.local_data` (仓里另外 5 个文件用的就是这个做法)。没有验证过。代价: CI 上跳过, 「开关在生产接线里生效」在 CI 上没有人守 (本机仍跑)。

之后要重走的步骤: 新提交 (只改 `tests/test_retrieval_gap_levers.py`, 带 `[skip ci]`; 只改 `tests/` 本来也不触发工作流) → 本机全量 pytest + 上面的「缺目录」复现命令 (应 3 passed) → 重新比一遍部署路径对 `35e2917` (新的头提交号就是镜像标签) → 推送前扫描 → 推送 (头提交带 `[skip ci]`, 推后照样盯运行列表) → **第二次**派发只构建。
这需要协调方放行两件任务说明里没有授权的事: 往 main 加一个新提交并推送; 第 3 关派发第二次 (说明写的是「每一关只派发一次, 失败不重试」)。

## 后续 (attempt 2, 2026-12-22)

协调方放行了修法 1 与第二次派发 (bot 受托代裁)。改动一行, `verifier` 独立审查 PASS (`../deploy/REVIEW_fix_dossier_fixture.md`: 只有这一行; 15 种接线变异全部被这 3 条抓到; 无数据克隆里 CI 同款全量 0 failed)。
提交 `aa2cc88`, 推送后第二次只构建 run 362 **success**: CI `4052 passed, 60 skipped`, 那 3 条转绿; 镜像 `aa2cc88eaf6a…`, digest `sha256:adf244a976a9…`。详见 `../deploy/DEPLOY.md`「第 3 步之二」。
