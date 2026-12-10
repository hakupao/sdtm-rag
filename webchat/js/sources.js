// 来源卡片的纯逻辑 (不碰 DOM): 一条 SSE sources 项 → 卡片上显示什么、「知识库文件 ↗」链到哪。
import { KB_REF, KB_BLOB } from "./site.js";

// knowledge_base/ 下的顶层目录 / 文件 (vendor/sdtm-pedia/knowledge_base 实际结构)。不在表里的一律不出链接。
const TOP = new Set(["domains", "terminology", "chapters", "model"]);
const ROOT_FILES = new Set(["INDEX.md", "ROUTING.md", "VARIABLE_INDEX.md"]);
const SEG = /^[A-Za-z0-9._-]+$/;

// 只认干净的 KB 相对路径: 无协议、无绝对路径、无 ..、每段只含安全字符、以 .md 结尾、顶层在白名单里。
export function kbPath(source) {
  if (typeof source !== "string" || !source || source.length > 200) return null;
  const parts = source.split("/");
  if (!parts.every((p) => p && !/^\.+$/.test(p) && SEG.test(p))) return null;
  if (!source.endsWith(".md")) return null;
  if (parts.length === 1) return ROOT_FILES.has(parts[0]) ? source : null;
  return TOP.has(parts[0]) ? source : null;
}

// 「知识库文件 ↗」地址; 研究资料 (corpus=study) 与不认识的路径 ⇒ null (不出链接)。
export function sourceUrl(src) {
  if (!src || src.corpus === "study") return null;
  const p = kbPath(src.source);
  if (!p) return null;
  return `${KB_BLOB}/${encodeURIComponent(KB_REF)}/knowledge_base/${p.split("/").map(encodeURIComponent).join("/")}`;
}

// 文件种类代码 (显示文字在 render.js KIND_TEXT); 认不出 ⇒ null。
export function sourceKind(source) {
  const p = kbPath(source);
  if (!p) return null;
  const parts = p.split("/");
  if (parts[0] === "domains" && parts.length === 3) {
    const f = parts[2].replace(/\.md$/, "");
    return ["spec", "assumptions", "examples"].includes(f) ? f : "domain";
  }
  if (parts[0] === "terminology") return "ct";
  if (parts[0] === "chapters") return "chapter";
  if (parts[0] === "model") return "model";
  if (p === "VARIABLE_INDEX.md") return "varIndex";
  return "index";
}

// 域代码: domains/XX/… 的 XX, 否则用 SSE 里的 domain 字段 (只收 2–8 位大写字母)。
export function sourceDomain(src) {
  const p = kbPath(src && src.source);
  if (p && p.startsWith("domains/")) return p.split("/")[1];
  const d = src && src.domain;
  return typeof d === "string" && /^[A-Z]{2,8}$/.test(d) ? d : null;
}

// 卡片标题: 有小节名用小节名, 没有就用文件名。
export function sourceTitle(src) {
  const sec = src && typeof src.section === "string" ? src.section.trim() : "";
  if (sec) return sec;
  const s = src && typeof src.source === "string" ? src.source : "";
  return s.split("/").pop() || s;
}

// 默认直接展示的条数 (其余收进「其余 n 条」)。
export const SOURCES_PREVIEW = 3;
