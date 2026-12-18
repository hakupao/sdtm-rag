# 重新生成: zh_reworded_2026_12_18.json (私有档中文逐句原文→新文)、p3_4c_productize.md 末节 (承诺句对照)、两个承诺指纹。
import json, subprocess, re, hashlib
R = __import__("subprocess").check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
def table(js):
    return json.loads(subprocess.check_output(["node", "-e", js], cwd=R))
old = json.load(open("/tmp/pipefish_runs/tables.json"))["old"]
new = table('import("./webchat/js/i18n.js").then(m=>{const o={};for(const k of m.keys())o[k]=m.entry(k);console.log(JSON.stringify(o))})')
json.dump(new, open("/tmp/pipefish_runs/new.json", "w"), ensure_ascii=False)
prev = json.load(open(f"{R}/webchat/tests/zh_reworded_2026_12_18.json"))
out = {}
for k, v in new.items():
    o = old[k][0] if k in old else prev[k]["old"] if k in prev else None
    if o is None:   # 新 key 且不在上一版对照表里 = 当初与旧的硬编码字一字不差 (生成时已剔除)
        continue
    if o != v[0]: out[k] = {"old": o, "new": v[0]}
p = f"{R}/webchat/tests/zh_reworded_2026_12_18.json"
open(p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
PK = re.search(r"const PROMISE_KEYS = \[(.*?)\];", open(f"{R}/webchat/tests/i18n.test.mjs").read(), re.S).group(1)
PK = re.findall(r'"([^"]+)"', PK)
L = ["", "## 补记 (2026-12-18): 承诺类文案标点统一 + 书面化 (文案长尾)", "",
"范围: `.work/12_content_polish` 第二轮 (问答站文案长尾)。原则: 只换标点 (中文全角、日文括号与冒号全角)、口语改书面语 (你→您、里→中、点→点击、记在→计入、占→占用、这样提问→使用自己的 key 提问 …),",
"**说的事不变** —— 不加、不减任何一项承诺; 必含词 (只在内存中使用 / 不写入磁盘 / 不写入日志 / 未加密 / 100 个字符 / 对它可见 / Cloudflare 有无) 照旧由 `i18n.test.mjs` 钉住;",
"唯一的措辞闸变化: `about.byok.k4pub`「不能改」→「不可更改」, 断言同步改为查「不可更改」(私有档那句仍断言不出现)。",
"对着代码重核的依据与 2026-11-29 核实表相同。逐句如下 (只列有变化的格):", "",
"**第二轮 (同日, bot 受托代裁) 两处措辞改动, 不止标点**: `about.source.p` 改写主语 (原句「由 CDISC…整理而成」可能被读成 CDISC 本身做的整理; 新句写明是 sdtm-pedia 项目据 CDISC 公开标准整理, 与 `vendor/sdtm-pedia/DISCLAIMER.md`「independent … NOT an official CDISC product」一致, 未新增承诺); 新增 `quota.rulesByok`: 自带 key 时徽标不显示重置时刻, title 换成这句, 不再说「徽标显示的时刻」; 「自带 key 不占用免费额度」依据 `server/quota.py` 第 420 行 (`if st.byok or not metered: return`), UTC 0 点重置同 `quota.rules`。", "",
"| key | 格 | 原文 | 新文 |", "|---|---|---|---|"]
for k in PK:
    for i, n in ((0, "zh"), (1, "en"), (2, "ja")):
        o = old[k][i] if k in old else "(新增)"
        if o != new[k][i]:
            L.append(f"| `{k}` | {n} | {o} | {new[k][i]} |")
L += ["", "独立复核 (规则 D) 与规则 A 抽检结论见 `.work/12_content_polish/evidence/copy_longtail/step_copy_audit.md`; 两个指纹 (`PROMISE_SHA`、`PROMISE_SHA_JA`) 已按新句更新。", ""]
cp = f"{R}/.work/10_split_and_public/evidence/checkpoints/p3_4c_productize.md"
c = open(cp, encoding="utf-8").read()
if "\n## 补记 (2026-12-18)" in c: c = c[:c.index("\n## 补记 (2026-12-18)")].rstrip("\n") + "\n"
open(cp, "w", encoding="utf-8").write(c + "\n".join(L))
h = hashlib.sha256(); hj = hashlib.sha256()
for k in PK:
    e = new[k]; h.update((k + "\0" + e[0] + "\0" + e[1] + "\1").encode()); hj.update((k + "\0" + e[2] + "\1").encode())
t = f"{R}/webchat/tests/i18n.test.mjs"; s = open(t, encoding="utf-8").read()
s = re.sub(r'(const PROMISE_SHA = ")[0-9a-f]{64}', r"\g<1>" + h.hexdigest(), s)
s = re.sub(r'(const PROMISE_SHA_JA = ")[0-9a-f]{64}', r"\g<1>" + hj.hexdigest(), s)
open(t, "w", encoding="utf-8").write(s)
print("reworded", len(out), "promise rows", sum(1 for x in L if x.startswith("| `")))
