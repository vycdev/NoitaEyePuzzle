# Step 2017 reproduction

The four archived synthetic packets and evaluator keys are the `en1`, `en2`, `fi1`, and `fi2` entries in [step 2014's packet receipt](../movedeck_2014_20261128/STAGE2_PACKETS.json). The two archived executable hashes and all four known-key replays are in [intake](STAGE0.json). Use Apple Clang, Python 3.12, and the recorded public word-length priors. The step 2017 compiler builds an ignored derivative from the pinned step 2014 source and the tracked patch. This keeps the archived source path valid.

```shell
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/ds2017_run.py intake
python -B scripts/ds2017_run.py ladder
python -B scripts/ds2017_receipts.py
```

Before a new run in a clean reproduction checkout, use `ft1578_runtime.awake()` and `utc()` to set `start_awake` and `utc` in `START.json`, and set the stage 0 deadline to start plus 1,500 seconds. Remove the prior `STAGE1_START.json` deadline from that checkout so the ladder starts a new 4,200-second stage. The original results are in Git. The retained `prepared.json` is optional for a new run. The controller recreates its contents from the pinned packets and schedule prior.

The four rankings per rung are first-cover ranks in the frozen 1967 complete-schedule ordering, with the full table by prior and depth in [the ladder receipt](STAGE1.json). A schedule covers a target when its projection reproduces every flag in the clock cut. Printed best ranks take the minimum across the eligible horizons and all three priors as a favorable bound on a joint portfolio. For a fixed depth and prior, several complete schedules can project to the same search branch. Missing ranks are labeled explicitly as too shallow or outside the prior's support. The full rung ranks at each sheet's maximum pre-window depth.

The stage 2008 seed `wb2008-v1/ceiling/<sheet>` is shared across that sheet's arms. Step 2014 search uses `md2014-v1/step2017/<sheet>/<call-index>-<mode>`. Each call takes the first eight SHA-256 bytes as a big-endian integer. The prefix initializer uses up to half the branch cap. The move-supplied search uses the balance up to 70%, then the exact polish uses the remainder across up to four distinct centers. The probe tries every space site. It propagates forced readers and bank capacity, then checks whether the remaining glyph domains admit a matching into distinct reset slots. Zero surviving sites is a proof for that prefix. A surviving site can still fail the full shared-bank constraints. Stage 2 would have been the portfolio pruning experiment.

True branches have a 300-CPU-second cap. To fit the two-worker, 70-minute stage, structurally surviving wrong branches share 360 CPU seconds. This screen is matched on the number of distinct space nodes and records the asymmetric compute. Search runs that hit their caps are finite tests. A time to exact recovery from the archived prefix initializer is its return time, which bounds the first discovery time from above.
