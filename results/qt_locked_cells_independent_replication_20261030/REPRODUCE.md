# Reproduction

Use a disposable checkout of this commit and an empty ignored `generated/` under
this result directory. The 65 historical source dependencies and their hashes
are recorded in `results/queued_reader_tape_grid_20261030/INPUTS.json`.
The archive audit additionally needs the archived step582 main packets and scores
at `/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/generated/main/`.
No Eye inputs or protected-block nulls are needed. Use one numerical worker,
`node --single-threaded --v8-pool-size=1`, and set all BLAS thread limits to 1.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export EDIT_NAMESPACE=597000000 NOITA_DATA_ROOT="$PWD"
D=results/qt_locked_cells_independent_replication_20261030
mkdir -p "$D/generated/pilot" "$D/generated/main" "$D/generated/validation" "$D/generated/tmp" "$D/generated/cache"
node --single-threaded --v8-pool-size=1 "$D/toys597.cjs" "$D/generated/toys.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/controls597.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/analysis597.py" rehearse
# Supply the archived job and fresh pilot/main/validation job lists described below.
node --single-threaded --v8-pool-size=1 "$D/generate597.cjs" "$D/generated/pilot/jobs.json" "$D/generated/pilot/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/analysis597.py" pilot
node --single-threaded --v8-pool-size=1 "$D/generate597.cjs" "$D/generated/main/jobs.json" "$D/generated/main/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/analysis597.py" main
node --single-threaded --v8-pool-size=1 "$D/generate597.cjs" "$D/generated/validation/jobs.json" "$D/generated/validation/packets.jsonl"
/Users/vycdev/eyeloop/venv/bin/python "$D/validate597.py"
/Users/vycdev/eyeloop/venv/bin/python "$D/delivery597.py"
```

Jobs have JSON shape `{"trials": [...], "stage": "pilot"}` or stage `main`.
For pilot start trial 597000000, for main start 597100000. Scan upward,
keep the first 8 (pilot) or 32 (main) trials with `trial % 9 < 3` and the
same number with `trial % 9 >= 3`; interleave English/Finnish. Validation
uses the first eight interleaved main trials and stage `main`. These exact job
files and their hashes are listed in GENERATED_MANIFEST; the manifest also
pins bulk packets, scores and rebuilds. Do not overwrite original bulk files.

For the historical audit run `archive597.py --prepare`, set
`EDIT_NAMESPACE=582000000`, generate its archive jobs to a new
`generated/archive_packets.jsonl`, and run `archive597.py`. The adapter uses
only source/key generation functions from the pinned legacy factory, while the
physical machine, inverse state and counters are implemented here. The original
modules combine these functions with unused codec/measurement exports.
