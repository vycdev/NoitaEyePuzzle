#!/bin/bash
set -euo pipefail
cd /Users/vycdev/code/NoitaEyePuzzle-lane11
TASK=results/joint_corner_fresh_redteam_20261029
DEST="$TASK/generated/regenerated"
mkdir "$DEST"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$DEST" XDG_CACHE_HOME="$PWD/$DEST"
PY=/Users/vycdev/eyeloop/venv/bin/python
for STAGE in pilot main; do
 if [[ "$STAGE" == pilot ]]; then FREEZE="$TASK/PRE_PILOT_FREEZE.json"; FIELD=pilot_ids; COUNT=96; else FREEZE="$TASK/MAIN_FREEZE.json"; FIELD=main_ids; COUNT=384; fi
 IDS=($($PY -c 'import json,sys;print(*json.load(open(sys.argv[1]))[sys.argv[2]])' "$FREEZE" "$FIELD"))
 node --single-threaded --v8-pool-size=1 "$TASK/source_provider.cjs" "${IDS[@]}" > "$DEST/${STAGE}_base.jsonl"
 "$PY" "$TASK/generate.py" "$STAGE" "$DEST/${STAGE}_base.jsonl" "$DEST/${STAGE}_packets.jsonl"
 node --single-threaded --v8-pool-size=1 "$TASK/detect.cjs" "$DEST/${STAGE}_packets.jsonl" "$DEST/${STAGE}_detect.jsonl"
 "$PY" "$TASK/analyze.py" "$DEST/${STAGE}_packets.jsonl" "$DEST/${STAGE}_detect.jsonl" "$DEST/${STAGE}_analysis.json"
 "$PY" "$TASK/audit.py" "$DEST/${STAGE}_packets.jsonl" "$DEST/${STAGE}_base.jsonl" "$COUNT" "$DEST/${STAGE}_audit.json"
done
node --single-threaded --v8-pool-size=1 "$TASK/detect_independent.cjs" "$DEST/main_packets.jsonl" "$DEST/main_detect.jsonl" 96
"$PY" "$TASK/independent_structure.py" "$DEST/main_packets.jsonl" "$DEST/main_detect.jsonl" "$DEST/main_analysis.json" 96 "$DEST/main_structure_audit.json"
"$PY" "$TASK/independent_copy.py" "$DEST/main_packets.jsonl" > "$DEST/main_copy_audit.json"
