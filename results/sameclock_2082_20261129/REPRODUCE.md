# Reproduce step 2082

Use Python 3.12 with python-sat in a disposable checkout. Preserve the published receipts. Restore the four public Gutenberg book files and the 20 archived step 2034 practice sheets at the paths and hashes in `PROTOCOL.json`. The anchored geometry and the historical aggregate counts are already in Git. The first stage reads these aggregate counts and practice sheets without loading Eye glyphs.

Set aside this step's original receipts and create a new `START.json` using their field names. Set both UTC samples to the current UTC time, `uptime_at_start` to `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, and keep the maximum awake time and stage budgets unchanged. Keep the original pinned code, run from the repository root, and use a single worker.

```sh
python -B scripts/sc2082k_run.py stage0
python -B scripts/sc2082k_run.py pilot
python -B scripts/sc2082k_run.py closeout_start
python -B scripts/sc2082k_run.py closeout
```

Use `PILOT_SHEETS.json` to compare the donor bundle hashes and the 120 score rows. The protocol records the book slices, source law and seeds. The cutoff and power results are reproducible apart from the timing fields. The published pilot failed at size 16. Reproduction ends at the same gate.
