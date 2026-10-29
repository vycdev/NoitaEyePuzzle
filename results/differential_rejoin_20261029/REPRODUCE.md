# Reproduce step104

The original run started2026-10-29T12:22:15Z, with a12600-second cap including closeout. PROTOCOL.json was sealed before any plant; PROTOCOL.sha256 authenticates its original bytes. Preserve delivered protocols, all historical receipts and bulk manifests. Never run these exclusive-create stages over this delivered output directory. Use a new authorized replay checkout/output journal. In that copy only, re-anchor the protocol's start_utc/freeze_utc and CLOCK.jsonl before any draw, recompute its metadata-only protocol SHA, and record both original and replay hashes. All scientific fields, seeds, source/code pins, thresholds and6-second fit caps must stay identical. The original freeze.py now refuses to replace an existing freeze. A later replay must not pretend the original UTC start is its new start.

Python3.12, NumPy, Node, clang++ and the existing owner venv suffice. No installation, external download or target input is needed. All9 public books are pinned individually in PROTOCOL.json; they are read only under `/Users/vycdev/code/NoitaEyePuzzle`. Historical factory/source imports in this clone and the step82 codec in lane1 must match PROVENANCE.json. Step98's independent Python encoder is read only from lane2. If paths are relocated, document the relocation and preserve the bytes; never write to another executor's clone.

From the replay repository root, with the task code already present:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p results/differential_rejoin_20261029/generated/tmp
export TMPDIR="$PWD/results/differential_rejoin_20261029/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/differential_rejoin_20261029/generated/cache"
node --single-threaded --v8-pool-size=1 results/differential_rejoin_20261029/verify.cjs verify
clang++ -O3 -std=c++17 results/differential_rejoin_20261029/tiny.cpp -o results/differential_rejoin_20261029/generated/tiny
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/tiny_run.py
clang++ -O3 -std=c++17 results/differential_rejoin_20261029/solver.cpp -o results/differential_rejoin_20261029/generated/solver
node --single-threaded --v8-pool-size=1 results/differential_rejoin_20261029/verify.cjs plants
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/validate_basic.py
clang++ -O2 -std=c++17 results/differential_rejoin_20261029/rng_check.cpp -o results/differential_rejoin_20261029/generated/rng_check
node --single-threaded --v8-pool-size=1 results/differential_rejoin_20261029/rng_check.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/summarize_stage12.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/pilot_run.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/equivalence_audit.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/validate_final.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/posthoc_baseline.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/deliver.py report
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_rejoin_20261029/deliver.py package
```

Only proceed beyond Stage1 if all3designs have1000/1000 exact pattern pairs and zero doubles. The driver automatically executes the two-plant K futility gate first, and skips all remaining fits if both fail. Never bypass that decision. A complete primary run has480fits:8plants×3modes×(real+19nulls). One awaited C++ worker runs per fit; no multithreading or detached helpers. The original independent validation briefly overlapped that worker, using at most2 active workers in total. The driver supplies no true key or held-out return label to the solver and seals every output before test/true-key grading.

All random namespaces descend from104000000, disjoint from prior steps. Stage1 plaintext RNG is MT19937_64, seeded from the first64bits of SHA256(JSON `[104000000,stage,trial,stream]`); RNG_CHECK compares2560draws to C++'s independent standard implementation. Historical source/key factories receive the original distinct104million trial IDs and retain their original internal RNG. Tiny cells use the same SHA namespace and C++ MT19937_64. Split, null and initialization streams use Python Random with the corresponding first64-bit digest. The input packet to each fit records its exact seed. The original allocator selected4English windows from1400 and4Finnish windows from11940; this is a two-book plant prior, with all9books available and each plant's own book excluded from its model.

Stage1 plants and tiny exact counts reproduce deterministically, apart from clock/timing metadata. Full-size search is time-limited, so proposal counts, fitted models and AUCs can vary with machine load despite identical seeds; retain the original sealed receipts as the evidence for the original reading. No repeated fit or best-of-reruns selection is authorized by this recipe. Eight tiny cells remain UNKNOWN: four have analytic priors above100million and four reach the conservative combined100million-state cap, including action tuples, hidden-letter recursion, domain candidates and permutation-product candidates. The initial counter omitted recursion nodes; its entire uncredited attempt is preserved under generated/uncapped_tiny_attempt/. They are never treated as zero information or as complete counts.

The initial xorshift verification attempt was uncredited and all its data/receipt bytes are preserved under generated/initial_*. It is excluded from the scientific reproduction sequence. DEVIATIONS.json records the correction and the scope of initial filename discovery and compiler temp settings. The posthoc baseline script was written after early K results and runs only after PILOT.json exists; its equality/lag diagnostics cannot change the frozen reading.

The manifest pins all owned ignored bulk outputs, including inputs, seals' output files, compiled executables and the uncredited attempt. Empty caches/temp directories need no byte reproduction. Do not commit generated/ contents. Keep STAGE_D_DRAFT.md sealed and unexecuted: partial return/action information does not satisfy the98%+proven-equivalence plaintext recovery gate. Do not read Eye arrays, run historical eye/scorer commands, search scratch, invoke run_all.py, build the shared research map, or edit the lane1 ledgers. Stage only task-owned files and the requested note/pending file, then run `python -B scripts/check_artifact_budget.py` before commit/push.

EQUIVALENCE_METRIC_ADDENDUM.json records the semantic completion of the requested grading: E/U permit a single global alphabet permutation as well as a common ring rotation; K fixes names. EQUIVALENCE_AUDIT.json uses Hungarian matching, preserves the original ring-only PILOT under generated/, and changes no prediction or frozen reading. Its unnamed-action overlap is not named plaintext recovery.
