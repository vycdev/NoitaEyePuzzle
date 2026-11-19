# Reproduce FRONTSTRIDE

Use an isolated study copy with the archived opened 1460 synthetic packets, layout-specific native runtimes and legal keys. The required hashes are in [PINS.json](PINS.json). Keep the historical adapters, tables, inputs and receipts in place. The working directories for this step are `generated/fs1467/` and `results/frontstride_1467_20261119/`.

The run used the Apple Silicon Mac build, Apple clang++, the Python 3.12 project virtual environment and the frozen C1 implementation. The child guard uses Darwin's awake clock and a 4 GiB memory watchdog. Keep the run at two solver children. For a new timed reproduction, initialize a new start receipt from that copy's current awake clock before launching any child. Retain the original start and receipts in the archive.

```sh
mkdir -p generated/fs1467 results/frontstride_1467_20261119
printf '*\n' > generated/fs1467/.gitignore
~/eyeloop/venv/bin/python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from fs1467_run import OUT, awake, guard, write
write(OUT/"START.json", dict(utc=guard.utc(), awake_clock=awake(),
                            clock="CLOCK_UPTIME_RAW", time_limit_awake_seconds=12600,
                            lane=1, step=1467))
write(OUT/"SPLIT_RULE.json", dict(primary="More of the 578 unknown letters remained unread.",
                                 tie="Favor observed beam eviction."))
PY
~/eyeloop/venv/bin/python -B scripts/fs1467_run.py stage0
~/eyeloop/venv/bin/python -B scripts/fs1467_trace.py stage1
~/eyeloop/venv/bin/python -B scripts/fs1467_trial.py stage2
~/eyeloop/venv/bin/python -B scripts/fs1467_trial.py stage3
```

Check each stage receipt before proceeding. The compiled observer writes an answer-free decision stream. The offline verifier then reads the opened answer to reconstruct and check the compatible path. The native expansion cost and the resulting counts at fixed limits depend on shared machine load. The deterministic input parity, certificate bytes and exhaustive seven-card comparisons are independently checkable. The toy seed is 1467007. Each opened packet retains its archived key and search seeds.
