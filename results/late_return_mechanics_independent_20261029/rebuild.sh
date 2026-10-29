#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
R=results/late_return_mechanics_independent_20261029
D=$R/generated/rebuild
mkdir -p "$D/generated/sealed" "$D/generated/evaluation"
cp "$R"/finite.cpp "$R"/pipeline.py "$R"/evaluate.py "$R"/reconcile.py "$R"/extra_audit.py "$D"/
cp "$R"/generated/main_v2_packets.jsonl "$R"/generated/main_v2_scores.jsonl "$D/generated/"
clang++ -O3 -std=c++17 "$D/finite.cpp" -o "$D/generated/finite"
/Users/vycdev/eyeloop/venv/bin/python - "$D" <<'PY'
import json,pathlib,subprocess,sys
p=pathlib.Path(sys.argv[1])/'generated';a=[json.loads(subprocess.check_output([str(p/'finite'),str(n)],text=True)) for n in (4,5,6)];(p/'finite.json').write_text(json.dumps(a,sort_keys=True,separators=(',',':'))+'\n')
PY
/Users/vycdev/eyeloop/venv/bin/python "$D/pipeline.py" predict --out "$D/generated/sealed"
/Users/vycdev/eyeloop/venv/bin/python "$D/evaluate.py" "$D/generated/sealed" "$D/generated/evaluation"
/Users/vycdev/eyeloop/venv/bin/python "$D/reconcile.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/extra_audit.py"
for f in finite.json sealed/predictions.json sealed/summary.json evaluation/physical.json evaluation/validation.json reconciliation.json extra_audit.json; do
 cmp "$R/generated/$f" "$D/generated/$f"
done
printf '%s\n' 'PASS: finite, prediction, summary, physical traversal, validation and reconciliation bytes identical.'
