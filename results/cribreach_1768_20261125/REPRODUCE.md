# Reproduce step 1768

Run from this lane's repository on macOS with Python 3.12. The gate, reach and verification commands use the standard library. The practice command reuses the repository's step 1766 drawing and validation code.

```sh
python -B scripts/cr1768_run.py --replay gate
python -B scripts/cr1768_run.py --replay reach
python -B scripts/cr1768_run.py --replay practice
python -B scripts/cr1768_run.py --replay verify
```

Replay writes to `generated/cribreach_1768/replay/` and starts a fresh two-hour awake clock. The committed receipts stay in place. Compare the numeric data, excluding run times and paths that refer to the replay copy.

The structural inputs and hashes are in [STAGE0](STAGE0.json). Only the stated geometry, edit coordinates and position classes are used. [PRACTICE_PLAN](PRACTICE_PLAN.json) pins the step 1766 local holdout archive and the framing. The known keys and texts are public-corpus practice data. If the local archive is absent, the practice command redraws the same 1766 holdout tags in memory using the original generators and pinned public corpora. No additional full-size packet copy was made in this run.

[STAGE1](STAGE1.json) stores the named body order, opening profiles, optimal shapes and class counts. The whole-message and passage CSVs give the full census. [STAGE2](STAGE2.json) contains the practice round-trip pins and aggregates. The four practice CSVs give one row per law, language, ordinal, shape and spread rule. Consult [VERIFICATION](VERIFICATION.json) for the independent threshold and aggregate replay.
