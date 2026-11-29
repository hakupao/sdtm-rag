"""_progress.json / trace.jsonl 的三方合并 (两条并行分支都往里追加; 文本合并会冲突)。

用法:
  python p3_ui_byok_merge_json3way.py json  <base> <ours> <theirs> <out>
  python p3_ui_byok_merge_json3way.py jsonl <base> <ours> <theirs> <out>

规则 (遇到规则之外的情形直接报错, 不猜):
- dict: 逐键三方合并 (基点得是 dict 或没有这个键); 键的顺序 = ours 的顺序, theirs 新增的键接在后面。
- list: 基点已有的项只许一边改 (两边都改了同一项 → 报错; 两边都不许删项); 两边追加的项 ours 在前、theirs 在后。
- 标量: 只有一边改了就取改了的那边; 两边改成不同的值 → 报错。
- jsonl: 基点必须是两边的前缀; 输出 = 基点 + ours 新增的行 + theirs 新增的行 (不按 ts 重排: 原文件本来就不是按 ts 有序的)。
json 的输出格式 = json.dumps(ensure_ascii=False, indent=2) + 换行 (三个输入都要能按这个格式逐字节还原, 否则报错)。
"""
from __future__ import annotations

import json
import sys

_MISSING = object()


def merge(base, ours, theirs, path="$"):
    if ours == theirs:
        return ours
    if ours == base:
        return theirs
    if theirs == base:
        return ours
    if isinstance(ours, dict) and isinstance(theirs, dict) and (base is _MISSING or isinstance(base, dict)):
        b = base if isinstance(base, dict) else {}
        out = {}
        for k in list(ours) + [k for k in theirs if k not in ours]:
            bo, oo, to = b.get(k, _MISSING), ours.get(k, _MISSING), theirs.get(k, _MISSING)
            if oo is _MISSING and to is _MISSING:
                continue
            if oo is _MISSING or to is _MISSING:
                present = to if oo is _MISSING else oo
                if bo is _MISSING:
                    out[k] = present        # 只有一边新增
                    continue
                raise SystemExit(f"{path}.{k}: 一边删了键, 不处理")
            out[k] = merge(bo, oo, to, f"{path}.{k}")
        return out
    if isinstance(ours, list) and isinstance(theirs, list) and isinstance(base, list):
        n = len(base)
        if len(ours) < n or len(theirs) < n:
            raise SystemExit(f"{path}: 一边删了列表项, 不处理")
        # 基点已有的项: 两边都改了同一项 → 报错 (不按位置硬合: 一边删一项再补一项时, 位置对上的不是同一条记录)
        for i in range(n):
            if ours[i] != base[i] and theirs[i] != base[i] and ours[i] != theirs[i]:
                raise SystemExit(f"{path}[{i}]: 两边都改了基点已有的同一项, 不处理")
        head = [theirs[i] if ours[i] == base[i] else ours[i] for i in range(n)]
        return head + ours[n:] + theirs[n:]
    raise SystemExit(f"{path}: 两边改成了不同的值, 不处理")


def load_json(p):
    s = open(p, encoding="utf-8").read()
    d = json.loads(s)
    if json.dumps(d, ensure_ascii=False, indent=2) + "\n" != s:
        raise SystemExit(f"{p}: 不能按 indent=2 逐字节还原, 不处理")
    return d


def main():
    kind, base, ours, theirs, out = sys.argv[1:6]
    if kind == "json":
        m = merge(load_json(base), load_json(ours), load_json(theirs))
        open(out, "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
    elif kind == "jsonl":
        b, o, t = (open(p, encoding="utf-8").read().splitlines() for p in (base, ours, theirs))
        if o[:len(b)] != b or t[:len(b)] != b:
            raise SystemExit("jsonl: 基点不是两边的前缀, 不处理")
        lines = b + o[len(b):] + t[len(b):]
        for x in lines:
            json.loads(x)                   # 每一行都得是合法 JSON
        open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    else:
        raise SystemExit("第一个参数: json | jsonl")


if __name__ == "__main__":
    main()
