# 测试与扫描留档（第一段收尾，2026-12-22）

被测提交 `251e5fe`（之后的提交只改文档和留档）。本机是开发机（macOS），没有 docker、没有 systemd：单元文件只做了字面检查，
脚本对 docker 的调用全部经桩或假对象。

| 做了什么 | 命令 | 结果 |
|---|---|---|
| 本单元相关的四个测试文件 | `.venv/bin/python -m pytest tests/test_boot_isolation_probe.py tests/test_workflow_conditions.py tests/test_deploy_public_tunnel.py tests/test_kbsync_deploy_public.py -q -o addopts="" -p no:cacheprovider` | 626 passed |
| CI 同款全量（本工作区拿掉 `data/study` 链接后跑；没有 Chroma 索引；本机没装 Playwright 浏览器） | `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:cacheprovider` | `3884 passed, 63 skipped, 3 deselected` |
| 同一条件下的基线（`b31d27a`，出自 `.work/12_content_polish/evidence/deploy_r3/DEPLOY.md`「屏蔽 Playwright」一栏） | — | 3750 passed / 63 skipped |
| 变异验证 | `.venv/bin/python .work/14_boot_isolation_probe/evidence/checkpoints/mutate.py` | 60 个全部变红，无存活、无无效（`mutation.md`） |
| lint | `.venv/bin/python -m ruff check deploy/public-net/boot_probe.py tests/test_boot_isolation_probe.py tests/test_workflow_conditions.py` | All checks passed |
| 红线全仓审计 | `.venv/bin/python scripts/oidscan_evidence.py` | CLEAN |
| 推送前扫描 | `python3 .work/10_split_and_public/evidence/checkpoints/p3_ui_byok_merge_prepush_scan.py f93144d..HEAD` | 拦截项 0；每个提交都带 `[skip ci]` |

说明：

- 差值 3884 − 3750 = 134 = 新测试文件 131 条 + workflow 测试新增 3 条；跳过数没有变。
- CI 上装有 Playwright，浏览器测试会跑，通过数会比这里多；CI 的 runner 上如果没有 zsh，`test_drill_doc_derives_its_targets_from_the_file[zsh]` 会被跳过（跳过数 +1）。
  **CI 实际的数字要等合并后的第一次运行。** `README.md`、`README_CN.md`、`docs/project_details{,_CN}.md` 里写着的测试数（3,870 / 60）本分支没有改：
  它们取决于合并顺序（另一条分支也在加测试），合并时按最终提交实测改准；其中 `README.md` 在部署路径过滤里。
- 保留 `data/study` 链接直接跑全量会有 4 failed + 16 errors，全部是「本地数据」测试因为链接指向另一个目录而半就位（路径不在本工作区内、没有索引），
  与本单元的改动无关；拿掉链接后即上表的结果。链接只是为了让提交闸能读到 catalog。
- 没有跑的：前端 node 测试（本单元没有改 `webchat/`）；两条检索闸（没有改检索）。
