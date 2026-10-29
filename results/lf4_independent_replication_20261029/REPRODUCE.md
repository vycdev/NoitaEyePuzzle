# Reproduction

Run from the repository root on the described Python 3.12/Node environment with the pinned read-only lane-1 factory and books in INPUTS.json. The reproduction wrapper uses one worker, sets numerical pools to one, has its own measured three-hour cap, and writes only to a new `generated/<tag>/` directory. Choose a never-used alphanumeric/underscore tag. It never reruns a historical driver or overwrites the frozen science, compact receipts, or the original generated outputs.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_independent_replication_20261029/reproduce.py main fresh_main_tag
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_independent_replication_20261029/reproduce.py aux fresh_aux_tag
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_independent_replication_20261029/reproduce.py tables fresh_tables_tag
```

The main route regenerates the 64 original groups and 192 nulls, verifies the frozen code/input pins and matches both original closed hashes. The auxiliary route regenerates pilot, calibration, eight preselected replay groups, pilot null exports and planted-shift exports and checks all five hashes. The tables route uses the disclosed post-seal JSON type adapter, revalidates all sealed records, and matches MAIN.json and CASES.csv byte for byte. The original and null closed JSONL has full per-record detector spans, 64 lag counts and opportunities, exact E8 numerators/denominators, all four marginals, maximal-run histograms and structure/scalar measurements; CASES.csv is its compact subset. Floor bit order is passages, extras, max offsets, closures, noncommuting, triangle agreements.

The original study's frozen validator rejected mixed integer-key histogram records after JSON loading. POSTSEAL_PROTOCOL.json and POSTSEAL_VALIDATOR_CONTROL.json explain the supplementary loader and controls. The numerical estimator and frozen main code are preserved unmodified. The long-return and group-event bounds are conditional on the stated synthetic source and group model; the block null is feasibility-conditioned and has no mixing certificate.
