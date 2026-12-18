# 12 内容整理 · 第二轮: 问答站文案长尾 (2026-12-18)

Tier 2。分支 `hakupao/webchat-copy-cleanup`, 只本地提交, 不 push / 不部署 (公开部署开关开着, push main 即部署)。
上一轮处理记录: `evidence/rag/AUDIT_FIXES.md` (R-6「长尾未做」即本轮第 1 项); 审查清单 `sdtm-pedia/.work/12_content_polish/AUDIT.md`。

| # | step | 产物 / 验收 |
|---|---|---|
| S1 | 私有档未翻译标签机械找全: 加私有档 en-US 无中日文、ja-JP 无中文的浏览器测试, 桩里让库判定 chip、每条来源库徽章、研读包徽章 (三态)、确定性核验徽章、折叠首轮、画面页行都渲染出来; 先跑红, 红单即「全部找出来」的清单 | `evidence/copy_longtail/s1_red.txt` |
| S2 | 把这些标签搬进 `i18n.js` 三语 (index.html 检索范围控件、render.js 库标签与折叠首轮、dossier.js、grounding.js、pdfpages.js); 服务端下发的字符串 (核验原因、422 detail) 不改, 列为残留 | 测试转绿 |
| S3 | 长尾文案: 中文全角标点 + 书面语; 日文括号与冒号统一; 英文去口语。承诺类句子只动标点与不改语义的措辞, 重新核对 `p3_4c_productize.md` 后更新两个指纹 | 私有档逐句原文→新文表 `evidence/copy_longtail/CHANGES.md` |
| S4 | 额度徽标用词: 三语正式说法, 写明剩余次数与每日上限; 徽标显示本地时刻, title 里写明 UTC 0 点; 题/次/問统一 | 窄屏 + 641–1280 顶栏几何测试通过 |
| S5 | 基线 / 测试同步: zh_pre_3_4c.json 拿掉改写的 key + 新日期测试钉新句; 浏览器测试加 `_REWORDED_2026_12_18`; index.html 默认文字 | node + pytest 全绿 |
| S6 | `docs/project_details{,_CN}.md` (及 README 中英) 测试数与跳过原因按最终提交实测改准, 写明环境 | `evidence/copy_longtail/pytest_ci_equiv.txt` (无 Playwright, 同 CI) + `pytest_with_playwright.txt` |
| S7 | 浏览器检查两档 × 三语截图 | `evidence/copy_longtail/shots/` |
| S8 | run 289 部署记录独立审查 (`oh-my-claudecode:verifier`), 报告原样存档 | `evidence/deploy/REVIEW_run289.md` |
| S9 | 文案改动独立审查 (规则 D, 另一 subagent_type) + 规则 A 抽检 | `evidence/copy_longtail/step_copy_audit.md` |
| S10 | retro + PROGRESS 不动 (未上线); 汇报 | `docs/retrospectives/RETROSPECTIVE_copy_longtail.md` |

## 规则 A 预登记
本轮属「改写」: 长尾句子逐句改写。抽检 N = 15 条 (从 CHANGES.md 改动清单按行号等距抽取, 不由撰写者挑) + 承诺类句子全部 (PROMISE_KEYS 中改动的每一条)。
判据: 每条三语语义一致; 与改前语义一致 (承诺类对照 `p3_4c_productize.md` 核实表); 无新增绝对化用语。由独立 reviewer 执行。

## 边界
不改服务端行为、不改检索、不改系统提示词 ⇒ 不跑检索闸。README 首图若含改动的字, 列为待重拍或重拍。

## 第二轮 (2026-12-18, 同日) —— 裁定 (bot 受托代裁)

协调方代主人裁定如下 (标注「bot 受托代裁」, 主人可推翻); 仍只做本地提交, 不 push、不部署。

| # | 裁定 (bot 受托代裁) | 落点 |
|---|---|---|
| R1 | CI 装 Playwright, 私有档两道浏览器闸在 CI 也跑; 不改部署触发条件与开关; 安装超 ~2 分钟要说明并建议缓存 | `.gitea/workflows/sdtm-rag.yml`「测试」步; `tests/test_workflow_conditions.py` |
| R2 | 服务端下发字串改 code: 核验原因 (`reason_codes`)、422 detail (`question_empty` / `model_not_allowed`)、研读包 `{reason}` 内部码; 前端按 code 出三语, 不认识的 code 有兜底句; 补测试 | `server/{dossier_gate,router,providers}.py`; `webchat/js/{grounding,dossier,notices}.js` |
| R3 | 私有档登录页三语, 规则同主界面 (跟随系统, 无匹配用英文) | `server/auth.py`; `tests/test_login_i18n.py` |
| R4 | 低 1 接受现状 (REPORT 注明原因); 低 8 改写 `about.source.p`, 三语同步, 重算指纹 | `i18n.js`; p3_4c 末节 |
| R5 | 自带 key 时徽标 title 不提「徽标显示的时刻」 | `quota.rulesByok`; `app.js setQuota` |
| R6 | 私有档第 2 题「画面页：未附图」上方空白: 先查是否既有, 再修; 修前修后截图 | `render.js` 类名; `evidence/copy_longtail/gap/` |
| R7 | `docs/PROGRESS.md` 回滚镜像上线时再改, 本轮不动 | — |

收尾: node + CI 同等 pytest (含 Playwright) + 两档三语截图; 不同 subagent_type 的 reviewer 独立审查本轮改动 (`evidence/copy_longtail/step_round2_review.md`)。

## 第三轮 (2026-12-18, 同日) —— 主人授权上线

主人原话 (经协调方转达):「先把剩下的英文出错提示也改成三语，再上线」。授权本轮 push 到 origin/main 并部署, 只限这批文案改动。

| # | 内容 | 落点 / 判据 |
|---|---|---|
| T1 | 服务不可用 (502: 检索 / 模型) 与回答流里的 error 改 code (`retrieval_unavailable` / `llm_unavailable` / `stream_failed`), 前端 REFUSAL 表三语, 不认识的 code 走兜底句; 无 code 的老形态显示「生成失败」 | `server/router.py`; `webchat/js/{notices,stream}.js`; 扫码覆盖测试 + 检索 502 三路径测试 |
| T2 | 不同 subagent_type 独立审查 (`pr-review-toolkit:code-reviewer`) | `evidence/copy_longtail/step_round3_review.md` |
| T3 | node + CI 同等 pytest (含 Playwright) + 两档三语截图 + 错误态三语截图 | `evidence/copy_longtail/{node_r3b,pytest_r3b}.txt`, `shots_r3/`, `errors/` |
| T4 | 上线: 快进 main → push → 只构建 (记 Playwright 安装耗时) → 测试端口 (两档三语抽看 / 检索闸 0 差 / 响应头一致) → 正式部署 (两站) → 部署后核对 (隔离 / 线上文件 = 提交 / 公开站中英真问) | `evidence/deploy_r3/DEPLOY.md` |
| T5 | `docs/PROGRESS.md` 现状与回滚镜像改准, `[skip ci]` 提交并 push | — |

任何一步失败: 停, 按规则 B 归档 `docs/evidence/failures/`, 回报; 回滚先回报再动。
