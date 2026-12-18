# 汇报: 问答站文案长尾整理 (2026-12-18, task_60cace430500)

只做了本地提交，没有 push、合并或部署。分支 `hakupao/webchat-copy-cleanup`，基于 `e62353e`。

## 1. 提交列表
| 提交 | 内容 | CI |
|---|---|---|
| `069a432` feat(webchat) | 文案长尾改为书面语；私有档标签补齐三语；额度徽标用词；测试同步（运行时路径） | 会触发 |
| `7a3ed35` docs(12) | run 289 独立审查、文案审查与规则 A 抽检、CHANGES、截图、project_details 测试数、retro | `[skip ci]` |
| `0b14dbc` fix(webchat) | 「首轮判定未收到」中文格沿用原句（私有档中文界面零变化） | 会触发 |
| 头提交 docs(12)（`git log -1`） | 确认复核原文（PASS）、本汇报、最终测试输出、进度 | `[skip ci]` |

## 2. 文案改动清单
- 全部清单在 `CHANGES.md`（同一目录），由 `scripts/` 中的脚本逐格比对生成，不是手抄。
  - **第一节**：私有档中文界面逐句「原文 → 新文」，共 83 行，与 `webchat/tests/zh_reworded_2026_12_18.json`（109 条，含公开档）是同一份数据。
  - **第二节**：中、英、日三语逐格对照，共 250 格。
  - **第三节**：`notices.js` 拒绝提示表的差异。
- 规则：
  - 中文格用全角标点（，；：（）「」），人称「你」改为「您」，口语改为书面语。
  - 日文格的括号和冒号用全角；英文格用半角，并去掉口语。
  - 「·」只用作短标签之间的分隔。
- 私有档英文和日文界面原有的未翻译标签全部补齐（改前红单见 `s1_red.txt`：英文 42 处、日文 25 处）。
  - 新增 39 个三语 key：`scope.*`、`dossier.*`、`corpus.*`、`grounding.*`、`pdf.*`。
  - 例如：「CDISC 標準」改为 "CDISC standards" / 「CDISC 标准」；「判定: 標準」改为 "Routed to: Standards" / 「判定：标准」 / 「振り分け先：標準」。
- 承诺类句子只改了标点和不影响语义的措辞，共 44 格。逐句对照记在 `p3_4c_productize.md` 末节的「补记 (2026-12-18)」，两个指纹已重算。

## 3. 额度徽标用词
**选定：**
- 中文：「今日免费剩余 9/10 次 · 09:00 重置」
- 英文："Free questions left today: 9/10 · resets at 09:00"
- 日文：「本日の無料残り 9/10 問 · 09:00 にリセット」

徽标的 title（悬停提示）写明「每日 UTC 0 点重置，徽标显示的是您设备所在时区的时刻」。这句已纳入承诺指纹。

**未选的候选：**
- (a)「今日免费 9/10 题 · UTC 0 点重置」：徽标上的时刻按设备本地时区显示，再写 UTC 会和旁边的时刻对不上（例如东京显示 09:00）。
- (b)「剩余 9 次（每日上限 10 次）」：信息最全，但比选定方案长一截，在 641 px 宽的顶栏里放不下的风险更大（此候选未实测）。
- (c) 保持「题」：说明页和「关于」页用的是「次 / questions / 問」，单位不一致。

**选定理由：**
- 明确写出「剩余」和每日上限。
- 单位与说明页一致。
- UTC 写在 title 中，不和本地时刻冲突。
- 三种语言都通过了窄屏测试和 641–1280 px 的顶栏几何测试。

## 4. 测试结果
| 测试 | 结果 | 命令 / 输出文件 |
|---|---|---|
| 前端 node | 164/164 通过 | `node --test webchat/tests/*.test.mjs` → `node_final.txt` |
| 后端，与 CI 相同的环境（无 Playwright、无 `data/study`、无索引） | 3723 通过 / 63 跳过 / 3 未选 | `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs` → `pytest_ci_equiv.txt` |
| 后端，安装 Playwright（含两档三语浏览器测试） | 3839 通过 / 60 跳过 | 同上 → `pytest_with_playwright.txt` |

- 63 个跳过的原因：研究数据 54 个、索引 5 个、Playwright 3 个、kb tag 1 个。已按此写进 `docs/project_details{,_CN}.md`。
- 以上为最终工作树 (与提交内容相同) 上的复跑结果, 2026-12-18。

## 5. 截图路径
- `.work/12_content_polish/evidence/copy_longtail/shots/`：公开档 5 张、私有档 3 张，各有中英日三语，共 24 张。
  - `checks.json` 记录每张截图的残留扫描结果：全部为 0。
  - 控制台报错 3 条，都是额度用完桩预期的 429。
- `readme_before/` 与 `readme_after/`：README 首图（`docs/assets/screenshots/qa-*.png`）重拍前后的对比。
- 截图里没有出现 <内部域名>；整个 diff 用 grep 查也是 0 处。

## 6. 独立审查结论（规则 D）
- **run 289 部署记录**（`oh-my-claudecode:verifier`，报告见 `../deploy/REVIEW_run289.md`）：PASS 有条件。
  - 记录与原始日志不符的地方：轮询窗口实际约 410 s；top5 在 CDISC 1 题、study 3 题上有差异（"0 差"只对 recall 成立）；iso 文件与 run 285 的完全相同。这几处已在 `DEPLOY.md` 末节「独立审查后更正」中更正，原文没有删。
  - `hash_check.sh` 已加固：n=0 时，或有任何文件不同时，退出码为 1。
  - 审查方无法核实的项目：私有站哈希、Gitea 运行记录、nft 规则、oidscan。这些需要 VM 或 Gitea 权限。
- **文案改动**（`oh-my-claudecode:critic`，报告见 `step_copy_audit.md`）：
  - 规则 A 抽检：预登记的 15 条样本 15/15 通过，承诺句 40/40 通过；没有新增绝对化用语。另有 8 条承诺句对照服务端代码核实，都属实。
  - 中等问题 2 条、低等问题 7 条。其中中 1、中 2 和低 2–7 已修，低 1、低 8 有意不改。确认复核 (同一审查方) 结论: **PASS**, 见 `step_copy_audit.md` 末节。

## 7. 需要主人拍板的事项
1. **是否上线。** 头提交是 `[skip ci]`，所以 push 本身不会触发部署，需要手动派发，按「只构建 → 测试端口 → 正式部署」进行。`069a432` 改的是运行时路径。公开部署开关开着时，正式部署会连带部署公开站。
2. **新的浏览器闸在 CI 中不会运行。** CI 没有安装 Playwright（3 个跳过），所以私有档英文无中日文、日文无中文这两道闸只在本机运行。是否让 CI 安装 Playwright，需要决定。
3. **服务端下发的字串仍未翻译。** 包括研读包闸的原因（中文）、422 的 detail，以及 `dossier.attached` 中的 `{reason}` 内部码（例如 `auto:mapping`）。要根治，需要服务端改为返回 code。这次要不要做？
4. **私有档登录页（`server/auth.py`）只有中文。**
5. **审查留下的两条低等问题：**
   - 低 1：英文 `pdf.hint` 无法写出字面标记「画面目視判読」，因为测试禁止英文格出现 CJK。
   - 低 8：`about.source.p` 中的「由 CDISC…整理而成」可能被读成「由 CDISC 整理」。这是承诺句，改动需要重算指纹。
6. 自带 key 时，徽标不显示时刻，但 title 仍然提到「徽标显示的时刻」。
7. **`docs/PROGRESS.md` 中的回滚镜像仍写 `66cb55d`。** 本轮未上线，所以没有改 PROGRESS。
8. **私有档第 2 题有一大块空白**，位于「画面页：未附图」上方，见 `shots/prv_*_02_badges_top.png`。是否为既有问题尚未核实。本轮在 `pdfpages.js` 只把写死的字串换成了 `t()`，没有改布局。

## 8. 失败归档（规则 B）与收尾
- 本轮没有需要归档的失败 attempt。出现过的问题都在同一轮里修掉了：
  - 测试改了文案，断言没有跟上。
  - 预先存在的 stream_render locale 失败：2026-12-10 起非中文浏览器默认显示英文，测试没有设定 zh-CN。
- 过程记录在 `.work/12_content_polish/PLAN.md` 和 `_progress.json`。retro 在 `docs/retrospectives/RETROSPECTIVE_copy_longtail.md`。
- pre-commit 红线闸用临时软链 `data/study` 指向本机的真实数据，扫描结果 CLEAN。软链在提交后已删除。没有使用 `--no-verify`。

---

# 第二轮 (2026-12-18, 裁定为「bot 受托代裁」)

仍然只做了本地提交，没有 push，也没有部署。各项裁定记录在 `PLAN.md` 末节的「第二轮」。

## 新增提交
| 提交 | 内容 | CI |
|---|---|---|
| `9f3aafe` feat | 服务端字串改为 code；登录页三语；CI 安装 Playwright；修复画面页上方空白；`about.source.p` 与 `quota.rulesByok` 文案；README 测试数 | 会触发（运行时路径，含 workflow 本身） |
| 头提交 docs（`git log -1`） | 审查原文、本节、CHANGES_round2、截图、project_details、retro、进度 | `[skip ci]` |

## 各项结果
1. **CI 安装 Playwright（bot 受托代裁）**
   - 「测试」步按固定版本安装 `playwright==1.66.0`，只下载 headless chromium（`--with-deps --only-shell`）。
   - pytest 输出经 `tee` 保存，再用 grep 检查：只要有 playwright 或 chromium 原因的跳过，就判失败。这样私有档两道浏览器闸（英文界面无中日文、日文界面无中文）在 CI 中一定会运行。
   - 触发条件、job 的 if、部署步骤和公开部署开关都没有改动，`tests/test_workflow_conditions.py` 守卫着这一点。
   - **耗时：**
     - CI runner 镜像里的耗时**没有实测**：开发机没有 docker。
     - 本机全新下载 chromium 加 headless shell 用了 42.6 s；CI 只下载 headless shell（约 103 MB），实际会更少。Linux 的 apt 依赖安装时间未知。
     - 浏览器测试使全量 pytest 多用约 46 s（150 s → 196 s）。
     - 合计估计 1–2 分钟。工作流会打印「playwright 浏览器安装耗时: N 秒」。如果第一次运行超过约 2 分钟，建议加 `~/.cache/ms-playwright` 缓存。
2. **服务端字串改为 code**
   - **核验原因：** `dossier_gate` 新增 `reason_codes`，code 为 `empty_answer`、`unknown_oids`（带 count 和 oids）、`lang_mismatch`（带 observed 和 expected）。原来的 `reasons` 中文句保留，供日志和老前端使用。
   - **422：** 空问题返回 `question_empty`；私有档未知模型返回 `model_not_allowed`，并带 `allowed`。
   - **研读包 `{reason}`：** `forced_on` 显示为「手动开启」，`auto:domain+scope` 显示为「自动载入（映射类问题）」。
   - **兜底：** 不认识的 code 一律显示兜底句并带上 code，例如「未识别的原因（x）」「其他（x）」「请求被拒绝（x）。」。没有 `reason_codes` 的老存档仍显示原句。
   - **测试：**
     - node：三语断言和原型链键测试。
     - pytest：`reason_codes` 与 `reasons` 一一对应；前后端 code 表对钉（`tests/test_frontend_reason_codes.py`）。
     - 浏览器：桩改为与服务端相同的形态（reasons 用中文句），断言英文界面出现英文原因句，且没有中日文。
   - **仍保留英文字串：** 502 的 `Retrieval/LLM service temporarily unavailable.` 和流内 error 事件的 message。它们不在本轮裁定范围内，见「上线注意」第 4 条。
3. **登录页三语**
   - `login_lang` 读取 Accept-Language，按 q 值取首选：zh* 用中文，ja* 用日文，其余用英文；没有这个头时用中文。这与主界面的 `pickLang` 相同，有对钉测试。
   - 页面标题、标题栏、口令框、按钮、错误提示和 429 都有三语，响应带 `Vary: Accept-Language`。
   - 限制：主界面里手动选择的语言存在 localStorage，服务端读不到，所以登录页只跟随系统语言。
   - 截图：`.work/12_content_polish/evidence/copy_longtail/login/`，包括中、英、日、法语回落英文，每种都有错误态。
4. **审查遗留的两条低等问题**
   - **低 1 接受现状（bot 受托代裁）。** 英文 `pdf.hint` 不写出字面标记「画面目視判読」，原因如下：
     - 英文格有「不得出现中日文」的测试，这是防止漏译的主闸，不值得为一个标记开例外。
     - 英文句已写出 “… p.NN” 的页码形态，用户仍能把答案中的出处和下方页面对上。
     - 这个标记是日文研究资料原文的字样，不属于界面文案。
   - **低 8 已改写**，三语主语统一为 sdtm-pedia 项目：
     - 中文：「知识库来自 sdtm-pedia：该项目以 CDISC 公开发布的…为依据，整理成 Markdown 文档。」
     - 英文："sdtm-pedia, a project that restructures … publicly released by CDISC into Markdown"
     - 日文：「このプロジェクトが…をもとに Markdown に整理しました。」
     - 指纹已重算，p3_4c 末节已登记。新句与 `DISCLAIMER.md` 一致，没有新增承诺。
5. **自带 key 时的徽标 title**
   - 改用 `quota.rulesByok`：「额度规则：使用自己的 key 提问不占用免费额度；免费额度每日 UTC 0 点重置（点击查看详情）」，英、日两语同步。
   - 已纳入承诺指纹。浏览器测试三语断言：title 随是否自带 key 切换；徽标只在不自带 key 时显示时刻。
6. **画面页上方空白**
   - **是既有问题：** 从 `f75a7c4`（2026-09-09，C2R PDF 通道）起，这一行的类名 `pdf-attach empty` 与空状态页的 `.empty { margin: 12vh auto 0 }` 撞名，上方空出 12vh。
   - **修复：** 类名改为 `no-pages`。
   - **修前修后对比：** `gap/before_*.png`（在 `e62353e` 的前端上渲染，三语间距均为 120 px）与 `gap/after_*.png`（三语均为 8 px）。实测数据在 `gap/before.json` 和 `gap/after.json`，复跑脚本是 `gap/gap_shot.py`。
   - 新增浏览器测试，防止回归。
7. **`docs/PROGRESS.md` 本轮不动（bot 受托代裁）。** 回滚镜像等上线时再改。

## 测试结果（第二轮最终工作树）
| 测试 | 结果 | 输出文件 |
|---|---|---|
| 前端 node | 166/166 通过 | `node_r2.txt` |
| 后端，与 CI 相同的环境，含 Playwright（第二轮后 CI 即为此环境） | 3866 通过 / 60 跳过 / 0 失败；跳过原因中没有浏览器类 | `pytest_r2_with_playwright.txt` |
| 后端，未装 Playwright（第二轮之前的 CI 环境） | 3746 通过 / 63 跳过 | `pytest_r2_ci_equiv.txt` |
| 两档三语截图 | 24 张，残留 0 处；控制台报错 3 条，均为额度用完桩预期的 429 | `shots_r2/`（`checks.json`） |

`docs/project_details{,_CN}.md` 与 README 中英版的测试数已按上表更新。

## 独立审查（规则 D）
- 审查方为 `oh-my-claudecode:code-reviewer`，与第一轮的 verifier、critic 不是同一 subagent_type。报告原文见 `step_round2_review.md`。
- **结论：PASS 有条件。** 没有高等问题。
- 唯一条件：CI 改动还没有在 runner 镜像里真正跑过一次。出错时是拦下部署（fail-closed），不会带病上线。
- 6 条低等问题中，1b、2c、2d、3a 已修；2c 做了变异验证。2e、4a 接受现状并说明。

## 上线时需要注意
1. **运行时改动。** `9f3aafe` 改了 server、webchat、workflow 和 README，push 到 main 会触发构建。公开部署开关开着时，正式部署会连带部署公开站（`deploy_public`）。仍按「只构建 → 测试端口 → 正式部署」进行。头提交带 `[skip ci]`，所以需要手动派发。
2. **CI 第一次带 Playwright 运行。** 这次 push 本身就会跑新的「测试」步。如果 runner 镜像缺少依赖或网络不通，测试步失败会挡住构建和部署，生产保持不变。看日志里的「playwright 浏览器安装耗时」，超过约 2 分钟就加缓存。
3. **API 形态变化。** 私有档未知模型和空问题的 422，detail 从字符串变为 `{code, message, …}` 对象。仓库内的消费方（webchat、`ui/streamlit_app.py`、eval、scripts）都已核实不受影响；仓外脚本如果解析 detail 字符串，需要相应调整。
4. **仍是服务端英文原句的地方：** 502 检索或 LLM 暂不可用、流内 error 事件的 message、`/api/ask_compare` 的 422。界面上显示为「服务错误 502：Retrieval service temporarily unavailable.」，没有翻译。是否也改成 code 需要主人决定。
5. **登录页只跟随系统语言**，读不到主界面里手动选择的语言。
6. **`docs/PROGRESS.md` 的回滚镜像**（仍写 `66cb55d`）等上线时更新。

# 第三轮 (2026-12-18, 主人授权上线)

主人原话 (经协调方转达):「先把剩下的英文出错提示也改成三语，再上线」。

## 改动
| 场景 | 改前 (界面上看到的) | 改后 code | 中 / 英 / 日 |
|---|---|---|---|
| 检索失败 (502, 4 处: 问答 / 流式 / 对比 / 研读包补取) | 「服务错误 502：Retrieval service temporarily unavailable.」 | `retrieval_unavailable` | 检索服务暂时不可用，请稍后重试。/ The retrieval service is temporarily unavailable. Please try again later. / 検索サービスが一時的に利用できません。しばらくしてからもう一度お試しください。 |
| 模型首轮失败 (502) | 「服务错误 502：LLM service temporarily unavailable.」 | `llm_unavailable` | 模型服务暂时不可用，请稍后重试。/ The model service is temporarily unavailable. Please try again later. / モデルのサービスが一時的に利用できません。しばらくしてからもう一度お試しください。 |
| 回答流中途出错 (SSE error) | 「LLM stream failed」 | `stream_failed` | 生成过程中出错，请重试。/ An error occurred while generating the answer. Please try again. / 回答の生成中にエラーが発生しました。もう一度お試しください。 |
| 流内 error 没有 code (老服务端) | 服务端原句 | — | 「生成失败」(`err.genFailed`, 三语既有) |

- 服务端仍带英文 `message` (日志与老前端用); 前端只认 code, 不认识的 code 显示既有兜底句「请求被拒绝（code）。」。
- 未改: flag 500、对比 422/504、DM 上传 422 —— webchat 调不到这些接口。登录过期 401 (`authentication required`, 只在私有档开登录时) 改动前就有, 不在本轮范围, 见审查第 5 条。

## 测试
- 新增: `test_every_server_refusal_code_has_text_in_all_three_languages` (扫 `server/*.py` 所有拒绝 / 错误 code, 三语表都要有、不得重复); `test_retrieval_failure_is_a_coded_502` (三条路径); node 两例 (流内 `stream_failed` / 无 code)。变异各拦得住 (见 `step_round3_review.md`)。
- 本机最终工作树: node **166/166** (`node_r3b.txt`); CI 同等 pytest (含 Playwright) **3870 passed / 60 skipped / 3 deselected**, 浏览器测试被跳过 0 (`pytest_r3b.txt`); 屏蔽 Playwright 时见 `pytest_r3b_no_playwright.txt`。
```bash
node --test webchat/tests/*.test.mjs
.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
PYTHONPATH=<含一个 import 即抛 ImportError 的 playwright 包的目录> .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
.venv/bin/python .work/12_content_polish/evidence/copy_longtail/errors/error_shots.py
```

## 截图
- 错误态三语: `errors/{retrieval_502,llm_502,stream_failed}_{zh-CN,en-US,ja-JP}.png` + `errors/errors.json` (9 个组合都显示三语文案、无服务端英文原句、有重试按钮)。
- 两档三语全界面: `shots_r3/` (24 张, `shots_r3.log`: 残留 0; 控制台错误 3 条, 都是预期的 429)。拍于去掉重复 `site_busy` 与统一日文措辞之前, 这两处只影响错误态文案, 不出现在全界面截图里。

## 独立审查 (规则 D)
`pr-review-toolkit:code-reviewer`: **PASS 有条件** —— `site_busy` 重复键 (新加三条是死代码) 已删并加防重复断言; 检索 502 只钉一处已补三路径测试; 日文措辞统一。原文与处理见 `step_round3_review.md`。

## 上线
见 `../deploy_r3/DEPLOY.md`: main 快进到 `b31d27a` 并推送; 只构建 run 311 (Playwright 浏览器安装 32 秒, CI 3870 passed / 60 skipped, 浏览器测试被跳过 0); 测试端口两条检索闸逐题 recall 0 差、13 个响应头探测逐项相同; 正式部署 run 312 两个 job 都 success, 中断私有站约 11 秒、公开站约 8 秒; 部署后隔离 PASS、两站 27/27 文件与提交相同、公开站中英真问各一题无出处残留。
