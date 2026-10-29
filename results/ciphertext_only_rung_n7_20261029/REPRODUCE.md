# Step270 reproduction

Preserve the original run's sealed receipts. Copy the task directory into a
fresh directory at the same depth under `results/`, or use a throwaway clone.
The own `common.py` resolves the repository by depth. Never run a historical
task's writing entry point. Its named code and eight allowed development
posteriors are read-only; the other56 N7 posteriors are not needed.

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, NumPy for the
historical independent scorer, and C++17/clang++. No new package is required.
Set `PYTHONDONTWRITEBYTECODE=1` and set `TMPDIR` to the copied task's
`generated/tmp`. All numerical thread environment variables are set to1 in
`common.py`. Run stages sequentially with one active computational worker.

Initialize a NEW `START.json` with current UTC, `time.monotonic()`,
`cap_seconds:12600` and namespace270000000. The original conservative start
is2026-10-29T19:18:26Z. The initial baseline includes setup elapsed time.

From the repository root, substituting the copied task name:

```sh
python -B results/ciphertext_only_rung_n7_20261029/oracle_access.py
clang++ -O3 -std=c++17 results/ciphertext_only_rung_n7_20261029/search270.cpp -o results/ciphertext_only_rung_n7_20261029/generated/search270
python -B results/ciphertext_only_rung_n7_20261029/controls270.py
python -B results/ciphertext_only_rung_n7_20261029/development270.py
```

The development driver closes all eight outputs before opening evaluator or
oracle records. Stage3 is permitted ONLY if `DEVELOPMENT.json` says PASS
(at least6/8). If it says SOLVER FAIL, stop scientific work; run audit/report
only and report fresh rung/scaling as NOT RUN rather than0/4 failures.

```sh
python -B results/ciphertext_only_rung_n7_20261029/rung270.py
python -B results/ciphertext_only_rung_n7_20261029/audit270.py
python -B results/ciphertext_only_rung_n7_20261029/write_report270.py
```

`rung270.py` seals solver/protocol before fresh generation, closes all plant
and null outputs before answer comparison, computes exact fresh N7 posteriors,
certifies all nulls by the complete physical-key enumerator, and then runs the
descriptive scaling cases. Scaling runs whenever Stage3 ran, regardless of its
pass/fail verdict. The case cap is60 native seconds plus full process timeout180.
No automatic scientific restart or post-answer tuning is performed.

The original driver exited on the first N11 whole-case timeout without writing
an explicit timeout output. After that driver has stopped, run
`python -B results/ciphertext_only_rung_n7_20261029/resume_scaling270.py` if
needed. It checks the original frozen hashes, records an already capped missing
output as a failure, and runs only unattempted cases with the same worker,
seeds and180-second cap. It then seals all scaling outputs before grading.
It never restarts a capped scientific case or selects an answer after its cap.
See TIMEOUT_CONTINUATION.json. This is disclosed post-seal controller handling,
not a change to the solver, score, source or budget.

Tags and solver seeds are in DEVELOPMENT_PROTOCOL/FROZEN_PROTOCOL. The source
retains142's historical RNG salt. Plant/null exports reproduce exactly from
their tags. The native PRNG stream is deterministic; a timed search's proposal
count and incomplete discovered catalogue can vary with machine load. Original
TSV catalogues and outputs, with their proposal counts, are preserved in the
ignored manifest. This is an incomplete discovery method, not exact oracle
enumeration or a guarantee to reproduce every timed success on another host.

For a clean SUMMARY regeneration WITHOUT any new scientific search, retain the
sealed compact/bulk receipts, remove only the copied SUMMARY/AUDIT, and run
`audit270.py`. It independently checks output hashes, regenerates every plant,
replays all physical witnesses, exports explicit aligned two-witness
equivalence certificates, recomputes assignments by confusion tables, and
builds the summary twice with identical content. `write_report270.py` then
renders the note, own pending handoff and SHA-256/size manifest. These reporting
helpers do not choose or change any solver output.

The user requested side-lane housekeeping: do not modify shared README,
AGENTS, IDEAS, research maps or other pending files. Stage only this task's
files and run `python scripts/check_artifact_budget.py` before commit/push.
Generated data, binaries and temporary compiler files remain ignored.
