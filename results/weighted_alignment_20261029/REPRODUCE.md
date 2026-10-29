# Reproduce the synthetic-only stopped gate

Use the pinned public source paths listed in PRESERVATION.json. No Eye input is needed or permitted. Python 3.12, numpy 2.5.4, scipy 1.18.1, Node and clang++ are sufficient; no packages were installed. The original frozen protocol/selection receipts must be preserved. Reproduction should use an isolated copy or move only this task's outputs aside; production packet creation uses exclusive writes.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p results/weighted_alignment_20261029/generated/tmp
export TMPDIR="$PWD/results/weighted_alignment_20261029/generated/tmp"
clang++ -O3 -std=c++17 scripts/weighted_alignment_scan_20261029.cpp -o results/weighted_alignment_20261029/generated/scan
python scripts/weighted_alignment_20261029.py clock 0_packing_before
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs packing
python scripts/weighted_alignment_20261029.py clock 0_packing_after
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs training
python scripts/weighted_alignment_20261029.py training
python scripts/weighted_alignment_audit_20261029.py
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs pilot
python scripts/weighted_alignment_20261029.py pilot
```

The original CLOCK_BASE.json measures the original run and is not a reusable fresh-run clock. A reproduction must initialize its own clock before these commands. Stop on the recorded power failure; do not invoke validation or read Eye packets. The closeout script is a repository mutation and should be run only in an isolated reproduction checkout; it updates the ledger and existing research-map node.
