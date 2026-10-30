# Reproduction

From the repository root, with Node and Python 3.12, one serial process and the exact 701 source closure already in this clone. Pinned book copies are read only from `/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public`; set `NOITA_DATA_ROOT` to an equivalent directory containing those nine identical pinned paths if needed. All generated destinations must be new and empty; the scripts refuse to overwrite. The original stage clocks were 2026-10-30 and `run718.cjs` has its hard delivery deadline. For future replay copy the runner into an owned new task and change only the deadline, recording that change; no deadline change was used in this run.

```
node results/two_fork_source_support_20261030/control718.cjs
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=701000000 node results/two_fork_source_support_20261030/auth718.cjs
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=718000000 node results/two_fork_source_support_20261030/run718.cjs pilot
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=718000000 node results/two_fork_source_support_20261030/replay718.cjs pilot
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=718000000 node results/two_fork_source_support_20261030/run718.cjs main
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=718000000 node results/two_fork_source_support_20261030/replay718.cjs main
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public node results/two_fork_source_support_20261030/independent718.cjs
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/content_clocked_batch_20261030/generated/public EDIT_NAMESPACE=718000000 node results/two_fork_source_support_20261030/balanced_replay718.cjs
node results/two_fork_source_support_20261030/reconcile701_718.cjs
```

FIXTURES.txt preserves the synthetic frame fixtures. The optional fixture finder is built with `clang++ -O3 -std=c++17 results/two_fork_source_support_20261030/find_fixtures718.cpp -o results/two_fork_source_support_20261030/generated/find_fixtures718` and run with output redirected to an unused generated file. The initial 2,000,000-draw run used seed 238947 and supplies FIXTURES.txt; the final source records the distinct 20,000,000-draw search seed 8742301. The interrupted 50,000,000 search was stopped and its empty output preserved. CONTROL_REPAIR.md records the one harness fix. GENERATED_MANIFEST.json lists generated artifacts and SHA-256 digests.

To rebuild independent summary/Markdown and closure cells, run `node results/two_fork_source_support_20261030/report_audit718.cjs` after the saved `PILOT_CLOSURE.json` and `MAIN_CLOSURE.json` have been reconstructed from the compact per-group records. The clock receipt explicitly notes missing per-control-stage clock readings.

Rebuild those cells with `python3 results/two_fork_source_support_20261030/closure718.py pilot` and the same command with `main`; redirect each to a new file and compare JSON values with the corresponding checked-in closure receipt. BOUNDS.json is `-expm1(log(.05)/n)` at its listed zero-success denominators; the independent form `1-.05**(1/n)` was also checked.

For the control-complete replacement, run `control718.cjs` first, then the same `run718.cjs` and `replay718.cjs` commands above with stage `rerun_pilot` and `rerun_main` in that order. Use the same environment. Then run `independent_rerun718.cjs`, `balanced_rerun718.cjs`, `reconcile_rerun718.cjs`, `closure718.py rerun_pilot`, `closure718.py rerun_main`, and `report_audit_rerun718.cjs`, in that order, with the corresponding environment shown above. These require empty generated replacement destinations and the same clock-deadline caveat. The old initial cohort is retained without regrading.
