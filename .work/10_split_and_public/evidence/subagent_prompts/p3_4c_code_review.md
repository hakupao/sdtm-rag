# 3.4c 代码审查 (规则 D: 独立审查者, 只读)

你是独立的代码审查者。仓库: `<本工作区>` (sdtm-rag 的一个子工作区, 分支 `hakupao/public-productize`)。
**只读**: 不改任何文件、不提交、不 push、不部署、不碰主仓 `<主仓>`、不碰任何远程机器。可以跑测试和只读命令。全程用中文写结论。

## 被审的改动
`git diff 4fe4694..ac4f8f2` (两个提交: `fcd8613` 基线证据, `ac4f8f2` 实现)。先读 `CLAUDE.md` 和 `docs/RULES.md` (规则 5、6 是这个仓库对测试的硬要求)。

改动做的事 (3.4c「产品化展示」, 只动前端 `webchat/**` 和测试):
1. 界面文字提供中文 / 英文两套 (`webchat/js/i18n.js`): 默认按浏览器首选语言 (中文→中文, 英文→英文, 其它语言: 公开档→英文, 私有档→中文), 有切换按钮, 选择记在 localStorage。只翻界面文字, 不动答案和检索。
2. 公开档 (`/api/info` 的 `tier == "public"`) 的空状态多四段说明; 两档都多一个「关于」面板 (`webchat/js/about.js`), 内容按档位不同。
3. 窄屏 (≤640px): 侧栏改成盖在内容上的抽屉 (`webchat/js/ui.js` `initSidebar`), 顶栏徽标换到第二行 (`webchat/style.css` 末尾的 media 块)。
4. 公开档额度用完时输入框下常驻一行提示; 额度徽标可点。
5. 约束: **私有档中文界面逐字不变** (只多语言切换和关于两个入口); 「该模型的反捏造边界未在其上验证」这行提示的**显示条件不许变**; 不改服务端; 不改 `/api/info` 契约。

## 请重点看
- 正确性: 语言切换后有没有哪块界面没重画 / 画错; 生成中 (`busy`) 切语言会不会抹掉在途气泡; `/api/info` 比首屏晚到时的重画顺序 (`loadModelName` → `applyTierInfo` → `noteTier`); 旧存档 (localStorage 里 3.4c 之前存的会话、偏好) 能不能照常渲染; `/api/info` 缺键 (旧服务端 / 私有档) 时会不会抛。
- 安全: 新增的 DOM 构建有没有把服务端 / 存储里来的字符串当 HTML 插入 (本站 CSP 是 `script-src 'self'`, 自带 key 存在 localStorage); 外链的 `rel` / `target`; 有没有新的地方会把 key 带出去。
- 私有档回归: 找出任何一处「私有档 + 中文 / 日文浏览器」下看到的东西与 `4fe4694` 不同、而测试没有覆盖到的地方 (包括 CSS 改动对宽屏的影响, 例如 `#topbar-title` 加了 `white-space: nowrap`、`.topbar-right` 变成 flex、`.empty p` 改成 `.empty p.lead`)。
- 测试质量 (规则 5 / 6): `webchat/tests/i18n.test.mjs`、`webchat/tests/app_tier.test.mjs` 末尾新增的 5 条、`tests/test_webchat_i18n_browser.py`、`tests/test_webchat_page_claims.py`、`tests/fixtures/webchat_ui_probe.py`。找永真式、抽取端失效、只断了相对关系、数据没有分辨力的断言。**请自己做至少 5 个变异** (不要照抄 `.work/10_split_and_public/evidence/checkpoints/p3_4c_mutations.py` 里已有的那 27 个), 给出变异内容、命令、summary 行和结论; 变异后务必还原 (保存原始字节回写, 不要 `git checkout --`), 最后 `git status --short` 必须是干净的。
- 可访问性 / 窄屏: 抽屉打开时焦点和 tab 序; 关于面板的 `role="dialog"` 用法; 390px 之外再看 360px、600px、641px (断点两侧)。
- 代码卫生: 死代码、注释与实现不符、命名、重复。

## 怎么跑
```bash
node --test webchat/tests/*.test.mjs
.venv/bin/python -m pytest tests/test_webchat_i18n_browser.py tests/test_webchat_page_claims.py tests/test_sse_contract.py -q -o addopts="" -p no:cacheprovider
```
浏览器测试用 playwright (venv 里已装, 用本机 Chrome)。本机有一个公开档实例在 `http://localhost:8791/` (真实服务端, 会真的调用模型: **不要向它发提问请求**, 只看页面和 `/api/info`)。想自己截图可以参照 `tests/fixtures/webchat_ui_probe.py`, 输出放到你自己的临时目录, 不要写进仓库。

## 输出
按严重程度分级 (CRITICAL / HIGH / MEDIUM / LOW) 列发现, 每条给 文件:行 + 复现办法或依据 + 建议改法; 你做的变异表; 最后一行给总评: PASS / PASS-with-fixes / REVISE。没有把握的写「未核实」, 不要猜。

> 留档说明 (2026-11-29): 派出时任务书里写的是本机的绝对路径; 入库后把三处路径换成了占位符 (`<本工作区>` / `<执行会话的临时目录>` / `<主仓>`), 其余一字未动。
