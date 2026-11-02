# Exact reproduction

Use Python3.12 with numpy/scipy, clang++ and node; restrict numeric libraries
to one thread. From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/yield_kernel2_20261102/diagnosis897.py
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/yield_kernel2_20261102/kernel897.py
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/yield_kernel2_20261102/study897.py
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/yield_kernel2_20261102/diagnostic897.py
OPENBLAS_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/yield_kernel2_20261102/complete_recheck897.py
```

Do not overwrite this preserved run; copy scripts to a new authorized result
directory and adjust the recorded clock only for a newly authorized replay.
Model/source seeds, fixed key trials and repair1 validation seeds are literal
in the scripts; template recipe and code/parameter hashes are frozen. Public
books and exact inherited881 synthetic plans are pinned in INPUT_PINS.json;
plan fallback is read-only from lane2. Actual Eye site/map loaders are guarded.
The raw saved probe rows suffice for an independent statistical rebuild without
books, Eye data, or inherited plans. Saved packets contain complete synthetic
keys/text/output for recount and physical replay. Bulk SHA256/bytes are in
GENERATED_MANIFEST.json; progress logs, checkpoint.json and temporary/cache files are noncanonical.

The early covariance addendum is report-only and documented in the note; its
formula is Var(sum pair counts)=sum pair variances+2sum pair covariances, split
by whether two pairs share a body. No estimator or forecast was changed.
