# Reproduction

Run from the repository root with the recorded Python 3.12 environment; the producer's committed compact receipts and this task's `SPECIFICATIONS.json` are required. No Eye inputs, old generated producer data, network access or private fixtures are used. Only the named producer closure is read for comparison. The source summaries were exposed before these calculations.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/boundary.py
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/pilot.py
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/census.py
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/n83.py
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/rebuild_literal.py fresh_finite_rebuild
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/rebuild_n83.py fresh_n83_rebuild
/Users/vycdev/eyeloop/venv/bin/python results/completion_bound_forward_replication_20261030/audit_report.py
```

Choose fresh directory names for the two reconstruction arguments; the programs refuse to reuse existing directories. The primary census stores complete rational endpoint and packet laws as `generated/law_<carrier>.json` and expanded cells as `generated/cells_<carrier>.json`. N83 expanded exact rationals are in `generated/n83_expanded.json`. Compact JSON replaces strings over 240 characters with byte counts and SHA-256, with a float solely for display. `GENERATED_MANIFEST.json` authenticates retained ignored bulk, including the initial mistaken census and both reconstruction generations. `PACKET_HASH_AUDIT.json` records comparison against the producer's full packet-law hashes.
