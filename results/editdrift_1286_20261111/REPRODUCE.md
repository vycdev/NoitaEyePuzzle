# EDITDRIFT1286 reproduction

Python 3.12, python-sat, and Apple clang++ are sufficient. All numerical code is single-threaded; the controller has at most one timed repair child, always reaped. No Eye text is decoded and no Eye key is fitted.

The frozen primary is in `PROTOCOL.json`; the exact final code/source hashes and card targets are in `PLANT_FREEZE.json`. `STAGE0_PROTOCOL.json` preserves the first statistic freeze. `PREMEASUREMENT_CORRECTION.json` adds every directly observed opening pair, rather than relying on the spanning-tree storage. `SEED_CORRECTION.json` was written before agreement-score inspection; `SEED_ARCHIVE.json` preserves the entire uncredited first cohort. Final seeds are disjoint across languages and phases:

- Pilot: 1286400000000 + 100000000 if Finnish + index 0–9, paired across laws.
- Free-move references: 1286600000000 + 100000000 if Finnish + index 0–199.
- Reserved, unused Stage 2: 1286800000000 + 100000000 if Finnish + index.
- Law-specific key seed adds (index in L1249/W8/W16/C0nd + 1) × 10^13.

The four public raw/body captures remain ignored. Restore them from the exact URLs and enforce their recorded hashes:

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ed1286_restore_sources.py
```

A changed public HTML capture is an exact-replay blocker, not permission to substitute a book. A new experiment can instead use `ed1286_sources.py` to reserve new alias-audited works before plants. That live reservation intentionally need not choose these historical books.

For an independent later reproduction, copy the task scripts into a new task namespace/output directory, change only the historical clock/output roots, and refreeze code hashes and Stage 1 start before generating anything. Preserve this run's receipts. Within a fresh task output directory, retain the committed final protocol, sources, alias check, and Stage 0 card-count inputs, then use:

```
python -B scripts/ed1286_pilot.py freeze
python -B scripts/ed1286_pilot.py main
python -B scripts/ed1286_eye.py
python -B scripts/ed1286_replay.py
python -B scripts/ed1286_finish.py
```

Use the absolute interpreter above if `python` is not on PATH. `freeze` compiles the unchanged 1279 detector/oracle into the new ignored task root. `main` takes 10 plants/language/law plus 200 C0nd references/language, runs one 120-second maximum necessary-repair child per packet, and retains all missing/capped cases. It supplies only measured openings and detected windows to repair, not nominal windows, punctures, or projected-background truth. Oracle mode uses the exact 1279 S3 geometry and planted punctures. No Stage 2 run is allowed unless the frozen power rule passes; this historical run fails it.

`ed1286_stage0.py` independently checks the full-card algebra and repeats the counts without Eye agreement comparisons. It recreates the initial historical protocol; retain the final seed-amended `PROTOCOL.json` when reproducing the final cohort. Full repair alternatives are read-only inputs pinned in `ROBUSTNESS_INPUTS.json`: all 940 S3 sets and the complete 6,216-set U `RESULT.json`, not the old capped 5,000-set summary. A new machine needs those public repair receipts or must regenerate their enumeration using the unchanged 1267 pipeline. No long job was launched here.

The final and uncredited bulk file hashes are split across `BULK_FINAL.json`, `BULK_SEED_OVERLAP.json`, and `BULK_OTHER.json`; `BULK_MANIFEST.json` gives their totals. Temporary/cache files are excluded. Selected Eye pair/card/arrow details are in `EYE_PAIRS.csv`; every branch scalar remains ignored with a committed bulk hash.
