# Step289 reproduction

Run in a fresh same-depth task directory or throwaway clone. Do not execute
writing entry points under step270 or197. Their code and only the eight
development posteriors197450000..007 are read-only dependencies. The other56
individual N7 posteriors are excluded. No Eye inputs or external data are used.

Python is `/Users/vycdev/eyeloop/venv/bin/python` (3.12.15). NumPy and SciPy
are already present. No installation or download is required. All temporary
files, binary products and bulk outputs stay under the task's ignored
`generated/` directory. `common.py` limits numerical thread pools to one.
The idle Python controller has at most one computational child at a time.

Initialize a new `START.json` with current UTC, `time.monotonic()`,
`cap_seconds:14400`, and `namespace:289000000`. The original conservative
start was2026-10-29T20:03:41Z. Charge setup, compilation, all stages and Git
delivery to that same cap. Create `generated/tmp`, `generated/solver` and
`generated/evaluator`. Substitute the new task path below if copying it.

```sh
TMPDIR="$PWD/results/ciphertext_only_rung_n9_20261029/generated/tmp" clang++ -O3 -std=c++17 results/ciphertext_only_rung_n9_20261029/profile289.cpp -o results/ciphertext_only_rung_n9_20261029/generated/profile289
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/profile_driver289.py
TMPDIR="$PWD/results/ciphertext_only_rung_n9_20261029/generated/tmp" clang++ -O3 -std=c++17 results/ciphertext_only_rung_n9_20261029/search289.cpp -o results/ciphertext_only_rung_n9_20261029/generated/search289
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/controls289.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/validate289.py
```

After validation and before N9 development, compile the read-only single-action
harness and run `domain_check289.py`. It compares1296/3025ordered pair recipes
with547/1321effective actions on the four known scaling keys. Use the same
TMPDIR and compiler flags as above, with `domain_check289.cpp` and output
`generated/domain_check289`. The compiler has53-bit/8-byte `long double`; the
initial2e-17 test threshold was below ordinary Float64 accumulation error.
`PRE_N9_CHECK_REPAIR.json` discloses the harness-only tolerance correction.
The production sampler and required N7 controls did not change.

The v1 profile uses the unchanged60-second proposal sampler with timers and a
prefix histogram added. Its diagnostic outer cap is600seconds, allowing
postprocessing measurement after the old180-second whole-case cap. Such an
extended profile is not a newly credited solver result. In particular the
first N11 case needs266seconds for source scoring alone. Seeds289000000..005
are separate development streams. Exact N7 consistency masses sum197's native
coefficient tallies for only the first two development packets. Confidence
intervals are pointwise95% Clopper-Pearson intervals, conditional on the first
observed label being in the reader bank; multiply by A/N for unconditional mass.

Controls must pass before source scoring. Validation fixes120native seconds,
240whole-case seconds, and seeds289020000..007 before all eight outputs are
closed. It then reads the allowed saved exact oracle records and270's selected
classes. A failure of the required TV/selected-class check is a binding stop.
The additionally reported importance-posterior TV is diagnostic; N7 uses
270's unchanged exact distinct-witness weighting for its actual selection.

Only if `VALIDATION.json` says PASS:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/campaign289.py
```

This driver runs the eight fresh N9 development plants and two historical
scaling packets, closes all ten outputs, and only then reads answers. All N9
development/rung and N11 probe cases have120native/210whole-case seconds.
Fresh development must achieve at least6/8 at98%, with at most one search miss.
The rung is not drawn unless development passes. `SOLVER_FREEZE.json` seals
code/model/budgets/seeds/null rule before generating the four fresh plants and
four nulls; all eight outputs close before any planted comparison. The N11
probe uses the same frozen solver if at least30minutes remain. No capped
catalogue is promoted to a selected answer after its whole-case deadline.

The action generator first sums every ordered endpoint-pair recipe into its
effective action, then divides by the exact no-double rejection normalizer.
Prefix propagation visits every surviving action branch conditional on a
sampled reader/region/shuffle. This exactly marginalizes actions; it does not
census shuffles/readers. Its cached conditional class masses are weighted by
repeated base-prior draws. Timed Monte Carlo counts can vary by machine load.
The retained native proposal counts and seals identify the original run.

For a clean summary regeneration without new scientific search:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/audit289.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/stall289.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_rung_n9_20261029/finalize289.py
```

It rebuilds the summary twice, checks equality without using the first saved
summary as input, replays every generated plant/null input from its seed,
checks all selected/certified witnesses, and replays each native v2 class
representative. The equivalence certificates contain full paired legal keys
and texts in ignored storage; compact receipts seal them by SHA-256.
The static stall replay checks all ten descriptive catalogue/ball diagnostics
without proposing keys or changing outputs. The finalizer writes the note,
own pending handoff and ignored-artifact manifest from audited receipts.

Commit only task-local code/compact receipts and the task's own note/pending
handoff. Bulk packets, TSVs, evaluator answers, certificates, binaries and logs
stay ignored with SHA-256/size manifest entries. Run
`python scripts/check_artifact_budget.py` using the venv interpreter after
staging. Do not build shared research maps or modify side-lane-prohibited files.
