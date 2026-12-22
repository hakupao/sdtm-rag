| # | 变异 | 结果 | pytest summary | 红的用例 (前 4) | 第一条失败信息 |
|---|---|---|---|---|---|
| M01 | 生产接线: 席位开关写死 True (`server/main.py`) | 红 | 1 failed, 72 passed in 15.05s | test_prod_engine_receives_each_lever_off_independently |  |
| M02 | 生产接线: 席位开关写死 False (`server/main.py`) | 红 | 1 failed, 71 passed in 22.57s | test_prod_engine_receives_both_levers_on_by_default |  |
| M03 | 生产接线: 注入开关写死 True (`server/main.py`) | 红 | 1 failed, 73 passed in 30.01s | test_prod_engine_receives_the_other_lever_off_independently |  |
| M04 | 生产接线: 注入开关写死 False (`server/main.py`) | 红 | 1 failed, 71 passed in 22.40s | test_prod_engine_receives_both_levers_on_by_default |  |
| M05 | 生产接线: 事实段开关写死 True (`server/main.py`) | 红 | 1 failed, 41 passed in 8.59s | test_prod_assembly_follows_the_setting_both_ways |  |
| M06 | 生产接线: 事实段开关写死 False (`server/main.py`) | 红 | 1 failed, 41 passed in 21.46s | test_prod_assembly_follows_the_setting_both_ways |  |
| M07 | 评测接线: 席位开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 43 passed in 38.67s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M08 | 评测接线: 席位开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 43 passed in 16.14s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M09 | 评测接线: 注入开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 43 passed in 26.07s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M10 | 评测接线: 注入开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 43 passed in 31.67s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M11 | 评测接线: 事实段开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 42 passed in 22.57s | test_eval_assembly_wires_the_answer_lever_both_ways |  |
| M12 | 评测接线: 事实段开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 42 passed in 32.59s | test_eval_assembly_wires_the_answer_lever_both_ways |  |
| M13 | 落盘标签: 不再要求 S1 开着 (`eval/run_eval.py`) | 红 | 1 failed, 44 passed in 28.56s | test_eval_levers_are_reported_off_without_s1 |  |
| M14 | 默认值: 事实段开关默认关 (`server/config.py`) | 红 | 1 failed, 40 passed in 5.55s | test_default_setting_is_on |  |
| M15 | 默认值: 注入开关默认关 (`server/config.py`) | 红 | 1 failed, 40 passed in 13.07s | test_default_setting_is_on |  |
| M16 | 属性表改用首见域的取值 (`server/structured_answer.py`) | 红 | 1 failed, 23 passed in 5.32s | test_table_groups_by_asked_attribute_with_own_domain_values | AssertionError: assert '  - Core = Exp (1): PRSTDTC' in ['- Domain **PR** — Procedures (Class: Interventions;  |
| M17 | 点名变量那一行不再用本域取值 (条件 1) (`server/structured_answer.py`) | 红 | 1 failed, 32 passed in 8.86s | test_named_variable_line_uses_the_asked_domains_values | AssertionError: assert '- **VISITNUM** in domain PR — Visit Number (Role: Timing; Type: Num; Core: Perm) [from |
| M18 | 属性表不写出处文件 (条件 2) (`server/structured_answer.py`) | 红 | 1 failed, 23 passed in 5.79s | test_table_groups_by_asked_attribute_with_own_domain_values | AssertionError: assert ('from domains/PR/spec.md' in '- Domain **PR** — variables grouped by Core (all 45 vari |
| M19 | 点了具体变量的题也出属性表 (`server/structured_answer.py`) | 红 | 1 failed, 105 passed in 27.36s | test_heldout_item_is_green_from_facts_alone[heldout_v2:D07] | AssertionError: D07 (VSORRESU in the VS domain has the role "Variable Qualifier". What does that role mean, an |
| M20 | 去掉最多 3 个域的上限 (`server/structured_answer.py`) | 红 | 1 failed, 29 passed in 5.63s | test_table_does_not_fire[Which | AssertionError: assert (StructuredFacts(text_block='- Domain **DM** — variables grouped by Core (from domains/ |
| M21 | 注入不再排除已取到的块 (`server/rag.py`) | 红 | 1 failed, 64 passed in 10.91s | test_only_chunks_not_already_retrieved_are_added | AssertionError: assert 2 == 1 |
| M22 | 注入块数 3 改 2 (`server/rag.py`) | 红 | 1 failed, 65 passed in 32.97s | test_at_most_three_chunks_and_in_file_search_uses_the_search | AssertionError: assert (['chapters/ch...ptions.md#31'] == ['chapters/ch...ptions.md#32'] |
| M23 | 注入不看开关 (`server/rag.py`) | 红 | 1 failed, 66 passed in 45.52s | test_lever_off_adds_nothing | AssertionError: assert [RetrievedChunk(chunk_id='domains/DM/assumptions.md#1', source='domains/DM/assumptions. |
| M24 | 席位选择不看开关 (`server/rag.py`) | 红 | 1 failed, 51 passed in 12.69s | test_lever_off_is_plain_in_file_cosine | AssertionError: assert ['domains/DM/...DM/spec.md#2'] == ['domains/DM/...DM/spec.md#0'] |
| M25 | 注入无视调用方限定的检索范围 (`server/rag.py`) | 红 | 1 failed, 67 passed in 9.44s | test_distribution_ask_and_scoped_search_add_nothing | AssertionError: assert [RetrievedChunk(chunk_id='domains/DM/assumptions.md#1', source='domains/DM/assumptions. |
| M26 | 注入通道对分布题也触发 (`server/structured_lookup.py`) | 红 | 1 failed, 59 passed in 7.70s | test_usage_channel_stays_silent[Which | AssertionError: assert 'chapters/ch04_general_assumptions.md' is None |
| M27 | 把英文词 DOMAIN 当成点名 DOMAIN 变量 (`server/structured_lookup.py`) | 红 | 1 failed, 46 passed in 4.75s | test_domain_anchor_word_is_not_the_domain_variable | AssertionError: assert ['DOMAIN'] == [] |
| M28 | 按属性选席改用首见域的取值 (`server/structured_lookup.py`) | 红 | 1 failed, 48 passed in 4.69s | test_attribute_selection_uses_the_domains_own_values | AssertionError: assert ['ETCD'] == ['ARMCD'] |
| M29 | 去掉「集合提问词」这一条 (`server/attribute_filter.py`) | 红 | 1 failed, 17 passed in 1.07s | test_stays_silent_on_other_shapes[CM | AssertionError: CM 域的 spec 里有些变量的 Core 是 Perm, 还要留一个空列吗? |
| M30 | 常设闸的题目抽取端变空 (`tests/test_heldout_retrieval_gaps.py`) | 红 | 1 failed, 74 passed in 6.20s | test_the_offline_part_is_not_empty | AssertionError: assert 0 == 23 |
| M31 | 工厂把开关方向接反 (`server/structured_answer.py`) | 红 | 1 failed, 39 passed in 1.27s | test_factory_wires_the_lever_both_ways | AssertionError: assert None is not None |
| M32 | 属性表触发时不撤掉域变量总数的计数核对 (`server/structured_answer.py`) | 红 | 1 failed, 30 passed in 1.23s | test_subset_count_is_not_corrected_as_a_wrong_domain_total | AssertionError: assert ('EX', 'variables') not in {('EX', 'variables')} |

共 32 个变异; 没有被测试抓住的: 无
还原自证: eval/run_eval.py=一致, server/attribute_filter.py=一致, server/config.py=一致, server/main.py=一致, server/rag.py=一致, server/structured_answer.py=一致, server/structured_lookup.py=一致, tests/test_heldout_retrieval_gaps.py=一致
