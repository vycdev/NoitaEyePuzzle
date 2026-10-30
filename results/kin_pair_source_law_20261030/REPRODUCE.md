# Step 581 reproduction

Run from repository root, with one computational worker and numerical pools limited to one. Python is `/Users/vycdev/eyeloop/venv/bin/python`; the unqualified `python` command is absent in this shell. Public books and the exact 55-file factory closure are pinned in FACTORY_PINS.json. `setup581.py` copies only those exact files from lane 8 into this task's ignored `generated/factory`; it never writes to another clone. The original run requested `nice -n 10`; the sandbox denied setpriority while allowing Node to execute. Node uses `--single-threaded --v8-pool-size=1` and a one-thread libuv pool.

For a fresh reconstruction, copy this task's compact files into a new empty task directory with the same repository-relative depth. Keep the frozen PROTOCOL, DIAL and seals; do not overwrite historical receipts. Materialize the pinned factory and extract only `(i,j,start,other_start,length)` from the historical detector's 18 canonical entries. The supplied LAYOUT.json already contains that extraction; no Eye ciphertext is needed. The driver imports no historical pair counter and never opens Eye projections.

Original stage commands (set a fresh three-hour calendar deadline only when reproducing after the recorded deadline; this changes neither seeds nor numerical limits):

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/results/kin_pair_source_law_20261030/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/kin_pair_source_law_20261030/generated/cache"
export PYTHONPYCACHEPREFIX="$XDG_CACHE_HOME/pycache"
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/setup581.py
clang++ -O3 -std=c++17 results/kin_pair_source_law_20261030/closures581.cpp -o results/kin_pair_source_law_20261030/generated/closures581
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py precheck
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py calibrate
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py pilot
```

Only when PILOT.json has `main_authorized: true`:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py main
```

Always finish with:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py replay
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/report581.py
/Users/vycdev/eyeloop/venv/bin/python results/kin_pair_source_law_20261030/run581.py manifest
```

Namespaces, exact jobs, selected source dial, raw and score hashes are retained. Main uses fresh seeds and excludes the pilot. Replay regenerates eight selected group packets covering both families and all arms into an initially absent directory, compares complete canonical packets and fresh scores, then rebuilds the entire summary from compact rows. The generator emits all five arms for each selected replay block; only the specified eight packets are used for seed comparison. Bulk plaintexts, keys, ciphertexts, factory copies, intermediate scores and caches stay ignored, with sizes and SHA-256 values in GENERATED_MANIFEST.json and FACTORY_PINS.json.

Graph scoring is a task-owned copy of step 569's frozen six-floor implementation. Return counters, signed-rank enumeration, coverage and corner aggregation are independently implemented in this task. FIXES.json preserves harness corrections, including the aborted first pilot; it does not change a source dial, threshold, test direction or verdict rule.
