"""开机探测的变异验证 (docs/RULES.md 规则 5)。把一道防线拆掉, 确认测试变红, 记下 summary 行与失败信息。

    .venv/bin/python .work/13_boot_isolation_probe/evidence/checkpoints/mutate.py > <输出>.md

守的几条 (规则 5 记过的栽法):
  - 开跑前工作区必须干净, 基线必须全绿;
  - 每个变异前比对磁盘 sha256 与冻结的基线 (不符就拒跑): 上一个没还原干净的话不会带着污染往下跑;
  - 变异打上后回读, sha256 必须变了, 且新内容确实在文件里 (自证变异作用在了被测的那份文件上);
  - 还原用开跑前保存的原始字节回写, 放在 finally 里; 不用 git checkout;
  - 记 summary 行和每条失败的首行信息, 不只记条数; collection 期出错 (语法错) 单独标出来。
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BP = "deploy/public-net/boot_probe.py"
SVC = "deploy/public-net/sdtm-rag-public-boot-probe.service"
TMR = "deploy/public-net/sdtm-rag-public-boot-probe.timer"
TGT = "deploy/public-net/isolation_targets.env"
WF = ".gitea/workflows/sdtm-rag.yml"
TESTS = ["tests/test_boot_isolation_probe.py", "tests/test_workflow_conditions.py"]

# (编号, 拆的是哪道防线, 文件, 原文, 换成)
MUTATIONS = [
    ("M01", "judge 说 FAIL 就当泄漏 (外网不通、源地址不在网段也会停)", BP,
     '    if hit:\n        return LEAK, [f"leak:{token(t)}" for t in hit], lines\n',
     '    if hit or verdict == "FAIL":\n        return LEAK, [f"leak:{token(t)}" for t in hit] or ["judge-fail"], lines\n'),
    ("M02", "无结论也停连接器", BP,
     "        else:\n            wait = cfg.interval\n",
     "        else:\n            stop_connector(cfg, run, sleep, log)\n            wait = cfg.interval\n"),
    ("M03", "泄漏判定不看源地址", BP,
     '    if not in_net(isolated.get("src"), subnet):\n        return []\n    states = isolated.get("lan")\n',
     '    states = isolated.get("lan")\n'),
    ("M04", "观测到一次泄漏就停 (不复测)", BP,
     "LEAKS_TO_STOP = 2 ", "LEAKS_TO_STOP = 1 "),
    ("M05", "dry-run 也照停", BP,
     'action = stop_connector(cfg, run, sleep, log) if cfg.act else "none-dry-run"',
     "action = stop_connector(cfg, run, sleep, log)"),
    ("M06", "改了参数的运行照样有权停", BP,
     '    elif changed:\n        act, mode = False, "dry-run-forced-by:" + ",".join(changed)\n',
     '    elif changed:\n        act, mode = True, "dry-run-forced-by:" + ",".join(changed)\n'),
    ("M07", "确认泄漏也不停 (反方向)", BP,
     'action = stop_connector(cfg, run, sleep, log) if cfg.act else "none-dry-run"',
     'action = "none-dry-run"'),
    ("M08", "停错容器 (停成公开实例)", BP,
     'CONNECTOR = "sdtm-rag-public-cloudflared"', 'CONNECTOR = "sdtm-rag-public-api"'),
    ("M09", "judge 给 PASS 就通过, 不核对观测是否覆盖清单", BP,
     '    if verdict == "PASS" and not reasons:\n', '    if verdict == "PASS":\n'),
    ("M10", "内网目标不校验私有网段", BP,
     "        if not any(ip in net for net in _RFC1918):\n", "        if False:\n"),
    ("M11", "内网目标可以写公开子网里的其他地址", BP,
     "        if in_net(host, subnet) and ip != ipaddress.IPv4Address(GATEWAY):\n", "        if False:\n"),
    ("M12", "泄漏一次、复测通过时给 PASS", BP,
     "            if leaks:   # 先观测到过泄漏", "            if False:   # 先观测到过泄漏"),
    ("M13", "中断信号会被对照侧的宽泛 except 吞掉", BP,
     "class Interrupted(BaseException):", "class Interrupted(Exception):"),
    ("M14", "不核对连接器是否真的停了", BP,
     '        if s.returncode == 0 and running == "false":\n            return "connector-stopped"\n',
     '        if r.returncode == 0:\n            return "connector-stopped"\n'),
    ("M15", "探测容器允许拉镜像", BP, '"--pull", "never", ', ""),
    ("M16", "探测容器跑在默认网桥而不是公开网络", BP,
     '"--network", cfg.network, "--entrypoint"', '"--network", "bridge", "--entrypoint"'),
    ("M17", "状态不是字符串的输出放进判定", BP,
     "        if not all(isinstance(k, str) and isinstance(v, str) for k, v in obs[side].items()):\n",
     "        if False:\n"),
    ("M18", "容器输出里的换行原样进日志", BP,
     'return "".join(c if c.isprintable() else "?" for c in str(text))[:limit]', "return str(text)[:limit]"),
    ("M19", "单元的 ExecStart 带上 --dry-run (永远不会停)", SVC,
     "boot_probe.py\n", "boot_probe.py --dry-run\n"),
    ("M20", "服务进了开机事务", SVC,
     "TimeoutStartSec=60min\n", "TimeoutStartSec=60min\n\n[Install]\nWantedBy=multi-user.target\n"),
    ("M21", "定时器开机 10 秒就触发 (早于巡检第一轮)", TMR, "OnBootSec=2min", "OnBootSec=10s"),
    ("M22", "清单少一个内网目标", TGT, " 192.168.100.58:443", ""),
    ("M23", "workflow 读了别的文件", WF,
     "ISOLATION_TARGETS: deploy/public-net/isolation_targets.env", "ISOLATION_TARGETS: deploy/public-net/isolation.nft"),
    ("M24", "workflow 里又写回一份目标字面值", WF,
     "      ISOLATION_TARGETS: deploy/public-net/isolation_targets.env\n",
     '      ISOLATION_TARGETS: deploy/public-net/isolation_targets.env\n      ISOLATION_LAN: "10.201.8.1:22"\n'),
    ("M25", "workflow 的步骤不读清单文件", WF,
     '          if ! . "$ISOLATION_TARGETS"; then echo "读不到隔离探测的目标清单 $ISOLATION_TARGETS"; exit 1; fi\n', ""),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_tests() -> tuple[str, list[str], int]:
    # COLUMNS 调大: 短摘要里每条失败后面跟着的首行信息不被截断 (规则 5: 只记条数分不出「红对了」和「红错了原因」)
    r = subprocess.run([str(ROOT / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "-o", "addopts=", "-p",
                        "no:cacheprovider", "-rfE", "--tb=no", "-o",
                        "disable_test_id_escaping_and_forfeit_all_rights_to_community_support=True"],
                       cwd=ROOT, capture_output=True, text=True, env={**os.environ, "COLUMNS": "600"})
    lines = r.stdout.strip().splitlines()
    summary = lines[-1] if lines else "(没有输出)"
    failed = [ln for ln in lines if ln.startswith(("FAILED ", "ERROR "))]
    return summary, failed, r.returncode


def main() -> int:
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if dirty:
        print("工作区不干净, 拒跑:\n" + dirty, file=sys.stderr)
        return 2
    originals = {p: (ROOT / p).read_bytes() for p in {m[2] for m in MUTATIONS}}       # 冻结的基线, 全程只读
    baseline, failed, rc = run_tests()
    if rc != 0:
        print("基线不是全绿, 拒跑: " + baseline, file=sys.stderr)
        return 2
    print(f"# 变异验证结果\n\n基线提交 `{head}`; 基线: `{baseline}`\n")
    print("| # | 拆掉的防线 | 文件 | summary 行 | 变红的测试 (首行信息) |\n|---|---|---|---|---|")
    survived = []
    for mid, what, path, old, new in MUTATIONS:
        target = ROOT / path
        before = target.read_bytes()
        if sha(before) != sha(originals[path]):
            print(f"{mid}: {path} 与基线不同 (上一个变异没还原干净?), 拒跑", file=sys.stderr)
            return 2
        text = before.decode("utf-8")
        if text.count(old) != 1:
            print(f"{mid}: 原文在 {path} 里出现 {text.count(old)} 次, 应恰好 1 次", file=sys.stderr)
            return 2
        try:
            target.write_bytes(text.replace(old, new).encode("utf-8"))
            back = target.read_bytes()
            assert sha(back) != sha(before), f"{mid}: 写回后 sha256 没变"
            assert new.encode("utf-8") in back, f"{mid}: 新内容不在文件里"
            summary, failed, rc = run_tests()
        finally:
            target.write_bytes(originals[path])
        assert sha(target.read_bytes()) == sha(originals[path]), f"{mid}: 没还原干净"
        collect_error = any(ln.startswith("ERROR ") for ln in failed) or "error" in summary and "failed" not in summary
        if rc == 0:
            survived.append(mid)
        # 失败信息里的本机绝对路径 (带用户名、临时目录) 不进留档
        tidy = [re.sub(r"/(?:private/)?var/folders/\S+", "<临时目录>", ln.replace(str(ROOT), "<仓库根>")) for ln in failed]
        shown = [re.sub(r"\s+", " ", ln).replace("|", "\\|").replace("tests/test_boot_isolation_probe.py::", "")
                 .replace("tests/test_workflow_conditions.py::", "wf::")[:330] for ln in tidy[:4]]
        if len(failed) > 4:
            shown.append(f"…… 共 {len(failed)} 条")
        cell = "<br>".join(shown) or "**（没有测试变红）**"
        if collect_error:
            cell = "**collection 期出错, 不算测试抓住:** " + cell
        print(f"| {mid} | {what} | `{path}` | `{summary}` | {cell} |")
    after, _, rc = run_tests()
    clean = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"\n全部还原后再跑一遍: `{after}`; `git status --porcelain` 输出{'为空' if not clean else ': ' + clean}")
    print(f"\n存活的变异 (没有任何测试变红): {', '.join(survived) or '无'}")
    return 0 if not survived and rc == 0 and not clean else 1


if __name__ == "__main__":
    sys.exit(main())
