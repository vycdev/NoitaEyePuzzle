# READERSOFF30B reproduction

Run from the repository root on macOS with `~/eyeloop/venv/bin/python -B`. The [freeze](FREEZE.json) pins the code, budgets, seeds, source rule and decision chain. [Stage 0](STAGE0_CHECKS.json) records the exact Git blobs, the allowlisted files verified with `git show b06879a83:<path>` in lane 3, and the archived pilot checks. The 1492 files are byte-identical. The new driver binds their workspace paths to this step and adds cohort scheduling, seals and the U decision.

Restore the scored-model tables and the two native launchers from the exact 1492 paths listed in its [asset receipt](../readersoff30_1492_20261120/ASSETS.json). The [source receipt](SOURCES.json) gives the pinned catalogue and Finnish VRT archive, public edition URLs, exact edition identifiers and per-work SHA-256 digests. English extraction uses `ro1475_sources.content`. The Finnish extractor decodes the first VRT field, checks the archive MD5 and joins the edition's surface tokens.

Use a fresh workspace and a new process for each command. Create `START.json` and the identical ignored `generated/start.json` with the initial UTC time, `time.clock_gettime_ns(time.CLOCK_UPTIME_RAW)` as `awake_ns`, free bytes as `free_bytes_floor_at_start`, `awake_cap_seconds=12600`, `worker_slots=2` and `clock="CLOCK_UPTIME_RAW"`.

1. Run `scripts/ro30b_1496_checks.py` and then `scripts/ro30b_1496_sources.py`. The source stage reserves works before generation.
2. Run `scripts/ro30b_1496_run.py freeze` and push the freeze before generating either cohort. Preserve the seed in the ignored `generated/evaluator/seeds.json`.
3. Run `scripts/ro30b_1496_run.py generate dev`, `solve dev` and `grade dev`. Use `supplied` for the report-only comparison. The same true-layout search can be reused because it takes the identical input and budget.
4. After a development pass, run `generate fresh`. Push the compact fresh ciphertext packet and its input seal. If the starting checkpoint shows at least 6,000 seconds remaining, run `solve fresh` and push the output seal before `grade fresh`. If the starting checkpoint shows fewer than 6,000 seconds, run `handoff`. The next lane-1 run can use the published packet with a new awake clock and the frozen per-layout budgets. The ignored seed remains with the evaluator.
5. If a shuffle returns a text, `inspect-null <cohort>` shows the concealed suffixes. Record the verdict for each returned digest in the cohort's null review receipt before grading, tied to the output seal.

Native logs, formula snapshots and key certificates stay below ignored `generated/`. The output seals identify the solver snapshots and scan records by path, byte count and SHA-256. Only the evaluator needs the seed to reconstruct the fresh grading answers and confirm their pre-search digests. Both cohorts are synthetic.
