# Reproduce READERSOFF25B

Use the pinned macOS ARM64 interpreter and the step 1504 and 1498 archives referenced in the preflight. Keep bulk files in the ignored and dedicated generated/ro25b_1506 workspace. Restore the published receipts separately for comparison. CLOCK_UPTIME_RAW anchors the START receipt with a 14,400-second cap.

    ~/eyeloop/venv/bin/python -B scripts/ro25b_preflight.py validate
    ~/eyeloop/venv/bin/python -B scripts/ro25b_run.py run
    ~/eyeloop/venv/bin/python -B scripts/ro25b_close.py

The run command publishes Git seals. Use the designated reproduction remote if replaying the whole experiment. Fresh source selection is seeded in the runner. The fresh evaluator seed is committed by hash and retained in its local directory for exact regeneration after a seal. Searches receive the solver packet, root and pinned scores through their input interface. The solver and evaluator run under the same macOS user. The closeout receipt pins the local bulk manifest with the archived child logs and snapshots.
