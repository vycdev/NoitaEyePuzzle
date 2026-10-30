# Reproduction

Run from repository root on a fresh owned `results/r63_depth_confusion_20261030/generated/` directory, sequentially, with one worker/thread and no Eye inputs. The three exact 644 main inputs are read from `/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/`; their committed hashes and sizes are in AUTHENTICATION.json. The source files and books for seed regeneration are copied read-only from the authenticated 644 closure and lane 1 `generated/public/` into this task's ignored storage. Their hashes are in GENERATED_MANIFEST.json and the historical 644 manifest. The replay uses the same 644 seeds, not new independent cases.

Set `export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1` and `P=/Users/vycdev/eyeloop/venv/bin/python`. The study uses Node `--single-threaded --v8-pool-size=1` for replay. Execute in this order; do not overwrite a historical generated directory:

```sh
mkdir -p results/r63_depth_confusion_20261030/generated/tmp
$P results/r63_depth_confusion_20261030/auth667.py
$P results/r63_depth_confusion_20261030/corners667.py
$P results/r63_depth_confusion_20261030/controls667.py
$P results/r63_depth_confusion_20261030/audit_run667.py
mkdir -p results/r63_depth_confusion_20261030/generated/replay_engine
cp results/r63_held_out_card_20261030/worker621.cjs results/r63_depth_confusion_20261030/generated/replay_engine/
cp -R results/r63_held_out_card_20261030/reused611 results/r63_depth_confusion_20261030/generated/replay_engine/
cp -R /Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/public results/r63_depth_confusion_20261030/generated/replay_engine/
cp results/r63_depth_confusion_20261030/generated/replay_jobs.json results/r63_depth_confusion_20261030/generated/replay_engine/jobs.json
$P results/r63_depth_confusion_20261030/replay667.py
$P results/r63_depth_confusion_20261030/harness667.py
$P results/r63_depth_confusion_20261030/pilot667.py
$P results/r63_depth_confusion_20261030/main667.py
$P results/r63_depth_confusion_20261030/brute_audit667.py
$P results/r63_depth_confusion_20261030/rebuild667.py
```

The original replay script's deadline is fixed to this run's 2026-10-30 13:31:28 UTC research cutoff; in a new run change **only** that deadline after setting a new clock and cap. Likewise pilot667.py uses the original 13:51:28 UTC hard deadline: change that clock-only constant for a fresh reproduction. `pilot_rebuild2` and `independent_empty_rebuild` must not already exist. To repeat the full original procedural history, see PILOT.json for the one fixture correction and one renderer correction and their reruns; SERIALIZED_CONTROLS.json documents the missing-row/no-corners rehearsal gap found and repaired after main; scripts contain their corrected final forms. Runtime values and wall clocks naturally differ. The complete pre-main pilot writer did not include the subsequently added cross-tab bootstrap intervals and aggregated calibration histograms, which do not change any depth score or threshold decision; the separate rebuild checks their final output.

`CONFUSION.json` gives full cells; `TABLES.md` gives compact rejection tables. `generated/vectors.json` contains per-target all-reference scores and the complete source-block universe. `rebuild667.py` independently regenerates all final numerical and Markdown outputs from that file; `brute_audit667.py` uses the authenticated rows and independently redoes one EN and one FI pooled target per cell, plus one per language cell. The audit checks all 16 H values independently, but does not independently recompute the structural floor values that also define corners. Do not interpret empirical p=0 as zero likelihood or bootstrap intervals as covering reference-population uncertainty.
