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
- 截图里没有出现 itms.work；整个 diff 用 grep 查也是 0 处。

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
