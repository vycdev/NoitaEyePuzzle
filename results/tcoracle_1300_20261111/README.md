# TCORACLE1300 receipts

Synthetic L1249 practice puzzles only: p83, A27, readers 3j, all 83 reset names supplied. No Eye input or recovery-gate credit. The unchanged 1283 float64 four-gram LM is primary; auxiliary weights are frozen to zero. Exact move-domain partitions do not make finite-width beam pruning exhaustive.

- `STAGE0`, `TOY`, `ROUNDTRIPS`, `EXACTNESS`: correctness checks and separate truth-only diagnostics.
- `STAGE1_0`, `PILOT_LAYERS`, `pilot0_*.survival`: pilot outcomes, widths, branches, and truth retention. Pre-pruning ranks are uncomputed, represented by -1.
- `STAGE3`: every wrong-name call and the four matched 60-second controls, including correct/1027, coverage, certificate, death position, timing, pruning and matched-prefix LM gaps.
- `SEAL_*`, `GRADE_*`, `REPLAY`: saved-output hashes, grades and independent physical replay.
- `RUNNER_INCIDENT`, `RUNNER_REPAIR`, and its patch: cleanup-deadline controller repair. Frozen native code and search settings remain unchanged; saved results were retained, not rerun. One adopted child was verified absent; its exit code is unknown.
- `START`, `CLOCK`, `CHILDREN`, `CLOSE`: awake budget, disk checks and process lifecycle.
- `BULK_MANIFEST`: ignored inputs, answers, native outputs, original driver copies, tables and caches under `generated/to1300`.

Regeneration, using `/Users/vycdev/eyeloop/venv/bin/python -B`:

```text
scripts/to1300_run.py setup
scripts/to1300_run.py pilot 0
scripts/to1300_wrong.py
scripts/to1300_finish.py
```

Setup verifies the committed 1294/1283 pins and the copied 1297 public synthetic packets/tables, then regenerates full planted moves from their original seeds. Only pilot mode 0 was used; its conditional retry did not apply. Timed outputs are not promised bitwise identical. Existing sealed rows resume without rerunning a trial.
