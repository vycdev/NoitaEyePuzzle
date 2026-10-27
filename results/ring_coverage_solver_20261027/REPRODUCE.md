# Synthetic ring-coverage reproduction

This owner-directed Tier1 experiment starts conservatively at **2026-10-27
17:04:00 UTC** and has one **14,400 measured awake-second** cap, including
closeout. Do not restart its clock or overwrite exclusive-create receipts.
Any separately authorized reproduction needs a new owned output directory,
fresh clock and explicit settings. Nothing here runs an owner recovery gate
or reads, hashes or fits Eye input.

Inputs are only the exact named public development corpora, historical source
definitions, frozen language tables, and context/QA files listed in SCOPE.json.
Historical controllers are parsed with AST and only named functions loaded;
their top-level imports, experiments, input discovery and actual-input
functions never execute. No historical key/plaintext artifact is read. New
synthetic truth is stored in this run's generated/truth; coverage workers
receive explicit ciphertext and allowed supplied-component paths. This is
separation of inputs under a shared OS user, not security isolation.

Use already installed Python, clang++, Node and Git. CP-SAT is imported from
the existing repository-local
`results/near_class_crib_feasibility_20261025/generated/python-cp`. No install
or download. Every Python invocation uses `-B`. Before compilers or children,
the controller creates its own generated/tmp and generated/pip-cache and sets
TEMP, TMP, PIP_CACHE_DIR and PYTHONDONTWRITEBYTECODE. Standalone closeout:

```powershell
$taskGenerated = Join-Path $PWD 'results/ring_coverage_solver_20261027/generated'
$env:TEMP = Join-Path $taskGenerated 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGenerated 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

The initial journal charges the entire interval from the conservative UTC
start to its first UTC/unbiased sample as awake. Later elapsed budgets use
QueryUnbiasedInterruptTime, without power/event logs. Native workers request
ES_CONTINUOUS|ES_SYSTEM_REQUIRED and reset to ES_CONTINUOUS on exit.
Per-case limits measure awake elapsed under shared load, not CPU time.
Journal appends gain an OS file lock before overlapping controllers append
further rows; final audit parses every row. Exact source/binary pins are
preserved. A byte-identical copy of the controller at research freeze is
reconstructed by removing later logging/orchestration/naming additions and
verified against the original protocol digest. Frozen search/generator
functions are compared by AST; the coverage C++ and binary remain unchanged.

The development sequence is:

```powershell
python -B scripts/ring_coverage_solver_20261027.py setup
python -B scripts/ring_coverage_solver_20261027.py equivalence
python -B scripts/ring_coverage_solver_20261027.py build
python -B scripts/ring_coverage_solver_20261027.py generate dev 1
python -B scripts/ring_coverage_solver_20261027.py batch dev check 0
python -B scripts/ring_coverage_solver_20261027.py evaluate dev check
python -B scripts/ring_coverage_solver_20261027.py batch dev a 90
python -B scripts/ring_coverage_solver_20261027.py evaluate dev a
python -B scripts/ring_coverage_solver_20261027.py freeze
python -B scripts/ring_coverage_solver_20261027.py generate plant
python -B scripts/ring_coverage_solver_20261027.py batch plant a 600
```

While the supplied-bank batch runs, initialize both later rungs, then build
the naming adapter. Initialization is sequential with at most two CP threads.
Naming development also overlaps part of supplied-bank research. These
overlaps affect elapsed-budget throughput; they supply no answer to search.
All eight main a outputs must seal before the next commands evaluate them.

```powershell
python -B scripts/ring_coverage_solver_20261027.py initialize plant b
python -B scripts/ring_coverage_solver_20261027.py initialize plant c
python -B scripts/ring_coverage_solver_20261027.py naming_build
python -B scripts/ring_coverage_solver_20261027.py naming dev a
python -B scripts/ring_coverage_solver_20261027.py naming_evaluate dev a
python -B scripts/ring_coverage_solver_20261027.py pipeline
# Original pipeline stops before any null search: uninitialized rk on null path.
python -B scripts/ring_coverage_solver_20261027.py controls
```

`pipeline` waits for this run's own all-eight a seal, evaluates a, then runs
and separately seals/evaluates b and c, 600 awake seconds/case, four workers.
It next names only complete a/b/c outputs at60 seconds/case, sealing each
cohort before evaluating names. Incomplete keys are failed exact texts, never
projected language. Its null-generation path then stops on an uninitialized
`rk`, after writing only the first null packet. No control search or evaluation
has started. CONTROL_GENERATION_CORRECTION.json preserves that packet's two
hashes and the unchanged coverage source/binary. The new `controls` wrapper
replays the same declared seeds, verifies/reuses the partial packet without
overwriting it, and generates the eight nulls/eight generic plants. All generic
draws are checked to be multi-cycle without resampling. It initializes each with the same
early clean constraint model, and gives each the identical c search budget.
Both comparison cohorts are sealed before either evaluation. No stage is
retuned after main answers. A 100% score stops search early but does not
automatically count as exact output equivalence or exact plaintext.

The naming build prepends, byte for byte, the definitions before main in the
historical `scripts/progressive_decomposition_20261027.cpp` to the small new
adapter. It sets t=0 because its numeric packet already contains dynamic ring
sites. The resulting combined source/binary stay ignored and are manifested.
No historical source is edited.

Final steps:

```powershell
python -B scripts/ring_coverage_closeout_20261027.py audit
python -B scripts/ring_coverage_closeout_20261027.py summary
python -B scripts/ring_coverage_closeout_20261027.py report
python -B scripts/ring_coverage_closeout_20261027.py manifest
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
git diff --check
# After explicitly staging only owned compact files:
python -B scripts/check_artifact_budget.py
```

The exact freeze controller snapshot can be restored from the later source
with `python -B scripts/ring_coverage_closeout_20261027.py restore_snapshot`;
the command accepts only bytes matching the original protocol SHA-256.

Input regeneration is deterministic from SEED and the listed group offsets.
Time-limited stochastic search outputs need not reproduce byte for byte under
different shared load or hardware; the original sealed outputs and exact
hashes remain in the generated manifest. Commit only compact receipts,
sources/protocols and reports; no bulk plaintext, keys, binaries or caches.
No owner-gate draft is written unless the nothing-supplied selected plaintext
meets at least3/4 exact separately in each language. Even then this task
authorizes a frozen draft only, never a gate launch or actual-input fit.
