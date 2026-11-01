# Exact regeneration and preservation

Use the committed scientific files in FROZEN_PINS.json; their bytes must match
the original freeze babf62c9b245bb5d04eee4e6892f8e9112c356b5 even if delivery has
been rebased. ORIGINAL_FREEZE_OBJECT.txt preserves that original commit's literal
contents, and every scientific Git blob is pinned separately. The only historical
executable is the unchanged absolute754 bootstrap; definition inputs are the
three committed, allowlisted context files in FROZEN_PINS.json. No old ignored
data, Eye file, private fixture, natural corpus or installation is needed.

These commands are for a clean task output namespace: generated/controls,
generated/pilotA, generated/pilotB, generated/validationA and generated/rebuildB
must not exist. Preserve prior outputs before replay; never overwrite historical
receipts. Run in the owner's lane2 checkout at its stated absolute path. All
scientific engines reject an existing destination. Commands are serial, libraries
one-thread, scientific children have no descendants. Bootstrap briefly sets its
historical environment, then the first statements of each task entry point reset
TMPDIR/cache to this task before any temporary/cache operation. No compiler is used.

```sh
task828=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/restricted_frame_completion_20261101
py828=/Users/vycdev/eyeloop/venv/bin/python
boot828=/Users/vycdev/code/NoitaEyePuzzle-lane2/results/prefix_acceptance_normalizer_20261101/boot754.py
mkdir -p "$task828/generated/tmp" "$task828/generated/cache"
run828() { "$py828" -I -S -B "$boot828" "$task828/supervisor828.py" "$@"; }
run828 precheck precheck
run828 interrupt interrupt
run828 controls controls
run828 pilotA catalogue A pilotA
run828 pilotB catalogue B pilotB
run828 pilotCompare compare pilotA pilotB PILOT.json
"$py828" -I -S -B "$boot828" "$task828/admin828.py" gate
# Continue only if controls/pilot/budget gate pass and all child handles are collected.
run828 validationA catalogue A validationA
run828 rebuildB catalogue B rebuildB
run828 rebuildCompare compare validationA rebuildB REBUILD.json
"$py828" -I -S -B "$boot828" "$task828/admin828.py" finalize
"$py828" -I -S -B "$boot828" "$task828/admin828.py" runtime
```

For a fresh clone lacking the original pre-rebase commit object, the admin gate
automatically checks the original literal commit-object hash and each already
committed FROZEN_PINS.json SHA256/Git blob against the working file. This avoids
requiring an unreachable old tree; the scientific commands remain identical.
The gate formula uses fresh runtime records:
120+2*launches+supervisedCPU+2*(2*maxPilotCPU+80)<600, with the analogous wall
cutoff. Do not infer a missing scientific pass from old receipts.

SEMANTIC.json, DECISION.json and REPORT.txt (plus SEAL.json) are deterministic
and must agree byte for byte across all4 catalogues and with committed hashes.
Runtime/UTC/log/administrative receipt hashes naturally differ on replay; regenerate
their manifest. Independent rebuild B opens no A output before sealing all its
objects. The separate compare worker then opens both and physically verifies
every accepted witness using inversion rank/full-factoradic unrank.

The complete primary/rebuild query domain is4675tiny+12native+4pairs+8invalid.
Tiny recipes enumerate all distinct-slot contiguous crops and all final anchors,
including empty crops at every start. Independent tiny enumeration visits every
admissible permutation, including unused ranks. The native counters never enumerate
permutations. The four catalogues are the entire frozen repeated domain; no fifth
catalogue is authorized by this reproduction document. Replays charge their own
CPU/row budgets afresh. WORK_ACCOUNTING.json preserves the +1 net administrative
accounting erratum from two extra literal checks on existing translation controls
and one absent mutation-report row; do not silently fix the frozen classifier.

generated/RUNTIME.jsonl and every attempt log are retained, including the expected
interruption. Startup below1CPU second after90wall seconds is a collected
STARTUP_STALL; no more than2 collected relaunches. All other failures stop dependent
stages. No post-pilot scientific repair or smaller cohort is allowed. The delivery
admin only pins, charges and summarizes the frozen outputs; it does not supply a
new solver, threshold, recipe, report verdict or scientific control.

Stage only task-owned paths and pending828. Run scripts/check_artifact_budget.py
on staged changes; do not build the shared research map. Git commands use
core.preloadIndex=false,pack.threads=1,gc.auto=0,maintenance.auto=false. Commit/push
origin main, cleanly pull --rebase on rejection, retaining original freeze IDs,
UTC and source blobs. Lane1 alone owns shared ledger/README/map/AGENTS.
