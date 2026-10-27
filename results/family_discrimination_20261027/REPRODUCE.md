# Family discrimination reproduction

The owner authorized this synthetic-only side run on `side/familyfit`. Initial UTC charge is 2026-10-27 19:28:00; the cap is 12,600 measured awake elapsed seconds, including closeout. `CLOCK.jsonl` uses Windows QueryUnbiasedInterruptTime. No Eye ciphertext input is read or hashed. The existing tracked feature/spectrum receipts contain the already-exposed target statistics.

Exact run commands, from this worktree in PowerShell:

```powershell
python -B scripts/family_discrimination_20261027.py setup
python -B scripts/family_discrimination_20261027.py build
python -B scripts/family_discrimination_20261027.py controls
python -B scripts/family_discrimination_audit_20261027.py audit
python -B scripts/family_discrimination_20261027.py queue
python -B scripts/family_discrimination_rank_20261027.py declare
python -B scripts/family_discrimination_20261027.py analyze
python -B scripts/family_discrimination_audit_20261027.py audit main
python -B scripts/family_discrimination_audit_20261027.py supplement
python -B scripts/family_discrimination_audit_20261027.py tiny_counts
$env:NODE_OPTIONS='--v8-pool-size=1'
python -B scripts/family_discrimination_rank_20261027.py queue
python -B scripts/family_discrimination_rank_20261027.py analyze
python -B scripts/family_discrimination_audit_20261027.py audit rank_
python -B scripts/family_discrimination_closeout_20261027.py
python -B scripts/family_discrimination_20261027.py manifest
node tests/test_research_map.cjs
# Stage the explicitly owned paths before this final check.
python -B scripts/check_artifact_budget.py
```

The main queue runs four task workers. Each first generates 1,024 nine-message plants, then evaluates all of them using 255 exact-uniform Euler suffix surrogates. The native implementation includes the unchanged historical sampler and spectrum functions. The independent preflight compiles and compares the original executable too. All producer inputs, seeds, split sizes, feature definitions and success rules are fixed in `PROTOCOL.json`; `FREEZE.json` pins the source before plants. The audit script adds only independent checks and descriptive language/interval exports, without changing scoring or selection.

The original standardized-maximum ranking is retained. A separately declared secondary rank calibration addresses loss of power for rare lower-tail values of a skewed cycle maximum; its declaration explicitly discloses the first-cohort marginal inspection. `RANK_PROTOCOL.json` and `RANK_FREEZE.json` precede every second-cohort plant. The secondary queue starts only after the original queue and analysis end.

The declaration was actually recorded while the first queue was finishing, before either full ranking; the sequential command list groups it just after that queue. The secondary reference is the 896 untrained first-cohort packets. Its new 1,024 packets per family use offset 200000 and an independent Euler stream; 512 calibrate and 512 audit. The same frozen statistics and source/key laws are used. Final manifest generation follows both queues and analyses. NODE_OPTIONS limits the V8 worker pool to one in the secondary queue; this is a process-local environment setting.

Dependencies already available: Python 3.12, Node, LLVM clang++, and NumPy 2.3.4 loaded read-only from the exact main-checkout path `C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle/results/anomaly_scan_20261025/generated/python`. Nothing is installed. Bytecode writes are disabled. TEMP, TMP and pip cache are assigned under this task's ignored generated directory before computation. Numerical library threads are limited to one. Long-lived task processes request ES_SYSTEM_REQUIRED and reset their own request on exit.

The only ignored research inputs from the main checkout are the two exact `results/near_class_replication_20261025/generated/CORPUS_en.json` and `CORPUS_fi.json` paths. They contain the pinned public Gutenberg 1400 / 11940 source objects; neither is modified or copied into committed artifacts. `SCOPE.json` pins their bytes and the tracked inputs. Four English and one Finnish complete natural opening roots limit this prior. There is no private-fixture, historical-answer or broad scratch/raw/results discovery.

This is a historical command record, not permission to overwrite receipts or restart a budget. For a later authorized replay, use a fresh output directory/worktree and a newly charged clock declaration, preserving all scientific constants, seeds and frozen source copies. The producers exclusively create their files. Never delete historical output as routine replay preparation. Individual deterministic producers are `node scripts/family_discrimination_20261027.cjs FAMILY 1024` and the native command recorded in the Python queue; their exact bulk hashes are in `GENERATED_MANIFEST.json`.

Shared `AGENTS.md`, `README.md`, `notes/IDEAS.md` and research-map sources/HTML are preserved. The owner assigned ledger integration to the orchestrator, so this run writes only `notes/pending/familyfit_IDEAS_ROWS.md`; it does not run the map builder, which writes shared files. The existing read-only map test is still run. Commit and push target only `side/familyfit`.
