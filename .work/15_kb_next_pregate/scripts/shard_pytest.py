"""在一个仓库检出里把 CI 同款 pytest 按文件分片并行跑; 每片用默认的 SIGINT 处置 (后台启动会继承「忽略」, 信号类测试会假绿)。
用法: python3 shard_pytest.py <检出目录> <日志目录> [片数=4]   退出码 0 = 每片都通过, 且没有浏览器类跳过"""
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

repo, logs, n = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int((sys.argv[3:] or [4])[0])
logs.mkdir(parents=True, exist_ok=True)
files = sorted((repo / "tests").rglob("test_*.py"), key=lambda p: -p.stat().st_size)
shards = [[] for _ in range(n)]
for f in files:
    min(shards, key=lambda s: sum(x.stat().st_size for x in s)).append(f)
t, ps = time.time(), []
for i, s in enumerate(shards):
    cmd = [str(repo / ".venv/bin/python"), "-m", "pytest", "-m", "not slow", "-q", "-o", "addopts=", "-rs", "-p", "no:cacheprovider", "--durations=5",
           f"--basetemp={logs}/tmp{i}", *[str(f.relative_to(repo)) for f in s]]
    ps.append(subprocess.Popen(cmd, cwd=repo, stdout=(logs / f"shard{i}.txt").open("w"), stderr=subprocess.STDOUT,
                               preexec_fn=lambda: signal.signal(signal.SIGINT, signal.default_int_handler)))
rcs, tot, bad = [p.wait() for p in ps], {}, []
for i in range(n):
    txt = (logs / f"shard{i}.txt").read_text(errors="replace")
    for num, k in re.findall(r"(\d+) (passed|failed|skipped|deselected|errors?|xfailed|xpassed)", txt.strip().splitlines()[-1]):
        tot[k] = tot.get(k, 0) + int(num)
    bad += re.findall(r"^SKIPPED .*(?:playwright|chromium/chrome).*", txt, re.M) + re.findall(r"^(?:FAILED|ERROR) .*", txt, re.M) + re.findall(r"^_{3,} (test\S+|ERROR.*) _{3,}$", txt, re.M)
print("rc", rcs, "合计", tot, f"{time.time() - t:.0f}s", "文件", len(files))
print("\n".join(x[:300] for x in bad))
sys.exit(1 if any(rcs) or any(x.startswith("SKIPPED") for x in bad) else 0)
