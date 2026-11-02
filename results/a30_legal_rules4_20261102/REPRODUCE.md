# Regeneration and dependencies — step939

Python3.12 standard library, Apple clang++ with C++17; no new package installs.
Use /Users/vycdev/eyeloop/venv/bin/python -B from repository root. The common
module confines TMPDIR/cache/clang cache to this result's ignored generated
area and sets every numerical thread limit to1. Every executed numerical stage
is serial; future long jobs may use their separately frozen two-worker setting.
Do not invoke any Eye executor or future prepare as part of reproduction.

From a fresh owned output namespace (preserve existing receipts), the final
scientific pipeline is:

```
python -B scripts/a30_legal4_939_setup.py
python -B scripts/a30_legal4_939_run.py build
python -B scripts/a30_legal4_939_run.py controls
python -B scripts/a30_legal4_939_run.py sources
python -B scripts/a30_legal4_939_run.py timing
python -B scripts/a30_legal4_939_run.py shards
python -B scripts/a30_legal4_939_pilot.py freeze
python -B scripts/a30_legal4_939_run.py freeze
python -B scripts/a30_legal4_939_run.py pilot_generate
python -B scripts/a30_legal4_939_pilot.py solve
python -B scripts/a30_legal4_939_verify.py forecast
python -B scripts/a30_legal4_939_collect.py
python -B scripts/a30_legal4_939_resume_test.py
python -B scripts/a30_legal4_939_verify.py null_test
python -B scripts/a30_legal4_939_verify.py pins
python -B scripts/a30_legal4_939_queue.py
python -B scripts/a30_legal4_939_package.py
```

The last package command hashes all owned scripts. Do not edit them after
freezing without refreezing before any future case generation. Regeneration
runs are separate experiments: hardware rates and therefore width selection
can differ; preserve the original PILOT_FREEZE.json to replay its exact widths
instead of reselecting. The original valid inputs/answers depend only on pinned
public normalized books, explicit939seed formulas, exact encoder and framing
builder. Times/clocks/progress hashes are machine-specific. Stage0 uses exactly
the four allowed historical923A30plants pinned in REPLAY.json; it never reads
an Eye result or unrelated historical answer. Keep original ledger folds and
avoid repeating a30_legal4_939_close.py deliver's append operation on an already updated ledger.

Original LEGAL4.md plus SOURCE_PREFLIGHT_ADDENDUM.md,
SPEED_AND_PILOT_ADDENDUM.md and PAIRED_GROWTH_FREEZE.md specify the final
source/seed/pilot plan without erasing setup corrections. Final timing seeds
939200000+10000r and wrong939250000+10000r; primary pilot939500000+20000r
+5000i,wrong939510000+20000r,structural+7000; r=T1,H2,B3,L1. Structural trial
increment100, attempts<=64. Source draws<=500. Controls use939000000+r and
939001000+100r+i for r=T1,H2,H3,B3,L1,B2; resume939990000+r. Only the
explicit historical replay contains earlier seed metadata; no new random
stream is seeded outside939000000..939999999.

The retained, NEVER-graded setup inputs can be reconstructed with the same
builder/encoder using PG13173 rather than13779 and timing seeds939100000
+10000r,wrong939150000+10000r. The first unsearched pilot used onlyT1/H2/L1
and seeds939300000+50000r+10000i,wrong939320000+50000r,structural+7000.
Their input/answer ciphertext/key/text bytes are deterministic; elapsed timing
fields are not. The initial source list PG13173/10492/13140/13593 is obsolete
for valid scientific draws, preserved only to audit the caught source overlap.
The old engine source is generated/speed_v1/engine.cpp, SHA in SPEED_REPAIR;
it is the first generalized source before exact compact action tables/lazy
pointers. The unchanged936baseline is committed as a30_legal4_939_baseline936.cpp.
Reproducing discarded timings is unnecessary for current gate readiness.
FORECAST update retains their maximum word workloads only conservatively.

Future gate and Eye packages are DRAFTS ONLY; executing --mode prepare would
generate the already frozen future cohort and is expressly outside step939.
No REQUEST.json submission or other-clone write command exists in this workflow.

GENERATED_MANIFEST.json records every task-owned ignored file's relative path,
byte length and SHA256, including books, binaries, inputs/answers, sealed outputs,
reduced resume chunks and preserved setup. Do not stage generated files. The
compact source/encoder/control/shard/pilot/recount/protocol receipts are committed.
