# Exact regeneration

Run from the repository root with Python3.12. Only the Python standard library
is needed; no packages, downloads, seeds, corpus data or Eye inputs are used.
The five historical definition inputs and their exact hashes are in SCOPE.json.
They are tracked files. Full ignored data can therefore be regenerated even
when it was not copied to a new clone.

The original main and empty-directory reconstruction were run as:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_reachable_settling_graph_20261030/run.py produce --dest results/lf4_reachable_settling_graph_20261030/generated/main
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_reachable_settling_graph_20261030/run.py produce --dest results/lf4_reachable_settling_graph_20261030/generated/independent_reconstruction
```

The fixed original task clock deliberately expires. For a later replay use
the delivery helper, which preserves every frozen scientific setting while
recording a fresh replay budget. Choose a previously nonexistent destination;
neither runner overwrites retained artifacts. Do not rerun `freeze`.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_reachable_settling_graph_20261030/regenerate.py --dest results/lf4_reachable_settling_graph_20261030/generated/fresh_replay
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf4_reachable_settling_graph_20261030/audit_from_reset.py --source results/lf4_reachable_settling_graph_20261030/generated/fresh_replay --dest results/lf4_reachable_settling_graph_20261030/generated/fresh_engine_b_audit
```

`run.py` constructs the graph with engine A, then validates all serialized
transitions with engine B, inverse decodes, independent Tarjan SCCs, sink-rank
certificates, reset reachability, lasso and all-edge SCC map certificates.
`audit_from_reset.py` separately CONSTRUCTS the entire graph with engine B
from reset, without importing engine A or graph_build. It requires identical
graph bytes and rebuilds the summary and complete scientific report.

Every barrier fault is altered AND rehashed, then sent through the same
finalizer as main. All20 must be rejected. Both positive verdict branches and
the negative C-only branch are exercised with labelled physical controls.
The oracle exhausts all common words of lengths0..10 for all16 prefix pairs.

Compare the relative files listed in NEW_RESULT_SEAL.json. All93 scientific
files were byte-identical between the two complete runs; TIMING.json is
deliberately excluded. FULL_REGENERATION.json records that comparison and the
additional engine-B graph construction. GENERATED_MANIFEST.json pins all
retained ignored pilot, main, fault and replay data. Main code is pinned by
FREEZE.json; delivery-only auditor/regeneration helpers are additionally pinned
by DEPENDENCIES.json. The complete report is generated as SCIENTIFIC_REPORT.md
and copied byte-for-byte to the requested notes path.
