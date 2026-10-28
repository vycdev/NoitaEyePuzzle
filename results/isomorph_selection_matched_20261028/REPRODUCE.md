# Reproduction and scope

This run completed the protocol freeze, one Eye detector replay, and independent detector verification. The required 16-book prior-pin prerequisite remained blocked at nine identified books. It did **not** produce main/power/null distributions or a Stage3 Eye comparison. `null` values in POWER/NULLS/RESULTS mean unmeasured, never zero successes, zero false positives, or non-rejection.

Production environment: macOS Apple Silicon; Python `/Users/vycdev/eyeloop/venv/bin/python` (3.12), Node with `UV_THREADPOOL_SIZE=1` and `--v8-pool-size=1`. No packages installed, no public sources downloaded. All task-owned paths are below `results/isomorph_selection_matched_20261028/`, the four explicitly named new scripts, the new note, and shared IDEAS/map/HTML files. Temporary/cache/bulk storage stays inside this result directory's ignored `generated/`.

Exact production sequence (working directory is repository root):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/isomorph_selection_matched_20261028.py freeze
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/isomorph_selection_matched_20261028.py clock stage1 before sole Eye detector replay
UV_THREADPOOL_SIZE=1 TMPDIR="$PWD/results/isomorph_selection_matched_20261028/generated/tmp" node --v8-pool-size=1 scripts/isomorph_selection_matched_20261028.cjs replay
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/isomorph_selection_matched_20261028.py clock stage1 checkpoint after detector replay
UV_THREADPOOL_SIZE=1 TMPDIR="$PWD/results/isomorph_selection_matched_20261028/generated/tmp" node --v8-pool-size=1 scripts/isomorph_selection_matched_controls_20261028.cjs
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/isomorph_selection_matched_closeout_20261028.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
UV_THREADPOOL_SIZE=1 node --v8-pool-size=1 tests/test_research_map.cjs
```

Before freeze, CLOCK_BASE.json stored UTC start18:23:55 and a persistent monotonic anchor, with75.219905 initial seconds charged. Freeze pins include scripts/notes and all nine identified public source files. Each production receipt is exclusive-create; repeating commands over existing results intentionally refuses replacement. A separate fresh experiment must set up its own result destination and fresh clock, without rewriting this protocol/replay. The closeout generator is a one-use ledger mutation, not an idempotent test runner. No experimental generator/evaluator beyond the frozen detector was implemented or invoked after the source blockage.

Detector implementation: remove c0; trim each message's longest prefix shared with any earlier message; scan every ordered distinct message pair/offset; retain two-sided maximal bijective windows with length>=24, literal equality<=25%, and repeat strength>=3. The historical weakest strength tier3 is fixed before replay. Reverse copies stay in the raw receipt; canonical i<j windows count once. Machine coordinates are zero-based c1 with exclusive endpoints; add1 for original c indices including c0.

The independent synthetic oracle uses first-occurrence equality patterns and brute-force pair starts rather than sliding maps. It checks128 artificial packets, including32 planted relabeled passages, plus label-renaming invariance and inverse windows. This does not use books, real message input, fitted keys, or law-discrimination feature calculations. It is not the planned36-case power suite.

For audit, recompute SHA-256 of PROTOCOL.json and the detector and compare FREEZE.json; inspect DETECTOR_REPLAY.json rather than rereading the eyes. SOURCE_AVAILABILITY.json pins every identified book and explains why the simulation prerequisite was not satisfied. A new 16-book source-preparation task can preserve this successful detector while freezing a fresh complete experiment. No unapproved protocol retuning or supplemental nine-book substitute was run.

The original Git metadata is sandbox read-only. A separate task-local publication checkout was cloned from the already-published round2 checkout at ebe4ae8a and its origin URL reset to the real GitHub origin. Original dirty work was preserved; the four shared files matched round2 before new edits. The publication checkout is ignored working storage, not a scientific data product. Only task-owned receipts/code and the IDEAS/map/HTML delta are staged. The artifact check runs against that actual staged index.

Historical source/receipt preservation, note-link checks, five summary sentences, map build/tests, staged artifact budget, commit and push are recorded in CHECKS.json and publication receipts. No pending idea-row files remained to fold; earlier published closeouts already integrated/deleted them. AGENTS.md remains byte-identical and no Completed section is appended.
