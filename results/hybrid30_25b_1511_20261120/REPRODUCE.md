# Step 1511 reproduction

Use an Apple Silicon Mac and `/Users/vycdev/eyeloop/venv/bin/python`. Keep
step 1509's tracked freeze and original input manifest from `e11ebd12d`.
Put the exact step 1487 and 1501 assets at the paths in that manifest.
The commands open those clone inputs read-only. Stage 0 copies the
pinned scoring tables and root exporter from step 1509's local
generated directory into this step's generated directory.

For a new reproduction, create an ignored `generated/hy3025b_1511/` and
a result directory in a separate checkout. Initialize a new
`START.json` with the same fields and a new UTC start, awake clock
(`time.CLOCK_UPTIME_RAW`), available disk and 14,400-second deadline.
The scripts publish stage receipts as part of execution. Use a separate
publication target configured as `origin main` for a reproduction.

1. Run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/hy3025b_run.py`.
   It runs the frozen seven-card oracles, pinned and wrong-row controls,
   archive replay, then the two FI0 smoke searches if the controls pass.
2. After published admission, run
   `/Users/vycdev/eyeloop/venv/bin/python -B scripts/hy3025b_panel.py`.
   It uses the same engine and cutoff, seals newly generated pools, applies
   the unchanged C1 selector, seals decisions and replays their witnesses.
   The archived comparison uses the original step 1501 admission flags,
   elapsed-time cutoff and pool encounter order.
3. On a primary development pass, run
   `/Users/vycdev/eyeloop/venv/bin/python -B scripts/hy3025b_fresh.py`.
   It reserves and samples unused works with the pinned step 1509
   sampler. A fresh reconstruction uses new evaluator seeds. Exact replay
   uses the original seed commitments and the evaluator's saved seeds.

The timed receipts record each child command and the hash of its output,
RSS trace and log. Per-case seals preserve the last atomic snapshot if a
watchdog stopped the child. Search caps refer to awake time and count
only distinct plaintexts with a verified legal witness.
