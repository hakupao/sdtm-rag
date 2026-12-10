"""webchat/js/site.js 与知识库对得上: 来源卡片「原文 ↗」用的 tag = submodule 当前 tag; 白名单里的目录 / 文件在 KB 里都存在。"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = (ROOT / "webchat" / "js" / "site.js").read_text(encoding="utf-8")
SOURCES = (ROOT / "webchat" / "js" / "sources.js").read_text(encoding="utf-8")
KB = ROOT / "vendor" / "sdtm-pedia" / "knowledge_base"


def test_allowlisted_kb_entries_exist():
    if not KB.is_dir():
        pytest.skip("submodule 没拉 (git submodule update --init --depth 1)")
    top = re.search(r'const TOP = new Set\(\[([^\]]+)\]\)', SOURCES)
    files = re.search(r'const ROOT_FILES = new Set\(\[([^\]]+)\]\)', SOURCES)
    assert top and files, "sources.js 的白名单形状变了"
    dirs = re.findall(r'"([^"]+)"', top.group(1))
    names = re.findall(r'"([^"]+)"', files.group(1))
    assert len(dirs) >= 4 and len(names) >= 3
    for d in dirs:
        assert (KB / d).is_dir(), d
    for n in names:
        assert (KB / n).is_file(), n


def test_kb_ref_matches_submodule_tag():
    m = re.search(r'^export const KB_REF = "([^"]+)";', SITE, re.M)
    assert m, "site.js 里找不到 KB_REF"
    try:
        tags = subprocess.run(["git", "-C", str(KB.parent), "tag", "--points-at", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        tags = []
    kb_tags = [t for t in tags if t.startswith("kb-")]
    if not kb_tags:
        pytest.skip("submodule 里没有 kb-* tag (浅克隆不带 tag; 「KB 更新」流程会 fetch tag)")
    assert m.group(1) in kb_tags, f"KB_REF={m.group(1)} 但 submodule 在 {kb_tags}: 「KB 更新」时要一起改 webchat/js/site.js"
