"""变异验证 (规则 5): 把部署预检读清单的几道防线逐个拆掉, 测试必须变红。在仓根的一份临时副本里做, 不碰工作区。
自证: 原文恰好出现一次; 写盘后回读并比 sha256; 未变异的副本先跑一遍必须全绿。
用法: .venv/bin/python .work/15_kb_next_pregate/scripts/mutate_targets.py"""
import concurrent.futures as cf
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
WF, BP, RT, KB = ".gitea/workflows/sdtm-rag.yml", "deploy/public-net/boot_probe.py", "deploy/public-net/read_targets.py", "deploy/public-net/isolation_targets.env"
L = 'if ! LAN=$(python3 deploy/public-net/read_targets.py "$ISOLATION_TARGETS" lan); then exit 1; fi'
E = 'if ! EGRESS=$(python3 deploy/public-net/read_targets.py "$ISOLATION_TARGETS" egress); then exit 1; fi'
M = [("基线 (不变异, 必须全绿)", None, "", ""),
     ("读失败不退出 (内网)", WF, L, L.replace("then exit 1", "then true")),
     ("读失败不退出 (外网)", WF, E, E.replace("then exit 1", "then true")),
     ("外网误读成内网", WF, E, E.replace(" egress)", " lan)")),
     ("改回 shell 的 .", WF, L, '. "$ISOLATION_TARGETS"; LAN=$ISOLATION_LAN'),
     ("读完再赋值", WF, E, E + "\n          LAN=10.201.8.1:22"),
     ("命令行末尾再给一次内网目标", WF, '--isolation-egress "$EGRESS"', '--isolation-egress "$EGRESS" --isolation-lan 10.201.8.1:22'),
     ("job env 里又写一份", WF, "      ISOLATION_TARGETS: deploy", '      ISOLATION_LAN: "10.201.8.1:22"\n      ISOLATION_TARGETS: deploy'),
     ("清单换成别的文件", WF, "ISOLATION_TARGETS: deploy/public-net/isolation_targets.env", "ISOLATION_TARGETS: deploy/public-net/other.env"),
     ("解析出错仍返回 0", RT, "file=sys.stderr)\n        return 1\n    print(", "file=sys.stderr)\n        return 0\n    print("),
     ("解析出错不说原因", RT, 'print(f"隔离探测的目标清单 {argv[0]} 不能用: {type(e).__name__}: {e}", file=sys.stderr)', "pass"),
     ("lan / egress 对调", RT, "lan if argv[1]", "egress if argv[1]"),
     ("不接 UnicodeDecodeError", RT, "(OSError, UnicodeDecodeError, ConfigError)", "(OSError, ConfigError)"),
     ("清单少一个内网目标", KB, " 172.22.0.1:22", ""),
     # 以下 5 个是审查者找到的存活变异, 2026-12-23 补测试后应当抓住
     ("步骤级 env 覆盖清单路径", WF, "        id: deploy\n        run: |\n          # 清单读不到", "        id: deploy\n        env:\n          ISOLATION_TARGETS: /tmp/x\n        run: |\n          # 清单读不到"),
     ("前一步写 GITHUB_ENV", WF, '          docker pull "$IMG"\n          # P2', '          docker pull "$IMG"\n          echo "ISOLATION_TARGETS=/tmp/x" >> "$GITHUB_ENV"\n          # P2'),
     ("公开腿 checkout 跟着 tag 走", WF, "isolation_targets.env\n    steps:\n      - uses: actions/checkout@v4\n", "isolation_targets.env\n    steps:\n      - uses: actions/checkout@v4\n        with:\n          ref: ${{ needs.deploy.outputs.tag }}\n"),
     ("步骤换工作目录", WF, "        id: deploy\n        run: |\n          # 清单读不到", "        id: deploy\n        working-directory: deploy\n        run: |\n          # 清单读不到"),
     ("赋值行只匹配开头", BP, "_ASSIGN.fullmatch", "_ASSIGN.match"),
     ("不查控制字符", RT, "if any(not c", "if False and any(not c")]


def one(m):
    name, f, old, new = m
    with tempfile.TemporaryDirectory(prefix="mut-") as t:
        r = Path(t) / "r"
        r.mkdir()
        for d in ("deploy", ".gitea", "docs/plans", "docs/design"):
            shutil.copytree(ROOT / d, r / d)
        (r / "tests").mkdir()
        for x in ("test_workflow_conditions.py", "conftest.py"):
            shutil.copy(ROOT / "tests" / x, r / "tests" / x)
        for x in ("server", "scripts", "eval"):
            shutil.copytree(ROOT / x, r / x, ignore=shutil.ignore_patterns("__pycache__", "runs"))
        shutil.copy(ROOT / "pyproject.toml", r)
        if f:
            s = (r / f).read_text()
            assert s.count(old) == 1, (name, s.count(old))
            (r / f).write_text(s.replace(old, new))
            assert hashlib.sha256((r / f).read_bytes()).digest() != hashlib.sha256((ROOT / f).read_bytes()).digest(), name
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider", "tests/test_workflow_conditions.py",
                            "--deselect", "tests/test_workflow_conditions.py::test_private_deploy_job_changed_only_where_intended",   # 这两条要读 git 历史, 副本里没有
                            "--deselect", "tests/test_workflow_conditions.py::test_kb_sync_private_leg_changed_only_where_intended"],
                           cwd=r, capture_output=True, text=True)
        last = [x for x in p.stdout.strip().splitlines() if "passed" in x or "failed" in x or "error" in x][-1:]
        return name, p.returncode, last, [x.split("::")[1].split(" ")[0][:80] for x in p.stdout.splitlines() if x.startswith("FAILED")][:3]


with cf.ThreadPoolExecutor(5) as ex:
    res = list(ex.map(one, M))
bad = 0
for i, (n, rc, last, red) in enumerate(res):
    ok = (rc == 0) if i == 0 else (rc == 1)
    bad += not ok
    print(f"{'OK  ' if ok else 'BAD '} {n} | rc={rc} {last} {red}")
print(f"变异 {len(M) - 1} 个, 抓住 {sum(r[1] == 1 for r in res[1:])} 个")
sys.exit(1 if bad else 0)
