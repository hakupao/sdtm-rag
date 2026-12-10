// 站点级常量: 作者、项目主页、知识库原文链接。只在这一处改 (about.js / render.js 都从这里取)。
// 作者信息 2026-12-10 由主人提供 (经协调方转达); 名字按语言分两格, 现在两格相同。
export const AUTHOR = {
  name: { zh: "Bojiang Zhang", en: "Bojiang Zhang" },
  role: { zh: "Clinical Data Engineer, Oncology", en: "Clinical Data Engineer, Oncology" },
  homepage: "https://bojiang.org",
  github: "https://github.com/hakupao",
};

// 作品主页 (知识库站, 主推入口)。
export const HOME_URL = "https://sdtm.bojiangz.com";

// 来源卡片「原文 ↗」链到 GitHub 上这个 tag 的 knowledge_base/ 文件。
// ⚠ 「KB 更新」升级 submodule 时这里要一起改成新 tag (tests/test_webchat_site_config.py 钉住与 submodule 一致)。
export const KB_REF = "kb-2026.11.28";
export const KB_BLOB = "https://github.com/hakupao/sdtm-pedia/blob";
