# Step 120 reproduction

The immutable [PROTOCOL.json](PROTOCOL.json) and [PROVENANCE.json](PROVENANCE.json) pin the inputs and code. The lane 1 repository at `/Users/vycdev/code/NoitaEyePuzzle` must supply those exact pinned files, including the nine public books and authenticated saved synthetic packet file. Never run historical top-level commands or Eye adapters. No package installation was used. The original controller `step120_run.py` was run once; do not rerun it in place because it writes the protocol and receipts.

To reproduce the successful pilot packet bytes without overwriting them, from lane 14, after checking all pins and ensuring the output file does not exist:

```sh
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle PYTHONDONTWRITEBYTECODE=1 UV_THREADPOOL_SIZE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/tracker_onset_power_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/tracker_onset_power_20261029/generated/cache"
node --single-threaded --v8-pool-size=1 results/tracker_onset_power_20261029/step120_worker.cjs results/tracker_onset_power_20261029/generated/pilot_jobs.json results/tracker_onset_power_20261029/generated/replay_packets.jsonl
cmp results/tracker_onset_power_20261029/generated/pilot_packets.jsonl results/tracker_onset_power_20261029/generated/replay_packets.jsonl
node --single-threaded --v8-pool-size=1 results/tracker_onset_power_20261029/step120_verify.cjs results/tracker_onset_power_20261029/generated/verify_input.json
```

The controller's `direct`, `summary`, and `main` functions specify all scoring, threshold, Mann–Whitney and interval calculations. Scorer controls and the exact frozen pilot outcomes are in SCORER_CONTROLS.json and PILOT.json. The first 16 per cell in verify_input.json are supplied-key synthetic packets only. The original ignored output files are identified by GENERATED_MANIFEST.json; a replay output is deliberately not included in that manifest. Reproduction requires a separately authorized clock window if outside this run.
