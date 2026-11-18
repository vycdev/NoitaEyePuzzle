# Reproduce SUBTREE716

Use the synthetic inputs and revealed keys sealed in [step 1398](../freshgate716b_1398_20261118/SEALED_INPUTS.json)
and [step 1389](../freshgate716_1389_20261117/SEALED_INPUTS.json). The 1393 baseline binary,
source, and language tables are pinned in [STAGE0.json](STAGE0.json). See the
[step 1393 build recipe](../nodecost2_1393_20261117/REPRODUCE.md) if its generated source
is missing. The selected toy comes from step 1378. Its packet hash, fixed coordinates,
and exhaustive comparison are recorded by the Stage 2 checker.

Use Python 3.12 and Apple Clang on macOS. Use a fresh local results and generated
directory for a timed replay so the official receipts are preserved. Record the
current UTC and `CLOCK_UPTIME_RAW` in the replay's `START.json` before beginning.
The controller records the start and endpoint of each stage.

```sh
mkdir -p generated/st1402/inputs generated/st1402/outputs generated/st1402/tmp generated/st1402/cache
printf '*\n' > generated/st1402/.gitignore
export TMPDIR="$PWD/generated/st1402/tmp"
python -B scripts/st1402_run.py
python -B scripts/st1402_trace.py
patch -s -o generated/st1402/sweep.cpp generated/nc1393/fast.cpp -i scripts/st1402_sweep.patch
clang++ -O3 -std=c++17 -Wno-deprecated-declarations -I scripts generated/st1402/sweep.cpp -o generated/st1402/sweep
python -B scripts/st1402_check.py
python -B scripts/st1402_baseline.py
python -B scripts/st1402_decode.py
```

Record `STAGE2_START.json` before building, using the same timestamp fields
as the official receipt. Commit the candidate, receipts and settings before
running `st1402_decode.py`. That script runs the two pilots and proceeds only
if the frozen power rule is met. The controller schedules at most two
single-threaded native searches. A timed replay can visit a different number of
nodes as the load changes.

The supplied key goes into an observation field that only measures depth and
reachability. The toy's tracked and untracked sweep runs match the exact expanded
state sequence. The `--audit-witnesses` flag saves one witness per distinct text
for independent replay. Use it alongside `--subtree-sweep` to reproduce the
development calls. The production order and toy test controls are defined in
`scripts/st1402_order.h`. The frozen frontier still determines evictions.
