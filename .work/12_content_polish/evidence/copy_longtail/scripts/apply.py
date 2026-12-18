import json, re, sys
sys.path.insert(0, "/tmp/pipefish_runs")
from changes import C, NEW
p = "webchat/js/i18n.js"
s = open(p, encoding="utf-8").read()
STR = r'"(?:[^"\\]|\\.)*"'
for k, new in C.items():
    pat = re.compile(r'(  "' + re.escape(k) + r'": \[)(' + STR + r')(,\s*\n\s*)(' + STR + r')(,\s*\n\s*)(' + STR + r')(\])')
    m = pat.search(s); assert m, k
    old = [json.loads(m.group(i)) for i in (2, 4, 6)]
    vals = [n if n is not None else o for n, o in zip(new, old)]
    assert vals != old, f"{k}: 没有变化"
    rep = m.group(1) + json.dumps(vals[0], ensure_ascii=False) + m.group(3) + json.dumps(vals[1], ensure_ascii=False) + m.group(5) + json.dumps(vals[2], ensure_ascii=False) + m.group(7)
    s = s[:m.start()] + rep + s[m.end():]
block = ["  // ── 私有档才出现的标签: 检索范围 / 研读包 / 库判定 / 确定性核验 / 画面页 ──",
         "  // 2026-11-29 裁定「这次不译」, 2026-12-18 补齐三语 (中文格同时由日文 / 口语改为规范中文, 逐句见",
         "  // .work/12_content_polish/evidence/copy_longtail/CHANGES.md)。规则提示里括号中的日文是触发词原文, 中日两格照录。"]
for k, (zh, en, ja) in NEW.items():
    assert f'"{k}"' not in s, k
    block.append(f'  "{k}": [{json.dumps(zh, ensure_ascii=False)},\n    {json.dumps(en, ensure_ascii=False)},\n    {json.dumps(ja, ensure_ascii=False)}],')
end = s.index("\n};\n\n// 关于页的外链")
s = s[:end] + "\n" + "\n".join(block) + s[end:]
open(p, "w", encoding="utf-8").write(s)
print("changed", len(C), "new", len(NEW))
