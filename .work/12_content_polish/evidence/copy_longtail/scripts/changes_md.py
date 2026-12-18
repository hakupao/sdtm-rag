import json, subprocess
R = __import__("subprocess").check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
old=json.load(open("/tmp/pipefish_runs/tables.json"))["old"]; new=json.load(open("/tmp/pipefish_runs/new.json"))
rew=json.load(open(f"{R}/webchat/tests/zh_reworded_2026_12_18.json"))
PUB=("notes.","about.quota.","about.records.","site.notes","quota.rules","byok.hintPublic","about.byok.2pub","about.byok.k2pub","about.byok.k4pub","about.source.public","about.author.","about.what.public","about.what.home")
PRIV=("scope.","dossier.","corpus.","grounding.","pdf.","about.source.study","ex.4","byok.hintPrivate","about.byok.2priv","about.byok.k2priv","about.byok.k4priv")
def tier(k):
    if k.startswith(PRIV): return "私有档"
    if k.startswith(PUB): return "公开档"
    return "两档"
esc=lambda s: s.replace("|","\\|").replace("\n","<br>")
L=["# 文案长尾改动清单 (2026-12-18)","",
"生成: `scripts/` 下的脚本 (运行方法见 `scripts/README.md`) 对比 `git show HEAD:webchat/js/i18n.js` 与工作区的文案表 (逐格比对, 不是手抄); notices.js 的三张表见第三节。",
"标点规则: 中文格全角 (，；：（）「」), 日文格括号与冒号全角, 英文格半角; 「·」只作短标签之间的分隔。","",
"## 一、私有档中文界面: 逐句「原文 → 新文」","",
"私有档中文界面受基线保护 (`tests/fixtures/webchat_private_baseline.json`, 文件不重录)。下表 = `webchat/tests/zh_reworded_2026_12_18.json`,",
"浏览器测试 `_REWORDED_2026_12_18` 与 node 测试「2026-12-18 改写」共用这一份。「档位」= 这句在哪一档界面出现。","",
"| # | key | 档位 | 原文 | 新文 |","|---|---|---|---|---|"]
n=0
for k,v in rew.items():
    if tier(k)=="公开档": continue
    n+=1; L.append(f"| {n} | `{k}` | {tier(k)} | {esc(v['old'])} | {esc(v['new'])} |")
L+=["",f"私有档可见的中文改动共 {n} 句 (另有公开档专用的中文改动见第二节)。","",
"## 二、三语对照 (文案表全部改动 / 新增)","","| key | 档位 | 格 | 原文 | 新文 |","|---|---|---|---|---|"]
for k in new:
    for i,nm in ((0,"zh"),(1,"en"),(2,"ja")):
        o = old[k][i] if k in old else ("(新 key)" if i else (rew[k]["old"] if k in rew else "(新 key, 与旧硬编码相同)"))
        if k not in old or o!=new[k][i]:
            L.append(f"| `{k}` | {tier(k)} | {nm} | {esc(o)} | {esc(new[k][i])} |")
diff=subprocess.check_output(["git","diff","-U0","HEAD","--","webchat/js/notices.js"],cwd=R,text=True)
L+=["","## 三、notices.js (拒绝 / 降级 / 额度徽标, 按服务端 code 取文案, 三语各一张表)","","```diff",diff.strip(),"```",""]
open(f"{R}/.work/12_content_polish/evidence/copy_longtail/CHANGES.md","w",encoding="utf-8").write("\n".join(L))
print(n, sum(1 for x in L if x.startswith("| `")))
