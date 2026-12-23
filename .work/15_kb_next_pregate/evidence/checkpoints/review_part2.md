<!-- 审查者: security-reviewer (opus), 2026-12-23, 审 30552bd + 47c9128。回报原文, 只把本机路径换成 <仓根>。 -->
# 安全审查报告：公开部署预检改读隔离探测清单（`30552bd` + `47c9128`）

**范围：** `git diff 4a2950f 47c9128 -- . ':!.work/15_kb_next_pregate'`，以及它调用的 `kbsync.py` 和 `boot_probe.py`
**风险级别：** LOW
**结论：APPROVE**

- 没有找到静默通过的路径：清单不可用时，这一步都在调用 kbsync 之前失败。
- 目标值逐项未变，私有腿和 kb-sync 没有被牵连。
- 下面 6 条都是 LOW，都不影响“失败即停”。建议合并前改掉第 2、4 条，改动都很小。

| 级别 | 数量 |
|---|---|
| CRITICAL / HIGH / MEDIUM | 0 / 0 / 0 |
| LOW | 6 |

## 逐条回答

### 1. 读到的清单来自哪个提交

`deploy_public` 的 checkout 没有写 `ref`（`sdtm-rag.yml:296`），所以清单、`read_targets.py`、`kbsync.py` 和工作流都来自同一个提交，即这次运行自己的提交。

| 派发方式 | 清单来源 |
|---|---|
| 推送触发 | 被推的头提交 |
| 手动派发 | 派发时 main 的头提交（第 282 行限定只能是 main） |
| 填旧 tag 回滚 | 同样是 main 的头提交；tag 只决定镜像 |

- 回滚时不会去旧提交里找清单。线上镜像对应的提交 `aa2cc88` 里两个文件都没有（`git cat-file -e` 核对）。如果将来有人给 checkout 加上 `ref: tag`，结果是失败，不是放行。
- 没有找到读错版本的情形。以上依据是工作流写法和 checkout 的通常行为，没有在 runner 上实测。

### 2. 异常清单是否都在换容器之前失败

是。我把这一步的脚本原样取出，`python3` 换成桩：`read_targets.py` 真跑，kbsync 只记录是否被调用。每种输入用 4 种 shell 各跑一遍：`bash -e -o pipefail`、`bash -e`、不带 `-e` 的 `bash`、`sh -e`。

- **全部退出码 1 且 kbsync 未被调用：**
  - 文件层面：缺失、空路径、路径是目录、`chmod 000`、空文件。
  - 编码：BOM、UTF-16、NUL、全角数字。
  - 格式：行首空格、双空格、制表符、只有一组、两组互换。
  - 夹带内容：`export`、行尾 `; id`、`$(id)`、行尾注释。
- **缺少脚本也失败：** 删掉 `read_targets.py` 或 `boot_probe.py`，同样是退出码 1、未调用 kbsync。
- **不依赖 `set -e`：** `if ! VAR=$(…); then exit 1; fi` 自己判断退出码，所以不带 `-e` 也停。
- **不能注入：** 文件只被解析、不被执行，夹带的 `TAG=` 会被拒绝。
- **Python 版本：** 3.9.6 和 3.10–3.14，分别在 `LC_ALL=C` 与 UTF-8 下，读取和 `kbsync.py --help` 都正常。
- **照常放行的输入：** CRLF、注释里藏特殊换行符（第 5 条）、只有一个目标的合法清单（第 1 条）。传给 kbsync 的都是校验过的目标。

**失败后的清理不会误动公开容器：**
- `public-abort` 只在标记文件 `.public_touched` 存在时停机。这一步提前失败时标记还没写，实跑输出“正式容器没有被动过，不做任何事”。
- `accept-down` 只删固定名字的临时容器和 `kbsync_accept_<时间戳>` 目录，与正式容器不同名（`kbsync.py:351-359`、`807-808`）。
- 如果工作区残留上一次的标记，`public-abort` 会停站（我用 docker 桩复现了）。这要求工作区跨 job 保留，并且 checkout 没有清理。预检步骤失败时本来就有同样的暴露，不是这次引入的。

### 3. 目标值与牵连范围

- 基线 YAML 里的两组字面值与 `read_targets.py` 的输出逐字相等：内网 7 个（sha256 前缀 `42782d5e7378`），外网 3 个（`7c0a11f74894`）。
- 清单文件的非注释行没有改动。
- 解析后的 `deploy` job、触发条件、顶层 `env` 和并发设置都与基线相等。`deploy_public` 只有一个步骤变了。
- `kb-sync.yml`、`deploy/kbsync/`、`boot_probe.py`、`deploy/container/` 没有改动。

### 4. 测试能否抓住退步

能抓住大部分。我在 `git archive 47c9128` 的副本里施加了 24 种变异，19 种变红，5 种存活（第 2、3 条）。存活的 5 种用你给的完整命令复跑过，仍是 313 passed。

- **真正跑行为的测试：** `_run_deploy_public_step` 那三个测试真的执行脚本。以下变异都由它们抓到：
  - 改回 shell 的 `.`、两组互换、出错仍返回 0、忽略编码错误。
  - 放过未知行、放过重复、两行都改成会掩盖退出码的 `export`。
- **只比对文字的测试：** `test_deploy_public_network_prechecks_are_wired`。单独一行改成 `export` 只有它变红。这不算漏洞，因为第二次读取会解析整个文件，照样失败。
- **盲点：** 行为测试自己设置 `ISOLATION_TARGETS` 和工作目录，看不到步骤级的配置。

### 5. 文档与代码不符

有，见第 4、5 条。其余说明与代码一致。

### 6. 其他

见第 1、6 条。

## 发现（LOW，按重要性排列）

### 1. 被改弱但格式合法的清单，在回滚时没有闸
- **位置：** `sdtm-rag.yml:11-25`、`:72`；`deploy/README.md:109-111`
- **类别：** A05 / A08
- **触发：** main 上的清单被删掉几个目标，格式仍合法；随后填 tag 回滚。
- **后果：** 只改清单的推送不触发 CI，填 tag 又跳过测试，所以少验几个目标也会通过。以前目标写在工作流里，改它会命中路径过滤。另外，清单如果坏了，可能到回滚时才暴露：私有站已回滚，公开站仍停在要退掉的版本。
- **利用条件：** 需要有 main 的写权限，外部不可达。
- **建议：** 不阻塞。在 README「回滚」处写一句：回滚前先在本机跑这两个测试文件。

### 2. 测试没有钉住清单路径和检出版本
- **位置：** `tests/test_workflow_conditions.py:693-715`
- **类别：** A08
- **触发：** 以下 4 种改动，测试全绿：
  - 步骤级 `env` 覆盖 `ISOLATION_TARGETS`
  - 前一步把它写进 `$GITHUB_ENV`
  - 给 checkout 加 `ref: ${{ needs.deploy.outputs.tag }}`
  - 给步骤加 `working-directory`
- **后果：** “只有一份清单”和“不随 tag 变”没有测试保护。被删掉的相等性测试原本会数变量名出现的次数，防的就是前两种，这次没有移到新变量上。
- **建议：** 加下面的断言。我验证过原样通过，4 种都能抓住。

```python
# 现在: 只看 job 级 env
assert env["ISOLATION_TARGETS"] == "deploy/public-net/isolation_targets.env"
# 补上
assert raw.count("ISOLATION_TARGETS") == 3            # 定义一次, 使用两次
assert "with" not in job["steps"][0]                  # checkout 不写 ref
step = _step("sdtm-rag", "deploy_public", "临时容器验收，通过后才换正式容器")
assert set(step) == {"name", "id", "run"}
```

### 3. 没有测试覆盖“赋值行后面夹带内容”
- **位置：** `boot_probe.py` 的 `parse_targets`；坏清单用例在 `tests/test_workflow_conditions.py:763-780`
- **类别：** A03
- **触发：** 把 `_ASSIGN.fullmatch` 改成 `_ASSIGN.match`，测试全绿。
- **后果：** 当前代码是对的，会拒绝。但如果退步，`ISOLATION_LAN="…"; 命令` 会被放过，而演练文档第 3 步用 shell 的 `.` 读同一个文件，会执行它。
- **建议：** 坏清单用例加一条。

```python
_GOOD_TARGETS.replace('22"\n', '22"; id\n').encode(),   # 赋值后面夹带命令
```

### 4. 几处说明与现状不符
- **`docs/design/DESIGN_boot_isolation_probe.md:171-172`：** 写 M23–M27 “现在找不到锚点”。实际 M23、M24、M27 是 0 处，M25、M26 的锚点仍有 1 处。
- **`.work/10_split_and_public/_progress.json:299`：** 这条待办仍说外网清单在工作流里、改它属于部署路径改动。现在两点都不成立，会误导下一个执行的人。
- **`.work/14_boot_isolation_probe/_progress.json:23`：** 仍写“没有带进 main，留到以后合入”。
- **`docs/PROGRESS.md:12`：** 写“恢复 `a05451c`”，漏了现在用的是严格解析，不是那个提交里的 shell `.`。
- **`tests/test_workflow_conditions.py:701`：** 写“2026-12-22 起”。那次改动次日被撤掉，实际恢复是 12-23。

### 5. “sh 和 Python 读到同一组值”并非总成立
- **位置：** `isolation_targets.env` 头注释；`parse_targets` 的 `splitlines()` / `rstrip()`
- **触发：** CRLF 换行时，Python 正常，sh 读到的值带回车。注释里藏 U+2028 或换页符再接赋值时，Python 当成新的一行，sh 当成注释。
- **后果：** 部署拿到的仍是校验过的目标，藏起来的行也盖不掉可见的行（重复会被拒绝）。受影响的只是人工演练，以及看 diff 时的可见性。
- **建议：** 在 `read_targets.py` 里先拒绝，不必动已装到虚拟机的 `boot_probe.py`。

```python
raw = Path(argv[0]).read_bytes().decode("utf-8")   # read_text 会把 CRLF 换掉, 看不出来
if any(not c.isprintable() and c != "\n" for c in raw):
    raise ConfigError("清单里有控制字符或特殊换行符")
lan, egress = parse_targets(raw)
```

### 6. 清单坏掉时，红线检查也不会跑
- **位置：** `sdtm-rag.yml:272`、`:333-334`；`kbsync.py` 的 `_deploy_public`
- **触发：** 清单不可用，同时线上公开库里混进了非 KB 集合。
- **后果：** 以前即使隔离目标有问题，kbsync 也会先做红线检查并停站。现在这一步更早失败，那次运行不会停站，与第 272 行“不管……有没有候选”的说法有出入。运行会变红，不是静默。
- **建议：** 接受现状，在注释里补一句“清单读不出来时不会走到这里”。

## 核对过且没有问题
- [x] 无硬编码密钥：对本次 diff 的新增行做了关键字扫描，无命中。
- [x] 输入校验与防注入：见第 2 问。
- [x] 访问控制：`deploy_public` 的 `if` 条件没有变。
- [x] 工作流文件在 `30552bd` 与 `a05451c` 逐字相同，提交说明属实。
- [x] 清单头注释变了，sha256 从 `17fb9430…` 变成 `165e6e95…`。“虚拟机上的副本要重装”属实。
- [x] 两个提交都带 `[skip ci]`。合入时推送的头提交如果不带，会触发部署。
- [x] 检出里被审查的文件没有改动。

OWASP 其余类别（加密、认证、XSS、日志、SSRF）与这次改动无关。

## 没有核对（都不阻塞）
- runner 上的默认 shell、`python3` 版本和 Linux 环境。测试辅助函数说 bash 参数“与 runner 默认的相同”，我没法证实，但 4 种 shell 结果一致。
- runner 工作区是否跨 job 保留，以及派发或重跑时提交号的实际取值。
- 真实的公开部署、虚拟机上的清单副本。
- 依赖审计没有跑：`pyproject.toml`、`uv.lock`、`deploy/container/` 都没有改动。
- 全量 pytest，以及 `.work/15_kb_next_pregate`（按你给的范围排除）。

## 复跑方法

```bash
mkdir -p <临时目录>/copy && git archive 47c9128 | tar -x -C <临时目录>/copy && cd <临时目录>/copy
<仓根>/.venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider \
  tests/test_workflow_conditions.py tests/test_boot_isolation_probe.py      # 原样 313 passed
```

在副本里逐个施加第 2、3 条列出的改动，再跑同一条命令，仍是 313 passed，即为存活。
