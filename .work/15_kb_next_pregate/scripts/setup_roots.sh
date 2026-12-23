#!/bin/bash
# 建预跑用的代码目录与数据根, 全部在工作区的 .cache/kbnext/ (gitignored)。不入库、不评测、不联网。
# 布局照生产容器: 每个代码目录 = main 4a2950f 的导出 + vendor/sdtm-pedia/knowledge_base + data/{chroma,meta,study}。
# 用法 (仓根): bash .work/15_kb_next_pregate/scripts/setup_roots.sh <主仓检出> <知识库仓检出>
set -euo pipefail
MAIN=$1; PEDIA=$2
CODE=4a2950f; OLD_KB=kb-2026.11.28; NEW_KB=f545031b92ffb81cd9c99c726d97ad701629c9c5
W=$PWD/.cache/kbnext; PY=$PWD/.venv/bin/python
[ ! -e "$W" ] || { echo "$W 已存在, 不覆盖"; exit 1; }
mkdir -p "$W"/{kb_old,kb_new,out,roots}
git -C "$PEDIA" archive $OLD_KB knowledge_base | tar -x -C "$W/kb_old"
git -C "$PEDIA" archive $NEW_KB knowledge_base | tar -x -C "$W/kb_new"
fp() { "$PY" deploy/kbsync/kbsync.py fingerprint --kb-root "$1/knowledge_base"; }
FO=$(fp "$W/kb_old"); FN=$(fp "$W/kb_new"); echo "指纹 old=$FO new=$FN"
[ "$FO" = "$(sed -n 's/^kb_fingerprint=//p' "$MAIN/data/chroma/ingested_at_commit.txt")" ] || { echo "旧 KB 与现用库的指纹不同"; exit 1; }
[ "$FO" != "$FN" ] || { echo "新旧指纹相同"; exit 1; }
# 数据根: 现用库只在这里被 cp 读一次 (APFS 克隆)
for d in priv ctl pub; do mkdir -p "$W/D_$d"; cp -cR "$MAIN/data/chroma" "$W/D_$d/chroma"; cp -R data/meta "$W/D_$d/meta"; done
"$PY" - "$W/D_pub/chroma" <<'PY'
import chromadb, sys
c = chromadb.PersistentClient(path=sys.argv[1])
for x in c.list_collections():
    if x.name != "sdtm_kb_v1": c.delete_collection(x.name)
print("公开档数据根的集合数", len(c.list_collections()), "条数", c.get_collection("sdtm_kb_v1").count())
PY
TS=$(date -u +%Y%m%dT%H%M%SZ)
for d in priv pub; do "$PY" deploy/kbsync/kbsync.py prepare --data-root "$W/D_$d" --fp "$FN" --ts "$TS"; done
root() {  # $1 名字  $2 KB 目录  $3 数据根  $4 chroma 目录名  $5 meta 目录名  $6 = study 时带 data/study
  local r=$W/roots/$1; mkdir -p "$r"; git archive $CODE | tar -x -C "$r"
  rm -rf "$r/vendor" "$r/data"; mkdir -p "$r/vendor/sdtm-pedia" "$r/data"
  cp -cR "$2/knowledge_base" "$r/vendor/sdtm-pedia/knowledge_base"
  ln -s "$3/$4" "$r/data/chroma"; ln -s "$3/$5" "$r/data/meta"
  [ "${6:-}" != study ] || ln -s "$MAIN/data/study" "$r/data/study"
}
F12=${FN:0:12}
for d in priv pub; do s=; [ $d = priv ] && s=study
  root ${d}_old  "$W/kb_old" "$W/D_$d" chroma chroma_x $s; rm "$W/roots/${d}_old/data/meta"; ln -s "$W/D_$d/meta" "$W/roots/${d}_old/data/meta"
  root ${d}_base "$W/kb_old" "$W/D_$d" chroma_cand_$F12 meta_cand_$F12 $s     # kb-sync 的基线: 旧代码旧 KB 跑在候选副本上 (入库之前)
  root ${d}_new  "$W/kb_new" "$W/D_$d" chroma_cand_$F12 meta_cand_$F12 $s
done
root priv_ctl "$W/kb_old" "$W/D_ctl" chroma meta study
printf '%s\n' "FP_OLD=$FO" "FP_NEW=$FN" > "$W/env.txt"
ls "$W/roots"; du -sh "$W"
