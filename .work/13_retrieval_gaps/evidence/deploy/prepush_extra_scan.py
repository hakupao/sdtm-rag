"""推送前的补充扫描 (配合 p3_ui_byok_merge_prepush_scan.py 与 scripts/oidscan_evidence.py):
  1. 题面: scripts/leakscan_evidence.py 的 needle (GOLD_SETS 各题的 question), 按题集分开数; data/study/ 下的 4 个题集必须 0 命中,
     有命中时给出重合的最大长度 (向两边延伸到不再相同为止), 原文默认不打印 (--show-study 只在本机排查时用, 不要把输出存进仓库)。
  2. 禁用的内部域名: 取自 origin 的 fetch 地址 (运行时读, 不写在本文件里), 按二级域名的那个词不分大小写找。
  3. 本机 ssh 配置里的主机词 (Host / HostName, 运行时读, 不打印原值)。
扫的是 `git log -p <range>` 逐提交的新增行、文件路径与提交信息 (不是净差异)。
用法: .venv/bin/python <本文件> [<range>, 默认 origin/main..HEAD] [--min-len N, 默认 12] [--show-study]
退出码: 0 = 三项都是 0 (CDISC 公开题集 eval/ 下的命中只列数, 不算拦截); 1 = 有拦截项; 2 = needle 不完整。
"""
import collections
import os
import re
import subprocess
import sys

sys.path.insert(0, os.getcwd())
from scripts.leakscan_evidence import GOLD_SETS, STRIDE, collect_needles  # noqa: E402


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, errors="replace").stdout


args = [a for a in sys.argv[1:] if not a.startswith("--")]
rng = args[0] if args else "origin/main..HEAD"
min_len = int(sys.argv[sys.argv.index("--min-len") + 1]) if "--min-len" in sys.argv else 12
show_study = "--show-study" in sys.argv

commits = sh("git", "rev-list", "--reverse", rng).split()
rows = []                                   # (提交, 文件或 "提交信息", 文本)
for c in commits:
    for line in sh("git", "log", "-1", "--format=%B", c).splitlines():
        rows.append((c[:7], "提交信息", line))
    cur = "?"
    for line in sh("git", "show", "--format=", "--unified=0", "--no-color", "--text", c).splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else line[4:]
            rows.append((c[:7], cur, cur))
        elif line.startswith("+") and not line.startswith("+++"):
            rows.append((c[:7], cur, line[1:]))
assert len(rows) > 1000, "没有取到新增行"          # 下限: 防空扫
blob = "\n".join(t for _, _, t in rows)
print(f"范围 {rng}: {len(commits)} 个提交, 扫描 {len(rows)} 行 (新增行 + 路径 + 提交信息)")

# 1. 题面
needles, missing, per_set = collect_needles()
if missing:
    print("needle 不完整, 缺:", missing); sys.exit(2)
bad = 0
hits = collections.defaultdict(list)
for src, q in needles:
    if len(q) < min_len:
        continue
    best = 0
    for i in range(0, len(q) - min_len + 1, STRIDE):
        frag = q[i:i + min_len]
        if frag in blob:
            a, b = i, i + min_len               # 向两边延伸
            while a > 0 and q[a - 1:b] in blob: a -= 1
            while b < len(q) and q[a:b + 1] in blob: b += 1
            if b - a > best: best, span = b - a, (a, b)
    if best:
        hits[src].append((best, len(q), q[span[0]:span[1]]))
for name in GOLD_SETS:
    study = name.startswith("data/study/")
    hs = hits.get(name, [])
    print(f"  题集 {name}: {per_set[name]} 题, 命中 {len(hs)} 题 (min_len={min_len}, stride={STRIDE})" + (" ← 必须 0" if study else " (公开题集, 不拦)"))
    if study:
        bad += len(hs)
        for best, ql, frag in hs:
            print(f"      重合最长 {best} 个字符 (题面长 {ql})" + (f": {frag!r}" if show_study else ""))
    elif hs:
        print(f"      重合最长的前 3 处长度: {sorted((h[0] for h in hs), reverse=True)[:3]}; 整题出现的题数: {sum(h[0] == h[1] for h in hs)}")

# 2. 内部域名
host = re.sub(r"https://([^/]+)/.*", r"\1", sh("git", "remote", "get-url", "origin").strip())
word = host.split(".")[-2]
assert len(word) >= 4, "域名词太短"
dom_rows = [(c, f) for c, f, t in rows if word.lower() in t.lower()]
print(f"  内部域名 (取自 origin 地址, {len(word)} 个字母的词, 不分大小写): {len(dom_rows)} 行, {len({f for _, f in dom_rows})} 个文件")
bad += len(dom_rows)

# 3. ssh 配置里的主机词
words = set()
p = os.path.expanduser("~/.ssh/config")
if os.path.exists(p):
    for line in open(p, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*(Host|HostName)\s+(.+)", line, re.I)
        if m:
            words |= {w for w in m.group(2).split() if not re.search(r"[*?!]", w) and len(w) >= 4}
ssh_rows = [(c, f) for c, f, t in rows if any(w.lower() in t.lower() for w in words)]
print(f"  ssh 配置里的主机词 ({len(words)} 个, 不打印): {len(ssh_rows)} 行, {len({f for _, f in ssh_rows})} 个文件")
bad += len(ssh_rows)
for c, f in (dom_rows + ssh_rows)[:20]:
    print("      ", c, f)
print("拦截项合计:", bad)
sys.exit(1 if bad else 0)
