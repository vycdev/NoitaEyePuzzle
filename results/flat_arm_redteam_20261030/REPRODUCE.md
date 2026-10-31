# Step751 reproduction

Run from the repository root, using only the named completed748 closure/public sources and saved661/644 archives. Do not open raw Eye inputs, scratch, or running749/750 notes/results. The exact input pins and ignored-output SHA256/size commitments are in INPUT_PINS.json and GENERATED_MANIFEST.json. Dependencies: supplied Python3.12 venv with NumPy/SciPy, Node24, Apple clang++; one numerical worker/thread.

Set process-local environment (no persistent settings):

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/flat_arm_redteam_20261030/generated/tmp"
```

Compile core751.cpp and law751.cpp with `clang++ -O3 -std=c++17 -shared -fPIC`, writing the corresponding dylibs to this task’s ignored generated/. Use `/Users/vycdev/eyeloop/venv/bin/python -S` for every following Python entry point. The -S flag bypasses observed no-value site startup stalls while PYTHONPATH supplies the unchanged venv packages.

Original execution order:

1. audit751.py — full saved4608-row comparison. Initial own offset/removal mistakes and their full correction are retained in SAVED_INITIAL_COMPARISON.json and REPAIRS.json; the delivered source implements the corrected counter.
2. stage0751.py — saved aggregate/label/two-sided tables, streaming lane1 archive rows read-only.
3. law751.py —192 saved physical controls, law expectations before draws,11264 fresh factory keys,8192-key LOW prevalence estimate,64-key iid check.
4. run751.py certify —1024 acceptedLOW keys, cost sizing,40 prime/full-size certificates.
5. extra_saved751.py; controls751.py; power_controls751.py; prepipeline751.py — savedR63 replay, serialized finalizer/renderer/fault controls, exact-power controls and the full null/adapter/bootstrap rehearsal.
6. stage0751.py is deterministically rebuilt after the report-only bin-count consumer was added, before Stage2.
7. campaign751.py — seal all controls and code; pilot128/32; instrument, allocation and power; freeze and main at ALLOCATION.json; physical/BFS validation on every required packet and2000 paired resamples; final labels from sealed ledger.
8. validate751.py — eight full seed-object regenerations; empty canonical table/resample/finalizer/renderer rebuild; code-seal audit.
9. deliver751.py — detailed note, this lane’s pending rows, compact pins and ignored bulk manifest. Run the staged artifact budget and commit/push only these owned paths.

The controller pins source random namespace751000000 and reads unchanged public source data from sticky_class_dose_20261030/generated/public. Key/source jobs and exact seeds are committed by hash in generated manifests. Existing source_trial trial%9 book quotas and BASELINE geometry are unchanged. No new source, shape, dose, solver or Eye fitting is performed.

Entry points create output directories exclusively where scientific output must not overwrite an earlier run. For a full regeneration use a new task-local ignored workspace and update only owned destination paths and the clock baseline; preserve all original scientific code, seeds, law thresholds and input pins. A saved-row-only validation can use delivered generated rows with validate751.py’s pure consumers in a fresh owned empty directory, without making any fresh cohort.

The final robust launch form is an isolated bootstrap; -I avoids the observed startup-path stall and -B confines bytecode writes. For example:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B -c 'import sys,runpy; sys.path[:0]=["/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages","/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030"]; script=sys.argv[1]; sys.argv=sys.argv[1:]; runpy.run_path(script,run_name="__main__")' results/flat_arm_redteam_20261030/campaign751.py
```

Before campaign751, authenticate751.py verifies committed source/constructor bytes and the two lane1 row hashes; boundary751.py checks inclusive Omega/J boundaries. Both are DONE before the control seal.

Post-main initialization required a persistent own TTY interpreter with process-local `LC_ALL=C LANG=C`, `-X utf8 -i` in addition to the isolated bootstrap. Two no-value checker starts are charged in REPAIRS.json; no scientific code, seed, value or label changed. Validation and delivery then use that one live interpreter. No persistent locale or system setting is changed.
