# Reproduce FAILMEMO

Use the read-only practice assets pinned by [Stage 0](STAGE0.json) and the
[protocol](PROTOCOL.json). The saved 1400 null is already in the step-1436
practice directory. The native source is generated from the pinned 1393
source and the committed FAILMEMO hooks using Clang C++17 and macOS zlib.
No external text sources or puzzle targets are needed.

In a clean reproduction clone with the named practice assets available,
create `generated/fm1449/{inputs,runs,tmp,cache}`, keep it ignored, and
record a new UTC and `CLOCK_UPTIME_RAW` start in the receipt directory
before running the deterministic checks.

```sh
export PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python scripts/fm1449_run.py stage0
~/eyeloop/venv/bin/python scripts/fm1449_run.py stage1
```

The latter builds the copy, enumerates the 24 seven-card controls, checks the
disabled trace, makes the four revealed path probes and collects 3,500
expansions per plant. It then checks the seeded sample of 1,000 distinct cache
entries using the separate forward-domain search. Sample bytes are
length-prefixed zlib-compressed forward masks XORed with the packet root.
The individual sample, checker and tie logs are pinned in the audit receipts.

Once the frozen protocol and its matching executable are in place, run
`fm1449_trial.py validation` and `fm1449_trial.py bite` with the same Python.
If the macOS watchdog records a process-exit race, use the
[controller addendum](WATCHDOG_ADDENDUM.md) to recover complete native logs.
The bite stage records one row per expansion in each OFF shadow and aggregate
per-depth counts. Child receipts retain command lines, launch disk space,
awake elapsed time, native status and sampled RSS.
