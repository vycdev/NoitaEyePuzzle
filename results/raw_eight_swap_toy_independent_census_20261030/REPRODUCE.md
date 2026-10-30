# Unsealed exploratory run, not a validated pilot

Run from repository root with temporary files in the ignored task directory:

```sh
export TMPDIR="$PWD/results/raw_eight_swap_toy_independent_census_20261030/generated"
clang++ -O3 -std=c++17 results/raw_eight_swap_toy_independent_census_20261030/census.cpp -o "$TMPDIR/census"
"$TMPDIR/census" 6 2 0
```

Rows contain N, A, arm (K0, LF4/core1, LF4/core2, TC8, AS2, AS3), candidate and retained counts, draws, six support counts, rho numerator, early and total matches, aligned count, six aligned support counts, aligned rho numerator, early and total matches. This code and output have not been validated. The actual initial compilation did not set TMPDIR.
