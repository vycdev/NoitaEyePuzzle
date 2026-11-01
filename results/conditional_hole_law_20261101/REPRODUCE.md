# Exact reproduction, step791

No package install, corpus, Eye data or historical answer is needed. Python3.12
stdlib and the macOS SDK/clang++ suffice. All scripts and the native watcher are
task-owned. The unchanged754 boot only starts the isolated interpreter; the
target immediately redirects every cache/temp/data environment path task-locally.
No old scheduler, watcher or scientific helper is imported or executed.

From `/Users/vycdev/code/NoitaEyePuzzle-lane2`, compile with explicit paths from
the FIRST compile (these are the actual build flags):

```sh
mkdir -p results/conditional_hole_law_20261101/generated/tmp results/conditional_hole_law_20261101/generated/cache results/conditional_hole_law_20261101/generated/build
env TMPDIR=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/conditional_hole_law_20261101/generated/tmp CLANG_MODULE_CACHE_PATH=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/conditional_hole_law_20261101/generated/cache clang++ -std=c++17 -O1 results/conditional_hole_law_20261101/watch791.cpp -o results/conditional_hole_law_20261101/generated/build/watch791
results/conditional_hole_law_20261101/generated/build/watch791 results/conditional_hole_law_20261101/WATCH.jsonl --selftest
```

The selftest must PASS before finite work: it interrupts and wait4-collects
its OWN child, using no process inventory or inherited helper. The watcher
has one computational child at a time, polling at200ms. Child CPU from
`proc_pid_rusage` is nanoseconds converted by1e-9; final CPU is wait4 timeval
seconds. Negative/missing samples remain negative, never zero. At90 wall seconds
with less than1 CPU second it collects the child as STARTUP_STALL and retries at
most twice. A missing monitor at90 seconds or a child cap is a stop, not success.

Run serially, using non-login shell pipes. For future reproduction, set
`STEP791_REPLAY=1` so the historical absolute November1 deadline is not treated
as the replay deadline. It changes no mathematics, rows or selection rule.
Each call remains bounded by the watcher (seconds argument). On a fresh
checkout `generated/rebuild` must be absent. For another validation, remove
only this task's reproducible `generated/rebuild` directory first.

```sh
export STEP791_REPLAY=1
run791() {
  results/conditional_hole_law_20261101/generated/build/watch791 results/conditional_hole_law_20261101/WATCH.jsonl "$2" /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/conditional_hole_law_20261101/check791.py "$1"
}
run791 pin 60
run791 pilot 90
run791 theory_checkpoint 60
run791 finite 300
run791 arithmetic 120
run791 validate 300
run791 deliver 90
run791 manifest 60
```

`FREEZE.json` gives exact key/word cardinalities. The finite digest is
`f5cc2b990dda88058d2a9e558e0aa0f6415ad72c103f77f91ae90f42827a316a`.
`validate` asserts all scope counts before canonical comparisons, rebuilds
the observer receipts and every generated table in empty task storage, and
checks all allowlisted input hashes. The proof and all-length paired traversal,
rather than length4 agreement, justify transducer equality. No numerical
library is used, and all standard thread environment variables are one.

`COUNTS.json` records exact integers as decimal strings and independently
checked logarithms. `GENERATED_MANIFEST.json` records SHA256 and byte sizes
of ignored binaries/rebuild outputs/cache; no binary or bulk is committed.
The proof checkpoint's boundary timestamps are historical provenance; fresh
CHECKPOINTS rows record replay execution times.

Stage only the owned note, task results excluding generated, and pending791
handoff. Then the required artifact check uses the same isolated boot:

```sh
run791 budget 120
```

Its subprocess Git commands inherit four per-command configuration entries:
pack.threads=1, index.threads=1, maintenance.auto=false, gc.auto=0. All direct
Git commands use `git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false
-c gc.auto=0 ...`; no persistent config is changed. No research-map build runs.
