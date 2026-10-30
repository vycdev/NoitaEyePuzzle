# Step463 reproduction

Run from the repository root with Python3.12 and clang++17 support. NumPy is
used only in the unchanged global-alignment ball and whole-seed bootstrap
code. All numerical thread limits are set to one by `common463.py`.

```
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_v5_pruning_20261030/regression463.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_v5_pruning_20261030/build463.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_v5_pruning_20261030/controls463.py
TMPDIR="$PWD/results/ciphertext_only_n11_v5_pruning_20261030/generated/tmp" clang++ -std=c++17 -O3 results/ciphertext_only_n11_v5_pruning_20261030/filter463.cpp -o results/ciphertext_only_n11_v5_pruning_20261030/generated/filter463
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_v5_pruning_20261030/prepare463.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n11_v5_pruning_20261030/campaign463.py
```

Keep historical frozen artifacts unchanged. A new reproduction should use a
fresh copy of this task directory and a new `START.json` timestamp, preserving
the committed protocol/receipts instead of overwriting them. Wall-time native
search catalogues can vary with machine load; exhaustive tiny outputs and
regenerated input hashes must agree exactly.

Allowlisted historical inputs are the19 files in349's `V4_FREEZE.json`, the
four425 adapter sources pinned in425's `FREEZE.json`, their named protocol and
receipt JSONs, and425's exact
`generated/solver/development425200000_r0.tsv` overhead catalogue. The archived
349 executable is read only from lane5 if missing in lane1. All new packets,
evaluator answers, catalogues, source caches, compiler products and temporary
files live under this task's ignored `generated/` directory. No Eye input or
private fixture is involved. The two imports shimmed by `common463` are unused
historical reporting functions, as in425.

Development packet seeds425200000–007 are regenerated exactly; they are
exposed development examples. Tiny cases use463000000–011, with nulls008/009.
Pilot search seeds are463010002/006, matched across arms. Main search seeds
are463020000–007 and the frozen min2/max4 rule multiplies these by ten and
adds the replicate. Fresh463100000–005 may be generated only after the
development gate passes. Native binaries and bulk outputs are ignored; the
generated manifest records exact SHA256s and sizes.
