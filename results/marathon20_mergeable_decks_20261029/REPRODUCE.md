# Reproduction

Run from the repository root, with Python /Users/vycdev/eyeloop/venv/bin/python and PYTHONDONTWRITEBYTECODE=1. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS, NUMEXPR_NUM_THREADS and UV_THREADPOOL_SIZE to1; task common.py does this for its children. TMPDIR and XDG_CACHE_HOME resolve under the owned generated directory. Use one serial process only.

`python results/marathon20_mergeable_decks_20261029/audit.py` verifies the retained study seals, all mechanical controls, same-ID replay bytes and all counters without fresh source draws. It reuses an existing replay stream only after comparing it byte-for-byte to the original. Original generated inputs must be present; GENERATED_MANIFEST pins them.

For exact deterministic toys, run `node --single-threaded --v8-pool-size=1 results/marathon20_mergeable_decks_20261029/toy.cjs covariance results/marathon20_mergeable_decks_20261029/generated/covariance_replay.json` and the same command with mode `probabilities` and a separate output path. Compare parsed results with COVARIANCE_CORRECTED.json and TOY_PROBABILITIES.json, respectively. The old COVARIANCE.json is deliberately the uncredited initial harness result.

A clean full study replay should use a separate copy of this task directory beneath results, a new START anchor, empty generated storage and freshly regenerated owned seals, preserving the same frozen trial IDs and source/key laws. Do not overwrite retained originals, change thresholds or draw pilot/main after the screen stop. Source copies resolve read-only shared helpers relative to this repository; all nine public book pins must match BOOK_PINS. No private fixtures, Eye arrays or historical answers are needed.

The original study controller implements all downstream stages, but a faithful replay stops with no eligible arm. The scientific result is PARTIAL at screen scope; VERDICT.json operational NONE means no advancement, and FINAL_VERDICT.json makes the scope explicit.
