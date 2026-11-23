# Reproduce the step 1647 practice study

Use the Mac research environment with Python 3.12 and the pinned PySAT build. The practice packet hashes, baseline dependencies and search settings are recorded in [STAGE1](STAGE1.json) and [PREPILOT](PREPILOT.json). The controller reproduces the full-packet bytes from the step 1635 plant, crop, shuffle and evaluator files, and verifies them against the historical step 1641 receipts. The evaluator supplies the known source before dispatch. Each worker sees only its designated packet and output paths.

For an independent rerun, use an expendable research clone with the pinned step 1635 practice inputs copied at their original ignored paths. Preserve this directory and its committed receipts in the original clone. In the expendable clone, archive this receipt directory locally and create an empty one at the same path. Create the ignored task directories with the following commands.

```sh
mkdir -p generated/widthescalate1647/{tmp,cache,logs,outputs,inputs}
mkdir -p results/widthescalate29_1647_20261123
printf '*\n' > generated/widthescalate1647/.gitignore
```

Create a fresh `START.json` using the original schema with current UTC, current `time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `start_awake` and a hard limit of 10,800 seconds. Then run the controller.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
TMPDIR="$PWD/generated/widthescalate1647/tmp" \
PYTHONPYCACHEPREFIX="$PWD/generated/widthescalate1647/cache" \
~/eyeloop/venv/bin/python -B scripts/we1647_run.py
```

The controller runs finite parity first, then the FI0 gate and any qualifying later stages. The worker uses seed 1409. Wall variation can change which searches finish within the measured-awake limits. The original full sources and keys remain under `generated/wf1635/`, with pins and generation provenance in the [step 1635 receipts](../widthfive960_1635_20261122/). If copies are missing, use the pinned source files, generator and seeds in that study's [reproduction guide](../widthfive960_1635_20261122/REPRODUCE.md). The exact worker inputs can be generated without running a search by creating the task directories and calling `we1647_run.prepare()` with `scripts/` on the Python import path.
