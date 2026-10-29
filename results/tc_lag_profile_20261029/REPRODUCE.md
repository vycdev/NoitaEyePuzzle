# Step140 reproduction

Work from the repository root. Python3.12 requires numpy/scipy; Node is required.
No packages were installed. Exact public books are inherited from step121's
protocol; their pins are in protocol.json and IMPLEMENTATION_COMMITMENT.json.
The historical code expects NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
for those read-only public corpora and uses lane1's pinned b_decomposition script.
All output writes remain under this task's directory in lane2.

The original start is2026-10-29T14:23:43+00:00, cap12,600seconds. Clock guards
intentionally prevent silently resuming this run after its original deadline.
For an authorized separate reproduction, copy these task-local scripts to a new
task directory and explicitly declare its fresh clock; do not overwrite receipts
or reuse this run as a new confirmation. Keep original protocol/shape/arm settings.

Original commands, in order (PYTHONDONTWRITEBYTECODE=1 throughout):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/run.py stage1
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/run.py screen
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python results/tc_lag_profile_20261029/finalize.py
```

Stage1 authenticates all four step121 saved files against its committed manifest.
All544 selected packets are re-scored before STAGE1_SEAL.json is written.
Fresh source arms use namespace140000000, pilot base140020000; balanced trial
selection is in common.balanced. No screen/confirmation packets are generated
when PILOT.json has no passing arms. The declared reserved screen/confirm bases
140100000/140200000 were unused. Validation selector140290001 chooses4/arm
physical checks and16 complete seed replays. The packet generator asserts supplied
key roundtrip on every packet. worker.cjs rejects raw target/scratch paths.

Bulk regeneration uses generated/pilot_jobs.json or validation_replay_jobs.json
and worker.cjs with a fresh unused output path and an authorized deadline:

```sh
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle UV_THREADPOOL_SIZE=1 \
node --single-threaded --v8-pool-size=1 \
  results/tc_lag_profile_20261029/worker.cjs JOBS NEW_OUTPUT DEADLINE_UNIX_SECONDS
```

The original generator attempted nice -n10; sandbox denial of setpriority was
logged. Only one compute worker was active; all numeric/UV pools were1. Saved
and new generated files have SHA-256/size receipts in GENERATED_MANIFEST.json.
No raw Eye file, private fixture or step122 output is needed or permitted.
