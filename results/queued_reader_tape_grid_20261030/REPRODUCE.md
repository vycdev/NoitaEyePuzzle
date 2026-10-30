# Step582 reproduction

Run in the repository with one numerical worker, inherited nice>=10, and
PYTHONDONTWRITEBYTECODE=1. Python is always
`/Users/vycdev/eyeloop/venv/bin/python`. NumPy/SciPy are existing dependencies.
No network, install or Eye file is needed. All65 exact historical public-input
pins are in INPUTS; both code freezes preserve the original run.

The clock start is fixed to the actual run. For a later reconstruction, use a
separate repository-local ignored directory and an explicitly recorded new
clock start/deadline; keep seeds/settings and historical receipts unchanged.
The runner deliberately refuses to overwrite packet files or exceed its cap.

Original command order, after completing the disclosed loader/schema precheck:

```sh
export PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/theory582.py
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/controls582.py
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/finalizer582.py
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/study582.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/study582.py main
/Users/vycdev/eyeloop/venv/bin/python results/queued_reader_tape_grid_20261030/replay582.py
node --single-threaded --v8-pool-size=1 results/queued_reader_tape_grid_20261030/reference_audit582.cjs
```

The theory preflight requires generated/tiny_specs.json from the toy encoder
precheck (`node --single-threaded --v8-pool-size=1 .../control582.cjs`), which
creates no whole groups. The original STAGE1_FREEZE predates the disclosed
preparation fixes; the completed FREEZE and MAIN_FREEZE bind the pilot/main.
The original failed loader/code/logs and schema-fixed physical control set
remain ignored and pinned, not erased.

Trial namespaces: control582000000; pilot balanced selection starting582100000
and main582200000. For n groups the sampler advances integer trials until
n/2EN(trial%9<3) and n/2FI are present, then alternates them. Source namespace
is582000000. Tapes and corpus windows derive from the recorded trials and
the unchanged source factory. Bootstrap seeds are saved with every contrast.
No solver, model fit, plaintext selection or recovery gate is run.

Packet jobs, source plaintext, all keys, originals/nulls and full arithmetic
fixtures are ignored generated data. Compact summaries, masks/features, input
pins, manifest, theory, protocol and verdict are tracked. To reconstruct from
jobs independently, invoke worker582.cjs with jobs.json, a new output path,
and an explicit future UTC deadline in epoch seconds; verify its hash against
GENERATED_MANIFEST. Recompute scores with study582.score and independent
second582.verify, aggregate with study582.aggregate, and finalize with the
saved selection. REPLAY performs this byte-identical regeneration and rebuild.

`deliver582.py` is the original one-shot administrative report/ledger writer;
do not rerun it on the live shared ledger, since it folds pending handoffs and
adds a dated section. Re-render reports in an isolated checkout for review.
