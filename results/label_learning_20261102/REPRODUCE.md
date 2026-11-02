# Reproduction

Use the committed final source files, not the archived construction transforms in generated/build_history. Python dependencies: numpy (source generation) and python-sat1.9.dev17 (CaDiCaL195 IPASIR-UP); clang++17. No package installation was required. All solvers use one thread, and the async controller runs at most two solver children. Public corpus/source inputs and inherited synthetic plants are enumerated in PROTOCOL.md; HISTORICAL_PINS.json pins the files used. Bulk packet/output/seal hashes are in GENERATED_MANIFEST.json. No raw Eye data or private fixture is needed.

From the repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/label_learning_20261102/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/label_learning_20261102/generated/cache"
clang++ -O3 -std=c++17 results/label_learning_20261102/LU3.cpp -o results/label_learning_20261102/generated/LU3
clang++ -O3 -std=c++17 -dynamiclib results/label_learning_20261102/native890.cpp -o results/label_learning_20261102/generated/native890.dylib
```

Historical task clocks in common890.py are deliberate preserved receipts. A new complete rerun must use a new task-local output directory and a new start time, rather than overwriting historical results. In that copy, run controls890.py, then run890.py pilot, then (only if the pilot passes) run890.py curve and run890.py refute. Use /Users/vycdev/eyeloop/venv/bin/python explicitly; `python` was not on the command tool's default PATH. Source draws use fixed seeds in FREEZE.json and only happen after the pilot. The two solvers read only each exported packet, not its planted answer. This is process input separation and output sealing, not a claim of operating-system-enforced answer blinding.

The independent recount can be run against retained bulk without searching or fitting any inputs:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/label_learning_20261102/recount890.py
```

To replay a single CaDiCaL packet in an isolated task copy:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/label_learning_20261102/CDCL890.py PACKET.json OUTPUT.json 240 0
```

LU3 accepts its saved whitespace packet and an output filename. Enumeration flag1 lists all complete initial label permutations, including unused labels. Its model-blocking clauses and clauses derived under those exclusions are valid for the residual enumeration problem; benchmark search has no model blocks. Tiny catalogues are checked against a separate exhaustive dictionary decoder and physically re-encrypted.

CaDiCaL's `learned_clauses` counts unique root-certified external conflict/reason clauses requested by the native solver plus any complete-proposal prefix clauses. It is not a count of CaDiCaL's internal resolution clauses; python-sat exposes internal conflicts, decisions and restarts, but not the internal learned-clause size distribution. External clause sizes include the inferred literal. LU3 counts certified decision nogoods, excludes enumeration model blocks, and records full clause/jump histograms. CaDiCaL backjump figures count observed decision-level reductions through IPASIR-UP, including restart reductions; LU3 figures are explicit conflict backjumps. Native internal clause generation remains an instrumentation limit.
