# Replay step 1813

Use a separate clean checkout on macOS with Python 3.12, NumPy, SciPy and PySAT. Materialize the exact retained inputs and native reader from steps 1795, 1805, 1808 and 1811 using their manifests and reproduction instructions. The new runner copies the step 1811 assets to its own ignored directory. It verifies the archived receipts before running the supplied-key controls.

Keep the frozen rule and begin with blank run receipts and an empty step 1813 worker directory. Initialize `START.json` with the current UTC, the Mac's `time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`, and 14,400 as `hard_awake_seconds`. Record `shutil.disk_usage('.').free` before launching. Set numerical-library thread limits to one and use this checkout's ignored generated directory for temporary files and caches.

```sh
export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
python -B scripts/fs1813_run.py 0
PYTHONPATH=scripts python -B -c 'from fs1813_checks import check; print(check())'
python -B scripts/fs1813_run.py 1
python -B scripts/fs1813_joint.py
```

The practice round trip derives its seed from SHA-256 of `FREESITE5_1813/<generator label>`. Replays use the exact source and witness pins recorded in the prior receipts. The sites-withheld runner requires both corrected-site reads and loads the pinned step 1805 masked packets, bank lists and first-three proposal checkpoints. The shuffle comes from the step 1795 replay manifest. The fixed solver order uses the frozen CaDiCaL reader and sorted PySAT hitting sets. Per-call and total deadlines are recorded in the rules and case timings. Different CPU scheduling can change which capped calls produce evidence. Case outputs are sealed before the evaluator is loaded. The retention record lists the retained files and their hashes.
