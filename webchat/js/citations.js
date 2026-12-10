// 正文出处 `**[Source: path]**` / `[Web: url]` 的抽取与剥除。
// prompt (server/rag.py) 强制模型写这些标记, 是反捏造设计的一部分, 前端**不改 prompt**,
// 只在渲染层处理; 存档与 ⚑ 上报永远是原文 (spec §1)。
//
// 两条硬约束 (Rule D 审阅 I1/I2), 改这个文件前先读:
// 1. 没剥掉任何标记的行**逐字节原样返回**。空白整理只在真删了东西的行上跑, 而且只碰删除点
//    周围, 全文级重写一律不做 —— 否则代码块里的 `read_xpt()` 会被吃成 `read_xpt`, 对齐的
//    空格会塌, 行尾两空格的 markdown 硬换行会消失。
// 2. 围栏代码块内的行完全不碰 —— 里面的 `[Source: ...]` 是代码, 不是出处。
const RE_FENCE_LINE = /^ {0,3}(`{3,}|~{3,})/;
// 两种形态分开写, 绝不用 `\*{0,2}`: 那会把成对 bold 的后半截单边吃掉
// (`**Severity [Source: a.md]** rest` → `**Severity rest`, 星号失衡)。
// 裸形末尾的 `(?!\()` 用来放过普通链接 `[Source: guide](http://x/y)`。
const RE_FULL = /\*\*\[(Source|Web):\s*([^\]\n]*)\]\*\*|\[(Source|Web):\s*([^\]\n]*)\](?!\()/g;
// 流中尾部半截: `[`, `[S`, `**[Sour`, `[Source: dom` ... 都先藏起来, 下一帧闭合后走 RE_FULL。
// `[Sx` 这类不是出处前缀的不动 —— 前缀枚举比宽松匹配多几个字符, 但不会误吞正文里的 `[`。
const RE_TAIL = /\*{0,2}\[(?:S|So|Sou|Sour|Sourc|Source|W|We|Web)?(?::[^\]]*)?$/;

// 删除点占位符 (下面注释里记作 ␀), 只在一行的处理过程中存活, 返回前一定被清干净。
// 用私用区 (PUA) 码位而不是 NUL: NUL 在正文里虽然罕见但是合法字符, 拿它当哨兵会把作者原有的
// NUL 连同左边的空格一起吃掉; PUA 码位不会出现在真实 markdown 里。
const SENT = "\uE000";
const RE_EMPTY_PARENS = /[(（]\s*\uE000(?:\s*\uE000)*\s*[)）]/g; // `(␀)` / `（␀）`: 括号本身也是残渣
// `**␀**`: 整段加粗的出处删完剩空加粗。`**` 与 ␀ 之间不许有空白 —— 否则 `**A** ␀ **B**` 里
// 前一段的收尾和后一段的开头会被当成一对, 两个加粗词粘成 `**AB**` (Rule D 审阅 HIGH)。
const RE_EMPTY_BOLD = /\*\*\uE000(?:[ \t]*\uE000)*\*\*/g;

// 本地化出处 (2026-12-10 公开站): prompt 要求 `[Source: path]` 原样保留, 但模型偶尔把它
// 「翻译」成 `（来源：[VARIABLE_INDEX.md, AE 段]；[domains/AE/spec.md, …]）`, 方括号里没有
// `Source:` 前缀, RE_FULL 认不出来, 正文里就留下一串与来源卡片重复的出处。
// 只认「标签 + 冒号 + 一串出处」整体: 方括号必须含 `.md` (知识库文件), 或是已被 RE_FULL 换成的 ␀;
// 不带标签的 `[x.md]` 不动 (可能是正文在讲文件名)。整串 (连同标签) 收成一个 ␀, 括号交给 RE_EMPTY_PARENS。
// 标签只在「行首 (可带列表 / 引用记号) / 左括号后 / 句读后」才算 (LABEL_PRE): 词中间的 `Resources:`、
// `数据来源：`, 句子中间的 `Open the source: [x.md]` 都不是出处标签。`参照 / 参考 / 引用元` 这类同时是
// 普通词的不列入, 免得剥掉日文正文 `詳細は参照：[x.md]を見る`。
const LABEL = "(?:sources?|references?|citations?|来源|來源|出处|出處|资料来源|参考资料|参考来源|出典|情報源)";
// 前面可以再隔一个 `**` (整段加粗的出处 `。**来源：[a.md]**`)。
// 后行断言里的空白设上限: 不设的话超长空白行是平方级耗时 (Rule D 复审)。
const LABEL_PRE = "(?<=(?:^[ \\t]{0,8}(?:(?:[-*+]|\\d+[.)]|>)[ \\t]{1,4})?|[(（][ \\t]{0,3}|[.!?。！？;；][ \\t]{0,3})(?:\\*\\*)?)";
const LABEL_HEAD = `${LABEL_PRE}(?:\\*\\*${LABEL}\\s*[:：]\\s*\\*\\*|\\*\\*${LABEL}\\*\\*\\s*[:：]|${LABEL}\\s*[:：])`;
// 末尾 `(?![(\[])` 放过行内链接 `[x.md](url)` 和引用式链接 `[x.md][1]`。
const BARE_REF = "\\[([^\\]\\n]*?\\.md\\b[^\\]\\n]*)\\](?![(\\[])";
const ITEM = `(?:\\*\\*${BARE_REF}\\*\\*|${BARE_REF}|\\uE000)`;
const RE_LABELED = new RegExp(`${LABEL_HEAD}[ \\t]*${ITEM}(?:[ \\t]*(?:[、,，;；·・][ \\t]*)?${ITEM})*`, "gi");
const RE_BARE_REF = new RegExp(BARE_REF, "g");
// 只剩标签的行 (`Sources:` / `**来源：**` / `- References:` / `## Sources` / `**Sources**`), 出处在下面几行。
// 冒号可有可无: 只有下面紧跟被剥空的出处行时才清掉它, 误伤面可控。
const RE_LABEL_LINE = new RegExp(
  `^[ \\t]*(?:#{1,6}[ \\t]+|[-*+][ \\t]+|>[ \\t]*)?(?:\\*\\*)?${LABEL}(?:\\*\\*)?[ \\t]*(?:[:：][ \\t]*)?(?:\\*\\*[ \\t]*)?$`, "i");
// 流中尾部半截的本地化出处 (`（来源：[VARIABLE_IND`, `（来源：[a.md]；`) 先藏起来, 闭合后整段走 RE_LABELED。
const RE_TAIL_LABELED = new RegExp(
  `(?:[(（][ \\t]*)?${LABEL_HEAD}[ \\t]*(?:(?:\\*\\*)?\\[[^\\]\\n]*\\](?:\\*\\*)?[ \\t]*(?:[、,，;；·・][ \\t]*)?)*(?:\\*\\*)?(?:\\[[^\\]\\n]*)?$`, "i");
// 出处删完只剩列表 / 引用记号的行 (`- ␀` 剥成 `-`): 整行删掉, 不留空行 —— 留 `-` 会把上一段变成
// setext 标题, 留空行会把列表 / 引用块断成两段。没有记号的纯出处行仍然剥成空行 (保留原来的段落分隔)。
const RE_MARKER_ONLY = /^[ \t]*(?:[-*+]|\d+[.)]|>)[ \t]*$/;
// 只在列表 / 引用块内部 (上一行也是列表项或引用行) 才整行删; 第一项 (上一行是段落或空行) 仍剥成空行 ——
// 删掉它会让 `Intro\n1. ␀\n2. x` 的 `2.` 并进段落 (非 1 开头的序号不能打断段落)。
// 下一行若能当 setext 下划线 (`---` / `===`), 也剥成空行, 免得上一段被贴成标题 (Rule D 复审)。
const DROP = "\uE001"; // 整行删除的标记, 只在 splitCitations 内部存活
const RE_ITEM_LINE = /^[ \t]*(?:[-*+]|\d+[.)]|>)(?:[ \t]|$)/;
const RE_SETEXT = /^ {0,3}(?:-+|=+)[ \t]*$/;
// 连排出处之间的分隔符也是残渣: `见 ␀、␀。` 里的 `、` 是用来连接两条出处的, 两条都删了以后
// 它就成了孤儿顿号。收成一个哨兵 (吃掉前一个 + 分隔符, 留后一个), 三条以上靠 /g 逐对收干净。
// 2026-12-10 起分隔符也收 `；;，·・`: 模型会写 `**[Source: a]** · **[Source: b]**`, 只收 `、,` 时剥完剩一行 `· ·`。
// 不收 `|` (表格单元格边界) 和 `/` (路径)。
const RE_JOIN_SEP = /\uE000[ \t]*[、,，;；·・][ \t]*(?=\uE000)/g;
// `Text ␀.` → `Text.`; 中文正文里句读是全角的, 只列 ASCII 那半边等于对中文答案不设防
// (`见 ␀。` 会留下 `见 。`)。收尾类的右半闭合符 (`）」』`) 同理。
const RE_GLUE_PUNCT = /[ \t]*\uE000[ \t]*(?=[.,;:!?。，、；：！？）」』])/g;
const RE_EOL = /[ \t]*\uE000[ \t]*$/g;                     // 行尾: 连空格一起去
const RE_MID = /(^|[ \t])\uE000[ \t]+/g;                   // 词 ␀ 词: 留一个空格
const RE_LEFT = /[ \t]*\uE000/g;                           // 右侧无空白的残留: 左空格一并去,
                                                           // 让 `**` 这类闭合记号贴回词尾

function escapeHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// 只在删除点周围收口, 顺序固定: 连排分隔 → 空括号 → 粘标点 → 行尾 → 行中 → 残留。
// 连排分隔必须排在空括号前面: `(␀、␀)` 先收成 `(␀)`, 空括号那条才认得出来。
function tidyLocal(line) {
  return line
    .replace(RE_JOIN_SEP, "")
    .replace(RE_EMPTY_BOLD, SENT)
    .replace(RE_EMPTY_PARENS, SENT)
    .replace(RE_GLUE_PUNCT, "")
    .replace(RE_EOL, "")
    .replace(RE_MID, "$1")
    .replace(RE_LEFT, "");
}

// 半截标记连同它前面的空格一起藏起来 —— 那段空白属于被删内容, 下一帧会随标记一起回来。
function stripTail(line) {
  const m = line.match(RE_TAIL) || line.match(RE_TAIL_LABELED);
  if (!m) return line;
  return line.slice(0, m.index).replace(/[ \t]+$/, "");
}

function replaceCites(line, cites, show) {
  let stripped = false;
  const text = line.replace(RE_FULL, (raw, boldKind, boldRef, bareKind, bareRef) => {
    const kind = boldKind || bareKind;
    const k = kind.toLowerCase();
    const r = (boldRef !== undefined ? boldRef : bareRef).trim();
    cites.push({ kind: k, ref: r, raw });
    if (show) return `<span class="cite cite-${k}">${kind}: ${escapeHtml(r)}</span>`;
    stripped = true;
    return SENT;
  });
  if (show) return { text, stripped: false };
  const text2 = text.replace(RE_LABELED, (raw) => {
    for (const m of raw.matchAll(RE_BARE_REF)) cites.push({ kind: "source", ref: m[1].trim(), raw: m[0] });
    stripped = true;
    return SENT;
  });
  if (!stripped) return { text: line, stripped }; // 没删东西 ⇒ 原样, 一个字节都不动
  const tidy = tidyLocal(text2);
  return { text: RE_MARKER_ONLY.test(tidy) ? DROP : tidy, stripped };
}

export function splitCitations(md, { show = false, streaming = false } = {}) {
  const cites = [];
  const lines = (md || "").split("\n");
  const emptied = new Set(); // 被剥空的行号
  const labels = [];         // 只剩出处标签的行号
  let fence = null; // 开启中的围栏 {char, len}; null = 不在围栏里
  const out = lines.map((line, i) => {
    const f = line.match(RE_FENCE_LINE);
    if (f) {
      const run = f[1];
      // CommonMark: 闭合围栏必须是同一个字符, 且不短于开启围栏。只比字符不比长度的话,
      // ````markdown 里嵌的 ```py 会把外层关掉, 嵌套代码块的后半截就被当成正文剥了出处。
      // 关不掉的围栏行 (异族记号 / 更短) 只是内容, 原样返回。
      if (fence === null) fence = { char: run[0], len: run.length };
      else if (run[0] === fence.char && run.length >= fence.len) fence = null;
      return line;
    }
    if (fence !== null) return line;
    const tail = streaming && i === lines.length - 1;
    const text = tail ? stripTail(line) : line;
    // 流中尾部半截剥完只剩列表记号 (`- [Sour` → `-`): 先藏起来, 否则这一帧上一段会闪成 setext 标题。
    if (tail && text !== line && RE_MARKER_ONLY.test(text)) return "";
    const r = replaceCites(text, cites, show);
    if (r.text === DROP && !(i > 0 && RE_ITEM_LINE.test(lines[i - 1]) && !RE_SETEXT.test(lines[i + 1] || ""))) {
      r.text = "";
    }
    if (r.stripped && (r.text === "" || r.text === DROP)) emptied.add(i);
    else if (!show && RE_LABEL_LINE.test(r.text)) labels.push(i);
    return r.text;
  });
  // 只剩标签的行: 下面 (隔着空行) 紧跟的是被剥空的出处行 → 标签也是残渣 (英文答案里那行空的 `Sources:`)。
  // 流中标签是最后一个非空行时先藏起来 —— 出处还没到; 下一帧若接的是正文, 它会回来。
  // 这是「没剥东西的行原样返回」的唯一例外, 只针对整行就是一个出处标签的行。
  for (const i of labels) {
    let j = i + 1;
    while (j < out.length && out[j].trim() === "" && !emptied.has(j)) j++;
    if (emptied.has(j) || (streaming && j >= out.length)) out[i] = "";
  }
  return { md: out.filter((l) => l !== DROP).join("\n"), cites };
}
