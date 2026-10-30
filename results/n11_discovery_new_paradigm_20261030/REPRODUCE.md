# Reproduce step555 in a disposable task-local output copy

Interpreter: `/Users/vycdev/eyeloop/venv/bin/python`, Python3.12. Dependencies:
OR-Tools9.15.6755, python-sat1.9.dev17 (Glucose4.1), clang++ with C++17. No package
installation or download is required. Set all numerical thread pools to1,
`PYTHONDONTWRITEBYTECODE=1`, and TMPDIR under the copied task's ignored generated/
directory; common555 does this before numerical imports. Only one numerical
worker runs at a time. The sandbox denies os.nice(5), so no priority change is
claimed. The parent controllers wait on exactly one own solver process at a time.

Do not rerun into this historical receipt directory: copy the scripts and design
to a new task directory first, create generated/tmp, generated/solver and
generated/evaluator there, and write a new START.json with current UTC, monotonic
start and cap_seconds14400. The retained START is conservative07:00:00UTC on
2026-10-30; actual first measured interpreter read was07:01:54UTC. Set the local
common555 ROOT to the new location. Keep the historical dependencies read-only.

1. Run `stage0_555.py`. It verifies the exact step517 freeze/source pins,
   regenerates the12 tiny controls463000000–011 and historical N11 inputs002/006,
   rebuilds the frozen exhaustive C++ reference, compares reference byte hashes,
   verifies each archived517 output's byte hash, and replays517. Archived inputs
   are read only at exact paths in `/Users/vycdev/code/NoitaEyePuzzle/results/`.
   Canonical catalogue JSON includes completion, every canonical plaintext, and
   exact Fraction source probability, sorted independently of witness selection.
2. Compile `actions555.cpp` with `clang++ -std=c++17 -O3` to generated/actions555.
   DESIGN.md must exist before timing either paradigm. The retained smoke outputs
   are development only and are not additional pilot replications.
3. Run `pilot555.py`. It seals source/design/binary and baseline hashes before
   the24 new tiny runs and fresh N9 generation. It runs one child at a time, caps
   the complete process group at120s/tiny or300s/N9, seals all N9 outputs, and
   only then reads the planted synthetic answers for grading. No solver reads an
   evaluator path. A cap is an UNKNOWN catalogue, not an empty one.
4. Only POWER_PASS permits `discovery555.py` (if present) on the four N11 inputs.
   A power stop writes explicit NOT RUN records and generates no fresh N11 case.
5. `closeout555.py` (if present) validates seals and all persisted physical
   witnesses, emits generated SHA256/size manifests, the report and pending rows.
   Stage only this task's scripts, compact JSON receipts and notes; generated
   catalogues, raw TSVs, models, logs and executables stay ignored. Then run
   `python scripts/check_artifact_budget.py` using the venv interpreter.

Direct per-packet invocation from the repository root:

```
/Users/vycdev/eyeloop/venv/bin/python -B results/n11_discovery_new_paradigm_20261030/worker555.py P1 463000000 P1_manual_control 118
/Users/vycdev/eyeloop/venv/bin/python -B results/n11_discovery_new_paradigm_20261030/worker555.py P2 463000000 P2_manual_control 118
```

The fourth argument is the internal allowance; the pilot controller grants two
seconds less internally than the complete process allowance. Baseline517 caps
accumulated native solver time internally, while the controller still enforces
the same complete-process deadline on all N9 solvers. P1/P2 stop on monotonic
whole-worker time. Numerical speed comparisons use complete-process wall times.
The12 baseline tiny timings are reused from stage0; those measured the proposal
pipeline inside its existing interpreter, whereas P1/P2 tiny times additionally
include fresh interpreter startup. N9 comparisons use identical fresh-process
timing scopes for all three methods.

The model and source remain the frozen349/476/517 synthetic law. First-appearance
card normalization is invertible and never projects an actual Eye input. The
catalogue identifies canonical plaintext classes with legal keys, not posterior
weights or an exhaustive key fibre. No exact-mass or owner recovery-gate claim
is made by this task. Other lanes' language-prior and independent catalogue
outputs are not dependencies.
