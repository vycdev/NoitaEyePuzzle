# Regeneration

From the repository root, with absent destinations `generated/run1` and `generated/run2`:

```sh
export TMPDIR="$PWD/results/raw_eight_swap_toy_independent_census_20261030/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$TMPDIR"
clang++ -O3 -std=c++17 results/raw_eight_swap_toy_independent_census_20261030/census.cpp -o "$TMPDIR/census"
clang++ -O3 -std=c++17 results/raw_eight_swap_toy_independent_census_20261030/controls.cpp -o "$TMPDIR/controls"
"$TMPDIR/controls"
python3 results/raw_eight_swap_toy_independent_census_20261030/pipeline.py results/raw_eight_swap_toy_independent_census_20261030/generated/run1
python3 results/raw_eight_swap_toy_independent_census_20261030/pipeline.py results/raw_eight_swap_toy_independent_census_20261030/generated/run2
cmp results/raw_eight_swap_toy_independent_census_20261030/generated/run1/COUNTS.csv results/raw_eight_swap_toy_independent_census_20261030/generated/run2/COUNTS.csv
cmp results/raw_eight_swap_toy_independent_census_20261030/generated/run1/DERIVED.json results/raw_eight_swap_toy_independent_census_20261030/generated/run2/DERIVED.json
```

`audit.py` checks the committed counts and the specific `generated/rebuild/COUNTS.csv` path. `compare.py` checks the committed derived values against the two specified read-only lane2 producer files. Both write their own JSON receipts in this task directory. `EARLY_OUTPUT.csv` preserves the unsealed first run. Rows contain N, A, arm, candidate/retained/draw counts, six support counts, rho numerator, early and total matches, aligned count, six aligned support counts, and aligned rho/early/total numerators.
