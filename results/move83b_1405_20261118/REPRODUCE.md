# Replay MOVE83B

Run from the lane 3 repository root on macOS arm64 with clang++ and the Python 3.12 venv. The experiment checks the byte sizes and SHA-256 hashes in [PINS.json](PINS.json) against the existing step 1401 handoff, including its two exposed synthetic plants and score tables. Choose a new replay tag. Generated files and receipts from this replay go under `generated/mb1405/replays/<tag>/`.

```sh
export MB1405_REPLAY=replay1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mb1405_run.py 0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mb1405_trace.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mb1405_ladder.py 2 3 4
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mb1405_close.py 5 close
```

[VARIANT.json](VARIANT.json) gives the decision and propagation rules committed before the solver build. [BUILD.json](BUILD.json) pins the resulting solver. Branch replays compare fixed record counts. The diagnostic observer adds truth annotations to decision-identical copies of the historical prefixes and never passes the key to any ranking or filtering rule. The native search caps use `CLOCK_UPTIME_RAW`. Wall-load variation can change how many nodes complete under a time cap.

The supervisor checks free disk before launching each child and reaps it before launching the next. Per-run `.seal` files pin inputs and outputs before the Python referee checks the law, the supplied information, the character counts and the independent physical re-encryption. [BULK_MANIFEST.json](BULK_MANIFEST.json) lists generated files and hashes.
