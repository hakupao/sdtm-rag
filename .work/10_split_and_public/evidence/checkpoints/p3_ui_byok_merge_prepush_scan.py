"""推送前检查: 逐提交扫 `git log -p <range>` 的新增行和提交信息 (不只扫净 diff: 净 diff 看不到「先加后删」的内容)。

用法:  python3 p3_ui_byok_merge_prepush_scan.py [<range>, 默认 origin/main..HEAD] [--show]
本机账号名、全名、git 作者名与邮箱、.env 里的取值都在运行时读取, 不写在本文件里, 也不打印原值。
--show: 密钥形状等命中逐条列出 (文件 + 打码后的片段), 供人判断; 不带时只出计数。
退出码: 有「拦截项」(home 路径 / 账号名 / 全名 / 邮箱原值 / .env 取值 / 非白名单邮箱) → 1; 否则 0。
密钥形状、JWT 形状、口令赋值形状只计数并列出, 不由本脚本放行或拦截 (由协调方定)。
"""
from __future__ import annotations

import collections
import glob
import os
import re
import struct
import subprocess
import sys


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, errors="replace").stdout


def runtime_needles():
    out = {}
    user = sh("whoami").strip()
    if user:
        out["本机账号名"] = user
    full = sh("id", "-F").strip()
    if full and full.lower() != user.lower():
        out["本机全名"] = full
    mail = sh("git", "config", "user.email").strip()
    if mail:
        out["提交者邮箱原值"] = mail
        local = mail.split("@")[0]
        if len(local) >= 6:
            out["提交者邮箱的本地部分"] = local
    return out


def env_values(path=".env"):
    vals = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip().strip("'\"")
            secretish = re.search(r"KEY|SECRET|TOKEN|PASS|CREDENTIAL|AUTH", k, re.I) and len(v) >= 8
            # 「服务商/模型名」形状的值是公开的模型标识 (如默认模型的配置), 不是密钥, 不参与比对
            opaque = (len(v) >= 24 and not re.search(r"\s", v) and not v.startswith(("[", "{", "/", "http"))
                      and not re.fullmatch(r"[a-z0-9_-]+/[a-z0-9.:_-]+", v))
            if (secretish or opaque) and not re.fullmatch(r"[\d.]+|true|false", v, re.I):
                vals.append(v)
    return vals


HOME = re.compile(r"(?:/Users|/home)/(?![<{$\[（(]|名|用户|…|\.\.\.|x+/|USER|user/|me/|you/|runner/|app/)[A-Za-z0-9._-]+")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
EMAIL_OK = re.compile(r"(?:noreply@anthropic\.com|@example\.(?:com|org|net)|@users\.noreply\.github\.com|\.(?:png|js|py|md|json|yml|sh)$|@\d)", re.I)
SECRET = re.compile(r"sk-[A-Za-z0-9_-]{6,}|tvly-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,}|AKIA[0-9A-Z]{12,}"
                    r"|xox[abprs]-[A-Za-z0-9-]{8,}|AIza[0-9A-Za-z_-]{20,}|PRIVATE KEY|Bearer\s+[A-Za-z0-9._~+/=-]{12,}")
JWT = re.compile(r"eyJ[A-Za-z0-9_-]{10,}")
PASSWD = re.compile(r"(?i)(?:password|passwd|secret|token|api[_-]?key)\s*[=:]\s*[\"'][^\"'\s<>{}$]{8,}[\"']|curl\s+[^\n]*-u\s+[^\s:$<]+:[^\s$<]+")


def mask(s):
    s = s.strip()
    return (s[:10] + "…(%d)" % len(s)) if len(s) > 14 else s


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show = "--show" in sys.argv
    rng = args[0] if args else "origin/main..HEAD"
    needles = runtime_needles()
    envv = env_values()
    commits = sh("git", "rev-list", "--reverse", rng).split()
    counts = collections.Counter()
    listed = collections.defaultdict(list)
    n_added = 0
    files = set()

    def scan(text, where, kind):
        for name, v in needles.items():
            if v.lower() in text.lower():
                counts[(name, kind)] += 1
                listed[name].append(where)
        for v in envv:
            if v in text:
                counts[(".env 里的取值", kind)] += 1
                listed[".env 里的取值"].append(where)
        if HOME.search(text):
            counts[("home 路径", kind)] += 1
            listed["home 路径"].append(where + "  " + HOME.search(text).group(0)[:7] + "…")
        for m in EMAIL.finditer(text):
            if not EMAIL_OK.search(m.group(0)):
                counts[("邮箱 (白名单外)", kind)] += 1
                listed["邮箱 (白名单外)"].append(where + "  …@" + m.group(0).split("@")[1])
        for label, rx in (("密钥形状", SECRET), ("JWT 形状", JWT), ("口令赋值形状", PASSWD)):
            ms = rx.findall(text)
            if ms:
                counts[(label, kind)] += 1
                listed[label].append(where + "  " + " | ".join(mask(x) for x in ms[:3]))

    for c in commits:
        msg = sh("git", "log", "-1", "--format=%B", c)
        for i, line in enumerate(msg.splitlines(), 1):
            scan(line, f"{c[:7]} 提交信息:{i}", "提交信息")
        patch = sh("git", "show", "--format=", "--unified=0", "--no-color", "--text", c)
        cur = "?"
        for line in patch.splitlines():
            if line.startswith("+++ "):
                cur = line[6:] if line.startswith("+++ b/") else line[4:]
                if cur != "/dev/null":
                    scan(cur, f"{c[:7]} 路径 {cur}", "新增行")      # 文件路径本身也算
                continue
            if line.startswith("+") and not line.startswith("+++"):
                if cur.endswith(".png"):
                    continue                 # 图片另查 (下面), 不按文本行扫
                n_added += 1
                files.add(cur)
                scan(line[1:], f"{c[:7]} {cur}", "新增行")

    # 图片: 数据块种类 + 原始字节里有没有账号名 / 全名 / 邮箱
    # 逐提交取 (不是净差异, 也不读工作区): 中途加入又删掉的图片也查得到
    pngs = []
    for c in commits:
        for f in sh("git", "show", "--format=", "--name-only", "--diff-filter=AM", c, "--", "*.png").split("\n"):
            if f.strip():
                pngs.append((c, f.strip()))
    kinds = collections.Counter()
    png_hit = 0
    for c, f in pngs:
        b = subprocess.run(["git", "show", f"{c}:{f}"], capture_output=True).stdout
        assert b[:8] == b"\x89PNG\r\n\x1a\n", (c, f)
        i = 8
        while i < len(b):
            n, t = struct.unpack(">I4s", b[i:i + 8])
            kinds[t.decode("latin1")] += 1
            i += 12 + n
            if t == b"IEND":
                break
        if i < len(b):
            kinds["<IEND 之后还有字节>"] += 1
        if any(v.lower().encode() in b.lower() for v in needles.values()):
            png_hit += 1

    print(f"范围 {rng}: {len(commits)} 个提交, 新增文本行 {n_added} 行, {len(files)} 个文本文件; PNG {len(pngs)} 张")
    print(f"运行时取到的本机标识 {len(needles)} 项 ({', '.join(needles)}); .env 里参与比对的取值 {len(envv)} 个 (不打印)")
    block = ["home 路径", "本机账号名", "本机全名", "提交者邮箱原值", "提交者邮箱的本地部分", ".env 里的取值", "邮箱 (白名单外)"]
    report = ["密钥形状", "JWT 形状", "口令赋值形状"]
    print("| 口径 | 新增行 | 提交信息 |")
    for name in block + report:
        print(f"| {name}{' (拦截项)' if name in block else ' (只计数)'} | {counts[(name, '新增行')]} | {counts[(name, '提交信息')]} |")
    print(f"| PNG: 元数据块 (IHDR / IDAT / IEND 之外) | {sum(v for k, v in kinds.items() if k not in ('IHDR', 'IDAT', 'IEND'))} | — |")
    print(f"| PNG: 原始字节里有本机标识 | {png_hit} | — |")
    print("PNG 数据块:", dict(kinds))
    for c in commits:
        subj = sh("git", "log", "-1", "--format=%s", c).strip()
        print(f"  {c[:7]}  [skip ci]={'是' if '[skip ci]' in sh('git', 'log', '-1', '--format=%B', c) else '否'}  {subj[:60]}")
    if show:
        for name in block + report:
            if listed[name]:
                print(f"--- {name} ({len(listed[name])})")
                for w in listed[name]:
                    print("   ", w)
    bad = sum(counts[(n, k)] for n in block for k in ("新增行", "提交信息")) + png_hit
    print("拦截项合计:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
