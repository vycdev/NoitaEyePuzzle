# Synthetic-only reproduction

Preserve all original receipts. Never rerun stage4 or open TARGET_WITNESSES to decode a body.
No installation is needed. Use /Users/vycdev/eyeloop/venv/bin/python -B and Node with
one worker and OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1,
UV_THREADPOOL_SIZE=1, Node --v8-pool-size=1. Full inherited book paths and hashes are in
results/fingerprint_catalogue_20261029/PROTOCOL.json; the source loader validates them.
Python/ortools/scipy/numpy versions are recorded in ENVIRONMENT.json.

Original sequence:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage3
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_audit_20261030.py
```

Stage4 was a one-use authorized call and is deliberately omitted from reproduction commands.
To reproduce the synthetic stages, import the module under a new name, redirect OUT/GEN to a
new ignored directory, create it, set START to current UTC, copy the frozen SCOPE/GEOMETRY/
PINS/VERDICT_TABLE there, and call stage1,stage2,stage3 in that order. Do not call stage0
in the original directory. The generator reads only original GEOMETRY metadata and public
source dependencies, never Eye arrows. The step510 audit helper uses fixed original paths;
reproduce its comparisons by importing its component functions, not by invoking it against
historical receipts. Fresh direct comparisons have a0.1-second search cap and retain UNKNOWN.
Do not run the closeout helper in reproduction: it edits the ledger and research map.

Seeds: K0 pilot510000000/32, POS83 510010000/32, POSGEN510020000/32;
main510100000/256 level3, sensitivity510200000/64 level2, alternating en/fi.
All fresh primary solver caps120seconds. Runtime can vary; UNKNOWN never becomes UNSAT.
