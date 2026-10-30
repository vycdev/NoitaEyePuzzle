# Step704 deterministic regeneration

Use this task's committed scripts and the pinned committed685 closure in a fresh
checkout, with this task's generated/ initially absent. Do not delete or overwrite
the original bulk artifacts to make a replay directory. The only external-clone
read is the nine completed685 public-book copies under
`/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon34_20261030/generated/public/`.
All bytes must match INPUTS.json. Running lane2 step701 is never accessed.
No target/raw Eye/private input, internet download, login or installation is needed.
Python is `/Users/vycdev/eyeloop/venv/bin/python`; numpy/scipy are already present.
Each Python process sets numerical libraries to one thread before importing them;
Node children use `--single-threaded --v8-pool-size=1` and execute serially.

The original measured run starts2026-10-30T12:36:05Z and has a10,800s cap,
including1,200s delivery reserve. For a **new reproduction only**, REGEN704_START
sets a new administrative clock origin; it does not change any scientific seed,
input, law, threshold, allocation, budget duration or draw count. It was unset in
the original run. Wall timings, logs and seals naturally differ in a later replay.
The final scripts contain the documented control/comparison and manifest-ordering fixes; no scientific arm
was repaired or replaced. Original failed scripts/logs and pre-repair seal are
preserved in generated/repairs and pinned by GENERATED_MANIFEST.json.

Run serially from the repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export REGEN704_START="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
mkdir -p results/edge_prime83_screen_20261030/generated/tmp
mkdir -p results/edge_prime83_screen_20261030/generated/cache
mkdir -p results/edge_prime83_screen_20261030/generated/mirror
mkdir -p results/edge_prime83_screen_20261030/generated/public
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/setup704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/theory704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/controls704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/supplement704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/scope_audit704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/run704.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/run704.py main
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/final_boundaries704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/map_audit704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/diagnostics704.py
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/close704.py
```

`run704.py pilot_resume` is used only for the original JSON-order comparison
repair: it reuses the exact original16 excluded blocks, rechecks all96 carriers,
and regenerates48 whole packets from eight seeds; it does not sample replacements.
The fresh final-code replay above uses `pilot` directly. The original final main
seal was refreshed after the successful repair receipt, before any main packet.

To rebuild the scientific main tables and all2,000 uncertainty draws from the saved
compact rows without generating a source or packet, use a new empty owned output
directory and copy only `generated/main/rows.jsonl` into it; invoke
`summary704.run(rows, output_path, True)` and then
`audit_summary704.rebuild(rows, output_path, True)` with PYTHONPATH set to the
committed task directory. The saved resample plan is a2000×256 integer array;
all present roles are carried by each selected block, with replacement within
language/book/null-availability strata. BOOTSTRAP_KEYS.json specifies the numeric
matrix columns, NaN means undefined and positive infinity means a defined
infinite hazard/ratio. Exact summaries, intervals and Markdown must match; timing
fields will differ. No empirical bootstrap zero is a population zero, and finite
percentiles with undefined draws are conditional on the defined draws.

Main seed namespace704200000+, excluded pilot704100000+, source edit namespace
704000000, bootstrap seed704090000,2,000 draws. ALLOCATIONS.json lists every trial,
null block, slow-audit block and seed-replay block. Every null attempt retains its
status. No new source window is selected from output performance.

After delivery files are rendered, run the task-owned final check/manifest helper,
then stage only the three owned paths and run the required repository checks:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/edge_prime83_screen_20261030/delivery704.py
git add -- results/edge_prime83_screen_20261030 notes/EDGE_PRIME83_SCREEN_20261030.md notes/pending/step704_IDEAS_ROWS.md
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
git diff --cached --check
git -c pack.threads=1 -c index.threads=1 commit -m "Screen frozen edge accumulators at prime83 with independent descriptive census"
git -c pack.threads=1 push origin main
```

If another lane advances origin/main, pull with rebase and push again, using
one-thread Git packing. Do not build or edit shared research maps/ledgers.
