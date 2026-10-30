# Reproduction and frozen run

The pilot and main were executed once under [PROTOCOL.json](PROTOCOL.json) and the pre-pilot seal. Do not rerun their seeds as a fresh study or replace failed outcomes. The fixed jobs and packets, ledger, measurements, replay packets, independent discovery and complete distribution tables are preserved in ignored `generated/`, with SHA-256 and size in `GENERATED_MANIFEST.json`. Source/key generation and canonical discovery are shared with step 646; the independent physical, graph, lag and reporting code is here. The saved step 646 packet stream is needed for the historical controls.

With the ignored bulk present, reconstruct all final tables with the second consumer:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/protected_null_cap_failures_20261030/closeout664.py
```

The toy and preflight checks can be rerun, though the chronology of the original preflight cannot be changed:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/protected_null_cap_failures_20261030/bounds664.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/protected_null_cap_failures_20261030/preflight664.py
node --single-threaded --v8-pool-size=1 results/protected_null_cap_failures_20261030/compare664.cjs results/dice24_corner_forward_replication_v2_20261030/generated/main.jsonl results/protected_null_cap_failures_20261030/generated/reproduced_comparison.json
```

Timing fields naturally vary. See the report for the production-entry fixture and authentication-order qualifications; a post-run replay does not make them pre-pilot checks.
