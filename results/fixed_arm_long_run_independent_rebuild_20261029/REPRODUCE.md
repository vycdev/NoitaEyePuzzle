# Reproduction

Requires the authenticated lane-10 packet and historical files, the pinned 271 closure, Python 3.12 and SciPy. Run serially with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1` in the repository. No Eye input or source generation is required. Write only within this owned directory; a rerun replaces its generated outputs and time-bearing receipts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P=/Users/vycdev/eyeloop/venv/bin/python
R=results/fixed_arm_long_run_independent_rebuild_20261029
$P "$R/rebuild.py" pilot
$P "$R/rebuild.py" main
$P "$R/rebuild.py" report
$P "$R/audit.py"
$P "$R/state_detail.py"
mkdir -p "$R/generated/clean/generated"
cp "$R/rebuild.py" "$R/PILOT.json" "$R/generated/clean/"
$P "$R/generated/clean/rebuild.py" main
$P "$R/generated/clean/rebuild.py" report
$P "$R/postseal_controls.py"
```

The new pair and witness files are deterministic; seal timestamps, timings and audit receipts vary. The retained original first-closure and corrected chronology is historical and cannot be recreated by presenting the already-exposed data as blind. The source clone is only read. The post-seal audit imports only the new local implementation; it does not import 285/271 counters or engines.
