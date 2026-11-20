# Reproduce AGREE38

Run from a separate macOS checkout with its own `main` branch and reproduction remote. Use the Python, python-sat and NumPy versions recorded by the [1497 freeze](../hybrid38_1497_20261120/FREEZE.json). Create a lane-local `START.json` using the recorded fields and a fresh `time.clock_gettime(time.CLOCK_UPTIME_RAW)` sample. Apply the four-hour cap, a two-worker maximum, 4 GiB per solver child and a 6 GiB disk floor. Create `generated/ag1502/.gitignore` containing `*`.

The archived pool list and each verified input digest are in [STAGE0.json](STAGE0.json). The old 3/8 pools and the old 2/5 pools have their original budgets. Use the 1497 panel hashes and H14 pilot from [DEV_INPUTS.json](DEV_INPUTS.json). The driver verifies all frozen files and publishes its freeze before starting either arm. Keep archived outputs read-only. Adjust archival checkout locations in a reproduction copy only if necessary.

```sh
~/eyeloop/venv/bin/python -B scripts/ag1502_run.py freeze
~/eyeloop/venv/bin/python -B scripts/ag1502_run.py replay1497
~/eyeloop/venv/bin/python -B scripts/ag1502_run.py dev
```

The fresh commands require a development pass. Place the four verified public book descriptors in `generated/ag1502/fresh_candidates.json` under `books`. Use the fields from `pf1474_panel.book_metadata` plus first-publication year and bibliography for Finnish. The plan and seal are published in order. For replay of a completed panel, use its committed plan and revealed seeds. For an unopened handoff, retain the evaluator seed file with mode 000 through fresh output publication and use a fresh lane-local awake clock.

```sh
~/eyeloop/venv/bin/python -B scripts/ag1502_fresh.py begin
~/eyeloop/venv/bin/python -B scripts/ag1502_fresh.py prepare
~/eyeloop/venv/bin/python -B scripts/ag1502_fresh.py seal
~/eyeloop/venv/bin/python -B scripts/ag1502_fresh.py solve
~/eyeloop/venv/bin/python -B scripts/ag1502_fresh.py grade
```

Timed pool sizes and memory can vary. The bulk manifest indexes the archived-by-hash material from this run. Synthetic packet selection and exact legal re-encryption can be reproduced from those files.
