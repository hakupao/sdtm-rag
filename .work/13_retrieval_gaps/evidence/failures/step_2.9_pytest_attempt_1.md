# step 2.9 全量 pytest —— attempt 1 (2026-12-22): 1 条失败, 判为机器高负载下的时序偶发

- **输入**: 分支 `fix/retrieval-gaps-f1-f2` 提交 `77ca738`; 命令 `.venv/bin/python -m pytest -m "not slow" -q -o addopts="" -rs -p no:warnings`。
- **产物**: `../after/pytest_full_77ca738_attempt1_flaky.txt` —— `1 failed, 3917 passed, 3 skipped, 3 deselected in 585.00s`。
  失败用例: `tests/test_byok_key_retention.py::test_a_round_that_fires_right_after_the_request_ended_does_not_blank_it_yet`
  (`AssertionError: 刚结束 0.05 秒就被抹了`)。
- **技术判定**: 这条用例断言「请求刚结束 0.05 秒内 key 还没被抹掉」, 是按墙钟时间卡的。本轮全量用时 585 秒 (同一套测试此前 160 秒), 跑完后 `uptime` 的 15 分钟负载均值是 52 ——
  机器当时很忙 (同一台机器上还有别的进程在跑)。该文件单独重跑 `64 passed`; 全量重跑 (`../after/pytest_full_77ca738.txt`) `3918 passed, 3 skipped`。
  本线没有改 `server/request_context.py`、BYOK 相关代码或这份测试。
- **业务判定**: 不是本次改动引入的失败; 但它说明这条用例在高负载下会偶发变红。没有改它 (不在本线范围, 也不许为了通过改既有测试)。
- **下一步**: 转报协调方: 这条时序用例在负载高时不稳, 是否要给它加余量另议。本机没有装 Playwright, 3 条浏览器用例被跳过 (CI 上会装, 跳过即判失败), 这 3 条在本线没有本机证据。
