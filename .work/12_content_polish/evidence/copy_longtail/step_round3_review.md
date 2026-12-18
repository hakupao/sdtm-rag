# 第三轮独立审查 (pr-review-toolkit:code-reviewer, 2026-12-18)

审查对象: 第三轮未提交改动 (`git diff HEAD`, 基于 `8e461f8`)。以下为审查方原文 (仅把本机路径换成 `<repo>`)。

---

VERDICT: PASS 有条件

这批改动的控制流、额度结算、流内 error 事件和 golden 都没问题，测试全过。条件只有一条：`site_busy` 在三张语言表里各重复了一次，新加的三条文案永远不会生效，属于死代码，需要删掉其中一份（下表第 3 行）。另有一处测试覆盖缺口和一条改动前就存在的英文漏出路径。

| # | 核查项 | 结论 | 位置 | 理由 |
|---|---|---|---|---|
| 1 | HTTPException 换成 ServiceRefusal 后控制流是否变化 | PASS | `server/router.py:508,563,735,852,1431` | 5 处 raise 都写在 `except Exception as e:` 分支里，同层 try 不会再接住它们。外层没有任何 try 包着 `maybe_attach_dossier` 的调用（:573 / :862）。整个 server 里没有 `except HTTPException` 或 `isinstance(..., HTTPException)` 这类按类型分流的地方。ServiceRefusal 本身就是 HTTPException 的子类，凡是原来接得住 HTTPException 的 except 现在照样接得住，不存在「原来被 except Exception 吃掉、现在穿透」的情况。`quota.finalize`（quota.py:691）和 `request_scope` / `finalizing` 不看异常类型，计数和退款不变。续写轮（:648/:658）和重答轮（:1169/:1171）的 try 里不包含这些 raise，不受影响。outbound.py、compare.py、federation.py、rag.py 里的 `except ServiceRefusal: raise` 只包上游调用，这次新加的 raise 都在 router 顶层，不经过它们。 |
| 2 | 流内 `stream_failed` 对前端的影响 | PASS | `webchat/app.js:186-192, 255-261`；`webchat/js/stream.js:78-83` | 现在 `onError` 的第二个参数从 `undefined` 变成 `{code:"stream_failed",...}`。app.js 只拿 detail 做两件事：判断是不是 `free_quota_exhausted`，以及调 `isQuotaRefusal`。`stream_failed` 不在 `QUOTA_CODES` 里，所以重试按钮照常出现。`settle(true)` / `renderFinal` / `persist` 的顺序没动，已生成的内容照样保留。无 code 的老形态现在走 `t("err.genFailed")`，三语都有。 |
| 3 | 三语文案和 `site_busy` | 问题（中） | `webchat/js/notices.js` zh :39 与 :43，en :62 与 :66，ja :85 与 :89 | HEAD 的三张表里本来就有 `site_busy`。新加的这条排在旧的前面，JS 对象字面量里键重复时后写的那个生效，所以界面上显示的仍是旧文案。实测：用 node 调 `refusalText({code:"site_busy",retry_after_s:15}, lang)`，三种语言都返回旧句（例如英文仍是 "The site is busy..."）。变异实验：删掉新加的三行，pytest 和 node 测试全过，说明这三行是死代码，测试也拦不住重复键。修法：每种语言只保留一条，想用新措辞就删旧条，否则删新条。其余文案没问题：中文、日文用全角标点，英文用半角；占位符 `d.retry` 正确；只说「请稍后重试」「请重试」，没有承诺已自动重试。 |
| 4 | golden 手改 | PASS | `tests/fixtures/p2_seam_characterization.json:596-603, 676`；`tests/test_p2_seam_characterization.py:345-358` | 这个测试把实际跑出来的 calls、status、body 和 golden 逐项比对，其中流式 body 是逐字节比。测试通过，说明这两处手改与真实输出一致，`sse` 里的键顺序（先 code 后 message）也一致。fixture 里已经没有其他残留的英文 502 原句。 |
| 5 | 其他仍会把服务端原句显示到 webchat 的路径 | 低（改动前就有，不是这次引入） | `server/auth.py:289` | AuthGate 对 `/api/*` 返回 `{"detail":"authentication required"}`（401，detail 是字符串），会走 `httpErrorView` 的字符串分支，显示成「服务错误 401：authentication required」。只在私有档开启登录、会话过期时出现，公开档不开登录。`webchat` 只用 fetch 调三个接口，其余都核实过：`/api/flag` 只返回 bool，不显示服务端文字；限流返回的是纯文本 429，前端解析 JSON 失败后显示「服务错误 429」，已经跟界面语言走；router 里其他字符串 detail 的 HTTPException（compare / DM 上传 / flag）webchat 都调不到；流内 error 事件只有两种来源（:1264 / :1268），都带 code。 |
| 6a | 测试能否拦住回归：`stream_failed` / `llm_unavailable` / stream.js | PASS | — | 变异实验：删掉中文表里的 `stream_failed`，`test_frontend_reason_codes` 报错；把 stream.js 改回显示 `d.message`，`stream.test.mjs` 报错。`llm_unavailable` 和流内 `stream_failed` 的 body 由 golden 以及 byok 两个测试钉住。 |
| 6b | 测试能否拦住回归：`retrieval_unavailable` | 问题（低） | `server/router.py:563, 852, 1431`；`tests/test_ask_stream.py:519` | 变异实验：把 ask、ask_stream、ask_compare 这三处改回 `HTTPException(502, detail="...")`，指定的 7 个测试文件 151 个用例全过。原因是 `test_ask_stream.py:519` 只断言 502 状态码；`test_frontend_reason_codes` 扫源码，只要还有一处出现这个 code 就满足。真正被钉住的只有研读包补取那一处（`test_router_dossier_wiring.py:322`）。建议在 `test_ask_stream.py:519` 加一句断言：`r.json()["detail"]["code"] == "retrieval_unavailable"`。 |

补充（不影响结论）：
- ja 的新文案用「再度お試しください」，表里已有条目多用「もう一度お試しください」。用词不统一，属于小问题。
- 扫码测试 `_server_refusal_codes` 覆盖了 quota、instance、providers、auth 的 `_refuse` / `_json_refusal`，实际扫出 18 个 code，和 REFUSAL 表能对上。

跑过的命令：
```bash
cd <repo>
git diff HEAD
node --test webchat/tests/*.test.mjs                       # 166 pass
.venv/bin/python -m pytest -q -o addopts="" -p no:cacheprovider tests/test_frontend_reason_codes.py tests/test_p2_seam_characterization.py tests/test_router_dossier_wiring.py tests/test_byok_key_retention.py tests/test_p2_l1_byok_wire.py tests/test_ask_stream.py tests/test_router_dossier_gate.py   # 151 passed
node -e 'import("./webchat/js/notices.js").then(m=>{for(const l of ["zh","en","ja"])console.log(l,m.refusalText({code:"site_busy",retry_after_s:15},l))})'   # 三语均为旧文案
# 变异实验 (在 /tmp/mutrev 副本里做, 已确认 import 的是副本里的 server/router.py):
#  M0 三处检索 502 改回 HTTPException → 上面 7 个文件 151 passed (没拦住)
#  M1 删掉中文 stream_failed → test_frontend_reason_codes 1 failed (拦住)
#  M2 删掉新加的三条 site_busy → pytest 2 passed, node 166 pass (没拦住, 证明是死代码)
#  M3 stream.js 改回 d.message → node 1 fail (拦住)
```

仓库内没有改动任何文件；变异只在 `/tmp/mutrev` 副本里做。

---

## 撰写方处理

| # | 处理 |
|---|---|
| 3 `site_busy` 重复键 | 删掉本轮新加的三条 (zh/en/ja), 保留原有文案 (原文案已在线上、已经过第二轮审查)。`test_every_server_refusal_code_has_text_in_all_three_languages` 加「每种语言键不重复」断言; 变异: 在中文表复制一行 `site_busy` → 报 `zh 重复: ['site_busy']`, 还原后通过。 |
| 6b 检索 502 只钉了一处 | `tests/test_p2_seam_hooks.py` 加 `test_retrieval_failure_is_a_coded_502` (ask / ask_stream / ask_compare 三条路径, embedding 抛普通异常 ⇒ 502 + `retrieval_unavailable`)。变异: 把五处 `ServiceRefusal(502, "retrieval_unavailable", …)` 改回 `HTTPException(502, detail=…)` → 3 failed; 还原后 3 passed。 |
| 5 登录过期 401 英文原句 | 改动前就有, 只在私有档开登录且会话过期时出现; 不在本轮「502 与流内 error」范围, 记入汇报, 不改。 |
| 补充: 日文「再度」 | 新加的 ja `site_busy` 已删; `retrieval_unavailable` / `llm_unavailable` 两条改成「しばらくしてからもう一度お試しください。」, 与表内既有条目统一 (`notices.test.mjs` 的断言同步改)。 |

复跑:
```bash
.venv/bin/python -m pytest -q -o addopts="" tests/test_p2_seam_hooks.py tests/test_frontend_reason_codes.py   # 25 passed
node --test webchat/tests/*.test.mjs   # 166 pass
```
