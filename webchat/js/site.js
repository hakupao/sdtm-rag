// 站点级常量: 作者、项目主页、知识库原文链接。只在这一处改 (about.js / render.js 都从这里取)。
// 作者信息 2026-12-10 由主人提供 (经协调方转达); 名字 / 头衔按语言分格, 现在三格相同 (主人给的是英文写法)。
export const AUTHOR = {
  name: { zh: "Bojiang Zhang", en: "Bojiang Zhang", ja: "Bojiang Zhang" },
  role: { zh: "Clinical Data Engineer, Oncology", en: "Clinical Data Engineer, Oncology", ja: "Clinical Data Engineer, Oncology" },
  homepage: "https://bojiang.org",
  github: "https://github.com/hakupao",
};

// 知识库站 (sdtm-pedia, 主推入口)。问答站 = https://sdtm.bojiang.org (本站)。
export const HOME_URL = "https://sdtm.bojiangz.com";

// 来源卡片「原文 ↗」链到 GitHub 上这个 tag 的 knowledge_base/ 文件。
// ⚠ 「KB 更新」升级 submodule 时这里要一起改成新 tag (tests/test_webchat_site_config.py 钉住与 submodule 一致)。
export const KB_REF = "kb-2026.11.28";
export const KB_BLOB = "https://github.com/hakupao/sdtm-pedia/blob";
