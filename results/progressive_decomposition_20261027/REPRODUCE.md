# Progressive decomposition reproduction

This owner-directed synthetic run starts conservatively at **2026-10-27
15:59:00 UTC**. Its original four-hour measured awake clock must not be
restarted. Exclusive-create receipts prevent accidental overwrites. Any new
authorized replay needs a separate output directory and its own clock. No
command in this run reads or hashes Eye input or runs a recovery gate.

Only the exact named public corpora, frozen language tables, historical source
files and two context reports in `SCOPE.json` are inputs. AST extraction loads
the named generator/model functions without importing historical controllers
or executing their input-reading functions. Historical evaluator keys and
plaintexts are never read. New synthetic truth is under this run's ignored
`generated/truth/`; solvers receive explicit ciphertext/table paths only.

The environment uses the already-installed Python, clang++, Node and Git.
NumPy is loaded from
`results/anomaly_scan_20261025/generated/python`; CP-SAT is loaded from
`results/near_class_crib_feasibility_20261025/generated/python-cp`. Nothing is
installed or downloaded. Every Python command uses `-B`. The controller makes
and sets its repository-local `generated/tmp` and `generated/pip-cache`
before invoking compilers or children. For standalone closeout commands:

```powershell
$taskRoot = Join-Path $PWD 'results/progressive_decomposition_20261027/generated'
$env:TEMP = Join-Path $taskRoot 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskRoot 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

Before `setup`, the initial clock samples UTC and Windows
`QueryUnbiasedInterruptTime`, charging the entire interval from the conservative
start to that first sample as awake. Later stage/checkpoint charges use the
unbiased clock. No power or event logs are accessed. Native workers request
`ES_CONTINUOUS | ES_SYSTEM_REQUIRED` and reset to `ES_CONTINUOUS` on exit.
Per-case budgets are awake elapsed time under shared load, not CPU time.
The audit found a concurrent Windows append collision. `CLOCK_WRITE_REPAIR.json`
pins the original raw snapshot, preserves its fragment, restores two clocks
from sealed receipts and lists two unrecoverable native-start entries. The
intact first sample and native awake durations retain cap accounting. Later
appends use a cross-process file lock;40concurrent appends pass the separate
lock control. This logger correction changes no solver or scoring settings.
Some independent native and CP batches overlap. There are four native workers
per batch and two simultaneous CP cases with two solver threads each; no
unrelated process is inspected, stopped or changed.

The original sequence, using the controller
`scripts/progressive_decomposition_20261027.py`, is:

```powershell
python -B scripts/progressive_decomposition_20261027.py setup
python -B scripts/progressive_decomposition_20261027.py generate development 1
# Development exact-coordinate solves: cp development_en_0 60, cp development_fi_0 60.
python -B scripts/progressive_decomposition_20261027.py build
# Development naming: native development_en_0 B 30, native development_fi_0 B 30.
python -B scripts/progressive_decomposition_20261027.py freeze pure
python -B scripts/progressive_decomposition_20261027.py generate pure
# For each INPUTS_pure row: cp ID 120. All exact outputs sealed, then coords pure exact.
python -B scripts/progressive_decomposition_20261027.py batch pure A 60
python -B scripts/progressive_decomposition_20261027.py batch pure B 60
python -B scripts/progressive_decomposition_20261027.py coords pure A
python -B scripts/progressive_decomposition_20261027.py text pure B
```

The exact-coordinate cohort is revealed before running its fixed-source
tempering companion. This differs from the pure protocol's stated companion
ordering; no native source/settings are tuned afterward. This is feasibility
work with zero gate credit, not a blinded gate. The exact solver's `forbid`
argument excludes the selected entire phi assignment for the separate
30-second uniqueness diagnostic; an alternate phi is not automatically an
alternate named plaintext. `PURE_FAILURE_DIAGNOSIS.json` distinguishes
coordinate ambiguity from the language objective preferring wrong rare names.
All selected pure outputs independently re-encrypt under their recovered
clean-model keys, including the wrong plaintexts.

```powershell
python -B scripts/progressive_decomposition_20261027.py freeze near
python -B scripts/progressive_decomposition_20261027.py generate near
python -B scripts/progressive_decomposition_20261027.py batch near A 60 exact 1
python -B scripts/progressive_decomposition_20261027.py coords near A
python -B scripts/progressive_decomposition_20261027.py batch near B 60 A 1
python -B scripts/progressive_decomposition_20261027.py text near B
python -B scripts/progressive_decomposition_20261027.py maxsat near 240
python -B scripts/progressive_decomposition_20261027.py coords near maxsat
python -B scripts/progressive_decomposition_20261027.py batch near B_maxsat 60 maxsat 1
python -B scripts/progressive_decomposition_20261027.py text near B_maxsat
```

`maxsat` is an exact model of robust read-bank coverage with a time-limited
optimizer. `FEASIBLE` is a relaxed coverage fit, not a full near-class key or
a proof of optimality. Its ciphertext-only annealer hint supplies no answer.
Every event in a repeated `(label,t mod83)` group shares a coverage miss;
integer weights are the sum of per-occurrence rounded weights. Solver
statistics and objective bounds remain in ignored raw outputs. Model-build
and solver time are charged to the per-case budget; small stopping overheads
are recorded rather than rounded away.

Supplementary source/naming diagnoses use `freeze natural`, `generate natural`,
`cp ID 120` on every row, `coords natural exact`, `batch natural B 60`, and
`text natural B`. These are eight **new unedited natural-window controls**,
separate from the main eight pure plants using the historical `.12` edit
source. They do not replace or regrade the main cohort. The source books and
limited opening roots remain shared development data.

The supplementary `channel_prepare` command freezes a 50% uniform-replacement
convolution of the full fourgram context and predicted character. Then:

```powershell
python -B scripts/progressive_decomposition_20261027.py batch near B_channel 60 A 0
python -B scripts/progressive_decomposition_20261027.py text near B_channel
```

This later diagnostic uses already revealed plants. No post-hoc method or
per-case oracle selection is called a fresh benchmark or a gate success.
All outputs within each named pass are hashed before its accuracy reveal.

```powershell
python -B scripts/progressive_decomposition_20261027.py repair_prepare
python -B scripts/progressive_decomposition_20261027.py repair 240
python -B scripts/progressive_decomposition_20261027.py repair_evaluate
# PROTOCOL_repair_maxsat.json records the separately frozen better initialization.
python -B scripts/progressive_decomposition_20261027.py repair 240 repair_maxsat maxsat B_maxsat
python -B scripts/progressive_decomposition_20261027.py repair_evaluate repair_maxsat
```

The progressive-frame physical decoder uses an indexed deck and inverse deck.
At step t it finds the observed card at `inv[phi(c)]+t mod83`. A letter swap
acts on base-deck indices `phi(x)-(t+1)` and `phi(y)-(t+1)`. Thus every proposal
replays **all** occurrences of its letter across all reset bodies. This avoids
scoring a swap as though it affected one occurrence, but the search is still
heuristic and incomplete. Missing reads use an LM mode and are counted as
physical mismatches. The independent standard physical deck checks that the
number of re-encryption mismatches equals the returned missing count.

Eight supplied-full-key controls pass before repair. Two additional index-zero
controls initialize true phi and named reads with all swaps identity, at 120
seconds each (seed395). Phi, reads and letter names remain mutable under the
unchanged proposal mixture: this is a true-start diagnostic, not a fixed
supplied-components rung. Their separate protocol/seals/results earn no recovery
credit. `NEAR_ORACLE_DIAGNOSIS.json` also
records evaluator-only true-coordinate progressive ceilings and objective
comparisons. No historical truth is used for these controls.

```powershell
python -B scripts/progressive_decomposition_20261027.py freeze null
python -B scripts/progressive_decomposition_20261027.py generate null
python -B scripts/progressive_decomposition_20261027.py batch null A 60 exact 1
python -B scripts/progressive_decomposition_20261027.py coords null A
python -B scripts/progressive_decomposition_20261027.py maxsat null 240
python -B scripts/progressive_decomposition_20261027.py coords null maxsat
python -B scripts/progressive_decomposition_20261027.py batch null B 60 A 1
python -B scripts/progressive_decomposition_20261027.py text null B
python -B scripts/progressive_decomposition_20261027.py batch null B_channel 60 A 0
python -B scripts/progressive_decomposition_20261027.py text null B_channel
python -B scripts/progressive_decomposition_20261027.py batch null B_maxsat 60 maxsat 1
python -B scripts/progressive_decomposition_20261027.py text null B_maxsat
```

Each null has the exact nine lengths, exact 36 pairwise opening lengths and
no doubles. These are independent random nulls, as requested; they do not
preserve plant unigram/bigram counts. Four are tested with each alphabet.
The separate clean-model `cp ID 30` checks reject all eight. Concentration and
language distributions are preserved per case in CSV, with no claim that
eight controls establish a population false-positive rate.

Closeout uses `scripts/progressive_decomposition_closeout_20261027.py audit`,
`summary`, `report`, and `manifest`; updates the plain-English daily summary,
Tier1 ledger and completion record; builds/tests the unchanged research map;
and runs `git diff --check` and the staged artifact-budget check. The manifest
enumerates only this task's owned generated directory. No Tier2 node, cipher
SIGNAL, future recovery-gate protocol or actual-input command is created when
the high-accuracy prerequisite fails. The exact-plaintext owner gate and every
historical source/receipt pin remain unchanged.
