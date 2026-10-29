# Reproduction

From repository root, use one process and set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, PYTHONDONTWRITEBYTECODE=1. The frozen inputs, paths and hashes are in PRE_PILOT_SEAL.json, the pilot and budget in PRE_MAIN_SEAL.json, and large-stream hashes in MEASUREMENT_SEAL.json. Output names must be unused because exporters create files exclusively. The original cap and historical disclosure are described in PROTOCOL.md.

```sh
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/fixture.cjs
python3 results/reader_bursts_independent_redteam_20261029/continuation/barrier.py
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/export.cjs fresh_pilot 128 339010000
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/independent.cjs fresh_pilot 339010000
python3 results/reader_bursts_independent_redteam_20261029/continuation/finalize.py fresh_pilot 128
cp results/reader_bursts_independent_redteam_20261029/continuation/FRESH_PILOT_TABLE.json results/reader_bursts_independent_redteam_20261029/continuation/PILOT_TABLE.json
python3 results/reader_bursts_independent_redteam_20261029/continuation/power.py
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/export.cjs fresh_main 2000 339100000
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/independent.cjs fresh_main 339100000
python3 results/reader_bursts_independent_redteam_20261029/continuation/finalize.py fresh_main 2000
python3 results/reader_bursts_independent_redteam_20261029/continuation/statistics.py
python3 results/reader_bursts_independent_redteam_20261029/continuation/report.py
python3 results/reader_bursts_independent_redteam_20261029/continuation/compare_rates.py
node --single-threaded --v8-pool-size=1 results/reader_bursts_independent_redteam_20261029/continuation/postseal_codec_compare.cjs
```

The exporter also accepts `fresh_rebuild` with the same main namespace and count. Compare its JSONL byte-for-byte with fresh_main and rerun the independent validator and finalizer. For a separately located science rebuild, copy the frozen statistics.py, instrument.py, finalize.py, report.py, POWER.json and the rebuilt table to an owned ignored workspace with the same directory structure, link its generated/continuation/fresh_main.jsonl to fresh_rebuild.jsonl, then compare INTERVALS.json and PRECOMPARISON.md byte-for-byte. Historical producer comparisons are post-seal and have the disclosure in the note; never overwrite historical results.
