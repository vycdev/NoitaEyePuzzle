# Reproduce step 2024

Use macOS arm64, Apple clang 21 and the Python 3.12 puzzle environment. In an isolated replay checkout, move this step's compact receipts aside and use its ignored `generated/` directory for native builds, wires and transcripts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mp2024_run.py init
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mp2024_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mp2024_run.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mp2024_run.py audit
/Users/vycdev/eyeloop/venv/bin/python -B scripts/mp2024_run.py retain
```

The archived inputs are the named `en2`, `en11`, `fi1` and `fi2` synthetic packet and evaluator files under `results/spacedeck_2019_20261128/generated/stage2/`. Their pins are in step 2019's `STAGE2.json`. The supplied-key replay also uses the step 2000 English language table, whose pin is in step 2019's `STAGE0.json`. Step 2023's `RETAINED.json` pins the three reference executables. The native move search receives glyph and flag pairs through the end of each supplied prefix. Archived move rows are supplied only to the separate candidate checks. Prefix placements for a complete move are witnesses, and the later deck solver would have to check the unconstrained tails.

Each pilot runs an all-size search plus separate searches at every size from 2 to 35. The probe selects a single supplied flag near each target depth, past the shared glyph openings. CPU timing can change how many branches the capped passes visit. The exhaustive toy move sets are deterministic. The ignored directory holds the raw output referenced by the committed pins.
