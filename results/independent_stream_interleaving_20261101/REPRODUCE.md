# Exact regeneration and closure

Working directory /Users/vycdev/code/NoitaEyePuzzle-lane3. Python3.12 standard
library only; no packages, sources or seeds. Boot754 is unchanged and hashed in
FROZEN_PINS.txt. Never write another clone. Do not overwrite retained generated
attempts: reproduce in a fresh checkout with absent task generated output paths.
Create generated/tmp and generated/cache first. All commands below use non-login
pipes; libraries are one-thread. Each invocation is sequential and collected.

The full command prefix is:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/independent_stream_interleaving_20261101/control847.py
```

Append each argument line, in this order. Stop immediately on any nonzero exit;
compare only after BOTH corresponding SEALED.json files exist. The hardcoded
original UTC cutoff is intentional: a later reproduction must be explicitly
authorized and update its time envelope in a separately preserved run, not
silently replace this original freeze.

```
launch --name probe --job probe
launch --name controls --job controls
launch --name pilot_a --route A
launch --name pilot_b --route B
compare --name pilot --left pilot_a --right pilot_b
launch --name inactive --mutant inactive
launch --name overlap --mutant overlap
forecast
launch --name main_a --route A
launch --name main_b --route B
compare --name main --left main_a --right main_b
manifest
```

Probe exits130 as expected, controller exits0 after collection. Controller
receipts retain the precise absolute argument vectors for actual launches.
Scientific semantic/report/parser/C streams and physical mutant rows stay in
ignored generated storage. GENERATED_MANIFEST.json commits hashes AND sizes of
every retained generated file; compact comparisons and effects are separately
reported. Do not infer sensitivity from these hashes. The actual full consumers
and all-semantic-row fault routes establish the scoped effects.

For staged artifact metadata only, use the same absolute Python/flags/boot,
then results/independent_stream_interleaving_20261101/admin847.py and
scripts/check_artifact_budget.py. Git uses -c gc.auto=0 -c maintenance.auto=false
-c pack.threads=1, only owned paths; no map generation or shared ledger edits.
