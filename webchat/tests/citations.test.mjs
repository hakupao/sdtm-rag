import test from "node:test";
import assert from "node:assert/strict";
import { splitCitations } from "../js/citations.js";

test("默认剥除 bold 出处并收敛空白", () => {
  const { md, cites } = splitCitations("AETERM is the term. **[Source: domains/AE.md]** Next.");
  assert.equal(md, "AETERM is the term. Next.");
  assert.deepEqual(cites, [{ kind: "source", ref: "domains/AE.md", raw: "**[Source: domains/AE.md]**" }]);
});

test("非 bold 形式与多处出处", () => {
  const { md, cites } = splitCitations("A [Source: x.md] and B [Source: y.md].");
  assert.equal(md, "A and B.");
  assert.deepEqual(cites.map((c) => c.ref), ["x.md", "y.md"]);
});

test("Web 引用同样处理, kind=web", () => {
  const { md, cites } = splitCitations("Practice. **[Web: https://a.b/c (retrieved 2026-09-01)]**");
  assert.equal(md, "Practice.");
  assert.deepEqual(cites, [{ kind: "web", ref: "https://a.b/c (retrieved 2026-09-01)",
                             raw: "**[Web: https://a.b/c (retrieved 2026-09-01)]**" }]);
});

// 空括号是剥除产生的残渣, 要清; 而 ` , ` 是作者原文里就有的空格, 局部整理不碰它
// (老版本用全局 `/ +([.,;:!?])/` 顺手改掉了 —— 那正是 I1 说的越界重写)。
test("剥除后留下的空括号清掉; 原文既有的标点前空格不动", () => {
  const { md } = splitCitations("Use AESEV (**[Source: a.md]**) here , ok.");
  assert.equal(md, "Use AESEV here , ok.");
});

test("紧跟标点的出处剥除后标点贴回前一个词", () => {
  assert.equal(splitCitations("Term [Source: a.md].").md, "Term.");
});

test("show 模式渲染为 span, ref 做 HTML 转义", () => {
  const { md } = splitCitations("Term. [Source: a<b>.md]", { show: true });
  assert.equal(md, 'Term. <span class="cite cite-source">Source: a&lt;b&gt;.md</span>');
});

test("streaming 剥掉尾部半截, 非 streaming 不动", () => {
  assert.equal(splitCitations("Text **[Source: dom", { streaming: true }).md, "Text");
  assert.equal(splitCitations("Text [S", { streaming: true }).md, "Text");
  assert.equal(splitCitations("Text [", { streaming: true }).md, "Text");
  assert.equal(splitCitations("Text [Sx", { streaming: true }).md, "Text [Sx");
  assert.equal(splitCitations("Text **[Source: dom").md, "Text **[Source: dom");
});

// I1: 没有出处可剥 ⇒ 一个字节都不许改。围栏里的 `read_xpt()` / 跨行括号 / 对齐空格,
// 以及正文行尾两空格的 markdown 硬换行, 全部原样。
test("无出处文本逐字节原样返回 (围栏 / 空括号 / 对齐空格 / 硬换行)", () => {
  const src = [
    "```py",
    "df = read_xpt()",
    "foo(",
    ")",
    "a    = 1",
    "bb   = 2",
    "```",
    "",
    "line one  ",
    "line two",
    "",
    "散文里的 empty () 和  双空格 也不动",
  ].join("\n");
  assert.equal(splitCitations(src).md, src);
  assert.equal(splitCitations("no cite").cites.length, 0);
  assert.equal(splitCitations(null).md, "");
});

// I1: 围栏内的 `[Source: ...]` 是代码, 不是出处 —— 不剥, 也不进 cites。
test("围栏代码块内的出处标记不剥除, 围栏外的照剥", () => {
  const src = '```\nprint("[Source: a.md]")\n```\n\n外面 [Source: b.md] 要剥。';
  const { md, cites } = splitCitations(src);
  assert.equal(md, '```\nprint("[Source: a.md]")\n```\n\n外面 要剥。');
  assert.deepEqual(cites.map((c) => c.ref), ["b.md"]);
});

// I2: `\*{0,2}` 会把成对 bold 的后半截单边吃掉, 剩下 `**Severity rest` 星号失衡。
test("成对 bold 里的出处: 只剥出处本身, 星号不失衡", () => {
  const { md, cites } = splitCitations("**Severity [Source: a.md]** rest");
  assert.equal(md, "**Severity** rest");
  assert.deepEqual(cites, [{ kind: "source", ref: "a.md", raw: "[Source: a.md]" }]);
});

// I2: 普通 markdown 链接的方括号部分长得像出处, 剥掉会留下孤儿 `(http://x/y)`。
test("普通 markdown 链接不当作出处", () => {
  const src = "see [Source: guide](http://x/y) here";
  const { md, cites } = splitCitations(src);
  assert.equal(md, src);
  assert.equal(cites.length, 0);
});

// 闭合围栏必须同字符且不短于开启围栏 (CommonMark)。只比字符不比长度的话, ```` 里嵌的 ```
// 会把外层关掉, 后半截代码就被当成正文, 里面的出处被剥、还进了 cites。
test("更短的同族围栏关不掉外层围栏, 嵌套代码块整体不动", () => {
  const src = "````markdown\n```py\nx = read_xpt()  [Source: a.md]\n```\n````";
  const { md, cites } = splitCitations(src);
  assert.equal(md, src);
  assert.equal(cites.length, 0);
});

// 哨兵用 PUA 码位而非 NUL: 正文里原有的 NUL 不该被顺手吃掉 (连同它左边的空格)。
test("正文里原有的 NUL 在被剥除的行上存活", () => {
  assert.equal(splitCitations("keep\u0000this [Source: a.md] tail").md, "keep\u0000this tail");
});

// 中文答案里句读是全角的: 老的粘合类只列了 ASCII `[.,;:!?]`, `见 [Source: a]。` 会剥成
// `见 。` (句号前多一个空格)。连排出处之间的顿号/逗号更糟 —— 两条都删完它就成了孤儿。
test("剥除后的全角标点贴回前一个词, 连排出处之间的分隔符一并收掉", () => {
  assert.equal(splitCitations("见 [Source: a]、[Source: b]。").md, "见。");
  assert.equal(splitCitations("见 [Source: a]。下一句").md, "见。下一句");
  assert.equal(splitCitations("A [Source: a], [Source: b].").md, "A.");
});

// 三条以上连排也要收干净 (RE_JOIN_SEP 靠 /g 逐对收), 且 cites 一条不少。
test("三条连排出处收成一处, cites 全数保留", () => {
  const { md, cites } = splitCitations("依据 [Source: a]、[Source: b]、[Source: c]；下一句");
  assert.equal(md, "依据；下一句");
  assert.deepEqual(cites.map((c) => c.ref), ["a", "b", "c"]);
});

// ---- 2026-12-10 公开站回归 (.work/12_content_polish): 样本取自线上 Claude Haiku 5.5 的真实答案形态 ----

// 问题 1: 英文答案在表格下写一行 `Sources:`, 出处放在后面几行; 出处剥空后标签孤零零留着。
test("只剩标签的行: 下面紧跟的出处行被剥空时, 标签一并去掉", () => {
  const a = splitCitations("| a |\n\nSources:\n**[Source: domains/AE/spec.md]**\n**[Source: VARIABLE_INDEX.md]**\n\nKey differences");
  assert.equal(a.md, "| a |\n\n\n\n\n\nKey differences");
  assert.deepEqual(a.cites.map((c) => c.ref), ["domains/AE/spec.md", "VARIABLE_INDEX.md"]);
  // 加粗标签 + 空行 + 列表形态: 列表项剥空后也不能留下 `-` (会把上一段变成 setext 标题)。
  assert.equal(splitCitations("p\n\n**Sources:**\n\n- [Source: a.md]\n- [Source: b.md]\n\nNext").md, "p\n\n\n\n\n\nNext"); // 第一项剥成空行, 第二项在列表内整行删
  // 同一行: 标签 + 出处 → 整行去掉。
  assert.equal(splitCitations("Sources: **[Source: a.md]**, **[Source: b.md]**").md, "");
});

test("标签后面跟的不是出处 → 标签原样保留", () => {
  for (const src of ["Sources:\nnot a cite", "Sources:\n\nThe IG says", "References: define.xml"]) {
    assert.equal(splitCitations(src).md, src);
  }
});

test("流中标签是最后一行时先藏起来, 接上正文后回来", () => {
  assert.equal(splitCitations("Table\n\nSources:\n**[Sour", { streaming: true }).md, "Table\n\n\n");
  assert.equal(splitCitations("Table\n\nSources:", { streaming: true }).md, "Table\n\n");
  assert.equal(splitCitations("Sources:\nmore", { streaming: true }).md, "Sources:\nmore");
});

// 线上英文答案的另一种写法: 中点分隔的一排出处, 老版本剥成一行 `· ·`。
test("中点 / 全角分号分隔的连排出处收干净", () => {
  const src = "**[Source: domains/AE/spec.md — AESEV]** · **[Source: VARIABLE_INDEX.md — AE table]** · **[Source: terminology/core/ae.md — C66769]**";
  const { md, cites } = splitCitations(src);
  assert.equal(md, "");
  assert.equal(cites.length, 3);
  assert.equal(splitCitations("见 [Source: a]；[Source: b]。").md, "见。");
});

// 表格单元格边界 `|` 不是出处分隔符: 两个只放出处的单元格不能被并成一个。
test("表格里只放出处的单元格不被合并", () => {
  assert.equal(splitCitations("| x | [Source: a.md] | [Source: b.md] |").md, "| x | | |");
});

// 问题 2: 中文答案把出处「翻译」成 `（来源：[path, 段]；[path, 段]）`, 没有 `Source:` 前缀。
test("本地化出处 （来源：[x.md, …]；…） 整段剥除并进 cites", () => {
  const src = "（来源：[VARIABLE_INDEX.md, AE 段]；[domains/AE/spec.md, AESEV 与 Controlled Terminology 段]；[terminology/core/ae.md, C66769]）";
  const { md, cites } = splitCitations(src);
  assert.equal(md, "");
  assert.deepEqual(cites.map((c) => c.ref),
    ["VARIABLE_INDEX.md, AE 段", "domains/AE/spec.md, AESEV 与 Controlled Terminology 段", "terminology/core/ae.md, C66769"]);
  assert.equal(splitCitations("- 等分类变量说明（同样使用 C66742）。（来源：[VARIABLE_INDEX.md, AE 段]）").md,
    "- 等分类变量说明（同样使用 C66742）。");
  assert.equal(splitCitations("对应 C41338。（来源：**[Source: a.md]**）下一句").md, "对应 C41338。下一句");
  assert.equal(splitCitations("结论。**来源：[a.md]** 后文").md, "结论。 后文"); // 后面的空格是原文的, 局部整理不碰
  assert.equal(splitCitations("見る（出典：[domains/AE/spec.md]）。").md, "見る。");
  assert.equal(splitCitations("Term (Source: [domains/AE/spec.md]).").md, "Term.");
});

test("没有标签的 [x.md] / 不含 .md 的方括号 / 链接 / 围栏内 一律不动", () => {
  for (const src of ["see [spec.md] file", "（来源：[define.xml]）", "来源：[spec.md](http://x/y)",
                     "```\n（来源：[a.md]）\n```"]) {
    assert.equal(splitCitations(src).md, src);
  }
});

test("显示出处 (调试) 模式不剥本地化出处", () => {
  const src = "（来源：[a.md, AE 段]）";
  assert.equal(splitCitations(src, { show: true }).md, src);
});

// ---- Rule D 审阅 (2026-12-10) 指出的问题, 逐条钉住 ----

test("相邻两段加粗之间的出处剥掉后, 两段加粗不粘连", () => {
  assert.equal(splitCitations("**Severity** [Source: a.md] **Grade** text").md, "**Severity** **Grade** text");
  assert.equal(splitCitations("**AESEV** **[Source: a.md]** **AETOXGR**").md, "**AESEV** **AETOXGR**");
  assert.equal(splitCitations("**严重度** [Source: a.md] **分级**").md, "**严重度** **分级**");
});

test("标签只在行首 / 左括号后 / 句读后才算: 词中间、句子中间、普通词一律不动", () => {
  for (const src of ["Resources: [guide.md] for more", "Datasources: [x.md]", "数据来源：[x.md]",
                     "Open the source: [README.md] then run", "詳細は参照：[domains/AE/spec.md]を見る。",
                     "Source: [spec.md][1] says", "正文 **来源：[a.md]** 后文"]) {
    assert.equal(splitCitations(src).md, src);
  }
  assert.equal(splitCitations("Text. Sources: [a.md]").md, "Text.");
  assert.equal(splitCitations("- 来源：[a.md]").md, "");
});

test("列表项 / 引用行剥空后整行删除, 不把列表或引用块断成两段", () => {
  assert.equal(splitCitations("> quote\n> [Source: a.md]\n> more").md, "> quote\n> more");
  assert.equal(splitCitations("- a\n- [Source: x.md]\n- b").md, "- a\n- b");
  assert.equal(splitCitations("1. a\n2. [Source: x.md]\n3. b").md, "1. a\n3. b");
  // 没有记号的纯出处行仍然剥成空行, 段落分隔不变。
  assert.equal(splitCitations("para\n**[Source: a.md]**\nnext").md, "para\n\nnext");
});

test("标题形态 / 不带冒号的标签行, 下面紧跟被剥空的出处时一并清掉", () => {
  assert.equal(splitCitations("## Sources\n\n**[Source: a.md]**").md, "\n\n");
  assert.equal(splitCitations("**Sources**\n**[Source: a.md]**").md, "\n");
  assert.equal(splitCitations("## Sources\n\nThe IG lists").md, "## Sources\n\nThe IG lists");
});

test("流中尾部半截的本地化出处先藏起来", () => {
  for (const src of ["结论（来源：[VARIABLE_IND", "结论（来源：[a.md]；", "结论（来源："]) {
    assert.equal(splitCitations(src, { streaming: true }).md, "结论");
  }
  assert.equal(splitCitations("结论（来源：[VARIABLE_IND").md, "结论（来源：[VARIABLE_IND");
});

// ---- Rule D 复审 (2026-12-10) ----

test("流式尾部: 空格分隔的一长串方括号项不触发指数回溯", () => {
  const items = Array.from({ length: 30 }, (_, i) => `[domains/AE/spec${i}.md, AE 段]`).join(" ");
  for (const src of [`Sources: ${items} and more text`, "（来源：" + "[a] ".repeat(2000) + "x",
                     "Sources:" + " ".repeat(100000) + "x"]) {
    const t0 = Date.now();
    splitCitations(src, { streaming: true });
    assert.ok(Date.now() - t0 < 200, `took ${Date.now() - t0} ms`);
  }
});

test("剥空的列表项: 列表 / 引用块内部整行删, 第一项和 setext 下划线前剥成空行", () => {
  assert.equal(splitCitations("Para\n- [Source: a.md]\n---\nNext").md, "Para\n\n---\nNext");
  assert.equal(splitCitations("Para\n> [Source: a.md]\n---").md, "Para\n\n---");
  assert.equal(splitCitations("Intro\n1. [Source: a.md]\n2. x\n3. y").md, "Intro\n\n2. x\n3. y");
  assert.equal(splitCitations("- a\n- [Source: x.md]\n- b").md, "- a\n- b");
});

test("流中尾部半截剥完只剩列表记号时整行藏起来", () => {
  assert.equal(splitCitations("Para\n- [Sour", { streaming: true }).md, "Para\n");
});
