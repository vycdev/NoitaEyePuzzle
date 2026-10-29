# Repeat-map reproduction

Use Python3.12 with numpy/scipy and Node, one numerical thread and UV_THREADPOOL_SIZE=1. No extra packages or downloads were used. The source book paths and exact SHA-256 values are in PROTOCOL.json; set NOITA_DATA_ROOT to the original repository containing these public files when using an isolated checkout.

The exact production commands, in order, were:

```sh
node --single-threaded --v8-pool-size=1 scripts/repeat_map_20261029.cjs pilot
node --single-threaded --v8-pool-size=1 scripts/repeat_map_20261029.cjs stage2
python -B scripts/repeat_map_analysis_20261029.py prepare
node --single-threaded --v8-pool-size=1 scripts/repeat_map_null_20261029.cjs
python -B scripts/repeat_map_analysis_20261029.py diagnostics
node --single-threaded --v8-pool-size=1 scripts/repeat_map_20261029.cjs stage4
python -B scripts/verify_repeat_map_20261029.py
python -B scripts/repeat_map_closeout_20261029.py
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The independent verifier ran during null generation. Full production Node flags additionally disabled concurrent marking, sweeping and recompilation. Each subprocess was awaited; no background helper remains after completion.

The scripts deliberately refuse to overwrite existing receipts. For replay, use a disposable repository-local checkout, preserve PROTOCOL.json and PROTOCOL_SHA.json, and use a fresh results/repeat_map_20261029 directory containing only those two files, a new CLOCK_BASE.json and an empty generated directory. CLOCK_BASE has a current start_utc, anchor_monotonic_ns, charged_before_anchor_s=0 and cap_s=10800; this changes replay clock metadata only. Do not delete or overwrite published receipts in the research checkout. CODE_MANIFEST records final implementations; IMPLEMENTATION_HISTORY records the unchanged original pilot prefix. The historical protocol still describes the original dates and exposure; a replay is labelled as such, not a newly frozen blind experiment.

Fresh trial ranges are 8810000..8810199 packing, 8820000..8820031 original R1 paired across mechanisms, and 8830000..8830031 multi-copy. All formulas, classifier splits, equality counts, graph rules and null seeds are in PROTOCOL.json and the committed scripts. The snapshot of the exact original pilot source is ignored but its hash is retained; final source has an identical pilot prefix.

For a read-only audit on the original generated traces, run verify_repeat_map_20261029.py in a disposable output directory or evaluate its BFS functions directly. VALIDATION.json stores the completed independent audit. Generated files and sizes are listed in GENERATED_MANIFEST.json; no bulk plaintext, executable, raw Eye duplicate or null trace is committed.
