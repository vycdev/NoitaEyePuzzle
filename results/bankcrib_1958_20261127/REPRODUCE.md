# Reproduce step 1958

Use a disposable macOS checkout with Apple Clang and the puzzle Python 3.12
environment with SciPy. Keep the committed receipts in the research clone
intact. This run uses the synthetic step 1950 EN1/FI1 packets and their
law controls and shuffles, the four opened practice answers and public book
copies, the prior A1 receipt and rank-table pin, plus the step 1941 practice
framing and generator. The step 1884 recipe was consulted only for its crib
shape. No puzzle ciphertext or private text is used.

Restore the exact step 1950 artifacts first if needed. The dependency
receipts give their hashes and regeneration procedure. [Step 1950 reproduction](../sitehit_1950_20261127/REPRODUCE.md) · [Step 1941 reproduction](../recoverafter_1941_20261127/REPRODUCE.md) · [Step 1954 reproduction](../bankinfer_1954_20261127/REPRODUCE.md)

In the disposable checkout, set `START.json` to the new `start_utc` and
corresponding `start_awake` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`,
with `hard_awake_seconds` set to 10,800. Remove only the copies of stage and
case receipts being replayed, and move aside their matching ignored case
directories so the controller does not reuse the old native status. Keep
`FREEZE.json`, the original pinned
`STAGE1.json`, and any pushed fresh-seed record unchanged for timed replay.
Rebuild the native solver with the compile flags in `sh1950_run.COMPILE`,
using the repository-local `generated/tmp` environment set by
`ft1578_runtime.environment`. For an exact toolchain match the controller
verifies the rebuilt binary against the frozen executable hash. To replay
intake and toys, run the commands below with new clock records. The toy
command expects `STAGE1_START.json`, created by
`bc1958_run.stage("STAGE1", 3000)`.

```sh
~/eyeloop/venv/bin/python -B scripts/bc1958_run.py baseline
~/eyeloop/venv/bin/python -B scripts/bc1958_toys.py
```

For a timed replay, initialize `STAGE2_START.json` with
`bc1958_run.stage("STAGE2")`. Restore the original pinned toy receipt if
it was regenerated. Run the stages in order, skipping a gated stage as
directed by the checkpoint. To replay a previously executed fresh stage,
restore its pushed seed file and initialize `STAGE4_START.json` with
`bc1958_run.stage("STAGE4")`.

```sh
~/eyeloop/venv/bin/python -B scripts/bc1958_run.py ladder
~/eyeloop/venv/bin/python -B scripts/bc1958_control_gate.py run
~/eyeloop/venv/bin/python -B scripts/bc1958_fresh.py run
```

The control wrapper uses the pushed clarification in
[CONTROL_RULE.json](CONTROL_RULE.json). Each native run gets 600 process CPU
seconds, two background cases at a time.
Exhausted counts follow deterministic traversal. Capped prefixes can vary
with CPU timing. The committed receipts record the exact case JSON, native
wire, all emitted witnesses, log and status hashes. Local binaries and
packet/witness files live in the ignored `generated/` tree. [Freeze](FREEZE.json)
