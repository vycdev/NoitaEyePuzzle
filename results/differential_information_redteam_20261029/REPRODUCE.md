# Reproduce the synthetic audit

Read only the pinned lane-3 paths in ALLOWLIST_PROVENANCE.json. The copied fixture generator uses only tiny.cpp's fixture construction, stopping before its historical enumeration. The two-deck counter is independently written. The generated packets contain only synthetic keys and texts. Historical unknown cells are not rerun. Existing generated files can be replaced only in this task's own ignored directory.

From the lane-15 repository root, using the original lane-3 paths and the local venv:

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TMPDIR="$PWD/results/differential_information_redteam_20261029/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/differential_information_redteam_20261029/generated/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
clang++ -O2 -std=c++17 results/differential_information_redteam_20261029/physical.cpp -o results/differential_information_redteam_20261029/generated/physical
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_information_redteam_20261029/export_fixtures.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_information_redteam_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_information_redteam_20261029/main_audit.py
/Users/vycdev/eyeloop/venv/bin/python -B results/differential_information_redteam_20261029/finalize.py
```

CLOCK.jsonl is append-only; rerunning adds checkpoints. Timing and binary hashes can vary, so compare input packet hashes and integer counts, not elapsed or executable hashes. Script time guards refer to the original run's UTC start and must be re-anchored in a new authorized replay. The old whole driver is never run. State counters include product candidates, domain checks, key tuples and witness nodes, not primitive arithmetic operations; cap is checked during setup and enumeration. Partial totals on a cap are never used as counts.
