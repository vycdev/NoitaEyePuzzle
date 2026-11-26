# Reproduce step 1866

[Stage 0](STAGE0.json) pins the earlier shape catalogue, disposition, menu definitions, public framing and ledger review. [The freeze](FREEZE.json) pins the widened build, the pilot IDs, the seeds, the control rules and the stop conditions. The [pilot receipt](PILOT.json) holds the 20 matched source, reset and bank seeds, the first double-free draw for each law, and the ciphertext digests. Each arm uses these same practice inputs.

The archived run used the workspace Python 3.12 and Apple clang in C++20 mode. Run in an isolated copy with fresh output paths and retain the published receipts for comparison. For a synthetic replay, set the copied `STAGE0.json` start clock to the replay's UTC and `CLOCK_UPTIME_RAW` values. Use the frozen seed label. The production pilot entry point verifies the published remote freeze before generating the cohort, so local replays with altered clock receipts can call `build`, `libraries`, `validate`, `cohort("pilot", WIDTHS)` and `grade_arm` directly from `scripts/sl1866_run.py`. Compare counts and hashes independently of CPU timings.

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/shapelong_1866_20261126/generated"
export XDG_CACHE_HOME="$TMPDIR" CLANG_MODULE_CACHE_PATH="$TMPDIR"
mkdir -p "$TMPDIR"
```

The fixed native matcher is the step-1865 source with its maximum width changed from 12 to 24. A separate build retains singleton endpoints for bank support enumeration. The native menu build widens the step-1863 single-pattern matcher and enables a node cap. It uses the exact fallback after its positive-only shortcuts. All three builds are generated locally.

Each cell in the pilot is `[exact rejects, exact accepts, caps]`. The exact window count is the number of distinct canonical window queries made within a control before its decision or cap, including queries served from the per-arm cache. CPU per window includes loop and cache costs. CPU per control divides the control loop CPU by the number of 9-message controls graded. The true-plant hash chains the 20 matched deck digests in English-then-Finnish case order.
