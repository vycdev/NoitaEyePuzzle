# Reproduce UNION30_25

Run from the repository root on macOS with the pinned Python, python-sat and NumPy versions in [FREEZE.json](FREEZE.json). Use `/Users/vycdev/eyeloop/venv/bin/python -B` for Python commands. `CONTROL_INPUTS.json` records exact archive and score table digests. The two engines use the pinned step-1493 root exporter and four score tables listed there.

The 1487 development inputs and keys came from `generated/ds1484/{inputs,answers}/dev30_{en0,fi1}.json` in the lane-3 checkout. Its `results/eagersuffix30_1487_20261120/generated/` holds the two development certificate files and the four opened gate packets and answers. The controller verifies the original archive digests before use. Root packets are rebuilt with exactly the first 39, 41, 47, 40, 54, 49, 47, 48 and 45 reads supplied. The development shuffle seed is 1501. The toy and legal-row checks reuse the named seeded generators in the pinned step-1493 and step-1487 checks.

The controller records measured awake time against `START.json`. For a new run, use a disposable checkout and a fresh copy of the ignored work directory. Initialize a local start receipt with the current UTC time, `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, `hard_seconds=12600`, `stage0_seconds=3000` and the free byte count. Preserve the original committed receipts.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/u3025_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/u3025_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/u3025_run.py pilot
```

The freeze command publishes the prespecified protocol. Run it only in an authorized experiment. The pilot runs both engines for up to 600 awake seconds per case. Continue with `scripts/u3025_run.py dev` under the pinned interpreter only after a `GO` checkpoint. The controller publishes the Stage 2 outputs and C1 decisions before loading the four opened answers for evaluation. Replaying existing receipts does not require restarting the timer or launching a solver.

Search duration includes startup, so model counts near the cap can vary with machine load. `BULK_MANIFEST.json` pins the original generated artifacts. The compact seals record the original outputs, timings, decisions and watchdog eligibility.
