# Step796 reproduction and stop boundary

Delivered label: **FAILED_CONTROL**. The final pre-census pilot reached its
budget-fit assertion and failed:9680.760774582872 forecast seconds versus
8814.387262 available before delivery reserve. Neither the main proposal census
nor the accepted-source attribution ran. Do not run `main`, `census_jobs`,
`analyze`, `attribute`, or `validate796.py` under this task: the explicit
“Failure stops” rule forbids those stages. A later prospective task is needed.

Every historical input is exact-path pinned in INPUT_ALLOWLIST.json, derived
from793's INPUT_ALLOWLIST, SOURCE_REPLAY_FREEZE, GENERATED_MANIFEST and REPRODUCE,
plus the explicitly authorized781 MAIN_COUNTS_PART0/1 files. Historical source
bulk is read in place from lane1; there are no other-clone writes. No acquisition
fallback, recursive historical discovery, cipher/key/packet/answer access or
running794/795 dependency is permitted. Historical rejected main source hashes
were not saved; deterministic reconstruction is not historical authentication.

Use absolute `/Users/vycdev/eyeloop/venv/bin/python` only through unchanged754
`-I -S -B` bootstrap and the task-local watcher. All launches are non-login pipes,
with one serial computational worker, marker/faulthandler, one-thread libraries
and task-local temp/cache. Node entry clears inherited real alarms and execs
`node --single-threaded --v8-pool-size=1`. The watcher starts/inspects/signals only
its own new child, and wait4 collects it before any retry. Startup-stall rule is
<1CPU second at90wall, at most two collected relaunches; none occurred.

Recorded commands, in this order, from repository root (never overwrite the
historical delivered receipts or generated storage):

```sh
mkdir -p results/joint_source_filter_20261101/generated/tmp results/joint_source_filter_20261101/generated/cache
TMPDIR="$PWD/results/joint_source_filter_20261101/generated/tmp" CLANG_MODULE_CACHE_PATH="$PWD/results/joint_source_filter_20261101/generated/cache" clang++ -std=c++17 -O1 results/joint_source_filter_20261101/watch796.cpp -o results/joint_source_filter_20261101/generated/watch796
results/joint_source_filter_20261101/generated/watch796 --selftest > results/joint_source_filter_20261101/WATCH_CONTROL.json
results/joint_source_filter_20261101/generated/watch796 prepare 300 results/joint_source_filter_20261101/prepare796.py
results/joint_source_filter_20261101/generated/watch796 pilot_jobs_unique 300 results/joint_source_filter_20261101/main796.py pilot
results/joint_source_filter_20261101/generated/watch796 pilot_node_unique 300 results/joint_source_filter_20261101/node796.py results/joint_source_filter_20261101/generated/pilot_jobs.json results/joint_source_filter_20261101/generated/pilot_sources.jsonl
results/joint_source_filter_20261101/generated/watch796 pilot_complete_ordered 1200 results/joint_source_filter_20261101/pilot796.py
# STOP: the preceding command exits1 at the budget-fit assertion.
results/joint_source_filter_20261101/generated/watch796 failed_pilot_validation 600 results/joint_source_filter_20261101/close796.py
```

This is the successful locator/regeneration invocation plus the terminal failed
pilot, not a recipe to override a failed control. The earlier duplicate-fixture
and noncanonical-ratio setup attempts/logs are retained in generated/ and listed
in REPAIRS.json. Exact initial duplicate-fixture source/jobs and empty failed
join are preserved there. Current `main796.py pilot` takes the fixed identity
union, and current ratio rendering sorts nested keys; these were pre-census
repairs. No new historical trial replaced one of the fixed choices.

Numerical reproduction is fixture-only: `close796.py` reconstructs the stored
acceptance effects,15 historical-source observations,10 selected-law suffixes,
all79 faulty consumers,24 rendered fixture tables in empty storage, exact
geometry controls and the two-state residual involution. It preserves the
terminal failed budget label. It expects the failed run's watch receipt and
requires absence of a production FREEZE, main_sources and census_sources.
Output directories are created with exist_ok=False. To repeat, use a separate
new task-owned directory/copy, preserve delivered data first, supply the same
pinned inputs and independently authorized timing; do not overwrite this run.
Absolute clock assertions charge elapsed UTC from the original04:20:05Z start.
The invalid forecast is documented without claiming a full-chain runtime.

The implementation has reusable, **unexecuted and unvalidated at census scale**
main/attribution wrappers. Their presence grants no permission or measurement.
No passing production FREEZE/PILOT receipt exists. A future fixed-fixture budget
model must distinguish cold startup from warm per-source cost and avoid reusing
a mutable fixture-count variable. No such correction was run here.

New control namespace is796000000+; historical proposal namespace781 is
preserved. The synthetic controls use supplied abstract integer literals,
including values outside a natural alphabet; these are observer geometry
fixtures, not natural-language source-law evidence or ciphertext plants.
No readable Eye text is sought. Family/card/key-bit/recovery-gate credit is0.

Generated manifest includes immutable task bulk and failed logs, excluding tmp,
cache and native watcher binary. Runtime logs/receipts for final delivery are
summarized separately after collection. Stage only task-owned files, run the
unchanged artifact checker via budget796.py, then commit and push with per-command
pack/index threads1 and automatic maintenance disabled. No map build or shared
ledger edit belongs to this lane.
