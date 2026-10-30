# Step 418 preparation reproduction

Run one worker with Python 3.12; create the ignored `generated/tmp` and `generated/cache` directories first. Set `TMPDIR` and `XDG_CACHE_HOME` to those directories and set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, and `NUMEXPR_NUM_THREADS` to 1. Use `PYTHONDONTWRITEBYTECODE=1`.

```sh
clang++ -O3 -std=c++17 results/n9_v4_fresh_independent_replication_20261030/source/search349.cpp -o results/n9_v4_fresh_independent_replication_20261030/generated/search349
/Users/vycdev/eyeloop/venv/bin/python -B results/n9_v4_fresh_independent_replication_20261030/precheck418.py
/Users/vycdev/eyeloop/venv/bin/python -B results/n9_v4_fresh_independent_replication_20261030/test_finalizer418.py
```

The compiler binary digest is machine/compiler dependent; the manifest records the binary built for this preparation, not a portable expected binary. Controls regenerate artificial tags 418000000–418000015 and do not draw the designated pilot or main cohort. The current launcher is not a complete campaign and should not be used for the pilot without the outstanding binding controls and pre-generation freeze described in the report. Generated files and binaries are ignored.
