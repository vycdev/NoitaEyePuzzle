# Reproduction

Use the exact authenticated 661 archive at `/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/`, mounted read-only. Run from the repository root with a fresh, empty task-owned `results/repeat_passage_length_shape_v2_20261030/generated/` directory; each factory path must not already exist. The initial interrupted and exposed first-full and second-full files in the manifest are chronology artifacts rather than inputs to the final rerun. Python is `/Users/vycdev/eyeloop/venv/bin/python`; no producer counter/report is imported by the final audit. The isolated slow routines derive from the pinned independent 611 audit, and the Python reference physical codec remains the pinned independent 599 verifier for pilot comparison.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
clang++ -O3 -std=c++17 -dynamiclib results/repeat_passage_length_shape_v2_20261030/codec720.cpp -o results/repeat_passage_length_shape_v2_20261030/generated/codec720.dylib
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/auth720.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/controls720.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/full_control720.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/full_mutants720.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/pilot720.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_length_shape_v2_20261030/census720.py
```

The scripts' clock and runtime-gate deadlines are deliberately fixed to the original run; a future reproduction must separately replace those administrative timestamps and record that modification. Do not change frozen statistic definitions, draws or source inputs. Node regeneration runs with `--single-threaded --v8-pool-size=1`, a task-local copied factory and the archived public books. The generated manifest lists retained generated files and their sizes and hashes, not raw Eye input. The receipt `PILOT_EXPOSED_FIRST.json` and validation/control fixes document the earlier runs and are not inputs to the final census.
