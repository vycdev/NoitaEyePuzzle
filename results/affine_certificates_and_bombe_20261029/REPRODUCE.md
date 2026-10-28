# Reproduce the affine certificates and synthetic bombe

Run in an isolated checkout with Python3.12, OR-Tools9.15, numpy, clang++17 and Node. No installation or network access was needed. Set `NOITA_DATA_ROOT` to the repository containing the nine public book files named in B_SOURCES.json. Do not substitute an Eye ciphertext, a private fixture, or a historical answer. The only scientific Eye input for Part A is the committed 18-map MAPS.json; Part B is synthetic only.

Use a NEW ignored output directory for a replay. The controller refuses to overwrite the initial protocol; other commands write output files, so never point a replay at committed production receipts. Set NOITA_BOMBE_START_UTC to the replay start and charge all work against the four-hour cap. Original start was2026-10-28T22:19:18+00:00. Times depend on machine/scheduling.

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export UV_THREADPOOL_SIZE=1 NODE_OPTIONS=--v8-pool-size=1
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export NOITA_BOMBE_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
export NOITA_BOMBE_OUT=results/affine_certificates_and_bombe_20261029/generated/replay
mkdir -p "$NOITA_BOMBE_OUT/generated/tmp"
export TMPDIR="$PWD/$NOITA_BOMBE_OUT/generated/tmp"
export TMP="$TMPDIR" TEMP="$TMPDIR" PIP_CACHE_DIR="$TMPDIR/cache"
python scripts/affine_bombe_20261029.py freeze
clang++ -O3 -std=c++17 scripts/affine_certificates_20261029.cpp -o "$NOITA_BOMBE_OUT/generated/affine_scan"
clang++ -O3 -std=c++17 scripts/bombe_20261029.cpp -o "$NOITA_BOMBE_OUT/generated/bombe"
python scripts/affine_certificates_run_20261029.py pilot
python scripts/affine_certificates_run_20261029.py eye
```

Part A enumerates words through length6 in increasing length and oriented-ID order. Oriented IDs2i and2i+1 mean M_i and its inverse. Words act LEFT TO RIGHT. Every reported action is independently recomposed in Python. A certificate is an exact necessary-condition obstruction, not a fitted key. The hypergraph maximum is exhaustive over all262144 subsets. Affine and dihedral maxima trigger60-second CP-SAT calls on the selected subset, with phi(0)=0,phi(1)=1. UNKNOWN never means UNSAT. With the corrected source, no ordering audit is needed in a clean replay. The historical A_ORDER_AUDIT.json preserves the original squared-word scheduling issue and its deterministic replay; the three named verdicts and maxima did not change.

The C++ engine accepts a text packet: `alphabet_size body_count law_id`, then each ciphertext row as `length cards...`, then number of guesses, then every guess's nine prefixes as `length letters...`. law_id0 is anchor_site;1 is cycle83_swap1_100. The output is one JSON row/guess. Status REJECTED has a trace of stable rule IDs; NOT_REFUTED is undecided. It never decodes or searches suffix letters. Never supply actual-input packets to this engine under this task's authorization.

```sh
python scripts/bombe_data_20261029.py pilot
python scripts/bombe_run_20261029.py run pilot
python scripts/bombe_run_20261029.py old
python scripts/bombe_data_20261029.py benchmark
python scripts/bombe_run_20261029.py run benchmark
python scripts/bombe_run_20261029.py six benchmark 20
python scripts/bombe_data_20261029.py swap
python scripts/bombe_run_20261029.py run swap
python scripts/bombe_run_20261029.py six swap 20
python scripts/bombe_data_20261029.py long
python scripts/bombe_run_20261029.py run long
python scripts/bombe_input_audit_20261029.py
python scripts/bombe_diagnostics_20261029.py audit benchmark
python scripts/bombe_diagnostics_20261029.py aggregate
python scripts/bombe_diagnostics_20261029.py example
```

The pilot has16plants, four prefix levels,64true and8064wrong cribs. The old solver comparison has208fresh fixed-true-key checks at13prefix lengths. Main benchmark has128fresh plants,128true and10368wrong cribs/level,3456per wrong kind. True cases are not repeated to inflate their count. Natural wrong guesses are unedited, exact opening-tree corpus windows from a different book of the same language. Mutation and random guesses preserve the opening tree, so reset conflicts are not used to inflate power. Natural roots are finite and reused; source-conditioned rates are not universal population estimates. The optional swap-law test has32fresh plants and2112wrong guesses/level.

Single-worker latency includes menu construction, propagation, trace construction and trail undo, excluding input parsing and output writing. Six-worker throughput repeats each input guess20times to obtain a stable batch measurement and includes child launch, parsing, output writing and waiting; these repetitions do not increase the number of independent validation cases. Run six-worker phases alone. There are at most six single-thread native computational workers, each requests macOS background QoS; The sole Python controller directly launches at most six native children and blocks on their completion; no wrapper worker processes or worker threads are used. Every rejection is checked in Python in the single-worker phase. All generated packets, texts, keys, traces, binaries and caches remain under ignored generated/, pinned in GENERATED_MANIFEST.json.

Finally run `python scripts/affine_bombe_report_20261029.py`, `python scripts/affine_bombe_closeout_20261029.py manifest`, and `python scripts/affine_bombe_closeout_20261029.py checks`, then build the research map, run its Node test, stage only compact sources/receipts/report/ledger/map, and run `python scripts/check_artifact_budget.py`. Preserve AGENTS.md and all earlier scientific sources/receipts. No recovery gate credit, engine-on-Eye run or decode follows from this test.

The original run preserves two generator corrections. B_LONG_CORRECTION.json bounds requested200-character nodes by each actual body length, with192earlier input files identical. B_TREE_CORRECTION.json preserves the initial two sibling-fork collision guesses and measurements; the corrected generator consumes the same RNG draw and repairs only a colliding new sibling value. All other inputs and every planted key/source packet replay identically. The final report uses the corrected main benchmark and repeated independent checks/timings; do not rerun the historical preservation/correction script on a clean replay.
