# Reproduce step 1895

The UTC start and macOS awake-time anchor are in [the start receipt](us1895_START.json). [The freeze](us1895_FREEZE.json) was pushed as `7a5c1d1cd` before generating the ladder plants. It pins both public training texts, the code, the old toy frame and every ladder decision. The old geometry is read from the step-1893 toy freeze. The Eye arithmetic reads the step-1893 aggregate only.

Use an archival replay checkout with a new task clock and a local generated directory. Replaying the ladder requires the byte-identical freeze on `origin/main`. The short four-node oracle counts physical pairs independently. The ladder's off-grid oracle also compares each derived prefix set with a separate census and the final set with a brute-force physical decode. CPU ceilings may affect what exhausts during a replay.

```sh
mkdir -p results/uniscale_1895_20261127/generated
export TMPDIR="$PWD/results/uniscale_1895_20261127/generated"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/us1895_replay.py
~/eyeloop/venv/bin/python -B scripts/us1895_diagnose.py 16
~/eyeloop/venv/bin/python -B scripts/us1895_ladder.py run
~/eyeloop/venv/bin/python -B scripts/us1895_eye.py
```

The original diagnosis discarded its census table when underflowed naming weights reached the entropy calculation. The fixed script omits zero weights. The 16-second recovery mode prioritizes full endpoints and skips the posterior-entropy survey. Its receipt retains every recovered class and the maximal orbit discount. The default diagnosis command is the full diagnostic for a separate run with a fresh CPU allocation. A guard-invalid pair can also be a renaming or a different pattern, so the overlapping guard counts are carried separately. The same-text census includes the true physical key, while the competing count subtracts it.
