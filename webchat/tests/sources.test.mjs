// 来源卡片的纯逻辑 (js/sources.js): 「原文 ↗」只对干净的 KB 公开路径出链接, 研究资料永远不出。
import test from "node:test";
import assert from "node:assert/strict";
import { kbPath, sourceUrl, sourceKind, sourceDomain, sourceTitle, SOURCES_PREVIEW } from "../js/sources.js";
import { KB_REF, KB_BLOB, HOME_URL, AUTHOR } from "../js/site.js";

const BASE = `${KB_BLOB}/${KB_REF}/knowledge_base/`;

test("干净的 KB 路径 ⇒ 链到固定 tag 的 GitHub 文件", () => {
  assert.equal(sourceUrl({ source: "domains/AE/spec.md" }), BASE + "domains/AE/spec.md");
  assert.equal(sourceUrl({ source: "terminology/core/general_part4.md", corpus: "cdisc" }), BASE + "terminology/core/general_part4.md");
  assert.equal(sourceUrl({ source: "VARIABLE_INDEX.md" }), BASE + "VARIABLE_INDEX.md");
  assert.equal(sourceUrl({ source: "chapters/ch04_general_assumptions.md" }), BASE + "chapters/ch04_general_assumptions.md");
  assert.ok(/^kb-\d{4}\.\d\d\.\d\d$/.test(KB_REF), KB_REF);
});

test("研究资料 / 不认识或不干净的路径 ⇒ 不出链接", () => {
  assert.equal(sourceUrl({ source: "domains/AE/spec.md", corpus: "study" }), null, "corpus=study 一律不链");
  for (const bad of ["", null, undefined, 42, "/abs/domains/AE/spec.md", "../domains/AE/spec.md", "domains/../x.md",
    "https://evil.example/x.md", "javascript:alert(1)", "domains/AE/spec.txt", "study/st01/x.md", "st01__VS.md",
    "domains/AE /spec.md", "domains//AE/spec.md", "domains/AE/spec.md?x=1", "domains/AE/spec.md#a", "README.md",
    "domains/AE/" + "a".repeat(250) + ".md"]) {
    assert.equal(kbPath(bad), null, String(bad));
    assert.equal(sourceUrl({ source: bad }), null, String(bad));
  }
});

test("种类 / 域 / 标题", () => {
  assert.equal(sourceKind("domains/AE/spec.md"), "spec");
  assert.equal(sourceKind("domains/AE/assumptions.md"), "assumptions");
  assert.equal(sourceKind("domains/AE/examples.md"), "examples");
  assert.equal(sourceKind("domains/DI/other.md"), "domain");
  assert.equal(sourceKind("terminology/core/ae.md"), "ct");
  assert.equal(sourceKind("model/02_observation_classes.md"), "model");
  assert.equal(sourceKind("chapters/ch01_introduction.md"), "chapter");
  assert.equal(sourceKind("VARIABLE_INDEX.md"), "varIndex");
  assert.equal(sourceKind("INDEX.md"), "index");
  assert.equal(sourceKind("st01__VS.md"), null);
  assert.equal(sourceDomain({ source: "domains/AE/spec.md", domain: "XX" }), "AE");
  assert.equal(sourceDomain({ source: "terminology/core/ae.md", domain: "AE" }), "AE");
  assert.equal(sourceDomain({ source: "terminology/core/ae.md", domain: "<b>" }), null);
  assert.equal(sourceTitle({ source: "domains/AE/spec.md", section: " AESEV " }), "AESEV");
  assert.equal(sourceTitle({ source: "domains/AE/spec.md", section: null }), "spec.md");
  assert.equal(sourceTitle({}), "");
  assert.equal(SOURCES_PREVIEW, 3);
});

test("site.js 的外链: 全是 https, 且只指向预期的几个站", () => {
  const urls = [HOME_URL, AUTHOR.homepage, AUTHOR.github, KB_BLOB];
  assert.deepEqual(urls, ["https://sdtm.bojiangz.com", "https://bojiang.org", "https://github.com/hakupao",
    "https://github.com/hakupao/sdtm-pedia/blob"]);
  for (const lang of ["zh", "en"]) {
    assert.ok(AUTHOR.name[lang] && !/TODO/.test(AUTHOR.name[lang]), lang);
    assert.ok(!/[\u3040-\u30ff\u4e00-\u9fff]/.test(AUTHOR.name.en + AUTHOR.role.en), "英文界面里不能有中日文");
  }
});

test("全是点的路径段不出链接", () => {
  for (const bad of ["domains/.../spec.md", "domains/AE/....md".replace("....md", "..."), "..."]) {
    assert.equal(kbPath(bad), null, bad);
  }
});
