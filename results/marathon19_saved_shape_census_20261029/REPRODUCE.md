# Reproduction and chronology

The 2026-10-29 attempt exposed four embedded H-array lengths before freezing and physically tested one packet per stage/arm before its planned barrier. The user directed continuation. The detector and detailed-table supplements were sealed after the first historical score comparison. Preserve these chronology qualifications in any reuse.

Run from the repository root using the dedicated Python environment and one computational worker. Original command sequence after the initial inventory and physical samples:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/inventory.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/driver.py test
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/driver.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/driver.py main
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 results/marathon19_saved_shape_census_20261029/seed_replay.cjs
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/verify_seeds.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/supplement.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/shape_tables.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/validation_extra.py
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/reconstruct.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon19_saved_shape_census_20261029/aggregate_compare.py
```

The main and supplement commands overwrite this owned destination's generated data and timestamped seals, and require the authoritative lane-1 saved streams. The elapsed-time assertion uses the original run start and is intentionally not reset for a later replay. `seed_replay.cjs` writes its output only in this task's generated directory and uses the pinned public source books under NOITA_DATA_ROOT; its independent comparison to all 52 saved arm packets is performed by verify_seeds.py checking regenerated source, book, base key, arm key, ciphertext and guard trace. No historical driver or measurement counter was called. Numeric pools are set to one in driver.py; Node is single-threaded and the parent waits for the detector subprocess. No Eye or private fixture is used.

`NEW_SEAL.json` pins the 544 closed records and first tables. `SUPPLEMENT_SEAL.json` pins reconstructed H and embedded-field values. `DETAILED_TABLES_SEAL.json` pins the later mask/interval tables. `MANIFEST.json` records sizes and hashes for compact receipts and ignored bulk, including per-packet/pair records, all 64 lags, five bins, d=24 and dropped masks, and complete run histograms. The independently coded aggregator in `reconstruct.py` compares both complete table structures against the closed records; it does not redo physical decoding. The historical comparisons enumerate every shared score field and every embedded H/values field and report no mismatches under the declared tolerance.
