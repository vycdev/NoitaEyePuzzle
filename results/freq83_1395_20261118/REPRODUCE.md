# Reproduce the FREQ83 practice run

Use the macOS arm64 venv with Python 3.12 and Apple clang 21. This is a replay of exposed synthetic practice packets. The driver uses the Mac awake clock, one worker, and a blocking child watchdog. Choose an unused alphanumeric replay tag.

```sh
(
  export FQ1395_REPLAY=replay1
  py=/Users/vycdev/eyeloop/venv/bin/python
  "$py" -B scripts/fq1395_run.py init &&
  "$py" -B scripts/fq1395_build.py &&
  "$py" -B scripts/fq1395_run.py prepare &&
  "$py" -B scripts/fq1395_run.py replay &&
  "$py" -B scripts/fq1395_run.py stages
)
```

Replay products stay under `generated/fq1395/replays/replay1/`. Rates and the length of the matching 300-second prefix depend on concurrent load. The run compares the available new branch records to just the corresponding strict historical prefix, with the frozen historical log checked against its seal.

`FREEZE.json` identifies the input paths and their SHA-256 values. The five 1366 packets are the exact lane 1 copies. If they need reconstruction, the historical generator recipe is `scripts/d83_1366_rebuild.py`, with key seeds 1366001/1366002 and null seed 1366099. Regenerate only in an isolated owned checkout with the generator's pinned 1346 inputs and verify the 1366 `STAGE0.json` hashes. The 29-card packet, reference binary and expansion log are the named 1378 artifacts in lane 3. The order-4 tables are the local 1367 copies with the frozen 1386 hashes. The order-5 tables are the read-only lane 2 copies named by 1386. The build also includes the unchanged 1298 native physical evaluation code.

`BUILD.json` and `CAPACITY.diff` bind the resized source and binary. The 29-card path retains 32-bit domain elements so the frontier byte limit has the same effect. The 83-card path uses 128-bit elements and the 1366 reader sites. A move keeps its original catalogue index order and dense row values in a four-byte lossless representation. The solver still checks the same domains against each row in the same order. The formatter writes wide domains as exact JSON integers.
