# 界面 + 自带 key 留存修正上线 · 只构建 第 1 次 (run 223) —— CI 测试进程被内存上限杀掉 (2026-11-29)

## 输入
- main = origin/main = `0ad7e3396afd78c0d41f8c4155f5db76fa5bb749` (Gitea 与 GitHub 相同; 头提交带 `[skip ci]`, 推后没有被触发的运行)。
- 12:39:28Z 手动派发 `sdtm-rag`, 正文 `{"ref":"main","inputs":{"tag":"","deploy":"false","force_data_mismatch":"false"}}` → HTTP 204。**只派发了这一次, 没有重跑。**

## 产物
- run id **223** (`run_number` 28), `head_sha` `0ad7e33`, 12:39:32Z → 12:40:12Z, `completed` / **`failure`**。
- `deploy` (job 472): checkout success → **测试 failure** → 登录 / 确定标签 / 构建并推送 / 其余部署步骤全部 skipped → 退出镜像仓库 success。**没有构建镜像, 没有推镜像, 没有碰线上。**
- `deploy_public` (job 473): skipped (deploy=false, 同 run 220)。
- 测试步的输出 (job 472 日志, 385 行; 密钥形状 0、JWT 0、带用户名的路径 0):
  ```
  ........................................................................ [  1%]
  ........................................................................ [  3%]
  ........................................................................ [  5%]
  ............................................/var/run/act/workflow/1: line 5:   559 Killed   .venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs
    ❌  Failure - Main 测试
  exitcode '137': failure
  ```

## 技术判定
- **不是用例失败, 是 pytest 进程被 cgroup 的内存上限杀掉。** 虚拟机内核日志 (只读查的, `journalctl` / `dmesg`) 在 `Nov 29 21:40:10` (VM 本地时间 = 12:40:10Z):
  `oom-kill:constraint=CONSTRAINT_MEMCG … cpuset=docker-6e5b7371….scope` / `Memory cgroup out of memory: Killed process 190941 (python) total-vm:2805628kB, anon-rss:2037892kB`。
- job 容器的上限来自 act_runner 的配置 `container.options: "--memory=2g --memory-swap=2g --cpus=2 …"`。上一次只构建 (run 220, `66cb55d`) 在同样的上限下 3642 passed。
- 被杀的位置: 260 个点之后, 第 261 条。本机深度 1 克隆 (`0f5c609`, 测试文件与 `0ad7e33` 相同) 按同样的选择收集, 第 1–260 条到 `tests/test_build_pdf_page_index.py` 为止, **第 261 条 = `tests/test_byok_key_retention.py::test_scanner_finds_planted_key_in_each_kind_of_holder_and_nothing_when_removed`** (新文件的第一条, 全堆扫描)。CI 里有没有 playwright 不影响这前 261 条的顺序 (都排在 `test_webchat_*` 之前)。
- 本机 (macOS, Python 3.14.10) 量的峰值: 只跑这一条 404 MB; 前 261 条一起跑 427 MB (`/usr/bin/time -l`, maximum resident set size)。CI (Linux runner, `python:3.14` 系镜像) 里涨到 2 GB 以上 —— **差别只在 Linux 上出现, 本机复现不了**。
- 推测 (没有验证): `tests/key_retention_support.py` 的扫描器对支持缓冲区协议的对象做 `memoryview(...).tobytes()` 整块复制后找 key (第 118 行附近), 并对 `gc.get_objects()` 的全部对象求 referents; Linux 上堆里若有大块缓冲区 (或对象数多得多), 复制会把内存翻上去。要在 Linux 容器里实测才能定。
- 合并会话已在「仍未验证的事项」第 1 条写过这个风险: 新测试从没在 CI 的 Linux runner 里跑过。

## 业务判定
- 不满足派单的判据 (CI 测试步 0 failed) ⇒ **停在只构建这一步**: 没有新镜像, 测试端口验证、key 留存验收、正式部署都没有做。
- 线上不受影响: 两个站仍是 `66cb55d`; 公开容器、连接器、变量都没有动。

## 下一 attempt 的输入 (要协调方定)
- 修法在 `tests/` (派单不许我改代码, 也不许重跑): 例如让全堆扫描的测试在 CI 里控制内存 (扫描时不整块复制大缓冲区 / 跳过超过某个大小的缓冲区 / 在子进程里跑并限内存), 或调整 runner 的内存上限 (那是基础设施改动)。
- 修完要先在 Linux 容器里 (内存上限 2 GB) 实测全量, 再派一次只构建。
- 复跑命令:
  ```sh
  # 第 261 条是谁 (克隆里, CI 同款条件)
  .venv/bin/python -m pytest -m "not slow" -q -o addopts="" --collect-only | grep '::' | sed -n '261p'
  # 本机峰值
  /usr/bin/time -l .venv/bin/python -m pytest <前 261 条> -q -o addopts=""
  # VM 内核日志 (只读)
  sudo journalctl -k --since "2026-11-29 12:35" | grep -iE "oom|Killed process"
  ```
