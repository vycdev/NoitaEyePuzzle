# Step223 reproduction

Work only in the lane2 repository and keep one active numerical worker.
Python is `/Users/vycdev/eyeloop/venv/bin/python` (the bare `python` command was absent from this tool shell). Python dependencies: numpy; the generator uses clang++ and the C++17 standard library. No package was installed.

The nine exact public-book paths/hashes are in BOOK_PINS.json, rooted at `/Users/vycdev/code/NoitaEyePuzzle`. No Eye inputs are needed. Historical212 source copies are in legacy212/; do not run their old main entry points, which contain historical paths and clocks. Only precheck223.py imports their pure functions.

All commands below are sequential, from the repository root:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p results/lm_complete_alternatives_v2_20261029/generated/tmp
export TMPDIR="$PWD/results/lm_complete_alternatives_v2_20261029/generated/tmp"
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/precheck223.py
clang++ -O3 -std=c++17 results/lm_complete_alternatives_v2_20261029/generator223.cpp -o results/lm_complete_alternatives_v2_20261029/generated/generator223
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/experiment223.py prepare
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/experiment223.py generator_pilot
```

Continue only if STAGE2_GENERATOR.json says passed=true:

```
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/experiment223.py power
```

Continue only if STAGE2_POWER.json also says passed=true:

```
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/experiment223.py margin
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/experiment223.py scaling
```

Close out every reached branch:

```
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/verify223.py
/Users/vycdev/eyeloop/venv/bin/python results/lm_complete_alternatives_v2_20261029/finalize223.py
```

A new run needs its own task directory and new START.json UTC/monotonic anchor; do not overwrite these frozen receipts. The recorded cap is12600 awake seconds and the final600 seconds are reserved for closeout. The executable and model arrays are ignored bulk and pinned by SEAL.json. Rebuilding on another compiler/platform may change executable hashes; preserve the old seal and explicitly document a reproduction seal.

Each case's input, output, full witnesses and counter trace are under generated/. A deterministic proposal-count replay uses the saved seed/purpose, target and raw proposal count as maxproposals; ignore native timing fields when comparing. Cross-platform C++ standard-library RNG concerns are avoided here by mt19937_64 outputs modulo fixed bounds. Time-capped cases have a hardware-dependent proposal count; the saved count makes their exact sampled path replayable.

The final report includes a post-result editorial pass with explicit precheck numbers, timing and verification totals. FINALIZER.json pins the original frozen rendering; FINAL_OUTPUT_SEAL.json pins the delivered editorial report. No analytical setting, case or metric changed. REPORT_TABLE_REHEARSAL.json records the saved-case row rendering check before that final seal. Own initial bytecode caches were preserved under generated/bytecode_cache/ at closeout.
