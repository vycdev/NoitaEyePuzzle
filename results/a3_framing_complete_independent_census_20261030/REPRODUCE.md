# Rebuild, synthetic inputs only

From the repository root, using one numerical worker:

```sh
mkdir -p results/a3_framing_complete_independent_census_20261030/generated/replay
cp results/a3_framing_complete_independent_census_20261030/{census.py,run.py} results/a3_framing_complete_independent_census_20261030/generated/replay/
PYTHONPYCACHEPREFIX="$PWD/results/a3_framing_complete_independent_census_20261030/generated/pycache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/a3_framing_complete_independent_census_20261030/generated/replay/run.py
```

The rebuilt `generated/replay/SEALED_CENSUS.json` and `generated/replay/generated/empty_rebuild/census.json` match the sealed numerical hash in `SEAL.json`; timestamps and elapsed times in the replay's separate checkpoint files naturally differ. The complete assignment set and pilot report are under `generated/replay/generated/`. `MANIFEST.json` records the original ignored bulk files and sizes. To repeat the historical comparison after the rebuilt seal, copy the rebuilt `SEALED_CENSUS.json` to this results directory and run `compare_402.py`; this reads only the two specified 402 receipts, and only its `FRAMING_CONTROL.json` is parsed. This replay reproduces calculations, not the original chronological separation from historical access.

To repeat the corrective rehearsal, pilot, census, empty rebuild, and post-seal historical comparison with the original frozen seed schedule, run one worker from the repository root:

```sh
PYTHONPYCACHEPREFIX="$PWD/results/a3_framing_complete_independent_census_20261030/generated/pycache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/a3_framing_complete_independent_census_20261030/continuation486.py
```

The run overwrites its own `continuation486_receipts` timestamps and ignored `generated/continuation486` files; numeric census hashes are deterministic. It reads the 402 framing receipt and theory only after its own seal and rebuild. Neither this command nor the corrective run can undo earlier access to the historical receipt; the original independent seal predated that access.
