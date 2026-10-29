# Reproduce marathon8b

Use this delivered commit in a separate checkout, Node, clang++, and `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12 with SciPy). No download or installation is required. Set `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle` to read the nine exact pinned public books from the main checkout. Book paths and SHA256 values are in PROVENANCE.json. Never invoke a historical research CLI or target adapter.

Preserve all delivered receipts and ignored outputs before rerunning. Retain the delivered v2 card, CARD_SHAS, CARD_V1_V2.diff, CATALOG, PROTOCOL, PROVENANCE and FREEZE files unchanged. Start with an empty task-owned generated directory and empty CLOCK.jsonl. Re-anchor CLOCK_BASE.json with the new current UTC in both start_utc and anchor_utc, one `time.monotonic()` sample from the same absolute venv Python, and cap_seconds10800. The original run started2026-10-29T09:55:10UTC. Do not use the original baseline for a new run. A rerun changes runtime metadata, not seeds, models, scoring thresholds, source laws or selection rules.

Run sequentially from the repository root, with one child at a time:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_stage_a_20261029.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_run_20261029.py b
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_run_20261029.py c
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_run_20261029.py d
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_verify_20261029.py
TMPDIR="$PWD/results/marathon8b_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/marathon8b_20261029/generated/cache" UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 scripts/marathon8b_replay_20261029.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_closeout_20261029.py report
/Users/vycdev/eyeloop/venv/bin/python -B scripts/marathon8b_closeout_20261029.py manifest
```

Stop after Stage A if its binding gate fails. The exact same384 saved step85 score rows are required; these exist in this clone under results/marathon8_20261029/generated/controls_scores.jsonl and have a compact hash in CONTROLS.json. Stage A generates zero plants and never recreates an older cohort. Other historical receipt paths are explicitly allowlisted in the stage_a script; absent receipts are marked missing rather than regenerated.

`balanced(base,n)` interleaves equal English/Finnish trial counts from the frozen nine-book cycle. Seeds derive from the exact trial integer. Stage B pilot/main namespaces begin87000000/87100000. Each of12 pilots gets32plants; the frozen selection sends at most6arms to128fresh plants. Stage C response/checksum pilots begin87200000/87210000, main87300000/87310000, each paired m8/full. Stage D starts87400000/87500000 with four existing codecs. Jobs are trial-major. All new outputs use exclusive packet-file creation, so old packets cannot be silently replaced. The supplied decoder is verified for every packet before scoring.

Generation uses a single-thread Node/V8 worker and one waiting Python controller. Numeric and UV pools are1. Compiler TMPDIR and all driver-controlled caches/temp are inside ignored generated storage. Do not parallelize stages or start optional Eye probes. The historical freeze script is delivered as the record of the initial pre-plant commitment; it is not part of a rerun because the delivered frozen artifacts already exist.

The scalar/structure scorer is unchanged from step82 except its exact-value dictionary. Inclusive inverse-CDF ranks are4/125 for128. Bounded closure thresholds may remain unknown; they must retain hit ranges. The verification script checks saved packets, does not generate new plants, and compares detector function bytes (the synthetic copy intentionally omits the historical Eye-reading CLI). The native counter is the unchanged step64 scope8 implementation. The separate replay compares the four context codecs against their historical implementations and B01 against an inverse card-position interpreter.

Optional Stage E is prospectively not run: no definitions, pilots, Eye reads or p-values. No raw/cached Eye packet or map-array receipt is needed anywhere. No private fixture or scratch discovery is allowed. The closeout script writes only this task's report, receipts and notes/pending/step87_IDEAS_ROWS.md; do not run a shared map build or shared-ledger updater. Run `python scripts/check_artifact_budget.py` after staging only owned task files.
