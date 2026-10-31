# Step777 reproduction

Run from a fresh checkout with empty task-local `generated/`. Preserve existing
bulk rather than overwriting an earlier run. All Python execution uses
`/Users/vycdev/eyeloop/venv/bin/python -I -S -B` through the unchanged754 bootstrap;
`watch777.cpp` constructs that command, supplies the first marker/faulthandler,
uses pipes, records own-child CPU, and retries startup stalls at most twice.
Its source is the task-local path/marker adaptation of pinned `watch765.cpp`.

Dependencies: Python3.12, numpy/scipy, clang++, Node, and the pinned historical
759/766/770/772 files. No package or public-book download occurred in this run.
The9 normalized public books are streamed from lane1's exact
`results/eye_map_source_20261030/generated/books.json`. Historical766 sources,
keys, packets and rows are streamed from lane1's exact
`results/clean_class_corner_20261031/generated/main/`. Local759 bulk is used by
the unchanged synthetic prefix-tree adapter. No775/776 input is a dependency.

Eye-value inputs are restricted to the four authorized committed receipts:

- `results/repeat_map_20261029/EYE_REPEAT_MAP.json`
- `results/coded_input_deck_20261030/PASSAGE_POSITIONS.json`
- `results/eye_return_ties_20261030/SITES.json`
- `results/coded_reader_cover_20261030/EYE_GAPS.json`

No raw Eye, private fixture, save/game, historical answer or broad scratch
search is part of reproduction. Only gaps2–12 can be recovered from the last
receipt. The requested full Eye17–32 within-body anatomy is unavailable.

Create `results/marathon41_20261031/generated/{tmp,cache}`. Compile the watcher
with `clang++ -O2 -std=c++17`, using task `generated/tmp` as TMPDIR. Supply the
pinned759 `core751.dylib` and `core759.dylib` as read-only symlinks, and compile
the unedited764 `odd764.cpp`,769 `laws769.cpp`, and769 `slow769.cpp` as dynamic
libraries in task `generated/` (`slow777.dylib` for the last). The770
`walk770.dylib` can likewise be linked read-only or built from `walk770.cpp`.
These binaries are never committed; their sources/pins and generated hashes are.

The scientific sequence is:

```sh
results/marathon41_20261031/generated/watch777 stage0 840 results/marathon41_20261031/stage0_777.py
results/marathon41_20261031/generated/watch777 stage1 1740 results/marathon41_20261031/stage1_777.py
results/marathon41_20261031/generated/watch777 catalog 1100 results/marathon41_20261031/catalog777.py
results/marathon41_20261031/generated/watch777 menu 840 results/marathon41_20261031/stage3_777.py
results/marathon41_20261031/generated/watch777 controls 840 results/marathon41_20261031/control777.py
results/marathon41_20261031/generated/watch777 preflight 180 results/marathon41_20261031/preflight777.py
results/marathon41_20261031/generated/watch777 pilot 1140 results/marathon41_20261031/campaign777.py pilot
results/marathon41_20261031/generated/watch777 main 9000 results/marathon41_20261031/campaign777.py main
results/marathon41_20261031/generated/watch777 validation 1200 results/marathon41_20261031/validate777.py
results/marathon41_20261031/generated/watch777 descriptive 600 results/marathon41_20261031/describe777.py
results/marathon41_20261031/generated/watch777 finish 300 results/marathon41_20261031/finish777.py
```

The historical run had preparation fixes, a metadata replay, and one documented
post-pilot source-check ordering amendment. Those receipts are retained.
`campaign777_before_source_order.py` preserves the initial pilot launcher;
`source_order777.py` replays its rejected source with zero encoder calls and
eight accepted trial objects, then seals the repaired main launcher. Current
`campaign777.py` uses the corrected ordering directly. Accepted packet objects,
measurement values, laws, sources, seeds, null channel, selection, power and
verdict rule are unchanged by the amendment. Re-running execution/audit receipts
produces new clocks; compare canonical measurement objects/tables rather than
timestamps. On a current-code clean reproduction, regenerate fresh freezes and
adapt the historical-only amendment audit to the absence of an amendment.

Namespaces:766200000+ is used only for required historical replay; all fresh
task trials are777000000+ (menu777030000, controls777040000, pilot777100000,
main777200000). Every rejection removes the whole matched trial. Trials advance
in index order; final cohorts have equal EN/FI quotas. Nulls have equal language
quotas and join by actual parent packet hash, not by unmatched totals.

Full tables larger than850000 bytes are stored under ignored `generated/tables/`;
the committed JSON becomes a hash/size/path locator. `common777.read` verifies
and resolves these locators. `GENERATED_MANIFEST.json` authenticates task bulk.
The report and pending Tier1 handoff are the only notes modified by this lane.

Stage and delivery clocks are in `CLOCK.jsonl`; the source start is fixed to the
original UTC start, so a later full rerun must record its own start/deadline in
a new task namespace rather than pretending to fall inside this old window.

After staging only owned files, run the unchanged prospective artifact checker
through `artifact777.py`, which adds the required per-command Git flags without
editing the shared checker. All Git calls use `pack.threads=1`,
`index.threads=1`, `maintenance.auto=false`, `gc.auto=0`, and a TTY when available.
Do not build or edit the shared research map in a side lane.
