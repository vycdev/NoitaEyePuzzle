# Frozen rerun reproduction

Inputs are the three authenticated `results/r63_held_out_card_20261030/generated/main/` files and nine public files under the same 644 `generated/public/` in `/Users/vycdev/code/NoitaEyePuzzle`. Their manifest hashes are in `REAUTHENTICATION.json`; the step-644 closure matches commit `5e91fa8c`. The named historical comparison receipt is lane 7's committed `results/r63_flatness_decomposition_20261030/SUMMARY.json`. No Eye input is used. `FREEZE.json` records the scientific rules, budget and source hashes. Keep the preliminary rerun and its failure/repair history. The final frozen instrument adds the actual median-of-components addition mutant and rational-oracle comparison before pilot.

To preserve this run, create a fresh empty owned copy under ignored generated storage. From the repository root, execute sequentially, with Python 3.12, NumPy and Node available:

```sh
D=results/r63_flatness_decomposition_redteam_20261030/rerun694b
W="$D/generated/reproduction-work"
mkdir -p "$W/generated"
cp "$D"/*.py "$D/AUTHENTICATION.json" "$W/"
export STEP694_START="$(date -u +%s)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python "$W/instrument694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/consumer_controls694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/pilot694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/census694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/historical_compare694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/finalize694.py"
/Users/vycdev/eyeloop/venv/bin/python "$W/rebuild_details694.py"
cmp "$W/DETAILS.md" "$W/generated/census_report/details.md"
```

The pilot and census enforce the three-hour budget, including a 20-minute reserve, relative to `STEP694_START`. The controls use deterministic repeated mathematical patterns, not cipher plants. The 2,000-draw resampling stream is PCG64 with seed 6941030; historical intervals use another stream. `GENERATED_MANIFEST.json` lists all bulk files, sizes and hashes from this rerun. The previously exposed data and prior incomplete-order run remain part of the interpretation.
