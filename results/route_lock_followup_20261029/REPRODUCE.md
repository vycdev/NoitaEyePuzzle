# Reproduce step 89 route-lock follow-up

Use the delivered commit in a separate checkout; preserve delivered receipts and ignored data. Require Node and the pinned Python 3.12 venv with SciPy; no package installation or network download is needed. The nine public books are read only from `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`, with exact paths/hashes in SOURCE_AUDIT and VALIDATION. No historical research CLI or target adapter is invoked.

Protocol and production code SHA pins are in PROTOCOL.json; retain it unchanged. Its card-v2 SHA is 151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb. The preplant definition correction in FREEZE occurred before any packet; retain that history. Only task-owned result paths and the explicitly requested report/pending files are written. Never write into marathon8b, s2_robust_null or sparse_action_solver results.

For a rerun, start with an empty task-owned generated directory; re-anchor CLOCK_BASE.json with current UTC for start_utc/anchor_utc, the absolute venv Python’s `time.monotonic()`, and cap_seconds 10800. Empty CLOCK.jsonl. Do not reuse the delivered clock baseline. Retain all protocol/model/scoring/seed settings.

Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1, UV_THREADPOOL_SIZE=1, PYTHONDONTWRITEBYTECODE=1; set TMPDIR/XDG_CACHE_HOME to task-owned generated/tmp and generated/cache. From repository root run, sequentially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py mechanism
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/diagnostics.py
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py default
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py dose
node --single-threaded --v8-pool-size=1 results/route_lock_followup_20261029/onsets.cjs
node --single-threaded --v8-pool-size=1 results/route_lock_followup_20261029/group_audit.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/bit_oracles.py
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/deliver.py report
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/deliver.py manifest
```

The scored historical 256 packet cohort uses the pinned step 87 main trial/job order; the saved job file itself is ignored. In this delivered clone its original job/packet/score files exist. Without them, reconstruct trials with `balanced(87100000,128)` from run.py and the selected codec order in committed `results/marathon8b_20261029/B_SELECTION.json`, filtering to S01/S02. Generate only these route jobs with unchanged `worker.cjs` historical mode into the step 89 generated directory, then compare the two route reference files to the SHA/size pins in delivered VALIDATION. No historical/other-lane directory may be written. Exact old per-packet score comparison additionally requires the original score bulk; the eight preselected stored card values and IEEE754 hex vectors are committed in ORACLES, but are not a substitute for all 256 old scores. The delivered run had all original bulk and passed the complete oracle, so no missing-input limitation applies to its results.

The observed lever fails, so `dose` writes a skip receipt and generates no fresh dose cards. A new rerun uses the same seeds and should reach the same branch. Supplementary onset replay and mechanism diagnostics do not change the frozen strict whole-window metric. The scorer caps closures at 69 or reports UNKNOWN; production receipts contain zero caps, and no unresolved count is made exact.

Every output job file and worker packet file uses task-local ignored paths; packets are exclusive-created. One awaited single-thread Node child plus one Python controller at most. Actual packet counts are in VALIDATION. Stage results and independent checks are deterministic apart from clock/runtime metadata. Run `python scripts/check_artifact_budget.py` on only owned staged files. No research-map build or shared-ledger update belongs to this side lane.
