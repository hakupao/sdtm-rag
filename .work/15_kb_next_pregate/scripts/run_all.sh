#!/bin/bash
# 预跑主流程 (先提交 PREREG 再跑)。用法 (仓根): bash …/run_all.sh <主仓 .env> <阶段…>
# PROFS="priv" / "pub" 只跑一档, 便于两档并行 (各用各的数据根)。
set -euo pipefail
ENVF=$1; shift
S=$PWD/.work/15_kb_next_pregate/scripts; W=$PWD/.cache/kbnext; O=$W/out; PY=$PWD/.venv/bin/python; . "$W/env.txt"; F12=${FP_NEW:0:12}
L() { "$PY" "$S/launch.py" "$ENVF" "$@"; }
has() { [[ " ${PROFS:-priv pub} " == *" $1 "* ]]; }
pubflag() { case $1 in pub_*) echo --public;; esac; }
CD="eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup"
ST="eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup --collection study_st01 --kb-root data/study/st01/cards"
cdisc() { L $1 $(pubflag $1) -- $CD --output "$O/cdisc_$1_$2.json" >"$O/cdisc_$1_$2.log" 2>&1 || echo "cdisc $1 $2 rc=$?"; tail -3 "$O/cdisc_$1_$2.log" | cut -c1-200; }
study() { L $1 -- $ST --output "$O/study_$1_$2.json" >"$O/study_$1_$2.log" 2>&1 || echo "study $1 $2 rc=$?"; echo "study $1 $2 done"; }
held() { for v in v1 v2; do L $1 $(pubflag $1) -- eval.heldout_gaps.check "$O/held_$1_$2_$v.json" --set eval/heldout_gaps/heldout_$v.yml >"$O/held_$1_$2_$v.log" 2>&1; grep SUMMARY "$O/held_$1_$2_$v.log"; done; }
ingest() { L $1 $(pubflag $1) -- scripts.ingest --no-backup >"$O/ingest_$1.log" 2>&1; L $1 $(pubflag $1) -- scripts.build_meta >"$O/build_meta_$1.log" 2>&1; grep -E "TOTAL|total tokens|embedded in|chunks in|truncated|\[done\]" "$O/ingest_$1.log"; }
for phase in "$@"; do echo "== $phase $(date -u +%H:%M:%SZ)"; case $phase in
  old) for d in ${PROFS:-priv pub}; do for n in 1 2; do cdisc ${d}_old r$n; done; held ${d}_old r1; done; if has priv; then study priv_old r1; study priv_old r2; fi;;
  cand) for d in ${PROFS:-priv pub}; do
      f=$(pubflag ${d}_x); mkdir -p "$W/D_$d/chroma_cand_$F12/kbsync_eval"
      L ${d}_base $f -- $CD --output data/chroma/kbsync_eval/baseline.json >"$O/kbsync_base_$d.log" 2>&1 || echo "baseline rc=$?"
      ingest ${d}_new
      L ${d}_new $f -- $CD --output data/chroma/kbsync_eval/candidate.json >"$O/kbsync_cand_$d.log" 2>&1 || echo "candidate rc=$?"
      "$PY" deploy/kbsync/kbsync.py gate --data-root "$W/D_$d" --fp "$FP_NEW" --ts "$(date -u +%Y%m%dT%H%M%SZ)" --max-regressions 1 --info '{"ref":"local-pregate"}' | tee "$O/kbsync_gate_$d.json"
      L ${d}_new $f -- scripts.check_index_freshness | tee "$O/freshness_$d.txt"
    done;;
  ctl) ingest priv_ctl; touch "$W/D_ctl/chroma/.ctl_done"; L priv_ctl -- scripts.check_index_freshness;;
  new) for d in ${PROFS:-priv pub}; do for n in 1 2; do cdisc ${d}_new r$n; done; held ${d}_new r1; done; if has priv; then study priv_new r1; study priv_new r2; fi;;
  study2) for a in old new ctl; do for n in 3 4; do study priv_$a r$n & done; wait; done;;   # J2 有题下降后的补跑, 只作说明
  rev) ingest priv_rev; touch "$W/D_rev/.done"; cdisc priv_rev r1; held priv_rev r1;;
  ctlrun) cdisc priv_ctl r1; held priv_ctl r1;;
  qvec) for q in cdisc heldout study; do L priv_old -- "$S/pair.py" "$W" priv exact $q "$O/pair_priv_exact_$q.json" "$O/qvec_$q.json" & done; wait;;   # 先填满查询向量缓存 (每个题集一份), 之后各趟只读
  pair) for d in ${PROFS:-priv pub}; do f=$(pubflag ${d}_x)
      for n in 1 2 3; do for q in cdisc heldout; do L ${d}_old $f -- "$S/pair.py" "$W" $d ann $q "$O/pair_${d}_ann${n}_$q.json" "$O/qvec_$q.json" & done; wait; done
      if [ $d = pub ]; then for q in cdisc heldout; do L pub_old $f -- "$S/pair.py" "$W" pub exact $q "$O/pair_pub_exact_$q.json" "$O/qvec_$q.json" & done; wait; fi
      if [ $d = priv ]; then L priv_old -- "$S/pair.py" "$W" priv ann study "$O/pair_priv_ann1_study.json" "$O/qvec_study.json"; fi; done;;
  chunks) L priv_new -- "$S/chunk_diff.py" "$W" "$O/chunk_diff.json";;
  *) echo "未知阶段 $phase"; exit 2;; esac; done 2>&1 | grep --line-buffered -v "Warning\|warnings.warn"
