# Reproduction of the October 27 lag-83 audit

This is the owner-directed run beginning **2026-10-27 15:25:50 UTC**, with a
14,400-second measured awake cap including closeout. The clock journal belongs
to this run. Do not restart its fixed clock or overwrite its exclusive-create
receipts; a newly authorized replay needs its own start, output directory and
budget declaration. There is no actual-input recovery command.

The environment is the already-installed Windows Python 3.12.10, clang++
21.1.8, Node 24.19.0 and Git 2.47.1. NumPy 2.3.4 is imported only from the
already-local `results/anomaly_scan_20261025/generated/python` directory.
Nothing is installed or downloaded. Compiler and Python temporary/cache
destinations are inside this task's ignored generated directory.

```powershell
$env:TEMP = Join-Path $PWD 'results/lag83_and_progressive_form_20261027/generated/tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $PWD 'results/lag83_and_progressive_form_20261027/generated/pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

The initial clock is created before `setup`: record UTC, Unix epoch and
Windows `QueryUnbiasedInterruptTime`; conservatively charge the wall interval
from the declared start to that first sample. All later elapsed charges use
the unbiased awake clock. `CLOCK.jsonl` has that initial sample and every stage
checkpoint. No power or event log is consulted.

Only exact named historical inputs are used. Scope pins identify the old Eye
receipt, frozen sources and saved numeric Eye packet. No raw target input is
reopened. The only old synthetic packets are:

* `results/near_class_cycle_view_20261026/generated/screen/power_{generic,cycle83}_{en,fi}_{0..31}.txt`
* `results/near_class_cycle_view_20261026/generated/screen/null_{0..31}.txt`

The only language sources are the two public development artifacts
`results/near_class_replication_20261025/generated/CORPUS_en.json` and
`results/near_class_replication_20261025/generated/CORPUS_fi.json`.
No old evaluator key or plaintext is opened. AST extraction borrows only
named generator/model functions without importing old controllers or clocks.

Original diagnostic stage commands:

```powershell
python -B scripts/lag83_and_progressive_form_20261027.py setup
python -B scripts/lag83_and_progressive_form_20261027.py build
python -B scripts/lag83_and_progressive_form_20261027.py eye
python -B scripts/lag83_and_progressive_form_20261027.py cohorts
python -B scripts/lag83_and_progressive_form_20261027.py structural_audit
python -B scripts/lag83_closeout_20261027.py tables
python -B scripts/lag83_closeout_20261027.py controls
```

The native diagnostic includes the historical frozen Euler sampler directly.
For the Eye packet it consumes the identical RNG calls in the identical body
order at seed **20261026240234**, with 8,191 draws. Its output CSV retains each
draw's secondary scores and d=0..40 counts in ignored generated storage.
The old pooled lag-83 moments are independently checked. Near-duplicate
clustering and the other merge rules are applied to every draw. The compact
carrier, p-value and adjacency receipts preserve all assessment counts.

Fresh disturbance-proof plants use generator seed **20261027153550** and the
same fixed legal key/source priors, 64 cases per language/shuffle cell.
The physical deck and independent card-position tracker are compared. The
161 frozen packets have all 41 cross-body lag cells independently recounted.
The overlap-graph maximum matching provides the dirty-output lower bound.

The diagnostic decision authorizes Part 3 on synthetic data only. The source,
binary, language tables, framing, proposals, score, timing and success rules
are then pinned **before any benchmark draw**. Original commands:

```powershell
python -B scripts/lag83_and_progressive_form_20261027.py progressive_prepare
python -B scripts/lag83_and_progressive_form_20261027.py progressive_freeze
python -B scripts/lag83_and_progressive_form_20261027.py progressive_fresh
python -B scripts/lag83_and_progressive_form_20261027.py progressive_benchmark
python -B scripts/lag83_and_progressive_form_20261027.py progressive_evaluate
```

Preparation compiles the new progressive and one-draw Euler executables,
trains the declared noisy fourgram tables, and checks supplied-coordinate
pure and disturbed controls. Two separate 60-second clean development runs
are disclosed and receive no benchmark credit. No score/proposal tuning
follows them.

Fresh benchmark generation uses **20261027157550**; null seeds are
**20261027158550 + pair index** and solver seeds are
**20261027159550 + 1031 × pre-shuffle record index**. These sums are integer
RNG seeds, not timestamps. There are four English/four Finnish plants, each
with one exact Euler surrogate. Opaque IDs and the run order are randomized.
Sixteen outputs are sealed before evaluation reveals any benchmark answer.
The native process accepts only explicit packet/table paths; evaluator and
solver share the OS user, so no OS-level security isolation is claimed.

Four own native processes run in each of four sequential batches. Each gets
240 awake elapsed seconds under shared load, including native initialization.
This is not a CPU-time budget. Replica search is seeded, but counts/results
can vary with machine load and time-limited stopping. The table and statistic
definitions, masks, seeds and case geometry remain fixed. Internal score
caches, full state legality and all selected final scores are checked.

Closeout commands:

```powershell
python -B scripts/lag83_closeout_20261027.py report
# Update notes/IDEAS.md's five-sentence summary and Tier1 rows, README and AGENTS.
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/lag83_closeout_20261027.py manifest
python -B scripts/lag83_closeout_20261027.py preservation
git diff --check
# Stage only the named task scripts, compact receipts and documentation.
python -B scripts/check_artifact_budget.py
```

The manifest enumerates only this run's owned generated directory, after all
answers are revealed. No broad historical results/raw/scratch search occurs.
All generated binaries, score tables, new synthetic truth, raw outputs and
checkpoints remain ignored, with hashes/sizes and exact regeneration code.
Historical source and receipt pins and the owner exact-plaintext gate remain
unchanged. No game, login, installation, contact, external research posting,
other-process intervention, settings change or power/event-log audit occurs.
