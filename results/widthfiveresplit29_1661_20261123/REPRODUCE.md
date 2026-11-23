# Reproduce step 1661

Use a separate lane-owned checkout on Apple Silicon macOS with the frozen Python solver
stack, Python 3.12, python-sat 1.9.dev17, CaDiCaL 3.0.0 and clang++. The original driver
compiled the native awake deadline from `scripts/cw1656_deadline.cpp` into ignored storage.
The worker is single-threaded. Formula construction, propagation and replay share each
arm's measured awake budget. Machine load can change how many conflicts fit.

Use the historical inputs and receipts pinned in [FREEZE.json](FREEZE.json). The practice
packets are reproducible with the [step 1655 instructions](../widthfivecube29_1655_20261123/REPRODUCE.md).
Keep the planted answers at their original ignored paths, outside the worker read allowlist.
The closeout alone opens them after sealing the worker-output digests.

Start from the run's parent revision, carry across the `scripts/rs1661_*` files, and create a
new `START.json` in an otherwise empty step output directory. Set `start_utc` from UTC,
`start_awake` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, `hard_awake_seconds` to
14,400, and `pending_at_start` to the list of ledger rows present when the replay starts.

```sh
mkdir -p generated/rs1661/{tmp,cache,outputs} results/widthfiveresplit29_1661_20261123
printf '*\n' > generated/rs1661/.gitignore
~/eyeloop/venv/bin/python -B scripts/rs1661_run.py freeze
git add results/widthfiveresplit29_1661_20261123/FREEZE.json
git commit -m "Freeze recursive width-five replay"
~/eyeloop/venv/bin/python -B scripts/rs1661_run.py run
~/eyeloop/venv/bin/python -B scripts/rs1661_close.py
```

Compare the deterministic finite counts in [STAGE1.json](STAGE1.json). Every recorded
recursive path is a sequence of bit strings, starting with a 1655 parent assignment.
Each subsequent string refers to the fresh flags in its parent's split record. A path
record gives its direct status, native solve seconds, visits and rolled-up refutation status.
The receipts also give the rows eliminated by the earlier runs, the final search queue and
the rank of the planted path after grading.

Use `STAGE3_START.json` and the reaped `ARM_EN0.json` to identify the continuation and its
final outcome. While the same EN0 worker continues, periodic scratch snapshots keep the
pilot outcome label until the worker returns its final arm status.
