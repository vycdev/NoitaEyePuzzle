# Step 468 reproduction

Run from the repository root. The source clone path is fixed in `run468.py` and `historical468.py`; the listed producer candidate data must be retained there. These commands reproduce exposed results; they cannot restore a pre-comparison freeze. Only candidate outputs, inputs and the explicitly selected closed summary metadata are read. No solver is rerun.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/Users/vycdev/eyeloop/venv/bin/python
R=results/n9_classifier_full_saved_reconstruction_20261030
$PY -B "$R/authenticate468.py"
$PY -B "$R/rebuild468.py" controls
$PY -B "$R/physical_controls468.py"
$PY -B "$R/integration_controls468.py"
$PY -B "$R/pilot468.py"
$PY -B "$R/run468.py" export 289100001 289100003 289100005 289100007 349200000 349200001 349200002 349200003 349200004 349200005 349200006 349200007 349300000 349300001 349300002 349300003 349300004 349300005 349300006 349300007
$PY -B "$R/run468.py" pool 289100001 289100003 289100005 289100007 349200000 349200001 349200002 349200003 349200004 349200005 349200006 349200007 349300000 349300001 349300002 349300003 349300004 349300005 349300006 349300007
$PY -B "$R/historical468.py"
$PY -B "$R/render468.py"
$PY -B "$R/postseal_binding468.py"
$PY -B "$R/stopping468.py"
$PY -B "$R/report468.py"
```

For an independent empty owned destination, create `results/n9_classifier_full_saved_reconstruction_20261030/generated/empty_rebuild`, copy the existing `POOL_SEAL.json` into that root, set `N9_468_DEST` to its absolute path, then repeat the export, pool, historical, render, binding, stopping and report commands. Compare the 20 files under each of `generated/exports` and `generated/pools` plus `historical_selected.json`, `comparison.json`, `bound_results.json`, `stopping_supplement.json`, `summary.json`, `summary.md`, `final_table.json` and `final_table.md` against the first run. The retained receipt records 48/48 equality. `postseal_binding468.py`, `stopping468.py` and `report468.py` are explicitly post-seal additions; the original frozen comparison remains in `comparison.json` and is not silently replaced.
