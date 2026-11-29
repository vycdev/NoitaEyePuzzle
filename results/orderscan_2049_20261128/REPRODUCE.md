# Reproduce step 2049 on synthetic sheets

Run from the repository root. The frozen run used Python 3.12.15, the repository's existing NumPy/SciPy environment, and Apple clang 21.0.0 (clang-2100.3.34.2) on arm64. Use the four pinned Gutenberg editions in the book receipts. The shared loader accepts the declared raw path or its SHA-identical fallback. No source downloads are part of the run.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export TMPDIR="$PWD/results/orderscan_2049_20261128/generated/tmp"
mkdir -p "$TMPDIR"
clang++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/os2049_native.cpp \
  -o results/orderscan_2049_20261128/generated/os2049_native
~/eyeloop/venv/bin/python scripts/os2049_verify.py --reproduce --restore-sheets
```

The verifier checks the frozen binary and code pins, replays source and deck draws, restores missing ignored sheets, and compares every regenerated sheet with its SHA-256 and size manifest. It checks the gate arithmetic and exactly replays seven synthetic fits using their sealed proposal counts. This removes harmless variation in where the process CPU timer ends. The fresh-clock option affects the verifier only. It has no path to the Eye replay.

The development and pilot use the namespaces `development/{size}/{language}/{index}` and `pilot/{size}/{language}/{index}`. The draw labels and all output pins are in the input manifests. Optimizer, bank, move, shuffle and W4 seeds use SHA-256 derivations in `os2049_practice.py`. The step 1988 source factory separately derives each book fragment draw from its label. The engine resets the same deck at the start of every body.
