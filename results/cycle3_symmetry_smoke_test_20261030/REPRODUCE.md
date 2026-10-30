# Exact scoped commands

Python is `/Users/vycdev/eyeloop/venv/bin/python` on this machine; the short `python`
command was absent from the tool shell PATH. Python-SAT is 1.9.dev17 with
CaDiCaL195. No installation or download was needed. All numerical pool environment
variables are set to one before importing any numerical or solver package. The
idle parent supervises one computational child, serially. No other process is
inspected or changed. An attempt to lower this process's own priority with
`os.nice(5)` was denied by the sandbox and is caught and documented.

The original commands were:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/experiment.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/experiment.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/finalize_pilot.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/experiment.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/verify_completion.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/check_delivery.py
```

The pilot command finishes all six searches and seals them, then intentionally
retains the historical exception caused by rebuilding supplied-key control counts
as a free solve. `finalize_pilot.py` checks the sealed supplied controls with their
26 key-pin unit clauses, tests the corrected route on a separate development
plant, rejects rehashed bad counts, and finishes the unchanged scheduling gate.
It never repeats or selects among pilot searches. The original frozen code is
preserved, including that bookkeeping defect. See `PILOT_FINALIZER_FIX.json`.

Do not rerun in the original directory: receipts and generated artifacts are
historical outputs. To regenerate, copy the four frozen source files and the two
new audit helpers to an empty task directory under this task's ignored generated/
area, preserving the sibling historical path expected by `freeze()`. Use a fresh
in-memory START and execute the stages as shown by `reproduce.py`. The driver
creates the disposable directory itself and prints it. A full replay may take up
to 16×300 main seconds plus the excluded pilot; no larger scale is attempted.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/cycle3_symmetry_smoke_test_20261030/reproduce.py
```

Each free solver opens only `solver/packet_<seed>.json`, whose schema is exactly
`n,reads,shuffle,words,cipher`. Generator answers are in the separate sibling
`evaluator/` directory. Only the explicitly supplied-key control receives a key
through a separate parameter. Main packet generation completes before search;
all sixteen outputs/statuses are sealed before the independent audit and exact
key grading. This is process-scoped input separation, not a claim that the root
executor could not access the evaluator directory.

CNFs and packets are retained only in ignored generated/ storage. No proof or
executable is generated. `GENERATED_MANIFEST.json` records exact sizes and SHA-256
hashes. Packet bytes, scientific CNFs, the exhaustive physical fibers, orbit
representatives and summary formulas are deterministic. Timed SAT search need
not repeat the same witness or wall time; every replacement witness must pass
`physical_audit.py`. `verify_completion.py` reconstructs each of the sixteen
DIMACS byte streams and the full numerical report. No larger UNSAT is certified;
the empty tiny fibers are certified by complete physical-key enumeration.
