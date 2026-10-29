# Reproduction and preservation

The fresh analysis is INVALID because the complete end-to-end boundary and score-plant rehearsal barrier was incomplete before the fresh draw; do not treat reconstruction as repairing that ordering. See the report for scope and numerical results. One worker and numerical pools of one are required. `FREEZE.json`, `INPUT_PINS.json`, `FRESH_STREAM_SEAL.json` and `FRESH_CLOSED_SEAL.json` pin the scientific code, inputs, packets, tables and pre-comparison report. `GENERATED_MANIFEST.json` pins ignored bulk. Historical pilot authentication is in `HISTORICAL_AUTH.json`; the original predecessor seals are untouched.

From the repository root, with `~/eyeloop/venv/bin/python` and Node, reproduce the tables if generated streams are available:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 ~/eyeloop/venv/bin/python results/burst_pilot_independent_redteam_20261029/analyze.py results/burst_pilot_independent_redteam_20261029/generated/fresh.jsonl 32 347100000 results/burst_pilot_independent_redteam_20261029/generated/recheck_tables.json 2000
cmp results/burst_pilot_independent_redteam_20261029/FRESH_TABLES.json results/burst_pilot_independent_redteam_20261029/generated/recheck_tables.json
```

The copied worker's own deadline is relative to `START.json` and it uses exclusive creation. For later regeneration, back up that file under this task's ignored `generated/`, temporarily set its UTC to the new run's start, run `node results/burst_pilot_independent_redteam_20261029/worker.cjs NEW_STAGE 32 347100000` with a previously unused stage name, compare the resulting JSONL with the pinned stream, then restore the original START file. This does not require the predecessor pilot stream. Regenerating the historical stream requires the authenticated predecessor ignored input or an independently verified copy; read it only after honoring the fresh seal ordering. The fixed published spectrum, books and transitive source pins must match the manifest. There is no Eye input, scorer or readable-text search in this procedure.
