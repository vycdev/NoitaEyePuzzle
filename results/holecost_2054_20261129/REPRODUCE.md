# Reproduce step 2054

Use macOS arm64, Apple clang and the repository Python 3.12 environment with
NumPy and SciPy. Run from the repository root. Use a separate clone for a timed
repeat to preserve the original outputs. Copy only the pinned synthetic archives,
the held-out books and the language tables from step 2050.
Change the two UTC anchors and the uptime anchor in the repeat's `START.json`.
The uptime anchor uses Python's `time.CLOCK_UPTIME_RAW`, and the searches use
native process CPU time. CPU-timed annealing can follow a different trajectory
on another run with the same packet and seed.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
work="$PWD/results/holecost_2054_20261129/generated"
mkdir -p "$work/tmp"
export TMPDIR="$work/tmp"
python -B scripts/dh2054_build.py "$work/build"
python -B scripts/dh2054_run.py archive_run --tag en1
python -B scripts/dh2054_run.py stage0
python -B scripts/dh2054_run.py stage1
python -B scripts/dh2054_check.py
```

The archive replay expects the step-2054 ledger receipt, which is committed.
Step 2050's `FREEZE.json`, `RETAINED.json` and seals supply the historical
hashes. The h16 diagnostic appends the supplied space site and full move to the
existing wire format. It exhausts the same binding search up to the diagnostic
time limit. The h12 arm adds CPU timers around scoring calls and keeps the
original move search and binding limits.

The newer reader checks exactly the longest shared ciphertext opening of each
body and through the cell after its first space. The check uses a common reset
assignment and separated bank. A proved failure rejects that move. A capped
check leaves the move eligible and ranks it by the number of checked cells.
Successful prefixes provide speculative hole orderings to the existing
projection and full binder. The 34 move sizes get separate CPU slices that start
at 0.25 seconds and double up to 32 seconds, divided across eligible space sites.
The two- and three-card move probe retains its 18-second cap. Full replay and
letter scoring use the original rules and limits.

The original freeze at commit `e9b719f3a` includes an inherited rejection loop
that can stall when a two-card support is precisely the space site and its
predecessor. The only derangement of that support is forbidden. The interrupted
launch had zero complete outputs and was sealed in `ABORTED_P2_SEAL.json`.
The repaired draw skips that support and caps the internal permutation draws.
The corrected build, fresh seed namespace and exclusions are pinned in
`FREEZE_REPAIR.json`. The aborted source windows are excluded.

Use the repaired freeze to reproduce the scored stages with the same sources,
reader, seeds, masks and grading. Keep answers in the Python controller until
the output seals are written. Pass the native reader only its input packet and
the two language tables.

```sh
DH2054_REPAIRED=1 python -B scripts/dh2054_gate.py stage2
# Available only after a P2 pass.
DH2054_REPAIRED=1 python -B scripts/dh2054_gate.py stage3
```

A repeat may produce different times and different search trajectories.
The freeze and output seals identify the original measured run.
