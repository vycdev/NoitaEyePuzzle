# Reproduction

Use Node and Python 3.12 with scipy; run from the repository root. Only the pinned public books and definition closure in INPUTS.json are required. Scientific code and protocol were frozen before the pilot; delivery.py and guard_audit.cjs are post-seal delivery/audit helpers. All output locations below are task-owned and ignored.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
R="$PWD/results/lf4_layout_independent_replication_20261030"
PY=/Users/vycdev/eyeloop/venv/bin/python
"$PY" -c 'import hashlib,json,pathlib; p=pathlib.Path("results/lf4_layout_independent_replication_20261030"); root=p.parent.parent; f=json.loads((p/"FREEZE.json").read_text()); assert all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in f["files"].items()); inputs=json.loads((p/"INPUTS.json").read_text()); assert all((root/x["path"]).stat().st_size==x["bytes"] and hashlib.sha256((root/x["path"]).read_bytes()).hexdigest()==x["sha256"] for x in inputs)'
mkdir "$R/generated/reproduce"
LAYOUT_GEN="$R/generated/reproduce" node "$R/worker.cjs" pilot 8 359010000
"$PY" "$R/analysis.py" "$R/generated/reproduce/pilot.jsonl" "$R/generated/reproduce/pilot_results" 8 359010000 pilot
LAYOUT_SCORES="$R/generated/reproduce/pilot_results" "$PY" "$R/delivery.py" "$R/generated/reproduce/delivery"
cmp "$R/generated/pilot.jsonl" "$R/generated/reproduce/pilot.jsonl"
for f in scores.json summary.json report.md; do cmp "$R/generated/pilot_results/$f" "$R/generated/reproduce/pilot_results/$f"; done
cmp "$R/PILOT_ROWS.csv" "$R/generated/reproduce/delivery/PILOT_ROWS.csv"
cmp notes/LF4_LAYOUT_INDEPENDENT_REPLICATION_20261030.md "$R/generated/reproduce/delivery/report.md"
"$PY" "$R/fixtures.py"
node "$R/boundaries.cjs"
node "$R/faults.cjs"
node "$R/isolated_faults.cjs"
node "$R/guard_audit.cjs"
```

The fault and guard audits read the fixture stream under generated/fixture.jsonl; if missing, create it first with `LAYOUT_GEN="$R/generated" node "$R/worker.cjs" fixture 4 359000000`. Fixtures are synthetic; fake rational shifts exercise report machinery and are not physical cipher draws. Never generate main after PILOT_STOP. The bulk manifest lists only the sealed original streams and their scores, not disposable rebuild copies.
