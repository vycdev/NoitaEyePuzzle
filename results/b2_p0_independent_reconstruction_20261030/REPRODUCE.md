# Reproduction, step 457

Run in this repository on the stated macOS/venv, with the same read-only lane3 inputs and all numerical pools fixed to one. The exact source paths, hashes, projected data, and implementation seal are in the receipts. This is a synthetic calibration audit, not an Eye run. The initial pilot preceded the final seal; it must not be represented as a blind pre-exposure freeze.

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P=/Users/vycdev/eyeloop/venv/bin/python
D=results/b2_p0_independent_reconstruction_20261030
$P "$D/control457.py"
$P "$D/pipeline457.py"
$P "$D/rebuild457.py"
$P "$D/export457.py" 448000000 448000001 448000002 448000003 448000004 448000005 448000006 448000007 436100000 436100001
$P "$D/score457.py"
$P "$D/grade457.py"
$P "$D/compare457.py"
```

For empty-storage verification, first move or remove only this task's ignored `generated/empty_rebuild` directory, then run `$P "$D/empty_rebuild457.py"`. It checks the complete score hash against the earlier sealed result. To independently rerun source replay on that rebuild, copy the earlier `scores.seal.json` into `generated/empty_rebuild/`, set `STEP457_STORAGE` to that directory, and run `grade457.py`; compare its resulting replay-grade seal to the original. Re-execution recomputes source inputs and requires their hashes to match the original manifests. `compare457.py` is a post-seal comparison and reads only the specified producer tables and P0.

For deterministic numerical prose, run `$P "$D/prose457.py" "$D/generated"` and again with `$D/generated/empty_rebuild`; compare `numerical_prose.txt`. The replay grades must already exist and match their semantic seals.
