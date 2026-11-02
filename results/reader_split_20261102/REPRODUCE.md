# Step877 reproduction

All commands run from the lane3 repository. Python is `/Users/vycdev/eyeloop/venv/bin/python`; invoke with `-I -S -B results/key_selected_return_20261031/boot754.py results/reader_split_20261102/entry877.py SCRIPT ARGS`. All libraries use one thread; at most two numerical processes run concurrently, with controllers waiting for their Node children. Generated data and caches stay in this task's ignored generated directory. Historical dependencies and public models are read-only in lane1/lane2.

Compile:

```
clang++ -std=c++17 -O3 -dynamiclib results/reader_split_20261102/native877.cpp -o results/reader_split_20261102/generated/native877.dylib
clang++ -std=c++17 -O3 -dynamiclib results/marathon51_20261102/detector876.cpp -o results/reader_split_20261102/generated/native876.dylib
clang++ -std=c++17 -O3 -dynamiclib results/k0_arc_bridge_20261102/codec870.cpp -o results/reader_split_20261102/generated/closures870.dylib
```

Scripts, in order: `protocol877.py`; `lawstage877.py`; `study877.py controls 8`; `controls877.py`; `study877.py pilot 128 SLOT 2` for slots0/1 concurrently; `power877.py`; if POWER.passed, `study877.py main N SLOT 2` for both slots, where N is ALLOCATION.n; `tables877.py select`; `study877.py nulls SLOT` for both slots; `tables877.py main`; `validate877.py`; `deliver877.py`.

Use fresh generated storage for a replay, preserving existing outputs. Seeds and laws are in PROTOCOL.json. `keys877.cjs` resolves historical generated dependencies into lane1 read-only. The source import wrapper redirects only the legacy INPUT prefix request to a historical synthetic source and refuses scratch/raw-message reads. The Eye comparator is committed metadata, never raw ciphertext.

This is one author's separately written decoder/recount and reused historical observers, not a blind independent-author review. No key recovery, actual Eye fit, or planted-recovery gate credit is claimed.

After the rebuilt main tables, run `shares877.py` for inclusive metadata tails and `geometry877.py` for separate WF/WN cycle spans plus realized action supports. After `deliver877.py`, run `supplement877.py` to add those required descriptive receipts to the report and refresh the generated manifest. These supplements do not alter experimental rows or decision rules.

Run the report-only `anchorcheck877.py` and `deliverychecks877.py` after validation. Run `manifest877.py` last, without redirecting its stdout into generated storage, after all numerical workers and redirected logs have closed; this authenticates the final closed log bytes as well as bulk packets and tables.

Run `format877.py` once after the report supplements for delivery-only prose/Markdown formatting and the explicit upper-middle order-statistic label on the descriptive conditional-price summary. This changes no experimental row or verdict.
