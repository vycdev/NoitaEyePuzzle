# Step701 reproduction

Run from the repository root with the available public books. No raw Eye or
private input is used. Dependencies are Python3.12, NumPy/SciPy, the bundled
Markdown renderer named in FINALIZER_CONTROLS.json, and Node. One numerical
worker, numerical libraries1 thread, inherited nice10; all writes remain in
this result's ignored generated directory.

For a complete deterministic physical/pilot/main regeneration with a fresh
four-hour execution clock and20-minute reserve:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/content_clocked_batch_20261030/reproduce701.py
```

The runner creates generated/reproduce, authenticates the nine exact public
books (copying missing books from the explicit local/main-clone public paths),
regenerates source-only A before each cohort, then uses the frozen namespace
701000000 and physical701050000/pilot701100000/main701200000 balanced trial
bases. ALLOCATION.json supplies the main size/kept arms. Canonical saved table
values must agree; originals are preserved. Remove only this newly generated
reproduction destination before intentionally repeating the command.

The original run's common701.py clock is a preserved historical clock. Do not
run its stage controllers on a later date without a separately recorded new
clock. reproduce701.py supplies a fresh execution deadline without changing
scientific code, settings, seeds, source law or old receipts. setup701.py and
build_analysis701.py are historical assembly scripts, not rerun entry points.

The current run independently replayed every original and null,16 balanced
slow blocks, eight seed blocks, every source-only main covariate, and every
table; VALIDATION.json records those completed checks. The full reproduction
entry point is provided for future regeneration, not claimed as an additional
fresh cohort in this run. Bulk byte/size/SHA commitments and exact paths appear
in GENERATED_MANIFEST.json. Canonical JSON comparison intentionally ignores
the whitespace-only JSON compaction; passage dictionary displays use the same
format701.py normalizer on original and rebuilt Markdown.
