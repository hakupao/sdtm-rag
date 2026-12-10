# Retro: 问答站换皮 (11_showcase_redesign 第一期回合 2, 2026-12-10)

范围: 只改 `webchat/` 静态文件 + 测试; 没动 `server/`。方案见 `.work/11_showcase_redesign/proposal.md` §2.3 / §4–5 (主仓工作目录, 不进 git)。

## 做了什么
- 方案 A 配色 (中途由 C 改为 A, 主人 2026-12-10 裁定); 回答卡片; 去掉衬线字体。
- 来源卡片: `js/sources.js` 纯函数 (白名单路径 → GitHub `sdtm-pedia` 固定 tag; corpus=study 不出链接), `render.js` 画卡片; 公开档默认展开前 3 条, 私有档默认折叠。
- 公开档首屏: 「公开演示」+ 一句话价值; 额度 / key 说明收成一行折叠; 项目主页 / GitHub / 作者 (侧栏底部、首屏底部、关于)。作者与链接只在 `js/site.js`。
- 公开档输入框下不再常驻「未验证」(下拉选项和回答徽标仍标出; 用自己的 key 时那一句照旧)。
- favicon: `<link rel=icon href=/static/favicon.svg>`。

## 保留下来的做法
- 私有档中文界面基线 (`tests/fixtures/webchat_private_baseline.json`) 当硬约束: 新文字一律「默认 hidden、公开档才显示」, 基线逐字比对通过, 没有重录基线、没有扩 `_ADDED_*`。
- 先装 playwright 再说「测试全过」: 未装时浏览器闸是 skip, 等于没测换皮。
- 截图脚本走 `tests/fixtures/webchat_ui_probe.Live` + 截走 `/api/*`, 不占公开站额度; 截图里的回答是固定假帧。

## 必须补上的缺口
- 浏览器 dump 把「折叠 `<details>` 里的属性」也算可见: 加 `aria-label` 会改私有档基线。读屏文字改用视觉隐藏的 span。
- `#topbar` 加 `backdrop-filter` 会新建层叠上下文, 设置面板被后面的消息区盖住 (6 条浏览器测试超时)。改为 `position: relative; z-index: 10`。
- `KB_REF` 与 submodule 的一致性只在本机有 tag 时能查 (CI 浅克隆 skip); 已在 CLAUDE.md「KB 更新」写明要同步改。

## 关键决策
- 回主页链接没放顶栏 (顶栏宽度已有多轮布局测试), 放在侧栏底部 + 首屏底部 + 关于; 手机端首屏可见。
- 只做中英 (问答站不补日语)。一句话价值用 proposal §1 第一个候选。
