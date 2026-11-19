# Reproduce AGESCHED

Use the lane 1 checkout, the local Python 3.12 virtual environment and the pinned Mac 1393 build. The protocol lists the revealed step 1436 practice inputs, frozen tables and unchanged C1 grading settings. Bulk outputs go to `generated/as1441`. The native patch uses Clang C++17 and Apple CommonCrypto, and the watchdog uses macOS awake time and RSS.

Start from a clean run directory in a separate checkout so the published receipts stay intact. Use the step 1436 practice assets and packets at the same relative paths. The launcher checks the installed bytes against the prior freeze.

```sh
as1441_python=/Users/vycdev/eyeloop/venv/bin/python
"$as1441_python" -B scripts/as1441_run.py replay
"$as1441_python" -B scripts/as1441_run.py build
"$as1441_python" -B scripts/as1441_run.py toy
"$as1441_python" -B scripts/as1441_run.py controls
"$as1441_python" -B scripts/as1441_run.py freeze
```

Publish the new replication freeze before running the pilot. The original freeze is `PROTOCOL.json` in this directory. Runtime receipt hashes and wall-clock expansion counts can differ when run again. The engine accepts `--schedule OFF|AGE|LDS|RANDOM` after its packet and output arguments. The published freeze records the fixed RANDOM seed, retained-frontier width and pilot comparison.

```sh
"$as1441_python" -B scripts/as1441_run.py pilot
"$as1441_python" -B scripts/as1441_run.py panel
"$as1441_python" -B scripts/as1441_run.py extend
"$as1441_python" -B scripts/as1441_close.py certificate-audit
"$as1441_python" -B scripts/as1441_close.py
```

The panel uses the existing independent physical replay and language selection code from step 1436. The audit verifies only matching certificate ordinals when it needs a witness omitted by native top-1,000 retention. Each child has a recorded awake cap, free disk before launch and sampled RSS.
