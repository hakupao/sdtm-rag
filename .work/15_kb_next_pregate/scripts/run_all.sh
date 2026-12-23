#!/bin/bash
# 预跑主流程 (先提交 PREREG 再跑)。用法 (仓根): bash …/run_all.sh <主仓 .env> <阶段…>
set -euo pipefail
ENVF=$1; shift
S=$PWD/.work/15_kb_next_pregate/scripts; W=$PWD/.cache/kbnext; O=$W/out; PY=$PWD/.venv/bin/python; . "$W/env.txt"; F12=${FP_NEW:0:12}
L() { "$PY" "$S/launch.py" "$ENVF" "$@"; }
pubflag() { case $1 in pub_*) echo --public;; esac; }
CD="eval.run_eval eval/test_set_v3.yml --retrieval-only --hybrid --structured-lookup"
ST="eval.run_eval data/study/st01/eval/test_set_study_v2.yml --retrieval-only --hybrid --study-lookup --collection study_st01 --kb-root data/study/st01/cards"
cdisc() { L $1 $(pubflag $1) -- $CD --output "$O/cdisc_$1_$2.json" >"$O/cdisc_$1_$2.log" 2>&1 || echo "cdisc $1 $2 rc=$?"; tail -3 "$O/cdisc_$1_$2.log" | cut -c1-200; }
study() { L $1 -- $ST --output "$O/study_$1_$2.json" >"$O/study_$1_$2.log" 2>&1 || echo "study $1 $2 rc=$?"; echo "study $1 $2 done"; }
held() { for v in v1 v2; do L $1 $(pubflag $1) -- eval.heldout_gaps.check "$O/held_$1_$2_$v.json" --set eval/heldout_gaps/heldout_$v.yml >"$O/held_$1_$2_$v.log" 2>&1; grep SUMMARY "$O/held_$1_$2_$v.log"; done; }
ingest() { L $1 $(pubflag $1) -- scripts.ingest --no-backup >"$O/ingest_$1.log" 2>&1; L $1 $(pubflag $1) -- scripts.build_meta >"$O/build_meta_$1.log" 2>&1; grep -E "TOTAL|total tokens|embedded in|chunks in|truncated|\[done\]" "$O/ingest_$1.log"; }
for phase in "$@"; do echo "== $phase $(date -u +%H:%M:%SZ)"; case $phase in
  old) for d in priv pub; do for n in 1 2; do cdisc ${d}_old r$n; done; held ${d}_old r1; done; study priv_old r1; study priv_old r2;;
  cand) for d in priv pub; do
      f=$(pubflag ${d}_x); mkdir -p "$W/D_$d/chroma_cand_$F12/kbsync_eval"
      L ${d}_base $f -- $CD --output data/chroma/kbsync_eval/baseline.json >"$O/kbsync_base_$d.log" 2>&1 || echo "baseline rc=$?"
      ingest ${d}_new
      L ${d}_new $f -- $CD --output data/chroma/kbsync_eval/candidate.json >"$O/kbsync_cand_$d.log" 2>&1 || echo "candidate rc=$?"
      "$PY" deploy/kbsync/kbsync.py gate --data-root "$W/D_$d" --fp "$FP_NEW" --ts "$(date -u +%Y%m%dT%H%M%SZ)" --max-regressions 1 --info '{"ref":"local-pregate"}' | tee "$O/kbsync_gate_$d.json"
      L ${d}_new $f -- scripts.check_index_freshness | tee "$O/freshness_$d.txt"
    done;;
  ctl) ingest priv_ctl; touch "$W/D_ctl/chroma/.ctl_done"; L priv_ctl -- scripts.check_index_freshness;;
  new) for d in priv pub; do for n in 1 2; do cdisc ${d}_new r$n; done; held ${d}_new r1; done; study priv_new r1; study priv_new r2;;
  ctlrun) cdisc priv_ctl r1; held priv_ctl r1;;
  pair) for d in priv pub; do f=$(pubflag ${d}_x); for q in cdisc heldout; do
        for n in 1 2 3; do L ${d}_old $f -- "$S/pair.py" "$W" $d ann $q "$O/pair_${d}_ann${n}_$q.json" "$O/qvec.json"; done
        L ${d}_old $f -- "$S/pair.py" "$W" $d exact $q "$O/pair_${d}_exact_$q.json" "$O/qvec.json"; done; done
      for m in ann exact; do L priv_old -- "$S/pair.py" "$W" priv $m study "$O/pair_priv_${m}_study.json" "$O/qvec_study.json"; done;;
  chunks) L priv_new -- "$S/chunk_diff.py" "$W" "$O/chunk_diff.json";;
  *) echo "未知阶段 $phase"; exit 2;; esac; done 2>&1 | grep -v "Warning\|warnings.warn"
