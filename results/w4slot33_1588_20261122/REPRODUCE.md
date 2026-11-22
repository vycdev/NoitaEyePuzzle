# Reproduce W4SLOT33

Use the frozen source in FREEZE.json, the pinned Python environment, and the 12 open synthetic practice cases listed in STAGE0.json. The step 1584 bundle identifies the generator and open master for sizes 33–83. The 29-card inputs come from the step 1581 open development pilot indexed by the step 1584 receipts. The step 1586 seed-a snapshot is needed only for the Stage 0 replay.

On a fresh trial, make the run directories under `generated/sl1588` and the receipt directory. Measure disk and the page size, free pages and inactive pages with `df -k .` and `vm_stat`. Pair `date -u` with Python's `time.clock_gettime(time.CLOCK_UPTIME_RAW)` at the start. Pass those readings to `scripts/sl1588_pins.py` in this order: UTC ISO datetime, awake seconds, disk free bytes, page bytes, free pages, inactive pages. Use the pinned interpreter with `-B` for each script.

Record the Stage 1 start in `STAGE1_START.json` with the current awake reading as `start_awake`. Run `scripts/sl1588_run.py validate` for the toys, keyed checks and counts. Commit PLAN.md with the validated implementation before using `scripts/sl1588_run.py ladder` for the bounded searches and scaling loads. The controller applies the awake and memory limits around every solver child. The table in PLAN.md gives the order and budgets.

RUN receipts include formula counts, CPU times, peak RSS and the last available decision counters. Their output hashes identify the original attempts. Runtime-derived fields and snapshot hashes can differ on replay. RETENTION.json lists the certificate snapshots preserved for physical replay.
