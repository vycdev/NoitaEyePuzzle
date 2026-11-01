# Step807 reproduction and limitations

The overall result is CONTROL_ORDER_MISSED. The full known-byte algorithm/theorem
is implemented and all frozen outputs agree; the coherent omission and eligible
left-extension tests were isolated only after pilot/main. A replay cannot erase
that history. Preserve the existing directory and generated outputs. Reproduce
into a fresh authorized repository-local namespace by copying these owned files
and adjusting only its path constants, never overwriting the recorded artifacts.
The provided paths below describe the original run, in original order.

Requirements: macOS Apple Silicon, clang++17-compatible compiler, owner's existing
Python3.12 and Python standard library only. No packages, downloads or seeds.
All cases are supplied or deterministic/exhaustive. Use non-login pipes, one serial
worker, one-thread libraries. No other process is queried or signalled.

Inputs are discovered ONLY through the exact804 INPUT_ALLOWLIST.json and
DOMAIN_FREEZE.json. Their pins authenticate sixteen files under801/generated/native
and twelve804/generated/frozen_inputs paths. INPUT_ALLOWLIST.json records the
exact bytes/hashes; no broad historical generated-directory discovery occurs.
These input files must exist, as they did in the original run. Rebuild of the
inputs themselves belongs to801/804's separately preserved reproduction protocols.

The bootstrap is the unchanged allowlisted
results/key_selected_return_20261031/boot754.py, launched by watch807.cpp using
/Users/vycdev/eyeloop/venv/bin/python -I -S -B, an807 entry marker and faulthandler.
The bootstrap imports no historical experiment. The task setup immediately restores
TMPDIR/cache paths to this task's own ignored generated tree before any task writes.
Watchers emit inclusive user+system wait4 CPU receipts and collect the own worker.
They check an own handle after90wall seconds and relaunch only a fully collected
startup stall below1CPU second, at most twice. No stall/relaunch actually occurred.

Original setup and stage commands (fresh storage only):

```sh
mkdir -p results/indexed_residual_verifier_20261101/generated/tmp
mkdir -p results/indexed_residual_verifier_20261101/generated/cache
TMPDIR="$PWD/results/indexed_residual_verifier_20261101/generated/tmp" \
CLANG_MODULE_CACHE_PATH="$PWD/results/indexed_residual_verifier_20261101/generated/cache" \
clang++ -std=c++17 -O2 results/indexed_residual_verifier_20261101/watch807.cpp \
  -o results/indexed_residual_verifier_20261101/generated/watch807
results/indexed_residual_verifier_20261101/generated/watch807 --selftest
results/indexed_residual_verifier_20261101/generated/watch807 preflight_sealed 1500 results/indexed_residual_verifier_20261101/stage807.py preflight
results/indexed_residual_verifier_20261101/generated/watch807 cold 120 results/indexed_residual_verifier_20261101/stage807.py cold
results/indexed_residual_verifier_20261101/generated/watch807 pilot 1500 results/indexed_residual_verifier_20261101/stage807.py pilot
results/indexed_residual_verifier_20261101/generated/watch807 main 2400 results/indexed_residual_verifier_20261101/stage807.py main
results/indexed_residual_verifier_20261101/generated/watch807 rebuild 2400 results/indexed_residual_verifier_20261101/stage807.py rebuild
results/indexed_residual_verifier_20261101/generated/watch807 supplemental_audit 300 results/indexed_residual_verifier_20261101/audit807.py
results/indexed_residual_verifier_20261101/generated/watch807 delivery 600 results/indexed_residual_verifier_20261101/deliver807.py
results/indexed_residual_verifier_20261101/generated/watch807 close 300 results/indexed_residual_verifier_20261101/close807.py
```

The original preliminary preflight and v2 rehearsal are preserved in their logs
and CPU totals. generated/development_v1 retains the superseded all-pair index,
proof, controls and domain seal. The final DOMAIN_FREEZE pins the actual main code;
the extra audit/delivery/close wrappers were added later and are outside that seal.
Do not include those later wrappers in the replay's scientific code pin list:
stage807 preflight originally ran before they existed. For exact semantic replay,
copy the final DOMAIN_FREEZE code list or run the preflight before adding wrappers.
Absolute input/code hashes and variable timing need honest namespace reconciliation.

The main route invokes index807/core807; core807 is a task-owned copy of804's
reconstruction/graph utilities with its diagonal scan removed. reference807 is a
task-owned separate window/reverse-write/BFS oracle, never the primary path. The
empty rebuild invokes only that distinct literal enumeration and graph traversal.
Binary output streams are hashed in deterministic ordered-pair/settings order;
bulk main certificates, semantic rebuilds, controls, JSON decisions, table bytes,
logs and receipts are covered by GENERATED_MANIFEST.json with exact byte sizes.
The manifest excludes compiler/cache/temp, executable and current close/budget logs.

Scientific stage CPU is armed with ITIMER_PROF against the sum of prior wait4
receipts; workers are childless. All actual attempts, including preliminary
rehearsals and the supplementary audit, are charged. Compiler and Git housekeeping
are separately bounded delivery work. No import-time historical writes/clocks,
sleep helpers, process inventories or historical runners are used.

After staging only owned files, run the required metadata-only budget check:

```sh
results/indexed_residual_verifier_20261101/generated/watch807 budget 300 results/indexed_residual_verifier_20261101/budget807.py
```

No research-map build or shared ledger edit belongs to this side lane. Git commit,
pull --rebase if needed, and push use pack.threads=1,index.threads=1,gc.auto=0 and
maintenance.auto=false. No census, new sources, Eye/key fitting or recovery gate
is authorized by this reproduction file.
