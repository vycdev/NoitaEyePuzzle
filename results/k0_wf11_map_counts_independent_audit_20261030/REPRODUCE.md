# Reproduction

From this lane's repository root, with clang++ C++17 and the owner Python 3.12 venv, one process at a time:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TASK=results/k0_wf11_map_counts_independent_audit_20261030
/Users/vycdev/eyeloop/venv/bin/python "$TASK/controls.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK/rebuild.py" build tree_a
/Users/vycdev/eyeloop/venv/bin/python "$TASK/rebuild.py" build tree_b
/Users/vycdev/eyeloop/venv/bin/python "$TASK/rebuild.py" build tree_oracle
/Users/vycdev/eyeloop/venv/bin/python "$TASK/rebuild.py" verify tree_a tree_b tree_oracle
/Users/vycdev/eyeloop/venv/bin/python "$TASK/fault_test.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK/witness.py"
/Users/vycdev/eyeloop/venv/bin/python "$TASK/compare.py"
```

The build command removes only its named task-owned ignored rebuild tree, recreates it, compiles the task's C++ source, enumerates five K0 cells, WF small and 83-domain tuples, and performs the physical samples. It writes only under this task's generated directory. `verify` temporarily corrupts then restores owned tree files. `witness.py` writes its compact witness receipt and `compare.py` reads the explicitly named step-482 producer results in lane2. To preserve original evidence, run in a separate copy of this task directory; `FREEZE.json` and `SEAL.json` must not be regenerated as though the original run were prospective. The task's post-seal producer comparison uses the exact lane2 paths. No corpora or Eye inputs are needed.
