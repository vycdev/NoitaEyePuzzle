# Reproduce HYBRID38

Use Apple Silicon macOS, CaDiCaL 3 through python-sat and the Python versions in `FREEZE.json`. The engine ports are in `scripts/hy1497_*.py`. `UPSTREAM.json` identifies the `git show <revision>:<path>` byte sources for the two engines and their solver dependencies. `PORT.patch` records the edits, copied module names and new driver files. `INPUTS.json` identifies the exact practice packets, root domains, known answers, archived certificates and fixed C1 assets. The contrast reads only the named opened 1493 development case in the lane 2 clone.

Use an isolated reproduction checkout and a fresh `CLOCK_UPTIME_RAW` start receipt with a 12,600-second limit, two workers, a 6 GiB disk floor and a 4 GiB per-child watchdog. Keep the original published receipts intact. `generated/hy1497` holds all intermediate data and resource logs. Set `TMPDIR`, `TMP`, `TEMP` and `XDG_CACHE_HOME` under that directory. The runners initialize those paths for their children.

```sh
~/eyeloop/venv/bin/python -B scripts/hy1497_run.py counts
~/eyeloop/venv/bin/python -B scripts/hy1497_run.py controls
~/eyeloop/venv/bin/python -B scripts/hy1497_run.py toys
```

The first count used the stock counter without a family context. The first toy harness expected an unencoded tail even when the messages shared the same path. The corrected count supplies the context without allocating a solver. The corrected toys check for unencoded tails across the suite. The addendum includes cases with a longer message in either group to test lazy clauses. The preprocessing retries ran before the freeze and used the same search arms.

Publish the freeze before `pilot`. Use `panel` only if the pilot selects an arm, then `scripts/hy1497_union.py` for the report-only archive comparison. Pilot grades also slice the eligible certificates at 600 awake seconds. The matching cumulative solver counters are from the nearby checkpoint. Elapsed times, conflicts, timed pool sizes and peak memory can vary. Only a Stage 2 pass admits the fresh cohort.

After a panel pass, `scripts/hy1497_fresh.py begin` records the time available at entry. Place two English and two post-1870 Finnish public catalog records in `generated/hy1497/fresh_candidates.json` under `books` using the fields of `pf1474_panel.book_metadata`, plus first-publication year and evidence for Finnish. Run `prepare`, then `seal`, then `solve`. Each publication precedes the next action. `grade` runs after publication of the solver and C1 commitments. `generate` can replay a published cohort from its source-body files and seeds when grading is authorized. For a sealed handoff, use a fresh ignored `generated/hy1497/handoff_clock.json` containing the current macOS `CLOCK_UPTIME_RAW` in `awake_clock`, set `HY1497_HANDOFF_CLOCK=1`, then run `resume` before `grade`. The evaluator seeds are separate from the solver export.
