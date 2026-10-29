# Step224 reproduction and retained artifacts

Python3.12.15 (stdlib only) and Node24.21.0. No install/download was needed.
Use `/Users/vycdev/eyeloop/venv/bin/python` explicitly: the login shell did not
provide the advertised `python` command. One serial numerical worker is active
at a time; Node flags are `--single-threaded --v8-pool-size=1` and all numerical
pool environment variables are1. All caches/temp/bulk stay in task `generated/`.

## Replay retained packets

These commands validate the existing task-owned synthetic bulk; they do not
generate sources, fit an Eye key or compute an Eye statistic:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/copy_fraction_estimator_20261029/validate224.py precheck
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/copy_fraction_estimator_20261029/validate224.py pilot
```

They were both run successfully before the binding fit. Repeating them appends
new clock entries and writes validation receipts; it does not change packet data.

## Regenerate exact scientific outputs

In a **fresh authorized checkout** with the same task package and the ignored
task `generated/` directory initially absent, run:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/copy_fraction_estimator_20261029/reproduce224.py
```

The script refuses to overwrite retained production/precheck packet files. It
sets a fresh3.5-hour clock, authenticates the historical input library/books,
replays source selection and all32 original arm-A plans, checks the180-case
support grid, rehearses exact PAVA and delivery branches, freezes the same
scientific modules/allocation, generates576 packets, independently validates
them, and applies the binding capability decision. It ends there. There is no
Eye mode. Reproduction clocks and absolute-path pins naturally differ; source
plans, keys, ciphertexts, scores and exact predictions are deterministic.

Keep the historical original code and corpus paths in ACCESS.json available
read-only. Required bulk is exactly lane2's
`results/tc_late_onset_20261029/generated/confirm_packets.jsonl`:
18,910,235bytes, SHA-256
`5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3`.
The 256 original TB3 plans and their pinned public-book library are the same
empirical source library used in213. INPUTS.json authenticates actual read
dependencies; no other clone is written. If these inputs are absent, restore
the exact producer-pinned public corpus/library before claiming reproduction;
do not silently substitute another book or source prior.

## Definitions and ordering

- `theory.md` and THEORY_SEAL.json precede all new draws. Four statistics,
  primary graph rank, source estimand, conditional scaling, split, fitting,
  gate, mechanism-bias bound, interval/report rules were fixed then.
- `worker224.cjs` imports the exact read-only historical source factories;
  it copies the BE(3) adapter to handle A–E, replays armA exactly, draws the
  explicit copy plans and matched keys, validates legal outputs and scores
  them. Its filesystem guard rejects unlisted reads and all unowned writes.
- `detector224.cjs` is the unchanged213/172 canonical strip detector except
  for the task-local I/O path restriction. `validate224.py` supplies a separate
  brute strip implementation, BFS graph components, regex returns and physical
  label-location replay.
- `fit224.py` uses exact Fraction arithmetic for pooled ties, strict-decrease
  PAVA, interpolation, residual comparisons and confusion ties. HELDOUT.csv
  stores c in integer tenths; PILOT.json displays c as ordinary fractions.
- `PILOT_FREEZE.json` hashes scientific modules, allocation, input pins and
  prechecks before the576 new packet draws. Its `.sha256` file pins the freeze.
- `MODELS.json` / `INTERVAL_RULE.json` are synthetic calibration outputs;
  they are **not** a Stage4 authorization. CAPABILITY_STOP prohibits any Eye
  feature calculation. STOP.json has Eye_evaluations0 and Eye_arrays_read0.
- `deliver224.py` was added after the pilot to render the failure, confusion
  tables, conditional bits conversion and pending handoff. It asserts the
  failure branch and verifies all scientific pins. No new experiment follows
  failure. `reproduce224.py` was also added for delivery, and does not modify
  any frozen scientific module.

GENERATED_MANIFEST.json lists exact sizes/hashes of retained task bulk and logs.
Production packets include supplied synthetic plaintext/keys/provenance; they
are intentionally ignored, while compact scripts, protocols and receipts are
committed. COMPOSITION.json summarizes actual copy lengths, including the
single quota-truncated block per nonzero-copy packet. Prechecks and production
each write files exclusively, preserving historical artifacts.

The nice+10 request was denied by the sandbox. The single worker completed at
inherited priority; no settings, other processes, helpers, maps or shared
ledgers were changed. The task performed no unknown-key recovery and earns
no owner recovery-gate credit.
