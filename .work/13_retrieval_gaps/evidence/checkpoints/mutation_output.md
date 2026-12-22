| # | 变异 | 结果 | pytest summary | 红的用例 (前 4) | 第一条失败信息 |
|---|---|---|---|---|---|
| M01 | 生产接线: 席位开关写死 True (`server/main.py`) | 红 | 1 failed, 101 passed in 10.59s | test_prod_engine_receives_each_lever_off_independently |  |
| M02 | 生产接线: 席位开关写死 False (`server/main.py`) | 红 | 1 failed, 100 passed in 9.48s | test_prod_engine_receives_both_levers_on_by_default |  |
| M03 | 生产接线: 注入开关写死 True (`server/main.py`) | 红 | 1 failed, 102 passed in 11.14s | test_prod_engine_receives_the_other_lever_off_independently |  |
| M04 | 生产接线: 注入开关写死 False (`server/main.py`) | 红 | 1 failed, 100 passed in 8.45s | test_prod_engine_receives_both_levers_on_by_default |  |
| M05 | 生产接线: 事实段开关写死 True (`server/main.py`) | 红 | 1 failed, 61 passed in 4.19s | test_prod_assembly_follows_the_setting_both_ways |  |
| M06 | 生产接线: 事实段开关写死 False (`server/main.py`) | 红 | 1 failed, 38 passed in 2.62s | test_second_domains_identical_group_survives_the_facts_merge |  |
| M07 | 评测接线: 席位开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 63 passed in 6.97s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M08 | 评测接线: 席位开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 63 passed in 6.22s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M09 | 评测接线: 注入开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 63 passed in 6.65s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M10 | 评测接线: 注入开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 63 passed in 5.16s | test_eval_assembly_wires_the_retrieval_levers_both_ways |  |
| M11 | 评测接线: 事实段开关写死 True (`eval/run_eval.py`) | 红 | 1 failed, 62 passed in 4.14s | test_eval_assembly_wires_the_answer_lever_both_ways |  |
| M12 | 评测接线: 事实段开关写死 False (`eval/run_eval.py`) | 红 | 1 failed, 62 passed in 3.45s | test_eval_assembly_wires_the_answer_lever_both_ways |  |
| M13 | 落盘标签: 不再要求 S1 开着 (`eval/run_eval.py`) | 红 | 1 failed, 64 passed in 4.85s | test_eval_levers_are_reported_off_without_s1 |  |
| M14 | 默认值: 事实段开关默认关 (`server/config.py`) | 红 | 1 failed, 38 passed in 2.09s | test_second_domains_identical_group_survives_the_facts_merge |  |
| M15 | 默认值: 注入开关默认关 (`server/config.py`) | 红 | 1 failed, 60 passed in 1.68s | test_default_setting_is_on |  |
| M16 | 属性表改用首见域的取值 (`server/structured_answer.py`) | 红 | 1 failed, 34 passed in 1.74s | test_table_groups_by_asked_attribute_with_own_domain_values | AssertionError: assert '  - PR — Core = Exp (1): PRSTDTC' in ['- Domain **PR** — Procedures (Class: Interventi |
| M17 | 点名变量那一行不再用本域取值 (条件 1) (`server/structured_answer.py`) | 红 | 1 failed, 51 passed in 3.29s | test_named_variable_line_uses_the_asked_domains_values | AssertionError: assert '- **VISITNUM** in domain PR — Visit Number (Role: Timing; Type: Num; Core: Perm) [from |
| M18 | 属性表不写出处文件 (条件 2) (`server/structured_answer.py`) | 红 | 1 failed, 34 passed in 2.37s | test_table_groups_by_asked_attribute_with_own_domain_values | AssertionError: assert ('from domains/PR/spec.md' in '- Domain **PR** — variables grouped by Core (all 45 vari |
| M19 | 点了具体变量的题也出属性表 (`server/structured_answer.py`) | 红 | 1 failed, 138 passed in 13.32s | test_heldout_item_is_green_from_facts_alone[heldout_v2:D07] | AssertionError: D07 (VSORRESU in the VS domain has the role "Variable Qualifier". What does that role mean, an |
| M20 | 去掉最多 3 个域的上限 (`server/structured_answer.py`) | **存活** | 269 passed in 12.82s |  |  |
| M21 | 注入不再排除已稳在结果里的块 (`server/rag.py`) | 红 | 1 failed, 86 passed in 5.61s | test_only_chunks_not_safely_retrieved_are_added | AssertionError: assert ['domains/DM/...X0/spec.md#0'] == ['domains/DM/...ptions.md#25'] |
| M22 | 注入块数 3 改 2 (`server/rag.py`) | 红 | 1 failed, 86 passed in 5.52s | test_only_chunks_not_safely_retrieved_are_added | AssertionError: assert ['domains/DM/...X0/spec.md#0'] == ['domains/DM/...ptions.md#25'] |
| M23 | 注入不看开关 (`server/rag.py`) | 红 | 1 failed, 95 passed in 5.47s | test_lever_off_adds_nothing | AssertionError: assert [RetrievedChunk(chunk_id='domains/DM/assumptions.md#1', source='domains/DM/assumptions. |
| M24 | 席位选择不看开关 (`server/rag.py`) | 红 | 1 failed, 73 passed in 5.63s | test_lever_off_is_plain_in_file_cosine | AssertionError: assert ['domains/DM/...DM/spec.md#2'] == ['domains/DM/...DM/spec.md#0'] |
| M25 | 注入无视调用方限定的检索范围 (`server/rag.py`) | 红 | 1 failed, 96 passed in 5.59s | test_distribution_ask_and_scoped_search_add_nothing | AssertionError: assert [RetrievedChunk(chunk_id='domains/DM/assumptions.md#1', source='domains/DM/assumptions. |
| M26 | 注入通道对分布题也触发 (`server/structured_lookup.py`) | 红 | 1 failed, 81 passed in 5.57s | test_usage_channel_stays_silent[Which | AssertionError: assert 'chapters/ch04_general_assumptions.md' is None |
| M27 | 把英文词 DOMAIN 当成点名 DOMAIN 变量 (`server/structured_lookup.py`) | 红 | 1 failed, 66 passed in 6.34s | test_domain_anchor_word_is_not_the_domain_variable | AssertionError: assert ['DOMAIN'] == [] |
| M28 | 按属性选席改用首见域的取值 (`server/structured_lookup.py`) | 红 | 1 failed, 68 passed in 5.58s | test_attribute_selection_uses_the_domains_own_values | AssertionError: assert ['ETCD'] == ['ARMCD'] |
| M29 | 去掉「集合提问词」这一条 (`server/attribute_filter.py`) | 红 | 1 failed, 17 passed in 1.57s | test_stays_silent_on_other_shapes[CM | AssertionError: CM 域的 spec 里有些变量的 Core 是 Perm, 还要留一个空列吗? |
| M30 | 常设闸的题目抽取端变空 (`tests/test_heldout_retrieval_gaps.py`) | 红 | 1 failed, 107 passed in 12.22s | test_the_offline_part_is_not_empty | AssertionError: assert 0 == 23 |
| M31 | 工厂把开关方向接反 (`server/structured_answer.py`) | 红 | 1 failed, 38 passed in 2.36s | test_second_domains_identical_group_survives_the_facts_merge |  |
| M32 | 属性表触发时不把各组大小交给计数闸 (子集计数又会被当成说错的总数) (`server/structured_answer.py`) | 红 | 1 failed, 48 passed in 2.88s | test_subset_count_is_not_corrected_as_a_wrong_domain_total | AssertionError: assert ([{'expected':...bject': 'EX'}] == [] |
| M33 | 计数闸不看允许的子集计数 (`server/grounding.py`) | 红 | 1 failed, 48 passed in 2.68s | test_subset_count_is_not_corrected_as_a_wrong_domain_total | AssertionError: assert ([{'expected':...bject': 'EX'}] == [] |
| M34 | 属性表触发时整条撤掉总数核对 (审查 M4 指出的旧做法) (`server/structured_answer.py`) | **存活** | 269 passed in 13.14s |  |  |
| M35 | retrieve() 不再调用 F-1 通道 (`server/rag.py`) | 红 | 1 failed, 103 passed in 7.40s | test_retrieve_adds_chapter_chunks_only_with_the_lever_on | AssertionError: assert (['domains/AE/...mptions.md#2'] == ['chapters/ch...mptions.md#2'] |
| M36 | S1 循环绕过按题面选席 (`server/rag.py`) | 红 | 1 failed, 104 passed in 7.56s | test_retrieve_seats_the_asked_variables_only_with_the_lever_ | AssertionError: assert ['DMDY', 'DMD...E', 'STUDYID'] == ['STUDYID', '...BJID', 'DMDY'] |
| M37 | __init__ 把席位开关写死 True (`server/rag.py`) | 红 | 1 failed, 104 passed in 11.99s | test_retrieve_seats_the_asked_variables_only_with_the_lever_ | AssertionError: assert ['STUDYID', '...BJID', 'DMDY'] == ['DMDY', 'DMD...E', 'STUDYID'] |
| M38 | __init__ 把注入开关写死 False (`server/rag.py`) | 红 | 1 failed, 103 passed in 11.25s | test_retrieve_adds_chapter_chunks_only_with_the_lever_on | AssertionError: assert (['domains/AE/...mptions.md#2'] == ['chapters/ch...mptions.md#2'] |
| M39 | F-1 的文件内检索用原句而不是扩写后的文本 (`server/rag.py`) | 红 | 1 failed, 103 passed in 9.15s | test_retrieve_adds_chapter_chunks_only_with_the_lever_on | AssertionError: assert ['How should ...rtial dates?'] == ['How should ...es? EXPANDED'] |
| M40 | __init__ 把席位开关写死 False (`server/rag.py`) | 红 | 1 failed, 104 passed in 8.99s | test_retrieve_seats_the_asked_variables_only_with_the_lever_ | AssertionError: assert ['DMDY', 'DMD...E', 'STUDYID'] == ['STUDYID', '...BJID', 'DMDY'] |
| M41 | __init__ 把注入开关写死 True (`server/rag.py`) | 红 | 1 failed, 103 passed in 10.80s | test_retrieve_adds_chapter_chunks_only_with_the_lever_on |  |
| M42 | 「已取到」按整份结果算 (末尾更相关的第 4 章块会被挤掉) (`server/rag.py`) | 红 | 1 failed, 87 passed in 7.48s | test_a_better_chapter_chunk_in_the_tail_is_not_pushed_out | AssertionError: assert ['chapters/ch...ptions.md#28'] == ['chapters/ch...ptions.md#27'] |
| M43 | 注入块数不随席位数缩减 (`server/rag.py`) | 红 | 1 failed, 89 passed in 6.17s | test_added_chunks_scale_with_the_seat_count[10-2] | AssertionError: assert ['chapters/ch...ptions.md#32'] == ['chapters/ch...ptions.md#31'] |
| M44 | 分组行不带域名 (第二个域的相同行会被合并去重删掉) (`server/structured_answer.py`) | 红 | 1 failed, 34 passed in 1.84s | test_table_groups_by_asked_attribute_with_own_domain_values | AssertionError: assert '  - PR — Core = Exp (1): PRSTDTC' in ['- Domain **PR** — Procedures (Class: Interventi |
| M45 | 点名变量的 CT 码仍用首见域的 (`server/structured_answer.py`) | 红 | 1 failed, 52 passed in 1.96s | test_named_variable_line_uses_the_asked_domains_ct_codes | AssertionError: assert 'Controlled-terminology codes: C119013.' in '- **FOCID** in domain OE — Focus of Study- |
| M46 | 去掉「题面要有域的语境」这条守卫 (`server/structured_answer.py`) | 红 | 1 failed, 39 passed in 2.32s | test_everyday_wording_does_not_fire_the_table[Which | AssertionError: assert (StructuredFacts(text_block='- Domain **PR** — variables grouped by Core (from domains/ |
| M47 | 否定的筛选也照样选席 (`server/structured_lookup.py`) | 红 | 1 failed, 69 passed in 6.86s | test_negated_filter_gets_no_opinion | AssertionError: assert ['STUDYID', '...M', 'AEDECOD'] == [] |
| M48 | 多属性按「或」选 (`server/structured_lookup.py`) | 红 | 1 failed, 70 passed in 6.99s | test_several_attributes_are_combined_with_and_then_or | AssertionError: assert (['STUDYID', 'DOMAIN', 'USUBJID', 'LBGRPID', 'LBREFID', 'LBSPID', ...] and False) |
| M49 | 属性表的域上限 3 改 2 (`server/structured_answer.py`) | 红 | 1 failed, 37 passed in 1.69s | test_table_fires_for_exactly_three_domains | AssertionError: assert [] == ['DM', 'AE', 'CM'] |
| M50 | 属性表出错时连旧事实段一起丢 (`server/structured_answer.py`) | 红 | 1 failed, 43 passed in 1.97s | test_table_failure_keeps_the_legacy_facts | Error: boom |
| M51 | 改掉旧格式行的文字 (「关 = 旧输出」是否真的在比) (`server/structured_answer.py`) | 红 | 1 failed, 55 passed in 1.79s | test_lever_off_is_the_legacy_output[What | AssertionError: assert '- **VISITNUM...** variables.' == '- **VISITNUM...** variables.' |

共 51 个变异; 没有被测试抓住的: ['M20', 'M34']
还原自证: eval/run_eval.py=一致, server/attribute_filter.py=一致, server/config.py=一致, server/grounding.py=一致, server/main.py=一致, server/rag.py=一致, server/structured_answer.py=一致, server/structured_lookup.py=一致, tests/test_heldout_retrieval_gaps.py=一致
