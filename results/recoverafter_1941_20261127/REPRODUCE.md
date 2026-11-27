# Replay step 1941

The frozen protocol and source pins are in [FREEZE.json](FREEZE.json). The original
run used Python 3.12.15, NumPy and the macOS Clang toolchain. Use a separate
disposable checkout to keep the original receipts intact. Retain the frozen
`STAGE0.json` byte for byte when replaying the simulator. The simulator itself
uses that receipt and four pinned public editions.

Set `start_awake` and `start_utc` in the disposable checkout's `START.json` to
the current macOS `CLOCK_UPTIME_RAW` and UTC values before starting. The frozen
checks require the protocol's Git commit to be present on `origin/main`. The
controller restores the prose if needed and verifies both raw and normalized
hashes. It writes its own binary and normalized text under `generated/`.

```sh
mkdir -p results/recoverafter_1941_20261127/generated
export TMPDIR="$PWD/results/recoverafter_1941_20261127/generated"
export XDG_CACHE_HOME="$TMPDIR"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/ra1941_run.py pilot
~/eyeloop/venv/bin/python -B scripts/ra1941_run.py main
~/eyeloop/venv/bin/python -B scripts/ra1941_verify.py
```

The original seeds, byte counts and SHA-256 values for the binary records are
in [STAGE1.json](STAGE1.json) and [STAGE2.json](STAGE2.json). Each little-endian
record has 24 unsigned 32-bit fields, with eight E1/W1 masks, eight triple
masks, four profile counts and four side-chart counts. Run the intake script
separately to reproduce the 36-pair tally, the historical generator checks and
the small unequal-deck witness.

```sh
~/eyeloop/venv/bin/python -B scripts/ra1941_intake.py
```

## Opened separator ladder

The reader and holdout inputs were frozen under
[PRACTICE_FREEZE.json](PRACTICE_FREEZE.json). In the disposable checkout, use
the clock setup above and move the copied `PRACTICE_DRAWS.json` and
`LADDER_*.json` receipts aside so the controller regenerates the packets and
reruns every rung. The four fresh sources are restored by exact public URL and
hash. The capped search follows the same branch order. Its terminal counters
can vary with CPU measurement.

```sh
~/eyeloop/venv/bin/python -B scripts/ra1941_practice.py run
```

The toy checks rerun with `ra1941_practice.py toys` in a disposable checkout.
Separate this from replaying the frozen ladder, which pins the original toy
receipt. Generated packet, source and result hashes are in
[PRACTICE_DRAWS.json](PRACTICE_DRAWS.json) and [STAGE3.json](STAGE3.json).
