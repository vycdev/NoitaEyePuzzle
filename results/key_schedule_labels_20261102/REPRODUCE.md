# Step884 reproduction

Original start:2026-11-02T06:26:06Z. Python:/Users/vycdev/eyeloop/venv/bin/python (3.12), numpy/scipy, Apple clang++21, node. Every numerical library is single-threaded by entry884/common884. At most two numerical workers; the curve and wrong-table controller each launch at most two native children. All descendants are joined. Set TMPDIR to this task's generated/tmp for compiler commands as well as Python.

Bulk lives only under generated/. GENERATED_MANIFEST.json gives SHA256/size and symlink targets; INPUT_PINS.json and CODE_PINS.json pin inputs and implementation. SOURCE_PLANS.json and SOURCE_MODELS.json are compact frozen specifications. Public normalized book objects are read from results/eye_map_source_20261030/generated/books.json; no game or private corpus is needed. Public word inputs are the two named Kalevala text files in data/reference_texts. Binary dependencies initially reused read-only local/lane2 outputs; bootstrap_replay884.py rebuilds the necessary ones from committed C++ without another clone.

Use a fresh checkout with an empty task generated/ directory, preserving archived receipts. The original absolute clock is intentionally bounded; for a later fresh replay, change only common884.py's START timestamp in that separate checkout to the new recorded UTC start before execution. Do not extend or restart the original run's clock. Runtime/node counts under time censoring depend on current machine load; completed witnesses and deterministic untimed counters are replay targets. The operator is not blind: solver inputs exclude truth and selected files are pinned before grading, but generator/evaluator share a controller.

From repository root:

```sh
export TMPDIR="$PWD/results/key_schedule_labels_20261102/generated/tmp"
mkdir -p "$TMPDIR" results/key_schedule_labels_20261102/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py results/key_schedule_labels_20261102/entry884.py results/key_schedule_labels_20261102/bootstrap_replay884.py
```

For each following script, use the same absolute Python, boot754.py and entry884.py prefix shown above:

1. `run_a884.py catalogue`
2. `run_a884.py controls`
3. `run_a884.py pilot 128`
4. `power_a884.py`
5. `recount_a884.py`; `check_source_a884.py` (the optional historical compatibility replay needs870's saved synthetic sources; scientific generation does not).
6. `controls_b884.py tiny`; `controls_b884.py controls`; `pilot_b884.py`
7. `partb884.py curve`
8. `partb884.py wrong`
9. `tables884.py`; `verify884.py`; `deliver884.py`

Do not run PartA main after the reproduced UNPOWERED result. No optional bank/null stage is run unless a source actually passes L83. Original curve/wrong-table seeds are884500000/884600000 with documented offsets; pilot/control seeds and exact samplers are in PROTOCOL.md and the compact scripts. Full model/word reconstruction can be rerun without the old legacy source-import stack.

Final labels are executor candidates for planner review. Reproduction creates no Eye-run authorization. Ledger mutation, generated manifest and Git delivery are separate `finish884.py ledger/manifest` commands and must not be run against preserved historical results merely to replay a numerical stage.

The delivered replay bootstrap was tested in the empty task-local generated/bootstrap_validation directory: all12model hashes match; freshly compiled LU reproduces all372tiny4witnesses and untimed counters;144new-library encoded bodies and six source draws match saved packets exactly. `check_replay_build884.py` records this finite comparison. This is a reproduction check, not a new statistical draw or a late repair of a primary value.
