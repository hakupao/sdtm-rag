"""规则 5 变异验证: 逐处改坏新开关的接线与关键逻辑, 看新写的测试会不会红。

自证 (docs/RULES.md 规则 5 的几种栽法逐条对应):
  * 变异前比对磁盘与 git HEAD 的内容 (不符即拒跑) —— 防止在脏基线上变异;
  * `old` 必须在文件里恰好出现一次, 写盘后回读确认 `new` 在、sha 变了 —— 防止「变异没打上」;
  * 还原用变异前保存的原始字节回写 (不用 git checkout), 放在 finally 里, 还原后再比 sha;
  * 记录 pytest 的 summary 行、红的用例名与第一条失败信息 (只记条数分不出「红对了」与「红错了原因」)。
用法: .venv/bin/python .work/13_retrieval_gaps/evidence/mutation.py > <输出>
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

TESTS = ["tests/test_attribute_filter.py", "tests/test_domain_attribute_facts.py", "tests/test_retrieval_gap_levers.py",
         "tests/test_heldout_retrieval_gaps.py", "tests/test_structured_lookup.py", "tests/test_structured_answer.py",
         "tests/test_grounding.py", "tests/test_code_grounding_fidelity.py"]
sha = lambda b: hashlib.sha256(b).hexdigest()[:12]

M = [  # (编号, 文件, old, new, 说明)
 ("M01", "server/main.py", "spec_seat_by_ask=s.spec_seat_by_ask_enabled,", "spec_seat_by_ask=True,", "生产接线: 席位开关写死 True"),
 ("M02", "server/main.py", "spec_seat_by_ask=s.spec_seat_by_ask_enabled,", "spec_seat_by_ask=False,", "生产接线: 席位开关写死 False"),
 ("M03", "server/main.py", "generic_var_usage_inject=s.generic_var_usage_inject_enabled,", "generic_var_usage_inject=True,", "生产接线: 注入开关写死 True"),
 ("M04", "server/main.py", "generic_var_usage_inject=s.generic_var_usage_inject_enabled,", "generic_var_usage_inject=False,", "生产接线: 注入开关写死 False"),
 ("M05", "server/main.py", "store, s.kb_root, s.domain_attribute_facts_enabled))", "store, s.kb_root, True))", "生产接线: 事实段开关写死 True"),
 ("M06", "server/main.py", "store, s.kb_root, s.domain_attribute_facts_enabled))", "store, s.kb_root, False))", "生产接线: 事实段开关写死 False"),
 ("M07", "eval/run_eval.py", "False if args.no_spec_seat_by_ask else settings.spec_seat_by_ask_enabled),", "True),", "评测接线: 席位开关写死 True"),
 ("M08", "eval/run_eval.py", "False if args.no_spec_seat_by_ask else settings.spec_seat_by_ask_enabled),", "False),", "评测接线: 席位开关写死 False"),
 ("M09", "eval/run_eval.py", "            False if args.no_generic_var_usage_inject\n            else settings.generic_var_usage_inject_enabled),", "            True),", "评测接线: 注入开关写死 True"),
 ("M10", "eval/run_eval.py", "            False if args.no_generic_var_usage_inject\n            else settings.generic_var_usage_inject_enabled),", "            False),", "评测接线: 注入开关写死 False"),
 ("M11", "eval/run_eval.py", "                False if args.no_domain_attribute_facts\n                else settings.domain_attribute_facts_enabled))", "                True))", "评测接线: 事实段开关写死 True"),
 ("M12", "eval/run_eval.py", "                False if args.no_domain_attribute_facts\n                else settings.domain_attribute_facts_enabled))", "                False))", "评测接线: 事实段开关写死 False"),
 ("M13", "eval/run_eval.py", "            getattr(rag, \"spec_seat_by_ask\", False) and rag.structured_lookup_enabled),", "            getattr(rag, \"spec_seat_by_ask\", False)),", "落盘标签: 不再要求 S1 开着"),
 ("M14", "server/config.py", "    domain_attribute_facts_enabled: bool = True", "    domain_attribute_facts_enabled: bool = False", "默认值: 事实段开关默认关"),
 ("M15", "server/config.py", "    generic_var_usage_inject_enabled: bool = True", "    generic_var_usage_inject_enabled: bool = False", "默认值: 注入开关默认关"),
 ("M16", "server/structured_answer.py", "                    groups.setdefault(rec[META_KEY[attr]], []).append(rec[\"name\"])",
  "                    groups.setdefault(self.store.variable_attributes(rec[\"name\"])[META_KEY[attr]], []).append(rec[\"name\"])", "属性表改用首见域的取值"),
 ("M17", "server/structured_answer.py", "                   if (rec := self.store.variable_attributes_in_domain(var, d)) is not None]", "                   if False and (rec := self.store.variable_attributes_in_domain(var, d)) is not None]", "点名变量那一行不再用本域取值 (条件 1)"),
 ("M18", "server/structured_answer.py", "                    f\"(from domains/{dom}/spec.md; all {len(recs)} variables, each listed once):\"", "                    f\"(all {len(recs)} variables, each listed once):\"", "属性表不写出处文件 (条件 2)"),
 ("M19", "server/structured_answer.py", "        if self.lookup.names_domain_specific_variable(query):\n            return \"\", {}", "        if False:\n            return \"\", {}", "点了具体变量的题也出属性表"),
 ("M20", "server/structured_answer.py", "        if not 1 <= len(domains) <= _MAX_TABLE_DOMAINS:", "        if not 1 <= len(domains):", "去掉最多 3 个域的上限"),
 ("M21", "server/rag.py", "                 if c.chunk_id not in safe][:m]", "                 ][:m]", "注入不再排除已稳在结果里的块"),
 ("M22", "server/rag.py", "    _GENERIC_VAR_USAGE_CHUNKS = 3", "    _GENERIC_VAR_USAGE_CHUNKS = 2", "注入块数 3 改 2"),
 ("M23", "server/rag.py", "        if not self.generic_var_usage_inject or self._structured_lookup is None:\n            return []", "        if self._structured_lookup is None:\n            return []", "注入不看开关"),
 ("M24", "server/rag.py", "        if self.spec_seat_by_ask and self._is_domain_spec(rel_path):", "        if self._is_domain_spec(rel_path):", "席位选择不看开关"),
 ("M25", "server/rag.py", "        if where is not None and where != {\"file_type\": \"chapter\"}:\n            return []  # the caller scoped", "        if False:\n            return []  # the caller scoped", "注入无视调用方限定的检索范围"),
 ("M26", "server/structured_lookup.py", "        if self._is_distribution_intent(query, query.lower()):\n            return None\n        return self.general_assumptions_file", "        return self.general_assumptions_file", "注入通道对分布题也触发"),
 ("M27", "server/structured_lookup.py", "            if tok in in_domain and tok not in named and not _DOMAIN_WORD_RE.fullmatch(tok):", "            if tok in in_domain and tok not in named:", "把英文词 DOMAIN 当成点名 DOMAIN 变量"),
 ("M28", "server/structured_lookup.py", "        recs = self.store.domain_variable_records(domain)\n        every",
  "        recs = [{**r, **{k: self.store.variable_attributes(r[\"name\"])[k] for k in (\"core\", \"role\", \"type\")}} for r in self.store.domain_variable_records(domain)]\n        every", "按属性选席改用首见域的取值"),
 ("M29", "server/attribute_filter.py", "    if not (_VARIABLE_NOUN.search(query) and _SET_CUE.search(query)):\n        return None", "    if not _VARIABLE_NOUN.search(query):\n        return None", "去掉「集合提问词」这一条"),
 ("M30", "tests/test_heldout_retrieval_gaps.py", "         for it in hc.load_items(SETS / name) if it[\"kind\"] in hc.OFFLINE_KINDS]", "         for it in hc.load_items(SETS / name) if it[\"kind\"] in ()]", "常设闸的题目抽取端变空"),
 ("M31", "server/structured_answer.py", "    lookup = None\n    if attribute_facts:", "    lookup = None\n    if not attribute_facts:", "工厂把开关方向接反"),
 ("M32", "server/structured_answer.py", "                           also_ok=tuple(sorted(group_sizes[c.subject] - {c.value})))", "                           also_ok=())", "属性表触发时不把各组大小交给计数闸 (子集计数又会被当成说错的总数)"),
 ("M33", "server/grounding.py", "            if n in also_ok:", "            if False:", "计数闸不看允许的子集计数"),
 ("M34", "server/structured_answer.py", "            if c.kind == \"variables\" and c.subject in group_sizes else c\n            for c in base.checkable_counts\n        ]", "            if c.kind == \"variables\" and c.subject in group_sizes else c\n            for c in base.checkable_counts\n            if not (c.kind == \"variables\" and c.subject in group_sizes)\n        ]", "属性表触发时整条撤掉总数核对 (审查 M4 指出的旧做法)"),
 # ── 独立审查 H1: 新功能进引擎之后的接线 ──
 ("M35", "server/rag.py", "            return self._add_generic_var_usage(query, merged, where, k, q_ret, q_emb)", "            return merged", "retrieve() 不再调用 F-1 通道"),
 ("M36", "server/rag.py", "                chunks = self._spec_seat_chunks(\n                    query, rel_path, n, query_embedding=query_embedding\n                )", "                chunks = self._lookup_chunks_for_file(\n                    query, rel_path, n, query_embedding=query_embedding\n                )", "S1 循环绕过按题面选席"),
 ("M37", "server/rag.py", "        self.spec_seat_by_ask = spec_seat_by_ask\n", "        self.spec_seat_by_ask = True\n", "__init__ 把席位开关写死 True"),
 ("M38", "server/rag.py", "        self.generic_var_usage_inject = generic_var_usage_inject\n", "        self.generic_var_usage_inject = False\n", "__init__ 把注入开关写死 False"),
 ("M39", "server/rag.py", "            return self._add_generic_var_usage(query, merged, where, k, q_ret, q_emb)", "            return self._add_generic_var_usage(query, merged, where, k, query, q_emb)", "F-1 的文件内检索用原句而不是扩写后的文本"),
 ("M40", "server/rag.py", "        self.spec_seat_by_ask = spec_seat_by_ask\n", "        self.spec_seat_by_ask = False\n", "__init__ 把席位开关写死 False"),
 ("M41", "server/rag.py", "        self.generic_var_usage_inject = generic_var_usage_inject\n", "        self.generic_var_usage_inject = True\n", "__init__ 把注入开关写死 True"),
 # ── 独立审查 M1 / M2 / M3 / M5 / M6 / L5 / L7 ──
 ("M42", "server/rag.py", "        safe = {c.chunk_id for c in retrieved[: max(k - m, 0)]}", "        safe = {c.chunk_id for c in retrieved}", "「已取到」按整份结果算 (末尾更相关的第 4 章块会被挤掉)"),
 ("M43", "server/rag.py", "        m = min(self._GENERIC_VAR_USAGE_CHUNKS, k // self._GENERIC_VAR_SEATS_PER_CHUNK)", "        m = self._GENERIC_VAR_USAGE_CHUNKS", "注入块数不随席位数缩减"),
 ("M44", "server/structured_answer.py", "                lines += [f\"  - {dom} — {attr} = {val} ({len(groups[val])}): {', '.join(groups[val])}\"", "                lines += [f\"  - {attr} = {val} ({len(groups[val])}): {', '.join(groups[val])}\"", "分组行不带域名 (第二个域的相同行会被合并去重删掉)"),
 ("M45", "server/structured_answer.py", "                ct_codes = list(dict.fromkeys(c for _d, rec in own for c in rec[\"ct_codes\"]))", "                ct_codes = attr[\"ct_codes\"]", "点名变量的 CT 码仍用首见域的"),
 ("M46", "server/structured_answer.py", "        if not self.lookup.has_domain_context(query):\n            return \"\", {}", "        if False:\n            return \"\", {}", "去掉「题面要有域的语境」这条守卫"),
 ("M47", "server/structured_lookup.py", "        if is_negated(bare):\n            return []", "        if False:\n            return []", "否定的筛选也照样选席"),
 ("M48", "server/structured_lookup.py", "                 if all(r[META_KEY[a]] in vals for a, vals in by_attr.items())]\n        if every:", "                 if any(r[META_KEY[a]] in vals for a, vals in by_attr.items())]\n        if every:", "多属性按「或」选"),
 ("M49", "server/structured_answer.py", "_MAX_TABLE_DOMAINS = 3", "_MAX_TABLE_DOMAINS = 2", "属性表的域上限 3 改 2"),
 ("M50", "server/structured_answer.py", "            log.warning(\"attribute_table_failed\", exc_info=True)\n            return base", "            raise", "属性表出错时连旧事实段一起丢"),
 ("M51", "server/structured_answer.py", "                    f\"(Role: {attr['role']}; Type: {attr['type']}; Core: {attr['core']}).\"", "                    f\"(role: {attr['role']}; Type: {attr['type']}; Core: {attr['core']}).\"", "改掉旧格式行的文字 (「关 = 旧输出」是否真的在比)"),
 # ── 独立审查复核 N1 ~ N4 ──
 ("M52", "eval/prod_wirein/check_code_grounding.py", "        \"spec_seat_by_ask\": levers.get(\"spec_seat_by_ask\", False),", "        \"spec_seat_by_ask\": False,", "CT 码闸重建引擎时不读席位开关"),
 ("M53", "eval/prod_wirein/check_code_grounding.py", "        \"generic_var_usage_inject\": levers.get(\"generic_var_usage_inject\", False),", "        \"generic_var_usage_inject\": levers.get(\"generic_var_usage_inject\", True),", "CT 码闸重建老报告时把注入开关当成开"),
 ("M54", "server/structured_answer.py", "    if named:\n        out |= {named, total - named}", "    if False:\n        out |= {named, total - named}", "允许的计数不含题面点名各组之和"),
 ("M55", "server/structured_answer.py", "                if 0 < both < len(recs):\n                    sizes.add(both)", "                if False:\n                    sizes.add(both)", "允许的计数不含多属性的交集"),
 ("M56", "server/structured_answer.py", "    out = set(sizes) | {total - n for n in sizes}", "    out = set(sizes)", "允许的计数不含补数"),
 ("M57", "server/structured_lookup.py", "        if self._query_longname_domains(query):\n            return True\n        # ... unless", "        if self._query_longname_domains(query):\n            return True\n        return False\n        # ... unless", "裸域码处在 SDTM 位置也不算有语境 (正常问法被误杀)"),
 ("M58", "server/structured_lookup.py", "        if not self.has_domain_context(query):\n            return []  # same guard", "        if False:\n            return []  # same guard", "按属性选席不要求域的语境"),
 ("M59", "server/attribute_filter.py", "(\"必需\", \"必填\", \"必須\", \"必须的\", \"必要的\", \"必要な\")", "(\"必需\", \"必填\", \"必須\", \"必须\", \"必要\")", "「必须 / 必要」不限形态 (日常的 must 也算 Req)"),
 ("M60", "server/structured_lookup.py", "    r\"need|needs|and|or|with|that|where|which|whose)(?![A-Za-z])\"", "    r\"need|needs)(?![A-Za-z])\"", "介词后的域码不认并列 / with / that 收尾"),
 ("M61", "server/structured_lookup.py", "                rf\"(?:{_ATTR_VALUE_WORD}\\s+)?(?i:variables?|vars?)(?![A-Za-z])\"", "                rf\"(?i:variables?|vars?)(?![A-Za-z])\"", "域码与 variables 之间不允许夹属性取值词"),
 ("M62", "server/structured_lookup.py", "(?:里|中|内|有|和|与|的|で|では|に|には|の|と)", "(?:里|中|内|有|的|で|では|に|には|の|と)", "域码后的并列助词「和 / 与」不算语境"),
]


def head_bytes(path):
    return subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, check=True).stdout


print("| # | 变异 | 结果 | pytest summary | 红的用例 (前 4) | 第一条失败信息 |")
print("|---|---|---|---|---|---|")
survived = []
ONLY = set(sys.argv[1:])          # 可选: 只跑指定编号 (调试变异本身时用)
for mid, path, old, new, why in M:
    if ONLY and mid not in ONLY:
        continue
    p = Path(path)
    orig = p.read_bytes()
    if orig != head_bytes(path):
        sys.exit(f"{mid}: {path} 与 HEAD 不一致, 拒跑")
    text = orig.decode("utf-8")
    if text.count(old) != 1:
        sys.exit(f"{mid}: old 在 {path} 里出现 {text.count(old)} 次, 变异定位失败")
    try:
        p.write_text(text.replace(old, new), encoding="utf-8")
        back = p.read_bytes()
        assert sha(back) != sha(orig) and new.encode("utf-8") in back, f"{mid}: 变异没打上"
        r = subprocess.run([sys.executable, "-m", "pytest", *TESTS, "-q", "-o", "addopts=", "-p", "no:warnings", "-x", "--tb=line"],
                           capture_output=True, text=True)
        out = r.stdout + r.stderr
    finally:
        p.write_bytes(orig)
        assert sha(p.read_bytes()) == sha(orig), f"{mid}: 还原失败"
    summary = (re.findall(r"^(?:=+ )?(\d+ (?:failed|passed|error)[^\n]*)", out, re.M) or ["(无 summary 行)"])[-1].strip("= ")
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", out, re.M)
    first = (re.findall(r"^(?:/|tests/|E ).*?(AssertionError[^\n]*|Error[^\n]*)", out, re.M) or [""])[0][:110].replace("|", "/")
    verdict = "红" if r.returncode != 0 and failed else ("**存活**" if r.returncode == 0 else "异常")
    if verdict != "红":
        survived.append(mid)
    print(f"| {mid} | {why} (`{path}`) | {verdict} | {summary} | {', '.join(f.split('::')[-1][:60] for f in failed[:4])} | {first} |")
    sys.stdout.flush()
print(f"\n共 {len(M)} 个变异; 没有被测试抓住的: {survived or '无'}")
print("还原自证: " + ", ".join(f"{pth}={'一致' if Path(pth).read_bytes() == head_bytes(pth) else '不一致!'}" for pth in sorted({m[1] for m in M})))
