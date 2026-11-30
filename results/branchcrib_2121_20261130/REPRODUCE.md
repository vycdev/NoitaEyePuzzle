# Replay step 2121

Use a disposable copy of lane 3 with the read-only lane 1 and lane 2 siblings and the Mac Python 3.12 environment. The [freeze](FREEZE.json) verifies the named P37 source closure, reader plan, two reader binaries, CaDiCaL, LRAT-Trim, PySAT backend, geometry, public book inputs, and step 2120 models. The [first freeze](FREEZE_INITIAL.json) records the harness before its plan argument was narrowed to just the reader and proof settings. No engine call occurred before that correction. The four draws and decision rules are identical across the freezes. After the two English runs, a shadowed checkpoint argument interrupted the outer receipt writer. The [pre-fix freeze](FREEZE_PRE_RECEIPT_FIX.json) and [correction receipt](HARNESS_CORRECTION.json) preserve the handoff and both sealed results. The runner can finish those receipts from the existing raw results without repeating either search.

Initialize `results/branchcrib_2121_20261130/START.json` with the current UTC time, `time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake`, `hard_awake_seconds: 12600` and `workers: 2`. Remove existing step 2121 run outputs in the disposable copy before rerunning. All inputs to the solver are local to that copy. The planted size and plaintext are absent from the engine arguments and packet. The graders open this step's local truth after the corresponding arm's outputs are sealed. Known-key round-trip checks use that truth during generation.

Set these environment variables for the runner and both worker shells.

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
py="$HOME/eyeloop/venv/bin/python"
"$py" -B scripts/bc2121_plants.py
"$py" -B scripts/bc2121_run.py begin1
```

Run the two commands below in parallel shells, then wait for both before grading. Each shell supervises at most one search or checker at a time.

```sh
"$py" -B scripts/bc2121_run.py shared EN1 FI1
"$py" -B scripts/bc2121_run.py shared EN2 FI2
```

```sh
"$py" -B scripts/bc2121_run.py grade-shared
```

A baseline of at least three reads authorizes the same two commands with `branch` in place of `shared`, followed by `grade-branch`. A JOINT TEST verdict authorizes `begin2`, both commands with `cuts`, and then `finish2`. The optional stage uses the pinned step 2089 bank file only after the branch decision. It cuts and recanonicalizes each pattern, keeping any collisions among the shortened guesses visible in the receipts.

The [Stage 0 receipt](STAGE0.json) gives byte counts and SHA-256 hashes for all eight generated packets and four replay keys. Those files stay in the ignored `generated/sheets` and `generated/truth` directories. The solver leases scratch beneath `generated/runs` and, when applicable, `generated/cut`. Checked proof receipts include CNF and LRAT hashes. The CNF, LRAT and proof logs are discarded. Sources, native binaries and historical files stay in their original locations.
