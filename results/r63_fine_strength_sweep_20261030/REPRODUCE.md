# Reproduction

Use a clean checkout, Python `/Users/vycdev/eyeloop/venv/bin/python`, Node, NumPy, and one numerical thread. The original start was 2026-10-30T10:20:35Z. For a later reproduction, change only the START clock literal in a clean copy of `run651.py`; the committed `INSTRUMENT_FREEZE.json` pins the historical version. Set `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, and keep `TMPDIR` and caches under this task's generated directory. The authentication script expects the named prior physical inputs in the lane-1 checkout and verifies their hashes; it copies only receipt-named files.

Starting with an empty task `generated/` directory, authenticate and install the task's own scripts into the copied closure:

```sh
mkdir -p results/r63_fine_strength_sweep_20261030/generated
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/authenticate.py
cp results/r63_fine_strength_sweep_20261030/worker651.cjs results/r63_fine_strength_sweep_20261030/generated/closure/worker621.cjs
cp results/r63_fine_strength_sweep_20261030/{produce651,source_audit651,mechanical651,discovery_fixture651}.cjs results/r63_fine_strength_sweep_20261030/generated/closure/
node --single-threaded --v8-pool-size=1 results/r63_fine_strength_sweep_20261030/generated/closure/mechanical651.cjs results/r63_fine_strength_sweep_20261030/MECHANICAL_REPRO.json
node --single-threaded --v8-pool-size=1 results/r63_fine_strength_sweep_20261030/generated/closure/discovery_fixture651.cjs results/r63_fine_strength_sweep_20261030/generated/discovery_fixtures.json
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/controls651.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/discovery_controls651.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/report_controls651.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/path_controls651.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/run651.py freeze
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/run651.py control
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/graph_controls651.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/replay651.py control
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/run651.py pilot
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/replay651.py pilot
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/run651.py main
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/replay651.py main
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/r63_fine_strength_sweep_20261030/rebuild651.py
```

Check the runtime gate before main as recorded in `RUNTIME_GATE.json`; the commands reproduce the fixed seeds and results but do not authorize bypassing that gate. The original attempted control and its fix, plus the interrupted unvectorized rehearsal, are documented separately. `GENERATED_MANIFEST.json` includes byte sizes and SHA-256 hashes of the original bulk, including those attempts. Some file timestamps and absolute I/O paths are environment-specific; the scientific packet/row and summary outputs are deterministic.
