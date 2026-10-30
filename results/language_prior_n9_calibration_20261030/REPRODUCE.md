# Step 547 reproduction

Run in a fresh task-local directory, leaving historical inputs and this receipt
set unchanged. Use `/Users/vycdev/eyeloop/venv/bin/python -B`, Python3.12 with
NumPy/SciPy, and clang++. There are no downloads, installs or account accesses.
All numerical libraries are limited to one thread by common.py. Native programs
are serial. PRIORITY.json records the attempted below-normal niceness request;
the sandbox denied it, and no system setting was changed.

Copy the exact files listed in COPY_PINS.json from
results/language_prior_tiebreak_conditional_n7_20261030/. The two generated
inputs needed are language_model.json and word_shapes.json. Copy the448
SOURCE_DESIGN.json and531 SOURCE_REBUILD_ORIGINAL.json to this directory.
The immutable original531 files are retained alongside the task-specific
base547/scoring547/sampling547 adapters. Only the N parameter, native invocation,
exact N9 completeness check, task-local paths and collection deadline handling
change; the sampler, A rational coefficient/source calculation, B2 finite sums,
material-tie selection and global class-MAP grading are unchanged.

Initialize START.json with the UTC start and corresponding monotonic value,
cap_seconds=10800 and collection_cutoff_seconds=7200. Create generated/tmp,
generated/solver and generated/evaluator. Do not copy any calibration inputs or
answers from a historical run. Then run sequentially, with one computational
worker:

```sh
D=results/language_prior_n9_calibration_20261030
P=/Users/vycdev/eyeloop/venv/bin/python
"$P" -B "$D/run547.py" freeze
"$P" -B "$D/controls547.py"
"$P" -B "$D/run547.py" collect
"$P" -B "$D/run547.py" grade_calibration
"$P" -B "$D/run547.py" audit
"$P" -B "$D/replay547.py"
"$P" -B "$D/run547.py" finish
"$P" -B "$D/closeout547.py"
"$P" -B "$D/run547.py" manifest
```

`freeze` writes PROTOCOL.json before generating any case, runs the actual
finalizer across all verdict/budget/chance branches and uniquely B2-winning and
losing score fixtures, and builds both C++ programs using
`clang++ -O3 -std=c++17`. It then reruns the original531 first two fixture
algorithms with N=9 and seeds518900000/1. Complete class sets and per-class
integer prior-coefficient counts must match the independent card-position
scatter oracle. No oracle case may enter calibration. An oracle or verdict
comparison mismatch stops as FAILED_CONTROL.

The original pre-case rehearsal attempted to render fixture power records
without descriptive `status`/`lower` fields and raised KeyError before a verdict
comparison returned. PRECASE_HARNESS_REPAIR.json and
ignored generated/precase_harness_attempt/ preserve that failed infrastructure
attempt and earlier protocol. The renderer-only correction preceded all oracle
and calibration generation; the operative PROTOCOL.json pins the corrected
code. No scientific model, rule or numerical result was changed.

`collect` uses seeds547100000+i in consecutive generation order. The favorable
POS law draws latent B2 Markov strings and retains the531 source geometry,
rejection sampler and TC key prior at N9,L13. A material tie requires truth in
the exact A maximum set and a rival beyond2% mismatch under every global naming.
A-only snapshots and hashes precede membership screening; no B2 scores are
computed until collection closes. All completed packets are classified as
material_tie, untied, nonmaterial_tie or strict_A_miss. A packet capped by the
two-hour total-elapsed deadline is recorded as incomplete_time_limit and is
never scored or included in the complete-packet tie-rate denominator.

Collection ends at60retained ties or START.monotonic+7200seconds, including
setup and controls. A final running packet receives precisely the remaining
native time budget. A complete catalogue must cover10,160,640reader/shuffle
blocks and125,117,395,200legal tuples before ciphertext pruning. No partial
catalogue is graded. A and B2 outputs are sealed together as STAGE2_SEAL.json
before any win or margin grading.

`grade_calibration` reports exact rational1/w Poisson-binomial chance tails,
truth-minus-best-A-tied-rival margins, full-catalogue truth-posterior gains and
exact Clopper-Pearson95% intervals. Endpoint brackets have width2^-56 and are
certified by rational binomial-tail inversion. N7 values are the separate531
POS calibration and are never pooled into this sample.

For future n, the observed retained width schedule repeats cyclically in its
original generation order. The critical count uses strict inclusive PB p<.01;
alternative power uses exact Binomial(n,p) tails at p_hat and the conservative
CP lower endpoint. Every earlier critical-count plateau maximum is certified
below.8 with exact integer arithmetic, ruling out its earlier n by monotonicity.
The search cap is4096; a censored n* is reported as>4096, never infinity.
Stochastic dominance separately proves no finite n* if the alternative p is
at most every scheduled chance probability. POWER.json preserves the frozen
prospective schedule, candidate threshold and exact arithmetic certificates.

Compute hours = n* × mean completed end-to-end packet time / tie rate /3600.
This includes source generation and A scoring, excludes setup/control overhead
and separately measured post-selection B2 scoring. Fewer than30ties forces
INCOMPLETE, regardless of descriptive power. No sealed rung or null cohort
is generated in547, and these calibration cases can never be reused as rung
evidence. POWERED_N9 authorizes only the next directed synthetic sealed rung,
not an Eye run.

FINAL_AUDIT.json verifies all frozen pins and stage seals, A-only snapshots,
every planted physical witness and catalogue representative, independent grouped
PB arithmetic, and SciPy's independent CP inversion. GENERATED_MANIFEST.json
records every ignored bulk file's size and hash. The side-lane closeout stages
only the three owned task paths, runs scripts/check_artifact_budget.py on the
staged changes, commits and pushes; no research-map build or shared-ledger edit.

controls547.py adds score-to-power fixtures through the actual finalizer before
collection, deriving wins and the power verdict from uniquely winning/losing
score rows. replay547.py is a post-seal independent audit helper: it checks
byte/AST provenance, reproduces531's exact power and chance values, and uses
direct binomial polynomial sums and grouped PB polynomials to replay547's
forecasts. These helpers do not modify the frozen scientific solver or rules;
ADDITIONAL_VALIDATION_CODE_PINS.json records their hashes.

closeout547.py formats the final report, adds explicit sample-size precedence,
per-cohort cost, provenance and the throughput recommendation, and writes the
two-sentence pending summary. It preserves the raw actual-finalizer report under
ignored generated/ and records both report hashes in EDITORIAL_CLOSEOUT.json.
Scientific protocol, sealed outputs, power and the INCOMPLETE verdict remain
unchanged. ENVIRONMENT.json records Python, NumPy, SciPy and platform versions.
