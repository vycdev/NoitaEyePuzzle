# Step 531 reproduction

Run in a clean task-local copy, preserving this frozen campaign and its receipts.
Use `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12, NumPy/SciPy) and clang++.
The shell's bare `python` command was unavailable in this executor; the explicit
venv interpreter was used throughout. No package installation or download was
needed. All numerical pools are fixed to one in common.py; native code is serial.
The sandbox denied `os.nice(10)`; PRIORITY.json records that limitation.

Initialize START.json with the new UTC and corresponding monotonic start and a
12,600-second cap. Create generated/tmp and task-local copies of step 525's
generated/language_model.json, word_shapes.json and evaluator/books.json. Copy
its SOURCE_REBUILD.json as SOURCE_REBUILD_ORIGINAL.json. COPY_PINS.json lists
the exact original files; step 525's independent source rebuild is retained and
all nine public corpus hashes and the original model/dictionary hashes are
verified again. No regeneration writes may go into the historical directory.

```sh
D=results/language_prior_tiebreak_conditional_n7_20261030
P=/Users/vycdev/eyeloop/venv/bin/python
clang++ -O3 -std=c++17 "$D/enumerate531.cpp" -o "$D/generated/enumerate531"
clang++ -O3 -std=c++17 "$D/enumerate_n9_531.cpp" -o "$D/generated/enumerate_n9_531"
mkdir -p notes/pending
"$P" -B "$D/run531.py" freeze
"$P" -B "$D/run531.py" stage1
```

`freeze` writes PROTOCOL.json before any new generation, rehearses every final
verdict through the actual finalizer and reruns the first two original 518
oracle fixtures, 518900000 and 518900001. Any mismatch means FAILED_CONTROL.

Stage 1 imports only the 15 material-tie cases from the sealed L=13 step-525
calibration, checking its complete L=13 input/output seal. It collects 40 fresh
POS material ties starting at seed 531000000, retaining every rejected draw
with the exact reason and source-rejection attempt count. These seeds are
excluded power diagnostics, never reused as pilot/rung cases.

If and only if STAGE1.json prediction.passed is true:

```sh
"$P" -B "$D/run531.py" pilot
```

The pilot collects 20 ties per arm, at most 80 generated per arm. POS starts
531100000, NEG 531110000, REAL 531120000; 12 nulls start 531130000. REAL
alternates EN/FI by generated candidate index. If and only if PILOT.json passed
is true:

```sh
"$P" -B "$D/run531.py" rung
```

The rung collects 40 REAL ties, at most 160 generated, starting 531200000;
12 nulls start 531210000. It alternates EN/FI by generated index.

Always perform the ungraded N9 timing probe, then audit and finalize:

```sh
"$P" -B "$D/run531.py" n9
"$P" -B "$D/run531.py" audit
"$P" -B "$D/replay531.py"
"$P" -B "$D/run531.py" finish
"$P" -B "$D/run531.py" manifest
```

The N9 source seed is 531300000, independent N9 key seed 531300001. Its native
cap is 1,500 monotonic seconds. Completed blocks and exact accumulated legal
tuple counts are compared with the complete totals; partial catalogues are
never scored. The N9 source helper also preserves its ungraded N7 source packet.

Conditional selection runs A only. Each candidate input/output is sealed and
its A-only output is preserved as an A_snapshot before evaluator membership
screening. After the accepted set is fixed, scoring531.py applies an exact copy
of 525's selector to the existing complete catalogue without re-enumeration.
All generated candidates, retained B2 outputs and nulls are sealed as a stage
before B2 grading. Solver and evaluator directories are procedurally separated,
not protected against the same process by OS permissions.

The primary power estimator uses fresh POS wins/40, not the older REAL law.
For the 40 observed POS widths, the smallest win count with exact rational
inclusive Poisson-binomial p<.01 is the prospective threshold. Power is the
exact binomial upper tail at the plug-in p_POS. Reported margin quantiles use
NumPy's default linear quantiles; B2 finite likelihood sums retain the original
Float64 implementation. Rejected candidates never influence B2-based selection.

FINAL_AUDIT.json checks all frozen code/source pins, batch seals and A snapshots,
all planted catalogue truth memberships and independent physical re-encryption
of every N7 catalogue representative. GENERATED_MANIFEST.json hashes every
ignored bulk file. Do not run the research-map builder in this side lane.

replay531.py is a post-seal independent audit helper, added after the scientific
protocol was frozen. It constructs grouped binomial polynomials rather than
the frozen per-case dynamic program, and checks the exact same p-values,
critical count and power. It verifies byte/AST identity with 525, allowing only
the Fraction import to move from function to module scope. Its first comparison
mistook this import location for an arithmetic change; the receipt records the
helper correction, without changing any frozen experiment code or result.

The final report additionally states the discard counts and descriptive bits
from the already sealed receipts, and the independent replay result. These
editorial additions do not alter the frozen finalizer's verdict. STAGE_STATUS.json
records the required skipped stages explicitly. Create notes/pending before
finalization: the prior lane-1 fold had removed the empty directory in this run.
