# Exact regeneration (step343, single computational worker)

Use the baseline commit in SOURCE_REVISION.json plus these owned files. INPUTS.json
pins the completed JS definition closure and the only two public books whose
contents are read. No historical code is imported by the scientific generator.
The factory excerpts in factories.cjs are reproducible with prepare.py; the
other machines, counters, census and finalizer are newly written.

The Mac's interactive PATH did not contain `python`; use the explicit venv
interpreter. No new packages are needed. Run from the repository root:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export PYTHONDONTWRITEBYTECODE=1
TASK=results/lf4_guard_covariance_redteam_20261029
PY=/Users/vycdev/eyeloop/venv/bin/python
mkdir -p "$TASK/generated/tmp" "$TASK/generated/cache"
export TMPDIR="$PWD/$TASK/generated/tmp"
export XDG_CACHE_HOME="$PWD/$TASK/generated/cache"
```

In a fresh checkout where ignored fixtures are absent, first reconstruct the
pre-main fixture witness used by the frozen scientific report. The destination
must not already exist:

```sh
$PY "$TASK/barrier.py" "$TASK/generated/barrier_v3"
```

This also runs actual disk export/reload, both forward representations and the
independent physical inverse, both visited counters, report production, empty
reconstruction, all isolated rehashed semantic-fault rejections, and nonphysical
report-size sensitivity carriers. It produces the same110-carrier receipt as
committed BARRIER.json; no old scientific trace is needed. If barrier_v3 already
exists, retain it and use the full regeneration below. Do not rerun seal_new.py
against historical receipts: NEW_RESULT_SEAL.json is an immutable chronology
receipt from before historical exposure.

Reconstruct all32 fresh keys, exact normalized source fragments and offsets,
1024 complete transport traces, every finite common word and shorter prefix,
all2436 template prefix-pair paths plus2436 nonidentity relabelling paths,
all tables, the physical witness and scientific report into an empty destination:

```sh
$PY "$TASK/run.py" "$TASK/generated/reproduce_full" full
```

run.py checks all input pins, compiles only the task's census.cpp, and runs
finite census, draws, transport serialization/replay/finalization and templates
serially. It never spawns concurrent computational workers. Compare these exact
scientific files against FULL_REGENERATION.json's SHA256/byte pins:

```text
draws.jsonl
finite/finite.csv
finite/finite_hist.csv
finite/finite_validation.json
transport/jobs.jsonl
transport/traces.jsonl
transport/SUMMARY.json
transport/TABLES.csv
transport/REPORT.md
templates/jobs.jsonl
templates/traces.jsonl
templates/SUMMARY.json
templates/TABLES.csv
templates/REPORT.md
templates/TEMPLATES.json
SCIENTIFIC_TABLES.json
SCIENTIFIC_REPORT.md
SMALLEST_WITNESS.json
```

The committed main and empty-regeneration streams match byte for byte, not
merely numerically. RUNTIME.json, compiler binaries, clocks and chronological
seals are intentionally outside byte-identity claims. GENERATED_MANIFEST.json
pins every ignored output, including development failures and isolated faults.

For the final four-key pilot (fresh IDs after the documented comparator repair):

```sh
$PY "$TASK/run.py" "$TASK/generated/reproduce_pilot" pilot
$PY "$TASK/pilot_check.py" "$TASK/generated/reproduce_pilot/finite"
```

Pilot IDs, pre-main barrier hashes, runtime forecast and complete pilot empty
regeneration pins are in PILOT.json. FREEZE.json pins all scientific code and
settings before main. The initial pilot's failed label-comparator diagnosis is
preserved in DEVELOPMENT.json and its ignored traces; no physical law or
scientific parameter was optimized after results.

Historical comparison is explicitly informed and separate. historical.py
requires NEW_RESULT_SEAL.json to match before reading328's four allowlisted
files. It executes only the new physical machines, literally enumerates N6's
relative-permutation universe, independently replays every saved LF4 witness,
and compares all four exact weighted cells:

```sh
$PY "$TASK/historical.py"
```

This writes the same substantive HISTORICAL_COMPARISON.json measurements; its
UTC field naturally changes. The new scientific report and its seal remain
unchanged. No Eye inputs, LM scoring, unreadable/readable classifier, recovery
method, family odds or gate credit are part of these commands.
