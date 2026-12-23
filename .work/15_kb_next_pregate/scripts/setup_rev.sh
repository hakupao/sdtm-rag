#!/bin/bash
# 归因用的第四个库: 新版知识库, 只把 VARIABLE_INDEX.md 还原成旧版; 按同一条入库路径建。用法 (仓根): bash setup_rev.sh <主仓检出>
set -euo pipefail
W=$PWD/.cache/kbnext; [ ! -e "$W/D_rev" ]
cp -cR "$W/kb_new" "$W/kb_rev"; cp "$W/kb_old/knowledge_base/VARIABLE_INDEX.md" "$W/kb_rev/knowledge_base/"
mkdir "$W/D_rev"; cp -cR "$W/D_priv/chroma" "$W/D_rev/chroma"; cp -R "$W/D_priv/meta" "$W/D_rev/meta"
r=$W/roots/priv_rev; mkdir "$r"; git archive 4a2950f | tar -x -C "$r"; rm -rf "$r/vendor" "$r/data"; mkdir -p "$r/vendor/sdtm-pedia" "$r/data"
cp -cR "$W/kb_rev/knowledge_base" "$r/vendor/sdtm-pedia/knowledge_base"
ln -s "$W/D_rev/chroma" "$r/data/chroma"; ln -s "$W/D_rev/meta" "$r/data/meta"; ln -s "$1/data/study" "$r/data/study"
diff -rq "$W/kb_new" "$W/kb_rev" || true; diff -rq "$W/kb_old" "$W/kb_rev" || true
