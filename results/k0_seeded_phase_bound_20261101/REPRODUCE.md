# Step800 reproduction

Use only the exact source files in SPEC.md and INPUTS.json. No sources,
saved frames, ciphertexts, answers, Eye inputs or historical runner modules
are needed. The ignored pinned core can be read in lane1, never written.
No dependency on799/801, installation, native seed sampling or state scan.

The original generated outputs are immutable. For a computational replay,
copy the compact task code to a new task directory INSIDE THIS repository,
and replace only its namespace paths and START timestamp in common800.py,
launch800.cpp, runtime800.py and SPEC.md. Do not overwrite this run's receipts.
Keep the width/frame/menu, cap, native fixture, controls and success rules
unchanged. The original timestamps and seals describe the original run.

All Python invocations below use the unchanged754 boot through the owner
absolute Python, -I -S -B, first-statement marker and faulthandler. The C++
launcher supplies those arguments, forwards interruption to only its newly
created group, waits, drains pipes and verifies group collection. No process
inventory. STARTUP_STALL is CPU<1s after90 wall seconds; at most2 fully
collected startup retries. Node uses --single-threaded --v8-pool-size=1,
and its inherited real-time alarm is disabled before exec. One serial worker.

Compile with scoped temporary storage (paths shown for the original run):

```sh
mkdir -p results/k0_seeded_phase_bound_20261101/generated/tmp results/k0_seeded_phase_bound_20261101/generated/cache
TMPDIR="$PWD/results/k0_seeded_phase_bound_20261101/generated/tmp" clang++ -O2 -std=c++17 results/k0_seeded_phase_bound_20261101/launch800.cpp -o results/k0_seeded_phase_bound_20261101/generated/launch800
```

Before any test, pin literal800.py and NATIVE_SEMANTICS.cjs using SHA256 as
OBSERVER_PIN.txt. Read THEORY.md and SPEC.md before running the stages.
Execute each stage serially and fully collect its launcher before the next:

```sh
results/k0_seeded_phase_bound_20261101/generated/launch800 runtime 30 results/k0_seeded_phase_bound_20261101/runtime800.py
results/k0_seeded_phase_bound_20261101/generated/launch800 semantics 60 results/k0_seeded_phase_bound_20261101/prepare800.py
results/k0_seeded_phase_bound_20261101/generated/launch800 controls 120 results/k0_seeded_phase_bound_20261101/controls800.py
results/k0_seeded_phase_bound_20261101/generated/launch800 pilot 600 results/k0_seeded_phase_bound_20261101/finite800.py pilot
results/k0_seeded_phase_bound_20261101/generated/launch800 full 1200 results/k0_seeded_phase_bound_20261101/finite800.py full
results/k0_seeded_phase_bound_20261101/generated/launch800 native 300 results/k0_seeded_phase_bound_20261101/native800.py
results/k0_seeded_phase_bound_20261101/generated/launch800 validate 1200 results/k0_seeded_phase_bound_20261101/validate800.py
```

Stop on failed scientific controls or weak/slow pilot. Required late controls
lose credit; they cannot be repaired retrospectively. The native stage never
splits to singleton states and has only one frozen query. The delivery code
also verifies inclusive native CPU from the collected launcher receipt.

Generated bulk is JSON/JSONL/Markdown in controls/, pilot/, full/, native/
and empty_rebuild/. There are no random seeds: every supplied reduced frame
and every initial reduced state is specified in SPEC. Full literal verdicts
are rebuilt independently with inverse card positions in independent800.py.
Their exact SHA/size and the closed bulk manifest are recorded in committed
receipts. Native unknown bounds require no trusted solver or native samples.

The delivery helper writes ONLY this task's report, pending handoff and
receipts. It does not run a map build or edit shared ledgers. Stage only own
compact files; run scripts/check_artifact_budget.py through the same launcher.
Git commit/pull/push use per-command pack.threads=1,index.threads=1,
maintenance.auto=false,gc.auto=0. Do not change persistent Git settings.
