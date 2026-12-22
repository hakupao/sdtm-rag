"""检索缺口 F-1 / F-2 留出题的机械判定 (本仓唯一实现; `.work/13_retrieval_gaps/heldout/heldout_check.py` 只是转调)。

题集: 本目录 heldout_v1.yml (39 题, 规则写在文件头) 与 heldout_v2.yml (38 题, 独立出题人盲出)。
出处与冻结顺序: .work/13_retrieval_gaps/ (PLAN.md、PREREG_stage2.md、evidence/)。

两种用法:
  * 离线 (pytest, tests/test_heldout_retrieval_gaps.py): 只判事实段 —— `attr_filter` / `no_attr_table` /
    `facts_tokens` 三种 kind 只需要 meta.yaml, 不检索、不调 embedding。这是两条检索闸看不见的那一半
    (闸是 retrieval-only, recall 按文件算)。
  * 在线 (本文件的 CLI): 照生产默认构型造 CDISC 引擎 + answerer, 逐题 `rag.retrieve` + `answerer.resolve`,
    判全部 kind。查询嵌入调 OpenAI embedding (key 由 server.config 读 .env, 不打印); 不调答题模型。

  .venv/bin/python -m eval.heldout_gaps.check <输出.json> [--set <题集.yml>] [--sim <模块路径>:<工厂函数>]
  --set 缺省 = heldout_v1.yml。--sim 只供方案阶段模拟候选做法 (工厂函数收引擎与 answerer, 返回替身)。
退出码: 0 = 跑完 (红绿看输出); 2 = 题集与知识库原文不一致等脚本自身问题。
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

from server.config import settings

HERE = Path(__file__).resolve().parent


def build_engine():
    """CDISC 引擎, 实参逐项照 server/main.py lifespan (生产默认构型)。"""
    from server.domain_expand import build_expander
    from server.rag import RAGEngine

    s = settings
    return RAGEngine(
        chroma_dir=s.chroma_dir, kb_root=s.kb_root, collection_name=s.collection_name,
        embedding_model=s.embedding_model, top_k=s.top_k,
        structured_lookup_enabled=s.structured_lookup_enabled,
        domain_definition_seat=s.domain_definition_seat_enabled,
        domain_expander=build_expander(s) if s.domain_expand_enabled else None,
        hybrid_enabled=s.hybrid_enabled, hybrid_fusion=s.hybrid_fusion,
        hybrid_alpha=s.hybrid_alpha, hybrid_pool=s.hybrid_pool,
        bm25_query_stopwords=s.bm25_query_stopwords_enabled,
        spec_seat_by_ask=s.spec_seat_by_ask_enabled,
        generic_var_usage_inject=s.generic_var_usage_inject_enabled,
    )


def build_answerer():
    from server.main import maybe_build_answerer

    return maybe_build_answerer(settings)


def load_items(set_path: Path) -> list[dict]:
    items = yaml.safe_load(Path(set_path).read_text(encoding="utf-8"))
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{set_path}: 题号重复")
    return items


OFFLINE_KINDS = ("attr_filter", "no_attr_table", "facts_tokens")

VOCAB = {
    "Core": ["Req", "Exp", "Perm"],
    "Type": ["Char", "Num"],
    "Role": ["Identifier", "Topic", "Timing", "Rule", "Record Qualifier", "Variable Qualifier",
             "Result Qualifier", "Grouping Qualifier", "Synonym Qualifier"],
}


def spec_truth(domain: str) -> dict[str, dict[str, str]]:
    """独立解析 spec.md: 变量 -> {Type, Role, Core}。不经 SpecLoader / meta.yaml。"""
    out: dict[str, dict[str, str]] = {}
    cur = None
    for line in (settings.kb_root / "domains" / domain / "spec.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^### (\S+)\s*$", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^- \*\*(Type|Role|Core):\*\*\s*(.*?)\s*$", line)
        if m and cur:
            out.setdefault(cur, {})[m.group(1)] = m.group(2)
    return {k: v for k, v in out.items() if len(v) == 3}


def _has_token(text: str, tok: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(tok)}(?![A-Za-z0-9])", text) is not None


def _line_values(line: str, attr: str) -> set[str]:
    return {v for v in VOCAB[attr] if re.search(rf"(?<![A-Za-z]){re.escape(v)}(?![A-Za-z])", line)}


def family(c) -> str | None:
    """spec 块的「同名通用变量族」: 以本域码开头 -> '--' + 后缀; 否则 = section 名本身。纯元数据。"""
    if c.file_type != "spec" or not c.section or not c.domain:
        return None
    if c.section.startswith(c.domain) and len(c.section) > len(c.domain):
        return "--" + c.section[len(c.domain):]
    return c.section


def check(item: dict, chunks: list, facts_text: str) -> tuple[bool, str]:
    kind, ex = item["kind"], item["expect"]
    if kind == "chunk":
        hit = [i + 1 for i, c in enumerate(chunks)
               if c.source == ex["source"] and (c.section or "").startswith(ex["section_prefix"])]
        return bool(hit), f"期望 {ex['source']} §{ex['section_prefix'].strip()} 位次={hit or '不在 top15'}"
    if kind == "chunk_id_any":
        hit = [i + 1 for i, c in enumerate(chunks) if c.chunk_id in ex["chunk_ids"]]
        return bool(hit), f"期望 {ex['chunk_ids']} 任一, 位次={hit or '不在 top15'}"
    if kind == "no_attr_table":
        truth = spec_truth(ex["domain"])
        tied = set()
        for line in facts_text.splitlines():
            if any(len(_line_values(line, a)) == 1 for a in VOCAB):
                tied |= {v for v in truth if _has_token(line, v)}
        hit = [i + 1 for i, c in enumerate(chunks) if c.chunk_id in ex.get("chunk_ids", [])]
        return len(tied) <= 3, f"事实段里被关联到属性取值的 {ex['domain']} 变量 {len(tied)} 个 (要求 <= 3); 答案块位次(仅观察)={hit or '不在'}"
    if kind == "chunks_all":
        have = {(c.source, c.section) for c in chunks}
        miss = [f"{e['source']}#{e['section']}" for e in ex if (e["source"], e["section"]) not in have]
        return not miss, f"缺 {miss}" if miss else f"{len(ex)} 块都在"
    if kind == "family_min":
        doms = {c.domain for c in chunks if family(c) == ex["family"]}
        return len(doms) >= ex["n"], f"{ex['family']} 族不同域块数={len(doms)} (要求 >= {ex['n']})"
    if kind == "facts_tokens":
        miss = [t for t in ex["tokens"] if not _has_token(facts_text, t)]
        return not miss, f"事实段缺 {miss}" if miss else f"事实段含全部 {len(ex['tokens'])} 个"
    if kind == "attr_filter":
        dom, attr, val = ex["domain"], ex["attr"], ex["value"]
        truth = spec_truth(dom)
        want = [v for v, a in truth.items() if a[attr] == val]
        if sorted(want) != sorted(ex["expect_vars"]):
            sys.exit(f"ERR {item['id']}: expect_vars 与 spec.md 解析结果不一致: 题集 {sorted(ex['expect_vars'])} / 原文 {sorted(want)}")
        assoc: dict[str, set[str]] = defaultdict(set)
        via: dict[str, set[str]] = defaultdict(set)
        for c in chunks:
            if c.source == f"domains/{dom}/spec.md" and c.section in truth:          # (a)
                m = re.search(rf"^- \*\*{attr}:\*\*\s*(.*?)\s*$", c.text, re.M)
                if m:
                    assoc[c.section].add(m.group(1))
                    via[c.section].add("spec块")
            if c.source == "VARIABLE_INDEX.md" and c.domain == dom:                 # (c)
                for line in c.text.splitlines():
                    if line.startswith("|"):
                        vals = _line_values(line, attr)
                        if len(vals) == 1:
                            for var in truth:
                                if _has_token(line, var):
                                    assoc[var] |= vals
                                    via[var].add("VI域表")
        for line in facts_text.splitlines():                                         # (b)
            vals = _line_values(line, attr)
            if len(vals) == 1:
                for var in truth:
                    if _has_token(line, var):
                        assoc[var] |= vals
                        via[var].add("事实段")
        ok_vars = [v for v in want if val in assoc[v]]
        false_vars = [w for w in truth if w not in want and val in assoc[w]]
        srcs = sorted({s for v in ok_vars for s in via[v]})
        green = len(ok_vars) == len(want) and not false_vars
        return green, (f"{dom}.{attr}={val}: 期望 {len(want)} 个, 上下文里关联到 {len(ok_vars)} 个 (来源 {srcs}), "
                       f"误关联 {len(false_vars)} 个 {false_vars[:6]}; 缺 {[v for v in want if v not in ok_vars][:8]}")
    sys.exit(f"ERR 未知 kind {kind}")


def main() -> int:
    out_path = Path(sys.argv[1])
    rag, answerer = build_engine(), build_answerer()
    sim = None
    if "--sim" in sys.argv:
        sim = sys.argv[sys.argv.index("--sim") + 1]
        mod_path, fn = sim.rsplit(":", 1)
        spec = importlib.util.spec_from_file_location("sim_mod", mod_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rag, answerer = getattr(mod, fn)(rag, answerer)
    set_path = Path(sys.argv[sys.argv.index("--set") + 1]) if "--set" in sys.argv else HERE / "heldout_v1.yml"
    items = load_items(set_path)
    results, tally = [], defaultdict(lambda: [0, 0])
    for it in items:
        chunks = rag.retrieve(it["question"])
        facts = answerer.resolve(it["question"]) if answerer else None
        facts_text = "" if facts is None else facts.text_block
        green, detail = check(it, chunks, facts_text)
        tally[it["group"]][0 if green else 1] += 1
        print(f"{'GREEN' if green else 'RED  '} {it['id']:6s} [{it['group']:7s} {it['lang']}] {detail}")
        results.append({"id": it["id"], "group": it["group"], "lang": it["lang"], "green": green, "detail": detail,
                        "question": it["question"], "has_facts": facts is not None,
                        "top15": [{"chunk_id": c.chunk_id, "section": c.section, "via_lookup": c.via_lookup} for c in chunks]})
    summary = {g: {"green": v[0], "red": v[1]} for g, v in sorted(tally.items())}
    print("SUMMARY", json.dumps(summary, ensure_ascii=False), "sim =", sim, "set =", set_path.name)
    out_path.write_text(json.dumps({"sim": sim, "set": set_path.name, "summary": summary, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
