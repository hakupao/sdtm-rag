# 实际执行的命令（包装层与方案之外的只读命令）

**这份文件是执行者事后按当时的调用整理的，不是当时自动落盘的；部分分段标签、`b9.txt` / `b9_2.txt` 的汇总行、隔离探测的退出码行等有省略，以 `out/` 的输出为准。**（漏掉的几处见文末「整理时省略的」。）

各步的命令体在 `drill_lib.sh`、`drill_instance.sh`、`a3d.sh`、`p234.sh`、`b*.vm.sh` 里，是方案 v3.1 代码块的原样。下面是执行时套在外面的那一层（分段标签、`tee`、退出码）和方案之外的只读命令，按执行顺序。
`$E` = 本目录的上一级（`drill_exec/`），`OUT=$E/out`，`S=$E/scripts`；每次调用开头都先 `source $S/drill_lib.sh`。`<主机>` = mini 的主机名。
入库说明（2026-12-22）：除这一行外与原件逐字相同。下面出现而没有入库的：`$S/isolation_probe_b31d27a.py`（就是 B 段开头那条 `git show` 取出的文件，与 `git show b31d27a:deploy/public-net/isolation_probe.py` 逐字节相同，sha256 `3d23cea9d34e5b1bf0d06542a14bcfc6787c294f78476852b760c88cd2beb636`）、`uitest/`（假页面、两张截图和重跑的输出）、`$OUT/poll_b.pid`，留在协调方待办项的附件里；入库版的 `drill_lib.sh`、`ui_ask.js`、`ui_ask2.js` 各有脱敏改动，见各文件头。

## P1（本机发出，不进部署机；A 段前、B 段前各一次）

```sh
{ GIT_TERMINAL_PROMPT=0 git credential fill <<'EOF'
protocol=https
host=git.bojiang.org

EOF
} 2>/dev/null | awk -F= '/^username=/{u=$2} /^password=/{sub(/^password=/,"");p=$0} END{if(u!=""&&p!="")printf "user = \"%s:%s\"\n",u,p}' \
  | curl -s -m 15 -K - 'https://git.bojiang.org/api/v1/repos/bojiang/sdtm-rag/actions/runs?limit=3' \
  | python3 -c "…只打印每次运行的 id / status / conclusion / head_sha 前 8 位 / event / 时间, 和 total_count…" | tee $OUT/p1_A.txt
```

## A 段

```sh
zsh -c "source $S/drill_lib.sh; source $S/p234.sh" | tee $OUT/p234_A.txt
echo "[A0 …]" | tee $OUT/a0.txt; { echo "ACTION=init"; cat $S/drill_instance.sh; } | VMS 2>&1 | tee -a $OUT/a0.txt
echo "[A0b …]" | tee $OUT/a0b.txt; ASK free 2>&1 | tee -a $OUT/a0b.txt
{ echo "[A1 …] SEED 0 3.01"; SEED 0 3.01; echo "ASK free:"; ASK free; echo "[A1c] ASK byok:"; ASK byok; } 2>&1 | tee $OUT/a1.txt
ssh -f -N -M -S /tmp/drill-fwd.sock -L 18103:192.168.64.2:18103 <主机>
for u in / /api/info /api/health; do printf '%s %s\n' "$u" "$(curl -s -o /dev/null -m 6 -w '%{http_code}' http://localhost:18103$u)"; done | tee $OUT/a1c_http.txt   # 方案之外, 只读
node scripts/ui_ask.js http://localhost:18103/ 'DM 域的必需变量有哪些？' $E/out/drill_cap_zh.png | tee $E/out/a1b_ui.json                                          # A1b
{ echo "[A2a …] SEED 0 2.9"; SEED 0 2.9; echo "ASK free:"; ASK free
  echo "[A2b …] SEED 0 0; SEED 1 3.0"; SEED 0 0; SEED 1 3.0; echo "ASK free:"; ASK free; } 2>&1 | tee $OUT/a2.txt
{ echo "[A3 …]"; { echo "ACTION=restart"; echo "ENVLINE='SDTM_RAG_FREE_TIER_DISABLED=true'"; cat $S/drill_instance.sh; } | VMS
  echo "ASK free:"; ASK free; echo "[A3c] ASK byok:"; ASK byok
  VMS <<'EOF'
sudo wc -c < /tmp/drillpub/env; sudo od -c /tmp/drillpub/env | head -4
EOF
} 2>&1 | tee $OUT/a3.txt                                                                                                                                             # wc / od 是方案之外的只读核对 (演练用配置文件, 不含密钥)
node scripts/ui_ask.js http://localhost:18103/ 'DM 域的必需变量有哪些？' $E/out/drill_switch_zh.png | tee $E/out/a3b_ui.json                                       # A3b
{ echo "[A3d …]"; source $S/a3d.sh; echo "ASK free:"; ASK free; } 2>&1 | tee $OUT/a3d.txt
{ echo "[A4a …]"; { echo "ACTION=restart"; echo "ENVLINE='sdtm_rag_free_tier_disabled=true'"; cat $S/drill_instance.sh; } | VMS; echo "ASK free:"; ASK free
  echo "[A4b …]"; { echo "ACTION=restart"; echo "ENVLINE='SDTM_RAG_FREE_TIER_DISABLED=ture'"; cat $S/drill_instance.sh; } | VMS; } 2>&1 | tee $OUT/a4.txt
{ echo "[A9 …] down"; { echo "ACTION=down"; cat $S/drill_instance.sh; } | VMS; ssh -S /tmp/drill-fwd.sock -O exit <主机>
  echo "本机转发端口: $(curl -s -o /dev/null -m 3 -w '%{http_code}' http://localhost:18103/api/health)"; source $S/p234.sh
  VMS <<'EOF'
echo "定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill' || true) 单元数=$(systemctl list-units --all --no-pager | grep -c 'sdtm-killswitch-drill' || true)"
EOF
} 2>&1 | tee $OUT/a9.txt                                                                                                                                             # 定时器 / 单元计数是方案之外的只读核对
```

## B 段

```sh
# 开工前: P1 (同上, limit=2) | tee $OUT/p1_B.txt; 然后
{ source $S/p234.sh; STATE; VMS <<'EOF'
for c in sdtm-rag-api sdtm-rag-ui; do docker inspect -f '{{.Name}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}} {{.State.StartedAt}} {{.RestartCount}}' $c; done
EOF
} 2>&1 | tee $OUT/p2345_B.txt                                                                                # 私有站两个容器是方案之外的只读核对
# 隔离探测脚本与目标 (本机, 只读仓库): 
git show b31d27af7599e5986e2b70c83058fd0c5a1f0fdd:deploy/public-net/isolation_probe.py > $S/isolation_probe_b31d27a.py
sed -n '137,138p' docs/plans/P3_4_tunnel_drill.md > $S/probe_targets.sh
# 外部探测 (方案原样):
nohup sh -c 'while :; do printf "%s %s\n" "$(date -u +%T)" "$(curl -s -o /dev/null -m 4 -w "%{http_code}" https://sdtm.bojiang.org/api/health)"; sleep 1; done' > $OUT/poll_b.txt 2>/dev/null &
echo $! > $OUT/poll_b.pid

{ echo "[B0 …]"; VMS < $S/b0.vm.sh; STATE; echo "[B0b …]"; VMS < $S/b0b.vm.sh; } 2>&1 | tee $OUT/b0.txt
{ echo "[B1 T0=$(date -u +%FT%TZ)]"; VMS < $S/b1.vm.sh; echo "tee 退出码=$?"; STATE; } 2>&1 | tee $OUT/b1.txt
{ echo "[B2 开始 …]"; LIVE_RESTART; echo "[B3 T1=$(date -u +%FT%TZ)]"; } 2>&1 | tee $OUT/b2.txt
{ echo "[B4 …]"; curl -s -m 20 -o $OUT/b4_body.txt -w '%{http_code} %{content_type}\n' -X POST https://sdtm.bojiang.org/api/ask_stream -H 'Content-Type: application/json' -d '{"question":"drill","model":"haiku-5-5"}'
  python3 -c "…方案原样: 打印 detail.code…" $OUT/b4_body.txt; echo "正文字节数=$(wc -c < $OUT/b4_body.txt)"; cat $OUT/b4_body.txt; } 2>&1 | tee $OUT/b4.txt
node scripts/ui_ask.js https://sdtm.bojiang.org/ 'DM 域的必需变量有哪些？' $OUT/live_switch_zh.png | tee $OUT/b5_ui.json                                           # B5 (被开关拒绝, 不计数)
{ echo "[B7 …]"; VMS < $S/b7.vm.sh; echo "cp 退出码=$?"; STATE; } 2>&1 | tee $OUT/b7.txt
{ echo "[B8 开始 …]"; LIVE_RESTART; } 2>&1 | tee $OUT/b8.txt
{ echo "[B8b …]"; VMS < $S/b8b.vm.sh; } 2>&1 | tee $OUT/b8b.txt
node scripts/ui_ask.js https://sdtm.bojiang.org/ 'DM 域的必需变量有哪些？' $OUT/live_restored_zh.png | tee $OUT/b9_ui.json                                         # B9 第一次 (脚本截早了, 浏览器关掉时请求被断开)
{ echo "[B10 …]"; VMS < $S/b10.vm.sh; echo "rm 退出码=$?"; STATE; } 2>&1 | tee $OUT/b10.txt
# B9 的只读佐证 (方案之外; 第一次由执行者自己做, 第二次连同账本是协调方安排的):
VMS <<'EOF'
st=$(docker inspect -f '{{.State.StartedAt}}' sdtm-rag-public-api)
L() { docker logs --since "$st" sdtm-rag-public-api 2>&1 | sed 's/\x1b\[[0-9;]*m//g'; }
echo "POST /api/ask_stream 各状态码: $(L | grep -oE '"POST /api/ask_stream HTTP/[0-9.]+" [0-9]{3}' | awk '{print $NF}' | sort | uniq -c | tr '\n' ' ')"
for e in ask_stream stream_failed stream_refused model_fell_back retrieve_failed stream_retrieve_failed; do echo "事件 $e: $(L | grep -cE "^[0-9-]+ [0-9:]+ \[[a-z]+ *\] $e\b" || true)"; done
echo "Traceback: $(L | grep -c '^Traceback' || true)"
EOF
# → $OUT/b9_logcheck.txt
# B11:
kill $(cat $OUT/poll_b.pid)
{ source $S/p234.sh; echo "巡检定时器: $(VM "systemctl is-active sdtm-rag-public-isolation-watch.timer")"; } 2>&1 | tee $OUT/b11.txt
source $S/probe_targets.sh; TAG=b31d27af7599e5986e2b70c83058fd0c5a1f0fdd
VM "sudo docker run --rm -i --network sdtm-rag-public --entrypoint python 192.168.100.58/bojiang/sdtm-rag:$TAG - probe $LAN $NET" < $S/isolation_probe_b31d27a.py > $OUT/iso_after.json
VM "python3 - probe $LAN" < $S/isolation_probe_b31d27a.py > $OUT/iso_control.json
python3 -I $S/isolation_probe_b31d27a.py judge --isolated $OUT/iso_after.json --control $OUT/iso_control.json --isolated-net 10.201.8.0/24 > $OUT/iso_judge.txt
# 账本 (只读, 协调方安排): 第一次 B9 之后、第二次 B9 之后各一次
VM "docker exec -i sdtm-rag-public-api python -I -" < $S/b9_ledger.py      # → $OUT/b9_ledger_1.txt / b9_ledger_2.txt (第二次同时再跑一遍上面的日志计数)
# B9 第二次 (协调方同意):
node scripts/ui_ask2.js https://sdtm.bojiang.org/ 'DM 域的必需变量有哪些？' $OUT/live_restored_zh_2.png > $OUT/b9_2_ui.json
```

## 收尾核对（09:43:42Z 与第二次 B9 之后各一次；方案 4.4 的内容，写法是新的，只读）

```sh
{ STATE; VMS <<'EOF'
echo "名字以 .env 开头的条目数=$(sudo find /opt/sdtm-rag-public -maxdepth 1 -mindepth 1 -name '.env*' | wc -l)"
echo "演练用定时器数=$(systemctl list-timers --all --no-pager | grep -c 'sdtm-killswitch-drill' || true) 演练用单元数=$(systemctl list-units --all --no-pager | grep -c 'sdtm-killswitch-drill' || true)"
echo "测试副本: 容器 [$(docker ps -a --format '{{.Names}}' | grep -x sdtm-rag-drill || true)] 目录 [$(ls -d /tmp/drillpub 2>/dev/null || true)]"
for c in sdtm-rag-api sdtm-rag-ui sdtm-rag-public-api sdtm-rag-public-cloudflared; do docker inspect -f '{{.Name}} {{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{else}}n/a{{end}} started={{.State.StartedAt}} restarts={{.RestartCount}} oom={{.State.OOMKilled}}' $c; done
echo "容器总数=$(docker ps -a --format '{{.Names}}' | grep -c .) 运行中=$(docker ps --format '{{.Names}}' | grep -c .)"
EOF
echo "外部: 首页 $(curl -s -o /dev/null -m 8 -w '%{http_code}' https://sdtm.bojiang.org/) 健康 $(curl -s -o /dev/null -m 8 -w '%{http_code}' https://sdtm.bojiang.org/api/health)"; } 2>&1 | tee $OUT/closing.txt   # 第二次 → closing_2.txt
```

## 本机的假页面验证（不联网）

```sh
node scripts/ui_ask2.js "file://$E/uitest/index.html" '测试' $E/uitest/shot.png       # 新脚本: 等了约 5.6 秒, 正文 402 字, 额度 10/10 → 9/10
node scripts/ui_ask.js  "file://$E/uitest/index.html" '测试' $E/uitest/shot_old.png   # 旧脚本: 正文 2 字, 额度仍 10/10 (复现了截早的毛病)
```

第一次跑这两条时输出只打印在终端里；写记录时重跑了一遍，输出存在 `uitest/test_output.txt`。

## 没有存档原文的

- 仓库里被浏览器工具建出来的 `.playwright-mcp/`（3 个文件）是用 `rm -r .playwright-mcp` 删的；删之前只看了文件清单和时间。
- 两次 `orca orchestration task-update` 的进度记录、一次 `orca orchestration ask`。

## 整理时省略的（核对者指出）

- `p1_A.txt` 末行：`echo "origin/main(本地记录)=$(git rev-parse --short origin/main) 当前分支=$(git rev-parse --abbrev-ref HEAD)"`（本机只读）。
- `b9.txt` / `b9_2.txt`：`node …ui_ask*.js … | python3 -c "…从 JSON 里取 提问响应 / 错误提示 / 来源卡片数 / 字数 / 额度 打印一行…"`，前后各一行带时刻的标签。
- `b11.txt`：隔离探测三条命令之后各有一行 `echo "…退出码=$?" | tee -a $OUT/b11.txt`，最后 `cat $OUT/iso_judge.txt | tee -a $OUT/b11.txt`。
- `b9_ledger_2.txt` 末行：`echo "Traceback: … 容器启动时间: $st 重启计数=$(docker inspect -f '{{.RestartCount}}' sdtm-rag-public-api)"`。
- `closing*.txt` 末行：`echo "本机: 转发套接字 [$(ls /tmp/drill-fwd.sock 2>/dev/null)] 探测进程 [$(ps -p $(cat $OUT/poll_b.pid) -o pid= 2>/dev/null)]"`。
- 各处的 `[end …]`、`[B8 结束 …]`、`== P2 复核 ==`、`== P5 STATE 基线 ==`、`[A3d 之后 …]` 等带时刻的标签，以及 A3 里十六进制前的一行说明。
