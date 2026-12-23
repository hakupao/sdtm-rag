# 本仓分支清理与本机存档引用 (2026-12-22)

一份短的留档: 清理之后本机还留着什么、为什么不能推、旧命令怎么改。

- **素材**: ① 当天清理 worker 的汇报 (协调方派的单; 汇报放在仓库之外, 没有入库 —— 它写于建存档引用之前, 当时那 6 条还是分支, 只做了比对与建议); ② 写这份留档时 (2026-12-22 15:0xZ) 在主仓检出里现查的结果, 命令见文末。
- **谁做的**: 删本地分支 (第 2 节末尾 `fix/retrieval-gaps-f1-f2` 那一条除外)、把 6 条分支改存成存档引用、删远端的 `p2`、移走闲置工作区, 都不是写这份留档的会话做的 (由协调方安排, 当天完成); 这里只登记现查到的结果和汇报里的事实。主人的同意是**经协调方转达**的。
- 约定本身写在 `CLAUDE.md`「本机存档引用」一节。

## 1. 6 条本机存档引用

内容都已在 main 上, 但它们的提交不是 main 的祖先 (合入时走的是 squash 或改写过历史), 所以没有删, 改存成 `refs/archive/<原分支名>`。

| 存档引用 (`git for-each-ref refs/archive` 现查) | 提交号 | 头提交的日期 | 内容在 main 上的落地提交 (取自清理汇报; 现查都是 main 的祖先) |
|---|---|---|---|
| `refs/archive/backup/pre-rewrite-0f5c609` | `0f5c6093dde9c2fce799ff514e5e2959f8fc9497` | 2026-11-29 | `0ad7e33` |
| `refs/archive/hakupao/byok-key-retention` | `2bb093e22b07fd7d46f8e5d69bf0fc9c71279273` | 2026-11-29 | `9281c2b` |
| `refs/archive/hakupao/model-verified-badge-audit` | `ccc86a5833753eca8966978f2dc6f36a2715c89b` | 2026-12-10 | `f9f01ff` |
| `refs/archive/hakupao/public-kb-leg` | `1265aa69bd84d450e90e0d094d7c6cffbbbb840c` | 2026-11-28 | `781521d` |
| `refs/archive/hakupao/public-productize` | `7b6d78df2d580dab6e4e061748e0a17a8b7f2ef6` | 2026-11-29 | `8f0c689` |
| `refs/archive/hakupao/public-tunnel` | `9d218082895434d5936e0f2143ae53749e0142aa` | 2026-11-28 | `319654c` |

清理汇报对这 6 条做过的比对 (它的自查, 没有独立审查; 这里只转述结论): 每条拿「分支头」对「落地提交」逐文件比, 范围是分支相对分叉点改过的全部路径 —— 6 条都**没有发现没进 main 的内容**。
落地处与分支头不同的文件, 汇报逐条归了因: 合入时把带系统用户名的本机路径换成了文字说明; 两条线都改过的文件按先后合并; 登记文件 (`_progress.json`、`trace.jsonl`) 做的是三方合并; 测试里的假 key 改成了运行时拼接; 改写历史时旧提交号换成了新提交号。

### 为什么留着、为什么不许推

- **留着的理由**: main 上的留档引用了这些分支名和旧提交号 (例如 `p3_ui_byok_merge.md` 里「旧号只在备份分支上」的对照表, 以及用分支名写的核对命令)。删掉之后这些旧提交只剩 reflog 可达, 过期被回收后那些命令就复跑不了了。`4cd7cb9`、`559efe4`、`0f5c609` 三个旧号现在只被 `backup/pre-rewrite-0f5c609` 这一条包含。
- **不许推的理由** (清理汇报里的粗筛计数, 只数新增行; 不是项目的推送前检查脚本):
  - `hakupao/public-productize`、`backup/pre-rewrite-0f5c609` 的历史里各有 7 行完整形状的测试假 key (留档记为没有推送过; main 上对应的落地提交已经是拼接写法)。
  - `hakupao/public-kb-leg` 的历史里也有 7 行 (分支头上净剩 7 行, 都是测试用的假值); 同样的内容已随落地提交 `781521d` 进了两个远端的公开历史, 不是这条分支独有的。
  - `hakupao/public-kb-leg`、`hakupao/public-tunnel`、`hakupao/byok-key-retention`、`hakupao/public-productize` 的历史里有带系统用户名的本机绝对路径。
  - `hakupao/model-verified-badge-audit` 没有这两类, 但也没有任何 main 上没有的内容, 推它没有意义。
- **为什么放在 `refs/archive/` 下**: 它们不在 `refs/heads/` 下, 所以 `git push origin <原来的分支名>`、`git push --all` 都带不上它们, `git branch` 也不列出。
  **但这不等于推不出去**: `git push origin archive/<原分支名>` (加了前缀的名字能解析, 就能推)、把它的提交号写成 `<提交号>:<远端引用>` 去推、`--mirror`、显式写 `refs/archive/*` 的 refspec, 都会把它推上远端 —— 这几样都不许用。下面「旧命令怎么改」里的 `archive/` 前缀**只用于 `log` / `diff` / `show` 这类只读命令, 不要用在 `push` 上**。
  (独立审查者在一次性的本地仓库里试过: 原分支名报错, `--all` 不带, `git push origin archive/<名>` 会新建远端的 `refs/archive/<名>`。另外本机还有 `refs/orca/checkpoints/*` 一批引用, `--mirror` 会把它们也带出去。)本仓 `origin` 的 fetch refspec 只有 `+refs/heads/*:refs/remotes/origin/*`, 没有配置 push refspec (现查)。
- 这 6 条引用只在这一个本机克隆里。别的克隆、CI 的检出、两个远端上都没有, 也不该有。

### 留档里的旧命令怎么改

按分支名写的命令, 在名字前加 `archive/`:

```sh
git log archive/hakupao/public-tunnel            # 原来写的是 git log hakupao/public-tunnel
git diff archive/backup/pre-rewrite-0f5c609 0ad7e33
```

看这些旧提交的差异内容时请带掩码 (历史里有完整形状的假 key 和带用户名的路径), 不要把输出原样贴进仓库。

## 2. 删掉的本地分支 (12 个, 都已合入; 清理汇报记的是 `git branch -d`, 退出码 0)

`hakupao/defhome-r4` (`3fb0837`)、`hakupao/fix-ct-cell-format` (`bfbf547`)、`hakupao/fix-p2-seam-date` (`05fc7b5`)、`hakupao/fix-pc-examples-chunker` (`b7d2664`)、`hakupao/pre-switch-fixes` (`4c0164d`)、`hakupao/public-price-pin` (`c3c13ee`)、
`hakupao/readme-showcase` (`e63f09b`)、`hakupao/sdtm-rag-workspace-setup` (`ceb3ebb`)、`hakupao/task-1d89dd4b84b5-local-commit` (`bca3b34`)、`hakupao/webchat-frontend-task` (`c94705f`)、`p2` (`bf2ee16`)、`p3` (`69e1519`)。

另外两条是之后删的:

- `hakupao/webchat-copy-cleanup`: 清理汇报写的时候它还被一个闲置工作区检出着, 所以当时跳过了; 现查本地已经没有这条分支 (它的内容 2026-12-18 就以快进方式进了 main, 见 `.work/12_content_polish/evidence/deploy_r3/DEPLOY.md`)。谁删的、什么时候删的, 写这份留档的会话不知道。
- `fix/retrieval-gaps-f1-f2` (`760edca`): 2026-12-22 以合并提交 `53cb573` 进了 main; 收尾时由写这份留档的会话用 `git branch -d` 删掉 (不是 `-D`; `760edca` 是 main 的祖先)。

现在本地分支只有 `main` 和 `hakupao/vm-boot-isolation-probe` (另一个工作区在用, 没有动)。

## 3. 远端与工作区

- **两个远端的 `p2` 分支已删除** (主人 2026-12-22 同意, 经协调方转达)。清理汇报写的时候两个远端各有一条 `p2` @ `bf2ee16` (是 main 的祖先); 现查两个远端都只剩 `main`。
- **一个闲置工作区已移走** (协调方转达; 就是当时检出着 `hakupao/webchat-copy-cleanup` 的那一个)。现查 `git worktree list` 只有主仓检出和开机探测那一个工作区。移到了哪里, 写这份留档的会话不知道。

## 4. 现查用的命令 (仓根; 都只读)

```sh
git for-each-ref refs/archive --format='%(refname) %(objectname) %(committerdate:short)'
for c in f9f01ff 319654c 781521d 9281c2b 8f0c689 0ad7e33; do git merge-base --is-ancestor $c main && echo "$c ok"; done
for r in $(git for-each-ref refs/archive --format='%(refname)'); do git merge-base --is-ancestor $r main && echo "$r 是祖先" || echo "$r 不是 main 的祖先"; done   # 6 条都不是
git for-each-ref refs/heads --format='%(refname:short) %(objectname:short)'
git config --get-all remote.origin.fetch; git config --get-all remote.origin.push     # 后一条没有输出
for u in $(git config --get-all remote.origin.pushurl); do git ls-remote --heads $u; done   # 两个远端都只有 main
git worktree list
git rev-parse --verify --short archive/hakupao/public-tunnel                        # 9d21808: 加了 archive/ 前缀的名字能解析
```

## 5. 没有核实的

- 清理汇报里的逐文件比对与敏感形状计数没有重做, 只转述了结论 (汇报自己写明是一个人的自查, 没有独立审查)。
- 存档引用是什么时候、用什么命令建的, 12 条本地分支删除时的输出, 远端 `p2` 的删除操作, 工作区的去向 —— 都没有亲眼看到, 只看到了结果。
